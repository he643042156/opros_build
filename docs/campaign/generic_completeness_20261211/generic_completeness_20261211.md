# XG-040G-MD 平台通用功能完整性审计（S-13 RETRO-LENS）

- 文档 ID：`XG040G-GENERIC-AUDIT-20261211`
- 日期：2026-12-11（CST）
- 角色：只读审计子代理（research-only；未改代码、未上板、未提交）
- 审计对象：官方 RouterOS 7.26beta7 ARM32/ARM64 userspace（122 个 ELF）的内核契约面 × 我方 6.18.60 内核 `#150/#151` + initrd/64 模块；`results.jsonl` 全量非 PASS 行；G01–G20/K01–K10/N01–N18；板级 CLI/串口证据
- 规则：R-01（官方二进制为准）、R-10（诚实负结果）、S-10（未知先 REA）、S-13（对审计负结果做方法学回溯）、S-2（中文）
- 证据根：`/home/free/xg-040g-md/fwdfast_rea`

---

## 0. 结论（先给判定）

**判定：INCOMPLETE（窄口径）**。

一句话：**通用内核契约层已经闭环，但“平台通用功能已经全部做完”不成立。**

已完成的证据（不能否认）：

1. **122/122 官方 userspace ELF 同 sha 全量 REA**（审计报告 §1.2；`inventory/elf_sha256.tsv` 149 个 ELF = 27 个 .ko + 122 userspace；`reachability.tsv` 122 个 userspace 可达性分类）。
2. **G01–G20 全部 PASS**（`gapfix_integ_20261210.md` §7；模块/注册/QEMU/板级机器门；Boot #74/#75 与 `/proc/modules`=64）。
3. **N01–N18 全部为负结果（我方已具备）**（`gap_ledger.tsv` N 行；backend inventory §2.8 复核）。
4. **新增契约的业务门已在 Boot #75 上用官方 CLI 执行**：G01 隧道 eoip/gre/ipip、G34 pcq/sfq/red、G15 service-port + 真实 FTP helper、G02/G10 layer7/appmark、G06–G14 targets/matches、G16 pptp-client（`final_acceptance_20261210.md` §2）。

不能判 COMPLETE 的五组证据（本报告的核心）：

1. **桥 VLAN 过滤数据面仍有 FAIL**：`WP12S11-B-02`（2026-12-05）——`frame-types=admit-only-untagged` 时 tagged 帧仍进入 `br0`，ingress filtering 被绕过；根因是 bridge2 GPL fast_path 缺少官方二进制的 VLAN/frame-types 检查（`wp12s10_itbr01_rx_burst_rea §4.11 f6`）。这不是环境项，是已记录的功能偏差。
2. **桥 RX 门 `IT-BR-01` 仍 NOT-CLOSED**；`IT-BR-02` PARTIAL（依赖 IT-BR-01；backend inventory C-07/C-08）。
3. **OVPN TCP half-frame 残余 PARTIAL**（`gap_ledger` K03；UDP/CBC/GCM 已在 Boot #52 真实密文 PASS）；**PPP wedge 候选1 OPEN**（K04）。
4. **IGMP B4 官方用户态注入未行使、Q-USER-1 OPEN**：内核发射侧 B2/B3/B5 PASS，但官方 bridge2 组 34 订阅在 4 种拓扑均未发生（REA 判为 MLAG 门控）；契约 §4.1 与运行态不符（`igmp_b234_closure_20261210`、`XG040G-BR-IGMP-001`）。
5. **通用大项从未上板执行**：IPsec IKE/ESP（20 条 E，无对端；仅 WP10 policy add 无 xfrm 告警）、BGP/RPKI 会话级（3 条 E）、hotspot（18 E）、proxy/SOCKS/UPnP（26 E）、cloud/back-to-home（8 E）、RADIUS（6 E）、ACME/SCEP（4 E）、keymat（4 E）、NTP peers（1 E）、Internet tools（5 E）。这些不是已证实缺陷，但“全部做完”无法成立。

**口径说明**：若把问题限定为“官方 userspace 所需的通用**内核契约**是否齐备”，本报告应读作 **COMPLETE-WITH-CAVEATS**；`INCOMPLETE` 是“通用功能/验证闭环”口径。两者差异正是本报告要暴露的：契约审计通过 ≠ 功能全部已验。

---

## 1. 证据基线与方法

### 1.1 证据源与哈希（本日复算）

| 源 | 路径 | SHA-256 |
|---|---|---|
| 台账（仓库快照，审计对象；append 前） | `git/opros_build/docs/campaign/ledger/results.jsonl` | `7149eb93b04de7b562af222dd49009a499143b6196926c88ab79bfb4f0d81c4e` |
| 台账（实验主副本） | `work/cli_test_726/results.jsonl` | `8486fceaf7758440af5ec427a11928b810fd094d9a5322b487af84660eec427b` |
| 用户态契约缺口审计（R-D） | `staging/wp12/pon_campaign/userspace_contract_gap_audit_20261210.md` | `aab07f09e6a61f1914cdbfc96bc4a4aa32eed61a8ccf47e72f698cd2ac951d96` |
| 48 条契约判定 | `.../userspace_contract_gap_audit_20261210_work/crosscheck/gap_ledger.tsv` | `c2eebd40b4a741a9d7a2f2c25a88fd5c1d1d52639a963973c3164902c48be4f7` |
| GAP-FIX 集成闭环 | `staging/wp12/pon_campaign/gapfix_integ_20261210.md` | `82487d4aada24dad1d07dc8fb9d96131a3054fa09d21e09eace75fc848715663` |
| 终极业务级验收 | `staging/wp12/pon_campaign/final_acceptance_20261210.md` | `5c6e16c0b85b8656f430562619fa5030cad36568f54427ed30ff173bbee8bb43` |
| 设备后端盘点 | `staging/wp12/pon_campaign/backend_inventory_20261211/backend_inventory_20261211.md` | `fd19e096bfef54cada28a06097e7a7621ebecc11ebb2c41c3726ea856dbb563d` |
| 非 PASS 全量分类 | 本目录 `nonpass_rows.tsv` | 见 `SHA256SUMS` |

