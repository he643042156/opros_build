# IGMP Q-USER-1 / B4 组 34 订阅触发条件 REA 报告

- 日期：2026-12-11（CST）
- 角色：IGMP Q-USER-1 REA 子 agent（server-side，仅研究；无代码改动、无上板、无提交）
- 目标二进制：官方 `/nova/bin/bridge2`，sha256 `38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0`（ARM32 ELF，REA 6.10.1 / Ghidra 12.2）
- 关联项：`XG040G-BR-IGMP-001`（PARTIAL）、B4 闭环报告 `igmp_b234_closure_20261210.md`（sha256 `22ce6603…`）、契约 §4.1
- 规则：R-07（REA 为主；objdump 仅作标注的交叉核对）、R-10（负结果如实记录）；交付语言中文（S-2）

---

## 0. 判定摘要

**判定：verdict (i) —— 触发在 RouterOS 配置侧。**

官方 7.26beta7 `bridge2` 订阅 `NETLINK_ADD_MEMBERSHIP` 组 0x22（34）的**唯一**代码路径，位于 **MLAG peer-port 引擎**（`FUN_00033194` 的状态 3 创建块，指令 `0x3343c..0x33444`）。该引擎只有在桥的 **`mlag-peer-port`** 指向一个“同桥、运行中、非 MLAG bond”的端口时才会被创建；创建时无条件订阅组 34。

B4 的四种拓扑全部是 `mlag-peer-port=none`（见 `run_b4diag_20261210T152500Z.log` 的 `/interface bridge print detail`），因此门禁 `FUN_00030490` 在 `"no peer port info"` 处失败，`0x33194` 的创建块从未执行——这正好解释运行态只看到组 3（NEIGH）与组 26（MDB）、`G34_HITS=0` 的观测。

关键地址：

| 对象 | 地址 | 结论 |
|---|---|---|
| ADD_MEMBERSHIP 包装 | `0x29564` | `setsockopt(fd, SOL_NETLINK=0x10e, NETLINK_ADD_MEMBERSHIP=1, &group, 4)` |
| 组 3 订阅 | `FUN_0002d5e0` | 全局 FDB 监视器一次性初始化，`+0x144` 一次性字节门禁 |
| 组 26 订阅 | `FUN_00030fec` | bridge-mdb store 一次性订阅，`+0x110` 门禁 |
| **组 34 订阅** | **`FUN_00033194` @ `0x3343c`** | **MLAG 引擎状态 3 创建块内无条件订阅** |
| **门禁** | **`FUN_00030490`** | **MLAG peer-port 校验；失败字符串见 §3.2** |
| 状态机调用者 | `FUN_000339b8` / `FUN_00033868` / `FUN_00035998` | 配置下发 / 状态刷新 / MLAG 事件 |
| 组 34 消费侧 | `FUN_00032b90` → `FUN_00035998` case 5 → `FUN_00042468` | 解析 `MDBA_IGMP` attrs 1/2/3，仅对 type `0x28`（MLAG bond）注入 |

**契约修订建议（§4.1）**：“官方 bridge2 消费组 34”不是通用行为，而是 **MLAG peer-port 引擎专属**；普通软件桥（即使 `igmp-snooping=yes`）不会订阅组 34。B4 的 Q-USER-1 需按 §5 的 MLAG 配方重跑。

---

## 1. 输入与方法

- REA 语料：`/home/free/xg-040g-md/fwdfast_rea/work/pseudocode_user/nova__bin__bridge2/`（`decompile-index.json`，sha256 `983bdc31bde7a66483185edbe18c8b98d0407ff361c4f23b24ef1591cfe8ac55`；target sha256 `38870f2c…`；analysis profile digest `67e3bc83…`）。
- 本次新增 REA Evidence：
  - `evidence/rea_decompile_0x30490.json`（REA 6.10.1 / Ghidra 12.2，target `38870f2c…`）
  - `evidence/rea_instr_0x33194.json`（同上）
