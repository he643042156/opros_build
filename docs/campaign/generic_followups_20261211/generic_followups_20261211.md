# XG-040G-MD 通用层三项廉价后续闭环（N12 / route 0x89e1 / bridge2 ioctl）

- 文档 ID：`XG040G-GENERIC-FOLLOWUPS-20261211`
- 日期：2026-12-11（CST）
- 角色：混合 QEMU+REA 子代理（未上板、未改代码仓、未提交）
- 上游：`generic_completeness_20261211.md`（sha256 `665d7e711f56ce6eea9b6544dc5706fb6dce7bc51219e0d2fe802c157f7e330a`）§6 P0 的三项
- 规则：R-01（官方二进制为准）、R-07（REA first）、R-10（诚实负结果）、S-10（未知先 REA）、S-13（负结果方法学回溯）、S-2（中文）

---

## 0. 结论（先给判定）

| 项 | 判定 | 一句话 |
|---|---|---|
| **N12 sch_rate wash** | **PARTIAL** | 模块加载/注册/qdisc 生命周期/负例全部 PASS；但我们的重建源码 `rate_init` 选项条件比官方多要求 4 字节，**用官方 net 的 4B raw TCA_OPTIONS 会 rate=0 并黑洞全部流量**；一行修复探针实测 SHAPED。残余 OPEN（需重建 staged .ko）。 |
| **route 0x89e1 REA** | **CONTRACT-COVERED** | 0x89e1 = 标准 `SIOCGETSGCNT`/`SIOCGETSGCNT_IN6`（IP 组播 MFC 计数，不是 MPLS）；我方 6.18.60 #151 内建 ipmr/ip6mr compat 路径结构与官方逐字节一致。**附带发现新缺口候选 `XG040G-MFC-VENDOR-ABI`**（同 fd 的 MRT_ADD_MFC/DEL_MFC 厂商紧凑结构）。 |
| **bridge2 ioctl 常量** | **CONTRACT-COVERED** | 5 个请求站点全部解析：`0x89a0/0x89a1/0x89a2/0x89a3` + `0x89f0`（子命令 `0x0e=BRCTL_SET_BRIDGE_STP_STATE` 重载、`0x67=103=ABRCTL_SET_PORTHORIZON`）；incoming 引用 6 条全直接，无 indirect/data；我方 bridge2 与官方 bridge2.ko 入口级语义一致。**无新缺口**。 |

本波新增 gap/修复项（供 roadmap）：

1. **`XG040G-MFC-VENDOR-ABI`**（N，PIM/IP 组播 MFC 数据面）：route 的 `MRT_ADD_MFC/DEL_MFC` 厂商紧凑结构（v4 0x20B 头 + u32 olist@0x20；v6 0x40B 头 + u32 olist@0x40）在官方内核被接受，在我方 mainline `ipmr/ip6mr` 上会被 `-EINVAL` 或误解析。
2. **sch_rate `rate_init` 选项条件修复**（N12 残余）：`work/wp11/sch_rate/sch_rate.c` 中 `nla_len(opt) >= sizeof(u32) + NLA_HDRLEN` → `nla_len(opt) >= sizeof(u32)`；修复探针已 QEMU 验证 SHAPED（patch 见 `evidence/qemu/sch_rate_rate_init_condition.patch`）。

---

## 1. N12：official sch_rate.ko 洗白（QEMU，kernel #151）

### 1.1 背景与问题

审计 §4.2 #4 的疑点：`work/rootfs/lib/modules/5.6.3/net/sched/sch_rate.ko`（官方 5.6.3 构建，sha `b97ed925…`）从未被 insmod；而 net 的 rate-install 定时器在 insmod 失败时会 `exit(1)`。审计推测 #150 ABI 变更可能使按需加载失败。需要回答：官方 .ko 能否加载、`kind=rate` 是否能注册并工作、失败模式是什么。

### 1.2 方法与环境（诚实标注）