台账口径：物理 1540 行 / 唯一 ID 1340。**仓库快照比实验主副本多 5 行**（`XG040G-ETHSTATS-S11`、`XG040G-IGMP-QUSER1-REA`、`XG040G-PON-DIALOGPOLISH-001`、`XG040G-SLABDRIFT-001`、`XG040G-TGKOM-GROW`），本审计按任务指定使用仓库快照（超集）。所有统计均为 **latest-by-id**（append-only 台账中后行覆盖前行；部分关闭使用不同 ID，见 §2.3）。

### 1.2 状态码语义

| 码 | 含义 | 是否“已完成” |
|---|---|---|
| PASS | 执行并通过 | 是 |
| H | 硬件/特性不存在（record-only） | 是（N/A） |
| P | 包未安装（record-only） | 否（用户/包选择） |
| E | 环境/外部依赖缺失（record-only 或板级受限） | 否（未验） |
| X | 安全禁止（license/package/routerboard/reset） | 否（按政策不执行） |
| N | 后端/能力缺失或菜单结构不适用 | 否/不适用 |
| D | 破坏性，仅记录 | 否（按政策不执行） |
| DIFF-V | 版本/覆盖差异：官方二进制本身无此命令 | 是（官方 parity 负结果） |
| PARTIAL / PARTIAL-by-design | 部分完成 / 设计性偏离 | 否 / 是（有记录） |
| DIFF / FAIL / FAIL-STAB / NOT-CLOSED | 差异 / 失败 / 稳定性失败 / 未关闭 | 否 |
| PLANNED-BOOT83-PENDING | 计划中（Boot #83） | 否（在飞） |

### 1.3 审计方法（12-10 R-D 波）

- **覆盖**：122/122 userspace ELF 均有同 sha 的 `decompile-all` 语料，合计 **133,232 个函数**伪代码；契约抽取脚本从伪代码中提取内核路径字符串 1,151 条、`socket/bind` 546 条、`ioctl` 759 条、`setsockopt` 523 条、`sendto/sendmsg` 307 条；96 个二进制有内核面契约（审计 §1.2）。
- **方法边界（审计自己已声明，S-13 的关键）**：
  1. **数据表型字符串不在伪代码索引**：`Qdisc_ops.id`、xt match `.name`、genl family 名、模块路径表常以静态结构体/指针表存在，`decompile-all` 不产生引用；审计对关键项用 REA string search 补齐（如 `sch_pcq.ko`/`sch_sfq.ko`），但不可能对 122 个 ELF 的每张表都做。
  2. **PLT thunk 吞掉参数**：`ioctl(fd, request, ...)` 常被反编译为外部 thunk，`request` 常量留在调用者；契约表里大量 `ioctl __fd,__request` 行即此形状。
  3. **Ghidra 12.2 缺陷**：`ghidra-9996`（jump-table flow references 缺失）、`ghidra-10154`（aarch64 byte-offset switch 未恢复）在每条记录 limitations 中。
  4. **xref 失败**：net 的 `0x186e9f`/`0x186ed0`（sch_pcq/sch_sfq 路径）是 .rodata，`procedure-references` 拒绝；`rea trace` 两次取消。G34 后用 .data.rel.ro 指针槽（0x1d2cd0/0x1d2ce0）才闭合引用；静态路径表→loadAll 的“播种函数”仍不在反编译索引（`gapfix_G34_20261210.md` §7.4）。
- **已有两次“负结果被推翻”的先例**（S-13 的直接依据）：
  1. **GSTATS（S-11，2026-12-11）**：旧 IFACE-F3 结论“12/12 SIOCETHTOOL 无 GSTATS/GSTRINGS”被推翻——官方 net 确实逐接口消费 `ETHTOOL_GSSET_INFO(0x37)+ETHTOOL_GSTATS(0x1d)` 的 0x3f0 字节块（`FUN_00036814@0x36814`/`FUN_00036914@0x36914`）；`en7581_ethstats.c` 已实现，Boot #83 待排期。
  2. **xt_tls（W-NF）**：审计称 net 未检索到 “tls” 字面、用法待证；W-NF 反转认定 net 确实使用 tls-host，G11 因此 PASS。
  3. 反向先例：**G20 ros_prbs** 审计判“缺失”，复核发现官方 EN7581 也无 provider（ENOENT 即官方 parity）——审计的“missing”也可能错。

---

## 2. 非 PASS 行全量分类（444 行）

### 2.1 汇总矩阵

`results.jsonl` latest-by-id：PASS 648、H 248、非 PASS 444。非 PASS 按状态 × 领域：

