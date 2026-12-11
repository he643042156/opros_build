# 官方 net 分派表种子化 REA（S-13 #2 深度复核）— XG-040G-MD / RouterOS 7.26beta7

- 日期：2026-12-11（CST）
- 角色：S-13 重量级 REA 子 agent（只读研究；未改代码、未上板、未 commit）
- 上游依据：`generic_completeness_20261211.md`（sha256 `665d7e71…`）§1.3/§4.2 #2 与方法边界
- 目标：`work/rootfs/nova/bin/net`，sha256 `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`
  （ARM32 ET_EXEC，image base `0x10000`；与 REA decompile-index `target_sha256` 一致）
- 交付根 `$V = .../staging/wp12/pon_campaign/net_seed_rea_20261211`
- 本报告只对**通用层 net 的分派面**负责；板级/数据面语义不在本波范围。

---

## 0. VERDICT（结论先行）

审计把 `net` 列为 #2 嫌疑，依据是 GSTATS 先例（表驱动调用面被立即数扫描漏掉）。
本波对四个族做了**种子化**复核，**嫌疑成立但形态与审计预期不同**：

| 族 | 判定 | 关键事实 |
|---|---|---|
| a. qdisc | **PARTIAL（2 个新缺口）** | 找到审计要求的“kind 名 → 模块”全链：29 组模块描述表 `0x1d2a58` + 126 槽路径数组 `0x1d2cb0` + 按需加载器 `FUN_0002d9a8` + queue-kind switch `FUN_00096a04`。`red/sfq/pcq/htb/cls_fw/cls_linear/imq/sch_rate` 路径可达；**`codel` 全缺**（config=n + 全树无 .ko）；**`cake` 路径别名缺失**（文件在 `net/sched/sch_cake.ko`，net 请求 `kernel/net/sched/sch_cake.ko`）；`fq_codel` 由内核内置覆盖 |
| b. xt/target | **PARTIAL（1 个链路级缺口 + 若干模块级）** | T2 名表 94 个去重 .ko 路径全部枚举（另有 31 个其它功能的直接 insmod 字面量，见 O1）。42 个内置覆盖、24 个精确路径可载（含 `xt_tls/xt_layer7/xt_misc/ipt_SAME/ipt_TARPIT`）。**14 个 `ebt_*` 匹配模块在 Boot #84 FIT 中无 `/lib/modules` 别名 → net 的 insmod 必然 ENOENT**（文件在树内，只差别名；`ebt_ulog/ebt_snif` 属真缺件）；`xt_mac` 同类。真缺件：`xt_tcpmss(match)/xt_helper/xt_realm/ip6t_NPT` 与厂商私有 `xt_ein(EINAT)/ipt_psd/ulog 家族/snif 家族` |
| c. genl/netlink | **PARTIAL（1 个日志族缺口）** | net 消费两个 genl 家族：`wireguard`（配置，上游模块提供，前提是模块已加载）与 **`wglog`（WireGuard 日志，厂商补丁族；我方上游 wireguard.ko 命中 0 次，厂商件命中 2 次）→ GAP**。NETLINK-31 由 `switch_nl.c` 提供（协议 socket + op/obj 分派；芯片类对象 `-EOPNOTSUPP` 为已文档化边界 A09/C-13）；NETLINK-27/29 分别由 packet_hook 与 addrlist 提供，正面闭合 |
| d. ETHTOOL/私 ioctl | **PARTIAL（kernel 侧 1 个私有 cmd 缺口 + GDM 低危降级）** | 从**数据结构而非立即数**枚举出 net 的全部 13 个 ethtool cmd：`0x03/0x0a/0x0b/0x0c/0x12/0x13/0x1a/0x1d/0x37/0x4c/0x4d/0x50/0x51`——比 S-11 多出 `0x0b/0x0c/0x12/0x13/0x1a/0x4d/0x50/0x51` 八个（其中 `0x4d=SLINKSETTINGS`、`0x51=SFECPARAM` 为写路径）。switch 端口 `ethtool_ops` 全回答；GDM 口缺 FEC/pause/EEPROM/self-test（EOPNOTSUPP，低危候选）。`0x89f0..0x89fe` 全部有回答方（switch.ko / tunnel / mesh），该窗口正面闭合；**另发现 0x894d（0x89f0 窗口之外）：厂商 5.6.3 内核 dev_ifsioc 有专门 case，我方 6.18 无此 case → 候选 `XG040G-NET-PRIV-894D`（net 2 个调用点）** |

**S-13 覆盖声明**：本波不是“全量重跑”，而是**对四个族的关键名表/命令表/回调表做种子化枚举**；
枚举完整性有边界（见 §8），未覆盖项已逐条列为 continuation point，不冒充穷尽。

---

## 1. 基线、方法与 REA 执行记录