- 交叉核对（R-07 允许的标注用途）：`arm-linux-gnueabihf-objdump` 仅用于核对 `0x30490` 失败字符串字面量与 `0x33194` 指令序列；所有函数语义结论来自 REA 伪代码/指令 Evidence。
- 字符串解析方法：ELF 第一 LOAD 段 `VA = file offset + 0x10000`（`readelf -lW` 核对）；字面量池 `0x30574..0x30590` 指向 `.rodata` 字符串，逐项解析见 `evidence/gate_strings_0x30490.txt`。
- B4 运行态证据沿用既有闭环目录（未改动）：`igmp_b234_closure_20261210_work/logs/run_b4diag_20261210T152500Z.log`（sha256 `07038348…`）、`run_plain2_20261210T151952Z.log`（sha256 `30faac35…`）。

---

## 2. 官方 bridge2 全部 NETLINK_ADD_MEMBERSHIP 站点枚举

包装函数 `FUN_00029564`（`0x29564-0x2958f`）：

```
setsockopt(*(int *)(param_1 + 0x10), 0x10e, 1, &local_c, 4);
// level 0x10e = 270 = SOL_NETLINK; optname 1 = NETLINK_ADD_MEMBERSHIP
```

伪代码全文见 `evidence/pseudocode/0x29564.c`。全网（全 1667 个已反编译函数）检索 `FUN_00029564` 与直接 `setsockopt(...,0x10e,1,...)`，ADD 站点只有 3 处，DROP 站点 2 处：

| # | 函数 | 组 | 代码位置 | 门禁条件 | 调用者 |
|---|---|---|---|---|---|
| A1 | `FUN_0002d5e0` | **3**（RTNLGRP_NEIGH） | `0x2d5e0`（`FUN_00029564(*puVar1,3)`） | `*(char *)(param_1+0x144)==0`，订阅后置 1（全局一次性） | FDB store 启动路径 |
| A2 | `FUN_00030fec` | **0x1a = 26**（RTNLGRP_MDB） | `0x30fec`（`FUN_00029564(*puVar1,0x1a)`） | `*(byte *)(param_1+0x110)!=0 → return`，订阅后置 1 | `0x2d6b0`（桥口加入/`HW: switchEnable` 配置路径）、`0x33194`（MLAG 创建块）、`0x40f78` |
| A3 | `FUN_00033194` | **0x22 = 34**（vendor RTNLGRP_BRIGMP） | `0x3343c` `mov r1,#0x22`；`0x33440` `ldr r0,[r8],#0x24`；`0x33444` `bl 0x29564` | 状态 3 创建块内**无条件**执行；进入创建块必须 `FUN_00030490` 返回非 0（见 §3） | `FUN_000339b8`（BridgeHandler::setConfig）、`FUN_00033868`（状态刷新）、`FUN_00035998`（MLAG 事件） |
| D1 | `FUN_0002e0ac` | 3 | `0x2e0ac`（opt=2 DROP） | `*DAT_0005b6c0 != 0` | `"FDB: stopUpdate"` 停止路径 |
| D2 | `FUN_0003557c` | 0x1a=26 | `0x3557c`（opt=2 DROP） | bridge-mdb store 的端口表清空且 `+0x110` 已置位 | 最后一个桥从 mdb store 移除 |

补充：

- **组 34 没有任何 DROP_MEMBERSHIP 路径**（全网检索 `0x29564`/opt=2 未发现 group 0x22）；即使 MLAG 引擎停止，套接字层的组 34 成员关系仍保留，直到进程退出。
- `FUN_0004d4b4`（`main`/启动函数）对主 netlink 套接字只设置 `CAP_ACK(10)`/`EXT_ACK(11)`，不涉及成员组。
- 未发现旧式 `bind()` 的 `nl_groups` 位图订阅；官方 bridge2 全部通过 `setsockopt` 加组。
- 其他 `setsockopt`（非 netlink 成员）：`FUN_00033194` 的 `SOL_PACKET(0x107)/PACKET_ADD_MEMBERSHIP(1)`（AF_PACKET 组播 MAC 成员，见 §3.4）；`FUN_0003b148` 的 `SOL_SOCKET` 选项，与组 34 无关。

站点源码证据：`evidence/pseudocode/0x2d5e0.c`、`0x30fec.c`、`0x33194.c`、`0x2e0ac.c`、`0x3557c.c`、`0x4d4b4.c`、`0x29564.c`；汇总见 `evidence/membership_sites.txt`。

---

## 3. `0x33194` 组 34 路径与向上追溯

### 3.1 状态机 `FUN_00033194`

入口 `0x33194`，参数 `param_2` 为状态（`str r1,[r0,#0x228]` 保存）。指令分派：

