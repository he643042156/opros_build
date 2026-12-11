# E14 官方 net 统计路径 = ETHTOOL_GSSET_INFO + ETHTOOL_GSTATS（REA 摘录）

- 目标：`/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/net`
  sha256 `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`
- 语料：`work/pseudocode_user/nova__bin__net/functions/`（REA decompile-all，
  Ghidra 12.2，profile 67e3bc83…），以下行号为该语料文件行号。

## E14.1 FUN_00036814 @0x36814 — GSSET_INFO(0x37) 取统计个数，GSTATS(0x1d) 取块

```c
  18	  int iVar3;
  19	  uint __n;
  20	  void *__dest;
  21	  undefined4 local_30;
  22	  undefined1 auStack_2c [4];
  23	  undefined4 local_28;
  24	  undefined4 uStack_24;
  25	  uint local_20;
  26	  
  27	  if (param_2 != 0) {
  28	    __dest = (void *)*param_1;
  29	    iVar3 = param_1[1];
  30	    memset(auStack_2c,0,0x14);
  31	    local_30 = 0x37;
  32	    local_28 = 2;
  33	    uStack_24 = 0;
  34	    iVar1 = FUN_0002b154(param_2,&local_30);
  35	    if (iVar1 == 0) {
  36	      return 0;
  37	    }
  38	    __n = iVar3 - (int)__dest;
  39	    if (local_20 == __n >> 3) {
  40	      iVar1 = -(__n + 0xf & 0xfffffff8);
  41	      memset(auStack_2c + iVar1 + -4,0,__n + 8);
  42	      *(undefined4 *)(auStack_2c + iVar1 + -4) = 0x1d;
  43	      iVar3 = FUN_0002b154(param_2,auStack_2c + iVar1 + -4);
  44	      if (iVar3 == 0) {
  45	        poVar2 = (ostream *)operator<<((ostream *)cout,"SIOCETHTOOL ioctl failed");
  46	        endl(poVar2);
  47	        return 0;
  48	      }
  49	      memcpy(__dest,auStack_2c + iVar1 + 4,__n);
  50	      return iVar3;
  51	    }
  52	  }
```

判读：
- `local_30 = 0x37` = ETHTOOL_GSSET_INFO；`local_28 = 2` = sset_mask 的
  bit1（ETH_SS_STATS）。成功后 `local_20 = data[0]` 为驱动统计个数。
- `__n = param_1[1] - param_1[0]` 为接口统计块字节数；只有
  `local_20 == __n >> 3` 才继续，即**个数必须等于块 u64 数**。
- 随后把栈缓冲首字设为 `0x1d`（ETHTOOL_GSTATS）并再次 `FUN_0002b154`
  （SIOCETHTOOL 0x8946），把 `__n` 字节数据 memcpy 进 `param_1[0]` 指向的块。

## E14.2 FUN_00036914 @0x36914 — 0x3f0 块 → JG Q44c+idx

