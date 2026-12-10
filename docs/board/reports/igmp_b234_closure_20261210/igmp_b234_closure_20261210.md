# IGMP 0x73 B2–B4 真机闭环报告 — OpenWrt 同 L2 源 / 2.5G ether3 / Boot #81

- 日期：2026-12-10（CST）；执行窗口约 14:33–15:32 UTC
- 角色：IGMP B2–B4 闭环子 agent；设备 XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60 `#150 SMP Thu Dec 10 18:27:02 CST 2026`
- 板卡：**RUNNING Boot #81**，FIT `xg-md-boot81-skbfix.itb` sha256 `7ba1fb1d1d3d06a90d852dcdaf782747ccc9221d21a2b4c663a21f5298c08a65`（124,903,655 B），启动 64 模块；本波全程 RAM-only，**未重启、未触碰板账**（runtime-only）
- 规则：R-01（REA-first / 官方二进制为准）、R-05（PON R1–R10）、R-06（单飞锁）、R-07、R-09（不推送）、R-10、S-1/S-5/S-6/S-10；交付语言中文（S-2）
- 输入：`openwrt_igmp_prep_20261210.md`（sha256 `db770f9d…`）、`igmp_impl_20261210.md`（`924e394a…`）、`igmp_board_20261210.md`（`5e9a3656…`）；OpenWrt 串口驱动按 prep §1.2/§5 的 xgser LXD unix-char 规程执行

---

## 0. 判定摘要

| 门 | 判定 | 一句话证据 |
|---|---|---|
| **B2** IGMP 在桥端口被处理 | **PASS** | 开启 kprobe 事件后，OpenWrt join/leave 的 IGMP 报文在物理端口 ether3 上触发 `br_multicast_rcv` 2→4、`br_igmp_notify` 2→4（NAPI `en7581_qdm` 上下文，bridge2 符号）；in-run kprobe 自检 `p:ksan vfs_read` HITS=1、`events/kprobes/enable=1` |
| **B3** MDB | **PASS** | join 窗口 `/interface bridge mdb` 出现 `group=239.254.0.99 on-interface=ether3`；leave 后（+13 s 采样）条目消失；ROS 桥 `igmp-snooping=yes`、`protocol-mode=none` |
| **B4** 官方用户态注入 hop | **PARTIAL**（内核发射侧 PASS / 用户态注入侧 NOT-EXERCISED） | 官方 `/nova/bin/bridge2` 运行中，但 `br_igmp_add` 入口/返值探针全程 0；`netlink_setsockopt` 直接观测到守护进程只 `ADD_MEMBERSHIP` 组 **3（NEIGH）** 与 **26（MDB）**，**从未订阅组 34**（4 种拓扑均如此）；REA 0x33194@0x3343c `mov r1,#0x22` 路径存在但未被执行 |
| 源子网敏感性 | **无要求（实测）** | OpenWrt 报告源 `192.168.50.50`（不在 ether3 子网）被内核 snooping 接受：MDB 建立、0x73 发射；§5.4 临时地址变体未使用 |
| 清理 | **PASS** | `/export` 配置体 diff 0（仅 RouterOS 生成的时间戳头行不同）、write-sect 0/0、桥/端口/vxlan/地址残留清零、LXD 配置哈希复原 `2dc7897d…`、锁释放、管理面 ping 3/3、dmesg crash 0 |
| 方法学修正 | **记录在案** | 本波前 4 次运行未启用 kprobe 事件（`events/kprobes/enable`），其零计数无效；权威 B2/B3 证据来自修正后的 `run_plain2`（15:19–15:21 UTC） |

**总判**：B2、B3 在物理 2.5G 端口闭环 PASS；B4 内核 0x73 发射侧 PASS，但官方用户态注入 hop 在本板/本拓扑未被执行（官方守护进程不订阅组 34），**Q-USER-1 保持 OPEN**。这是关于官方用户态路径的诚实负结果，不是内核模块缺陷；内核侧注入受理仍以 QEMU 10/10 为证。

---

## 1. 环境与端口识别

### 1.1 运行态

