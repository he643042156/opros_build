# E13 硬件事实：EN7581 GDM MAC 的 MIB 计数器（上游 airoha_eth 驱动，6.18.60 树）
# 文件: ros-kernel/linux-6.18.60/drivers/net/ethernet/airoha/airoha_eth.c

## 13.1 GDM3/GDM4 MIB split 使能
  655		airoha_fe_set(eth, REG_GDM_FWD_CFG(AIROHA_GDM3_IDX),
  656			      GDM_PAD_EN_MASK | GDM_STRIP_CRC_MASK);
  657		airoha_fe_set(eth, REG_GDM_FWD_CFG(AIROHA_GDM4_IDX),
  658			      GDM_PAD_EN_MASK | GDM_STRIP_CRC_MASK);
  659	
  660		/* Enable split for MIB counters for GDM3 and GDM4 */
  661		airoha_fe_set(eth, REG_FE_GDM_MIB_CFG(AIROHA_GDM3_IDX),
  662			      FE_GDM_TX_MIB_SPLIT_EN_MASK |
  663			      FE_GDM_RX_MIB_SPLIT_EN_MASK);
  664		airoha_fe_set(eth, REG_FE_GDM_MIB_CFG(AIROHA_GDM4_IDX),
  665			      FE_GDM_TX_MIB_SPLIT_EN_MASK |
  666			      FE_GDM_RX_MIB_SPLIT_EN_MASK);
  667	
  668		airoha_fe_crsn_qsel_init(eth);
  669	
  670		airoha_fe_clear(eth, REG_FE_CPORT_CFG, FE_CPORT_QUEUE_XFC_MASK);