| 项 | 值 |
|---|---|
| 官方 net | sha256 `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`；1,846,012 B |
| REA 语料 | `work/pseudocode_user/nova__bin__net`：REA 6.10.1 + Ghidra 12.2，profile `67e3bc83…`，inventory 8,329 / 写出 7,669 函数 |
| 内核配置基线 | 内核 #151 `.config` sha256 `ebc22197ec9d3fd758ae716f1cdf6891e3db7d5b366e6c28d8d7af78daaacd66`；内核 #152 为 #151 的 MFC 补丁（配置无 delta，见 `mfc_scrate_20261211.md`） |
| 实际上板镜像 | Boot #84 FIT `/srv/tftp/xg-md/xg-md-boot84-vlanmfc.itb` sha256 `c2147adef8be44bc5efb1cdeb55efbbe292e413e58853c6cd5cf0b57315911f8`；ramdisk 成员 108,028,640 B（`dumpimage -T flat_dt -p 2` 提取） |
| initrd 模块面 | 576 个 .ko 成员；280 个唯一相对路径；193 条 `lib/modules/6.18.60/*` 别名符号链接；`modules.dep` 仅 1,541 B / 35 条；`/sbin` 只有 `tc`（无 modprobe） |

**方法链（可复核）**：
1. **数据表解析**（离线，对象=制品字节）：ELF 节区/PT_LOAD → 全 .data/.data.rel.ro/.rodata 指针扫描（`work/scan2.py`、`work/tables.json`、`work/dispatch_tables.json`）。
2. **REA 种子化证据**（服务器端，target sha 校验）：
   - `rea inspect-native-load-image`：image base `0x10000`、ARM:LE:32:v8（evidence `ev_…`，见 `evidence/rea_load_image.json`）。
   - `rea xrefs net 0x186e9f`（`net/sched/sch_pcq.ko` 字符串）→ 唯一入引用 **`0x1d2cd0`**（evidence `ev_d047cec5…`，`evidence/rea_xrefs_sch_pcq.json`）。证明字符串指针数组与数据槽位真实存在。
   - `rea read-bytes net 0x1d2a58 --length 1100`：三次尝试中两次在 330 s provider 启动期限超时（服务端并发负载；错误 JSON 在 `evidence/` 留存），第三次延长至 600 s 后执行；无论成败，表字节均另有制品文件逐字节解析与成功 xrefs 的交叉核对（边界见 §8）。
3. **消费者链**：语料伪代码逐函数核对（下列行号为语料文件行号）。
4. **模块可达性**：按 libumsg `insmod` 真实路径构造（`/lib/modules/<uname>/<path>`，`nv::findFile` 仅先搜 `/pckg`；Boot #84 initrd **无 /pckg**、`/sbin/modprobe` 不存在、`modules.dep` 仅覆盖启动集）→ 对 Boot #84 FIT ramdisk 逐路径解析符号链接（`work/cpio_resolve.py`，日志 `work/cpio_resolve_boot84fit.log`）。

> 方法纠偏：旧扫描器把整个第一个 PT_LOAD（RX 段，含 .rodata）都当成可执行段，
> 会把字符串指针误判为函数指针（本波 `dispatch_tables.json` 已按**节区**重新分类；
> `.text` 实际范围 `0x1db80..0x186830`）。

---

## 2. net 分派表清单（table inventory）

原始检测量（节区感知、4 字节对齐；启发式）：**code-array 1,486 段**（其中 vtable 型 296、跳表型 124、混合 1,066）、
**string-array 152 张**、结构体串（按 0x8/0xc/0x10/0x14/0x18/0x1c/0x20 步长）5 族。
以下为**经消费者/语义确认**的生产性分派结构：

| # | 地址范围 | 槽/记录 | 类型 | 驱动方式 | 用途 | 消费者（证据） |
|---|---|---|---:|---|---|---|
| T1 | `0x1d2a58..0x1d2c9b` | 29×0x14 | 描述符数组 | **数据驱动** | 模块组 `{id, char** paths, dep-id…, -1}`；id 0..0x1c，`-1` 终止 | `FUN_0002d9a8`（0x2d9a8）；初始化 `FUN_00024cbc` L187-197 |
| T2 | `0x1d2cb0..0x1d2ea7` | 126（非空 100） | 字符串指针数组 | **数据驱动** | 94 个不同 .ko 路径（含 ebt/xt/sch/…），NULL 分隔 | T1 各组 `paths` 字段 |
| T3 | `0x1c4780..0x1c48e7` | 11×0x1c | 记录数组（代码+数据） | 代码寻址+数据 | NETLINK-31 订阅/回调注册 `{ctor,0,0,dtor,inner1,inner2,thunk}` | `SwitchNetlink::start` `FUN_0017d788`（F3 波证据；本波复核字节） |
| T4 | `0x1af000..0x1af1a0` | — | 类 vtable 簇 | 代码寻址 | SwitchOps/端口类方法表 | S-11 E19（`rea read-bytes` 4,608 B） |
| T5 | `0x1d2eb8..0x1d3047` | 20×0x14 | 记录数组 | **数据驱动** | 板名→型号 id `{name1,len,name2,len,value}`（RB/CCR/CRS/…） | `FUN_0002bee0`（0x2bee0） |
| T6 | `0x1a5a4c..0x1a679c` 等 | 53/35/34/29/23/19… | 字符串数组 | 数据驱动 | SFP/PHY/端口能力名表（`sfp-sfpplus`/`sfp28-`/`mgmt`） | 名称匹配路径 |
| T7 | `0x1d200c..0x1d2a50` | 658 | PLT/GOT | 代码寻址 | 动态链接 | 加载器 |
| T8 | `.rodata` 295 段 | 3..658（中位 66） | vtable 型 | 代码寻址 | C++ 类方法表（`nv::Handler` 消息分派等），含 `<EXTERNAL>::nv::Handler::loadPermData` 槽 | 运行期虚分派 |
| T9 | `.rodata` 124 段 | 3..42（中位 10） | 跳表型 | 代码寻址 | switch 跳转表（case 标签为函数内地址） | `switch()` |
| T10 | `.init_array` `0x1d1e44` | 2（`_INIT_0/_INIT_1`）+ `.fini_array` 1 | 代码指针 | 代码寻址 | 全局构造/析构（`_INIT_1=0x184240` 构建 xt 模块静态表） | 加载器 |