- 内核：`work/kernel149/build151/arch/arm64/boot/Image.gz`，sha256 `f2bfb3954bd9143f6417cc95068a4f6119e0d91b3dbaa6fb2a98cd2fd41c3063`；guest `uname` = `Linux 6.18.60 #151 SMP Thu Dec 10 23:32:22 CST 2026`。
- QEMU：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 1024 -smp 1`，最小 initramfs（单个静态 aarch64 init + 4 个 .ko，无 busybox/无 RouterOS userland）。启动参数 `console=ttyAMA0,115200 ignore_loglevel rdinit=/init panic=0`。
- **方法标注**：QEMU 内无官方 CLI 凭据，未走 `/queue` CLI；qdisc 创建用**自制 rtnetlink 客户端**复刻官方 `nova/bin/net` 的 `FUN_000943f0` 请求形态（`RTM_NEWQDISC`、`kind="rate"`、4 字节 raw `TCA_OPTIONS`）。这不是 iproute2，也不是官方 CLI；但 ABI 与官方 net 的 REA 证据对齐（§1.4）。
- 每次 QEMU 进程 `-no-reboot`、init 末尾 `reboot(RB_POWER_OFF)` 退出；run1/run2 两个实例均已退出（`qemu_rc=0`），未留残留实例。

测试矩阵（同一 initramfs 内顺序执行）：

| # | 模块 | sha256 | vermagic | 目的 |
|---|---|---|---|---|
| A | 官方 `sch_rate.ko`（rootfs 5.6.3） | `b97ed925b8d21a7253fb217b29764e9d5beec2c90f202b6a08a31860dfbc4a86` | `5.6.3 SMP mod_unload aarch64` | 负例/负控制 |
| B | #150 initrd 中 staged `sch_rate.ko`（official net 按需 insmod 的实际文件） | `b23177ef2df752018a9b891ca627a204a0cd4e6cdfa79a2fa7a11d1b2646ceac` | `6.18.60 SMP mod_unload aarch64` | 实际可加载性 |
| C | 我方按 #151 重建（`work/wp11/sch_rate/sch_rate.c`） | `0d34a12c296c328eeb32bd96a6dffe0a3248bcb53be549578273ac69bb559c33` | `6.18.60 SMP mod_unload aarch64` | 源码重建可加载性 |
| D | C 的一行条件修补探针（仅测试用） | `efaacaf621335609d6e960c0f0c2abace79c9abaa9805ef03fe6f9fc4290d541` | `6.18.60 SMP mod_unload aarch64` | 证明 rate 引擎/ABI |

### 1.3 结果（run1/run2 console 日志原文见 `evidence/qemu/`）

| 检查 | 结果 | 证据 |
|---|---|---|
| A 官方 5.6.3 insmod | **-1 / errno=8 `ENOEXEC`（干净拒绝）** | run1/run2：`N12 insmod …_official_563.ko => ret=-1 errno=8 (Exec format error)`；dmesg：`module sch_rate: .gnu.linkonce.this_module section size must match the kernel's built struct module size at run time` + `loading out-of-tree module taints kernel`。失败发生在 `struct module` 尺寸检查，早于 vermagic 字符串比较；**无 crash、无 taint 之外的副作用**。 |
| B staged 加载 | **ret=0**；`sch_rate: registered, ret=0`；refcnt=0 | run2 L15-18 |
| C fresh 加载 | **ret=0**；registered；refcnt=0 | run2 L32-35（run1 亦同） |
| qdisc 注册/对象生命周期（B/C） | **PASS**：add→dump 得 `kind=rate handle=00010000 parent=ffffffff`；class dump 得 `handle=00010000 parent=ffffffff info=00000000`；change→`-EINVAL`（源码设计）；del→0；after-del 回 `noqueue`；rmmod→ok（一次成功） | run2 L20-31、L37-48 |
| dmesg crash | **0**：无 panic/Oops/BUG/WARN（run1/run2 `panic_marker=0`） | `n12_qemu_rc_run*.txt` |
| **rate 语义（B/C，4B 官方 ABI）** | **FAIL**：`sch_rate: init handle=10000 opt=4 first=0 rate=0`；50×1000B UDP 突发 **recv=0（12 s 超时）**，qdisc bstats `bytes=52100 packets=50`、`qlen=0` —— 包全部入队但永不出队（rate=0 → tokens 不补充 → 定时器每 jiffy 空转） | run2 L22、L25-30、L57-63 |
| **rate 语义（D，一行修复探针）** | **PASS/ SHAPED**：`opt=4 first=10000 rate=10000`；同一突发 50 包 **4117 ms** 收齐；50 ms 时 11 包、200 ms 12 包、1 s 20 包、2 s 29 包（≈初始 10 包 + 10 包/s，符合 10000 B/s） | run2 L38、L43-47 |
| 负控制（无匹配内核版本） | **PASS（干净拒绝）**：官方 5.6.3 vs 内核 6.18.60；`ENOEXEC`，dmesg 记录 `struct module` 尺寸不匹配；无 force-load 路径（`CONFIG_MODULE_FORCE_LOAD` 未设），不会误加载 | run1/run2 |