| 状态 | 行数 | GENERIC | DEVICE | PACKAGE/CRED/ENV | USER-POLICY | PLATFORM | 主要处置 |
|---|---:|---:|---:|---:|---:|---:|---|
| P | 127 | — | — | 127（PACKAGE） | — | — | 包未安装（app/container/zerotier/openflow/iot/dude/user-manager/tr069） |
| E | 120 | 111 | 4 | 5（ENV 2 + CRED 3） | — | — | 环境/凭据；其中 7 条为已关闭的 stale（Boot #51/#52） |
| X | 25 | — | — | — | 25 | — | license/package/routerboard/reset/device-mode 安全禁止 |
| N | 24 | 18 | 6 | — | — | — | CALEA 7、SWOS 6、apptraffic 4（stale）、结构/交互 7 |
| D | 3 | — | — | — | 3 | — | reboot/shutdown |
| DIFF-V | 98 | 22 | 72 | 4 | — | — | 官方二进制无此命令（switch 40、cmr 27、其余 31） |
| PARTIAL | 14 | 2 | 10 | — | — | 2 | PON 10、IGMP 2、slab 1、BOOT74 1 |
| PARTIAL-by-design | 10 | 9 | — | 1 | — | — | WG 私钥 3、device-mode 拒绝 7 |
| DIFF | 9 | 7 | 2 | — | — | — | 隧道 7（已由 FINALACC-G01 关闭）、switch 2（官方不支持） |
| FAIL | 9 | 9 | — | — | — | — | DHCP option 7（官方 7.23.8 基线缺陷）、VRF 1（已由 WP12S11-IP-13 关闭）、桥 VLAN 1（真开） |
| FAIL-STAB | 3 | 3 | — | — | — | — | 桥 monitor/MST（WP9 修复后已有 PASS 证据，台账未同 ID 重判） |
| NOT-CLOSED | 1 | 1 | — | — | — | — | IT-BR-01 |
| PLANNED-BOOT83-PENDING | 1 | — | 1 | — | — | — | S-11 ETHSTATS |
| **合计** | **444** | **182** | **95** | **137** | **28** | **2** | — |

> 注：GENERIC 182 = E 111 + N 18 + DIFF-V 22 + PARTIAL 2 + PARTIAL-by-design 9 + DIFF 7 + FAIL 9 + FAIL-STAB 3 + NOT-CLOSED 1 —— 其中真正“open 的通用域”只有 §2.2/§2.3 列出的少数行；多数是环境/版本/已关闭类别。

**全量逐行清单**：本目录 `nonpass_rows.tsv`（444 行；列 `id/status/area/reason/path/note500`）。**H 248 行**为硬件/特性不存在（wifi/wireless/w60g 98、LTE 19、caps-man 24、disk/partitions、LCD、PoE、UPS、GPS、beep/blink 等），按台账 H 证据基准确认关闭，不计入 444。

### 2.2 真正的 open 通用域行（必须知道）

| ID | 状态 | 领域 | 说明 | 后续证据 |
|---|---|---|---|---|
| `WP12S11-B-02` | FAIL | GENERIC（bridge） | `frame-types=admit-only-untagged` tagged 帧仍进 br0；ingress filtering 绕过；根因 bridge2 GPL fast_path 缺官方 VLAN/frame-types 检查 | 无修复；`WP12S11R13-BRIDGE-SPOT` NOT-RUN（lan3 no-link） |
| `IT-BR-01` | NOT-CLOSED | GENERIC（bridge） | bridge RX 突发门；Boot #47/#48 400/400 + 16/16 未复现；洁净拓扑重跑待 | backend inventory C-07；无同 ID PASS |
| `XG040G-BR-IGMP-001` | PARTIAL | GENERIC（bridge IGMP） | B1/B2/B3/B5 PASS；B4 官方用户态注入未行使；Q-USER-1 OPEN（组 34 订阅受 MLAG 门控） | `igmp_b234_closure_20261210.md` |
| `XG040G-FINALACC-IGMP` | PARTIAL | GENERIC（bridge IGMP） | B2–B4 BLOCKED-BY-ENVIRONMENT（空闲口不在 ax3lab L2；lan4 禁止入桥） | final_acceptance §2.8 |
| `gap_ledger K03`（不在台账行） | PARTIAL | GENERIC（VPN/PPP） | OVPN TCP half-frame 残余；UDP/CBC/GCM 已 PASS | `gap_ledger.tsv` K03；backend A38/C-06 |
| `gap_ledger K04`（不在台账行） | OPEN | GENERIC（PPP） | wedge 候选1：close(AF_PPPOX) 先于 state 9；需 fd 级 kprobe | `gap_ledger.tsv` K04 |
| `gap_ledger K06`（不在台账行） | PARTIAL | GENERIC（bridge） | IT-BR-02 vlan-filtering 地址限制；依赖 IT-BR-01 | `gap_ledger.tsv` K06；C-08 |

### 2.3 已由后续证据关闭、但台账仍显示非 PASS 的行（不得误判为缺口）

| 台账行 | 台账状态 | 后续证据 | 结论 |
|---|---|---|---|
| `TC-IP-VRF` | FAIL | `WP12S11-IP-13` PASS（#141，CONFIG_NET_VRF=y，VRF add 成功）；B42 BGP-VPN config PASS | 已关闭（stale） |
| `TC-INTERFACE-EOIP/GRE/IPIP/IPIPV6/GRE6/EOIPV6/6TO4` ×7 | DIFF | `XG040G-FINALACC-G01` PASS（Boot #75：eoip/gre/ipip add/set/remove；QEMU 7/7 add+modify/delete） | 已关闭（stale；另 4 种仅 QEMU） |
| `TC-INTERFACE-BRIDGE-PORT-MONITOR` / `MST-OVERRIDE` / `MST-OVERRIDE-MONITOR` | FAIL-STAB | WP9 bridge teardown 修复；`NOTES_WP7_REALDEV.md` 1407–1408 明记 PASS（no reset、prompt 返回、teardown clean）；`WP12S11-SW-04` PASS | 已关闭（stale） |
| `TC-INTERFACE-OVPN-CLIENT/IMPORT/MONITOR`（3 E） | E | Boot #51 add/控制面 PASS；Boot #52 CBC/GCM 真实密文双向 5/5 PASS | 已关闭（stale） |
| `TC-INTERFACE-OVPN-SERVER-SERVER-EXPORT-CLIENT-CONFIGURATION` | E | 仅 bounded syntax probes；`file-context produced=False` | **未关闭（导出文路径未验）** |
| `TC-INTERFACE-MACSEC-MONITOR` / `WP12S11R10-MACSEC-OFFICIAL` | E | Boot #51 官方 MKA 首次互通 PASS（open-encrypted/aes-gcm-128/双向 ping/计数）；R13 spot 仅仪器阻断 | 已关闭（stale；spot 未跑属环境） |
| `XG040G-GAPFIX-BOOT74` | PARTIAL | Boot #75 同 FIT 重跑 PASS（脚本阈值修正） | 已关闭（stale） |
| `TC-TOOL-APPTRAFFIC*`（4 N） | N | 早于 G02 appmark；G02 后未重跑 `/tool apptraffic` | **stale，需 0.25 人日复跑**（见 §6） |
| `TC-IP-DHCP-*-OPTION`（7 FAIL） | FAIL | 7.23.8 基线同样 `Unknown data type!`；官方 7.26 userspace 未变 | **官方基线缺陷，非我方内核缺口**（仍需在验收口径中保留） |

