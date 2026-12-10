// SPDX-License-Identifier: GPL-2.0
/*
 * f1test_module.c - QEMU harness for the ethtool 5.6-dialect compatibility
 * branch (kernel #151 F1) and the F2 fixed-link callback shape.
 *
 * The module registers a dummy Ethernet netdev whose get_link_ksettings
 * reports the same fixed 10G/full values en7581_dp.c returns for eth0 (GDM1),
 * plus a set of link-mode bits used to verify the 3-word v5.6.3 mask layout
 * (including bit 74, which must be masked out of the 3-word dialect).
 *
 * This is a test artifact only; it is never shipped or loaded on the board.
 */
#include <linux/bitops.h>
#include <linux/etherdevice.h>
#include <linux/ethtool.h>
#include <linux/module.h>
#include <linux/netdevice.h>

static int f1test_get_link_ksettings(struct net_device *dev,
				     struct ethtool_link_ksettings *cmd)
{
	cmd->base.speed = SPEED_10000;
	cmd->base.duplex = DUPLEX_FULL;
	cmd->base.autoneg = AUTONEG_DISABLE;
	cmd->base.port = PORT_MII;
	cmd->base.transceiver = XCVR_INTERNAL;

	/* Bits used by the userspace harness to check mask placement. */
	__set_bit(ETHTOOL_LINK_MODE_10000baseT_Full_BIT,
		  cmd->link_modes.supported);
	__set_bit(ETHTOOL_LINK_MODE_1000baseT_Full_BIT,
		  cmd->link_modes.advertising);
	__set_bit(ETHTOOL_LINK_MODE_10000baseT_Full_BIT,
		  cmd->link_modes.lp_advertising);
	/* Post-v5.6.3 bit (74): must not appear in the 3-word reply. */
	__set_bit(74, cmd->link_modes.supported);
	return 0;
}

static const struct ethtool_ops f1test_ethtool_ops = {
	.get_link_ksettings	= f1test_get_link_ksettings,
};

/* register_netdevice() dereferences dev->netdev_ops unconditionally. */
static const struct net_device_ops f1test_netdev_ops = {
};

static void f1test_setup(struct net_device *dev)
{
	ether_setup(dev);
	dev->netdev_ops = &f1test_netdev_ops;
	dev->ethtool_ops = &f1test_ethtool_ops;
}

static struct net_device *f1test_dev;

static int __init f1test_init(void)
{
	int ret;

	f1test_dev = alloc_netdev(0, "f1test%d", NET_NAME_ENUM, f1test_setup);
	if (!f1test_dev)
		return -ENOMEM;
	ret = register_netdev(f1test_dev);
	if (ret) {
		free_netdev(f1test_dev);
		f1test_dev = NULL;
		return ret;
	}
	pr_info("f1test: registered %s\n", f1test_dev->name);
	return 0;
}

static void __exit f1test_exit(void)
{
	if (f1test_dev) {
		unregister_netdev(f1test_dev);
		free_netdev(f1test_dev);
	}
}

module_init(f1test_init);
module_exit(f1test_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("F1 ethtool 5.6-dialect QEMU harness");