- `0x33198 cmp r1,#3; 0x331a8 beq 0x331e4` —— **状态 3：直接进入创建块**；
- `0x331ac cmp r1,#1; beq 0x335d8` —— 状态 1：销毁旧 helper（`FUN_00032dc0(param_1+0x13c,0)`），置状态 2，落入 `0x335ec` 门禁；
- `0x331b4 cmp r1,#2; beq 0x335ec` —— 状态 2：门禁；
- 其他值（0）：清树、销毁 helper、返回（`bridgeDisable` 路径，`FUN_0001e4d0`）。

门禁 `0x335ec`：

```
0x335ec cpy r0,r6
0x335f0 bl 0x30490            ; FUN_00030490(param_1)
0x335f4 cmp r0,#0
0x335f8 bne 0x331dc           ; 成功 -> 置状态 3 -> 0x331e4 创建块
0x335fc ... return
```

创建块从 `0x331e4` 开始：分配 0x130 字节 helper、初始化定时器/MAC/桥标识，随后：

- `0x3341c..0x33424`：`FUN_00030fec(DAT_0005b5fc)` —— 确保 bridge-mdb store 的组 26 已订阅；
- `0x33428..0x33438`：取 `DAT_0005b6c0`（全局 netlink 对象）；
- **`0x3343c mov r1,#0x22` / `0x33440 ldr r0,[r8],#0x24` / `0x33444 bl 0x29564`** —— **组 34 订阅**；
- `0x33448..`：注册 `FUN_00032b90`（`DAT_0005b6c0` 的 +0x24/+0x28 回调）；
- `0x337b8`：`FUN_0001a22c(helper+0xf4, 500)` —— 500 ms 心跳定时器 `FUN_00033900`。

伪代码：`evidence/pseudocode/0x33194.c`；指令 Evidence：`evidence/rea_instr_0x33194.json`。

### 3.2 门禁 `FUN_00030490` = MLAG peer-port 校验器

失败字符串（字面量池解析，`evidence/gate_strings_0x30490.txt`）：

| 字面量地址 | 字符串 | 对应条件（反汇编锚点） |
|---|---|---|
| `0x30574→0x52c28` | `"bridge disabled"` | `0x30498 ldrb r4,[r0,#0x1c]`，enabled==0 |
| `0x30584→0x52c38` | `"no peer port info"` | `0x304b4 bl 0x215d0` 查 `*(param_1+0xfc)` 失败；或 `0x304c4 tst r3,#0x82`（status & 0x82）非 0 |
| `0x30588→0x52c4a` | `"peer port not bridged"` | `0x304cc ldr r0,[r6,#0x48]`，无挂接 port handler |
| `0x3057c→0x52c60` | `"peer port belongs to different bridge"` | `0x304d8..0x304f8` vtable+4 身份比较失败 |
| `0x30580→0x52c86` | `"bridge not running"` | `0x30500 bl 0x21dfc`（桥 entry）返回 0 |
| `0x3058c→0x52c99` | `"peer port not running"` | `0x30540 bl 0x21dfc`（peer entry）返回 0 |
| `0x30590→0x52caf` | `"peer port is an mlag bond"` | `0x30554 cmp r3,#0x28` 且 `0x30564` entry+0x68 != 0 |

运行谓词 `FUN_00021dfc`（`0x21dfc`）：

```
return (~*(uint *)(param_1 + 0x10) & 0x80400) == 0;
```

即接口 status 必须同时具有 **bit 0x400 与 bit 0x80000**（运行位掩码）；`0x82` 位表示已删除/不可用（桥接代码在 `0x25f7c` 末尾对 `(status & 0x82)!=0` 的 entry 直接释放，在 `0x4a5dc` 中用于移除 MDB 表项）。

**门禁的完整语义**（`FUN_00030490`）：

1. 桥 `+0x1c`（enabled）非 0；
2. `*(param_1+0xfc)`（**MLAG peer port 的 ifindex**）在接口注册表 `DAT_0005b5f4` 中存在；
3. peer entry 的 status `(flags & 0x82)==0`（存活）；
4. peer entry `+0x48` 非 0（已 bridged，有挂接 port handler），且其所属桥与 `param_1` 相同；
5. 桥 entry 与 peer entry 均满足 `FUN_00021dfc`（status 含 `0x80400`，即 R-running）；
6. peer entry 若 type==0x28（MLAG bond）则 `+0x68` 必须为 0（**peer port 不能是 MLAG bond**）。