---

## 3. G01–G20 闭环核验与残余

`gapfix_integ_20261210.md` §7：**20/20 PASS**（判定口径 = 模块/QEMU/板级机器门；官方 CLI/WinBox 业务门按凭据挂账）。注意：`gap_ledger.tsv` 的 G 行 `ours_status` 是**修复前基线**（MISSING / config-only / —），不是终态；终态以 `gapfix_integ` §7 + Boot #74/#75（`/proc/modules`=64、模块注册、provider 格式、QEMU 24 PASS）为准。逐项证据与残余：

| ID | 交付 | 终态 | 残余（诚实） |
|---|---|---|---|
| G01 | packet_hook tunnel 管理器（0x89f1/2/3，7 类隧道） | PASS | 官方 CLI 板级 add 后由 `FINALACC-G01` 关闭；gre6/ipipv6/eoipv6/6to4 仅 QEMU |
| G02 | appmark（/dev + 8 ioctl + xt match + acct=1） | PASS | 官方 application DB 为空，非零 mark 判 INVALID（ENV-BLOCKED，C-03）；apptraffic/resolver live 消费未验 |
| G03 | sch_pcq | PASS | 官方 CLI `kind=pcq` 由 `FINALACC-G34` 关闭 |
| G04 | sfq/red/mq-pfifo | PASS | `FINALACC-G34` 关闭；静态模块表播种函数未定位（G34 §7.4，不影响判定） |
| G05 | proto_agr + sch_agr | PASS | PACKER 能力源未证实（PENDING-USER）；QEMU simple+compr 端到端 |
| G06–G09 | REDIRECT/NETMAP/SAME/TARPIT | PASS | 板级仅配置级（规则可下发/打印/删除）；NAT/tarpit 数据面未在板上断言；QEMU transcript 仅注册，无 NAT 数据流用例 |
| G10 | xt_layer7 | PASS | l7test 16/16（QEMU） |
| G11 | xt_tls | PASS | 审计不确定性由 W-NF 反转（net 确实使用） |
| G12–G14 | connbytes/statistic/string | PASS | 板级配置级；数据面未断言 |
| G15 | helper ×7 对 + RHLP | PASS | Boot #77 enable_hooks=1 后开机自动附着（FTP 实流 PASS）；service-port 实流 CLI 由 FINALACC-G15 关闭 |
| G16 | pptp + sstp | PASS | 真实对端 PENDING-BOARD（仅 QEMU GRE/TLS 回环 + 板级 pptp-client 配置） |
| G17–G19 | arpn/boot_part_size/written_sectors | PASS | 板级机器门 |
| G20 | ros_*prbs | PASS | 官方 EN7581 无 provider（ENOENT = parity） |

**审计 48 条判定**：20 G（全 PASS）+ 10 K（K01 在飞、K02 PARTIAL、K03 PARTIAL、K04 OPEN、K05 C19 待修、K06 NOT-CLOSED/PARTIAL、K07 台账、K08 已裁定不做、K09 缺/低、K10 设备域）+ 18 N（全负结果）。**K 行不是“全 PASS”**，这是审计报告本身也承认的。

---

## 4. S-13 RETRO-LENS：可疑负结果排名

### 4.1 判定规则

候选必须同时满足：(a) 方法是**有边界的**（脚本从伪代码抽调用/字符串 + 关键项 string search，未做全量 xref）；(b) 对象是**表驱动/运行期分派**二进制（net/bridge2/route/mproxy/loader 等）；(c) **缺少 seed-targeted REA 深度**（没有对 ioctl cmd 表、genl family 表、模块路径槽、match/qdisc 名表逐项做种子化 xref）。按“影响 × 证据薄弱度”排序。

### 4.2 排名表

