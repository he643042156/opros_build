# IGMP B4 / Q-USER-1 组 34 订阅真机闭环报告（Boot #82，RAM-only）

- 日期：2026-12-11（CST）
- 角色：board test agent（真机验证；RUNNING Boot #82；无 reboot、无电源操作、无 flash 写入、无 saveenv）
- 关联项：`XG040G-BR-IGMP-001`（B4 PARTIAL）、Q-USER-1、REA 报告 `XG040G-IGMP-QUSER1-REA`（sha256 `d8dc499981fac797b14abfcb2790619dafa153fba4a0ee8b696eec47f72ed11b`）
- 规则：R-06（单飞锁）、R-07（REA 为主）、R-10（诚实负结果）、S-12（账本+文档）
- 目标二进制：官方 `/nova/bin/bridge2` sha256 `38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0`（板上复核一致，未改动）

---

## 0. 判定摘要

**判定：PASS —— B4 / Q-USER-1 闭环。** 官方 7.26beta7 `bridge2` 在桥配置 `mlag-peer-port=ether3` 后，于 MLAG peer-port 引擎创建块订阅 NETLINK 组 34（`0x22`，RTNLGRP_BRIGMP）。判定性 kprobe 原始证据：

```
bridge2-2935 [001] 39460.298531: nlsx: (netlink_setsockopt+0x0/0x408) opt=0x1 val=0x1a
bridge2-2935 [001] 39460.298540: nls:  (netlink_setsockopt+0x0/0x408) opt=0x1 val=26 len=0x0
bridge2-2935 [001] 39460.298551: nlsr: (do_sock_setsockopt+0x58/0x10c <- netlink_setsockopt) ret=0x0
bridge2-2935 [001] 39460.298592: nlsx: (netlink_setsockopt+0x0/0x408) opt=0x1 val=0x22
bridge2-2935 [001] 39460.298594: nls:  (netlink_setsockopt+0x0/0x408) opt=0x1 val=34 len=0x0
bridge2-2935 [001] 39460.298597: nlsr: (do_sock_setsockopt+0x58/0x10c <- netlink_setsockopt) ret=0x0
```

- `opt=0x1` = `NETLINK_ADD_MEMBERSHIP`；`val=34`（十进制）/`val=0x22`（十六进制双探针）即组 34；紧随的 `nlsr ... ret=0x0` 证明内核接受该成员关系。
- **前后对照**：SET 前 `G34=0`（探针已证明能捕获 bridge2 的 `netlink_setsockopt`：启动时 CAP_ACK/EXT_ACK 共 2 次命中）；SET 后 2 s 起 `G34=1`，并在 +10/+30/+60 s 增长为 2/6/12，全部 comm=`bridge2`（PID 2935）。
- **门禁复核**：`br-igmp` R-running；`ether3` R/S running（ifname=`eth1`、ifindex=9、`LOWER_UP`、link-downs=0）；`mlag-peer-port=ether3` 已在 `print detail` 生效；peer 为同桥、运行中、非 MLAG bond 的物理口。
- **完整注入链（0x50073）未闭环**：需要第二个 MLAG 节点（MLAG bond，type `0x28`，且对端 hello 使 `helper+0xe4=2`），本环境不具备——环境限制，诚实负结果。本波成功判据为组 34 订阅证据，已满足。

---

## 1. 目标与判据

REA verdict (i)：官方 bridge2 订阅组 34 的**唯一**站点是 `FUN_00033194` 状态 3 创建块（`0x3343c..0x33444`，包装 `FUN_00029564`：`setsockopt(SOL_NETLINK=0x10e, NETLINK_ADD_MEMBERSHIP=1, &group, 4)`）；进入创建块前必须通过 `FUN_00030490` 的 MLAG peer-port 校验（失败串 `bridge disabled`/`no peer port info`/`peer port not bridged`/`peer port belongs to different bridge`/`bridge not running`/`peer port not running`/`peer port is an mlag bond`）。B4 四拓扑均为 `mlag-peer-port=none`，故 `G34_HITS=0`。