### 1.4 根因（REA 实证）

官方二进制 `sch_rate.ko` 未 strip；REA（服务器 REA 6.10.1 / Ghidra 12.2）：

- `rate_init@0x100790` 反汇编（`evidence/rea/sch_rate_official_rate_init_instructions.json`，Evidence ID `ev_90434bd503ddfe12262b57477b070e91c0d9615e88d309d8f5b4b087479fafd1`）：

```
0x100808: ldrh w0, [x21]       ; w0 = nla->nla_len（含 4B header）
0x10080c: sub  w0, w0, #0x4    ; w0 = payload length
0x100810: cmp  w0, #0x3
0x100814: b.hi 0x100830        ; payload >= 4 才解析
0x100830: ldr  w0, [x21, #0x4] ; rate = *(u32*)nla_data
0x100834: stp  w0, w0, [x20, #0x8] ; q->rate=q->tokens=rate
```

  即官方 ABI：**TCA_OPTIONS 4 字节 raw payload 合法**（payload>=4）。`rate_dump`（REA 反编译）亦以 `nla_put(…, 2, 4, &rate)` 输出同样 4B raw 格式。官方 `rate_change` 恒 `-EINVAL`，与我们在 QEMU 观察一致。
- 我方重建源码 `work/wp11/sch_rate/sch_rate.c` 的 `rate_init` 条件：
  `if (opt && nla_len(opt) >= sizeof(u32) + NLA_HDRLEN)`。
  内核 `nla_len()` 返回 **payload**（field-4）；4B payload → `4 >= 8` 为假 → rate 保持 0。这是**重建缺陷**，不是官方 ABI 或内核 ABI 的问题。
- 修补探针仅改此条件为 `nla_len(opt) >= sizeof(u32)`；QEMU 实测 rate=10000、SHAPED，证明根因与 qdisc 引擎都正确。补丁：`evidence/qemu/sch_rate_rate_init_condition.patch`。

官方 net 请求形态（**实参长度已由汇编确认**）：`nova/bin/net` `FUN_000943f0` 构造 `RTM_NEWQDISC`、`TCA_KIND="rate"`，随后在 `0x94454-0x94468`：

```
0x94454: add r2, sp, #0x1000
0x94458: mov r3, #0x4          ; len = 4
0x9445c: add r2, r2, #0x38     ; data = &rate
0x94460: add r0, sp, #0x10     ; msg
0x94464: mov r1, #0x2          ; type = TCA_OPTIONS
0x94468: bl  0x1ce68           ; nv::NetlinkMessage::insert(msg, 2, &rate, 4)
```

即官方 net **确实发送 4 字节 raw TCA_OPTIONS**（Evidence ID `ev_f9574db1b557c3670f701a40a036c84aecc37647c0f1ba1181b8e4d974582fa6`）。`libumsg nv::NetlinkMessage::insert` 的 `nla_len = len + 4`（payload+header），与官方 `rate_init` 的 `nla_len-4` 判定互洽。因此：官方用户态 `/queue` 安装 rate qdisc 时，staged/当前重建模块会得到 `rate=0` 并**黑洞该队列全部流量**——这是生产路径缺陷，不是人为测试构造。

### 1.5 N12 判定与残余

**判定：PARTIAL。**