返回值非 0 = 通过；失败时把字符串写入 `param_1+0x140`（桥状态串）并返回 0。

### 3.3 配置字段来源：`mlag-peer-port`

- `FUN_00034a9c` 把消息 attr **`0x84`** 写入配置结构 `+0xe0`（`attr 0x85→+0xe4`、`attr 0x86→+0xe8`）；
- `FUN_0001e858` 把整个配置结构拷入 BridgeHandler `+0x1c`，因此 **`bridge+0xfc == config+0xe0 == attr 0x84`**；
- `FUN_000339b8`（BridgeHandler::setConfig）在应用配置时比较“新 peer ifindex（config+0xe0）”与 `bridge+0xfc`，并按变化调用 `FUN_00033194(param_1, 1/2)`；
- 门禁失败字符串全部使用 “peer port …”，且 `0x33194` 用该 ifindex 在 `if_nametoindex` 后绑定 AF_PACKET（peer link 心跳套接字）；
- 反证：若 `+0xfc` 是桥自身 ifindex，则 B4 的 br-igmp（R-running、注册表必有 entry）会满足门禁并订阅组 34；但运行态 `G34_HITS=0`。故 `+0xfc` 只可能是独立的 peer port 字段，B4 中为 `none`（未设置）。

Bridge 的持久化配置属性 `mlag-peer-port` 在官方对象库中存在（field id 55，type 11，路径 `/root/interface/bridge`；`/interface bridge print detail` 亦显示 `mlag-peer-port=none`）。综上，**attr 0x84 即 `mlag-peer-port` 解析后的 peer 接口 ifindex**。

### 3.4 创建块的其余动作与生命周期

- 0x130 helper 绑定 `AF_PACKET` 到 peer port，`PACKET_ADD_MEMBERSHIP` 加入 `01:80:C2:00:00:0E`（peer-link 控制帧；`_INIT_1` 的字符串常量 `0x57618` 解析为该 MAC，见 `evidence/pseudocode/0x33194.c` 与 `0x515b8.c` 引用）。
- helper 注册 500 ms 定时器 `FUN_00033900`：若 `helper+0xe4 != 2`，调用 `FUN_00033868(bridge,1,0)` 停止状态 3。
- `helper+0xe4` 在 `FUN_00035998` case 1（`"peer connected"`）置 1，只有 case 2（收到 MLAG peer hello 消息，判定 primary/secondary）才置 2（`0x35998` 第 69/140 行）。
- 因此：**没有对端 MLAG 路由器时，引擎创建后约 500 ms 即被停止**；组 34 的套接字成员关系没有 DROP 路径，会保留，但消费回调/注入链路可能失效。

### 3.5 组 34 消费侧（证明该组是 MLAG 专用注入通道）

- `FUN_00032b90`（创建块内注册）解析 netlink 消息：外层 ifindex、嵌套 attr 1=IGMP 帧、attr 2=端口 ifindex、attr 3=VID；用 attr 2 查注册表，要求 entry **type==0x28 且 +0x68（master）!=0**（即 MLAG bond 端口），再在 helper `+0x128` 端口表中匹配 `+0x1b` 标志，随后发出 nv 消息 type 5。
- `FUN_00035998` case 5 接收该消息并调用 `FUN_00042468`（字符串 `"[ERR] inject igmp: "`），构造 netlink 消息 **`0x50073`** 携带 attrs 1/2/3 发往 `DAT_0005b66c`（主 netlink 套接字）。
- 结论：组 34 通知的完整注入链只对 **MLAG bond（type 0x28）** 端口生效；普通以太网口（ether3）即使产生组 34 通知也不会被注入。

伪代码：`evidence/pseudocode/0x32b90.c`、`0x35998.c`（case 4/5 与 `0x36668` 调用点位于该函数的第二段 `0x35e3c-0x368b3`）。

---

## 4. 与我们的回收源码对照