> 说明：T8/T9 的“vtable/跳表”分类是目标集启发式（目标在函数入口或 PLT ≥80% → vtable；
> 目标在函数体内 ≥80% → 跳表）；**未逐表做 xref 穷举**，故只作为清单规模，不据此下功能结论。
> T1/T2/T3/T5 是本次实际取证的**运行期分派面**。

---

## 3. 族 a：qdisc — kind 名→模块→加载链（完整消费者链）

### 3.1 机制（逐函数证据）

1. **静态数据**（.data，可执行内无重定位、与 REA 内存一致）：
   - `0x1d2a58 + id*0x14` = `{id, paths, dep1, dep2, …, -1}`；`paths` 为 NULL 终止的 `char*` 数组；
     组 21..28 是 qdisc/classifier 组，组 0..20 是 netfilter/ebtables 组（解析全文 `evidence/E02_module_table_parse.txt`）。
   - `0x1d2cb0` 起的字符串数组含 94 个 .ko 路径（`evidence/E08_module_chain_datadump.txt`）。
2. **加载器** `FUN_0002d9a8(mgr, group_id)`（`functions/0x2d9a8.c`）：
   惰性建组对象；**递归**加载 `dep` 组；对每个 path 调 `FUN_000293ec(path,args)` → libumsg `insmod`。
   失败不中止（返回值不检查；libumsg 对 ENOENT 不打印）。
3. **路径构造**：libumsg `insmod` = `"/lib/modules/" + uname.release + "/" + path`，先 `nv::findFile` 搜 `/pckg`（`lib__libumsg.so/0x52c40.c`、`0x52a6c.c`）。
   Boot #84 initrd 无 `/pckg`，故**精确路径可达性 = 是否在 `/lib/modules/6.18.60/<path>` 存在（含符号链接）**。
4. **queue kind switch** `FUN_00096a04`（`0x96a04.c` L69-220）：`switch(queue_row->kind)`：
   - case 3 → group 0x18（`sch_red`）；case 4 → 0x17（`sch_sfq`）；case 5 → 0x19（`x_tables, ip6_tables, sch_pcq`）；
   - case 8 → 0x1a（`sch_codel`）；case 9 → 0x1b（`sch_fq_codel`）；case 10 → 0x1c（`sch_cake`）；
   - case 1/6/7/default 不请求 qdisc 模块（pfifo/noqueue/内置）。
5. **HTB** `FUN_00099774`（`addHTBNode`，`0x99774.c` L40-50）→ group 0x15（`sch_htb` + `cls_fw`）。
6. **classifier**：`cls_linear`/`cls_fw` 属组 22/21；`imq` 属组 22。

### 3.2 判定表（对 Boot #84 FIT 实测可达性）

| kind（net 内部） | group | net 请求路径 | 内核 config | FIT 可达 | 判定 |
|---|---:|---|---|---|---|
| 3 RED | 0x18 | `kernel/net/sched/sch_red.ko` | `NET_SCH_RED=m` | YES（→ros/…/kernel/…） | **COVERED** |
| 4 SFQ | 0x17 | `net/sched/sch_sfq.ko` | `NET_SCH_SFQ=m` | YES | **COVERED** |
| 5 PCQ | 0x19 | `net/sched/sch_pcq.ko` | OOT `sch_pcq` | YES | **COVERED**（另需 `x_tables/ip6_tables`，均内置 y） |
| 8 CoDel | 0x1a | `kernel/net/sched/sch_codel.ko` | `NET_SCH_CODEL=n` | **NO（全树无文件）** | **GAP** → `XG040G-NET-QDISC-CODEL` |
| 9 FQ-CoDel | 0x1b | `kernel/net/sched/sch_fq_codel.ko` | `NET_SCH_FQ_CODEL=y` | NO（.ko 缺） | **COVERED（内置）**：qdisc kind 存在，insmod 失败无影响 |
| 10 CAKE | 0x1c | `kernel/net/sched/sch_cake.ko` | `NET_SCH_CAKE=m` | **NO**（仅在 `ros/…/net/sched/sch_cake.ko`，无别名） | **GAP（provisioning）** → `XG040G-NET-QDISC-CAKE-PATH` |
| HTB | 0x15 | `kernel/net/sched/sch_htb.ko` | `NET_SCH_HTB=m` | YES | **COVERED** |
| cls_fw（HTB 伴生） | 0x15 | `net/sched/cls_fw.ko` | `NET_CLS_FW=n`（OOT 件） | YES | **COVERED** |
| cls_linear | 0x16 | `net/sched/cls_linear.ko` | OOT | YES | **COVERED** |
| imq | 0x16 | `drivers/net/imq.ko` | OOT | YES | **COVERED** |
| rate（N12） | 定时器回调自加载 | `net/sched/sch_rate.ko` | OOT；#152 重建 `a7e787f4…` | YES | **模块级 COVERED**；官方 console `.mem` kind 枚举无 `rate`（Boot #84 §4），**CLI 不可达** —— 审计 #4 候选关闭 |

