#!/usr/bin/env python3
# Generate the SIOCSIFL2MTU (0x894d) compat kernel patch from the pristine
# 6.18.60 #152 source tree, and self-check it with `patch`.
import os, shutil, subprocess, sys

KSRC = "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/linux-6.18.60-151-src"
C = "/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/netfix_vendor_20261211"
S = C + "/src/kernel894d"
PO = S + "/patch_old"
PN = S + "/patch_new"

def die(m):
    print("FAIL:", m); sys.exit(1)

def read(p):
    with open(p, encoding="utf-8", errors="surrogateescape") as f:
        return f.read()

def write(p, s):
    with open(p, "w", encoding="utf-8", errors="surrogateescape") as f:
        f.write(s)

def ins_after(s, a, add, name):
    if a not in s: die("anchor missing in %s: %r" % (name, a[:50]))
    return s.replace(a, a + add, 1)

HEADER = '''/* SPDX-License-Identifier: GPL-2.0 */
/*
 * RouterOS L2MTU compat handler registry.
 *
 * RouterOS net issues SIOCSIFL2MTU (0x894d) from two sites
 * (FUN_00041dd0 iface init and FUN_000410f0 set-mtu/l2mtu).  Official 5.6.3
 * dev_ifsioc forwards the command to net_device_ops->ndo_change_l2mtu and
 * fires NETDEV_CHANGEL2MTU when the device is IFF_UP.  Adding a member to
 * struct net_device_ops would shift the layout for out-of-tree modules, so
 * this compat layer keeps a per-device callback registry instead.  Observable
 * ioctl/notifier behaviour is identical: -EOPNOTSUPP when no handler.
 */
#ifndef _LINUX_NETDEV_L2MTU_H
#define _LINUX_NETDEV_L2MTU_H

#include <linux/list.h>
#include <linux/types.h>

struct net_device;

struct netdev_l2mtu_handler {
	struct net_device *dev;
	int (*cb)(struct net_device *dev, int new_l2mtu);
	struct list_head list;
};

/* Private netdevice notifier command (official 5.6.3 used enum value 0x23;
 * 6.18 already assigns that value, so a private value is used). */
#define NETDEV_CHANGEL2MTU	0x10023UL

int netdev_l2mtu_handler_register(struct netdev_l2mtu_handler *h,
				  struct net_device *dev,
				  int (*cb)(struct net_device *, int));
void netdev_l2mtu_handler_unregister(struct netdev_l2mtu_handler *h);
int netdev_change_l2mtu(struct net_device *dev, int new_l2mtu);

#endif /* _LINUX_NETDEV_L2MTU_H */
'''

REG = '''/* ---- RouterOS L2MTU compat handler registry ---- */
static LIST_HEAD(netdev_l2mtu_handler_list);
static DEFINE_SPINLOCK(netdev_l2mtu_handler_lock);

int netdev_l2mtu_handler_register(struct netdev_l2mtu_handler *h,
				  struct net_device *dev,
				  int (*cb)(struct net_device *, int))
{
	if (!h || !dev || !cb)
		return -EINVAL;
	h->dev = dev;
	h->cb = cb;
	spin_lock_bh(&netdev_l2mtu_handler_lock);
	list_add_tail(&h->list, &netdev_l2mtu_handler_list);
	spin_unlock_bh(&netdev_l2mtu_handler_lock);
	return 0;
}
EXPORT_SYMBOL_GPL(netdev_l2mtu_handler_register);

void netdev_l2mtu_handler_unregister(struct netdev_l2mtu_handler *h)
{
	if (!h)
		return;
	spin_lock_bh(&netdev_l2mtu_handler_lock);
	list_del_init(&h->list);
	spin_unlock_bh(&netdev_l2mtu_handler_lock);
}
EXPORT_SYMBOL_GPL(netdev_l2mtu_handler_unregister);

int netdev_change_l2mtu(struct net_device *dev, int new_l2mtu)
{
	struct netdev_l2mtu_handler *h;
	int (*cb)(struct net_device *, int) = NULL;

	spin_lock_bh(&netdev_l2mtu_handler_lock);
	list_for_each_entry(h, &netdev_l2mtu_handler_list, list) {
		if (h->dev == dev) {
			cb = h->cb;
			break;
		}
	}
	spin_unlock_bh(&netdev_l2mtu_handler_lock);

	if (!cb)
		return -EOPNOTSUPP;
	return cb(dev, new_l2mtu);
}
EXPORT_SYMBOL_GPL(netdev_change_l2mtu);

'''