## 13.2 airoha_update_hw_stats(): 每 GDM 读 MIB（TX/RX OK packets/bytes、drop、BC/MC、长度桶）
 2114	static void airoha_update_hw_stats(struct airoha_gdm_dev *dev)
 2115	{
 2116		struct airoha_gdm_port *port = dev->port;
 2117		struct airoha_eth *eth = dev->eth;
 2118		u32 val, i = 0;
 2119		u64 data;
 2120	
 2121		spin_lock(&port->lock);
 2122	
 2123		/* Read relevant MIB for GDM with multiple port attached */
 2124		if (port->id == AIROHA_GDM3_IDX || port->id == AIROHA_GDM4_IDX)
 2125			airoha_fe_rmw(eth, REG_FE_GDM_MIB_CFG(port->id),
 2126				      FE_TX_MIB_ID_MASK | FE_RX_MIB_ID_MASK,
 2127				      FIELD_PREP(FE_TX_MIB_ID_MASK, dev->nbq) |
 2128				      FIELD_PREP(FE_RX_MIB_ID_MASK, dev->nbq));
 2129	
 2130		u64_stats_update_begin(&dev->stats.syncp);
 2131	
 2132		/* TX - 64-bit H+L registers: hw accumulates the total, read directly.
 2133		 * Use local variable to prevent readers from seeing intermediate values.
 2134		 * Clamp to prevent regression from torn reads between H and L.
 2135		 */
 2136		val = airoha_fe_rr(eth, REG_FE_GDM_TX_OK_PKT_CNT_H(port->id));
 2137		data = (u64)val << 32;
 2138		val = airoha_fe_rr(eth, REG_FE_GDM_TX_OK_PKT_CNT_L(port->id));
 2139		data += val;
 2140		dev->stats.tx_ok_pkts = max(data, dev->stats.tx_ok_pkts);
 2141	
 2142		val = airoha_fe_rr(eth, REG_FE_GDM_TX_OK_BYTE_CNT_H(port->id));
 2143		data = (u64)val << 32;
 2144		val = airoha_fe_rr(eth, REG_FE_GDM_TX_OK_BYTE_CNT_L(port->id));
 2145		data += val;

## 13.3 寄存器定义 airoha_regs.h（GDM_BASE(n)+0x0f0/0x0f4；+0x104.. 计数器块），共 59 个 REG_FE_GDM_*
  178	#define FE_CPORT_PORT_XFC_MASK		BIT(25)
  179	#define FE_CPORT_QUEUE_XFC_MASK		BIT(24)
  180	
  181	#define REG_FE_GDM_MIB_CLEAR(_n)	(GDM_BASE(_n) + 0xf0)
  182	#define FE_GDM_MIB_RX_CLEAR_MASK	BIT(1)
  183	#define FE_GDM_MIB_TX_CLEAR_MASK	BIT(0)
  184	
  185	#define REG_FE_GDM_MIB_CFG(_n)		(GDM_BASE(_n) + 0xf4)
  186	#define FE_STRICT_RFC2819_MODE_MASK	BIT(31)
  187	#define FE_GDM_TX_MIB_SPLIT_EN_MASK	BIT(17)
  188	#define FE_GDM_RX_MIB_SPLIT_EN_MASK	BIT(16)
  189	#define FE_TX_MIB_ID_MASK		GENMASK(15, 8)
  190	#define FE_RX_MIB_ID_MASK		GENMASK(7, 0)
  191	
  192	#define REG_FE_GDM_TX_OK_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x104)
  193	#define REG_FE_GDM_TX_OK_BYTE_CNT_L(_n)		(GDM_BASE(_n) + 0x10c)
  194	#define REG_FE_GDM_TX_ETH_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x110)
  195	#define REG_FE_GDM_TX_ETH_BYTE_CNT_L(_n)	(GDM_BASE(_n) + 0x114)
  196	#define REG_FE_GDM_TX_ETH_DROP_CNT(_n)		(GDM_BASE(_n) + 0x118)
  197	#define REG_FE_GDM_TX_ETH_BC_CNT(_n)		(GDM_BASE(_n) + 0x11c)
  198	#define REG_FE_GDM_TX_ETH_MC_CNT(_n)		(GDM_BASE(_n) + 0x120)
  199	#define REG_FE_GDM_TX_ETH_RUNT_CNT(_n)		(GDM_BASE(_n) + 0x124)
  200	#define REG_FE_GDM_TX_ETH_LONG_CNT(_n)		(GDM_BASE(_n) + 0x128)
  201	#define REG_FE_GDM_TX_ETH_E64_CNT_L(_n)		(GDM_BASE(_n) + 0x12c)
  202	#define REG_FE_GDM_TX_ETH_L64_CNT_L(_n)		(GDM_BASE(_n) + 0x130)
  203	#define REG_FE_GDM_TX_ETH_L127_CNT_L(_n)	(GDM_BASE(_n) + 0x134)
  204	#define REG_FE_GDM_TX_ETH_L255_CNT_L(_n)	(GDM_BASE(_n) + 0x138)
  205	#define REG_FE_GDM_TX_ETH_L511_CNT_L(_n)	(GDM_BASE(_n) + 0x13c)
  206	#define REG_FE_GDM_TX_ETH_L1023_CNT_L(_n)	(GDM_BASE(_n) + 0x140)
  207	
  208	#define REG_FE_GDM_RX_OK_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x148)
  209	#define REG_FE_GDM_RX_FC_DROP_CNT(_n)		(GDM_BASE(_n) + 0x14c)
  210	#define REG_FE_GDM_RX_RC_DROP_CNT(_n)		(GDM_BASE(_n) + 0x150)
  211	#define REG_FE_GDM_RX_OVERFLOW_DROP_CNT(_n)	(GDM_BASE(_n) + 0x154)
  212	#define REG_FE_GDM_RX_ERROR_DROP_CNT(_n)	(GDM_BASE(_n) + 0x158)
  213	#define REG_FE_GDM_RX_OK_BYTE_CNT_L(_n)		(GDM_BASE(_n) + 0x15c)
  214	#define REG_FE_GDM_RX_ETH_PKT_CNT_L(_n)		(GDM_BASE(_n) + 0x160)
  215	#define REG_FE_GDM_RX_ETH_BYTE_CNT_L(_n)	(GDM_BASE(_n) + 0x164)
  216	#define REG_FE_GDM_RX_ETH_DROP_CNT(_n)		(GDM_BASE(_n) + 0x168)
  217	#define REG_FE_GDM_RX_ETH_BC_CNT(_n)		(GDM_BASE(_n) + 0x16c)
  218	#define REG_FE_GDM_RX_ETH_MC_CNT(_n)		(GDM_BASE(_n) + 0x170)
  219	#define REG_FE_GDM_RX_ETH_CRC_ERR_CNT(_n)	(GDM_BASE(_n) + 0x174)
  220	#define REG_FE_GDM_RX_ETH_FRAG_CNT(_n)		(GDM_BASE(_n) + 0x178)
  221	#define REG_FE_GDM_RX_ETH_JABBER_CNT(_n)	(GDM_BASE(_n) + 0x17c)
  222	#define REG_FE_GDM_RX_ETH_RUNT_CNT(_n)		(GDM_BASE(_n) + 0x180)
  223	#define REG_FE_GDM_RX_ETH_LONG_CNT(_n)		(GDM_BASE(_n) + 0x184)
  224	#define REG_FE_GDM_RX_ETH_E64_CNT_L(_n)		(GDM_BASE(_n) + 0x188)
  225	#define REG_FE_GDM_RX_ETH_L64_CNT_L(_n)		(GDM_BASE(_n) + 0x18c)
  226	#define REG_FE_GDM_RX_ETH_L127_CNT_L(_n)	(GDM_BASE(_n) + 0x190)
  227	#define REG_FE_GDM_RX_ETH_L255_CNT_L(_n)	(GDM_BASE(_n) + 0x194)
  228	#define REG_FE_GDM_RX_ETH_L511_CNT_L(_n)	(GDM_BASE(_n) + 0x198)
  229	#define REG_FE_GDM_RX_ETH_L1023_CNT_L(_n)	(GDM_BASE(_n) + 0x19c)
  230	
  231	#define REG_GDM_SRC_PORT_SET(_n)		(GDM_BASE(_n) + 0x23c)
  232	#define GDM_SPORT_OFF2_MASK			GENMASK(19, 16)