**qdisc 结论**：审计“sch 模块路径被 net 显式引用”成立，且现在有完整链；`sch_rate` 的
“文件存在≠可加载”担忧已由 Boot #84（模块级 insmod rc=0 + `registered ret=0`）与 #152 重建件覆盖；
但 queue kind 面新增两个真缺口（codel 缺件、cake 路径别名缺失），codel 是**功能级**（官方 CLI 可见 kind）。

---

## 4. 族 b：xt/target — 名称/模块表与覆盖判定

### 4.1 表与消费者

- 名称来源：net 侧动作名在 .rodata（`snat/ulog/ULOG/SNIF/addrlist/psd/layer7/ADDRLIST/FASTPATHCONN/FASTPATHCONN6/TARPIT/MASQUERADE/SNAT/NETMAP/EINAT` 等，VA 0x18de…-0x18ef…），
  内核件路径全部来自 T2（94 个不同 .ko）；组 5/6/7/14/15/16/17/18/19/20 对应 netfilter/ebtables 表族。
- 消费者：各 firewall 表对象把组 id 存于 `+0x16c`，规则安装前 `FUN_0002d9a8(mgr, id)`（例：`0xc66d0.c` 容器建表加载组 10-0x11；`0xbc45c/0xbc7d4/0xbc9a4/0xb69f8/0xb6d18/0xaf144/0xaf418/0xb7048` 分别设 0xa..0x11；`0xa6408/0xa66e4` 设 0x14；`0xa6ad8` 设 0x13）。
  ebtables 组 0x13/0x14 依赖 0x12（组 18）→ 使用 ebtable_filter/nat 时**递归加载全部 17 个 ebt 匹配 + ulog/snif**。
- net 不携带 xt revision 号（按名交给内核 xtables），故判定以“名→模块是否可加载”为准。

### 4.2 覆盖矩阵（94 个不同路径全量，明细 `evidence/E07_qdisc_xt_verdict.tsv`）

| 类别 | 数量 | 代表 |
|---|---:|---|
| **COVERED-BUILTIN**（config=y，insmod 失败但功能在核内） | 42 | `x_tables/xt_tcpudp`(NETFILTER_XTABLES=y)、`ip_tables/ip6_tables`、`iptable_{filter,mangle,nat,raw}`、`ip6table_*`、`nf_nat`、`xt_nat(SNAT/DNAT)`、`xt_MASQUERADE`、`xt_mark/multiport/conntrack/connmark/hashlimit/dscp/length/addrtype/policy/CT/TCPMSS/DSCP/HL/hl`、`ipt_REJECT/ip6t_REJECT`、`ip6t_eui64/ipv6header`、`nf_defrag_*/nf_reject_*/nfnetlink/nf_conntrack_netlink`、`nf_conntrack_ipv4/6` |
| **COVERED-MODULE**（精确路径可载） | 24 | `xt_REDIRECT/xt_NETMAP/xt_connbytes/xt_statistic/xt_string/xt_physdev/xt_misc/xt_layer7/xt_tls`、`ipt_SAME`、`ipt_TARPIT(→xt_tarpit)`、`ebtables/ebtable_filter/ebtable_nat`、`ts_kmp`、`appmark`、qdisc 组 |
| **GAP-provisioning**（树内有件，路径别名缺失） | 15（另族 a 的 `sch_cake`） | **14×`ebt_*` 匹配**（`ebt_802_3/arp/arpreply/dnat/ip/ip6/limit/mark/mark_m/pkttype/redirect/snat/stp/vlan`）→ 实测 `lib/modules/6.18.60/kernel/net/bridge/netfilter/ebt_*.ko` 无别名；`xt_mac.ko` 仅 `net/netfilter/xt_mac.ko` |
| **GAP-absent** | 12 | `xt_tcpmss`(match；target 内置)、`xt_helper`、`xt_realm`、`ip6t_NPT`（`IP6_NF_TARGET_NPT=n` 且无件）、`xt_ein`(EINAT)、`ipt_psd`、`misc/ulog`+`ipt_ulog`+`ebt_ulog`、`misc/snif`+`ipt_snif`+`ebt_snif`（后 7 项为厂商自定义/遗留件） |

**链路级新发现**：14 个 `ebt_*` 匹配模块与 `xt_mac` 是“**树内有件、net 按官方路径不可达**”——
与 GSTATS 先例同类：不是“没有模块”，而是**initrd 别名表未覆盖**。桥过滤/桥 NAT 的
match 规则（`ebt_ip`/`ebt_vlan` 等）在当前 Boot #84 镜像上会在规则安装时失败；
既有 `TC-INTERFACE-BRIDGE-FILTER/NAT PASS`（2026-11-29，lifecycle/negative-action 级）早于 #84，
不含 match 语义，**不能据此判负**。

---

## 5. 族 c：genl / NETLINK

### 5.1 genl 家族（NEW）

