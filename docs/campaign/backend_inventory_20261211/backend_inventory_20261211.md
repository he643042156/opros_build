# XG-040G-MD 设备后端现状盘点 — 用户态消费的内核契约面 × 实现状态（2026-12-11）

- 文档 ID：`XG040G-BACKEND-INVENTORY-20261211`
- 角色：盘点/汇总子代理（research-only；未改代码、未提交、未重启板卡）
- 生成时间：2026-12-11 11:0x CST（服务器时间）
- 平台：Nokia XG-040G-MD（Airoha EN7581）+ 官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60 `#151`
- 板卡基线：**RUNNING Boot #82**（`Linux 6.18.60 #151 SMP Thu Dec 10 23:32:22 CST 2026 aarch64`；只读探针于 10:2x 完成，随后单飞锁被 slab 采样波持有，已按 R-06 退避）
- 规则：R-01（官方二进制为准）、R-02（必要并集）、R-04（Marvell 永久跳过）、R-06（单飞）、R-10（证据/负结果保留）、S-2（中文交付）、S-5（QEMU 先验）、S-10（未知先 REA）
- 边界：并行波次 **S-11 以太网统计**（staging `ethstats_s11_20261211`）、**IGMP B4**（staging `igmp_b4_closure_20261211`）、**slab drift**（staging `slab_drift_20261211`）均在飞；本报告只按 staging 目录名引用，不深读其进行中文件。官方 RB5009 模型侧由并行波次负责，本报告不重复。

---

## 0. 结论摘要

### 0.1 契约面数量（仅统计本报告 §2 的 A 表；A 表 67 行每行一个契约面）

| 状态 | 数量 | 含义 |
|---|---:|---|
| **IMPLEMENTED** | **48** | 已实现且至少 QEMU/板级机器门或真机 PROVEN 之一 |
| **PARTIAL** | **6** | 主体已实现，存在具名残留（用户态注入未行使、物理目视、低频观察项等） |
| **IN-FLIGHT** | **3** | 专属波次正在实现/验证（IGMP B4、S-11 ETHSTATS、slab drift） |
| **ABSENT-ON-PURPOSE** | **7** | 按官方语义/冻结面/范围纪律**故意不实现**，不得在 RB5009 矩阵中计为缺口 |
| **ENV-BLOCKED** | **3** | 实现已到位或被环境阻断（无 OLT、官方应用表为空、UBI image_seq 决策门） |
| **合计** | **67** | — |

### 0.2 交换机后端一句话

`switch_type` 45 槽：**37 filled + 8 NULL**。8 个 NULL 全部为设计性/死代码（`set_isolation`、`set_mac_address`、`set_bridge`、`flush_vlan`、`self_test`、`ioctl`、`reserved_1a0`、`reserved_1a8`）。`fdb_get` 已实现并真机 PROVEN（Boot #28 G5 28/28），`+0x1a0/+0x1a8` 已由 S3 裁定为冻结核永不调度（填槽=死代码）。注册模型为 49 个 `EXPORT_SYMBOL` 的零冻结改动外挂。

### 0.3 今日三条必须写入矩阵口径的更正

1. **S-11 ETHSTATS（2026-12-11 10:27 ledger 行 `XG040G-ETHSTATS-S11`）推翻 IFACE-F3 的旧结论**：官方 net 7.26beta7 确实逐接口消费 `ETHTOOL_GSSET_INFO(0x37)+ETHTOOL_GSTATS(0x1d)` 的 0x3f0 字节统计块（`FUN_00036814@0x36814`/`FUN_00036914@0x36914`；旧 “12/12 SIOCETHTOOL 无 GSTATS/GSTRINGS” 枚举遗漏该函数）。因此 F3 的“非 GSW 口无官方统计路径”不再成立；我方 GDM/PON 统计实现（`en7581_ethstats.c`，126 值块 / 31 槽 GDM MIB 映射）已构建 `#151 en7581_fp.ko=66403c48…`，**Boot #83 待排期**。
2. **IGMP Q-USER-1（10:06 PASS）**：官方 bridge2 订阅 RTNLGRP_BRIGMP(34) 的唯一站点受 **mlag-peer-port 配置**门控（`FUN_00030490` 校验；`mlag-peer-port=none` 时 “no peer port info” 失败）。B4 四拓扑均 none，故官方用户态组 34 订阅未发生——契约 §4.1 需将组 34 修订为 **MLAG 专属消费路径**，不是普通桥/igmp-snooping 通用行为。
3. **TGKOM-GROW（10:00 PASS）**：官方 `skb_bin_update_max_len` 的 close→set class→per-CPU rebuild→open bounce 指令级对齐已完成；QEMU 正/负控通过；packet_hook 源码已改（`001dce89`）但**未提交**（主 agent 持有），本波未做板级专项。

### 0.4 板卡运行时快照（只读，10:2x）

- 内核 `#151`；`/proc/modules` = **65**（64 boot + `traffic_gen` 按需）；0 次本波写入。
- 接口：`eth0..eth5`、`omci0`、`oam0`、`switch0`、`tunnel`、`fp_rps`、`imq0..imq23`。
- PON 用户态：`/nova/bin/pon-provider` pid 1024、`airoha-pond --line line0` pid 1157；`/sys/class/net/eth5/xpon/*`（serial_number/active_serial_number/registration_id/data_path/service_ready/frontend/omci_msk）齐备。
- `/sys/class/leds` 仅 `en7581-gsw:0f:green:lan-1`（无 pon/eth5 LED class 设备）；`/sys/class/thermal` 可用（zone0 60.3 °C）。
- 平台门：`/proc/net/arpn` 6 列（state 0x2）、`/sys/kernel/boot_part_size=0`、`/sys/class/mtd/mtd0/written_sectors=0`。
- 模块清单含 G01–G20 交付模块（appmark、pptp、sstp、xt_*、sch_pcq/sfq/red、agr、ros_prov、PON 三模块等）；无 `sch_rate`、无 `nf_reject_ipv4/6`（后者 built-in，旧文件未加载）。

---

## 1. 证据源与口径

本报告只做合并，不重新推导。主证据源：

