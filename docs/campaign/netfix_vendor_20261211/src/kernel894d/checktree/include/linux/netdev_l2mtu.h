/* SPDX-License-Identifier: GPL-2.0 */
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