| 排名 | 二进制 | 被审计的负结论 | 原始方法与覆盖 | 为何可疑 | 定向复核成本 |
|---:|---|---|---|---|---|
| 1 | `nova/bin/route`（8,292 函数） | §2.3：“除 MPLS 模块外其余为 rtnetlink 标准” | 语料抽取：4 ioctl（仅 1 个数值常量）、63 setsockopt（49 数值）、4 ko、11 proc；报告仅 6 行；无 seed-targeted xref | **具体反证**：`FUN_00100288@0x100288` 调 `ioctl(fd, 0x89e1, &desc)`，错误串 `mfc cache report failed for <group> <source>`——MPLS MFC 缓存上报私有 ioctl，未在 G/K/N 任何条目中裁定；3/4 ioctl 行未解析；路由协议引擎表驱动 | **0.5–1 人日**：REA 反编译 0x100288 + 扫描 route 4 个 ioctl/63 setsockopt 常量 + 对照官方内核二进制（REA） |
| 2 | `nova/bin/net`（8,329 函数） | “契约总表完整；sch 模块路径被 net 显式引用” | 最深：54 ioctl（50 数值）、35 ko、47 sys、46 proc、10 setsockopt；关键项 string search | **GSTATS 先例**：旧枚举漏掉 `FUN_00036814/0x36914` 的 ETHTOOL GSSET_INFO/GSTATS；审计 §1.3 自认数据表字符串不在索引；qdisc 路径槽 xref 失败；G03/G04 播种函数仍未定位；xt match/qdisc/genl 名表均可能漏 | **2–3 人日**：对 ioctl cmd 表、ETHTOOL cmd 表、genl family 表、qdisc/xt 名表做种子化 REA；不是重跑全量 |
| 3 | `nova/bin/bridge2`（1,977 函数） | §2.2：“除 IGMP/MDB 外为标准 bridge/port/VLAN/STP/MDB rtnetlink 面” | 语料抽取：2 ioctl（**0 个数值**）、11 setsockopt（8 数值）、0 dev/sys/proc/ko；无 xref 表 | bridge2 是运行期 dispatch；**两个 ioctl 站点全部未解析**（0x4a780 通用 dispatcher、0x5c190 thunk）；除 0x73/MDB 组外未穷举私有 RTM 类型；与 B-02/IT-BR-01 的 fast_path 保真问题同域 | **1–1.5 人日**：解析 2 个 ioctl 调用者常量 + 扫 RTM type dispatch 表 + 对照官方 bridge2.ko |
| 4 | `sch_rate.ko`（N12） | “IMPLEMENTED（initrd 有）” | 文件存在 + net 字符串 `net/sched/sch_rate.ko`；net 加载失败即 `exit(1)` | **注：本条不满足 (b) 表驱动**（属“文件存在性”负结果），但同属方法边界且证据强度高，故单列。**文件存在 ≠ 可加载**：该 .ko 是旧件、未按 #150 重建、当前未加载、无 GPL 源（gapfix §8.4 / backend A35/C-10）。#150 `netns_ct` 128→152 B 已使 #149 构建件全失效；若 net 按需 insmod，`kind=rate` 可能失败甚至触发 exit(1) | **0.25 人日**：QEMU 用 #150 树 insmod + `/queue type add kind=rate`；失败则按 S-10 处理 |
| 5 | `nova/bin/loader`（runtime dispatch） | §2.8 一句话：“/dev/flash、/dev/mtdblock、/dev/nvme、/dev/urandom、/sys/kernel/boot_part_size” | 语料抽取：21 ioctl（16 数值）、14 dev、4 sys、2 proc；**报告未逐条裁定** 0x2285、0xc0484e41、0x80041272、0x80044604、0x8014460d 等 | loader 是服务/ELF 装载器；多个数值 ioctl 常量未归类（0x46xx flash 家族可由 roscompat 覆盖，0x2285/0xc0484e41/0x80041272/0x80044604 未说明）；平台启动/身份路径影响大 | **0.5–1 人日**：逐常量 REA + 对照 roscompat 覆盖表 |
| 6 | `nova/bin/mproxy` | §2.9 并入“标准 socket/sysfs 或官方 IPC” | 语料抽取：3 ioctl（**0 数值**）、9 setsockopt（仅 1 数值）、0 dev/sys/proc/ko | 消息代理是服务间运行期枢纽；ioctl/setsockopt 常量几乎全未解析；虽不直接承载数据面，但隐藏契约会影响服务管理/生命周期 | **0.5 人日**：3 个 ioctl 调用点 + setsockopt 参数种子 |
| 7 | `apptraffic` / `resolver` | “唯一内核私有项 = appmark” | 抽取：apptraffic 9 ioctl（6 数值，均 appmark）、2 dev、2 ko；resolver 2 dev、2 ko、17 setsockopt（6 数值） | 只逐项裁定 appmark；apptraffic 另外 3 个 ioctl 行、resolver 的 dev/ko 引用未在报告中逐条说明；应用识别服务 live | **0.5 人日**：剩余 ioctl/ko 站点定向 REA |
| 8 | `bndl/ppp/nova/bin/ppp`（3,357 函数） | “/dev/ppp,l2tp,ovpn,sstp,pptp + 模块列表已枚举” | 抽取：61 ioctl（43 数值）、12 setsockopt、5 dev、26 ko；报告列了模块列表 | PPP 插件族丰富；43 个数值 ioctl 常量未逐条归类（多数标准 TTY/PPP，但不能排除私有 0x89xx：已有 0x89f0 站点）；PPP 数据面已由 PPPoE/WG/OVPN/MACsec 板级证据部分覆盖 | **1 人日**：扫 61 个 ioctl 常量，专看 0x89xx/非标准 |
| 9 | `nova/bin/discover` | “pbacker + NETLINK 27 组 2” | 抽取：10 setsockopt（6 数值）、1 dev、4 ko；无 ioctl | 表驱动模块加载器；4 个 ko 引用未逐项列出（packet_hook/proto_agr/sch_agr 之外的第 4 个？）；PACKER 能力源本身仍未证 | **0.5 人日**：4 个 ko 引用 + setsockopt 常量 |
| 10 | `nova/bin/sys2` / `keyman` | “平台/存储面，非数据面” | sys2：43 ioctl（37 数值）、47 dev、79 sys、12 ko；keyman：20 ioctl | 面很大但被审计按平台/存储裁剪；若“health family”纳入范围，这里是温度/风扇/电压/MTD 健康契约的落点；不属通用数据面 | **1–2 人日**（仅当 health/平台健康纳入） |

### 4.3 低风险、可站得住的负结果（直接 syscall/立即数型）