```c
  16	void FUN_00036914(int *param_1,undefined4 param_2,undefined4 param_3,int param_4,int param_5)
  17	
  18	{
  19	  int iVar1;
  20	  int iVar2;
  21	  uint uVar3;
  22	  uint *puVar4;
  23	  int iVar5;
  24	  int iVar6;
  25	  uint uVar7;
  26	  uint uVar8;
  27	  uint uVar9;
  28	  int iVar10;
  29	  uint *local_38;
  30	  undefined4 local_34;
  31	  undefined4 local_30;
  32	  undefined4 uStack_2c;
  33	  
  34	  iVar1 = FUN_00036814();
  35	  if (iVar1 != 0) {
  36	    uVar7 = 0;
  37	    param_4 = param_4 * 0x3f0;
  38	    iVar1 = param_4;
  39	    do {
  40	      uVar9 = uVar7 & 0x3f;
  41	      iVar5 = *param_1 + (uVar7 >> 6) * 8;
  42	      uVar3 = *(uint *)(iVar5 + param_4 + 4);
  43	      if (((*(uint *)(iVar5 + param_4) >> uVar9 | uVar3 << (0x20 - uVar9 & 0xff) |
  44	           uVar3 >> (uVar9 - 0x20 & 0xff)) & 1) != 0) {
  45	        if (uVar7 == 0x45) {
  46	          nv::message::operator[]<nv::bool_id>(&local_30,param_3,0x41f);
  47	          FUN_00034d94(&local_30,1);
  48	        }
  49	        local_30 = 0;
  50	        uStack_2c = 0;
  51	        local_38 = (uint *)0x0;
  52	        local_34 = 0;
  53	        FUN_00047e14(&local_38,param_5,&local_30);
  54	        iVar10 = param_1[2];
  55	        iVar5 = iVar10 + iVar1;
  56	        iVar6 = param_1[3];
  57	        iVar2 = *param_1 + iVar1;
  58	        puVar4 = local_38;
  59	        while( true ) {
  60	          if (puVar4 == local_38 + param_5 * 2) break;
  61	          uVar3 = *(uint *)(iVar2 + 0x10);
  62	          uVar9 = *(uint *)(iVar2 + 0x14);
  63	          *puVar4 = uVar3;
  64	          puVar4[1] = uVar9;
  65	          if (iVar10 != iVar6) {
  66	            uVar8 = *(uint *)(iVar5 + 0x10);
  67	            puVar4[1] = uVar9 - (*(int *)(iVar5 + 0x14) + (uint)(uVar3 < uVar8));
  68	            *puVar4 = uVar3 - uVar8;
  69	          }
  70	          iVar2 = iVar2 + 0x3f0;
  71	          iVar5 = iVar5 + 0x3f0;
  72	          puVar4 = puVar4 + 2;
  73	        }
  74	        nv::message::operator[]<nv::u64_array_id>(&local_30,param_3,uVar7 + 0x44c);
  75	        nv::message::insert<nv::u64_array_id>(&local_30,uStack_2c,&local_38);
  76	        FUN_00047878(&local_38);
```

判读：
- 组跨度 `0x3f0`；`param_4 * 0x3f0` 选择组（stat group）。
- 有效位：`params[0]` 起两块 u64 flags，位 `uVar7`（0..0x7b = 124）。
- 值：组基址 + `0x10 + idx*8`（先 flags[2] 共 16 字节，再 124 个 u64）。
- 插入 id = `idx + 0x44c`（四类 u64_array）：正好对应 JG v18 的
  Q44c..Q4c7 家族（Q45c=Rx Bytes=idx16、Q469=Tx Bytes=idx29、
  Q478=Rx Packets=idx44、Q480=Tx Packets=idx52）。

## E14.3 FUN_000445a8 @0x445a8 — 每接口 get，请求掩码 bit3(0x8) 才取统计

```c
  40	  uint local_38;
  41	  undefined2 local_34;
  42	  undefined1 local_32;
  43	  
  44	  nv::message::message(param_1);
  45	  pmVar4 = param_1;
  46	  if ((param_3 & 8) != 0) {
  47	    pmVar4 = (message *)(param_2 + 0x16c);
  48	    FUN_00036914(pmVar4,*(undefined4 *)(param_2 + 0x10),param_1,0);
  49	  }
  50	  if (((((param_3 & 0x10000) != 0) && (pmVar4 = (message *)FUN_0002c260(), pmVar4 != (message *)0x0)
```

`param_2 + 0x16c` 即接口自带的 0x3f0 统计块；`param_3 & 8` 为客户端
请求统计位。该函数由泛型接口 get 分发器 `FUN_00045750@0x45750` 调用
（`FUN_000445a8(&msg, param_2[0x67], param_3)`），故**对任何 ethernet
接口都适用**，不要求接口属于 switch 端口表。

## E14.4 FUN_00041dd0 @0x41dd0 L94-95 — 每个接口在初始化时分配 1 个 0x3f0 槽

```c
  92	  }
  93	  FUN_00036674(*(int *)(DAT_001d369c + 0x6ec) + 0x1c,param_1 + 0x70);
  94	  if (*(int *)(param_1 + 0x16c) == *(int *)(param_1 + 0x170)) {
  95	    FUN_00049804(param_1 + 0x16c,1);
  96	  }
```

`FUN_00049804(vector, 1)` 以元素大小 0x3f0 扩容（见 FUN_00049804
`FUN_00021bbc(...,0x3f0)`），说明 0x3f0 块对每个接口都存在，不是
switch 端口专有。