| 源 | 路径 | SHA-256（本日重算） |
|---|---|---|
| 台账（1538 行，尾部 12-10 晚—12-11） | `/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/ledger/results.jsonl` | 逐行动态，勿固定哈希 |
| 用户态契约缺口审计（122/122 ELF） | `.../staging/wp12/pon_campaign/userspace_contract_gap_audit_20261210.md` | `aab07f09e6a61f1914cdbfc96bc4a4aa32eed61a8ccf47e72f698cd2ac951d96` |
| 缺口台账 G01-G20/K01-K10/N01-N18 | `.../userspace_contract_gap_audit_20261210_work/crosscheck/gap_ledger.tsv` | `c2eebd40b4a741a9d7a2f2c25a88fd5c1d1d52639a963973c3164902c48be4f7` |
| GAP-FIX 集成闭环 | `.../pon_campaign/gapfix_integ_20261210.md` | `82487d4aada24dad1d07dc8fb9d96131a3054fa09d21e09eace75fc848715663` |
| 最终验收（Boot #75–#80） | `.../pon_campaign/final_acceptance_20261210.md` | `5c6e16c0b85b8656f430562619fa5030cad36568f54427ed30ff173bbee8bb43` |
| 交换机能力矩阵 | `git/opros_build/docs/SWITCH_OFFLOAD_CAPABILITY_MATRIX.md` | `a58abb4e233f04f1ce09a161b3d2158ae25c997d872e4d253b6b171e7a62a673` |
| Switch 契约清单 | `.../staging/wp12/switch/wp12s_switch_contract_inventory.md` | `8253a2cbbd6d71ac4a7ee4687d0ddc0e3611b453e9ca2d57a39742e7ffea7e3f` |
| 45 槽盘点/注册模型 | `.../switch/wp12u_source_gap_build_harness.md` | `cde085895b54ca4dc0e4e795fed5138afa0ab212833218dc5e970c4fdcebb29f` |
| fdb_get 实现 + S3 裁决 | `.../switch/wp12v_switch_backend_impl.md` | `67791173f00772de4162ce7c451bcd05ca08038dfe7b3c30dd5672587a59e942` |
| C5 FDB dump | `.../switch/wp12c5_fdb_dump_impl.md` | `06bbe308aded59a5905c48468e0745fc02a04c4e9b316e5a0fe2bf832ec5e587` |
| C6 FDB 删除 | `.../switch/wp12c6_fdb_delete.md` | `8b913d389b163ed0b6936516310441d3dd02d09f4e1f599eb64525f7e5317588` |
| C19 LAG | `.../switch/wp12c19_lag_impl.md` | `b77ded0cd2313ff46d030f846dad5b9896adf2ae7973667b944b040484dc3473` |
| Boot #38 板级证据 | `git/opros_build/docs/board/reports/board21_wp12c38/wp12c38_board38_report.md` | `e19517171e52de1fa0f0711a112ca389044bd89232779d9e8adec0b69b85cdb0` |
| Boot #26–#33 G5 证据 | `git/opros_build/docs/board/reports/board17_wp12y/wp12y_board26_report.md` | `54cddd206534e76d178c628ec14a2599277f079568b70148e87cc1ab0cf5b7de` |
| PON Phase B 修复 | `.../pon_campaign/phaseb_fix_20261207.md` | `17e4bf310d565791da7ce053a4e7da4f3a4455c22ee5cc52412c05e0e38d501e` |
| PON Phase B 实施 | `.../pon_campaign/phaseb_impl_20261207.md` | `c476ed187f1ed01785acdfa2ac5c7d3ccf8d5a274b5c410b918d5d55c9bceeec` |
| 接口状态诊断 | `.../pon_campaign/iface_status_diagnosis_20261210.md` | `132bda12ccab77163bd1df82a0c48eccba4bb291e3b6742fc95bdaecfe95a366` |
| 接口状态修复（F1/F2） | `.../pon_campaign/iface_status_fix_20261210.md` | `fa69da13f2c71da62836cb0c58c32543fe2174f6408c842a9b7e4526afbeee6b` |
| GDM 统计官方语义 REA | `.../pon_campaign/gdm_stats_rea_20261211/gdm_stats_rea_20261211.md` | `c35d09478349ab5fb653807d27cf0b5c189b76867075b8e2dfec2c7c95d064a9` |
| WinBox W16-B | `.../pon_campaign/winbox_impl_20261210.md` | `8c0d0867f9978a54041fa024a34fcdc8462b407fae85cacbb05ae574ac5c6b2f` |
| WinBox W16-C | `.../pon_campaign/dialog_polish_20261210.md` | `e9bf482a6ba53c62b2e4b9ea8933cda2cce6e3119cbae49cd1f654b168f2d2a8` |
| 研究状态 | `git/opros_build/docs/RESEARCH-STATE.md` | `d8cd6f3a7043bd0e884385e7873f247a68c0ac83a759e0bbcd694a407726bde8` |

源码基线（**重要更正**）：`en7581_fp` 的权威工作树是 `work/fwdfast_kmod/en7581_fp_work_lag/`，与已提交 `git/opros_dev/modules/en7581_fp/` **逐字节一致**（`en7581_switch_ops.c 93a753be…`、`en7581_gsw.c 0b19e2cf…`、`en7581_dp.c 39c4c897…`、`en7581_main.c 4c90e647…`、`en7581_pon.c 1561e702…`）。任务书点名的 `work/kernel149/modsrc/en7581_fp_work_lag/` 是 #149 前快照：`switch_ops.c/gsw.c` 与权威树一致，但 `dp.c/main.c` 为 **F2 之前**版本（`7f11c4bc…`/`8d2a8d6e…`），不得用于接口状态契约面。S-11 在飞树为 `work/fwdfast_kmod/en7581_fp_ethstats_s11/`（仅按目录名引用）。

---

## 2. (A) 用户态消费者 → 内核契约面 总表

状态口径：IMPLEMENTED = 已实现且 QEMU/板级机器门或真机 PROVEN；PARTIAL = 有具名残留；IN-FLIGHT = 专属波次在飞；ABSENT-ON-PURPOSE = 故意不做；ENV-BLOCKED = 环境阻断。

### 2.1 快路径 / packet_hook（A01–A08）

| ID | 用户态消费者 → 契约 | 我方实现 | 状态 | 证据 |
|---|---|---|---|---|
| A01 | net/vrrp/discover/detnet 等 → NETLINK 27 组 1..6 + `{ifindex,priority}+帧` 注入 | `packet_hook/main.c:733` 创建；`packet_hook.h:29`；`include/fwdfast.h:28` | IMPLEMENTED | gap_ledger N01/N10；control_plane_matrix；Boot #82 模块 Live |
| A02 | net → NETLINK 29 addrlist（40B 记录） | `packet_hook/addrlist.c:46,607` | IMPLEMENTED | gap_ledger N02 |
| A03 | ptp → NETLINK 30 组 1/2 | `packet_hook/ptp.c:55,318` | IMPLEMENTED | gap_ledger N03 |
| A04 | net/log → NETLINK 26 ulog | `packet_hook/log.c:48,264` | IMPLEMENTED | gap_ledger N04 |
| A05 | net → sysfs `fp_allowed`（26 行）+ `fp_*` + `fp_bridge_*` + MPLS 计数 | `packet_hook/main.c:83-245`；`bridge2/fast_path.c`；`mpls_fp/mpls_fp.c` | IMPLEMENTED | gap_ledger N09 |
| A06 | net/sniffer/trafflow/vrrp/traffic_gen/dot1x/ppp 等 → 11 个字符设备 | packet_hook 及各模块 | IMPLEMENTED | gap_ledger N08；板测 `/dev/{appmark,fast_path_rps,fast_path_sniffer,ppp,pptp,sstp,traffic_gen,util}` |
| A07 | net → 隧道管理器 netdev `"tunnel"` + ioctl `0x89f1/0x89f2/0x89f3`（0x58 描述符） | `packet_hook/tunnel.c:941-1125`（add/del/modify + `alloc_netdev`） | IMPLEMENTED | G01；gapfix_integ §7；板测 netdev `tunnel` 存在 |
| A08 | traffic_gen → packet_hook `skb_bin` grow 契约（close→set class→per-CPU rebuild→open bounce） | `packet_hook/skb_bin.c`（工作树 `001dce89`，**未提交**；patch `34838f62…`） | IMPLEMENTED | ledger `XG040G-TGKOM-GROW`（QEMU 正/负控）；板级专项未跑（TGKOM-FIX 的 Boot #81 `/export` 无 65920 跳变） |