- 我们的 `work/fwdfast_kmod/bridge2/` 是**内核模块**（net/bridge 替换），不是官方用户态 C++ daemon。
- 内核发射侧（`br_private.h`、`br_mdb.c`）：
  - `RTNLGRP_BRIGMP` 定义为 34；
  - `br_igmp_notify()` 在每帧被 snoop 的 IGMP 上无条件 `rtnl_notify(..., RTNLGRP_BRIGMP, ...)`（`br_mdb.c` 约 1813 行）；
  - `br_igmp_add()` 注册为 `RTM_NEWIGMP` 处理器（约 1810 行）。
- 我们的源码中**没有** `NETLINK_ADD_MEMBERSHIP`，也没有 MLAG peer-port 门禁——该路径完全在官方 `/nova/bin/bridge2` 用户态（本报告 §3 的函数）。
- 因此：内核侧实现与官方 ABI 一致，B4 失败不是我们模块的缺陷；若要让官方用户态消费组 34，输入是 **RouterOS 的 MLAG 配置**（`mlag-peer-port` + 满足门禁的端口；完整注入还需要 MLAG bond 承载 IGMP 流量）。详见 `evidence/source_check.txt`。

---

## 5. 结论与确切复跑配方

### 5.1 最小订阅验证（回答 Q-USER-1 的“官方是否订阅组 34”）

前提（B4 现有拓扑即可）：`br-igmp` 已创建、enabled/R-running；`ether3` 是同桥端口且链路 up（B4 已证）；`protocol-mode=none` 不影响该门禁。

```routeros
# 复核当前值（B4 时为 none）
/interface bridge print detail where name=br-igmp
/interface bridge port print detail where bridge=br-igmp

# 配置 MLAG peer port 为同桥、运行中的物理端口（B4 拓扑中 ether3 满足）
/interface bridge set [find name=br-igmp] mlag-peer-port=ether3
```

判读：

1. 保持 B4 已用的 `netlink_setsockopt` kprobe（`opt=0x1`）开启；
2. 下发上述 `set` 后，守护进程在配置应用时会调用状态 2 → 门禁通过 → 状态 3 创建块；
3. 期望在 trace 中看到 **`opt=0x1 val=0x22`**（组 34），与已有的 `val=3`、`val=26` 同套接字；
4. 也可用 `/proc/net/netlink` 的 Groups 位图核对第 34 位（`1<<34`；组号超过 31，需 64 位掩码）——kprobe 的 `val=0x22` 是首选判据。

注意：

- peer port 不能是 MLAG bond（type 0x28）；必须是同桥的物理/普通端口且 R-running；`ether3` 同时承载 IGMP 测试流量时，MLAG 心跳帧会发往 OpenWrt 对端，但订阅动作在创建时完成，不受心跳失败影响。
- 若板上有第二个“同桥且链路 up”的物理端口（lan2/lan3），优先用它作 peer port，避免与 IGMP 测试口重叠；若无，ether3 可用。
- 没有对端 MLAG 路由器时，引擎约 500 ms 后被停止；组 34 成员关系保留（无 DROP 路径），但注入消费回调可能不再活跃。**最小订阅验证不受影响**。

### 5.2 完整注入 hop（若要把 B4 的 `br_igmp_add`/注入侧也跑通）

代码级附加条件：

1. IGMP 帧必须从 **MLAG bond（type 0x28，bond 配置 mlag-id）** 进入桥——`FUN_00032b90` 只接受 attr2 为 type 0x28 的端口；
2. 必须有对端 MLAG 路由器（或等价 hello）使 `helper+0xe4==2`，否则 500 ms 后状态 3 被停；也可在 `set mlag-peer-port` 后约 500 ms 窗口内立即发起 IGMP join；
3. 物理 peer port（`mlag-peer-port`）与 MLAG bond 都在同一桥，peer port 本身不是 bond。

该附加条件是“完整注入”的要求；对 Q-USER-1 的“官方是否订阅组 34”问题，§5.1 已足够闭环。

### 5.3 判读标准

- **组 34 订阅出现**：kprobe `val=0x22` 命中或 Groups 位图第 34 位=1 → 证明官方用户态确实会在 MLAG 条件下订阅组 34，Q-USER-1 的“从不订阅”结论应修正为“仅 MLAG 条件订阅”。
- **仍无 val=0x22**：检查 `mlag-peer-port` 是否被 CLI 接受、peer 端口是否同桥/R-running、守护进程是否收到配置（状态串可能为 `"no peer port info"`/`"peer port not running"`）；按门禁字符串逐项排除。