- 已闭环：官方 .ko 在 6.18.60 上被**干净拒绝**（负控制）；staged（#150 initrd 实际文件）与 fresh #151 重建都能加载/注册；`kind=rate` qdisc 的 add/dump/class dump/change(-EINVAL)/del/rmmod 全生命周期清洁；无 crash；修补探针证明 rate 解析与整形引擎可用。
- 未闭环（残余 OPEN）：staged/重建模块的 **rate 选项解析与官方 ABI 不一致**（4B raw options → rate=0 → 全黑洞）。必须把 §1.4 的一行修复落入 `work/wp11/sch_rate/sch_rate.c`，按 #151 重建并替换 initrd 中全部 `sch_rate.ko` 副本（`lib/modules/6.18.60` 与 `ros/lib` 双视图，manifest 列出的多处路径），然后重跑本 QEMU 洗白与（可选）板级 `/queue`。预计 0.1–0.25 人日。
- 说明：官方 5.6.3 二进制本身永远不能加载到 6.18.60（`struct module` ABI 锁定），因此“加载官方原件”只能作为负控制；生产路径必然使用我们的重建件。这一点与审计的 N12 结论一致，但本次把风险从“能否加载”推进到“加载后语义是否正确”，后者发现真实缺陷。

---

## 2. route 0x89e1 REA 裁定（REA-only）

完整 ABI 见同目录 **`route_0x89e1_abi.md`**（判定 **CONTRACT-COVERED**）。摘要：

- **常量**：`0x89e1 = SIOCPROTOPRIVATE+1 = SIOCGETSGCNT`（IPv4）/ `SIOCGETSGCNT_IN6`（IPv6，同值）；不是 MPLS 私有 ioctl。
- **fd**：`FUN_000e9444` 创建 `AF_INET/AF_INET6 + SOCK_RAW + IPPROTO_IGMP/IPPROTO_ICMPV6` 的 MRT socket，并 `setsockopt MRT_TABLE(0xd1)/MRT_INIT(200)/MRT_PIM(0xd0)`；fd 存于对象 +0x80。因此 0x89e1 走 `ipmr/ip6mr` 的 socket ioctl（compat）路径。
- **ABI**：IPv4 `struct sioc_sg_req` **0x14 B**（src,grp,pktcnt,bytecnt,wrong_if）；IPv6 `struct sioc_sg_req6` **0x44 B**（sockaddr_in6 src@0、grp@0x1C，计数 @0x38/0x3C/0x40）。route 在 `FUN_00100288@0x100288` 按 IPv4/IPv6 分支填/读这些偏移；错误串 `mfc cache report failed for <src> <grp>`。
- **应答者**：官方 7.26 内核内建 ipmr/ip6mr。REA（当前 Image726.elf sha `2c79f464…`）：`0x6d1f7c` 拷贝 0x14（v4，`ev_b54e6f25…`）、`0x725090` 拷贝 0x44（v6，`ev_e32a001f…`）。我方 #151 `CONFIG_IP_MROUTE=y / CONFIG_IPV6_MROUTE=y / CONFIG_COMPAT=y`，对应 `net/ipv4/ipmr.c:1717/1733/1768`（compat）与 `net/ipv6/ip6mr.c:1953/1969/2004`（compat），字段/尺寸一致 → **覆盖**。
- **新缺口候选 `XG040G-MFC-VENDOR-ABI`**（不属于 0x89e1，但同 fd 的相邻契约）：route `FUN_000fd894`/`FUN_000fd604` 用 `setsockopt(fd, 0/0x29, 0xcc/0xcd, …)` 编程 MFC，v4 结构为 0x20B 紧凑头 + u32 olist@0x20，v6 为 0x40B 头 + u32 olist@0x40；官方内核 `ip_mroute_setsockopt@0x6d16b4` 接受（`optlen>0x1f`，copy 0x20，count@0x1C，olist@0x20）与 `ip6_mroute_setsockopt@0x724830`（`optlen>=0x40`，copy 0x40，olist@0x40）。我方 mainline `ipmr.c:1488-1498` 要求 `optlen == sizeof(struct mfcctl)`（60 B）、`ip6mr.c:1736-1745` 要求 `>= sizeof(struct mf6cctl)`（92 B）且无 olist → route 的 MFC add/del 将 `-EINVAL`/误解析。S-13 边界：静态对照，未在 QEMU 实际执行 route 的 MFC add。

---

## 3. bridge2 ioctl 常量 REA 裁定（REA-only）

完整 ABI 见同目录 **`bridge2_ioctl_consts_abi.md`**（判定 **CONTRACT-COVERED**，无新缺口）。摘要：

