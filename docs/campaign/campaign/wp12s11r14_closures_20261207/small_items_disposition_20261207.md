# WP12S11 三小项处置研究 — TOOL-03 / RA-renew / SW-13

- 文档 ID：`WP12S11-SMALLITEMS-DISPOSITION-20261207`
- 日期：2026-12-07（服务器 ax3lab 本地时间 CST）
- 范围：**仅研究与文档**。未上板、未动继电器/串口/TFTP/锁、未启用 QEMU、未改官方 rootfs、未写台账、未做 git 操作。
- 输入：`$S/acceptance_726/`（S-11 主计划、四发现 REA 报告、台账聚合）、`work/cli_test_726/results.jsonl`（只读）、官方 rootfs（只读）、`$R` 模块树、服务器 REA（Ghidra 12.2）。
- 依据规则：R-01/S-10（未知先 REA，官方二进制为准）、S-8（console `.mem` 纯数据编辑需结构分析 + 逐字段记录 + 回滚原件）、S-9（平台后端补内核契约）、S-5（硬件无关层先 QEMU，本波不启用）、R-06（板卡断电）。
- `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- `$R = /home/free/xg-040g-md/fwdfast_rea`
- 台账口径：`results.jsonl` append-only，判定按 **latest-by-id**。

---

## 0. 结论速览

| 项 | 台账 latest | 机制结论（本波 REA） | 处置裁定 | 闭波动作 |
|---|---|---|---|---|
| **TOOL-03** `/tool profile` | `E`（行 1389） | `/tool profile` 进入官方 `profiler` 守护进程；其启动函数 `FUN_00015bc4` 首次启动自动加载 `oprofile.ko` 并 `open("/dev/oprofile/buffer")`；失败即返回 `failedMsg("could not start")`。我方 6.18.60 内核 `CONFIG_PROFILING=n`、`CONFIG_PERF_EVENTS=n`，树内**无 `drivers/oprofile`、无 `CONFIG_OPROFILE` 符号**；官方 5.6.3 内核以 `oprofile.ko` 提供该能力。 | **(c) 环境受限，正式 E**：缺失能力 = 内核 OProfile 子系统（`/dev/oprofile`）。非 `.mem`、非用户态、非 handler 缺陷。 | 台账补一行精确机制 note；不实施 backport（必要模块集外，且源码不在服务器）。 |
| **RA-renew** | `NOT-CLOSED`（行 1222；行 833 为 PARTIAL 基线） | `/certificate/scep-server/ra/renew` 是官方命令记录（VA `0x4008b830`，flags `0x200`，子向量→`numbers`），绑定 cerm handler `0x07`（程序字节 `0x13`）。失败发生在 **parser 的 item 解析层**：`FUN_000287c8` 发 `no such item`；括号中的 `(4)` 是 `FUN_00023874` 硬编码的 message kind=4（`FUN_00023664` 存入 `+0x1c`），**不是**用户索引或缺失项编号。同批 `requests grant <位置索引>` 成功，说明 item 通道本身可用，但 grant 前紧邻执行了 `requests print detail`，renew 前没有紧邻的 `ra print`。 | **(c) 执行验证受限，正式 E（待证）**：REA 已排除 `.mem`/内核/后端编辑；剩余证据是一次板级重跑（print→`renew numbers=0`）+ 负向对照。 | 板级（或下一波允许的 QEMU）重跑；若官方同型复现则按 official-parity 升 PASS(R)；否则再 REA 目标见 §3.6。 |
| **SW-13** 空 submenu 映射 | `PASS`（行 1408，WP12S11R2-REA 重分类） | 板级 `.mem 5a566ab8` = 官方 `77810ccc` + **151 字节 Lever B 补丁**（S1 子向量追加 18 个 Music 记录）。40 探针 20 absent / 17 empty / 3 table 已**逐条映射完毕**：20 accessible = 18 Music 记录 + `acl/policer`（已挂载 acl 的子命令）+ `qos`（`qos-group` 的前缀缩写）。3 个 table 是 Music store 的默认/动态记录，非官方平台能力。官方 `.mem` 基线不挂载这 18 条，40 探针全 `bad command name`。 | **(a) S-8 `.mem` 数据编辑（建议回退）**：把 initrd 内 `/ros/nova/lib/console/1073741824.mem` 恢复为官方 `77810ccc`。结构分析前提已满足（`wp12t_console_mem_structure.md` + `wp12w` §2.1 + `mem_experiment` manifest）。 | QEMU 40/40 `bad command name` + S1 7 菜单回归 → 板级复核 → 台账追加验证行。若主 agent 决定保留 beyond-parity，则映射表已足以维持 PASS，不需再编辑。 |

> 一句话：三项都**不是**“补一个后端模块就能修”的同类问题。TOOL-03 是内核能力缺失（E），RA-renew 是执行验证窗口缺失（E/待证），SW-13 是数据层回退即可归零的已知偏差（S-8）。

---

## 1. 台账与既有证据现状

### 1.1 台账行（只读，未修改）

| 行 | id | 状态 | note（摘要） |
|---|---|---|---|
| 833 | `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` | `PARTIAL` | 基线 B3C2：“无 RA 实例；记录 PARTIAL” |
| 1222 | `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` | `NOT-CLOSED` | Boot #42 板级重跑：“RA renew still fails in bare/positional form; cause 待证”；证据目录 `$S/board25_wp12c42` |
| 1319 | `WP12S11-SW-13` | `NOT-CLOSED` | 40 子菜单探针全部 bad command/syntax error；证据 `$S/board27_wp12c44/50_b11_3` |
| 1325 | `WP12S11-SW-13` | `NOT-CLOSED` | 20 absent / 17 empty / 3 accessible（`egress-vlan-tag`、`ingress-vlan-translation`、`port-leakage`），记为待 REA/台账纠正 |
| 1377 | `WP12S11-TOOL-03` | `FAIL` | torch/profile 帧捕获；traffic-monitor 可读 |
| 1389 | `WP12S11-TOOL-03` | `E` | torch 正常退出；traffic-monitor add/print/remove 生命周期 PASS；`/tool profile` 返回 `failure: could not start`，profile 维度为 E |
| 1408 | `WP12S11-SW-13` | `PASS` | WP12S11R2-REA 重分类：3 个 accessible 是 S-8 Lever B `.mem` 产物，不是功能缺口；net Music handler 无条件注册；数据操作 `no such switch` |

### 1.2 本波新增 REA 语料（只读产物，位于 `work/pseudocode_user/`）

| 目标 | sha256 | 语料路径 | 用途 |
|---|---|---|---|
| 官方 `profiler`（38,744 B） | `86c5ea4cce24e671c9fbdf3b97c9055b5958f1909a07f8f761b9d8b645908066` | `$R/work/pseudocode_user/nova__bin__profiler/functions/functions/` | TOOL-03 启动路径 |
| 官方 `cerm`（849,268 B；`cerm-worker` 同哈希符号链接） | `841e691a439316063d422c421300baebc1cd797bef0fca8521f478db14a429e4` | `$R/work/pseudocode_user/nova__bin__cerm/functions/functions/` | RA handler 注册与证书存储 |
| 官方 `parser`（798,384 B） | `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd` | `$R/work/pseudocode_user/nova__bin__parser/functions/functions/` | `no such item` 来源与 item 解析 |
| 官方 `net`（既有语料） | `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95` | `$R/work/pseudocode_user/nova__bin__net/functions/` | 四发现报告已引用的 Music handler 证据 |

REA 分析 profile digest：`67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5`（Ghidra 12.2）。

### 1.3 既有文档（本波引用）

| 文档 | sha256 |
|---|---|
| `$S/acceptance_726/wp12s11_acceptance_plan.md` | `9371d9abd8edb2614c0e496cb6845269feb0b91490899bb056075d4fc98116b7` |
| `$S/acceptance_726/wp12s11r2_four_findings_rea.md` | `a8ac7f79de711be25579488d98214d947db0fa08faa5a0282b91373cdfc5a800` |
| `$S/switch/wp12t_console_mem_structure.md`（S-8 结构分析） | `8bcd003ccd97bce91aa80941a455e05c4639796416690fe26cdc87b6e07dd9d5` |
| `$S/switch/wp12w_music_handler_gate_and_mem_mount.md`（Lever B 字节级差分） | `58adc6113a42f578cfc45fec72e514419d07a8587e18eb3cb7e4150504bf5944` |
| `$S/handoff_20261207_0848/HANDOFF.md` | `cb8fc9c2ce549c928fdf5aaa012767fae9c173b536e0338a8c637a2eb107968e` |
| `$S/board27_wp12c44/60_b11_6/tool03.txt` | `a4b3da7e5149fc9b56fae26d53e8451b5b37f2be514cbcafe0fb65b63bd5a02f` |
| `$S/board25_wp12c42/40_b42/batch4/scep_ra_renew.txt` | `8e0873d8c8f2578a1d29a2d954b9c31499b0e6d70a7e84c82144017aad433ea4` |
| `$S/board27_wp12c44/50_b11_3/fix9b_sw13.txt` | `2afc75fb446be531dba5e249d96e276f70a76225f80adb34f5cb4d2636c1ac16` |
| `$S/board27_wp12c44/50_b11_3/sw13_diffv.txt` | `c11c8e8fddb23a51f57f458fc1aefc4dc51d80dc629eaf6b76c1e5fa7c66de07` |

---

## 2. TOOL-03 — `/tool profile`：为什么失败，闭波怎么处理

### 2.1 现场事实（Boot #44，`$S/board27_wp12c44/60_b11_6/tool03.txt`）

- `/tool torch interface=ether3`：输出监视帧，Ctrl-C 退出干净（`torch=True`）。
- `/tool traffic-monitor` add/print/remove 生命周期 PASS（`s11tm`，traffic=transmitted trigger=above）。
- `/tool profile`：返回 **`failure: could not start`**（同一文件第 2 段）。无 crash、无 Oops。
- 台账行 1389 因此把 TOOL-03 的 profile 维度判 `E`；torch/traffic-monitor 维度已 PASS。

### 2.2 REA 机制：profiler 依赖 OProfile 内核驱动

官方 `/nova/bin/profiler`（sha `86c5ea4c…`）很小（38,744 B）。REA 语料
`$R/work/pseudocode_user/nova__bin__profiler/functions/functions/0x15bc4.c`
（`FUN_00015bc4`，范围 `0x15bc4–0x163e3`）是 `/tool profile` 的启动函数（“START ” 路径）：

1. 首次启动（`DAT_0001a2f8 == 0`）时构造字符串 `"oprofile.ko"`，调用
   `nv::mod::loadMany(...)`（2 个模块参数）尝试加载内核模块；随后置 `DAT_0001a2f8 = 1`。
2. `mlockall(1)`；通过 `FUN_00014304` 写入/读取 `/dev/oprofile/cpu_buffer_size`、
   `/dev/oprofile/buffer_size`、`/dev/oprofile/buffer_watershed`、
   `/dev/oprofile/backtrace_depth`、`/dev/oprofile/pointer_size`、`/dev/oprofile/cpu_type`。
3. 打开 `/proc/kallsyms` 导出符号表到 profile 输出流（若设置了保存文件）。
4. **`open("/dev/oprofile/buffer", 0)`**。失败则打印日志
   `"open profile buffer failed: <errno>"`，随后走到函数尾部：
   `nv::failedMsg(param_1, "could not start", 0xf)`。
5. 只有 buffer 打开成功才 `fork()` reader、注册 ThinRunner socket/timer，并返回成功消息
   （携带 `profiler::CPU`）。

因此现场 `failure: could not start` 的**唯一现实路径**是 `/dev/oprofile/buffer` 不存在/不可打开
（`oprofile.ko` 未能加载）。字符串 `"profile already running"` 只在已运行时出现，现场不是该分支。

### 2.3 我方内核与官方内核的差异（能力缺失的精确表述）

| 项 | 官方 7.26beta7 运行环境 | 我方 #147（6.18.60） |
|---|---|---|
| 内核版本 | 5.6.3（rootfs 模块树 `/lib/modules/5.6.3/`） | 6.18.60（`Linux 6.18.60 #147`，见 HANDOFF §2.2） |
| OProfile 驱动 | `/lib/modules/5.6.3/kernel/arch/arm64/oprofile/oprofile.ko`，sha `e6e9ae7b9db89f351beaff5d792a47f5662bb2e9e8ba1f87e931e0a7b2bfc827`，`vermagic: 5.6.3 SMP mod_unload aarch64`，GPL，alias `fs-oprofilefs` | 树内**无 `drivers/oprofile`**；Kconfig/Makefile/MAINTAINERS 对 `oprofile` **零命中**；无 `CONFIG_OPROFILE` 符号 |
| 内核 profiling 配置 | 厂商内核启用 OProfile（模块存在即证） | `CONFIG_PROFILING` 未设、`CONFIG_PERF_EVENTS` 未设、`CONFIG_KALLSYMS_ALL` 未设（生产 defconfig `opros_dev/kernel/config/xg-040g-md-realdev.config` 第 253/262/265 行） |
| 模块树是否随镜像下发 | 是 | 否：initrd 约定**剔除 5.6.3 参考模块树**（HANDOFF §2.2），且 5.6.3 `.ko` 不能在 6.18.60 上加载（vermagic/API 不符） |

