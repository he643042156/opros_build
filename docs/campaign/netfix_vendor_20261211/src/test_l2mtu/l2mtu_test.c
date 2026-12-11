// SPDX-License-Identifier: GPL-2.0
/*
 * SIOCSIFL2MTU (0x894d) compat-layer probe module.
 *
 * Registers a netdev_l2mtu_handler for every net_device and logs every
 * callback invocation plus every NETDEV_CHANGEL2MTU notifier.  Built against
 * the private patched kernel (campaign patch 0016).
 */
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/netdevice.h>
#include <linux/netdev_l2mtu.h>
#include <linux/notifier.h>
#include <linux/slab.h>
#include <linux/list.h>
#include <linux/mutex.h>
#include <net/net_namespace.h>
#include <linux/rtnetlink.h>

struct l2mtu_probe {
	struct netdev_l2mtu_handler h;
	struct list_head list;
};

static LIST_HEAD(probes);
static DEFINE_MUTEX(probes_lock);

static int l2mtu_probe_cb(struct net_device *dev, int new_l2mtu)
{
	pr_info("L2MTU_TEST CALL dev=%s mtu=%d\n", dev->name, new_l2mtu);
	return 0;
}

static void l2mtu_add(struct net_device *dev)
{
	struct l2mtu_probe *p = kzalloc(sizeof(*p), GFP_KERNEL);

	if (!p)
		return;
	if (netdev_l2mtu_handler_register(&p->h, dev, l2mtu_probe_cb)) {
		kfree(p);
		return;
	}
	mutex_lock(&probes_lock);
	list_add_tail(&p->list, &probes);
	mutex_unlock(&probes_lock);
	pr_info("L2MTU_TEST REGISTER dev=%s\n", dev->name);
}

static void l2mtu_del(struct net_device *dev)
{
	struct l2mtu_probe *p, *tmp;

	mutex_lock(&probes_lock);
	list_for_each_entry_safe(p, tmp, &probes, list) {
		if (p->h.dev != dev)
			continue;
		list_del(&p->list);
		netdev_l2mtu_handler_unregister(&p->h);
		kfree(p);
		pr_info("L2MTU_TEST UNREGISTER dev=%s\n", dev->name);
		break;
	}
	mutex_unlock(&probes_lock);
}

static int netdev_notify(struct notifier_block *nb, unsigned long val,
			 void *ptr)
{
	struct net_device *dev = netdev_notifier_info_to_dev(ptr);

	switch (val) {
	case NETDEV_REGISTER:
		l2mtu_add(dev);
		break;
	case NETDEV_UNREGISTER:
		l2mtu_del(dev);
		break;
	case NETDEV_CHANGEL2MTU:
		pr_info("L2MTU_TEST NOTIFY dev=%s cmd=0x%lx\n", dev->name, val);
		break;
	}
	return NOTIFY_OK;
}

static struct notifier_block l2mtu_nb = {
	.notifier_call = netdev_notify,
};

static int __init l2mtu_test_init(void)
{
	struct net_device *dev;

	register_netdevice_notifier(&l2mtu_nb);
	rtnl_lock();
	for_each_netdev(&init_net, dev)
		l2mtu_add(dev);
	rtnl_unlock();
	pr_info("L2MTU_TEST loaded\n");
	return 0;
}

static void __exit l2mtu_test_exit(void)
{
	struct l2mtu_probe *p, *tmp;

	unregister_netdevice_notifier(&l2mtu_nb);
	mutex_lock(&probes_lock);
	list_for_each_entry_safe(p, tmp, &probes, list) {
		list_del(&p->list);
		netdev_l2mtu_handler_unregister(&p->h);
		kfree(p);
	}
	mutex_unlock(&probes_lock);
	pr_info("L2MTU_TEST unloaded\n");
}

module_init(l2mtu_test_init);
module_exit(l2mtu_test_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("SIOCSIFL2MTU compat probe");