- 成功判据：`mlag-peer-port` 设置后，`netlink_setsockopt` kprobe 出现 `opt=0x1 val=0x22`（组 34）；SET 前无该命中（before/after 对照）。

---

## 2. 环境与前置

| 项 | 值 | 来源 |
|---|---|---|
| 板卡 | `xg-040g-md`，RouterOS 7.26beta7（build 2026-11-19 12:13:35），ARM64，4 CPU | `run2_final_state.txt` / baseline |
| 运行态 | Boot #82，kernel 6.18.60，RAM-only；uptime ~11 h | guest preflight + `run2_final_state.txt` |
| 官方 `bridge2` | `/nova/bin/bridge2` sha256 `38870f2c…d08a0`（未改动） | guest preflight |
| 板上模块 | `/ros/lib/modules/6.18.60/net/bridge/bridge2.ko` sha256 `1ad10cf7a7d46e94e9e9cd6c95b5f0f71cd38fefe1679ba40004061a4a9631d8`（#151 构建） | guest preflight |
| 内核符号 | `br_igmp_add t [bridge2]`、`br_igmp_notify t [bridge2]` | `/proc/kallsyms` |
| 模块数 | 65 | `/proc/modules` |
| 测试前状态 | 无桥、无 `br*` netdev、bridge2 未运行、tracefs 未挂载、kprobe_events 不存在 | guest preflight（`TRACE_PRE_MOUNTED=0`） |
| OpenWrt | Chaos Calmer 15.05.1，console `root@OpenWrt:/#`，`/dev/ttyUSB2` 115200 8N1 | `OWRT_CHECK_RC=0` |
| LXD | xgser 配置哈希 `2dc7897d0a2ce0b66d69ddaf365fffe97419993630d08bb11f19662e61ab91f4`（测试后复原一致） | 清理段 |

---

## 3. 方法

### 3.1 kprobe（12-10 方法学，含 in-run 自检）

- tracefs：`mount -t tracefs nodev /sys/kernel/tracing`；`TRACE_PRE_MOUNTED=0`（测试后恢复卸载）。
- 自检：`p:ksan vfs_read`，`echo 1 > events/kprobes/enable`，`cat /proc/version` 触发 → **`EN_SANITY=1`，`SANITY_HITS=1`**（自检有效；探针注册 `KSAN_ADD_RC=0`）。
- 正式探针（注册后**`EN_KPROBES=1`**、`EN_KPROBES_RECHECK=1`、`TRACING_ON=1`、`BUFSIZE_KB=1410`）：

```
p:kprobes/nls   netlink_setsockopt opt=%x2 val=+0(%x3):u32 len=%x4
p:kprobes/nlsx  netlink_setsockopt opt=%x2 val=+0(%x3):x32
p:kprobes/mrcv  br_multicast_rcv
p:kprobes/igmpn br_igmp_notify
p:kprobes/igmpa br_igmp_add
r10:kprobes/nlsr netlink_setsockopt ret=$retval
```

- 说明：`nls` 的 `:u32` 按十进制打印（组 34 → `val=34`），`nlsx` 用 `:x32` 打印 `0x%x`（组 34 → `val=0x22`），二者为同一调用的双探针；`nlsr` 为返回探针。
- 观测通道全部走 guest dbgsh（TCP 2222），不占用 RouterOS CLI 登录。

### 3.2 SSH 低速率方案（run 2）

run 1（02:37:15Z–02:40:30Z）在约 12 s 内发起约 16 次 SSH 登录，触发 RouterOS 临时登录限流（`Permission denied, please try again.`），`mlag-peer-port` SET 未执行——该 run 判为**无效**（其 BEFORE 对照仍记录了“bridge2 常驻 daemon、启动订阅早于探针”的差异来源；清理成功、export diff 0，日志保留为负样本）。

run 2 改为**全程 5 次 SSH 登录**，间隔 ≥10 s，每条登录用 `;` 分隔多命令（本波验证 RouterOS SSH exec 支持 `;` 与 `:delay`）：