| 项 | 值 | 证据 |
|---|---|---|
| 板卡/启动 | Boot #81，FIT `xg-md-boot81-skbfix.itb` `7ba1fb1d…` / 124,903,655 B | 板账 Boot #81 段（本波未改） |
| 内核 | Linux 6.18.60 `#150`；64 模块（boot 基线） | dbgsh `uname -r` / `/proc/modules` |
| bridge2.ko（板上） | `eeddd25c859276c392d7fc66849ae6e4bf91b272e3111418ef0c6d12f4b65f6f` | 本波 preflight `sha256sum /ros/lib/modules/6.18.60/net/bridge/bridge2.ko` |
| 官方 `/nova/bin/bridge2` | `38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0`（未改动） | preflight/run 记录 |
| br_igmp 符号 | `br_igmp_notify t`、`br_igmp_add t`、`br_igmp_rtnl_init t`（bridge2） | preflight `/proc/kallsyms` |
| OpenWrt | Chaos Calmer 15.05.1，kernel 4.4.60 armv7l；console `root@OpenWrt:/#`，`/dev/ttyUSB2` 115200 8N1 | prep + 本波串口 transcript |

> 说明：板上运行模块 `eeddd25c…` 是 #150 集成构建（与 Boot #70 的 `de5f646f…` 同源补丁、不同构建戳），IGMP 符号与行为在本波重新实测，不使用 #70 的旧二进制哈希作行为前提。

### 1.2 板侧端口判定（任务 1）

- **ROS 接口名 = `ether3`**；`ifname=eth1`；MAC `02:DD:57:D4:B6:F8`；DTS `en7581-xg-040g-md-fp.dts` GDM4：2.5G 前面板 lan1 via EN8811H（“GDM4: 2.5G front panel lan1 via EN8811H (eth1 in en7581_dp)”）。
- 对端 = OpenWrt eth4（MAC `A8:80:38:39:54:36`）：
  - `/ipv6 neighbor print detail`：`address=fe80::aa80:38ff:fe39:5436 interface=ether3 mac-address=A8:80:38:39:54:36`（stale）——直接的同 L2 证据；
  - 桥创建后 `/interface bridge host print detail` 同时出现 `mac-address=A8:80:38:39:54:36 interface=ether3 bridge=br-igmp`。
- 管理口 **lan4**（`eth4`，MAC `…B6:A4`）未入桥、未做任何测试；`/ip neighbor` 显示实验室 MikroTik 在 lan4。本波板侧 CLI 走既有管理 IP `192.168.50.136`。
- **未使用**：lan4 入桥、/dev/ttyUSB0（继电器）、/dev/ttyUSB1（板 console）、AX3 QEMU（两个 qemu 进程均未接触）。

---

## 2. 方法学修正（必须先读）

本波早期 4 次运行（`run_plain` 14:48、`run_diag` 14:56、`run_diag2` 15:02、`run_vxlan` 15:10）在 tracefs 中注册了 kprobe 事件但**未启用事件**，因此 `br_multicast_rcv/br_igmp_notify/br_igmp_add` 等计数全为 0。该零计数**不能**用于判定“内核未处理/硬件旁路”。

修正与验证：

1. QEMU 侧 `igmp_probe_run.log` 的正确做法是 `echo 1 > /sys/kernel/debug/tracing/events/kprobes/enable`（组使能）；
2. 板侧自检：`p:ksan vfs_read` + `events/kprobes/enable=1` + `cat /proc/version` → `HITS=1`（`SANITY_HITS=1`），证明板卡 #150 的 kprobe 机制正常；
3. `run_plain2`/`run_b4diag`/`run_b4warm` 均在每个 run 内重复该自检，`EN_KPROBES=1`、`EN=1` 后才开始 IGMP 窗口。

**权威证据 = `logs/run_plain2_20261210T151952Z.log`（sha256 `30faac35…`）。** 早期零计数运行仅作为方法学负样本保留（R-10）。

---

## 3. B2 — 物理端口上的 IGMP 处理（PASS）

运行：`run_plain2.sh`，15:19–15:21 UTC；桥：`/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none` + `/interface bridge port add bridge=br-igmp interface=ether3`（默认 `hw=yes`）。