## E14.5 FUN_0004accc case 0x3e9 — 统计刷新走 FUN_000368f0 → FUN_00036814

```c
 250	    goto LAB_0004b01c;
 251	  }
 252	  switch(iVar7) {
 253	  case 0x3e9:
 254	    FUN_000368f0(iVar19 + 0x16c,*(undefined4 *)(iVar19 + 0x10));
 255	    break;
 256	  case 0x3ea:
 257	    pcVar21 = (code *)nv::message::get<nv::u32_id>(param_3,0x2706);
 258	    pcVar8 = (code *)nv::message::get<nv::u32_id>(param_3,0x2707,0xffffffff);
```

`FUN_000368f0(iface+0x16c, iface+0x10)` 先做 GSSET_INFO/GSTATS 填充
当前块，再把当前块拷贝到 previous 块（FUN_000498f0(param_1+8,param_1)），
下一轮 get 时 FUN_00036914 用 previous 求增量。

## E14.6 内核侧对应 ABI（冻结 switch.ko 源码）

```c
   427	
   428	/* ------------------------------------------------------ master ethtool ops */
   429	
   430	/*
   431	 * switch_get_sset_count - vendor 0x100bc8 (exported).
   432	 *
   433	 * String set 0 is the single "flags" pseudo statistic; set 1 is either the
   434	 * backend's group_count * 252 entries or the 126-entry fixed block when no
   435	 * switch type has been bound yet.
   436	 */
   437	int switch_get_sset_count(struct net_device *dev, int sset)
   438	{
   439		struct switch_mac *mac = netdev_priv(dev);
   440	
   441		if (sset == 0)
   442			return 1;
   443		if (sset != 1)
   444			return -EOPNOTSUPP;
   445	
...
   453	 * switch_get_ethtool_stats - vendor 0x100e00 (exported).
   454	 *
   455	 * Without a type, copy the single 0x3f0-byte region block.  With a type,
   456	 * run the backend update hook when the mac is linked and the hook exists,
   457	 * then copy all stat_region blocks followed by all stat_values blocks.
   458	 */
   459	void switch_get_ethtool_stats(struct net_device *dev,
   460				      struct ethtool_stats *stats, u64 *data)
   461	{
   462		struct switch_mac *mac = netdev_priv(dev);
   463		size_t n;
   464	
   465		(void)stats;
   466		if (!data)
   467			return;
   468	
   469		if (!mac->type) {
   470			memcpy(data, mac->stat_region, 0x3f0);
   471			return;
   472		}
   473	
   474		if (mac->switch_macs.prev && mac->type->update_stats)
   475			mac->type->update_stats(mac);
   476	
   477		if (!mac->type) {
   478			memcpy(data, mac->stat_region, 0x3f0);
   479			return;
   480		}
   481	
   482		n = (size_t)mac->stat_group_count * 0x3f0;
   483		memcpy(data, mac->stat_region, n);
   484		memcpy((u8 *)data + (size_t)mac->stat_group_count * 0x7e * sizeof(u64),
   485		       mac->stat_values, n);
   486	}
   487	EXPORT_SYMBOL(switch_get_ethtool_stats);
...
  1574	/* switch_port_get_sset_count - vendor 0x1009b0. */
  1575	int switch_port_get_sset_count(struct net_device *dev, int sset)
  1576	{
  1577		(void)dev;
  1578		return sset == 0 ? 1 : 0x7e;
  1579	}
  1580	
  1581	/* switch_port_get_strings - vendor 0x1016a0. */
  1582	void switch_port_get_strings(struct net_device *dev, u32 stringset, u8 *data)
  1583	{
  1584		struct switch_port *port = netdev_priv(dev);
  1585	
  1586		if (stringset != 1)
  1587			return;
  1588	
  1589		switch_stat_block_names(data, port->queue_bitmap);
  1590	}
  1591	
  1592	/*
```

`switch_port_get_sset_count()` 对 ETH_SS_STATS 返回 `0x7e`(126)；端口
`switch_port_get_ethtool_stats()` 拷贝 0x3f0 字节块
`{ u64 flags[2]; u64 value[124]; }`。lan2/lan3/lan4 有统计即因它们实现了
这一 ABI；ether2/ether3/pon1 原状没有实现 → GSSET_INFO 失败 → 空列。