| 二进制 | 负结论 | 方法/覆盖 | 为何低风险 |
|---|---|---|---|
| vrrp | NETLINK 27 组 0x3f；AF_PACKET ARP | 5 ioctl、13 setsockopt；bind 常量已解析（0x239c8） | 直接 bind/setsockopt，无表驱动名 |
| ptp | NETLINK 30 组 1/2；AF_PACKET 0x88f7 | 4 ioctl、11 setsockopt；socket/bind 已解析 | 同上 |
| romon | genl “ROMON” + mcast “rmn_packetin” | 5 socket、6 setsockopt、1 proc、2 ko | 字符串直接可见 |
| sniffer / trafflow / trafficgen / detnet | /dev 字符设备 ioctl 家族 | 0–10 ioctl，常量已解析（0x40047801 等） | 直接 /dev ioctl，无表 |
| dot1x | /dev/dot1x + NETLINK 31 + EAPOL + macsec | 7 ioctl、5 ko | 常量已解析；Boot #51 MKA PASS |
| igmpproxy | raw IGMP + /proc/net/ip_mr_* | 2 proc、13 setsockopt、0 ioctl | 标准 socket/proc |
| dhcp（bndl） | AF_PACKET + /dev/jiffies | 0 ioctl、11 socket、17 setsockopt | 标准 socket；无私有 ioctl |
| radvd / ippool6 | 标准 ICMPv6/raw + rtnetlink | 5–9 socket、19 setsockopt | 标准 |
| libumsg | 公共库（调用面由消费者可见） | 36 ioctl、13 setsockopt；关键类已反编译 | 库调用在消费者二进制中重复出现 |
| www/ssld/cloud/ntp/radius/socks/upnp | 标准 socket，0 ioctl | 0 ioctl、3–11 socket | 纯用户态 socket 消费者 |

### 4.4 本审计自身的“无问题”负结果（诚实声明：方法 + 覆盖 + 未覆盖）

| 负结论 | 方法 | 覆盖 | 未覆盖 |
|---|---|---|---|
| H 248 行 = 硬件/特性不存在 | 台账 status/note + CLI 报告 §3.1 分组 | 全 248 latest-by-id | 未独立上板复核；接受台账证据基 |
| P 127 行 = 包未安装 | 台账 + CLI 报告 §3.2 | 全 127 | 未安装/未执行（政策禁止） |
| X 25 行 = 安全禁止 | CLI 报告 §3.5 | 全 25 | 从未执行 |
| E 120 行 = 环境/凭据 | 台账 note + 报告 | 全 120 | 无 peer/WAN；可能隐藏实现缺陷（尤其 IPsec） |
| DIFF-V 98 行 = 官方无此命令 | CLI `bad command name` 探针 | 全 98 | 未逐条复核官方版本语义 |
| VRF/隧道/FAIL-STAB/OVPN/MACsec 已关闭 | 后续 PASS 行/报告（不同 ID） | 上述具体行 | 无同 ID 重跑；以独立证据交叉 |
| G01–G20 全 PASS | `gapfix_integ` §7 + backend §2.8 | 20/20 | 业务级 vs 机器门差异见 §3 |
| N01–N18 全负结果 | `gap_ledger` + backend §2.8 | 18/18 | N12 sch_rate 见 §4.2 #4 |
| 122/122 ELF 同 sha 全量 REA | 审计 §1.2 + inventory | 122/122 | 每函数深度不一；契约抽取是脚本级 |
| final_acceptance 覆盖了新增通用契约 | 39 个 transcript + 报告 §2 | G01/G34/G15/G02G10/G06G14/G16/PON | IPsec/hotspot/proxy/路由会话未覆盖 |
| “无其他通用缺口” | 审计 + G/K/N + FINALACC | 122 ELF 的字符串/调用面 | 表驱动名/未解析 ioctl（§4.2 的 10 个 suspect）——此结论因此是有边界的 |

---

## 5. 板级覆盖：已覆盖 vs 从未覆盖的通用大项

### 5.1 已在板上执行（官方 CLI/业务级）

| 通用域 | 板级证据 | 级别 |
|---|---|---|
| 隧道 | FINALACC-G01：eoip/gre/ipip add/set/remove；QEMU 7/7 | 业务级（板）+ 全类型（QEMU） |
| QoS/队列 | FINALACC-G34：pcq/sfq/red add/print/remove；IT-QOS-01 PASS（simple/tree 四向整形） | 业务级 |
| 防火墙 | FINALACC-G06G14：redirect/netmap/same/tarpit + connbytes/statistic/string/tls 规则配置；G15 FTP helper 实流 | 配置级 + helper 实流；NAT 数据面未断言 |
| layer7/appmark | FINALACC-G02G10：l7 对象/规则；appmark=0 合法，非零 INVALID（官方空应用表） | 配置级 |
| PPP | PPPoE client/server 真实会话（board19/22；WP12S11-PPP-02）；PPP monitor 10/10；PPTP client 配置 | 业务级（PPPoE）；PPTP/SSTP 仅配置 |
| WireGuard | WG 对象/peer PASS（WP12S11-IF-11 等） | 业务级（对象/peer） |
| OVPN | Boot #52：CBC/GCM 真实密文双向 5/5；TCP 模式残余 | 数据面（UDP） |
| MACsec | Boot #51：hostap MKA ↔ dot1x 首次互通，双向 ping/计数 | 数据面 |
| 路由配置 | OSPF/BGP/RIP/ISIS/PIMSM/MPLS 89 条配置级 PASS（B3C1/B3C2） | **仅配置级**；无会话/对端 |
| VRF | WP12S11-IP-13：VRF add PASS（#141） | 配置级 |
| 桥/IGMP | 桥基础/STP/VLAN tagged 正向；IGMP B2/B3/B5 PASS；B4 未行使 | 部分 |
| DHCP | server/client 生命周期 PASS；option add 官方基线 FAIL | 配置级 |