---

## 6. 契约/账本修订建议

1. 契约 §4.1 原假设“官方 bridge2 消费组 34”应改为：**组 34 由 MLAG peer-port 引擎在创建时订阅；普通 bridge/igmp-snooping 配置不订阅**。
2. `XG040G-BR-IGMP-001` 的 Q-USER-1：B4 的负结果根因是 `mlag-peer-port=none`，不是“官方无消费者”；重跑配方见 §5.1。
3. 内核侧 `br_igmp_notify` 无条件发射无需修改；是否消费由官方用户态 MLAG 状态决定。
4. B4 若需完整注入，测试拓扑需引入 MLAG bond + MLAG 对端（或窗口内注入），不能再用普通 ether3 单口拓扑。

---

## 7. 证据索引

| 对象 | 路径（相对本目录） | sha256（前缀） |
|---|---|---|
| 官方 bridge2 | `/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2` | `38870f2c…` |
| REA decompile 门禁 | `evidence/rea_decompile_0x30490.json` | 见 SHA256SUMS |
| REA instructions 状态机 | `evidence/rea_instr_0x33194.json` | 见 SHA256SUMS |
| 门禁字符串解析 | `evidence/gate_strings_0x30490.txt` | 见 SHA256SUMS |
| 成员站点枚举 | `evidence/membership_sites.txt` | 见 SHA256SUMS |
| 触发链 | `evidence/trigger_chain.txt` | 见 SHA256SUMS |
| 板侧 B4 摘录 | `evidence/board_evidence_excerpt.txt` | 见 SHA256SUMS |
| 回收源码对照 | `evidence/source_check.txt` | 见 SHA256SUMS |
| 元数据/哈希 | `evidence/metadata.txt` | 见 SHA256SUMS |
| 伪代码全集 | `evidence/pseudocode/*.c`（16 个函数） | 见 SHA256SUMS |
| 产物总清单 | `SHA256SUMS` | — |

函数证据（REA 伪代码）：`0x30490`、`0x33194`、`0x32b90`、`0x35998`、`0x339b8`、`0x33868`、`0x2d5e0`、`0x30fec`、`0x2e0ac`、`0x3557c`、`0x29564`、`0x4ccb8`、`0x32dc0`、`0x3ddb0`、`0x25f7c`、`0x4d4b4`，均在 `evidence/pseudocode/`。

---

## 8. 限制与诚实负结果（R-10）

1. **未做动态验证**：本任务为 server-side REA，未上板、未运行 QEMU；触发结论完全来自官方二进制 + B4 既有运行证据 + 配置默认值。
2. **attr 0x84 = mlag-peer-port 的映射**是“门禁语义 + 配置拷贝链 + B4 反证”三者合成的结论，而非从 net 消息抓包直接观测；其置信度高（否则 B4 桥会通过门禁并订阅组 34），但重跑时应以 kprobe `val=0x22` 为准。
3. **peer 端口状态位 0x80400 的具体位名**未从官方文档直接取得；本报告只证明它是 `FUN_00021dfc` 的运行谓词，失败字符串把它与 “bridge/peer port not running” 绑定。B4 的 `/interface bridge print` 显示桥为 R-running。
4. **`FUN_00033194` 的 vtable 方法指针**（`0x54de4` 表）未逐项反编译（部分指针未落在 Ghidra 函数边界），不影响组 34 订阅路径结论。
5. **500 ms 生命周期**来自 `0x337b8` 定时器与 `FUN_00033900` 的 `+0xe4 != 2` 分支；若用户态存在未识别的保活路径，实际窗口可能更长；以运行观测为准。
6. 早期 B4 报告中的“官方用户态不消费组 34”结论在**普通桥配置**下仍成立；本报告修正的是其归因（MLAG 门禁），不是推翻运行观测。
7. 未检查 7.26beta7 之外版本的 bridge2；结论仅对 `38870f2c…` 这一官方二进制负责。

---

## 9. 合规声明

- 仅 REA/静态分析与既有日志读取；未改代码、未上板、未提交、未触碰板卡/串口/QEMU 运行实例。
- 官方二进制零改动；所有二进制结论均引用函数地址与 Evidence 路径（R-07）。
- 负结果（B4 无组 34、无动态复核、位名未定）已如实列出（R-10）。
