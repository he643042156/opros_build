// SPDX-License-Identifier: GPL-2.0
/*
 * QEMU validation helper for the packet_hook skb_bin grow bounce.
 *
 * Creates a dummy netdev "sktest0" that registers a small skb_bin request
 * from its ndo_open().  Every stop/open is logged together with each
 * online CPU's per_cpu_skb_bin class, so the vendor grow order
 * (close -> rebuild -> open) is directly visible in dmesg:
 *
 *   skb_bin: max frame length 9408
 *   skb_bin_update_max_len: close sktest0
 *   sktest0: stop
 *   skb_bin_update_max_len: open sktest0
 *   sktest0: open cpu0 bin_max_len=9024 ...
 *
 * Writing "cycle" to /proc/skbtest drives a release+request pair with the
 * same small length, i.e. the no-growth early-return path: the device
 * must stay up and must not be bounced.
 */
#include <linux/module.h>
#include <linux/netdevice.h>
#include <linux/etherdevice.h>
#include <linux/rtnetlink.h>
#include <linux/proc_fs.h>
#include <linux/uaccess.h>
#include <linux/string.h>
#include "fwdfast.h"

#define SKBTEST_LEN	1500

static struct net_device *skbtest_dev;
static struct proc_dir_entry *skbtest_proc;

static void skbtest_dump_pcpu(const char *where)
{
	int cpu;

	for_each_online_cpu(cpu) {
		struct skb_bin_pcpu *bin = per_cpu_ptr(&per_cpu_skb_bin, cpu);

		pr_info("sktest0: %s cpu%d bin_max_len=%u count=%u\n",
			where, cpu, READ_ONCE(bin->max_len),
			READ_ONCE(bin->count));
	}
}

static int skbtest_open(struct net_device *dev)
{
	pr_info("sktest0: OPEN-ENTER\n");
	skb_bin_request(dev->name, SKBTEST_LEN);
	pr_info("sktest0: OPEN-AFTER-REQ\n");
	pr_info("sktest0: OPEN running=%d\n", netif_running(dev));
	skbtest_dump_pcpu("PCPU-open");
	return 0;
}

static int skbtest_stop(struct net_device *dev)
{
	pr_info("sktest0: STOP\n");
	skb_bin_release(dev->name);
	return 0;
}

static netdev_tx_t skbtest_xmit(struct sk_buff *skb, struct net_device *dev)
{
	dev_kfree_skb(skb);
	return NETDEV_TX_OK;
}

static const struct net_device_ops skbtest_ops = {
	.ndo_open	= skbtest_open,
	.ndo_stop	= skbtest_stop,
	.ndo_start_xmit	= skbtest_xmit,
};

static ssize_t skbtest_proc_write(struct file *file, const char __user *buf,
				  size_t count, loff_t *ppos)
{
	char cmd[16];

	if (count >= sizeof(cmd))
		return -EINVAL;
	if (copy_from_user(cmd, buf, count))
		return -EFAULT;
	cmd[count] = 0;

	if (strncmp(cmd, "cycle", 5) == 0) {
		skb_bin_release(skbtest_dev->name);
		skb_bin_request(skbtest_dev->name, SKBTEST_LEN);
		pr_info("sktest0: CYCLE release+request %u running=%d\n",
			SKBTEST_LEN, netif_running(skbtest_dev));
		skbtest_dump_pcpu("PCPU-cycle");
	} else {
		pr_info("sktest0: unknown proc command\n");
	}
	return count;
}

static const struct proc_ops skbtest_proc_ops = {
	.proc_write	= skbtest_proc_write,
};

static int __init skbtest_init(void)
{
	int registered = 0;
	int ret;

	skbtest_dev = alloc_netdev(0, "sktest%d", NET_NAME_ENUM, ether_setup);
	if (!skbtest_dev)
		return -ENOMEM;
	skbtest_dev->netdev_ops = &skbtest_ops;

	pr_info("sktest0: INIT allocated\n");
	/* 6.18 register_netdev() takes RTNL internally */
	ret = register_netdev(skbtest_dev);
	pr_info("sktest0: INIT register rc=%d\n", ret);
	if (!ret) {
		registered = 1;
		rtnl_lock();
		ret = dev_open(skbtest_dev, NULL);
		rtnl_unlock();
		pr_info("sktest0: INIT dev_open rc=%d\n", ret);
	}
	if (ret) {
		if (registered)
			unregister_netdev(skbtest_dev);
		free_netdev(skbtest_dev);
		skbtest_dev = NULL;
		return ret;
	}

	skbtest_proc = proc_create("skbtest", 0200, NULL, &skbtest_proc_ops);
	if (!skbtest_proc)
		pr_info("sktest0: proc_create failed\n");

	pr_info("sktest0: loaded as %s\n", skbtest_dev->name);
	return 0;
}

static void __exit skbtest_exit(void)
{
	if (skbtest_proc) {
		proc_remove(skbtest_proc);
		skbtest_proc = NULL;
	}
	rtnl_lock();
	dev_close(skbtest_dev);
	rtnl_unlock();
	/* 6.18 unregister_netdev() takes RTNL internally */
	unregister_netdev(skbtest_dev);
	skb_bin_release(skbtest_dev->name);
	free_netdev(skbtest_dev);
	pr_info("sktest0: unloaded\n");
}

module_init(skbtest_init);
module_exit(skbtest_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("packet_hook skb_bin grow bounce validation helper");