| 家族名 | net 消费点 | 用途 | 我方 | 判定 |
|---|---|---|---|---|
| `wireguard` | `FUN_000d4398`（`0xd4398.c` L20-33）：`CTRL_CMD_GETFAMILY(3)+CTRL_ATTR_FAMILY_NAME(2)="wireguard"` | WG peer 配置命令（cmd 5/0x305 等） | 上游 `CONFIG_WIREGUARD=m`，`WG_GENL_NAME="wireguard"`（`drivers/net/wireguard/netlink.c:759`）；**前提是该模块已加载** | **COVERED（条件）** |
| `wglog` | `FUN_000dc5d4`（`0xdc5d4.c` L57-90）：解析 `"wglog"` 家族 → `socket(16,3,16)` → `bind` → `setsockopt(NETLINK_ADD_MEMBERSHIP 0x10e, group 1)` → `ThinRunner::addSocket` | WG 日志事件流 | 上游 wireguard.ko **无 `wglog` 字符串**；官方厂商 `rootfs/lib/modules/5.6.3/kernel/drivers/net/wireguard/wireguard.ko` **含 2 处** | **GAP** → `XG040G-NET-GENL-WGLOG`（日志面；WG 数据面不受影响） |

**附带观测（不在四族内，供模块供给方）**：net 请求 `kernel/drivers/net/wireguard/wireguard.ko`；
Boot #84 FIT 仅提供 `ros/lib/modules/6.18.60/kernel/drivers/net/wireguard/wireguard.ko`，
无 `/lib/modules` 别名 → net 的 insmod 失败；若 WG 未由别处预加载，`/interface wireguard`
创建会失败。本波未上板，不判定现状（边界 §8-O1）。

### 5.2 NETLINK-31（switch.ko 控制面）

- net 侧：T3 表（`0x1c4780..0x1c48e7`，11 条记录）为 `SwitchNetlink::start()` 注册的回调集；
  F3 波已闭合 10 个订阅类型（0x108/0x202/0x203/0x205/0x206/0x207/0x300/0x800/0x801/0x803），
  回调均为**事件通知**（L3HW/端口/模块/链路序列化），无计数器（F3 §4.1；本波复核表字节）。
- 我方回答方：冻结 `switch_nl.c` —— 协议 31 socket（`switch_nl.c:412 netlink_kernel_create(...,SW_NL_PROTO=31)`）、
  `sw_handle_msg()` op/obj 分派（`switch_nl.c:247`）、广播仅 group 4（`switch_netlink_multicast_ex` `switch_nl.c:367-390`，调用点 `switch_dev.c:750`）。
- **判定：CONTRACT-COVERED（文档化边界）**：芯片类对象/事件为 `-EOPNOTSUPP`，
  官方实际控制通道是 `0x89F0–0x89FE` ioctl（`backend_inventory A09/C-13`、`A23 ABSENT-ON-PURPOSE`）；
  net 的 10 个 group 掩码无逐组生产者，属既有 A09 边界，非新缺口。

### 5.3 其它 netlink 协议（正面）

| proto | net 使用点 | 我方回答方 | 判定 |
|---:|---|---|---|
| 0 (ROUTE) | `0x24cbc` 主初始化、`0x5dd38`(groups 0x104) 等 | 内核 rtnetlink | COVERED |
| 12 (NETFILTER) | `nv::Netlink(p,0xc,0,…)` `0xc2fb8.c` | 内核 nfnetlink（`NETFILTER_NETLINK=y`） | COVERED |
| 16 (GENERIC) | `0xd1b90/0xdc5d4` | 内核 genetlink | COVERED（家族级见 5.1） |
| 27 | `socket(16,3,0x1b)` `0x3b6b8.c:96`、`0x41dd0.c:349` | packet_hook `FP_NETLINK_PROTO 27`（`packet_hook.h:29`,`fwdfast.h:28`） | COVERED |
| 29 | `socket(16,3,0x1d)` `0xc526c.c`（`ADDRLIST netlink`） | packet_hook `addrlist.c:46/607`（proto 29） | COVERED |

---

## 6. 族 d：ETHTOOL / 私有 ioctl

### 6.1 ETHTOOL 命令全集（数据驱动，非立即数）

由 `nv::ifreqDataIoctl(...,0x8946)` 包装器 `FUN_0002b154`（`0x2b154.c:25`）的**全部调用者**及其请求结构首字得到；
另含 `nv::ifreqIoctl` 直接站点（`0x654e4.c:59`）：