### 2.2 交换机 / 桥（A09–A24）

| ID | 用户态消费者 → 契约 | 我方实现 | 状态 | 证据 |
|---|---|---|---|---|
| A09 | net/bridge2/dot1x → NETLINK 31 家族 + `0x89F0/0x89F1/0x89FA` 端口身份 + 对象/事件 | 冻结 `switch_work_c6/switch_port.c:1783,2061`；后端 `en7581_switch_ops.c` | IMPLEMENTED（端口身份；NETLINK31 对芯片为 best-effort，官方实际通道是 ioctl） | gap_ledger N05；wp12s §3.4 |
| A10 | net → `0x89F8/0x89F9` 原始寄存器读/写 | `switch_port.c:2061` 分派 → `en7581_ops_read/write`（`+0x168/+0x170`，ops 源码 287-295） | IMPLEMENTED | gap_ledger N05；wp12s §2.2；矩阵第 20 行 |
| A11 | net → `0x89F2/0x89F3` 端口出口限速（kbit/s）→ ERLCR | `en7581_ops_set_bandwidth`（`+0x48`，源码 282-285） | IMPLEMENTED（真机 PROVEN） | C2 报告；矩阵第 13 行；Boot #36 ERLCR=0x00fa878f |
| A12 | net → `0x89F5` 端口镜像（master/port 两路径） | `en7581_ops_set_mirror/set_mirror_port`（`+0x158/+0x160`） | IMPLEMENTED（真机 PROVEN） | C1；矩阵第 14 行 |
| A13 | net → FDB 写入/删除（`0x89FE sub 8` 私有通道） | `en7581_ops_fdb_set`（`+0x108`） | IMPLEMENTED（Boot #38 34/34） | 矩阵第 9/10 行；board21 报告 |
| A14 | net → `0x89FE sub 11` FDB 单条查询 | `en7581_ops_fdb_get`（`+0x110`；`en7581_gsw_fdb_get`） | IMPLEMENTED（Boot #28 G5 28/28，真实 ATU） | wp12v；board26 §3 |
| A15 | net → `0x89FB/0x89FC` FDB 全表 dump | `en7581_ops_dump/dump2`（`+0x180/+0x188`） | IMPLEMENTED（Boot #38 26/26） | C5；矩阵第 12 行 |
| A16 | bridge2/net → STP/老化/VLAN/MDB/bond 算子 | `en7581_switch_ops.c`：`set_stp +0x90`、`set_aging +0xa0`、`port_flush +0xb0`、`port_add/del_vlan +0xb8/0xc0`、`port_set_vlan_opts +0xc8`、`mdb_set/update/update_mc_flooding +0xd8/0xe0/0xe8`、`bond_* +0xf0/0xf8/0x100` | IMPLEMENTED | C4；矩阵第 4/5/6/7/15/23 行 |
| A17 | net `/interface bonding` → 软件 LAG（官方 mode {1,2,4} 才调 switch） | C19：`bond_count=2` → 1 条 2 口 LAG；mode gate；D-3 release 重开；teardown `lag_port_reprogram` | IMPLEMENTED（软件 LAG 官方 parity；硬件 LAG 不可用声明） | C19；matrix 第 23 行；Boot #40/#41；wp12c19 |
| A18 | bridge2 → switchdev FDB 删除事件（事件类型 `is_add`） | `switch_dev.c` 事件类型修复（C6 唯一冻结改动，S-1 三项在案） | IMPLEMENTED | C6；Boot #38；`wp12c6_fdb_delete.md` |
| A19 | bridge2 → rtnetlink 通知 MDB=26/BRVLAN=33/NEIGH=3 | `bridge2/br_mdb.c:524-564`（RTNLGRP_MDB）等 | IMPLEMENTED | gap_ledger N07 |
| A20 | bridge2 → RTM_NEWIGMP `0x73` 通知（RTNLGRP_BRIGMP=34，嵌套 br_port_msg） | `bridge2/br_mdb.c:1728-1817`（`br_igmp_notify`） | IMPLEMENTED | K01；B2/B3/B5 PASS；ledger `XG040G-BR-IGMP-001` |
| A21 | bridge2 → `(PF_BRIDGE,0x73)` 扁平注入 `br_igmp_add`（attrs 1/2/3） | `bridge2/br_mdb.c:1820-1891` | IN-FLIGHT | K01 B4；staging `igmp_b4_closure_20261211`；Q-USER-1 判为 MLAG 门控 |
| A22 | bridge2 → 桥 VLAN 硬件卸载（switchdev PORT_VLAN） | 后端 `port_add_vlan` 等已实现；冻结 `switch_dev.c` 对 PORT_VLAN 返 `-EOPNOTSUPP` | PARTIAL（GAP-1/GAP-6；需 S-1 裁定。MikroTik 官方文档称 MT7531/EN7523 支持 bridge vlan-filtering 硬件卸载，与矩阵“官方拒绝”表述存在张力） | 矩阵第 8/24 行；`mikrotik-official-switch-chip-features-doc` |
| A23 | net → NETLINK 31 `+0x1a0/+0x1a8` Music 家族分派 | 冻结 `switch_nl.c:161-241` `sw_handle_msg()` 零解引用；未填槽 | ABSENT-ON-PURPOSE（S3：填了也不可达） | wp12v §0；switch.h:381-382 |
| A24 | net → Music/ACL/QoS/shaper/policer/l3hw（variant 39 菜单） | 无 | ABSENT-ON-PURPOSE（variant 39 选 MediatekSwitchOps，非 Music；8/9 Class B 被能力位图 `{2,6,0x0e}` 拒） | wp12v §5；wp12an；classb 记录 |

### 2.3 netfilter / QoS / 隧道（A25–A38）

