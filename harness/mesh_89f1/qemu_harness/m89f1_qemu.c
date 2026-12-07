// SPDX-License-Identifier: GPL-2.0
/*
 * m89f1_qemu.c - QEMU-only harness that instantiates one frozen switch port.
 *
 * On the real board the EN7581 backend probes from the DTB and creates
 * switch1 + lanN port netdevs.  Under qemu -M virt there is no EN7581 node,
 * so the backend cannot probe.  This harness uses the frozen switch.ko's
 * exported construction path instead:
 *
 *   alloc_switchdev(index, sizeof(struct switch_mac), 1)  -> master netdev
 *   switch_init_add_overhead(mac, port_map, mac_addr, 0)   -> switch_port_create()
 *
 * The resulting port netdev carries the real frozen net_device_ops, including
 * ndo_siocdevprivate = switch_port_siocdevprivate, so the userspace m89f1 tool
 * exercises the exact handler the board uses.  The master netdev installs the
 * same ndo_siocdevprivate -> switch_ioctl() route as en7581_main.c.
 *
 * This module is a test asset for QEMU pre-validation only; it must NOT be
 * loaded on the real board (it would create a synthetic switch7).
 */
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/netdevice.h>
#include <linux/etherdevice.h>
#include <linux/if.h>
#include <linux/rtnetlink.h>
#include <linux/err.h>
#include "switch.h"

#define M89_PORT_ID	2
#define M89_TYPE_ID	0x29

static int m89_switch_index = 7;
module_param(m89_switch_index, int, 0444);
MODULE_PARM_DESC(m89_switch_index, "switch_index passed to alloc_switchdev (default 7)");

static char *m89_port_name = "";
module_param_named(port, m89_port_name, charp, 0444);
MODULE_PARM_DESC(port, "created port netdev name (read-only output)");

/*
 * All-zero PHY ops: phy_setup() walks ops->base/init and stops at NULL, so
 * the synthetic port never dereferences an unset callback.
 */
static struct switch_phy_ops m89_phy_ops;

static struct switch_type m89_type = {
	.id		= M89_TYPE_ID,
	.tx_reserve	= 0,
	.overhead	= 0,
	.flags		= 0,
	.max_l2mtu	= 1500,
	.phy_ops	= &m89_phy_ops,
};

static struct net_device *m89_master;
static struct switch_mac *m89_mac;

static netdev_tx_t m89_xmit(struct sk_buff *skb, struct net_device *dev)
{
	dev_kfree_skb(skb);
	return NETDEV_TX_OK;
}

/* Mirror en7581_master_siocdevprivate(): master 0x89f1 goes to switch_ioctl(). */
static int m89_siocdevprivate(struct net_device *dev, struct ifreq *ifr,
			      void __user *data, int cmd)
{
	(void)data;	/* identical to ifr->ifr_data */
	return switch_ioctl(dev, ifr, cmd);
}

static int m89_do_ioctl(struct net_device *dev, struct ifreq *ifr, int cmd)
{
	return switch_ioctl(dev, ifr, cmd);
}

static const struct net_device_ops m89_master_ops = {
	.ndo_start_xmit		= m89_xmit,
	.ndo_siocdevprivate	= m89_siocdevprivate,
	.ndo_do_ioctl		= m89_do_ioctl,
};

static int __init m89_init(void)
{
	const u32 port_map[] = { M89_PORT_ID, 0xffffffffu };
	u8 mac_addr[ETH_ALEN] = { 0x02, 0x00, 0x00, 0x00, 0x00, 0x89 };
	struct switch_port *port;
	int ret;

	m89_master = alloc_switchdev(m89_switch_index, sizeof(struct switch_mac), 1);
	if (!m89_master) {
		pr_err("M89F1H alloc_switchdev failed\n");
		return -ENOMEM;
	}
	m89_mac = netdev_priv(m89_master);
	m89_mac->dev = m89_master;
	m89_mac->id = M89_TYPE_ID;
	m89_mac->variant = M89_TYPE_ID;
	m89_mac->tx_buffer_count = 0x800;
	m89_mac->type = &m89_type;
	m89_master->netdev_ops = &m89_master_ops;

	rtnl_lock();
	ret = register_netdevice(m89_master);
	if (!ret)
		ret = switch_init_add_overhead(m89_mac, port_map, mac_addr, 0);
	rtnl_unlock();

	if (ret) {
		pr_err("M89F1H init failed ret=%d\n", ret);
		if (m89_master->reg_state == NETREG_REGISTERED) {
			rtnl_lock();
			unregister_netdevice(m89_master);
			rtnl_unlock();
		}
		free_netdev(m89_master);
		m89_master = NULL;
		m89_mac = NULL;
		return ret;
	}

	port = m89_mac->ports_by_id[M89_PORT_ID];
	if (!port || !port->dev) {
		pr_err("M89F1H port %u missing after init\n", M89_PORT_ID);
		return -ENODEV;
	}

	m89_port_name = port->dev->name;
	pr_info("M89F1H ready master=%s port=%s port_id=%u switch_index=%u\n",
		m89_master->name, port->dev->name, M89_PORT_ID,
		m89_mac->switch_index);
	return 0;
}

static void __exit m89_exit(void)
{
	struct switch_port *port;

	if (!m89_master)
		return;

	rtnl_lock();
	port = m89_mac->ports_by_id[M89_PORT_ID];
	if (port && port->dev) {
		unregister_netdevice(port->dev);
		m89_mac->ports_by_id[M89_PORT_ID] = NULL;
	}
	if (m89_mac->switch_macs.next && m89_mac->switch_macs.prev)
		list_del(&m89_mac->switch_macs);
	if (m89_master->reg_state == NETREG_REGISTERED)
		unregister_netdevice(m89_master);
	rtnl_unlock();

	free_netdev(m89_master);
	m89_master = NULL;
	m89_mac = NULL;
	pr_info("M89F1H removed\n");
}

module_init(m89_init);
module_exit(m89_exit);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("QEMU harness: one frozen switch port for 0x89f1 ABI tests");
MODULE_AUTHOR("XG-040G-MD porting project");