| cmd | 名称 | net 站点（语料） | 语义 | 我方覆盖 |
|---:|---|---|---|---|
| 0x03 | GDRVINFO | `0x4a314.c:44` | 驱动名/总线名 | 所有 netdev（内核核心）**COVERED** |
| 0x0a | GLINK | `0x3d4f4.c:46` | link up/down | **COVERED** |
| 0x0b | GEEPROM | `0x38f1c.c:34/37`、`0x392bc.c:40-43`、`0x43a28.c:34-37` | 读 EEPROM/SFP 数据 | switch 端口 `switch_port_ethtool_ops` **COVERED**；GDM 口无回调 |
| 0x0c | SEEPROM | `0x38f1c.c:29/51`、`0x4accc.c:354` | 写 EEPROM | switch 端口 **COVERED**；GDM 无 |
| 0x12 | GPAUSEPARAM | `0x410f0.c:288`、`0x41dd0.c:401`、`0x43d08.c:141` | pause 状态 | switch 端口 **COVERED**；GDM 无 |
| 0x13 | SPAUSEPARAM | `0x410f0.c`（set 分支） | 设 pause | switch 端口 **COVERED**；GDM 无 |
| 0x1a | TEST | `0x4accc.c:264`、`0x654e4.c:53` | 自检 | switch 端口 `switch_self_test` **COVERED**；GDM 无 |
| 0x1d | GSTATS | `0x36814.c:42`（S-11） | 统计块 0x3f0 | switch + `en7581_ethstats` **COVERED**（S-11，Boot #83+） |
| 0x37 | GSSET_INFO | `0x36814.c:31`（S-11） | 统计个数 | 同上 **COVERED** |
| 0x4c | GLINKSETTINGS | `0x2185c.c:49`、`0x410f0.c:172-175`、`0x41dd0.c:425`、`0x451d0.c:31` | 链路设置（5.6 方言 nwords=3） | switch + GDM（F1/F2 compat patch）**COVERED** |
| 0x4d | SLINKSETTINGS | `0x410f0.c:272-275`（natsemi 复调 283） | 设链路设置（写） | switch `switch_port_set_settings`；GDM4（eth1）`set_link_ksettings` **COVERED** |
| 0x50 | GFECPARAM | `0x41dd0.c:414`、`0x43d08.c:155`、`0x451d0.c:49` | FEC 状态（读） | switch 端口 `switch_get_fecparam` **COVERED**；GDM 无 → 候选 `XG040G-NET-ETHTOOL-GDM-SUBSET` |
| 0x51 | SFECPARAM | `0x410f0.c:297-316` | 设 FEC（写） | switch 端口 `switch_set_fecparam` **COVERED**；GDM 无 |

我方 `ethtool_ops` 证据：switch 端口表 `switch/switch_port.c:2347-2363`（drvinfo/link/eeprom len,get,set/pause get,set/self_test/strings/stats/sset_count/link_ksettings get,set/fec get,set）；
GDM 表 `en7581_fp_work_lag/en7581_dp.c:493-500`（仅 drvinfo/link）与 `:951-955`（PON，仅 drvinfo/link/ksettings）；
master `en7581_main.c:241-247`（drvinfo/link/strings/stats）。

### 6.2 私有 ioctl `0x89f0..0x89fe`（回答方面）

| cmd | net 站点 | 回答方（我方源） | 判定 |
|---:|---|---|---|
| 0x89f0 | `0x63410`、`0x41dd0` | `switch/switch_port.c:1910`（variant+master 名） | COVERED（S-11 E17） |
| 0x89f1 | `0x63410`、`0x41dd0` 等 | `switch_port.c:1917`；tunnel `packet_hook/tunnel.c:1046` | COVERED |
| 0x89f2 | `0x8e614/0x174f28`（S17/TG）、tunnel del | `switch_port.c:1905`；`tunnel.c:1071` | COVERED |
| 0x89f3 | 同上 | `switch_port.c:1900`；`tunnel.c:1077` | COVERED |
| 0x89f4 | （无 net 站点命中） | `switch_port.c:1898`（隔离） | COVERED（内核侧） |
| 0x89f5 | mesh add `0xf5048.c:95`；switch mirror `0x174f28.c:57` | `mesh/mesh_ioctl.c:102`；`switch_port.c:1893`（按设备语境） | COVERED |
| 0x89f6 | mesh 语境、`vnd` 调制解调器路径 `0xf76d8.c:54`、`0x114290.c:116` | mesh.ko；`vnd`=modem 设备（本板无，H） | COVERED/本板不适用 |
| 0x89f7 | （本波未见 net 站点） | `mesh/mesh_abi_check.c:5`（0x214 结构） | 内核侧闭合 |
| 0x89f8/0x89f9 | `0x60384/0x603d4/0x60418/0x6047c` | `switch_port.c:2226/2208`（读/写寄存器批） | COVERED（S-11 E16：配置/PHY/SERDES/S17/QoS，无统计语义） |
| 0x89fa | `0x63410` | `switch_port.c:1890`（port id） | COVERED |
| 0x89fb..0x89fd | `0x89f8c/0x89fc4/0x6dd08` | `switch_port.c:2193-2203`（0x89fe mux 子命令） | COVERED |
| 0x89fe | 多站点（子命令复用器） | `switch_port.c:1804/2103`（`type->ioctl` 分派） | COVERED |

**判定**：`0x89f0..0x89fe` 窗口**正面闭合**；数字语义按设备语境（switch / tunnel / mesh）区分，
回答方均为冻结/既验证模块；`vnd` 属 modem 硬件面（本板无）。

### 6.3 窗口外私有 cmd 0x894d（新发现）

- net 站点：`0x41dd0.c:486-496`、`0x410f0.c:80-86`（经 `nv::ifreqIoctl` 原样下发，buf 首字 = netdev 私有字段 +0x40/+0xf4）。
- 厂商内核 5.6.3：`kernel726/pseudo_core/functions/0x62c2d0.c:117-132`（dev_ifsioc）为 0x894d 增加专门 case：
  检查 IFF 位 → `netdev_ops[+0x80](dev, ifr->u32)` → 成功且 priv_flags bit0 时 `call_netdevice_notifiers(0x23)`。