| ID | 用户态消费者 → 契约 | 我方实现 | 状态 | 证据 |
|---|---|---|---|---|
| A25 | net → xt_misc 22 对象（FASTPATHCONN/addrlist/priority/devlist） | `xt_misc/xt_misc.c:1113-1380` | IMPLEMENTED | gap_ledger N13；Boot #82 xt_misc Live |
| A26 | net → xt targets/matches：REDIRECT/NETMAP/SAME/TARPIT/layer7/tls/connbytes/statistic/string | 模块 + #150 配置并集；`ipt_same/xt_tarpit/xt_tls/xt_layer7` | IMPLEMENTED | G06–G14；gapfix §7；Boot #82 模块清单 |
| A27 | net → conntrack helpers（ftp/sip/h323/rtsp/irc/pptp/tftp + nf_nat_*）+ 自动附着 | 14 模块 + RHLP 内核补丁 `0008`（默认 helper=1） | IMPLEMENTED | G15；gapfix §7；Boot #75 真实 FTP helper |
| A28 | net/apptraffic/resolver → `/dev/appmark` + 8 ioctl + xt match appmark | `appmark/appmark.c`；内核 `0009` appmark hook；acct=1 | IMPLEMENTED | G02；gapfix §7；Boot #82 `/dev/appmark` + match |
| A29 | net → application-mark 非零值（官方应用表查表） | 查表路径已实现，但官方 application DB 为空 | ENV-BLOCKED | ledger `XG040G-FINALACC-G02G10`：7/32767/4294967295 均 “bad application mark” |
| A30 | net → sch_pcq（kind=pcq，pcq-download/upload-default） | `sch_pcq` 模块（kind 5） | IMPLEMENTED | G03；QEMU pcq add/show/del |
| A31 | net → sch_sfq/sch_red + 默认 qdisc（pfifo_fast，`NET_SCH_DEFAULT=n`） | #150 配置并集 | IMPLEMENTED | G04；gapfix §1.1 |
| A32 | net → proto_agr + sch_agr（PACKER 聚合） | 两模块 | IMPLEMENTED（PACKER 能力源 PENDING-USER，不宣称可达） | G05；gapfix §7/§8.2 |
| A33 | net → imq（vendor QoS 引擎） | `imq` 模块；板测 imq0–23 | IMPLEMENTED | QoS imq campaign；Boot #82 接口表 |
| A34 | net → cls_fw kind=fw / cls_linear | `cls_fw`/`cls_linear` | IMPLEMENTED | gap_ledger N14；板测 Live |
| A35 | net → sch_rate（kind=rate） | 旧 `sch_rate.ko` 保留在模块树但**未加载**；无 GPL 源 | ABSENT-ON-PURPOSE | gapfix §2.3/§8.4；板测无 sch_rate |
| A36 | net/ppp → l2tp/vxlan2/unicl/pppoe/ovpn/mesh/macsec | 对应模块/设备 | IMPLEMENTED | gap_ledger N08/N11/N18；板测 Live |
| A37 | ppp → pptp/sstp | `pptp`/`sstp` 模块 + `/dev` 节点 | IMPLEMENTED（真实对端 PENDING-BOARD） | G16；gapfix §7；板测 `/dev/pptp`/`/dev/sstp` |
| A38 | ppp/ovpn → TCP half-frame 语义 | 既有 ovpn 模块 | PARTIAL | gap_ledger K03（未变化） |

### 2.4 平台兼容（A39–A46）

| ID | 用户态消费者 → 契约 | 我方实现 | 状态 | 证据 |
|---|---|---|---|---|
| A39 | net → `/proc/net/arpn` | `ros_prov`（内核 `0007` pneigh） | IMPLEMENTED | G17；板测 6 列 state 0x2 |
| A40 | loader/libumsg → `/sys/kernel/boot_part_size` | `ros_prov` | IMPLEMENTED | G18；板测 `0` |
| A41 | sys2/lcdstat/installer → `/sys/class/mtd/mtdN/written_sectors` | MikroTik mtd 补丁 + ros_prov | IMPLEMENTED | G19；板测 mtd0=0 |
| A42 | net → `/sys/devices/virtual/net/<if>/ros_<x>prbs` | 无提供者（官方 EN7581 parity） | IMPLEMENTED（默认 ENOENT = 官方行为） | G20；gapfix §7 |
| A43 | 官方用户态 → roscompat（flash/jiffies/rb/ticker/watchdog/logring） | `roscompat` | IMPLEMENTED | gap_ledger N08；Boot #82 roscompat Live |
| A44 | net → WireGuard genl 家族 + rtnl kind | 6.18 wireguard | IMPLEMENTED | gap_ledger N18 |
| A45 | net → wglog genl 家族（仅日志） | 6.18 无 wglog | ABSENT-ON-PURPOSE | gap_ledger K08（已裁定不做） |
| A46 | btest → `/dev/btest` + btest.ko ioctl | 无 | ABSENT-ON-PURPOSE（测试工具，非业务契约） | gap_ledger K09 |

### 2.5 PON（A47–A58）

| ID | 用户态消费者 → 契约 | 我方实现 | 状态 | 证据 |
|---|---|---|---|---|
| A47 | airoha-xpon → `en7581_pon_provider_get()` 7 函数 provider（configure/replace_flows/configure_epon/xmit_control/stats/register/unregister）+ QDMA1/GDM2 | `en7581_fp/en7581_pon.c:983,993`（`EXPORT_SYMBOL_GPL`）；`pon_provider/airoha-pon-provider.h:71` | IMPLEMENTED（Boot #59 provider/bound 各 1 次） | Phase B 实施/修复；ledger `XG040G-PON-PHASEB-001` PASS |
| A48 | 官方用户态 → `eth5/xpon` sysfs + `omci0`/`oam0` + genl xpon | airoha-xpon 模块 | IMPLEMENTED | Boot #59；板测 `/sys/class/net/eth5/xpon/*`、omci0/oam0 |
| A49 | pond/pondctl → `/var/run/airoha-pond.line0.sock` | `pon-launch` + airoha-pond（P-B-10 自建 /var/run） | IMPLEMENTED | Boot #59/#60；板测 airoha-pond pid 1157 |
| A50 | 官方 CLI/WinBox → `/ram/pon.conf` Apply 对象路径 | pon-provider set/apply；CLI 读回 | IMPLEMENTED | W16-B；FINALACC-PONCLI（Boot #75）；FINALACC-WINBOX 用户验收 |
| A51 | loader/mproxy/parser → PRinf/HDinf 表（`/trace.so` 唯一 LD_PRELOAD） | `trace.so` 四 HDinf 槽（70/279/280/282）+ PRinf[126] provider | IMPLEMENTED | W16-B；官方 loader/mproxy/libumsg 哈希零改 |
| A52 | console `.mem` → 四个 pon 菜单（mode/omci/oam/status） | `1342177280.mem c2bbbbc1…`（pon 子向量 1→4；schema 0x1f0…0x23d；`config` 记录不存在） | IMPLEMENTED | W16-B；官方主 DB `77810ccc…` 零改 |
| A53 | WinBox 4.5 → AIROHA-POND 页 + pon1 对话框 PON Status + JG v18 | JG v18 `a9871cdf…`（950,106 B）；页内 Mode/OMCI/OAM；dialog PON Status 30 行 | IMPLEMENTED（QEMU 全矩阵 + 用户 12-10 “winbox验收Ok”） | W16-B/C/D；FINALACC-WINBOX；iface 诊断板载 JG v18 |
| A54 | kernel LED trigger → `eth5-registration/los/online` | xpon 注册 triggers | IMPLEMENTED | Boot #59（trigger 列表可见） |
| A55 | 物理 LED → LOS/registration/online 实际亮灭 | 内核无 leds-gpio 驱动；板测 `/sys/class/leds` 无 eth5/pon 类设备 | PARTIAL（用户目视 PENDING-USER） | FINALACC-WINBOX soft；板测 10:2x |
| A56 | 真实 OLT/光路 → PON 下行 RX、PPE/FOE、service_ready | provider 已就绪；无 OLT 环境 | ENV-BLOCKED（P-B-02/P-B-07；LOS/no-sync 诚实） | Phase B §9；Boot #59 status |
| A57 | 工厂 identity/calibration → UBI 卷 `ri`/`bosa` | nvmem 引用已按 m18 DT parity 移除；走 erased fallback | ENV-BLOCKED（P-B-09；flash UBI image_seq 不匹配，attach -EINVAL；只读 raw 扫描或内核放宽为决策门） | phaseb_fix §1.2/§2 |
| A58 | PON bundle → trex PON 兼容模块 | 未重建（源码不触 `net_generic`/`struct net`；按需加载） | ABSENT-ON-PURPOSE（无消费者；如需加载按 S-10 处理） | gapfix §2.2/§8.3 |