| 采样 | 时刻 | BFR/BFI/BUP（br_handle_frame / finish / fdb_update） | M（br_multicast_rcv） | N（br_igmp_notify） | A / R（br_igmp_add） |
|---|---|---|---|---|---|
| BASE（join 前） | 15:20:13 | 0/0/0 | 0 | 0 | 0/0 |
| C1A（join +5 s） | 15:20:24 | 6/6/6 | **2** | **2** | 0/0 |
| C1B（join +11 s） | 15:20:31 | 8/8/8 | 2 | 2 | 0/0 |
| C1P1（leave +6 s） | 15:20:48 | 16/16/16 | **4** | **4** | 0/0 |
| C1P2（leave +13 s） | 15:20:55 | 18/18/18 | 4 | 4 | 0/0 |

Trace 关键行（原文摘录，NAPI `en7581_qdm` 上下文，`[bridge2]` 符号）：

```
napi/en7581_qdm-698 2132.005637: mrcv: (br_multicast_rcv+0x0/0x1840 [bridge2])
napi/en7581_qdm-698 2132.005682: igmpn: (br_igmp_notify+0x0/0x220 [bridge2])
napi/en7581_qdm-698 2132.995690: mrcv: (br_multicast_rcv+0x0/0x1840 [bridge2])
napi/en7581_qdm-698 2132.995702: igmpn: (br_igmp_notify+0x0/0x220 [bridge2])
napi/en7581_qdm-698 2154.255892: mrcv: (br_multicast_rcv+0x0/0x1840 [bridge2])
napi/en7581_qdm-698 2154.255907: igmpn: (br_igmp_notify+0x0/0x220 [bridge2])
napi/en7581_qdm-698 2155.235950: mrcv: (br_multicast_rcv+0x0/0x1840 [bridge2])
napi/en7581_qdm-698 2155.235962: igmpn: (br_igmp_notify+0x0/0x220 [bridge2])
```

- join（15:20:19 UTC，OpenWrt `/proc/net/igmp` 出现 `6300FEEF`、Users=1、V3）→ 2 个 IGMP 报文被 snoop，2 次 0x73 发射；leave（15:20:42）→ 再 2 个报文、2 次发射。计数与 OpenWrt 侧 join/leave 一一对应。
- 组 34/0x73 线格式的嵌套布局证据沿用 QEMU 19/19（`igmp_matrix_final.log`，`ff820635…`）：board 侧以 `br_igmp_notify` 发射函数计数 + 官方 daemon 消费侧（B4）为判据。
- **诚实细节（1）**：`/proc/net/dev` 的 `eth1` RX 计数在 join 窗口保持 0（采样 D1A/D1B/plain2 均如此），尽管 NAPI trace 证明 `br_handle_frame→br_multicast_rcv` 在 `en7581_qdm` 上执行。说明该平台交换机 trap/QDMA 投递路径不更新 `eth1` 的 netdev rx 统计（或计在别的 CPU 队列）；**netdev 计数不能作为本平台的反证**，trace 才是权威。
- **诚实细节（2）**：早期“硬件旁路”推断（基于未启用 kprobe 的零计数）已被本修正推翻；物理端口的内核桥路径实际工作。

---

## 4. B3 — MDB（PASS）

- join 窗口（15:20:24 UTC）`/interface bridge mdb print detail`：

```
0 D group=239.254.0.99 interface="" bridge=br-igmp on-interface=ether3
```

- leave 后（15:20:55 UTC，leave 于 15:20:42）同一命令仅剩 ff02:: IPv6 本地条目，239.254.0.99 已老化消失。
- 桥属性：`igmp-snooping=yes`、`protocol-mode=none`、`multicast-router=temporary-query`、`igmp-version=2`、`vlan-filtering=no`；`/interface bridge port` 显示 `interface=ether3 bridge=br-igmp hw=yes`。
- RouterOS CLI 未暴露独立的 IGMP snooping 计数器字段（`/interface bridge print detail` 为配置项；内核 mcast 统计未映射到 CLI）；本波以 kprobe 计数（§3）+ MDB 作为计数器/表项证据，符合 §8 方法（“kprobe/observation counters + MDB”）。
- 内核 rx 与 ROS MDB 一致（on-interface=ether3），无“仅用户态对象、内核无表项”的分裂。

---

## 5. B4 — 官方用户态注入 hop（PARTIAL，Q-USER-1 OPEN）

### 5.1 内核发射侧（PASS）

同 §3：`br_igmp_notify` 在 join/leave 各 +2（N=2→4），0x73 发射路径在板上工作。

### 5.2 官方用户态注入侧（NOT-EXERCISED）