- 审计的“2 个 ioctl 站点、0 个数值常量”是两个 ioctl 入口：真实包装器 `FUN_0004a780@0x4a780` 与 `0x5c190` 的 `<EXTERNAL>::ioctl` thunk。request 常量在包装器调用者。
- 种子化 REA：`procedure-references --direction incoming 0x4a780` → **6 条**（4 个用户调用 + `FUN_0004a7a0` 包装调用 + 自身跳转），全部 `UNCONDITIONAL_CALL/JUMP`，`indirect=false / data=false / computed=false` → 派发已穷尽。
- 解析结果：`0x89a0 SIOCBRADDBR`（FUN_0002bdb4）、`0x89a1 SIOCBRDELBR`（FUN_0002b3c4）、`0x89a2 SIOCBRADDIF` / `0x89a3 SIOCBRDELIF`（FUN_0002b860）；`0x89f0 SIOCDEVPRIVATE`（FUN_0004a7a0），载荷首字：`0x0e=14=BRCTL_SET_BRIDGE_STP_STATE`（RouterOS 重载位图）、`0x67=103=ABRCTL_SET_PORTHORIZON`。
- 覆盖：我方 bridge2 源码 `br_ioctl.c:830/852`（0x89a0–0x89a3）、`br_ioctl.c:290`（STP 重载）、`br_ioctl.c:412`（PORTHORIZON）、`br_device.c:520`（`.ndo_siocdevprivate`）、`ctl.h:77`（103）；GPL vendor `gpl/bridge2/ctl.h:53` 同号；官方 `bridge2.ko`（sha `e492c37e…`）REA 入口级确认：`br_ioctl_deviceless_stub@0x10e780` 只收 0x89a0/0x89a1，`br_dev_ioctl@0x10eb40` 收 0x89a2/0x89a3/0x89f0，私有 dispatcher `FUN_0010cf68` 的 `case 0xe` 为 STP 重载、`case 0x67` 存在。

---

## 4. 新缺口/后续清单（roadmap）

| ID | 类型 | 状态 | 内容 | 建议动作/成本 |
|---|---|---|---|---|
| `XG040G-MFC-VENDOR-ABI` | 通用内核契约（PIM/MFC 数据面） | **N（新）** | route 的 MRT_ADD_MFC/DEL_MFC 厂商紧凑 ABI 未被 mainline ipmr/ip6mr 覆盖（v4 0x20B 头+u32 olist；v6 0x40B 头+u32 olist） | 0.5–1 人日：REA 官方 ipmr/ip6mr 全函数确认所有字段/计数/删除语义 → 在我们 6.18.60 树内加 vendor ABI 分支（可回退补丁）→ QEMU 复刻 route setsockopt 正向用例 + 负例 |
| `XG040G-SCHRATE-OPTION-ABI`（并入 N12 行） | 重建缺陷（QoS） | **残余（新）** | `work/wp11/sch_rate/sch_rate.c` 的 `rate_init` 条件多要 4B；官方 net 4B raw TCA_OPTIONS → rate=0 → 黑洞 | 0.1–0.25 人日：改一行 → 重建 #151 → 替换 initrd 全部 sch_rate.ko 副本 → 重跑本 QEMU 洗白（+ 板级 `/queue` 可选） |
| `WP12S11-B-02` / `IT-BR-01` / IGMP B4 / K03 / K04 | 既有 | 不变 | 不在本波范围 | 见审计 §6 |

---

## 5. 台账追加（append-only，未提交）

追加到审计对象台账 `git/opros_build/docs/campaign/ledger/results.jsonl`（与 `XG040G-GENERIC-AUDIT` 同文件；`work/cli_test_726/results.jsonl` 未改，避免与在飞 Boot 波冲突）：

| ID | status | 摘要 |
|---|---|---|
| `XG040G-N12-SCRATE-WASH` | PARTIAL | 加载/注册/生命周期/负例 PASS；rate 4B ABI 语义 FAIL（rate=0 黑洞）；修补探针 SHAPED；残余重建 |
| `XG040G-ROUTE-89E1-REA` | PASS | CONTRACT-COVERED；ABI 0x14/0x44；官方+我方 compat 路径一致；新缺口 MFC vendor ABI 另立 |
| `XG040G-BRIDGE2-IOCTL-CONSTS` | PASS | CONTRACT-COVERED；0x89a0–0x89a3 + 0x89f0(0x0e/0x67)；派发穷尽 |
| `XG040G-MFC-VENDOR-ABI` | N | 新缺口候选（route MFC add/del 厂商紧凑结构） |