结论：这不是 console `.mem` 菜单缺失（命令记录存在并可达，见 `/tool/profile` 记录
VA `0x4007b788`，flags `0x200`），也不是 profiler 用户态二进制缺失（官方 rootfs 自带且运行到
“could not start”），而是**内核没有 OProfile 子系统**，导致 profiler 无法获得 `/dev/oprofile`。

### 2.4 裁定：**(c) 环境受限 — 正式 E**

- 缺失的环境能力（精确表述）：
  > **“OProfile 内核驱动（`/dev/oprofile`）在本平台 6.18.60 内核中不存在；官方 5.6.3 内核以
  > `oprofile.ko` 提供。`/tool profile` 的官方用户态 `profiler` 首次启动自动加载该模块并打开
  > `/dev/oprofile/buffer`，打开失败即 `failure: could not start`。”**
- 不是 `.mem` 数据缺口：菜单/命令记录在官方 `.mem` 中存在且绑定正常。
- 不是 S-9 平台后端契约：OProfile 是通用内核 profiling 子系统，不是 EN7581 平台语义；
  S-9 不覆盖“为诊断工具重建一个已被本内核树移除的子系统”。
- 不是 license 门控：profiler 已运行并走到内核接口失败；现场无 license 报错。
- 诊断属性：`/tool profile` 是诊断工具，不属于“必要模块集/数据面必要并集”。按用户
  “necessary modules only”目标，**建议接受 E，不做 backport**。