| 运行 | 拓扑 | 官方 daemon | `br_igmp_add` 入口/返值 | `ADD_MEMBERSHIP` 组 | 组 34 订阅 |
|---|---|---|---|---|---|
| `run_plain2` | br-igmp(ether3) | 运行 | **0 / 0** | 未捕获（未布该探针） | — |
| `run_b4diag` | br-igmp(ether3) | PID 3848 | **0 / 0** | **3（NEIGH）、26（MDB）** | **无（G34=0）** |
| `run_b4sub` | br-igmp(lan3) → +ether3 | PID 3971 | 0 | 仅 CAP_ACK/EXT_ACK | **无（G34=0）** |
| `run_b4warm` | br-warm(lan2) 预热 → br-igmp(ether3) | PID 4037 | **0 / 0** | 26（MDB） | **无（G34=0）** |

- `netlink_setsockopt` kprobe 直接抓取官方 daemon 的调用（原文）：
  ```
  bridge2-3848 ... nls: opt=0xa val=1     (NETLINK_CAP_ACK)
  bridge2-3848 ... nls: opt=0xb val=1     (NETLINK_EXT_ACK)
  bridge2-3848 ... nls: opt=0x1 val=3     (NETLINK_ADD_MEMBERSHIP, RTNLGRP_NEIGH)
  bridge2-3848 ... nls: opt=0x1 val=26    (NETLINK_ADD_MEMBERSHIP, RTNLGRP_MDB)
  ```
  所有 `nlsr` 返回 0；**没有 `val=0x22`（34）**。join/leave 期间 G34_HITS 始终 0，A/R 始终 0。
- REA 核对：官方 `/nova/bin/bridge2` 0x33194 在 0x3343c 确有 `mov r1, #0x22`（34）→ `bl 0x29564`（NETLINK_ADD_MEMBERSHIP 包装），即契约 §4.1 的组 34 订阅代码路径存在；但运行态在 4 种拓扑（物理 GDM 口、交换口 lan3、混合、warm daemon）均未执行到该路径。
- 因此：**官方 7.26beta7 用户态在本板/本拓扑不消费内核组 34 的 0x73 通知**；它使用标准 RTNLGRP_MDB(26) 接收 MDB 变化。契约 §0.1/§4.1 对“官方用户态消费组 34”的推断与运行态不符（R-10：以运行证据为准；契约 R9 的 `entry+0x1b`/控制对象触发条件仍未解决）。
- 结论：B4 的“官方用户态注入 hop”**没有被执行**，不是 `br_igmp_add` 拒绝、也不是内核模块缺陷；Q-USER-1 保持 OPEN。内核侧注入受理仍以 QEMU 10/10（Q-INJ-1..7、VLAN 等）与官方 ABI 逐字段对照为证。
- 诚实负结果：`br_igmp_add` 入口/返值探针（含 `r:igmpar ... ret=$retval`）在 B4 运行中均为 0；无 `tx nl:`/`[ERR] inject igmp` 可读（官方 daemon stdout/stderr 指向 `/ros/dev/null`，见 `/proc/PID/fd`），因此不能以“无报错”证明注入成功；本报告不以该标准判 PASS。

### 5.3 建议的后续（不阻塞本报告结论）

1. 对 `/nova/bin/net` 的端口对象创建路径做 REA，确认 `entry+0x1b`（端口 snooping 开关）与 0x33194 控制对象初始化的触发条件；
2. 若需板上闭环用户态 hop，优先在含 switch 端口/VLAN 的官方对象模型下复跑，或由 REA 证据给出确切的 0x73 消费触发条件后再上板；
3. QEMU 侧对官方 daemon 的 hop 复现仍受“无 ROS 管理桥对象”限制（Q-USER-1 原记录不变）。

---

## 6. 源子网敏感性判定（任务 4）