追加脚本保留在 `work/n12/scripts/ledger_append.py`：`flock(LOCK_EX)` 独占、按 id 幂等、逐行一个 JSON 对象，不重排、不改写既有行。追加前后行数与文件 sha256 记录在 `evidence/ledger_append.txt`。

---

## 6. 证据与哈希

目录：`.../pon_campaign/generic_followups_20261211/`

```
generic_followups_20261211.md          本报告
route_0x89e1_abi.md                    0x89e1 全量 ABI 裁定
bridge2_ioctl_consts_abi.md            bridge2 ioctl 常量 ABI 裁定
evidence/qemu/                         QEMU 控制台日志、命令、模块、init、patch、构建日志
evidence/rea/                          REA Evidence JSON（route/bridge2/sch_rate/kernel726/bridge2.ko）
SHA256SUMS                             全目录哈希
```

关键哈希：

| 对象 | SHA-256 |
|---|---|
| kernel #151 Image.gz | `f2bfb3954bd9143f6417cc95068a4f6119e0d91b3dbaa6fb2a98cd2fd41c3063` |
| 官方 route | `ee7cc3add653daeb8e36ab93442f93bf8b1dac44db030e2e88dd292ca1a101b6` |
| 官方 bridge2 | `38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0` |
| 官方 bridge2.ko | `e492c37ed6e34279f7dc1750fb9a3f84a60d32b770044957425b629106e89ab7` |
| 官方 sch_rate.ko（5.6.3） | `b97ed925b8d21a7253fb217b29764e9d5beec2c90f202b6a08a31860dfbc4a86` |
| staged sch_rate.ko（#150 initrd） | `b23177ef2df752018a9b891ca627a204a0cd4e6cdfa79a2fa7a11d1b2646ceac` |
| fresh #151 sch_rate.ko | `0d34a12c296c328eeb32bd96a6dffe0a3248bcb53be549578273ac69bb559c33` |
| patched probe sch_rate.ko | `efaacaf621335609d6e960c0f0c2abace79c9abaa9805ef03fe6f9fc4290d541` |
| 官方 Image726.elf | `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86` |
| 官方 Image726（裸） | `fc16f87b40589c153c4b47282efcf4a5b8f11b8c1ade1f693be7a6b6ae8a4afa` |
| initramfs n12.cpio（run1） | `517a4632091b33dcceaa75d5ed5e95273e5d800b776b85517e950d369893f63c`（见 `evidence/qemu/n12_qemu_cmd_run1.txt`） |
| initramfs n12.cpio（run2） | `da34ef1f8a9cb22d008e86e2f9d815efc1a9ebce9dba75f0cebb54469f758620`（`evidence/qemu/n12.cpio`） |

REA Evidence ID 汇总：