### 2.5 下一步（本波不实施）

**推荐路径（E 结案）**：
1. 输入：本报告 §2.2/§2.3 证据；台账行 1389。
2. 步骤：无代码改动；闭波时向台账追加一行 `WP12S11-TOOL-03`，status `E`，note 写明
   `profiler FUN_00015bc4 / open /dev/oprofile/buffer / oprofile.ko absent in 6.18.60; official 5.6.3 ships oprofile.ko; diagnostic-only, out of necessary union`。
3. 验证：不需要 QEMU/板级（能力缺失是配置/树内事实，已由 defconfig 与 REA 双证）。
4. 预期台账：latest = `E`（机制明确化，非新增失败）。

**可选路径（仅在用户书面要求 profile 能力时）**：
1. 输入：5.6.3 内核源码中的 `drivers/oprofile` 与 `arch/arm64/oprofile`。**注意：服务器现有
   GPL 解包只有 `$R/gpl/{bridge2,l2tp,xt_misc}`，无 OProfile 源码树**；服务器只有官方
   `oprofile.ko` 与 REA 伪代码语料 `$R/work/module/oprofile/`（仅可作行为参照，不是源码）。
2. 步骤：取得 5.6.3（或 5.6.x）源码 → 回移 OProfile 核心 + arm64 后端到 6.18.60 →
   开 `CONFIG_PROFILING`（timer 模式可避免依赖 `PERF_EVENTS`）→ 编 `oprofile.ko` →
   放入 initrd 模块树 → 启动脚本按需 `insmod`。