- 实测：plain 系列使用 OpenWrt eth4 的默认源选择 `192.168.50.50`（OpenWrt br-lan 地址；ether3 口无 192.168.50.0/24 地址），`ip route get` 为 `multicast 239.254.0.99 dev eth4 src 192.168.50.50`。
- 结果：内核 snooping **接受**该报告——`br_multicast_rcv`/`br_igmp_notify` 命中、MDB 建立；无需 §5.4 的 192.168.99.2 临时地址变体（该变体在 VXLAN 诊断中使用过，属另一实验，非本判定所需）。
- 代码依据（内核源码，非二进制分析）：`net/ipv4/igmp.c` 的 `ip_mc_check_iphdr()`/`ip_mc_check_igmp()` 只校验版本/IHL/校验和/协议/IGMP 类型与长度，**不校验 IPv4 源地址**；桥的组加入使用以太源 MAC（`src = eth_hdr(skb)->h_source`）与 IGMP 组/源列表。因此源 IP 是否在端口子网不参与 snooping 接受判定（IGMPv3 源特定记录除外，本用例为任意源加入）。
- **判定：板侧 snooping 对报告源 IP 的子网归属无要求；`192.168.50.50` 离网段源被正常接受。** 与代码语义一致，非猜测。

---

## 7. 清理与终态证明

| 项 | 结果 | 证据 |
|---|---|---|
| `/export` 配置体 diff | **0**（仅 RouterOS 生成的 `# 2026-11-18 HH:MM:SS by RouterOS 7.26beta7` 头行不同；26 行 / 758 B 体逐字节一致） | `final/export_before_plain.rsc`（`09756c60…`）vs `final/export_final.rsc`（`66f8222e…`）；`final/export_diff_plain2.txt` 为空（sha256 e3b0c442…） |
| write-sect | **0 / 0** | 终检 `/system resource print`：`write-sect-since-reboot: 0`、`write-sect-total: 0` |
| 桥/端口 | 已删除；无 `br*` netdev；`/interface bridge print` 空 | 各 run cleanup + 终检 dbgsh/CLI |
| VXLAN/vteps/地址 | `vx1`/`vteps`/`br-igmp-vx` 已删除；**VXLAN 试跑遗留的孤儿 `192.168.99.1/24`（interface *D INVALID）已发现并删除**；终检 `/ip address print` 仅剩实验室 `10.0.2.15/24` | `run_vxlan` 日志 + 后续 clean1 会话 + 终检 |
| tracefs/kprobe | 已 umount；无 kprobe_events；`TRACEFS_MOUNTS=0` | 终检 dbgsh |
| 官方 daemon | `/nova/bin/bridge2` 在桥删除后退出；终检 `ps` 仅 `/nova/bin/net` | 终检 dbgsh |
| 串口/LXD | `owrt-serial` 已移除；容器配置哈希复原 `2dc7897d0a2ce0b66d69ddaf365fffe97419993630d08bb11f19662e61ab91f4`；`/dev/ttyUSB2` 无持有者；ttyUSB0/1 未触碰 | `lxc config show` 哈希、`lxc config device list`、`fuser` |
| 单飞锁 | 每次运行全程持有、结束释放；首次获取前等待 13 次（`wait_and_run_plain.sh`），未与其他波次并发持板 | 锁日志/run 头 |
| 管理面 | ping 3/3、SSH CLI 存活、dmesg crash 0 | 终检 |
| 运行时模块 | 模块数 64→68：`/export` 触发官方 traffic_gen 加载（Boot #81 已有 skb_bin S-1 修复，无 65920 升级/无 slab 泄漏迹象），VXLAN 诊断加载 vxlan2 等；均为 RAM 运行时状态，无配置/flash 写入 | `/proc/modules`、`/system resource print`（free-memory 172.8 MiB） |

**清理结论：无双飞/无配置残留/无 flash 写入；export 体 diff 0、write-sect 0/0。** 已如实记录并清理 VXLAN 试跑产生的一个孤儿地址。

---

## 8. 合规声明

- **RAM-only**：全程 TFTP/FIT 既有 Boot #81 运行态，未 saveenv、未写 NAND/UBI/flash、未装包、未改 U-Boot env；write-sect 0/0。
- **官方二进制零改动**：`/nova/bin/bridge2` `38870f2c…` 未改；`net/loader/mproxy/libumsg` 未触碰；板上 `bridge2.ko` 为本项目模块 `eeddd25c…`（测试前后哈希相同）；无 LD_PRELOAD/注入改写。
- **lan4 保护**：未把 lan4 入桥、未做破坏性测试；管理仅沿用既有 SSH CLI。
- **界面纪律**：PON R5——板上 Linux 侧只读观测（/proc、/sys、dmesg、ps、tracefs 动态探针）；未用 `ip/bridge/tc/ethtool -s` 配置；OpenWrt 侧按 prep §5 的已验证序列驱动（其自身配置随后全部还原）。
- **凭据（PON R10）**：仅 `~/.ros_env` 保存；`roscli.sh` 在进程内 source 并派生 `SSHPASS`，密码不进 argv、不回显、不落盘；证据目录**无** `.ros_env` 副本（ENV_FILE_COPIES=0）、无 `ROS_PASSWORD=`/`SSHPASS=`/`sshpass -p` 赋值引用（结构性扫描 0 命中）。`cred_scan.py` 的原始字节 needle 因存储口令为极短字符串而与正常文本子串冲突，产生假阳性，**不作为泄漏判定**；以结构性扫描为准。
- **未触碰**：AX3 QEMU（两个 qemu 进程均未使用）、/dev/ttyUSB0（继电器）、/dev/ttyUSB1（板 console）。