### 2.6 接口状态 / 统计（A59–A62）

| ID | 用户态消费者 → 契约 | 我方实现 | 状态 | 证据 |
|---|---|---|---|---|
| A59 | net → `ETHTOOL_GLINKSETTINGS` 5.6.3 方言（nwords=3） | 内核 #151 patch `0011-ethtool-56-link-ksettings-compat.patch`（`44cb6361…`） | IMPLEMENTED | F1F2；QEMU nwords 3/0/4 三分支；Boot #82 |
| A60 | net → eth0/GDM1 固定 10G ksettings | `en7581_dp.c:481-532`（SPEED_10000/DUPLEX_FULL/AUTONEG_DISABLE/PORT_MII） | IMPLEMENTED | F2；Boot #82 CLI ether2 10Gbps/full |
| A61 | net → 交换机口 lan2–4 统计（ETHTOOL GSSET_INFO/GSTATS；interface getall 67 属性） | 冻结 `switch.ko` ethtool stats + en7581 GSW MIB | IMPLEMENTED（Boot #82 API getall 有值；与 `ethtool -S` 同源） | ledger `XG040G-IFACE-F3-LANSTATS`；F3 API 证据 |
| A62 | net → ether2/ether3/pon1（GDM1/GDM4/GDM2）126 槽统计块 | `en7581_ethstats.c`（401 行，0x3f0 块，31 槽 GDM MIB）；`en7581_dp.c` 三 ethtool_ops 加 get_sset_count/get_strings/get_ethtool_stats | IN-FLIGHT | ledger `XG040G-ETHSTATS-S11`（PLANNED-BOOT83-PENDING；`en7581_fp.ko=66403c48…`；E14–E19） |

### 2.7 残余/测试观察项（A63–A67）

| ID | 契约/现象 | 当前状态 | 状态 | 证据 |
|---|---|---|---|---|
| A63 | IT-BR-01：bridge RX 突发（peer→board 0/3） | Boot #47/#48 400/400 + 16/16 未复现；洁净拓扑重跑仍 PENDING | PARTIAL（NOT-CLOSED） | ledger IT-BR-01（2026-12-05 21:12）；wp12s10 清单 |
| A64 | IT-BR-02：frame-types/ingress-filtering vlan-filtering 数据面 | 依赖 IT-BR-01 VLAN 地址闭环 | PARTIAL | gap_ledger K06；wp12s10 |
| A65 | slab drift（SUnreclaim 慢漏） | Boot #75 峰值 248,944 kB → Boot #76 清零；根因假设 traffic_gen/skb_bin；采样波在飞 | IN-FLIGHT | ledger FINALACC-MEMLEAK；BOOT77-P02；staging `slab_drift_20261211` |
| A66 | `/ip firewall connection print detail` 偶发挂起 | conntrack 激活期挂起约 4 分钟一次；受控复测正常、不可复现；低优观察 | PARTIAL | final_acceptance §4.5/§7；`G15_connection_print_probe.txt` |
| A67 | nf_reject_ipv4/6 旧模块 | #150 配置为 built-in，旧 .ko 冗余、未加载 | ABSENT-ON-PURPOSE | gapfix §2.3/§8.4；板测模块表无 |

### 2.8 G01–G20 闭环交付（每项=模块+契约，全 PASS）

| Gap | 契约面 | 交付模块/实现 | 终态 |
|---|---|---|---|
| G01 | packet_hook tunnel 管理器（7 隧道类型，0x89f1/2/3） | `packet_hook/tunnel.c`（`2d6febbb…`） | PASS（模块/QEMU/板级机器门；官方 CLI add PENDING-CREDENTIALS） |
| G02 | appmark /dev + 8 ioctl + xt match | `appmark.ko`（`0237a879…`）+ 内核 hook | PASS（机器门；apptraffic live PENDING-USER） |
| G03 | sch_pcq | `sch_pcq.ko`（`9c58a3f7…`） | PASS |
| G04 | sch_sfq/sch_red/默认 qdisc | 两模块 + #150 配置 | PASS |
| G05 | proto_agr + sch_agr | 两模块 | PASS（PACKER 能力源 PENDING-USER） |
| G06 | xt_REDIRECT | 模块 + 注册 | PASS |
| G07 | xt_NETMAP | 模块 + 注册 | PASS |
| G08 | ipt_SAME | `ipt_same.ko` | PASS |
| G09 | ipt_TARPIT | `xt_tarpit.ko` | PASS |
| G10 | xt_layer7 | `xt_layer7.ko`（`535ff9c9…`） | PASS（l7test 16/16） |
| G11 | xt_tls | `xt_tls.ko` | PASS |
| G12 | xt_connbytes | 配置 `=m` | PASS |
| G13 | xt_statistic | 配置 `=m` | PASS |
| G14 | xt_string + textsearch | 配置 `=m` + ts_kmp/bm/fsm | PASS |
| G15 | conntrack helpers ×7 对 + RHLP | 14 模块 + 内核 `0008` | PASS（helper=1；真实 FTP 路径 QEMU） |
| G16 | pptp/sstp | `pptp.ko`/`sstp.ko`（`9ba391f6…`/`0f032a80…`） | PASS（真实对端 PENDING-BOARD） |
| G17 | /proc/net/arpn | `ros_prov.ko`（`658c3b4b…`）+ 内核 `0007` | PASS（板测 6 列） |
| G18 | boot_part_size | `ros_prov` | PASS（板测 0） |
| G19 | written_sectors | `ros_prov` + mtd 补丁 | PASS（板测 0） |
| G20 | ros_*prbs | 无提供者（官方 parity） | PASS（ENOENT） |

**N01–N18：18 项负结果，全部已实现或官方不存在，不应进入缺口矩阵。** N01 NETLINK27 组 1..6；N02 NETLINK29；N03 NETLINK30；N04 NETLINK26；N05 交换机端口语义；N06 ROMON genl；N07 rtnetlink MDB/BRVLAN/NEIGH；N08 字符设备+roscompat；N09 sysfs；N10 NETLINK27 注入；N11 MACsec；N12 sch_rate（注：现按“legacy 未加载”处理，见 A35）；N13 xt_misc；N14 cls_fw；N15 br_netfilter+ebtables；N16 IP_MROUTE；N17 标准 ioctl；N18 WireGuard。