3. 验证（S-5/S-7）：QEMU 内 `/tool profile` 2 s 出帧、退出干净；再板级复核。
4. 风险：6.6+ 上游已无该子系统，API 漂移需逐点适配；`CONFIG_KALLSYMS_ALL` 未开时符号解析
   受限；收益仅为诊断工具。**不建议在必要并集内实施。**

---

## 3. RA-renew — `/certificate/scep-server/ra/renew` 到底卡在哪

### 3.1 该项是什么（先消歧）

- 计划 `WP12S11-C-08`：`TC-CERTIFICATE-SCEP-SERVER-RA-RENEW`（NOT-CLOSED）；
  关闭路径写的是“REA 官方 net 的 renew 选择器/事务路径”。
- 本波 REA 更正归属：RA renew 不属于 `net`。`/certificate` 树由 **cerm** 处理：
  - `/certificate/scep-server/ra` 记录 VA `0x40021bf8`，`mark = 0xffff0b13` → handler `0x0b`、程序字节 `0x13`；
  - `/certificate/scep-server` 记录 VA `0x40021ae8`，`mark = 0xffff0413` → handler `0x04`；
  - `/certificate/scep-server/ra/renew` 记录 VA `0x4008b830`，`flags = 0x00000200`（命令，非容器），
    `+0x0c -> 'renew'`，`+0x10` 子向量 1 项 → `0x4003624c`（`/certificate/scep-server/ra/disable/numbers`，
    即共享的 `numbers` 参数记录），`+0x28 = 0xffff0713` → **handler `0x07`、程序 `0x13`**。
  - `cerm`（sha `841e691a…`）是唯一含 SCEP 字符串与 `/nova/store/cert/scep_*` 存储的证书守护进程；
    其主函数 `FUN_000286f0`（语料 `.../nova__bin__cerm/functions/functions/0x286f0.c`）注册
    handler `0x0b`（SCEP RA store，`/nova/store/cert/scep_ra`，vtable `0xb21ac`）与 handler `0x07`
    （对象 `DAT_000df1c4`，vtable `0xb13c4`）。assembly 交叉核对：`0x28f94 ldr r2,[r7]`（literal
    `0x29184 = 0x000df1c4`）、`0x28f9c mov r1,#0x7`、`0x28fa0 bl 0x17d6c (addHandler)`。
  - 因此 `.mem` 的 `0xffff0713` 与 cerm 的 `handler 7` 精确对应；程序字节 `0x13` = cerm
    （由“handler 号唯一匹配 + cerm 为证书/SCEP 唯一实现二进制”推得；程序号表的直接映射待证，低风险）。
- 命令的必填参数是 **`numbers`**：记录子向量指向名为 `numbers` 的记录；板级 bare 形式也交互提示
  `numbers:`（见 §3.3 转录）。规范非交互形式应为 `renew numbers=<逗号分隔列表>`。