| 登录 | 时刻（UTC） | 命令 | 结果 |
|---|---|---|---|
| #1 | 02:45:15Z | bridge add + port add + `:delay 5s` + print detail | rc=0 |
| #2 | 02:45:36Z | bridge set `mlag-peer-port=ether3` + `:delay 1s` + print detail | rc=0 |
| #3 | 02:47:29Z | set `mlag-peer-port=none` + port remove + bridge remove + prints | rc=0 |
| #4 | 02:47:47Z | `/export` | rc=0 |
| #5 | 02:48:05Z | `/system resource print; /system routerboard print` | rc=0 |

`LOGIN_COUNT_TOTAL=5`，无一次认证失败。

---

## 4. 结果

### 4.1 BEFORE：桥已建、`mlag-peer-port=none`

`/interface bridge print detail`（02:45:15Z，`run2_L1_create.txt`）：`0 R name="br-igmp" … protocol-mode=none … mlag-peer-port=none`；`/interface bridge port print detail`：`interface=ether3 bridge=br-igmp hw=yes`；`/interface print detail where name=ether3`：`0 RS name="ether3" … status="--LERU-BO----S-p---------" ifname="eth1" ifindex=9 flags=" UP BROADCAST RUNNING MULTICAST LOWER_UP (0x11043)" last-link-up=2026-11-18 12:13:36 link-downs=0`。

guest：bridge2 在桥创建时启动（preflight `B2PID_PRE=` 空 → 测试前未运行；桥创建后 PID 2935）。

NLS_BEFORE（02:45:21Z，kprobe 快照）：

| TOTAL_NLS | G3 | G26 | G34_DEC | G34_HEX | B2_NLS | B2_NLSX |
|---|---|---|---|---|---|---|
| 2 | 0 | 0 | **0** | **0** | 2 | 2 |

2 次命中原样为 bridge2 的 `opt=0xa val=1`（CAP_ACK）与 `opt=0xb val=1`（EXT_ACK）——证明探针确实捕获 bridge2 的 `netlink_setsockopt`；此时无组 34 订阅（复现 12-10 `G34_HITS=0` 基线）。

### 4.2 AFTER：`mlag-peer-port=ether3`

L2 登录 rc=0；`print detail` 显示 `mlag-peer-port=ether3`，桥仍 `R`-running。

+2 s 快照（02:45:37Z）即在 trace 中看到组 26（MDB，创建块内 `FUN_00030fec`）与**组 34** 的 ADD_MEMBERSHIP；原始行见 §0。计数演进：

| 采样（相对 SET） | 时刻（UTC） | TOTAL_NLS | TOTAL_NLSR | G3 | G26 | **G34_DEC** | **G34_HEX** | B2_NLS | B2_NLSX |
|---|---|---|---|---|---|---|---|---|---|
| BEFORE | 02:45:21Z | 2 | 2 | 0 | 0 | **0** | **0** | 2 | 2 |
| +2 s | 02:45:37Z | 9 | 9 | 0 | 1 | **1** | **1** | 4 | 4 |
| +10 s | 02:45:46Z | 10 | 10 | 0 | 1 | **2** | **2** | 5 | 5 |
| +30 s | 02:46:06Z | 14 | 14 | 0 | 1 | **6** | **6** | 9 | 9 |
| +60 s | 02:46:36Z | 20 | 20 | 0 | 1 | **12** | **12** | 15 | 15 |

全部组 34 行均为 comm=`bridge2`（PID 2935），CPU 001/002/003 均有分布；每条 ADD 的返回探针均为 `ret=0x0`。

### 4.3 持续性（~5 s 心跳重加）

+60 s 快照中的 12 条组 34 ADD 时间戳（kernel monotonic）：

```
39460.298594, 39465.463399, 39470.623380, 39475.773380, 39480.913399, 39486.023411,
39491.203404, 39496.323429, 39501.453426, 39506.633398, 39511.803406, 39516.983417
```

间隔 5.11–5.18 s，与 `mlag-heartbeat=5s` 及状态刷新节奏一致。REA 指出：无 MLAG 对端时状态 3 约 500 ms 后停止，但**组 34 无 DROP_MEMBERSHIP 路径**；本波进一步实测到心跳/刷新路径周期性重新进入创建块并再次 ADD（约每 5 s 一次，幂等、ret=0），成员关系持续保持。无对端场景下订阅不丢失。