| 对象 | 操作/地址 | Evidence ID |
|---|---|---|
| route | decompile 0x100288 | `ev_2455535b0cf16650bb6fd52a7a43c4cf2ba0d14470a91494847c4bcd02df42fc` |
| route | decompile 0xe9444 | `ev_04d8a05b4dec85a2d4bb81e6a4de856baf0e4d6c1ed0bdd38f60ead76d6fa2eb` |
| route | decompile 0xfd894 | `ev_dd7e29b975f3be7bbeb7669f3874ccdf973a42c67156fcec727d0704aa0bc80f` |
| route | decompile 0xfd604 | `ev_7b08b8e1677b1762dcd47e5e3cea05bd40b7c27ef040cf7e1726c5ab12203adb` |
| official Image726.elf | decompile 0x6d1f7c | `ev_b54e6f25e7f98d0f782cf28cf24dc235379d5cbd792ee1b3171f0b89012b49bd` |
| official Image726.elf | decompile 0x725090 | `ev_e32a001f0a30eb015bdb2285121d82babf975ab47cf6504c001a8224a2f239ba` |
| official Image726.elf | decompile 0x6d16b4（MFC setsockopt v4） | `ev_302b22e7688cf7d7f0e8caf4c14c9ff25e86f444136d7a567ef3d72f07cac6ac` |
| official Image726.elf | decompile 0x724830（MFC setsockopt v6） | `ev_b9a62d810d91862034dc259c7ddb8e3e64a0652d9fba028115ae562ef0c0bbdf` |
| official bridge2 | incoming refs 0x4a780 | `ev_ab04408da93d65ba9b6c75e673223633b335fe8e7e84d42c2ce6dbf4df22d5e1` |
| official bridge2 | decompile 0x2b3c4 | `ev_14944f466ca1f41e9c4db661f536d95097a9870144dd85e773de0593dfab261f` |
| official bridge2 | decompile 0x2b860 | `ev_d4fdd596d6cf23210ec61f4bca1e08e881638ebbf08591422b7ba93eff521d9e` |
| official bridge2 | decompile 0x2bdb4 | `ev_f4dfe42469918deed8e0117d62bf12e673a964748c0c9fcd3294cf9225eebdec` |
| official bridge2 | decompile 0x4a7a0 | `ev_376977d4a98172fa15c75bb79f759f7d4fd109a66f013f43a8ef74e9311cfc46` |
| official bridge2.ko | br_ioctl_deviceless_stub | `ev_c865f9ddc2179dc8a95ac9a3fb5649b6ca3b2ae2cd54264d3b2ec28aa7e013a0` |
| official bridge2.ko | br_dev_ioctl | `ev_882d0831c0550dc7516b1f49819991bbf0df2ed922e11cf8c223ce1d7524e835` |
| official sch_rate.ko | rate_init instructions | `ev_90434bd503ddfe12262b57477b070e91c0d9615e88d309d8f5b4b087479fafd1` |
| official nova/bin/net | 0x943f0 instructions（TCA_OPTIONS len=4） | `ev_f9574db1b557c3670f701a40a036c84aecc37647c0f1ba1181b8e4d974582fa6` |
| official sch_rate.ko | rate_init decompile | `ev_c31918469c27118d61da68975cc4192c98634efeae589b56b7048e84f3aea3b1` |

---

## 7. 诚实限制（S-13）

1. **N12**：QEMU 使用自制 rtnetlink 客户端，不是官方 CLI/iproute2；其请求与官方 net `FUN_000943f0` 的 REA 形态一致，但“官方 net 真实运行 `/queue simple`”仍未在本波执行（无 QEMU 凭据）。N12 判定基于模块/注册/生命周期 + ABI 语义 + 修补探针，不宣称官方 CLI 业务级 PASS。
2. **N12 负控制**：官方 5.6.3 .ko 的拒绝发生在 `struct module` 尺寸检查；vermagic 字符串差异（5.6.3 vs 6.18.60）由 `modinfo` 记录，但内核未走到 vermagic 比较。`CONFIG_MODULE_FORCE_LOAD=n`，未尝试强制加载（二进制红线：不改官方 .so/.ko）。
3. **route 0x89e1**：0x89e1 本体为静态 REA 判定（compat 结构尺寸/字段/拷贝长度），未在 QEMU 中让官方 route 实际发 ioctl；建议后续用 QEMU 内 route 或小工具做一次运行时正向/负例（成本 ~0.25 人日）。
4. **MFC vendor ABI**：静态对照结论；未实际执行 route 的 MRT_ADD_MFC。方法边界已写入 ABI 文档 §6.3。
5. **bridge2**：官方 `bridge2.ko` 只做入口级 REA 比对，未做全模块逐函数差分；用户态派发已穷尽（incoming 6 条无 indirect/data），但 Ghidra 对未解析 computed flow 不产生记录（已声明）。
6. **kernel 语料 sha**：`pseudo_core` 的 target 是旧 ELF 包装 `7d6c4071…`；本波已用当前 `Image726.elf`（`2c79f464…`）重跑 `0x6d1f7c`/`0x725090` 并做文本字节一致性核对（`0x6d1f7c/0x725090/0x6d16b4/0x724830` 四段 ELF==Image 均为 True）。其余官方函数引用既有语料并在本报告标注。