### 3.2 板级现场（Boot #42，`$S/board25_wp12c42/40_b42/batch4/scep_ra_renew.txt`）

```
bare  = numbers:
        numbers: :put "###MK000043###"
        Script Error: incorrect usage, a comma-separated list is expected
zero  = no such item (4)
ra    = 0  name="b42ra" server-url="http://192.168.70.1/scep/b42" template=*2
        ... status="idle" ra-path="" ra-transaction-lifetime=1h on-smart-card=no
```

即：RA 对象存在（索引 0、status idle），但 `renew 0` 在 **parser 阶段**失败。

### 3.3 失败机制（REA 证明“(4)”不是索引）

1. **错误来源**：`no such item` 只在官方 `parser` 中（cerm 无该串）。REA 定位到
   `FUN_000287c8`（语料 `.../nova__bin__parser/functions/functions/0x287c8.c`，范围 `0x287c8–0x28daf`），
   由 `FUN_00024d04`（`0x24d04.c`，item 参数解析）调用。
2. **括号里的 4 是常量 message kind**：`FUN_000287c8` 调用
   `FUN_00023874(param_1,&msg,param_4)`；`FUN_00023874`（`0x23874.c`）再调用
   `FUN_000236e0(param_1,&msg,4,param_3,uVar1)`，其中 **`4` 是硬编码第三实参**；
   `FUN_000236e0` → `FUN_00023664(...,param_3=4,param_4)` 把 `4` 存入消息对象 `+0x1c`。
   因此 `no such item (4)` 中的 `4` 是**该错误类别调用链上的硬编码常量（message kind 字段）**，
   与用户输入的 `0`、与“缺失第 4 项”均无关。（“4 被渲染为括号字面量”的逐指令位置未证，低风险；
   若需要运行期对照，见 §3.6 的 `numbers=99` 负向探针。）
3. **解析逻辑**：`FUN_000287c8` 先从参数对象取 item 选择串（counted string）；为空 → 直接
   `no such item`；否则解析十进制索引，在“本地 item 表”中查 `FUN_00020510(...)`；对特定参数类型
   （`(**(...+8))() != 4` 为真才走远端）才会回退到远端 provider；两者皆失败也落到同一
   `no such item`。换言之，失败是 **console/parser 解析层拿不到可用 item**，不是 cerm 执行返回的错。
4. **同批对照**：`/certificate scep-server requests grant <位置索引>` 在 Boot #42 成功
   （batch4 脚本 `parse_pending(...)` 取索引后位置传参；grant 前紧邻循环执行
   `requests print detail`）。证明位置 item 语法与 item 通道本身可用。
5. **时序差异**：renew 之前最后一次 `ra print detail` 在 SCEP 客户端流程（add-scep/grant/scep-renew）
   之前，RA 状态已从 `requesting-certificate` 变为 `idle`；grant 前则紧邻 print。故当前最可能根因是
   **item 表新鲜度/取值形式**，而非 cerm 缺陷或内核缺陷。

### 3.4 已证 / 未证

已证（REA + `.mem` 数据）：
- 命令记录、必填 `numbers` 参数、handler 0x07/program 0x13 的绑定均为官方数据；官方 `.mem` 即如此。
- 失败在 parser 的 item 解析层；`(4)` 是固定 message kind。
- 位置 item 语法对同类命令可用（grant 对照）。
- 与 `.mem` Lever B 补丁无关（补丁只改 `/interface/ethernet/switch` 的 S1 子向量；
  证书树记录未变，见四发现报告 §2.4 的 151 字节差分）。

未证（需运行期）：
- `renew numbers=0`（紧邻 `ra print`）是否解析成功、cerm 随后返回什么（成功 / `RA certificate not
  available for RA server` / `Not a SCEP client!` / 其他）。
- 若仍 `no such item`：是本地 item 表未刷新，还是 renew 共享的 `disable/numbers` 记录的远端
  provider 对 handler 0x07 返回空。
- 官方同一状态（RA idle、ra-path 空）下的期望输出——严格 parity 需要官方同型运行证据。

### 3.5 裁定：**(c) 执行验证受限 — 正式 E（待证）**

- 本波任务明令板卡断电、QEMU 不启用，因此无法取得上述运行期证据；这不是产品能力缺失，
  而是**验证窗口缺失**。建议闭波台账把该项从 `NOT-CLOSED` 明确为 `E`（execution-deferred），
  note 记录本报告编号与重跑配方；重跑后再改 PASS/PASS(R)/NOT-CLOSED。
- **不采用 (a)**：官方 `.mem` 的 renew 记录与官方完全一致；无证据表明数据层有误，改 `.mem` 只会
  制造 official-divergence。
- **不采用 (b)**：无任何证据指向内核/后端契约；grant 通道成功，cerm 存储可读。
- **不采用 (d)**：尚未证明官方同型失败；待运行期对照。