- 我方：6.18 源码与 modsrc **均无 0x894d**；上游 sockios.h 无定义；6.18 dev_ioctl 对 <0x89f0 的未知 cmd
  不落 ndo_do_ioctl/siocdevprivate → 返回 -EOPNOTSUPP。
- 判定：**GAP 候选 `XG040G-NET-PRIV-894D`**（kernel dev_ifsioc 兼容 case 缺失；回调语义待续 REA）。

---

## 7. 新缺口候选（ledger 候选，证据 + 边界）

| ID | 严重度 | 证据链 | 边界 |
|---|---|---|---|
| `XG040G-NET-QDISC-CODEL` | 功能（kind 可见） | `0x96a04.c:154-163`（case 8→group 0x1a）；T1 组 26 `paths=['kernel/net/sched/sch_codel.ko']`；config `NET_SCH_CODEL=n`；FIT 无任何 `sch_codel` 件 | 需 QEMU/板级 `kind=codel` 实测确认失败面（chunk） |
| `XG040G-NET-QDISC-CAKE-PATH` | 功能（kind 可见） | `0x96a04.c:179-218`（case 10→0x1c）；T1 组 28；config `NET_SCH_CAKE=m`；FIT 仅 `ros/…/net/sched/sch_cake.ko`，`kernel/net/sched/sch_cake.ko` 无别名 | 一行 initrd 别名即可闭环；未上板 |
| `XG040G-NET-XT-EBT-ALIAS` | 功能（桥过滤 match） | 组 18 `paths` 14 个 `ebt_*` 匹配 + `ebt_ulog/ebt_snif`（T1/T2）；`0xa6ad8.c:50`（组 0x13）/`0xa6408.c:58`（0x14）→ dep 0x12；FIT 解析 14/14 NO（`work/cpio_resolve_boot84fit.log`） | 既有 `TC-INTERFACE-BRIDGE-FILTER/NAT PASS`（11-29）不含 match 语义；需板级 `ebt_ip/ebt_vlan` 规则复测 |
| `XG040G-NET-XT-MAC-PATH` | 功能（MAC match） | 组 5 `paths` 含 `kernel/net/netfilter/xt_mac.ko`；config `NETFILTER_XT_MATCH_MAC=m`；FIT 仅 `ros/…/net/netfilter/xt_mac.ko`，请求路径无别名 | 需 MAC 匹配规则实测；一行别名可闭环 |
| `XG040G-NET-XT-ABSENT` | 功能（窄） | `xt_tcpmss(match)/xt_helper/xt_realm` config=n 且全树无件；`ip6t_NPT` `IP6_NF_TARGET_NPT=n` 无件 | 各 matcher 的 console 可见性未在本波逐一核对（续点） |
| `XG040G-NET-XT-CUSTOM` | 功能（厂商特性） | `xt_ein(EINAT)`、`ipt_psd`、`ulog`/`ipt_ulog`/`ebt_ulog`、`snif`/`ipt_snif`/`ebt_snif`：net 组 5/14/18 请求；内核 config 无、树内无 | 需 console `.mem` 逐特性可达性 + 板测（续点） |
| `XG040G-NET-GENL-WGLOG` | 日志面 | `0xdc5d4.c:57-61`；上游 wireguard.ko `wglog`=0；厂商 wireguard.ko `wglog`=2 | 仅日志；WG 配置依赖 `wireguard` 家族与模块已加载（O1） |
| `XG040G-NET-ETHTOOL-GDM-SUBSET` | 低危显示/配置 | §6.1 0x0b/0x0c/0x12/0x13/0x1a/0x50/0x51 站点；`en7581_dp.c:493-500/951-955` 无对应回调；GDM netdev_ops `en7581_dp.c:642-664` 无 `ndo_eth_ioctl`（MII 0x8947/48/49 在 GDM 口 EOPNOTSUPP） | 官方厂商 en7581 驱动是否实现这些回调未在本波对照（GPL 源续点） |
| `XG040G-NET-PRIV-894D` | 待定（kernel 兼容面） | 见 §6.3：net 2 站点；厂商 5.6.3 dev_ifsioc 专门 case（`0x62c2d0.c:117-132`）；我方 6.18 源码/modsrc 0 命中 | 回调（netdev_ops+0x80）与 net 意图未闭合 → S-10 续 REA |

**四族外的次要观测（不单立台账行）**
- O1：`wireguard.ko`、`vxlan2.ko`、`macvlan.ko` 等 net 请求路径在 Boot #84 FIT 无 `/lib/modules` 别名（wireguard 仅有 `kernel/…` 真实件、无别名；vxlan2 仅有 `drivers/net` 件；macvlan 无别名）。其中 vxlan/macvlan 的隧道/容器测试面本波未涉及。
- O2：内核 autoload 不可依赖：`CONFIG_MODPROBE_PATH="/sbin/modprobe"`，Boot #84 initrd `/sbin` 只有 `tc`；`modules.dep` 仅启动集 35 条 —— 因此 net 的 insmod 路径是唯一供给通道（这加强了上述 provisioning 类缺口的真实性）。

---

## 8. S-13 方法边界（诚实声明）

