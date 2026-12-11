# E12 我方 en7581_fp 后端现状（work/fwdfast_kmod/en7581_fp_work_lag）

## 12.1 switch_type 注册：id 51 / 单一实例（en7581_main.c:796, en7581_switch_ops.c:311）
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_main.c:796:	register_switch_type(&en7581_switch_type);
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_main.c:800:		unregister_switch_type(&en7581_switch_type);
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_main.c:807:		EN7581_SWITCH_TYPE_ID);
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_main.c:814:	unregister_switch_type(&en7581_switch_type);
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_fp.h:70:#define EN7581_SWITCH_TYPE_ID		51

## 12.2 read/write ops 仅映射 GSW 窗口（0x1fb58000, 0x8000 字节）
287:static int en7581_ops_read(struct switch_mac *mac, u32 reg)
288-{
289-	return en7581_gsw_reg_read(mac, reg);
290-}
291-
292-static int en7581_ops_write(struct switch_mac *mac, u32 reg, u32 val)
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:289:	 * 0x6000-0x6fff are refused by gsw_valid_off()/the probe first.
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:308: * gsw_valid_off - may the register ioctl path touch @off?
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:316:static inline bool gsw_valid_off(struct en7581_fp *fp, u32 off)
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:341:	return (off <= EN7581_GSW_REG_MAX) && !(off & 3) &&
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:2124: * aperture (EN7581_GSW_REG_MAX 0x7ffc) and outside the guarded Port 6
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:2126: * gsw_valid_off() admit both.
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:3016:	 * Explicit Scheduler-aperture guard: do not rely on gsw_valid_off()
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:3095:	if (!gsw_valid_off(fp, reg))
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:3110:	if (!gsw_valid_off(fp, reg))
/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag/en7581_gsw.c:3116:	 * gsw_valid_off(); refusing the write here leaves reads intact.

## 12.3 主 port 模型来自 DT switch 节点：现有 port@2/3/4/6（lan2/lan3/lan4/CPU）
   DTS: fwdfast_kmod/realdevice_merge/staging/en7581-xg-040g-md-fp-p0.dtb
   switch@1fb58000 compatible rb,switch-mt7531ae; port@2/3/4 + port@6(ethernet=<GDM1>)

## 12.4 GDM/PON netdev（eth0/eth1/eth5）没有私有 ioctl / ethtool stats
673:static const struct net_device_ops en7581_dp_eth0_netdev_ops = {
674-	.ndo_open		= en7581_dp_gdm_open,
675-	.ndo_stop		= en7581_dp_gdm_stop,
676-	.ndo_start_xmit		= en7581_dp_gdm1_start_xmit,
677-	.ndo_fast_path_xmit	= en7581_tx_fast,
678-	.ndo_xmit_commit	= en7581_tx_commit,
679-	.ndo_change_l2mtu	= en7581_dp_gdm_change_l2mtu,
680-	.ndo_set_mac_address	= en7581_dp_gdm_set_mac_address,
681-	.ndo_validate_addr	= eth_validate_addr,
682-	.ndo_get_stats64	= fast_path_get_stats64,
683-};
684-
685-static const struct net_device_ops en7581_dp_eth1_netdev_ops = {
--
825:			  &en7581_dp_eth0_netdev_ops;
826-	dev->ethtool_ops = gdm_id == EN7581_GDM4_IDX ?
685:static const struct net_device_ops en7581_dp_eth1_netdev_ops = {
686-	.ndo_open		= en7581_dp_gdm_open,
687-	.ndo_stop		= en7581_dp_gdm_stop,
688-	.ndo_start_xmit		= en7581_dp_gdm4_start_xmit,
689-	.ndo_fast_path_xmit	= en7581_dp_gdm4_xmit_fast,
690-	.ndo_xmit_commit	= en7581_tx_commit,
691-	.ndo_change_l2mtu	= en7581_dp_gdm_change_l2mtu,
692-	.ndo_set_mac_address	= en7581_dp_gdm_set_mac_address,
693-	.ndo_validate_addr	= eth_validate_addr,
694-	.ndo_get_stats64	= fast_path_get_stats64,
695-};
696-
697-/* -------------------------------------------------------- commit purge */
--
824:			  &en7581_dp_eth1_netdev_ops :
825-			  &en7581_dp_eth0_netdev_ops;
523:static const struct ethtool_ops en7581_dp_eth0_ethtool_ops = {
524-	.get_drvinfo		= en7581_dp_gdm_get_drvinfo,
525-	.get_link		= ethtool_op_get_link,
526-	.get_link_ksettings	= en7581_dp_gdm1_get_link_ksettings,
527-};
528-
529:static const struct ethtool_ops en7581_dp_eth1_ethtool_ops = {
530-	.get_drvinfo		= en7581_dp_gdm_get_drvinfo,
531-	.get_link		= ethtool_op_get_link,
532-	.get_link_ksettings	= en7581_dp_gdm_get_link_ksettings,
533-	.set_link_ksettings	= en7581_dp_gdm_set_link_ksettings,
534-};
535-
--
827:			   &en7581_dp_eth1_ethtool_ops :
828:			   &en7581_dp_eth0_ethtool_ops;
829-	dev->l2mtu = fp->master && fp->master->l2mtu >= 68 ?
830-		     fp->master->l2mtu : EN7581_DEFAULT_L2MTU;
831-	/* Keep the stack MTU within the L2 limit this device programs. */
832-	dev->max_mtu = dev->l2mtu;

## 12.5 已有 GDM 硬件 MIB 寄存器定义（未接入 0x89f8 路径）
207:#define REG_FE_GDM_MIB_CFG(_n)		(GDM_BASE(_n) + 0xf4)
214:#define REG_FE_GDM_TX_OK_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x104)
230:#define REG_FE_GDM_RX_OK_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x148)
231:#define REG_FE_GDM_RX_FC_DROP_CNT(_n)		(GDM_BASE(_n) + 0x14c)
232:#define REG_FE_GDM_RX_RC_DROP_CNT(_n)		(GDM_BASE(_n) + 0x150)
233:#define REG_FE_GDM_RX_OVERFLOW_DROP_CNT(_n)	(GDM_BASE(_n) + 0x154)
234:#define REG_FE_GDM_RX_ERROR_DROP_CNT(_n)	(GDM_BASE(_n) + 0x158)
235:#define REG_FE_GDM_RX_OK_BYTE_CNT_L(_n)		(GDM_BASE(_n) + 0x15c)
236:#define REG_FE_GDM_RX_ETH_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x160)
237:#define REG_FE_GDM_RX_ETH_BYTE_CNT_L(_n)	(GDM_BASE(_n) + 0x164)
238:#define REG_FE_GDM_RX_ETH_DROP_CNT(_n)		(GDM_BASE(_n) + 0x168)
239:#define REG_FE_GDM_RX_ETH_BC_CNT(_n)		(GDM_BASE(_n) + 0x16c)