---

## 3. (B) 我方 `switch_type` ops 表：槽位 × 填充状态

### 3.1 ABI 来源与规模

- 布局来源：`work/kernel149/modsrc/switch_work_c6/switch.h:295-384`（`struct switch_type`，0x200 字节，45 个函数指针槽 + 内嵌 `phy_ops_store` 0x50），由 `alder_eth.ko` `.data+0x22f0` 重定位恢复；`en7581_abi_check.c` 逐槽 `offsetof` 静态断言。
- 实例：`en7581_fp_work_lag/en7581_switch_ops.c:311-384`（`.id=51`，`bond_count=2`，`vlan_bitmap_size=0`，`max_l2mtu=9198`）。
- 计数：**45 槽 = 37 FILLED + 8 NULL**。

### 3.2 逐槽表

| 偏移 | 名称 | 状态 | 实现/说明（行号指 `en7581_switch_ops.c`） |
|---|---|---|---|
| +0x048 | set_bandwidth | FILLED | `en7581_ops_set_bandwidth`（C2） |
| +0x050 | set_switched | FILLED | `en7581_ops_set_switched` |
| +0x058 | set_isolation | **NULL** | 死槽（`set_switched` 早返回遮蔽；不实现） |
| +0x060 | set_enabled | FILLED | `en7581_ops_set_enabled` |
| +0x068 | set_mac_address | **NULL** | 设计 NULL（alder 同） |
| +0x070 | port_xmit | FILLED | `en7581_ops_port_xmit` |
| +0x078 | port_xmit_fast | FILLED | `en7581_ops_port_xmit_fast` |
| +0x080 | link_changed | FILLED | `en7581_ops_link_changed` |
| +0x088 | info | FILLED | `en7581_ops_info` |
| +0x090 | set_stp | FILLED | `en7581_ops_set_stp` |
| +0x098 | set_bridge | **NULL** | 阶段 1 由 PCR/PVID 算子承载（设计 NULL） |
| +0x0a0 | set_aging | FILLED | `en7581_ops_set_aging` |
| +0x0a8 | set_opts | FILLED | `en7581_ops_set_opts` |
| +0x0b0 | port_flush | FILLED | `en7581_ops_port_flush` |
| +0x0b8 | port_add_vlan | FILLED | `en7581_ops_port_add_vlan`（后端已实现；可达性见 A22） |
| +0x0c0 | port_del_vlan | FILLED | `en7581_ops_port_del_vlan` |
| +0x0c8 | port_set_vlan_opts | FILLED | `en7581_ops_port_set_vlan_opts` |
| +0x0d0 | flush_vlan | **NULL** | 设计 NULL（alder 同） |
| +0x0d8 | mdb_set | FILLED | `en7581_ops_mdb_set`（C4） |
| +0x0e0 | mdb_update | FILLED | `en7581_ops_mdb_update`（C4） |
| +0x0e8 | update_mc_flooding | FILLED | `en7581_ops_update_mc_flooding`（C4） |
| +0x0f0 | bond_flush | FILLED | `en7581_ops_bond_flush`（C19） |
| +0x0f8 | bond_add | FILLED | `en7581_ops_bond_add`（C19） |
| +0x100 | bond_set_state | FILLED | `en7581_ops_bond_set_state`（C19） |
| +0x108 | fdb_set | FILLED | `en7581_ops_fdb_set`（C6） |
| +0x110 | fdb_get | FILLED | `en7581_ops_fdb_get`（wp12v；G5 28/28） |
| +0x118 | init | FILLED | `en7581_ops_init` |
| +0x120 | cleanup | FILLED | `en7581_ops_cleanup` |
| +0x128 | reset | FILLED | `en7581_ops_reset` |
| +0x130 | check | FILLED | `en7581_ops_check` |
| +0x138 | stop | FILLED | `en7581_ops_stop`（含 C19 LAG stop） |
| +0x140 | rx | FILLED | `en7581_ops_rx` |
| +0x148 | rx_fast | FILLED | `en7581_ops_rx_fast` |
| +0x150 | set_l2mtu | FILLED | `en7581_ops_set_l2mtu` |
| +0x158 | set_mirror | FILLED | `en7581_ops_set_mirror`（C1） |
| +0x160 | set_mirror_port | FILLED | `en7581_ops_set_mirror_port`（C1） |
| +0x168 | read | FILLED | `en7581_ops_read`（0x89F8） |
| +0x170 | write | FILLED | `en7581_ops_write`（0x89F9） |
| +0x178 | update_stats | FILLED | `en7581_ops_update_stats`（GSW MIB + QDMA 快照） |
| +0x180 | dump | FILLED | `en7581_ops_dump`（C5/0x89FB） |
| +0x188 | dump2 | FILLED | `en7581_ops_dump2`（C5/0x89FC） |
| +0x190 | self_test | **NULL** | 设计 NULL |
| +0x198 | ioctl | **NULL** | 冻结核有分派（`switch_port.c:1807/2112`，0x89FE sub 0），但无 variant 39 官方消费者证据；扩展面，当前返回 `-EINVAL` |
| +0x1a0 | reserved_1a0 | **NULL** | S3：冻结核永不调度；填槽=死代码 |
| +0x1a8 | reserved_1a8 | **NULL** | 同上 |

### 3.3 填充/NULL 汇总

- **FILLED（37）**：set_bandwidth、set_switched、set_enabled、port_xmit、port_xmit_fast、link_changed、info、set_stp、set_aging、set_opts、port_flush、port_add_vlan、port_del_vlan、port_set_vlan_opts、mdb_set、mdb_update、update_mc_flooding、bond_flush、bond_add、bond_set_state、fdb_set、fdb_get、init、cleanup、reset、check、stop、rx、rx_fast、set_l2mtu、set_mirror、set_mirror_port、read、write、update_stats、dump、dump2。
- **NULL（8）**：set_isolation、set_mac_address、set_bridge、flush_vlan、self_test、ioctl、reserved_1a0、reserved_1a8。
- 其中 **3 个为“死/不可达”**（set_isolation、reserved_1a0、reserved_1a8），**1 个为未填扩展面**（ioctl：0x89FE sub 0 可直达，但无 variant 39 必须消费者证据），**3 个为阶段 1 设计省略**（set_mac_address、set_bridge、flush_vlan），**1 个为测试接口省略**（self_test）。

### 3.4 注册模型与冻结边界

- 新后端可外挂注册：`module_init` → `register_switch_type(&en7581_switch_type)` → `platform_driver_register`；`module_exit` 反序。所需 **49 个符号**全部 `EXPORT_SYMBOL` 于冻结 `switch.ko`（`Module.symvers abe3496c…`，49/49 实点）；外挂模块 `xg_backend_skel.ko` 实测可编可挂，负对照缺 symvers 时 `register_switch_type` undefined。
- 加载顺序硬约束：packet_hook → phy_helper → switch → 后端；`switch.h` 声明的 weak `phy_*/sfp_*` 在 6.18 实为强 UND（121 个），顺序错则 insmod 失败。
- `switch.ko` 冻结核心版本（工作树）`eb1b254a…`；`#150/#151` 全量重建后 ABI 未变（`Module.symvers d2af9a22…` 0-diff）。