**方法（M）**：种子化 = T1/T2 数据表逐字节解析 + 消费者函数反编译（REA 语料）+ 关键字符串
`rea xrefs`（0x186e9f→0x1d2cd0，`ev_d047cec5…`）+ 镜像加载观测（REA load-image）。非立即数扫描型枚举。
**覆盖（C）**：T2 名表 94/94 已枚举（全量 127 条去重 .ko 字符串中，其余 33 条 = 31 实路径 + 2 格式串为其它功能直调，已入 E12/O1）；queue-kind switch 8 个模块请求 case 全覆盖；
ethtool 命令表由 `FUN_0002b154` 全部 11 个调用者覆盖；genl 家族由 `"wireguard"/"wglog"` 字符串+解析函数覆盖；
NETLINK-31 表 11/11 记录逐字节。
**未覆盖（U）**：
1. 运行时 `/pckg` 叠加（initrd 无，但运行时 mtd rootfs 是否提供 6.18.60 模块树未取证）；
   内核 `request_module` autoload（`/sbin/modprobe` 缺）**未在板上验证**。
2. `xt_ein/ipt_psd/ulog/snif` 的 console `.mem` 可达性未逐项核对（只证 net 会请求）。
3. T8/T9 vtable/跳表清单是启发式，未逐表 xref（不影响四族结论）。
4. `rea read-bytes` 前两次因 provider 330 s 启动期限超时（本轮服务端负载）；第三次 600 s 成功（`ev_5188ff76…`）且与制品字节逐字节一致；仍有 T3/T5 表未单独 read-bytes（由制品解析 + 语料消费者闭合）。
5. GDM ethtool 降级项未与官方厂商 en7581 驱动回调逐项对照（GPL 源续点）。
6. 板级行为未测（本波 RESEARCH ONLY）：所有“功能失败面”均按 net 代码+镜像可达性推断，
   需 QEMU/板级按候选 ID 复跑。

**续点（精确）**：① 为 codel 增建/启用 `sch_codel`（或在内核 config 打开）并 QEMU `kind=codel`；
② 给 `sch_cake/xt_mac/14×ebt_*` 补 `/lib/modules/6.18.60/<官方路径>` 别名后复跑
`/queue type add kind=cake`、MAC 匹配、`/interface bridge filter` `ebt_ip/ebt_vlan` 规则；
③ 用 REA 打开厂商 wireguard 的 `wglog` 注册函数（或厂商 GPL 源）评估最小补丁面；
④ 对 `EINAT/psd/ulog/snif` 做 console `.mem` 枚举与 net 规则 blob 抓到（REA + QEMU setsockopt 旁证）；
⑤ 对 `0x894d` 续 REA：厂商 5.6.3 `netdev_ops+0x80` 回调身份与 net 两处调用意图（`0x41dd0.c:486-496`、`0x410f0.c:80-86`），据此定 kernel dev_ifsioc 兼容 case 的语义与严重度。

---

## 9. 证据与哈希

| 文件 | 内容 |
|---|---|
| `evidence/rea_load_image.json` | net 加载观测（base/语言/映射），REA 6.10.1 |
| `evidence/rea_xrefs_sch_pcq.json` | `0x186e9f` 入引用 = `0x1d2cd0`（`ev_d047cec5…`） |
| `evidence/rea_readbytes_module_table.json` / `.err` | T1 表 read-bytes 三次尝试（失败/成功以 `.err` RC 与 JSON 为准） |
| `evidence/E01_baseline.md` | 基线/REA 执行/限制（含失败尝试原样记录） |
| `evidence/E02_module_table_parse.txt` | 29 组模块描述逐组解析 |
| `evidence/E03_queue_kind_switch.txt` | `0x96a04`/`0x99774` 关键摘录 |
| `evidence/E04_module_manager.txt` | `0x2d9a8`/`0xe7718`/`0x24cbc` 摘录 |
| `evidence/E05_ethtool_cmds.tsv` | 11 个 cmd×站点×覆盖 |
| `evidence/E06_ethtool_sites.txt` | ethtool 调用点摘录 |
| `evidence/E07_qdisc_xt_verdict.tsv` | 94 路径×config×可达性×判定 |
| `evidence/E08_module_chain_datadump.txt` | `0x1d2a58..0x1d2ea8` 注释字转储 |
| `evidence/E09_wglog.md` | genl 家族证据（net/上游/厂商三方） |
| `evidence/E10_netlink.md` | NETLINK-31/27/29/12 逐项 |
| `evidence/E11_dispatch_inventory.tsv` | 分派表清单（T1-T10） |
| `evidence/E12_boot84_paths.txt` | FIT/ramdisk/别名表与解析结果 |
| `evidence/E13_private_ioctls.tsv` | 0x89f0..0x89fe 与 0x8947/48/49/4d 站点×回答方 |
| `evidence/E14_priv_894d.md` | 0x894d 厂商内核 case 与我方缺失（双站点） |
| `work/` | 脚本（scan2.py/cpio_resolve.py/gen_verdicts.py）与原始输出 |

SHA256SUMS 见同目录 `SHA256SUMS`（覆盖本报告与 evidence/work 全部交付件）。

---

## 10. 台账行

`XG040G-NET-SEED-REA`（append-only，flock；行内容见 `ledger_row.json`）：
状态 PASS（研究完成），ops=0，failures=[]；note 摘要：四族种子化复核完成，
qdisc codel/cake 与 xt ebt 别名/xt_mac/缺件族、genl wglog、GDM ethtool 降级为候选；
NETLINK-31/27/29 与私 ioctl 面正面；方法边界与续点如 §8。