### 5.2 从未在板上执行的通用功能（13 组完全未执行）

| # | 功能族 | 台账行数 | 依据 |
|---:|---|---:|---|
| 1 | IPsec IKE/ESP/AH | 20 E | 无外部 IPsec 对端；B4 IT-VPN-01 oops 后 WP10 只做 policy add；IKE responder 仍 E |
| 2 | Hotspot | 18 E | 无 client station/portal |
| 3 | Proxy / reverse-proxy / SOCKS / SOCKSify / UPnP | 26 E | 无 client/proxy-chain/UPnP-IGD peers |
| 4 | Cloud / back-to-home | 8 E | 无 WAN/Internet |
| 5 | Backup cloud | 4 E | 无 MikroTik cloud 账号/WAN |
| 6 | RADIUS | 6 E | 无 RADIUS server |
| 7 | Keymat provider | 4 E | 无 QKD/keymat 服务 |
| 8 | ACME/SCEP 证书 | 4 E | 无 CA/WAN |
| 9 | RPKI check/query | 2 E | 无 RPKI 验证器/会话 |
| 10 | BGP session dump-saved-advertisements | 1 E | 无 BGP 会话 |
| 11 | NTP monitor-peers | 1 E | 无外部 NTP peer |
| 12 | Internet tools（e-mail/bandwidth-test/dns-update/speed-test） | 5 E | 无 Internet |
| 13 | CALEA（bridge/ip firewall/tool） | 7 N | 无 CALEA target；对 `work/kernel726/Image726.elf` 的字符串 grep 无 “calea” → 大概率官方 parity（方法边界：单字符串 grep，未 REA 官方内核 target 表），但未按 G 行裁定 |

### 5.3 仅配置级/部分/已知缺陷（10 组，未数据面闭环）

| # | 功能/项 | 状态 | 说明 |
|---:|---|---|---|
| 14 | OSPF/BGP/RIP/ISIS/PIMSM/MPLS 会话 | 配置级 PASS | 无对端；BGP dump/RPKI 为 E；MPLS TE flow 无 RSVP |
| 15 | PPTP/SSTP 真实对端 | G16 PENDING-BOARD | 仅 QEMU GRE/TLS 回环 + 板级配置 |
| 16 | Packet packing（G05） | PENDING-USER | PACKER 能力源未证实；两模块 Live |
| 17 | appmark 非零应用表 | ENV-BLOCKED | 官方 application DB 为空；内核/xt 面 PASS |
| 18 | DHCP option add | 官方基线缺陷 | 7.23.8 同样 `Unknown data type!`；官方 userspace 未变 |
| 19 | OVPN TCP half-frame | K03 PARTIAL | UDP 已 PASS；TCP 帧语义残余；`ovpn-server export-client-configuration` 文路径仅 bounded syntax probe（file-context produced=False） |
| 20 | `/tool profile` | E | WP12S11-TOOL-03：`failure: could not start`；torch/traffic-monitor PASS |
| 21 | 桥 VLAN frame-types/ingress-filtering | FAIL | WP12S11-B-02；IT-BR-02 PARTIAL |
| 22 | IT-BR-01/02 | NOT-CLOSED/PARTIAL | 见 §2.2 |
| 23 | PPP wedge 候选1 | K04 OPEN | 需 fd 级 kprobe |

**计数：23 组通用功能未数据面/业务级闭环 = 13 组完全未执行 + 10 组仅配置级/部分/已知缺陷。** 另：`/system/shell` clone 是用户侧 deferred（1–2 人日 QEMU），不计入内核心通用面；`N-1 limit-broadcasts` 是 switch Class B（设备域），不计入；container/zerotier/openflow/iot/dude/user-manager/app/tr069 为 P 类包选择，不计入；wifi/LTE/PoE/LCD/USB 等为 H 类硬件缺失，不计入。

---

## 6. 建议的廉价后续（按性价比）

| 优先级 | 动作 | 类型 | 成本 | 关闭什么 |
|---|---|---|---|---|
| P0 | QEMU：#150 树 `insmod sch_rate.ko` + `/queue type add kind=rate` | QEMU | 0.25 人日 | N12 文件存在性疑点；若失败则按 S-10 重恢复 |
| P0 | REA-only：route `FUN_00100288@0x100288` 的 0x89e1 + route ioctl/setsockopt 种子；bridge2 两个 ioctl 常量；loader 0x2285/0xc0484e41/0x80041272/0x80044604 | REA（不上板） | 1–2 人日 | S-13 #1/#3/#5；把“疑似缺口”变“已裁定” |
| P0 | QEMU 双实例：官方 ipsec CLI 配置 + ESP/AH 流量（不需要外部对端） | QEMU | 1 人日 | IPsec E 组最大的一块（20 行） |
| P1 | 板级/ QEMU：桥 VLAN `frame-types` 负例 + IT-BR-01 洁净拓扑（lan2↔lan3 短接或 QEMU 软件桥） | 板/QEMU | 0.5–1 人日 | WP12S11-B-02 / IT-BR-01/02 |
| P1 | 板级：G02 后重跑 `/tool apptraffic`（菜单/统计；非零 mark 仍应 INVALID） | 板 | 0.25 人日 | 4 条 stale N 行 |
| P1 | QEMU：G16 PPTP/SSTP 双实例真实对端 | QEMU | 1 人日 | G16 PENDING-BOARD |
| P2 | QEMU：OSPF/BGP 双实例会话 + 路由表验证 | QEMU | 1–2 人日 | 路由协议“仅配置级” |
| P2 | REA：net 表驱动名表种子化（qdisc/xt/genl/ETHTOOL cmd） | REA | 2–3 人日 | S-13 #2 的方法边界 |
| 不做 | `/system/shell` clone、N-1 limit-broadcasts、trex PON 模块、UBI image_seq | 用户/设备决策 | — | 已裁定/待决策，非通用数据面 |