### 3.5 已知结构偏差（不是缺代码，是已登记偏离）

| 项 | 内容 | 处理 |
|---|---|---|
| C4-G2 | `port->opts` 属核心 `BR_MCAST_FLOOD`，后续 `0x89FE sub-8 set_opts` 可能重断言单端口直到下次 router 状态变化 | 已登记，接受 |
| C5-G1 | FDB dump 返回“条目数 + debugfs 全表快照”，官方 net 从不读回 12 字节缓冲 | 已登记，接受；价值是 ATU 可观测性 |
| tx byte | 不发布 `tx byte`（冻结核心 `tx_dropped` 选择器） | 官方 parity，接受 |
| 端口隔离 | `set_isolation` 被 `set_switched` 早返回遮蔽 | 死槽，不填 |
| MT7531 硬件限速 | ERLCR 端口限速 PROVEN；`ingress-rate` 不触 ERLCR（仅出口）；队列级 MMSCR 板级 UNKNOWN；**Rule table = no**（官方文档），ACL 无官方用户态面 | 端口级已交付；队列级/ACL 不排期 |

---

## 4. (C) 已知未闭环 / 残余项（合并当前状态）

| # | 项 | 当前状态 | 说明/下一步 |
|---|---|---|---|
| C-01 | IGMP B4 官方用户态注入 | **IN-FLIGHT** | 内核发射侧 B2/B3/B5 PASS；B4 组 34 订阅受 mlag-peer-port 门控（Q-USER-1 verdict i）；staging `igmp_b4_closure_20261211`（10:16 建，evidence 空）；复跑配方：`mlag-peer-port=ether3` + kprobe 期待 `opt=0x1 val=0x22`；完整注入需 MLAG bond + 对端 hello 或 500ms 窗口 |
| C-02 | slab drift | **IN-FLIGHT** | Boot #75 峰值 248,944 kB → Boot #76 清零；BOOT77-P02 差分把根因指向 traffic_gen skb_bin；staging `slab_drift_20261211` 正在采样（samples.tsv 10:27） |
| C-03 | appmark 非零应用标记 | **ENV-BLOCKED** | 官方 application DB 为空，非零 mark 报 “bad application mark”；内核/xt 面已 PASS（G02） |
| C-04 | connection print 偶发挂起 | **PARTIAL（低优）** | conntrack 激活期一次约 4 分钟挂起；受控复测正常、不可复现；保留观察 |
| C-05 | trex PON 模块未重建 | **ABSENT-ON-PURPOSE** | 源码不触 `net_generic`/`struct net`；PON bundle 按需加载；本 boot 未加载、未做 ABI 实证 |
| C-06 | ovpn TCP half-frame | **PARTIAL** | K03 未变化；initrd 含 `misc/ovpn.ko` |
| C-07 | IT-BR-01 | **PARTIAL / NOT-CLOSED** | Boot #47/#48 400/400 未复现；洁净拓扑 E1 重跑仍待（wp12s10 只留占位槽） |
| C-08 | IT-BR-02 | **PARTIAL** | 依赖 IT-BR-01 的 vlan-filtering 地址闭环 |
| C-09 | PHASEB LED 物理目视 | **PARTIAL** | `eth5-*` triggers 已注册；无 leds-gpio 驱动，板测 `/sys/class/leds` 仅 GSW LED；用户目视 PENDING-USER |
| C-10 | nf_reject_ipv4/6 + sch_rate 旧件 | **ABSENT-ON-PURPOSE** | 前者 built-in、旧模块冗余未加载；后者无 GPL 源、未加载 |
| C-11 | UBI image_seq / 工厂数据 | **ENV-BLOCKED / 决策门** | P-B-09：flash UBI PEB 741 image_seq 不符，attach -EINVAL；现走 erased fallback；选项 (a) 只读 raw 扫描 / (b) 内核放宽 = 主 agent 决策 |
| C-12 | OLT 缺失环境项 | **ENV-BLOCKED** | P-B-02 下行 RX、P-B-07 PPE/FOE 无 OLT 不可验；`ponctl status` 诚实 LOS/no-sync |
| C-13 | NETLINK-31 对象/事件芯片分派 | **文档化限制** | 冻结 `sw_handle_msg()` 对需触硅类 `-EOPNOTSUPP`；官方实际控制通道是 `0x89F0–0x89FE` ioctl；不计缺口 |
| C-14 | fdb_get “唯一 S 级缺口”旧结论 | **已闭合** | wp12v 实施 + QEMU 4/4 + Boot #28 G5 28/28；口径修正为“sub-11 非官方 net 必经路径，但闭合协议面并提供板级 ATU 观测入口” |
| C-15 | `+0x1a0/+0x1a8` 分派冲突 | **已裁定** | S3：S1（冻结件不调）与 S2（vendor 原件有调用点）不矛盾；填槽=死代码；不填 |
| C-16 | 硬件 LAG / trunk | **已裁定不可用** | GSW 自报 MT7530 CREV，trunk 块读恒 0，官方 net 从不编程 `0x100–0x120`；交付 = 软件 LAG 官方 parity；Boot #39-2 楔死微观机理待证已按用户裁定关闭 |
| C-17 | Class B 8/9 包 | **已裁定不可达** | 能力位图 `{2,6,0x0e}`：storm/IGMP/DSCP/leaky VLAN/MMSCR/EEE/LPDET/802.1x 无用户态路径；仅 C19 bonding 可达 |
| C-18 | MT7531 Rule table / ACL | **ABSENT-ON-PURPOSE** | 官方文档 Rule table=no，`/interface ethernet switch rule` 不存在 |
| C-19 | 桥 VLAN 硬件卸载 | **OPEN / 待 S-1 裁定** | GAP-1/GAP-6：后端算子完整，冻结 `switch_dev.c` 对 PORT_VLAN 返 `-EOPNOTSUPP`；官方文档称 EN7523/MT7531 支持 bridge vlan-filtering offload；需主 agent 决定是否走 S-1 豁免 |
| C-20 | C4-G2 / C5-G1 / tx byte | **已登记偏离** | 不修，作为冻结核心已知结构偏差保留 |
| C-21 | lan2–4 supported/advertising 掩码为空 | **官方同型** | switch/phy_helper get_settings 不发布 link modes；验收字段为 Rate/Full Duplex |
| C-22 | S-11 方法学更正 | **IN-FLIGHT** | 推翻 F3 “net 无 GSTATS/GSTRINGS”；统计契约 = GSSET_INFO(0x37)+GSTATS(0x1d) 0x3f0 块；Boot #83 待排期 |

**Top-5 残余（按阻塞度）**：C-02 slab drift（IN-FLIGHT）> C-01 IGMP B4（IN-FLIGHT）> S-11 ETHSTATS Boot #83（IN-FLIGHT）> C-19 桥 VLAN offload 裁定（OPEN）> C-03 appmark 应用表（ENV-BLOCKED）。C-09 LED 目视为用户侧验收项，不阻塞数据面。