---

## 9. 遗留 / 诚实清单

| 项 | 状态 | 说明 |
|---|---|---|
| B4 官方用户态 hop | **PARTIAL / Q-USER-1 OPEN** | 官方 daemon 不订阅组 34（运行时直接证据）；REA 路径存在但未触发；需进一步 REA `/nova/bin/net` 端口对象与 0x33194 触发条件 |
| 契约组 34 消费假设 | **与运行态不符** | 契约 §4.1 称官方 0x33194 订阅组 34；板上 4 拓扑实测 daemon 只订阅 3/26。按 R-10 以运行证据为准，契约待修订 |
| eth1 netdev RX 计数 | 观测异常 | 内核桥路径已由 trace 证明；`/proc/net/dev` eth1 RX 仍 0（switch trap 投递不计入该统计），后续计数应使用 trace/交换机计数器 |
| VXLAN 软件端口替代方案 | 未采用/未闭环 | 任务要求物理 2.5G 源；VXLAN 试跑仅作诊断（underlay ping OK，内层未验证，已清理），不作为 B2/B4 证据 |
| 早期未启用 kprobe 事件的运行 | 负样本保留 | 零计数无效；已由 run_plain2/自检纠正；不用于验收 |
| 官方 daemon 无 stderr | 观测限制 | stdout/stderr → `/ros/dev/null`；无 `[ERR] inject igmp` 可读，故不以“无报错”作 PASS 依据 |

---

## 10. 证据索引（sha256 见同目录 SHA256SUMS）

| 对象 | 路径 | sha256（前缀） |
|---|---|---|
| B2/B3 权威 run | `logs/run_plain2_20261210T151952Z.log` | `30faac35…` |
| OpenWrt join/leave transcript | `serial/plain2_cycle.log` | `014b22bf…` |
| B4 订阅诊断（ether3） | `logs/run_b4diag_20261210T152500Z.log` | `07038348…` |
| B4 交换口诊断 | `logs/run_b4sub_20261210T152825Z.log` | `2bd3ea84…` |
| B4 warm-daemon 诊断 | `logs/run_b4warm_20261210T153104Z.log` | `3f5d8cd9…` |
| export 基线/终态 | `final/export_before_plain.rsc` / `final/export_final.rsc` | `09756c60…` / `66f8222e…` |
| export 体 diff | `final/export_diff_plain2.txt`（空） | `e3b0c442…` |
| 端口/预检 | `preflight/preflight.txt` / `preflight2.txt` | `c25a3006…` / `1a816e8d…` |
| 权威 run 脚本 | `run_plain2.sh` | `50776047…` |
| B4 诊断脚本 | `run_b4diag.sh` / `run_b4sub.sh` / `run_b4warm.sh` | `b7a64167…` / `25c0c3f7…` / `fe00542e…` |
| 脚本/日志全量 | 本目录 `SHA256SUMS` | — |
| QEMU 0x73 线格式（引用） | `igmp_impl_20261210_work/qemu/igmp_matrix_final.log` | `ff820635…` |
| 契约（引用） | `igmp_abi_contract_20261210.md` | `f611c2fc…` |
| REA 0x33194 指令（组34订阅路径） | `igmp_abi_contract_20261210_work/rea_logs/instr_0x33194.json`（0x3343c `mov r1,#0x22`） | 见契约目录 SHA256SUMS |

---

*本报告由 IGMP B2–B4 闭环子 agent 撰写；板账未改（无 boot）；所有判定可溯源到上表证据。*