### 3.6 下一步（闭波/下波执行）

**输入**：
- 当前镜像（注意：Boot #46–#52 仍携带 Lever B `.mem 5a566ab8`；若 SW-13 按 §4 回退，则用官方 `.mem`）。
- 官方 parser/cerm 不变；本报告 REA 地址供日志对照。
- 本地 SCEP 服务器（RA 的 `server-url=http://192.168.70.1/scep/b42` 指向板自身，流程可自包含）。

**步骤（同一 console 会话，按顺序）**：
1. `/certificate scep-server ra print detail`（刷新 item 表；记录索引与 `status`）。
2. `/certificate scep-server ra renew numbers=0`（规范形式；不要只发位置 `0`）。
3. 紧接 `/certificate scep-server ra print detail` 与
   `/certificate scep-server requests print detail`（观察 status / 新事务）。
4. 负向对照：`/certificate scep-server ra renew numbers=99`，预期同样
   `no such item (4)`（证明 `(4)` 与索引无关）。
5. 抓取 `/log print where topics~"cert"`（cerm 日志）与串口日志。

**判定**：
- renew 被接受且 RA 状态/事务变化 → PASS（记录精确输出）；若与官方同型对比有差异 → DIFF-V。
- 若 `numbers=0` 仍 `no such item (4)`：进入**后备 REA**：
  (i) cerm RA store 的 item 枚举方法（vtable `0xb21ac` 类的方法，及 handler 0x0b 的消息处理）；
  (ii) parser `FUN_000287c8` 前段 `FUN_000adb20/FUN_000adb58` 的本地 item 表来源与刷新时机；
  (iii) `numbers` 记录 `+0x58/+0x60` 远端描述符（消息 `0x00fd0007`）的目标与返回处理。
- 不建议再用位置 `0` 形式作为唯一证据（本波已证明 grant 可用位置，但 renew 的参数绑定记录是
  `disable/numbers`，位置语义未单独证实）。

**QEMU（S-5）**：若下一波允许 QEMU，可先用同一官方 userspace + 同 `.mem` 复现步骤 1–4
（自包含 SCEP 服务器），把“语法/时序”变量单独锁死，再上板；本波不启用。

**预期台账行**：
`TC-CERTIFICATE-SCEP-SERVER-RA-RENEW`，status `E`（本波）→ 重跑后按结果 `PASS` / `PASS(R)` / `NOT-CLOSED`；
note 必须写明“`no such item (4)` 的 `(4)` 为 parser 固定 message kind（`FUN_00023874` 常量 4），不是索引”。

---

## 4. SW-13 — 空 submenu 映射：差距是什么、怎么归零

### 4.1 差距定位

- 板级 `.mem`（Boot #44 与 #46–#52 的 `console_mem_identity.txt` 均为同一哈希；#45 无独立 identity 文件，未单独取证）sha `5a566ab8d959db12f317ed55a3b80462d2e18b94ac044a50f45b2f7619200b13`
  = **官方 `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` + 151 字节**。
- 151 字节全部是 S-8 **Lever B** 补丁（`$S/switch/mem_experiment/`，manifest
  `1073741824.mem.manifest.json`，编辑脚本 `leverB_edit_script.json`）：
  - `0x0227c0`（S1 记录 `0x400227b0` 的 `+0x10`）：`0x4003a158 → 0x401f9000`；
  - `0x0227c4`（`+0x14` 字节长度）：`0x4c → 0x94`；
  - `0x1f9000..0x1f9093`：新子向量 37×u32 = S1 原 19 项 + **18 个 Music 记录**。
- 因此“空 submenu 映射”的本质是：**我们在 console 数据层把 18 个 Music 菜单挂出来了，
  但本平台没有 Music switch 后端**。`print` 因 net 的 Music handler 无条件注册（四发现报告已用
  net `FUN_00024cbc@0x25c70 → FUN_00084c80` 证明）而成功返回空表/默认表；数据操作在 Ops 层失败
  （`no such switch` / `invalid port-or-trunk`）。官方 `.mem` 不挂载这些记录，故官方基线全部
  `bad command name`。

### 4.2 40 探针逐条映射（板级 Boot #44，`fix9b_sw13.txt`）

分类合计：**20 absent / 17 empty / 3 table**；20 个 accessible = **18 Music + `acl/policer` + `qos`**。