---

## 5. (D) 故意不实现 / 不得误判为缺口的项

1. **R-04 Marvell 永久跳过**：`phy_helper/phy_marvell_stubs.c` 仅保留 8 张 ops 表链接桩，不 probe、不注册、不补行为；不得作为“缺 Marvell 驱动”缺口。
2. **R-02 范围纪律**：他板驱动（alder_eth/IPQ9574、mtk_eth、ath8327 等）与厂商死代码不移植；`switch_abi_20261126/{alder,ath,sw}` 仅作 ABI 参照。
3. **Music/ACL/QoS/shaper/policer/l3hw**：variant 39 选 `MediatekSwitchOps`，Music 菜单不激活；NETLINK-31 `+0x1a0/+0x1a8` 冻结件不调度；全部 Infeasible-本轮。
4. **Class B 8 包**（C17 storm、C18 IGMP/MLD、C20 DSCP、C21 leaky VLAN、C22 MMSCR、C23 EEE、C24 LPDET、C25 802.1x）：能力位图 `{2,6,0x0e}` 用户态不可达；仅 C19 经 bonding 可达并已交付。
5. **`set_isolation` +0x58**：`set_switched` 早返回遮蔽的死槽；隔离语义由位图路径承载。
6. **硬件 LAG/trunk**：EN7581 GSW trunk 块读写不闭环、官方从不编程；交付软件 LAG，硬件 LAG 标 “unavailable / unproven usable”。
7. **MT7531 Rule table / ACL / QinQ / PFC / 队列级整形 / EEE / LPDET**：无官方用户态面或板级寄存器未证；不排期。
8. **trex PON 兼容模块**：无消费者、无 ABI 风险；不重建。
9. **btest / wglog**：测试工具与日志类 genl，非业务数据面；`/dev/btest` 不做，wglog 在 6.18 无对应 genl。
10. **nf_reject_ipv4/6 / sch_rate 旧件**：前者 built-in 冗余、后者无 GPL 源；保留文件存在性但不加载。
11. **S-11 R-10 诚实边界**：GDM 无单播专用计数器故 Q4ab/Q4ac 不供数；pause/align/collision/queue/FEC 无硬件槽；PON 专有 XPON 计数不在 124 Ethernet 槽内；GDM1 为 CPU conduit 语义；32 位回绕与既有 GSW 行为一致。这些不是缺口，不得在 RB5009 矩阵中计为缺失。
12. **官方 `.mem` 主 DB / 官方 ELF**：PON 菜单只改 `1342177280.mem` 数据包（`c2bbbbc1…`）与 JG/trace/provider 注入；官方主 DB `77810ccc…`、`net fc7ab1e5…`、`loader 50089c18…`、`mproxy e4cf19cd…`、`libumsg e8182610…`、`bridge2 38870f2c…` 均零改；不要把这些“未改”误判为“未实现”。

---

## 6. 板卡运行时存在性核对（只读）

- 采集方式：`flock -w 5 <cli_test_726/.lock> python3 bin/xg_dbgsh.py '<只读命令>'`；采集窗 10:2x，单飞锁短暂获取后释放；后续采样波持有锁，已退避，无写入、无重启、无配置变更。
- 观测：
  - `uname -a` → `Linux ax3-lab 6.18.60 #151 SMP Thu Dec 10 23:32:22 CST 2026 aarch64`。
  - `/proc/modules` → 65；含 `en7581_fp switch packet_hook bridge2 bridge2_netfilter appmark ros_prov xt_* sch_pcq sch_sfq sch_red sch_agr proto_agr pptp sstp airoha_xpon airoha_en7572 airoha_pon_frontend_core`；无 `sch_rate`、无 `nf_reject_ipv4/6`。
  - `/sys/class/net` → `eth0..eth5`、`omci0`、`oam0`、`switch0`、`tunnel`、`fp_rps`、`imq0..imq23` 等。
  - `ps` → `/nova/bin/pon-provider`、`airoha-pond --line line0` 常驻。
  - `/sys/class/net/eth5/xpon/` → `serial_number active_serial_number registration_id data_path service_ready frontend omci_msk`。
  - `/sys/class/leds` → 仅 `en7581-gsw:0f:green:lan-1`；`/sys/class/thermal/thermal_zone0/temp` = 60300。
  - `/proc/net/arpn` → 6 列，state 0x2；`/sys/kernel/boot_part_size` = 0；`/sys/class/mtd/mtd0/written_sectors` = 0。
- 判读：板卡运行的是 **F2/#151、S-11 之前**的 en7581_fp；S-11 的 `66403c48…` 构建尚未上板（Boot #83 待排期）。

---

## 7. 关键哈希索引（本报告引用）

| 项 | SHA-256 |
|---|---|
| `en7581_switch_ops.c`（权威树=已提交） | `93a753bec2487841d0637c0bdd2dba5958107751e22d5f809161b74705254d4c` |
| `en7581_gsw.c` | `0b19e2cffa6aad4441da1bc0deb06d062ffd33ff8ac73ff2e2680e6a66ed1705` |
| `en7581_dp.c`（F2） | `39c4c897dc5a3d719b972fb70b1fd4a1dc9ab5c4d3c35210cf3319d570ae2dbc` |
| `en7581_pon.c` | `1561e7023b07…`（全文件以 `git/opros_dev/modules/en7581_fp/` 为准） |
| `switch.h`（45 槽 ABI 头） | `5a704cfeb77ffde26fac2f33d48ecfad647fc1eb5f7abb88a639a5ee91401d87` |
| `switch.ko`（工作树冻结件） | `eb1b254aabbe280f2038ec618b2f78c1faacd682a1da6af2d0fc0c9c3c63be2d` |
| `switch/Module.symvers`（49 导出） | `abe3496c9e93b3a3a8616bcc733ff518b5055de9134edfae15d1764f0cae6bbe` |
| `packet_hook/tunnel.c` | `61d0501273a8c3b931ad9518e29f9dd41578b4914a7c833bd1a60a81f4062652` |
| S-11 构建 `en7581_fp.ko`（未上板） | `66403c48835791e33708d74e4217e1e373afe2cac703b1f6e1bd3edb22ea5c05` |
| 内核 #151 `Image.gz` | `f2bfb395…`（F1F2  ledger；全 64 hex 见该行） |
| 内核 #151 `Module.symvers` | `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530` |
| 官方 net | `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95` |
| 官方 bridge2 | `38870f2c…`（W16-B 行） |
| 官方 switch.ko | `f933371fb3167aefde9a4c4e0c5b2c35e548ac601c44d26b856f6cc0e45e7054` |
| JG v18 解压 | `a9871cdfe5e966c3b3005ba4296cdc920c8d6c3395894715e00e5e1fed5f454f` |
| PON 包 `.mem` | `c2bbbbc1…`（W16-B）；官方主 DB `77810ccc…` |
| provider fix13 | `0442f064…` |
| trace.so | `ba405fa7…` |

> 未完整展开的哈希以台账/各报告原文为准；本目录 `SHA256SUMS` 给出本报告及本节可复算文件的完整值。

---

（完）