---

## 7. 证据与哈希

- 本报告：`generic_completeness_20261211.md`（本目录）
- 全量非 PASS 444 行：`nonpass_rows.tsv`
- 同目录 `SHA256SUMS`（两项 + 关键源文件复算值）
- 台账追加行：`XG040G-GENERIC-AUDIT`（repo 快照，append-only；status=PARTIAL，note 含本报告 sha256）
- 所有源哈希见 §1.1；官方二进制哈希见审计报告 §1.1/§7

---

## 附录 A：deferred/parked leads 分类（任务书第 3 项）

| 线索 | 来源 | 领域 | 状态 | 通用? | 说明 |
|---|---|---|---|---|---|
| N-1 limit-broadcasts | `NOTES_WP7_REALDEV.md` 2444 | 设备（switch Class B） | 未启动 | 否 | 0.5 人日板测；唯一可能部分覆盖 C17 的缝隙 |
| `/system/shell` clone | 同上 2445–2446 | 用户侧/平台 | 未启动 | 否（非内核） | 1–2 人日 QEMU；红线之下唯一“敲 CLI 驱动硬件”形态 |
| OVPN TCP half-frame | gap_ledger K03 | 通用 VPN/PPP | PARTIAL | **是** | UDP/CBC/GCM Boot #52 PASS；TCP 帧语义未闭环 |
| IT-BR-01 | ledger/backend C-07 | 通用 bridge（fast-path punt） | NOT-CLOSED | **是** | 400/400 未复现；洁净拓扑重跑待 |
| IT-BR-02 | gap_ledger K06/C-08 | 通用 bridge（VLAN filtering） | PARTIAL | **是** | 依赖 IT-BR-01；frame-types 语义见 B-02 |
| connection print 偶发挂起 | final_acceptance §4.5/C-04 | 通用 netfilter（conntrack UI） | PARTIAL/低优 | **是** | conntrack 激活期一次 ~4 min；不可复现 |
| QEMU74 CLI 门 | final_acceptance §2.0 | 环境/凭据 | PENDING | 否 | 需 QEMU_ROS_PASSWORD；板级等价门已由 G01 关闭 |
| PHASEB LED 目视 | backend A55/C-09 | 设备（PON LED） | PARTIAL/PENDING-USER | 否 | 无 leds-gpio 驱动；trigger 可见 |
| nf_reject_ipv4/6 + sch_rate 旧件 | gapfix §8.4/C-10 | 通用 netfilter/QoS | ABSENT-ON-PURPOSE | 部分 | 前者 built-in；后者 N12 见 §4.2 #4 |
| trex PON 模块 | gapfix §8.3/C-05 | 设备（PON） | ABSENT-ON-PURPOSE | 否 | 无消费者；未重建 |
| appmark app-table | backend A29/C-03 | 通用（应用识别） | ENV-BLOCKED | **是** | 官方 DB 空；内核/xt PASS |
| UBI image_seq | backend C-11 | 设备/存储 | ENV-BLOCKED/决策门 | 否 | 只读 raw 扫描 vs 内核放宽 |
| slab drift | FINALACC-MEMLEAK / SLABDRIFT-001 | 平台稳定性（traffic_gen/skb_bin） | IN-FLIGHT | 否（测试工具/平台） | Boot #82 实测 +11.8 kB/s、41.5 MiB/h、无平台期；根因指向 traffic_gen/skb_bin |
| S-11 / Boot #83 | ledger ETHSTATS-S11/A62 | 设备（GDM 统计） | IN-FLIGHT | 否 | `en7581_fp.ko 66403c48…` 已构建，Boot #83 待排期 |
| backend 4 slots + VLAN offload | backend C-19/§3.2 | 设备（switch 后端） | 4 NULL=ABSENT；VLAN offload OPEN | 否（VLAN offload 桥特性属混合） | S3 裁定 3 死槽；`ioctl` 扩展面未填；C-19 待 S-1 裁定 |
| health family | 任务书点名 | 平台/设备健康 | 未见落盘波次 | 否 | 本轮 grep `pon_campaign/*.md`+ledger+board 账未找到名为 health family 的在飞物；`/system health` 与 `/system health settings` 两条只读用例 PASS；若指 EN7581 温度/风扇/电压传感器族，属设备域，无通用数据面契约 |

## 附录 B：非 PASS TSV 结构

`nonpass_rows.tsv` 444 行，列：`id, status, area, reason, path, note500`。area ∈ {GENERIC, DEVICE, PACKAGE, USER-POLICY, ENV, CREDENTIAL, PLATFORM, ENV/CRED}。reason 见每行；排序按状态（P→E→X→N→D→DIFF-V→PARTIAL→…）再按 area/id。**这是“每一个非 PASS 行”的完整清单**；H 248 行因属关闭的 N/A 未列入（如需可同样导出）。

## 附录 C：审计覆盖声明

- 122/122 userspace ELF 同 sha 全量反编译（审计 §1.2）；149 ELF 清单含 27 .ko（本审计不深挖 .ko 内部）。
- 本审计**未**重新 REA 任何二进制（S-13 只给排名与成本，不执行）；route 0x89e1 的结论来自既有伪代码 `work/pseudocode_user/nova__bin__route/functions/0x100288.c` 的阅读，不是新 REA。
- 本审计**未**上板、未 QEMU、未改代码、未提交；仅新增本目录报告/TSV/SHA256SUMS 与一行台账。
- 诚实边界：所有“已关闭/无问题”结论的方法、覆盖、未覆盖已列于 §4.4；所有“可疑”结论只到“需定向复核”，不预设缺口成立。

（完）