| 类别 | 数量 | 条目 | 成因 |
|---|---|---|---|
| Music 记录，print 空表 | 15 | `acl`、`dscp-qos-map`、`dscp-to-dscp`、`egress-vlan-translation`、`ingress-port-policer`、`mac-based-vlan`、`multicast-fdb`、`one2one-vlan-switching`、`policer-qos-map`、`protocol-based-vlan`、`qos-group`、`reserved-fdb`、`shaper`、`trunk`、`unicast-fdb` | Lever B 挂载的 Music 记录；net Music handler 0x40–0x54 无条件注册，返回空 schema 表 |
| Music 记录，print 有表 | 3 | `egress-vlan-tag`（4094/4095 动态项）、`ingress-vlan-translation`（`ports=switch1-cpu,lan2,lan3,lan4` 默认项）、`port-leakage`（lan3 相关项） | 同一批 Lever B 记录；板上存在 switch1，Music store 有默认/动态记录（QEMU 无 switch 时为空表）。数据操作仍失败，**不是数据面能力**；默认记录来源待证 |
| 已挂载 acl 的子命令 | 1 | `acl/policer`（print 空） | `acl` 菜单由 Lever B 挂载后，其子命令可解析 |
| 前缀缩写 | 1 | `qos`（print 空） | console 前缀匹配命中 `qos-group`（wp12w §2.5 已证 `qos print` 与 `qos-group print` 逐字节相同；`qos/map` 等子项 `bad command name` 亦证明解析到 qos-group） |
| l3hw-settings 族 absent | 4 | `l3hw-settings`、`l3hw-settings/advanced`、`-/monitor`、`l3hw-settings/monitor` | 官方 `.mem` 中该记录不满足挂载判据（flags `0x0040c238` 无容器位），基线本就 `bad command name`/`syntax error` |
| qos/* absent | 12 | `qos/map`、`qos/map/ip`、`qos/map/vlan`、`qos/monitor`、`qos/port`、`qos/port/reset-counters`、`qos/priority-flow-control`、`qos/profile`、`qos/reset-counters`、`qos/settings`、`qos/tx-manager`、`qos/tx-manager/queue` | 前缀命中 `qos-group` 后，其下无这些子命令 |
| rule 命令行 absent | 2 | `rule/reset-counters`、`rule/reset-counters-all` | 命令条目（非菜单），探针语法不适用；基线同型 |
| 其他 absent | 2 | `stats`（bad command name）、`unicast-fdb/flush`（`bad parameter print`） | S1/S2 未挂载扩展页与命令变体；官方基线同型 |

> 计数核对：15 + 3 + 1 + 1 + 4 + 12 + 2 + 2 = 40；empty = 15 + 1 + 1 = 17；table = 3；absent = 4 + 12 + 2 + 2 = 20。完全吻合台账行 1325。

### 4.3 官方基线（QEMU `77810ccc`，四发现报告 §3）

- `egress-vlan-tag`、`ingress-vlan-translation`、`port-leakage` 三项 `print` 均
  `bad command name (line 1 column 28)`；
- `add`：`egress-vlan-tag add vlan-id=100` → `failure: no such switch`；
  `port-leakage add` → `failure: no such switch`；`ingress-vlan-translation add ports=ether1` →
  `invalid value for argument port-or-trunk`；
- 即官方剖面下这些菜单根本不可达；40 探针的 `bad command name` 才是正确 parity。

### 4.4 裁定：**(a) S-8 `.mem` 数据编辑 — 建议回退 Lever B**

- **推荐做法：把 initrd 内的 `/ros/nova/lib/console/1073741824.mem` 恢复为官方 `77810ccc`**
  （不是“改一个字段”，而是移除一次实验性数据补丁）。理由：
  1. 项目目标为精确必要并集/官方 parity；18 个 Music 记录不带来任何可用数据面（无 Music
     switch 后端），只制造 20/17/3 的验收噪声；
  2. 回退后 40 探针应全部 `bad command name`，与官方剖面逐条一致；
  3. 生产 Boot #46–#52 仍携带 `5a566ab8`，说明该实验补丁已意外进入多轮验收与交付件；
  4. 回退是纯数据、可逆、可逐字节验证（输出 sha 应精确等于 `77810ccc…`）。
- **S-8 前提已满足**：
  - 结构分析文档：`$S/switch/wp12t_console_mem_structure.md`
    （容器格式、记录布局、挂载判据、无损工具与往返证明）；
  - 本次补丁的逐字段记录：`$S/switch/mem_experiment/1073741824.mem.manifest.json`
    与 `leverB_edit_script.json`（39 条字段编辑，含 old/new/reason/evidence）；
  - 回滚原件：`work/rootfs/nova/lib/console/1073741824.mem`（官方 `77810ccc`，只读保留）。
- **编辑草图**（二选一）：
  1. *整体替换*（最简）：initrd 成员 `ros/nova/lib/console/1073741824.mem` 替换为官方文件；
     重建 initrd/FIT。无需写 `.mem` 编辑器。
  2. *最小原位回退*（memtool patch，需 `--i-have-s8-approval`）：
     - `file 0x0227c0 -> 0x4003a158`（S1 `+0x10`）
     - `file 0x0227c4 -> 0x0000004c`（S1 `+0x14`，19×4）
     - `file 0x1f9000..0x1f9093`（148 B）清零（该区原为全零空闲区）
     - 输出 sha256 必须 = `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`；
       若不等，禁止使用。
- **替代方案（不推荐但可接受）**：保留 Lever B，把 §4.2 映射表作为 SW-13 的最终说明；
  台账行 1408 的 PASS 维持，注明“beyond-parity menu-stub；数据面需 Music 后端（超范围）”。
  这与“官方 parity”目标不符，且会让后续每次 40 探针都出现 20/17/3。

### 4.5 下一步

**输入**：官方 `.mem 77810ccc`；现有 initrd 构建工具（newc 替换配方见 wp12w §2.2 /
`tools/wp12w_patch_initrd.py`）；当前 FIT 配方。

**步骤**：
1. 生成回退 initrd（官方 `.mem`），复核 guest 内 `.mem` sha = `77810ccc`；
2. **QEMU 先行（S-5）**：同一内核/DTB/bootargs，与 Board `.mem` 基线对比：
   - `/interface ethernet switch` Tab 补全应回到 13 项（18 Music 消失）；
   - 40 探针全部 `bad command name`（`l3hw-settings`/`qos` 等按官方基线同型）；
   - S1 7 组可见菜单（root/host/port/port-isolation/rule/vlan/reset-counters）回归 0 mismatch；
   - 0 Oops/BUG/panic。
3. 板级复核（RAM-only）同矩阵；记录 `.mem` 身份与 40 条输出。
4. 重建 FIT（新 boot 号），保持 A/B 可回退（旧 FIT 含 Lever B 保留）。

**预期台账行**：追加 `WP12S11-SW-13`，status `PASS`，note：
`official .mem 77810ccc restored from Lever B 5a566ab8; board/QEMU 40/40 bad command name; S1 7 menus unchanged; Lever B removed because no Music switch backend (beyond-parity)`。
若保留 Lever B，则维持行 1408，并补一行映射说明（§4.2 表）而不动数据。

---

## 5. 执行矩阵（汇总）

| 项 | 输入 | 步骤 | 验证 | 预期台账 |
|---|---|---|---|---|
| TOOL-03 | 本报告 §2.2/2.3；defconfig；官方 `oprofile.ko` | 无代码（推荐 E）；可选 OProfile 回移（超范围） | 无（E 由配置+REA 双证）；可选 backport 时 QEMU→板 | `E` + 精确机制 note |
| RA-renew | 当前镜像；官方 parser/cerm；本地 SCEP server | 同会话 `ra print detail` → `renew numbers=0` → `ra print`/`requests print` → `numbers=99` 负向 | QEMU（若下波允许）→ 板级；抓 cerm 日志/串口 | 先 `E`（execution-deferred）→ 重跑后 `PASS`/`PASS(R)`/`NOT-CLOSED` |
| SW-13 | 官方 `.mem 77810ccc`；initrd 构建配方 | 回退 Lever B → 重建 initrd/FIT | QEMU 40/40 bad command + S1 回归 → 板级 | 追加 `PASS`（official parity；Lever B removed） |

---

## 6. 合规与自检

- 全程服务器侧只读研究：未上板、未动继电器/串口/TFTP/锁、未启用 QEMU、未改官方 rootfs、
  未写台账、未 git 操作、无凭据落盘。
- 二进制分析以 REA 为主（Ghidra 12.2，profile digest `67e3bc83…`）；`.mem` 差分、manifest、
  字面量池读取标注为数据/机械复核。未使用裸 objdump 作为主证据。
- 所有结论可溯源：REA 函数地址 + 语料路径 + 官方文件哈希 + 台账行号。
- 官方 ELF 零修改；`.mem` 本波零修改（只分析既有 Lever B 补丁件与官方原件）。
- 本报告自身哈希见同目录追加后的 `sha256sum` 记录（闭波由主 agent 复核）。

### 6.1 待证清单

1. RA-renew：`renew numbers=0` 在 RA idle 状态下的官方实际输出（成功串/失败串）；若仍
   `no such item`，本地 item 表来源与刷新时机（`FUN_000adb20/FUN_000adb58`）及 cerm RA store
   item 枚举（vtable `0xb21ac`）。
2. RA-renew：`.mem` mark 中程序字节 `0x13 = cerm` 的程序号表直接映射（现由 handler 号唯一匹配 +
   SCEP 实现唯一性推得；低风险）。
3. SW-13：板上 3 个 table 的默认/动态记录来源（Music store 默认 vs switch 状态注入）；
   不影响“非官方平台能力”的裁定。
4. TOOL-03：若未来实施 OProfile 回移，需 5.6.3 源码与 6.18 API 适配清单（本波不实施）。
5. RA-renew：`no such item (4)` 中 `4` 为 `FUN_00023874` 硬编码的 message kind（已证）；
   其在 console 输出层被渲染为括号字面量的精确代码点未逐指令证明（低风险；`numbers=99`
   负向探针可在运行期确认）。

---

（完）