### 4.4 OpenWrt 次级证据（支持性，非主判据）

- `OWRT_CHECK_RC=0`；join `HOST_JOIN_SENT 02:46:49Z`，leave `HOST_LEAVE_SENT 02:47:06Z`；`SERIAL_RC=0`。
- kprobe 计数：`MRCV` 32（join 前）→ 40（join +2 s）→ 50（leave +8 s）；`IGMPN` 0 → 2 → 4；`IGMPA` 全程 **0**。
- 内核 MDB（guest `bridge mdb show`；ROS 桥 `br-igmp` 的 Linux netdev 名为 `br0`，`ether3`=`eth1`）：
  - BEFORE：仅 `br0` 上的 `ff02::` 本地组；
  - JOIN 窗口：`dev br0 port eth1 grp 239.254.0.99 temp`；
  - LEAVE 后：`239.254.0.99` 消失，仅剩 `ff02::`。
- `IGMPA=0` 与 REA 一致：组 34 消费侧只接受 attrs 中端口 type=`0x28`（MLAG bond）的注入，普通 `ether3` 不会触发 0x73 注入；即使组 34 已订阅，本拓扑也不会产生 `br_igmp_add`。

---

## 5. Q-USER-1 / 契约修正

1. 契约 §4.1 “官方 bridge2 消费组 34”应修正为：**组 34 由 MLAG peer-port 引擎在创建块订阅；普通软件桥（即使 `igmp-snooping=yes`）不订阅**。
2. 精确复跑配方：建桥 + 同桥运行中物理端口 → `/interface bridge set [find name=br-igmp] mlag-peer-port=ether3` → kprobe 期望 `opt=0x1 val=0x22`（或 `val=34`）。
3. 门禁要点（全部实测满足）：桥 enabled/R-running；peer port 同桥、R-running、非 MLAG bond；`mlag-peer-port` 已生效。
4. 完整 0x50073 注入链需第二个 MLAG 节点：IGMP 帧须从 MLAG bond（type `0x28`）进入，且对端 hello 使 `helper+0xe4=2`（或在 500 ms 窗口内 join）；本环境不具备 → NOT-EXERCISED。

---

## 6. 清理与终态

| 门 | 结果 | 证据 |
|---|---|---|
| 桥/端口/MLAG 设置 | L3 单次登录 rc=0；`set mlag-peer-port=none` + port remove + bridge remove；打印输出为空（无桥/端口/MDB） | `run2_L3_cleanup.txt`（仅空行） |
| netdev 残留 | 无 `br*`（内核桥 netdev 已随配置删除） | POST_CLEANUP（+3 s） |
| bridge2 daemon | +3 s 时 PID 2935 仍存在（退出中）；run 1 同现象，02:41 复核已退出；run 2 配置/netdev 无残留 | POST_CLEANUP + `post_run1_state_check.txt` |
| kprobe/tracefs | `KPROBE_EVENTS_BYTES=0`、`EN_AFTER` 空、`UMOUNT_RC=0`、`TRACEFS_MOUNTS_AFTER=0` | CLEANUP 段 |
| 配置体 | **export body diff 0**（仅 RouterOS 头行时间戳不同；`run2_export_diff.txt` 0 字节） | L4 + diff |
| write-sect | baseline `write-sect-since-reboot: 0` / `write-sect-total: 0`；final **0/0** | `baseline_resource.txt`、`run2_final_state.txt` |
| LXD | `CFG_HASH_AFTER=2dc7897d…`（与 12-10 基线一致） | CLEANUP 段 |
| 管理面 | ping 3/3、SSH rc=0、5 次登录全成功 | 运行日志 |
| 板卡状态 | 保持 RUNNING Boot #82；无 reboot、无电源操作、无 flash 写入、无 saveenv | 全波 |
| 单飞锁 | 全程由 session holder 持有；run 2 结束释放并确认退出；当前 lock FREE | `LOCK_HELD_BY_SESSION_HOLDER` + 锁复核 |