CASE = '''	case SIOCSIFL2MTU:	/* RouterOS: set net_device L2 MTU */
		if (!netif_device_present(dev))
			return -ENODEV;
		err = netdev_change_l2mtu(dev, ifr->ifr_mtu);
		if (err)
			return err;
		if (dev->flags & IFF_UP)
			call_netdevice_notifiers(NETDEV_CHANGEL2MTU, dev);
		return 0;

'''

for d in (PO, PN):
    shutil.rmtree(d, ignore_errors=True)
os.makedirs(PO + "/include/uapi/linux")
os.makedirs(PO + "/include/linux")
os.makedirs(PO + "/net/core")
os.makedirs(PN + "/include/uapi/linux")
os.makedirs(PN + "/include/linux")
os.makedirs(PN + "/net/core")

# sockios.h
p = "include/uapi/linux/sockios.h"
old = read(KSRC + "/" + p); new = old
new = ins_after(new, '#define SIOCGSKNS\t0x894C\t\t/* get socket network namespace */\n',
                '\n#define SIOCSIFL2MTU\t0x894D\t\t/* set net_device l2mtu (RouterOS) */\n',
                p)
write(PO + "/" + p, old); write(PN + "/" + p, new)

# new header
write(PN + "/include/linux/netdev_l2mtu.h", HEADER)

# dev_ioctl.c
p = "net/core/dev_ioctl.c"
old = read(KSRC + "/" + p); new = old
new = ins_after(new, '#include "dev.h"\n\n', REG, p)
new = ins_after(new, '\tcase SIOCSIFMTU:\t/* Set the MTU of a device */\n\t\treturn dev_set_mtu(dev, ifr->ifr_mtu);\n\n',
                '\n' + CASE, p)
new = ins_after(new, '\tcase SIOCSIFMTU:\n\tcase SIOCSIFHWADDR:\n', '', p)  # no-op sanity
# add to the privileged dispatch group (exact one occurrence of the pair)
a = '\tcase SIOCSIFMETRIC:\n\tcase SIOCSIFMTU:\n\tcase SIOCSIFHWADDR:\n'
if new.count(a) != 1:
    die("dispatch anchor count %d" % new.count(a))
new = new.replace(a, '\tcase SIOCSIFMETRIC:\n\tcase SIOCSIFMTU:\n\tcase SIOCSIFL2MTU:\n\tcase SIOCSIFHWADDR:\n', 1)
# include our header
new = ins_after(new, '#include <linux/netdevice.h>\n', '#include <linux/netdev_l2mtu.h>\n', p)
write(PO + "/" + p, old); write(PN + "/" + p, new)

# socket.c
p = "net/socket.c"
old = read(KSRC + "/" + p); new = old
if new.count('\tcase SIOCSIFMTU:\n') != 1:
    die("socket.c SIOCSIFMTU count %d" % new.count('\tcase SIOCSIFMTU:\n'))
new = new.replace('\tcase SIOCSIFMTU:\n', '\tcase SIOCSIFMTU:\n\tcase SIOCSIFL2MTU:\n', 1)
write(PO + "/" + p, old); write(PN + "/" + p, new)

patch = C + "/kernel/0016-roscompat-siocsifl2mtu.patch"
os.makedirs(C + "/kernel", exist_ok=True)
with open(patch, "w", encoding="utf-8", errors="surrogateescape") as out:
    rc = subprocess.call(["diff", "-ruN", "patch_old", "patch_new"], cwd=S, stdout=out)
if rc not in (0, 1):
    die("diff rc=%d" % rc)
print("PATCH", patch)
chk = S + "/checktree"
shutil.rmtree(chk, ignore_errors=True)
shutil.copytree(PO, chk)
rc = subprocess.call(["patch", "-p1", "-s", "-d", chk, "-i", patch])
if rc != 0:
    die("patch apply self-check failed")
print("PATCH_APPLY_SELFCHECK_OK")