---

## 7. 方法学事件与观测限制（R-10）

1. **run 1 无效记录**：02:37:15Z 起约 16 次快速 SSH 登录触发 RouterOS 临时登录限流（`Permission denied`），`mlag-peer-port` SET 未执行；该 run 不作为判定证据（配置已复原、export diff 0）。日志 `evidence/run_b4_quser1_run1_invalid_20261211T023715Z.log` 保留。
2. **`/proc/net/netlink` Groups 限制**：本内核 `netlink_native_seq_show()` 只打印 `(u32)nlk->groups[0]`（低 32 位），组 34（bit 34，位于 `groups[1]`）在 Groups 列不可见；REA 建议的位图核对在本内核不可用。**kprobe + 返回探针 ret=0 为首选/权威判据**。
3. 组 3（NEIGH）的一次性启动订阅在本窗口未见（与 12-10 的时序/一次性门禁一致），不影响本判定；组 26 在创建块内与组 34 同批观测到（`val=26` 先于 `val=34`）。
4. 500 ms 状态 3 停止未直接计时；实测为约 5 s 周期重订阅。
5. bridge2 在 run 2 结束后的最终退出未再次复核（避免干扰后续 Boot #83 波次）；run 1 已复核退出（02:41 dbgsh `B2=` 空），且 run 2 无 netdev/配置残留。
6. 完整 0x50073 注入未测（环境限制，见 §5）。

---

## 8. 证据索引（sha256 见同目录 `SHA256SUMS`）

| 文件 | 说明 |
|---|---|
| `evidence/run_b4_quser1_lowrate_20261211T024502Z.log` | run 2 完整 transcript（5 次登录 + 全部 dbgsh 快照） |
| `evidence/run_b4_quser1_run1_invalid_20261211T023715Z.log` | run 1 负样本（SSH 限流事件；配置已复原） |
| `evidence/kprobe_setup_sanity_run2.txt` | tracefs 挂载、`EN_SANITY=1`/`SANITY_HITS=1`、正式探针注册与使能 |
| `evidence/kprobe_nls_snapshots_run2.txt` | BEFORE/AFTER_2S/10S/30S/60S 的 NLS 计数与原始 trace 行 |
| `evidence/kprobe_val34_lines.txt` | 全部 `val=34`/`val=0x22` 原始行（含重复快照展开） |
| `evidence/igmp_secondary_run2.txt` | IGC/MDBK 快照（join/leave 窗口） |
| `evidence/openwrt_cycle_run2.log` | OpenWrt 串口 IGMP join/leave transcript |
| `evidence/cleanup_gates_run2.txt` | L3 清理、kprobe/tracefs 清理、export diff、write-sect、ping |
| `evidence/run2_L1_create.txt` / `run2_L2_set.txt` / `run2_L3_cleanup.txt` | 三次 CLI 登录原始输出 |
| `evidence/run2_final_export.rsc` / `run2_final_state.txt` / `run2_export_diff.txt` | 最终 export、resource/routerboard、body diff |
| `evidence/baseline_*.txt` / `baseline_export.rsc` | 测试前基线（run 1 捕获；配置等价） |
| `evidence/final_*.txt` / `final_export.rsc` / `export_diff.txt` | run 1 清理后终检（与 run 2 互为佐证） |
| `evidence/post_run1_state_check.txt` | run 1 后独立单登录状态（identity/resource/bridge/routerboard） |
| `work/run_b4_quser1_lowrate.sh` | run 2 脚本（sha256 `dda8ec5dd194697d7f2aca8424a8b7f7096e954793ad667f930eaf5076ad1e9d`） |

---

## 9. 合规声明

- 仅 RAM 运行时操作；未 reboot、未做电源操作、未写 flash（write-sect 0/0）、未 saveenv。
- 官方二进制零改动；测试对象为官方 RouterOS 7.26beta7 用户态与 #151 内核模块行为。
- tracefs/kprobe 仅作诊断，结束后清除并恢复未挂载状态；单飞锁全程持有并释放。
- 本波未 git commit。
