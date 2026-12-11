# BOARD_BOOT_LEDGER — WP12a / F-1(D0) 板上闭环战役

板卡：Nokia XG-040G-MD（Airoha EN7581），管理口 lan4=192.168.50.136/24。
单飞：`$R/work/cli_test_726/.lock` 空闲（flock -n 通过），console/relay 无他人占用。
起点基线：板卡运行 WP11d（RouterOS 7.26beta7 / 内核 6.18.60 #133），管理面正常。

预算：本战役用户批准 12–18 次 boot。本次任务开始时账面 0 次。

| # | UTC 时间 | 目的 | 镜像 / bootargs | 结果 | 串口日志 | write-sect | 预算 |
|---|---|---|---|---|---|---|---|
| 1 | 2026-11-30 07:05:37 → 07:11:54 | WP12a 冒烟 + F-1(D0) 闭环 | wp12a.itb `4900d662…` / wp12a_bootargs `3844e316…` | **FAIL（U-Boot bootm）**：`Error: fdt overwritten`；内核未启动；无 banner/insmod/Login | `/home/free/real/wp11/wp12-boot1.log`（16,202 B，sha256 `29769d2c…`） | N/A（未进入 RouterOS） | 1/12–18 |
| 2 | 2026-11-30 07:14:37 → 07:20:10 | 回滚到已知良好 WP11d（Boot #1 失败后按预案） | wp11d.itb `0e1cf3a4…` / wp11c_bootargs `afaee99d…` | **PASS**：`Starting kernel`、内核 6.18.60 #133、24 个 imq；管理面 ping 3/3；0 Oops/BUG/panic（1 个既有 packet_hook dev_add_pack WARNING，与 WP11d 基线相同） | `/home/free/real/wp11/wp12-rollback1.log`（63,042 B，sha256 `ba98c961…`） | 未取得（CLI 凭据缺失；未做配置） | 2/12–18 |
| 3 | 2026-11-30 07:39:20 → 07:45:39 | WP12b 冒烟 + F-1 闭环 + 计数/限速首批 | wp12b.itb `9aa6a8aa…` / wp12a_bootargs `3844e316…` | **PASS**：#134 启动；18/18 模块 Live（含 cls_linear/cls_fw/sch_htb/imq）；imq0..23；F-1 内核级闭环（htb class 10002/10003=1:2/1:3，ceil=1 250 000 B/s；linear filter；4 hooks）；queue 计数双向增长；100M UDP→10M 令牌桶（通过 4 473/丢弃 37 968 pkt）；管理面 3/3；0 新 Oops/BUG/panic | `/home/free/real/wp11/wp12-boot3.log`（65 103 B，sha256 `b19c90f5…`）；副本 `board3/01_boot/` | 0 / 0 | 3/12–18 |
| 4 | 2026-11-30 14:01:23 → 14:34:15 | WP12c 冒烟 + #135 MARK rev3 + 新拓扑 + Queue Tree/Simple Queue 全矩阵 | wp12c.itb `35d00cd3…` / wp12a_bootargs `3844e316…` | **PASS**：U-Boot TFTP 因 lan2↔lan3 短接环路失败，经 GSW IAC 关断 lan2 PHY10 后 TFTP 成功（未再断电）；#135、18/18 模块、imq0..23、tc 7.3.0；ether3/lan2/lan3/lan4 全 link-ok；MARK rev=3 size=48；tree/simple 10M 双向闭环；write-sect 0/0；export 双基线 0/0；0 新 Oops/BUG/panic | `/home/free/real/wp11/wp12-boot4.log`（96,098 B，sha256 `90589a1a…`）；手动续 boot 脚本 `wp12c_uboot_boot.pl` `a0e77e42…` | 0 / 0 | 4/12–18 |
| 5 | 2026-12-01 02:19:44 → 03:10 | WP12d 合入验收：#136 + en7581_fp 端口矩阵修正 + xt_misc 23/23 + E3 passthrough + WireGuard 打包 + FIT fdt 0x8fc00000 | wp12d.itb `d7ccdb9f…` / wp12a_bootargs `3844e316…` | **PASS**：PHY10 预处置后首次 TFTP 成功（125,823,951 B）；#136、18/18 模块 Live、imq0..23、tc 7.3.0；G1–G9 全 PASS（G4 记录已知 WG genl 缺口；G8 新发现 VTU 实际编程）；write-sect 0/0；export 对 Boot#5/Boot#4/WP11d 均 0/0；0 新 Oops/BUG/panic | `/home/free/real/wp11/wp12d-boot5.log`（65,957 B，sha256 `ca38bd46…`）；证据 `board9_wp12d/` | 0 / 0 | 5（上限已解除） |
| 6 | 2026-12-01 05:34:30 → 06:52 | WP12e Boot #6：楔死恢复 + F1–F5 验收（S0–S8、VTU 后修、WireGuard genl 闭环、回归 spot） | wp12e.itb `9181f559…` / wp12a_bootargs `3844e316…` | **PASS（G1–G5/G7/G8；G6 genl 闭环 PASS + 内核数据面 PASS，路由 ping FAIL：net 黑洞路由，新开放问题）** | `/home/free/real/wp11/wp12e-boot6.log`（63,682 B，sha256 `87e5209d…`）+ live（238,822 B，`00e15f57…`）；证据 `board11_wp12e/` | 0 / 0 | 6（上限已解除） |

## Boot #2 备注（回滚）

- 板卡已在 U-Boot prompt，驱动 prompt=1，未再次断电；TFTP 121,060,971 B（0x7373e6b），bootm 成功。
- 回滚日志开头 ~40 行为 Boot #1 失败 bootm 的 U-Boot 缓冲残留，故 `fdt overwritten` 计数=1 属陈旧文本；
  回滚自身 bootm 由 `Starting kernel ...`（L229）与 #133 banner（L232）证明。
- 只读 dbgsh：version #133；imq0..imq23 共 24 设备；/proc/modules `imq 12288 1 - Live`（自持有）；
  sch_htb/en7581_fp/switch/phy_helper/packet_hook 已载；cls_linear 不在（WP11d 预期）。
- 已知 WARNING：packet_hook dev_add_pack+0x104（与 WP11d boot4 基线完全相同），非新故障。
- write-sect/export 未取得（凭据缺失）；未执行任何配置。
- 证据：`board1/rollback1/`（log+marker+transcript+result.json+dbgsh/）。
- 最终板卡状态：WP11d 运行中，管理面正常，console 空闲无遗留 reader。

## Boot #1 备注

- 驱动流程正常：prompt=0 → 断电 30 s → 上电 → prompt2=1 → setenv → TFTP
  `Bytes transferred = 123101547 (756616b)` → `bootm 0x88000000` → drain 300 s。
- 失败点：FIT 源（0x88000000 + 0x756616B = 0x8F56616B）覆盖了 fdt 目标
  0x8F400000（重叠 1,466,731 B），U-Boot 拒绝 `fdt overwritten`。
- 这是镜像布局问题，不是 #134 内核代码问题；修复建议见
  `board1/01_boot/fix_recommendation.txt`。
- **重要**：`wp11_boot.pl` 只以 TFTP 成功为判据，本次 script rc=0 是假阳性。
- 证据：`board1/00_preflight/`、`board1/01_boot/`。

## Boot #3 备注（WP12b / F-1）

- 驱动：prompt=0 → 断电 30 s → 上电 → prompt2=1 → TFTP `Bytes transferred = 123101547 (756616b)` → bootm → drain 300 s；marker `board3/01_boot/wp12-boot3.log.marker`。
- 内核 `Linux version 6.18.60 ... #134`；`imq: 24 devices imq0..imq23`；18 个 ros.insmod 模块全部 Live（portinfo 注册名 `portinfo_eth5`），无 insmod 失败。
- 串口无 `Login:`：与 WP11d 基线 `wp12-rollback1.log` 相同；管理面 TCP/22 官方 CLI 登录成功，作为等效判据。
- F-1：`/queue simple add name=tc-qos1 target=lan3 max-limit=10M/10M comment=tc-wp12b3` 一次成功且板不重启；dmesg `imq: netfilter redirect hooks registered (4)`、`htb: WP11 init version=3`、`htb: WP11 class 10000/10002/10003`（10002/10003=TC 1:2/1:3，ceil=1,250,000 B/s=10M）、`linear ... new cache`。本 compat 镜像无 `tc` 二进制（`NO_TC_BINARY`），故无 `tc -s` 文本，以 dmesg handle + queue stats 判定。
- 计数：5+5 ping 双向 queue bytes 增量 [608,280]/[2264,828]；100M UDP 无队列对照 lan3 RX +64,030,682 B/42,242 pkt（≈102M）；有队列 RX 相同 ~64MB，queue 通过 6,451,096 B/4,473 pkt、dropped 37,968 pkt（≈89%），rate 9.1M/斜率 10.0M。
- 清理：queue 与 ping 测试地址移除；peer 侧 /32 路由与静态 neigh 已删；`/export terse` 对 WP11d 基线 0 增 0 删；write-sect-since-reboot=0、write-sect-total=0；板卡保持 WP12b 运行。
- 预算：3/12–18。
- 证据：`board3/`（00_preflight…final_state）；报告 `board3/wp12_board3_report.md`。

---

## WP-E tier matrix (same Boot #3 instance, no new boot)

- 时间：2026-11-30T08:29:09Z 取得外部 flock → 2026-11-30T09:04Z 收尾；板卡保持 WP12b /
  6.18.60 `#134` 运行，uptime 1h22m46s，**未重启**；boot 预算不变（3/12–18）。
- 单飞：外部 flock 持有整波；收尾 kill holder 后 `flock -n .lock` 通过
  （`LOCK_FREE_AFTER_WAVE`），无遗留 holder 进程。
- 证据根：`board4/`；汇总 `board4/analysis.json`；校验 `board4/SHA256SUMS.board4`；
  报告 `board4/wp12_board4_report.md`（sha256 `1ffe2f88aff4aa09102d6bff9a9139f61456584fceae45319c5cab191117e208`）。
- 拓扑：peer OpenWrt eth4=`192.168.70.2/24`；板卡 lan3 临时 `192.168.70.1/24`
  （comment=`tc-wp12e-topo`，收尾删除）；双向 ping 3/3（首包瞬态负证据保留）。

### 每档（queue simple target=lan3，peer→board UDP 5 s）

| 档位 | 对照 blast | 对照 lan3 RX / 5s | 有队列通过 | 通过率 5s / OLS | 丢弃 |
|---|---|---|---|---|---|
| 1M | 100M | 64,030,054 B / 42,241 pkt / 102.45M | 654,112 B / 439 pkt | 1.047 / 0.952 Mbps | 41,884 pkt / 98.96% |
| 10M | 100M | 64,030,118 B / 42,242 pkt / 102.45M | 6,392,312 B / 4,272 pkt | 10.228 / 9.510 Mbps | 37,970 pkt / 89.89% |
| 100M | 300M | 192,226,110 B / 126,804 pkt / 307.56M | 63,726,764 B / 42,546 pkt | 101.963 / 97.169 Mbps | 84,085 pkt / 66.40% |

- HTB class/ceil：1M `40005/40006` ceil=125000；10M `70008/70009` ceil=1250000；
  100M `d000e/d000f` ceil=12500000（`shaped_*/dmesg_after_add.txt`）；
  Boot #3 F-1 `10002/10003` ceil=1250000 同 boot 仍在 dmesg。
- 采样 12 点/档；计数器更新粒度 ~1.5 s，逐步斜率 aliasing
  （1.99 / 20.13 / 200.6 Mbps），以 5 s 通过率 + OLS 为准。
- TCP@10M：peer `iperf -c 192.168.70.1 -t 5` → `connect failed: Connection refused`
  → A4 TCP = **E/pending-env**（板侧无 iperf/btest server）。
- 上行：`bandwidth-test` → `failure: resolve failed`（无 server）；traffic-generator
  需持久 packet-template/stream；as-value ping `action timed out`；普通 5000×1400B
  ping：peer RX +7,093,098 B / 50.7 s ≈ **1.12 Mbps**（lan3 tx-packet +5024）
  → A4 上行 = **E/pending-env**（低 rate 样本，未伪造高 rate）。
- A5：`reset-counters-all`：before `6,394,280/292,440` → `0/0/0` →
  5 ping 后 `1,936/828`。**PASS**。
- E5/C3 queue tree：mangle `chain=prerouting action=mark-packet
  src-address=192.168.70.2/32` + `/queue tree parent=global
  packet-mark=tc-wp12e-mark max-limit=10M`；100M blast 下 mangle
  **+42,662 pkt / +63,305,389 B**，imq hooks(4) + htb init + imq 24/24 UP，
  但 tree bytes/packets/dropped/rate **全 0** → **fw-classifier/tree 负结果**
  （mark 生效、未入队）；`allow-fast-path=yes` 但 `ipv4-fast-path-packets=0`；
  候选根因 P-03/U3 handle 键、全局头未发布、LOCAL_IN 语义。按要求未在板上迭代修复；
  首轮/次轮原始证据均保留（`tree/first_run_*`）。
- queue type/interface/monitor：`/queue type print` 10 类；
  `lan3=only-hardware-queue`；`queue-type=default-small` 被拒，
  `queue=default-small/default-small` 接受并验证；`/queue monitor once` 不支持。
- 回归：queue/tree/mangle/address 全清；`/ip address print` 与预测试逐字一致；
  `/export terse` 对 WP11d 与本次开机基线均 **0/0**；write-sect **0/0**；
  0 新 Oops/BUG/panic（唯一 Call trace 为既有 packet_hook `dev_add_pack` WARNING）；
  管理 ping 3/3；板卡保持 `#134` 运行。
- Boot #3 引用核对（供下述验收注记）：`board3/SHA256SUMS.board3` 共 57 条，
  `sha256sum -c` 全 OK；`board3/wp12_board3_report.md` sha256
  `004e15ce4fbea7444891e48809d364016bc6c25030ee61375b732c226ea08a62`；
  `07_rate_test/`、`08_cleanup_diff/` 确为空目录。

## Acceptance verification (main agent) — Boot #3

Verified PASS for serial markers/#134/F-1 dmesg/queue counters (final value in
`shaped/final_stats.txt`)/control numbers/write-sect/export diffs/ledger/57 sums/report hash.

Two citation errata: (a) the report's final-counter citation pointed at
`f1/queue_stats.txt`; the actual file is `shaped/final_stats.txt`. (b) the numbered
dirs `07_rate_test/` and `08_cleanup_diff/` are empty — that evidence lives in
`shaped/`, `control/`, `cleanup/`.


## Boot #4 备注（WP12c / #135 / 新物理拓扑 / Queue Tree + Simple Queue）

- 时间：2026-11-30 14:01:23（断电）→ 14:01:53（上电）→ 14:34:15（串口定稿）；
  之后同 boot 完成 tree/simple/回归/清理至 15:41Z。Boot 预算 **4/12–18**。
- 镜像：`/srv/tftp/xg-md/xg-md-fwdfast-p0-wp12c.itb`（125,355,859 B，
  sha256 `35d00cd3…192685cb`）；bootargs `3844e316…`；内核 `#135`。
- **U-Boot 关键事件**：新拓扑 lan2↔lan3 短接线导致 U-Boot 阶段 TFTP 的
  单播 ARP 回包丢失（`ARP Retry count exceeded`）；在 U-Boot prompt 下用
  GSW IAC（`0x1fb5f01c`）把 lan2 内部 PHY10 置 power-down（BMCR 0x1040→0x1840，
  PMSR port2 0x3b→0）后 TFTP 5.2 MiB/s 成功，随后手工 `bootm 0x88000000`。
  **未额外断电**。`wp11_boot.pl` 本次 rc=3 为假阴性（Hard Lesson #2）。
- 启动自检：`Starting kernel`、`Linux version 6.18.60 … #135`、
  `imq: 24 devices imq0..imq23`；`/proc/modules` 18/18 目标模块 Live；
  `/sbin/tc -V` = iproute2-7.3.0；write-sect 0/0；`/export terse` 对 WP11d 0/0。
- 新拓扑：ether3(lan1/2.5G)=peer 192.168.70.2；lan4=ax3lab .112；lan2↔lan3
  短接。四口 link-ok；board↔peer 3/3；peer→.112 ping 3/3 且 TCP/22 SSH banner
  成功（真实两接口 FORWARD）；peer→.113（ax3lab macvlan 端点）3/3。
- Queue Tree：`MARK rev=3 size=48`（IPT_SO_GET_ENTRIES）；
  global 上传树（imq3 7:/7:8 + fw handle 0:5）100M UDP 控制 59.9MB/5s →
  整形 6,423,140 B/4,650 pkt、丢 38,482（90.0%）、通过 **10.28 Mbps**；
  TCP tc OLS **9.931 Mbps**。parent=ether3 下载树（eth1 5:/5:6 + fw handle 0:6）：
  UDP OLS **10.008**、TCP OLS **10.001 Mbps**。reset-counters-all 清零后再生。
- Simple Queue：target=ether3 → **imq8**（htb 1:，类 1:2/1:3，linear
  fh 00020000/00030000）；10M 四方向 10.23/10.71/10.66/10.78 Mbps；
  1M 点测 1.05/1.47；100M 点测 102.03/102.50 Mbps。
  P-02：pair[0]=入口/上传（peer→ax3lab），pair[1]=出口/下载（ax3lab→peer）。
  P-16：100M UDP tc/ΣN×1498 = 0.9961（上）/0.9592（下）。
  P-17：本镜像 `total-*` 恒 0（负结果）；reset 只清当前计数。
  `TC-QUEUE-MONITOR` 不支持（`bad command name monitor`）。
- 回归：IT-FW-01 filter drop 生效/移除恢复、NAT+PING 3/3、mangle 计数增长；
  IT-BR-01/02 lan2/lan3 link-ok 且未留任何 bridge 配置。管理 ping 3/3。
- 清理：全部 `tc-wp12c` 对象删除；allow-fast-path=yes；`/export terse` 对
  Boot #4 基线与 WP11d 均 **0 增 0 删**；write-sect **0/0**；0 新
  Oops/BUG/panic；peer 路由/iptables/iperf、容器 macvlan 与 iperf、主机
  iperf 全部清理；LOCK_FREE。
- 已知限制：同 boot 内删除/重建队列会遗留旧 imq qdisc 并重新分配 mark 值，
  需用全新 mark/树名并以 tc 增量识别设备；全局 UDP OLS 在 100M 软中断下
  采样停顿，以 5 s 字节增量 10.28 Mbps 为准。
- 证据根：`board7_wp12c/`（212 文件 + 报告，`SHA256SUMS.board7` 全量校验）；
  报告 `board7_wp12c/wp12_board7_wp12c_report.md`，sha256
  `335a1fd90f1491d7897c39ef9a49ac5561de2cee9227a244473ade0dc1348070`。

## Boot #5 备注（WP12d / #136 / G1–G9 全 PASS）

- 时间线：02:16:07Z 取得外部 flock（holder PID 716349）；02:19:44Z 开始；t=1s `D0 01` 断电并保持 **31 s**（断电窗口串口 0 B）；t=32s `D0 00` 上电；t=36s 捕获 `AN758X>`；PHY10 `mw.l` 回读 `00a51840`、PMSR port2=0；t=74s `Bytes transferred = 125823951` 后 `bootm`；02:25:59Z drain 完成。一次上电完成，未再次断电。
- 镜像：`/srv/tftp/xg-md/xg-md-fwdfast-p0-wp12d.itb`（125,823,951 B，sha256 `d7ccdb9fd59b0192d9d954456e8aadf1f027643e3b6dd32ec45065a6205f5fa0`）；内核 `#136 SMP Tue Dec  1 09:33:43 CST 2026`；bootargs `3844e316…`；FIT fdt @0x8fc00000（新地址）。
- 串口：`/home/free/real/wp11/wp12d-boot5.log`，65,957 B，sha256 `ca38bd46d1ac96749371071e2261dbabb227f017206a09c7638b70696f1feaa4`；`Starting kernel` 1、#136 1、imq 24、18/18 模块、unknown symbol/panic/oops/bug 均 0。
- 上电前状态：板卡原运行 **#135 WP12c 实例**（ping 3/3、TCP 22/2222 up、write-sect 0/0、queue/bridge/wg 空、WireGuard 模块未加载）；relay `C0 01` 返回 `c1000000000100000000000000`；console 残余 0 B；未为验证重启。
- G1–G9：全 **PASS**（详见 `board9_wp12d/wp12_board9_wp12d_report.md` 与 `SUMMARY.json`）。关键数字：MARK rev3 size=48；CONNMARK 0x30，TCPMSS/DSCP/TTL/IPV4OPTSSTRIP/ROUTE/PASSTHR/SETPRIO/CLEARDF 均 0x28；Tree 全局 10.23 Mbps（丢 90.0%）、下行 UDP 9.175/TCP 10.64 Mbps；Simple 10M 四向 10.23/10.71/10.66/10.78、1M 1.05/1.47、100M 102.03/102.51；matrix PCR2 0x40→0x44→0x40、MFC 同步；0 条 port-audit WARN。
- 偏差（均留证）：p21 按 comment 误删 p20 的 ether3 地址（恢复后 G6 重跑 PASS，run1 失败样本保留）；TCPMSS 需 `tcp-flags=syn`（RouterOS 校验）；peer `delegate_input` 拦 5211/5212（临时 accept 后清理）；debugfs 未被 initrd 挂载（为 G8 临时 ro 挂载读取，收尾卸载）。
- **新发现（交 13d）**：GSW VTU 实际被编程——lan2 入桥后 VID1 members 0x44；加 bridge VLAN 100 tagged 后 VID100 members 0x44；离桥后两条目残留 CPU-only（0x40）未删除。与“VLAN 纯软件、VTU 负结果”的旧假设冲突，需重新 REA net→switch 的 VLAN ioctl 路径；本波未据此声称硬件 offload（PON R6）。
- 清理：全部测试对象移除；`/export terse` 对 Boot#5 基线、Boot#4 基线、WP11d 基线均 **0 增 0 删**；write-sect **0/0**；0 新 Oops/BUG/panic（仅既有 `packet_hook dev_add_pack` WARNING 与 2 次良性 `symbol_get log_message`）；容器 macvlan/iperf2/服务、peer 路由/INPUT/iperf、宿主 iperf 全部清理；debugfs 已卸载；管理 ping 3/3、TCP 22/2222 可达。
- 单飞：本波全程持有 `.lock`；收尾释放后 `flock -n` 通过（**LOCK_FREE**）；**板卡保持 #136 Boot #5 实例运行**，供 13d 矩阵闭合波复用（0 次新 boot）。
- 证据：`board9_wp12d/`（2.5 MB；`SHA256SUMS.board9` 全量校验）；报告 `wp12_board9_wp12d_report.md`（sha256 见校验和文件）。

## Wave 13d 备注（board10_gsw_matrix / #136 Boot #5 复用 / 0 次新 boot）

- 时间：2026-12-01T03:25:21Z 取得外部 flock（holder PID 742162 / wrapper 742156）；T0–T3 于 03:58Z 前完成；T4 于 03:58:52–03:59:23Z 执行；04:01:35Z 起观测到 wedge；04:08:14Z 释放锁（LOCK_FREE）。
- 实例：沿用 Boot #5 / kernel #136（wp12d），**ZERO new boot**；T0 复核 write-sect 0/0；`/export terse` 对 Boot #5 清理基线 **0 增 0 删**；initrd 未挂 debugfs，本波挂载用于只读 matrix/vtu/atu（wedge 后未能卸载）。
- 结果：T0 PASS；T1 PASS（PCR2=0x44/MFC=0x44；入向 br0.rx +410/400、出向 br0.tx +410/400；50 帧线缆 MIB 四向对称 52/52/52/52；paced 1500 帧 br0.rx 1546/1500）；T2 PASS（VLAN100 tagged lan2、kernel vlan_filtering=1、VTU VID100 members=0x44、tagged 入向 br0.rx +140、出向 br0.tx/eth2tx/eth3rx=132/132/132）；T3 PASS（3 轮成员循环：离桥全 0x40/MFC 0x40/br0.rx 0/无反射；加回 0x44/反射重现；0 port-audit WARN）。
- **T4 FAIL / 实例 wedge**：admin down **未保持**成员矩阵（0x44→0x40；PMCR link 位清零、PSC SA_DIS 置位），up 恢复 0x44/链路；随后 120 帧入向广播突发后出现 `eth2/eth3 NETDEV WATCHDOG: transmit queue 1 timed out` + `switch0 restart_task` 循环（45 s：watchdog 10、restart 5、isolation 11、**0 Oops/BUG/panic**），管理面 192.168.50.136 不可达（ping 100% 丢、SSH No route to host、compat 2222 timeout），内核仍存活。
- 处置：按 R-06 立即停止；**未断电、未重启、未做恢复配置**；实例现场保留。T5–T9 未执行；清理未完成（br-test/lan2 端口、lan3 地址、VLAN 对象与 debugfs 挂载仍在）；write-sect 最后确认 0/0（wedge 后无法复读；本波无 NAND/saveenv/升级操作）。
- 单飞：本波全程持有 `.lock`；收尾释放（`tools/lock_release.txt`，LOCK_FREE）；boot 预算不变（0 次新 boot）。
- 关键新发现：E1 VLAN-先行仍 INVALID、E2 无效、**E3 `vlan-filtering=yes` no-op 使 br0 inet 生效**；VTU `bridge vlan remove` **不删除** VID100（0x44 持续，后降为 CPU-only 0x40）；BC 掩码含入口口时入向广播**反射回 ingress**（MFC=0x40 时消失）；T4 down 未保持矩阵（与 C3 预期冲突，需 REA）；TX 队列 watchdog 循环（wp12e **P0**）。
- 证据根：`board10_gsw_matrix/`（`SHA256SUMS.board10` 全量校验；报告 `wp12_board10_gsw_matrix_report.md`）；串口 wedge 取证：`95_crash_observation/serial_*.txt`。
- 下一步：wp12e 先处理/复现 TX 队列 stall 与 down 语义（P0/P1），恢复 wedged 实例需用户决策断电（≥30 s）并另行记账。

## Boot #6 备注（WP12e / #137 / 楔死恢复 + F1–F5 验收）

- 时间线（UTC，由 marker 相对时间 + 串口日志 mtime 锚定）：05:34:30 驱动开始 → t=1s `D0 01` 断电，
  保持 **31 s**（断电窗口 console 46 B 为旧实例尾部）→ t=32s `D0 00` 上电 → t=37s `AN758X>` →
  PHY10 `mw.l 0x1fb5f01c 0x80a51840` 回读 `00a51840`、PMSR port2=0 → t=66s
  `Bytes transferred = 125823339`（wp12e.itb）→ `bootm` → t=366s drain 完成（05:40:36Z）。
  一次干净上电完成，未再次断电。
- 上电前状态（G0，只读）：25 s 串口快照 6,501 B：`NETDEV WATCHDOG`×6、`switch0: restart_task`×3、
  `set isolation`×6、`tx timeout`×12、0 Oops/Call trace；管理面 5/5 丢包、TCP 22/2222 超时；
  relay `C0 01`=`c1000000000100000000000000`（上电）。楔死现场与 board10 记录一致。
- 镜像：`/srv/tftp/xg-md/xg-md-fwdfast-p0-wp12e.itb`（125,823,339 B，sha256
  `9181f559b408355ec7c63178e4acac1b11cd7ae8d2b7079022ef522a936a24b4`）；bootargs `3844e316…`
  （845 B，未变）；kernel `6.18.60 #137 SMP Tue Dec  1 10:39:17 CST 2026`。
  串口：`Starting kernel`×1、#137×1、`imq: 24 devices`×1、18/18 模块 Live、`en7581_fp ready:
  switch0 id=51 variant=39 ports=3 CPU port GSW6 -> GDM1`、0 Unknown symbol/panic/oops。
- G1–G5/G7/G8 全 PASS：单口桥 S1（MFC 0x44、PCR2=0x40/F1 自排除、iso group1=0x4、全队列 stopped=0）；
  S2 paced 入向 1320 帧：br0.rx +1320、**eth2 tx broadcast +0**（Boot #5/board10 为 +1556，反射已消除）；
  S3 三向 1320/1320/1320；S4 单 flap + S5 ×3：down MFC 0x40/PMCR 0x58300（mask 0x60FF 全清）/PSC
  SA_DIS=0x10，up MFC 0x44，4/4 窗口 0 watchdog / 0 restart / 0 Oops / mgmt 3/3 / 队列无 stopped；
  S6 成员循环 ×2 干净；S7 rstp→内核 STP 回退（`/sbin/bridge-stp` 缺失，stp_state=1，listening→learning），
  回 `none` 后 forwarding，0 Oops；G5 VTU：基线仅 VID 0（`VAWD1=0x60ff0003`），`vlan-filtering=yes`
  打印 `TODO: implement en7581_gsw_port_set_vlan_opts`（1490.286652）且 VTU/PCR/PPBV1 不变；
  非 PVID add 100/200 静默、**不编程 VTU**、remove 无残留、×2 无累积、终态仅 VID 0（board10 T7 (b)/(c) 关闭）；
  G7 spot：queue simple target=ether3 10M/10M，UDP 100M 下 10.23 Mbps、丢 38,472；reset 立即 0/0、再生
  2,644,974/568；`MARK rev=3 size=48`；filter drop 阻断 peer→.113 后恢复 3/3。
- **G6（B.3）**：genl 闭环 **PASS** —— CLI `wg-t6 listen-port=13231`、private-key 设置后 CLI 公钥与板载
  key 一致、peer（base64+endpoint）到达内核、`wg_ros: SET ... vrf=`（attr9 到达，空 VRF）、
  **Q1 peer0.flags=0x2**；内核数据面 **PASS**（handshake 非零、transfer 124→188/180→564 B、
  `ping -I wgN 10.220.0.2` 3/3 0% loss）。**路由 ping FAIL（如实记录）**：RouterOS net 将 WG 接口
  对端前缀与显式 peer 路由均安装为内核 **blackhole**（`blackhole 10.220.0.0/24 dev lo proto static
  metric 1`、`blackhole 10.220.0.2 dev lo ...`），`ip route get` 返回 EINVAL；容器→板与 CLI ping
  均 0/3（ROS STATUS 22）。handshake 后重试与 `gateway=IP` 形式结果相同。判定为 net 路由安装的
  兼容性缺口（与 E1/E3 地址/路由应用缺口同族），需下一波 REA `net` 的 WG 路由安装路径并决定
  内核 route shim；不得据此声称 WG 数据面已路由闭环。
- **安全事件（已处置，R-10 留证）**：G6 首跑时 RouterOS PTY 对 `private-key=` 命令的折行回显
  使精确字符串脱敏失效，一个随后即被删除的临时测试私钥片段落入 `60_wg/cli_wg_set_private_key_
  redacted.txt` 与 `60_wg/result.json`；两文件已按片段替换为 REDACTED（`60_wg/SECURITY_SCRUB_
  NOTE.md`），密钥仅用于当次测试接口且接口/peer/地址/RAM keydir 已删除。重跑改为不保留任何
  原始输出（仅记录 pass/fail），见 `60b_wg_closure/private_key_set_result.txt`。
- 清理：全部测试对象删除（bridge/vlan/port/address/route/NAT/filter/mangle/queue/wireguard peers+
  interfaces）；孤儿 probe peers 在 `90b_cleanup_fix/` 二次清理后 `/export terse` 对 Boot #6 基线
  与 WP11d 基线均 **0 增 0 删**；write-sect **0/0**；debugfs 已卸载；容器 macvlan `sniff` 删除、
  eth0 临时地址/默认路由与 resolv.conf 已还原；peer 路由/iperf 已清；串口 live logger 已停止
  并落盘（`90_cleanup/wp12e-boot6-live.log`，sha256 `00e15f57…`）。dmesg 0 新 Oops/BUG/panic，
  0 watchdog/restart，0 port-audit WARN；F5 `TODO`/`SW_VLAN` 打印共 19 行（预期诊断输出）。
- 单飞：全程持有 `.lock`（holder PID 809161，05:29:17Z 获取）；台账更新后释放（`LOCK_FREE`）。
  **板卡保持 Boot #6 / #137 实例运行**；管理 ping 3/3、TCP 22/2222 可达。
- 证据：`board11_wp12e/`（299 文件，1.64 MB；`SHA256SUMS.board11` 全量校验）；报告
  `wp12_board11_wp12e_report.md`（哈希见校验和文件）。
## Boot #7 备注（WP12f / 内核 #138 / G0–G2 + B.2 首次尝试；B.3 F2 闭证）

- 时间线（UTC）：09:22–09:26 G0；09:27:00 驱动开始；`D0 01` 断电保持 31 s（断电窗口 console 0 B）；`D0 00` 上电；U-Boot prompt；PHY10 `mw.l 0x1fb5f01c 0x80a51840` 回读 `00a51840`、PMSR port2=0；`Bytes transferred = 126281703`；`bootm`；09:33:44 驱动 rc=0。
- 上电前（G0，只读）：板卡运行 #137（uptime 3h49m，mgmt ping 3/3，TCP 22/2222，write-sect 0/0，WG/VRF/queue 空，export 基线 20 行）；relay `C0 01`=`c1000000000100000000000000`；peer pppoe-server PID 15026（eth4，AF_PACKET 0x8863 iface 7）；镜像 sha256 `61939a7e…`；bootargs `3844e316…`（845 B）。
- 串口：`/home/free/real/wp11/wp12f-boot7.log` 63,679 B sha256 `84ad8923bb6f88c2ba3b2dfa4644684b712ab78da6bffbf71d14da6b8aeef3a7`；banner `#138 SMP Tue Dec  1 16:35:37 CST 2026`、`Starting kernel`×1、`imq: 24 devices`×1、`en7581_fp ready: switch0 id=51 variant=39 ports=3`；0 Unknown symbol/ENOEXEC/Oops/BUG/panic；1 条已知 `packet_hook dev_add_pack` WARN（Call trace）。
- 模块：18/18 Live（`air_en8811h` 亦在载；p10 解析器因 prompt 前缀误报缺失，已人工核对）；`tc utility, iproute2-7.3.0, libbpf 1.8.0`；WireGuard 模块首次使用（G2 建接口）时 auto-Live 5/5（`wireguard/ip6_udp_tunnel/udp_tunnel/libcurve25519/libchacha20poly1305`），与 Boot #6 串口 t=1721 s 规律一致。
- G1 连通：mgmt 3/3、TCP 22/2222；ether2/ether3/lan2/lan3/lan4 link-ok（pon1 no-carrier 预期）；拓扑 192.168.70.1/24+NAT 后 board↔peer warm 3/3（冷启动首包 STATUS 22 后 2/3，已留样）、peer→ax3lab .112 3/3；tracefs 挂载后 `/sys/kernel/tracing/kprobe_events` 存在、`register_kprobe` 符号在（D4 PASS）。
- G2（B.3）：数据面 **PASS**（wg-t6→wg9、listen 13231、`wg_ros: SET … vrf=` attr9 到达、5 模块 Live、handshake、`ping -I wg9 10.220.0.2` 3/3）；路由闭环 **FAIL**（内核 `blackhole 10.220.0.0/24 nhid 0x300xx dev lo`、`ip route get` EINVAL、ROS ping 0/3 STATUS 22、container ping 0/3）。raw kprobe（`p:nh_req rtm_new_nexthop` + `r:nh_ret $retval`）证明：设备 nexthop 消息 `nh_flags=0x40` 且带 **attr 0xc（NHA_RES_GROUP，4 B 私有载荷）**，每条 ret=`-22`；组消息仅含保留 blackhole 成员 1 时 ret=0，含真实成员时 ret=-22。根因 **F2**：6.18 严格 `nlmsg_parse`（NL_VALIDATE_NESTED）要求 NLA_NESTED 属性带 `NLA_F_NESTED` 位，vendor attr 0xc 未带位 → parse 阶段 `-EINVAL`，F1 的 0x40 掩码未被触及；F1 已在 vmlinux（`mov w0,#0xffffffbb; tst w25,w0`）。清理后无 10.220 残留、export diff 0/0。
- G3 首次尝试（B.2）：T0 scan **PASS**（`XG-LAB-AC`/`xg-lab`/peer MAC）；启用 pppoe-client 后 peer 创建 Session 1（10.70.0.100），peer pppd 同秒 `Modem hangup`；板 `/log` `pppoe,ppp,info … terminating… - hungup`；peer 告警 `PADT … should be from 00:00:00:00:00:00`；随后 `/pckg/ppp/nova/bin/ppp` **R 态自旋**（~25% 单核），CLI `/interface pppoe-client print/remove` 与 `/export`（`/ppp/profile`）超时。判 B.2 FAIL（新楔死形态），需恢复上电 → Boot #8。
- 安全：长 `add` 命令被 CLI PTY 折行回显，口令碎片落入 2 个证据文件；已用 ≥8 字符窗口清洗（2 文件、0 残留），后续改为短 `set` 命令+零原始输出；见 `30_pppoe/SECURITY_SCRUB_NOTE.md`。
- 单飞：全程持有 `.lock`（holder PID 936058，09:24Z 获取）。未 saveenv/未写 NAND；RAM-only；未 git。
- 证据：`board12_wp12f/{00_preflight,10_boot_verify,20_wg,30_pppoe}`。

## Boot #8 备注（WP12f / #138 / 楔死恢复 + G4–G7 + B.2 复现）

- 时间线（UTC）：10:19:29 驱动开始；`D0 01` 31 s → `D0 00` → PHY10 回读 ok → `Bytes transferred = 126281703` → `bootm`；10:26 驱动 rc=0。
- 串口：`wp12f-boot8.log` 63,667 B sha256 `f7c8ff8789e7d88d6f7118994fee971e7fda70ecef6a585cbf5794226167b383`；banner #138、imq 24、en7581_fp ready、0 Unknown/ENOEXEC/Oops/BUG/panic。
- G1 复核 + 拓扑：mgmt 3/3、TCP 22/2222；192.168.70.1/24+NAT 后 board↔peer 3/3、peer→ax3lab 3/3。
- G4 VRF：变体 1 `interfaces=lo` —— CLI **静默接受**并创建 VRF（kernel vrf1 table 100001），`lo` 未被 enslave（内核官方 loopback 拒绝未在 CLI 呈现；与文档预期的 CLI 报错不同，如实记录）；变体 2 `interfaces=lan2` —— **PASS**（kernel vrf3 table 100003，eth2 `master vrf3`/`vrf_slave table 100003`），删除后 eth2 脱离、载波恢复；export diff 0/0。新噪声：删除 VRF 后 `packet_hook: inject on nonexisting dev: 41/42`（周期性、良性，59 行，计入文档）。
- G5 H1（tracefs+kprobe）：`en7581_gsw_port_add_vlan`(6)/`del_vlan`(4)/`set_vlan_opts`(3)/`set_opts`(4) + `gsw_vlan_update.isra.0`(4)；全部 `comm=bridge2`（pid 1592/1712），栈 `en7581_gsw_port_* → switch_port_ioctl → switch_port_siocdevprivate → dev_ifsioc → dev_ioctl → sock_ioctl → compat_sock_ioctl → __arm64_compat_sys_ioctl → el0_svc_compat`；观测 vid 0x1/0x64(100)/0xc8(200)/0xfff、flags 0x0/0x4/0x6/0xe。结论：0x89FE sub 4/5/6 由官方用户态 **bridge2** 经 32 位 compat ioctl 发起（H1/H2 关闭）。
- G6 B.4：`/interface ethernet switch rule reset-counters` **接受**；`... reset-counters-all` 官方报错 `bad command name …`（两种错误文本均留证）；两条待复测用例关闭。
- G7：QoS 10M spot **10.23 Mbps、丢 38,467**；`reset-counters-all` 即时 0/0（补充复测；1.7 s 后 328 B 为环境流量）、20M 2 s 再生 2,645,302/5,020；MARK `rev=3 size=48`；IT-FW-01 NAT 3/3 / drop .113 0/3 / 删除恢复 3/3；dmesg 0 Oops/watchdog；export diff 0/0。
- G3 复测（B.2）：凭据按短 `set` 命令分步下发（零原始输出）；T0 scan PASS；peer Session 3（10.70.0.102）创建后 pppd 同秒 hangup、PADT 源 MAC 告警；板 ppp provider 再次自旋、查询超时。结论：楔死与凭据无关，是 PPP 通道/ioctl 契约问题；B.2 仍 FAIL。需恢复上电 → Boot #9。
- 单飞：全程持有 `.lock`（holder 936058）。证据：`board12_wp12f/{10_boot_verify_b8,40_vrf,50_h1,60_b4,70_regress,30_pppoe/retry_*}`；`wp12f-boot8.log`。

## Boot #9 备注（WP12f / #138 / 楔死恢复后的干净终态）

- 时间线（UTC）：10:37:24 驱动开始；`D0 01` 31 s → `D0 00` → PHY10 ok → `Bytes transferred = 126281703` → `bootm`；10:44 驱动 rc=0。
- 串口：`wp12f-boot9.log` 63,683 B sha256 `f9b4f04275eaf0358a877bdb018d9426023a117b0eb8039b916a878d9c600189`；banner #138、`Starting kernel`×1、imq 24、en7581_fp ready；0 Unknown symbol/ENOEXEC/Oops/BUG/panic；1 条已知 `dev_add_pack` WARN。
- G1：18/18 模块在载；mgmt 3/3、TCP 22/2222；tracefs D4 复核通过后卸载。
- G8/G9：板卡无测试对象（WG/VRF/pppoe/queue/bridge 均空、lab 地址已无）；`/export terse` 对 Boot #9 新基线（17 行，sha 见证据）**0 增 0 删**；write-sect **0/0**；dmesg 0 Oops/BUG/panic、0 watchdog/restart、0 port-audit；串口显式 grep `Oops/BUG:/kernel panic`=0，`Call trace`=1（已知 packet_hook dev_add_pack WARN）；tracefs/debugfs 未挂载；容器 macvlan/sniff 设备、.113、wg8、iperf、qemu/wg 工具、peer 测试路由全部清理；管理面 ping 3/3、TCP 22/2222。
- 单飞：锁在台账/报告写完后释放（holder 936058 → LOCK_FREE）；**实例保持 Boot #9 / #138 运行**。
- 本波共 3 次上电（#7 初测 → #8 楔死恢复 → #9 终态清理），全部按 R-06 断电 ≥30 s、RAM-only、逐次台账。


## Boot #10 备注（WP12g / 内核 #139 / F2+P0-1；B.3 闭环 + B.2 首次尝试）

- 时间线（UTC）：13:08:24 启动驱动；`D0 01` 断电 **31 s**（断电窗口 console 0 B）→ `D0 00` → `AN758X>`
  → PHY10 `mw.l 0x1fb5f01c 0x80a51840` 回读 `1fb5f01c: 00a51840`、`1fb5b208: 00000000` →
  `Bytes transferred = 126281431` → `bootm`；13:15:39 驱动 rc=0。
- 串口：`/home/free/real/wp11/wp12g-boot10.log` 67,330 B sha256
  `ba52d488344884fa009a8df755d8449dbb1c595752cadc82dbe428b2c9e2cd44`。
  banner `#139 SMP Tue Dec  1 20:29:05 CST 2026`（实际工具链串为 `GNU ld (GNU Binutils) 2.46.1)`；
  构建笔记正文少了一个右括号，已按串口实测更正）；`Starting kernel`×1、imq 24、en7581_fp ready；
  0 Unknown symbol/ENOEXEC/Oops/panic；1 条已知 `dev_add_pack` WARN。
- G1：18/18 模块（含 air_en8811h）、`tc utility, iproute2-7.3.0`、板侧
  `pppoe.ko=8fc1794d…`；tracefs/debugfs 可挂载（en7581_gsw atu/matrix/vtu 与 rtm_new_nexthop 在）；
  write-sect **0/0**；新基线 `/export terse`（17 行，内容 sha `e6980094…`）。
  mgmt ping 3/3、TCP 22/2222；ether2/ether3/lan2/lan3/lan4 全 link-ok；加 `.70.1/24`+srcnat 后
  board↔peer 3/3、peer→ax3lab .112 3/3。
- G2（B.3）**PASS — B.3 CLOSED**：F2 kretprobe（`p:nh_req`+`r:nh_ret`）捕获 route_NETLINK 设备型
  nexthop 消息：`nlfam=2 nhflags=0x40 msglen=48 attr=[NHA_ID(1),0xc(12),NHA_OIF(5)]`、**ret=0x0**；
  内核 `ROUTE dst=10.220.0.0/24 type=1 oif=43(wg11) nhid=196613`、
  `NEXTHOP id=65541 oif=43(wg11) blackhole=0`、组 `196613=[65541]`、**无 blackhole**；
  `ip route get 10.220.0.2` → `dev wg11`（无 EINVAL）；容器→板 ping **3/3**；
  ROS `/ping 10.220.0.2` **STATUS 0 received=3**；内核 `ping -I wg11` **3/3**；
  ROS `/ip route print` `DAc dst-address=10.220.0.0/24 gateway=wg-t6`；`wg_ros:` attr9 行保留。
  清理：删 peer/interface/address 后 rtnl 无 10.220 路由/nexthop；export 相对创建后快照 **0 增 3 删**
  （恰为 WG interface/peer/address，即清理完整）。
- G3（B.2）**FAIL（楔死，完全留证）**：按文档命令（无 `-k`）的 peer pppoe-server 在会话时以
  pty relay `/usr/sbin/pppoe …` 启动 pppd；**该二进制在 peer 上不存在**，relay 以 status 0x7f
  （exit 127）退出 → pppd `Modem hangup` → peer 立即 PADT。板侧 trace（buffer，29 事件）：
  `PPPIOCNEWUNIT(0xc004743e)`、`PPPIOCSNPMODE(0x4008744b)`×4（第 3 个 **-EINVAL**）、
  GFLAGS/SFLAGS、`pppoe_connect` ret=0、`PPPIOCATTCHAN/PPPIOCGUNIT` ret=0、
  kworker `ppp_unregister_channel`+`ppp_disconnect_channel`（PADT 路径）、`pppoe_release`；
  **无 NETDEV_CHANGEMTU(7)**（P0-1 目标未触发）、无 ppp_input/xmit（对端 LCP 前即失败）。
  守护进程随后 R 态自旋（pid 2017）。归因：直接触发为 peer 侧缺 `/usr/sbin/pppoe`；
  SNPMODE -EINVAL 是真实的厂商/6.18 NP-mode 差异（P0-2），但不是本次楔死触发。
- 处置：peer 以 `-k`（kernel-mode PPPoE，`/usr/lib/pppd/2.4.7/rp-pppoe.so`+kmod-pppoe）重启，
  PID 15643，options sha256 `b317eec4dd83e4e77a2dc3243e99911f6a47e6ad2afad93bf272c582192a2060`；
  断电 31 s → Boot #11。
- 单飞：持有 `.lock`（holder PID 1003833，13:04:06Z 获取）。未 saveenv/未写 NAND；RAM-only；未 git。
  证据：`board13_wp12g/{00_preflight,10_boot_verify,20_wg,30_pppoe}`。

## Boot #11 备注（#139 / 恢复 + 内核模式 peer 的 B.2）

- 时间线（UTC）：13:53:00 驱动；`D0 01` 31 s（console 0 B）→ `D0 00` → PHY10 ok →
  `Bytes transferred = 126281431` → `bootm`；14:00:15 rc=0。串口 `wp12g-boot11.log` 67,338 B
  sha256 `1b53ded34f3d2ff7ce02600f598db63a8318df52780e221ecc4f3a361d196c24`；banner #139、
  18/18、0 Unknown/ENOEXEC/Oops/panic；write-sect **0/0**。
- T0：kit 的 `scan interface=ether3 service-name=xg-lab` 在 7.26 为非法参数（`bad parameter
  service-name`）；更正为 `scan interface=ether3` 后 **PASS**（列出 xg-lab/XG-LAB-AC）。
- T1：`pppoe_connect`/`PPPIOCATTCHAN`/`PPPIOCGUNIT` ret=0；peer debug 首次出现完整 LCP 交换
  （sent/rcvd LCP ConfReq/ConfAck）；板侧 TX 正常（`__pppoe_xmit` ×14 ret=0），但内核
  **`ppp_input=0`**：对端 LCP 帧未到达 PPP 单元；无 `/ppp active`、无 10.70.0.x；板 ping 0/5 STATUS 22。
- T3 负向：无会话（LCP 未完成，PAP 未到达）。
- T4：移除客户端后 ppp provider R 态自旋，`/export` 与 resource 超时（wedge=True；export 空导致
  diff 显示 10 删）。**新诊断**：加载 6.18 ppp 模块时 dmesg 出现 3 行
  `module slhc: .gnu.linkonce.this_module section size must match the kernel's built struct module
  size at run time`（模块仍 Live、哈希与 #139 一致；疑为不兼容副本的加载尝试，待查）；
  `pppoefp.ko` 由 ppp 守护进程自动加载（refcount 0）。
- 断电 31 s → Boot #12。证据：`board13_wp12g/30_pppoe`（T1/T2 trace、peer log、wedge 快照）。

## Boot #12 备注（#139 / B.2 建立证据 + G4 + teardown spin）

- 时间线（UTC）：14:12:17 驱动；31 s off → TFTP 126281431 → bootm；14:19:34 rc=0。串口
  `wp12g-boot12.log` 67,326 B sha256
  `e7e9008e2cf458c66f7386d605c7dcd0a860c3aa3b910f50d42ea5d428ba5084`；#139/18 模块；write-sect 0/0。
- G4 spot（全部 PASS）：QoS simple queue 10M：**10.23 Mbps、丢 38,467**；`reset-counters-all`
  即时 **0/0**；20M 再生 **2,649,262/5,184**；MARK **`name=MARK rev=3 size=48`**
  （`IPT_TARGET table=mangle`）；IT-FW-01 NAT baseline 3/3、filter drop .113 **0/3**、删除恢复 **3/3**；
  export diff 0/0；0 Oops/watchdog。
- G3b（RX 归因 + B.2 建立）：T0 PASS；T1 **会话完整建立**：peer 日志 LCP ConfReq/ConfAck、
  PAP AuthReq/AuthAck（**PAP peer authentication succeeded**）、IPCP local 10.70.0.1 /
  **remote 10.70.0.101**；板侧 `/ip address` 动态 **10.70.0.101/32**；内核 trace 建立窗口
  `pppoe_rcv=10`、`__get_item` ret 非 0（po 指针）、`ppp_input=10`、`__pppoe_xmit=15`。
  pppoefp：probe 时未加载（find 未找到 ko 文件）；会话建立后 `rmmod pppoefp` 成功（守护进程期间
  加载过）；随后新一轮 client 的 modules 检查又无 pppoefp（不自动重载）。
- teardown spin：CLI 移除已建立客户端后，peer 收 LCP TermReq/发 PADT，RouterOS ppp 守护进程转入
  R 态；随后 B.2 收口脚本 T0 scan 因 provider 已自旋而挂起（wedge）。
- 数据面 5/5 ping 未采集：G3b 的检查误用固定 10.70.0.100（本次池分配 .101），T2 被跳过——
  脚本缺陷，非设备失败。
- 断电 31 s → Boot #13。证据：`board13_wp12g/{10_boot_verify,40_regress,30_pppoe/rx2_*}`。

## Boot #13 备注（#139 / B.2 复现：pppoefp 装载于建立前）

- 时间线（UTC）：14:36:06 驱动；31 s off → TFTP 126281431 → bootm；14:43:21 rc=0。串口
  `wp12g-boot13.log` 67,332 B sha256
  `60a81c0290c19a2f5fec83ad87b8dc7e9e6406b4c6a8cd0008cebb0dc48e5e95`；#139/18 模块；write-sect 0/0。
- T0 PASS；T1：守护进程在会话建立前加载 **pppoefp**（modules_end：`pppoefp` Live、
  `pppoe` refcount 3 pppoefp）；peer 发送 LCP ConfReq 32 次，只收到板方 ConfReq 并回 ConfAck，
  **始终未收到板方 ConfAck**；无动态地址；provider pid 1289 **R 态自旋**；`/proc/net/pppoe` 空；
  peer LCP timeout。
- 复现 Boot #11 的 RX 静默；与 Boot #12 G3b（pppoefp 未在 LCP 期间生效 → 会话建立）形成对照。
- 探针未布上：g3d 在冷启动未预加载 ppp 模块即布探针，符号不存在 → `trace_kprobe` EINVAL
  （脚本缺陷，已记录）；归因依据 peer 日志 + 模块状态 + provider 自旋。
- 归因结论：冻结模块 **pppoefp 的 RX 行为与官方二进制不一致**——官方 `pppoefp_rx`
  （REA 0x100928）仅对 IPv4/IPv6/MPLS 会话帧走 fast path，控制帧应透传；我方重构对所有匹配会话的
  0x8864 帧一律消费并投递到 fast path，LCP 因此丢失。守护进程先加载 pppoefp 时 B.2 必失败；
  未加载/后加载时可建立。下一波需按 S-1 对齐 pppoefp_rx（逐处厂商证据+独立 patch+豁免条目）。
- 断电 31 s → Boot #14（终态）。证据：`board13_wp12g/30_pppoe/b2s_*`、
  `B2_BOOT13_FAILURE.json`。


## Boot #14 备注（#139 / 终态）

- 时间线（UTC）：2026-12-01T14:46:29Z 驱动；`D0 01` 31 s（console 0 B）→ `D0 00` → PHY10 ok →
  `Bytes transferred = 126281431` → `bootm`；14:53:36 rc=0。串口 `wp12g-boot14.log`
  67326 B sha256 `23bed7c544f87aafb29985b6ac3bb91c70551fc200be94c591a49fb9da3c2ce3`；banner #139、18/18、0 Unknown/ENOEXEC/Oops/panic；write-sect 0/0。
- 终态清理（全新启动，无测试对象）：`/export terse` 对 Boot #14 新基线 **0 增 0 删**；
  write-sect **0/0**；dmesg 0 Oops/BUG/panic、0 watchdog/restart（1 条已知 dev_add_pack WARN；
  TODO/SW_VLAN 诊断行计入）；串口同类计数 0；tracefs/debugfs 已卸载；
  板侧 pppoe-client//ppp active/wireguard 均空；容器 .113 与 macvlan `sniff` 删除、iperf 停止；
  peer 上 192.168.50.112/113 测试路由已删，**kernel-mode pppoe-server（PID 15643，
  options sha256 b317eec4…）保持运行**；管理面 ping 3/3、TCP 22/2222。
- 两处检查器假信号已更正：首轮 `pppoe_provider_wedged=True` 是启动后首次 8 s 查询超时
  （20 s 复查正常、对象为空）；peer 路由检查匹配到了回显的命令文本（实际路由表干净）；
  tracefs 已在首轮崩溃前的命令串中卸载。
- 实例保持 **Boot #14 / #139** 运行；单飞锁释放（holder PID 1003833 → LOCK_FREE）。
- 本波共 5 次上电（#10 初测 → #11 恢复+内核模式 peer → #12 建立证据+G4 → #13 复现 →
  #14 终态），全部 R-06 断电 ≥30 s、RAM-only、串口留证、逐次台账。

## Boot #15 备注（#139 / wp12h：B.2 FINAL + 拆除插桩准备）

- 时间线（UTC）：2026-12-01T17:02:11Z 驱动（launch 记录）；`D0 01` 31 s
  （console_bytes_during_off=0）→ `D0 00` → AN758X> → PHY10 ok →
  `Bytes transferred = 127313579` → `bootm`；17:09:29Z G1 完成。串口
  `/home/free/real/wp11/wp12h-boot15.log` 67,406 B sha256
  `96e82dfcf54084ca7f8dd224cc73a5745b640c9cf976fdd02462ca493033a622`；
  banner #139（toolchain 实串 `GNU ld (GNU Binutils) 2.46.1)`）；18/18 模块；
  imq 24；tc 7.3.0；write-sect 0/0；0 Oops/panic/Unknown/ENOEXEC；1 条已知
  dev_add_pack WARN。
- 镜像/initrd 身份：板侧实测 ppoefp `a0c4493a…`、slhc `fd1f58c0…`、
  modules.dep `48cfe402…`；P1 冷启动早门 G1=0/G2=0/G3=0。
- G1：mgmt 3/3、四口 link-ok、板↔peer 3/3、peer→ax3lab 3/3；fresh baseline
  已存；tracefs/debugfs 挂载。检查器假信号（均留证）：banner 串 prose typo
  （同 Boot #10）、debugfs 目录名匹配、ppp 符号未载（G2 预载后复核）。
- G2（B.2 FINAL）：探针 fail-loud 第一次因 shell 解析缺陷误报（kretprobe 行
  `r10:`；ADD_RC 捕获 token），内核侧 7 探针实际全布；T0 scan 为交互 UI，
  需 `q` 退出（第一次会话锁死教训）。修正后：T0 PASS；T1 会话建立，实际
  动态地址 **10.70.0.103/32**（peer remote 10.70.0.103）；pppoefp 自动加载
  Live、`pppoe` refcount/deps 含 ppoefp；LCP 双向 ConfReq/ConfAck、PAP
  AuthReq/AuthAck 成功、IPCP 完成；T2 板→peer 5/5、peer→板 5/5、0% 丢包；
  内核 trace 在 ping 窗口 `efp_ret … ret=0xffffffffffffffff` ×5（快路径消费
  5 个回包），控制帧 `ppp_input`=17/`pppoe_rcv`=17 直通；peer ppp0 字节计数
  rx +7/754、tx +5/420。**T3 负向对照**：错误口令客户端 PAP 被 peer 拒绝
  （peer log `PAP peer authentication failed`），但 provider 转入 **R 态
  自旋**（pid 1665，state R，3 s stime +291），CLI print/export 超时
  （16.18 s/21.18 s），遗留 ppp1；**说明 pre-fix establishment 楔死未随
  ppoefp RX 修复消失，建立侧楔死另有第二成因**。G2 判据含“provider 响应”，
  故 **B.2 session/data-plane 网关 FAIL（核心会话/数据面证据全部成立，
  负向对照后 provider 楔死）**。
- P1 观察：G2 预载用 plain `modprobe`（compat 加载器）先试 5.6.3 四件，
  产生 4 条 `this_module section size` 告警，随后 insmod fallback 载入
  6.18.60 副本；pppoefp 守护进程自动加载未新增告警（4 条不变）。
- T3 楔死证据：`$S/board14_wp12h/30_pppoe/wedge_after_t3/`（trace_wedge
  1.27 MB、proc/ps/netdev、peer PAP 失败日志、corrected spin JSON）。
- 断电 31 s → Boot #16（G3 准备）。

## Boot #16 备注（#139 / T3 楔死后恢复；G3 准备 + 未插桩拆除）

- 时间线（UTC）：`D0 01` 31 s → `D0 00` → AN758X> → PHY10 ok →
  `Bytes transferred = 127313579` → `bootm`。串口
  `/home/free/real/wp11/wp12h-boot16-recovery.log` 67,444 B sha256
  `10fd5d841ecd3bc053dee9d757ed1128368e70f5a72b6efaf0e5ba7d10844465`；
  Starting kernel ×1、banner #139、imq 24；write-sect 0/0；0 Oops/panic。
- **偏差**：`console_bytes_during_off=32`（非 0）。字节内容为上一实例断电
  瞬间仍在途的 console 行（`… run! started, pSecure key does not exist`），
  其后紧跟 DRAMC ROM banner（`AN7581DRAMC V0.9`），证明真实掉电与冷启动；
  31 s 断电窗口其余时间无输出。R-06 断电 ≥30 s 满足。
- 用途：从 #15 T3 建立侧楔死恢复，建立新会话做 G3 拆除插桩。
- **P1 真实生产路径测试（不预载 ppp）**：fresh boot section-size 告警 0；
  T0 scan PASS；T1 会话建立，实际动态地址 **10.70.0.101/32**；守护进程
  自动加载 slhc/ppp_generic/pppox/pppoe/ppoefp，`ppoefp` Live、`pppoe`
  deps 含 ppoefp，**建立前后 `this_module section size` 计数 0→0（守护进程
  自动加载无告警）**。结论：P1 C2 对官方守护进程自动加载路径有效；#15 的
  4 条告警由 arming 脚本里的 plain `modprobe`（compat 加载器先试 5.6.3）
  自造成，记录在案。
- G3 准备缺陷（留证）：setup 脚本未挂 tracefs 即布 lite 探针（全部失败），
  且 `dbg()` 返回值被误当 tuple 解包导致脚本退出；ping 仍 5/5 通过
  （tx_packets 7→14、tx_bytes 366→980；sysfs rx 表面 3→3 不变，快路径
  “nostats” 与 ndo_get_stats64 attach 表面待查）。
- **G3 第一次（未插桩）**：CLI 移除已建立 client 返回 **0.16 s**；随后
  provider 转入 **R 态自旋**（pid 1257；2 s 快照 state R），fresh CLI
  print/export 超时（响应性 FAIL），残留 ppp0，`/proc/net/pppoe` 空。
  **拆除 R-spin 在 #16 复现**（与 #15 T3 建立侧楔死独立事件）；因 tracefs
  未挂载，无 teardown 探针事件（attribution INCONCLUSIVE）。证据：
  `$S/board14_wp12h/30_pppoe/g3_uninstrumented_b16/`。
- 断电 31 s → Boot #17（插桩 G3 重试）。

## Boot #17 备注（#139 / 插桩 G3：拆除 R-spin 归因）

- 时间线（UTC）：`D0 01` 31 s（console_bytes_during_off=0）→ `D0 00` →
  AN758X> → PHY10 ok → `Bytes transferred = 127313579` → `bootm`；串口
  `/home/free/real/wp11/wp12h-boot17-recovery.log` 67,402 B sha256
  `23a22e82d1a1a4ac4924738eb7395cc92a191ba9b0303e976f07bacb4842255e`；
  Starting kernel ×1、banner #139、imq 24；write-sect 0/0；0 Oops/panic；
  recovery verify 全 PASS（fresh baseline `recovery17_export_baseline.txt`）。
- G3 准备（`g3_setup_session_b17.py`）：fresh section-size 告警 0；T0 PASS；
  会话建立 **10.70.0.102/32**；守护进程自动加载 slhc/ppp_generic/pppox/
  pppoe/ppoefp，`pppoe` deps 含 ppoefp；**P1：守护进程自动加载前后
  0→0 告警 PASS**；lite 探针 9/9 布设 PASS（tracefs 挂载修复后）。
- 数据面复验：第一次 ping 因 seq0 与 IPCP 完成竞态返回 STATUS 22（4/5，
  记录为瞬态）；随即 clean re-ping **5/5**，trace `efp_ret … ret=
  0xffffffffffffffff` ×5、`ppp_in`=0、tx_packets +5；sysfs rx 表面
  delta=0（fast_path “nostats” 与 ndo_get_stats64 attach 表面 nuance，
  已记录；快路径判据以 kretprobe + peer 字节为准）。
- **插桩 G3（第一次）**：8 个 kprobe 全部布设成功，但本 6.18.60 内核
  **不存在 net:net_dev_unregister tracepoint**（events/net/ 无该节点；
  preflight 假设不成立）；fail-loud 在 remove 前中止（exit 4），会话保留，
  证据 `30_pppoe/g3_arm_aborted_b17/`。`unregister_netdevice_queue` kprobe
  （dev_unreg）保留为 DELLINK/排队时序判据。
- **插桩 G3（第二次，正式）**：8 探针 PASS → CLI 移除 client 返回 →
  provider 转入 **R 态自旋**（pid 1256：移除前 S/utime 6/stime 2；~2.5 s 后
  R/utime 21/stime 284，Δstime≈282）；CLI `print` 仍 0.17 s 返回，但
  `/export terse` 在 `/ppp/profile` 超时（16.37 s）；残留 ppp0、
  `/proc/net/pppoe` 空。trace（22,462 B）顺序：
  `ppp_ioctl`(0x4008744b PPPIOCSNPMODE、0x8004745a、0x40047459) →
  **pppoe_release → ppp_unregister_channel → ppp_disconnect_channel**；
  **无 ppp_release、无 unregister_netdevice_queue、无 DELLINK**。
- **归因（H-TD1）**：DELLINK/queue 先于 ppp_unregister_channel 的时序
  **未出现**（不是 DELLINK-first）；自旋与“PPP unit fd 未被释放
  （无 ppp_release）、ppp0 仍注册”相关，符合 REA 核心裁定——官方守护进程
  socket 退役契约未被满足；H-TD1 的 DELLINK 排序子假设在本实例**不被支持**。
  证据：`$S/board14_wp12h/30_pppoe/{td_trace.txt,g3_result.json,td_proc_*}`
  与 `g3_console.txt`。
- 断电 31 s → Boot #18（干净实例，G4/G5）。

## Boot #18 备注（#139 / G3 插桩楔死后干净恢复；G4/G5 终态）

- 时间线（UTC）：`D0 01` 31 s（console_bytes_during_off=0）→ `D0 00` →
  AN758X> → PHY10 ok → `Bytes transferred = 127313579` → `bootm`；串口
  `/home/free/real/wp11/wp12h-boot18-recovery.log` 67,400 B sha256
  `3ecfe4eb71b8fe1054c7211b194878d1c482106e7a00f11a58297af24808cd80`；
  Starting kernel ×1、banner #139、imq 24；write-sect 0/0；0 Oops/panic；
  recovery verify 全 PASS，fresh baseline `recovery18_export_baseline.txt`。
- 用途：G3 插桩拆除楔死后的干净恢复实例；本实例未建立 PPP 会话（仅
  验证/清理），因此无新 PPP 活动。
- G4：section-size 告警 **0**；write-sect **0/0**；`/export terse` 相对
  #18 基线 **0 增 0 删**（final `57990299…` vs baseline `2e70fbd5…`）；
  dmesg 0 Oops/BUG/panic/unknown_symbol/ENOEXEC/restart_task/port-audit；
  2 条已知良性 roscompat “watchdog” 启动诊断；1 条已知 dev_add_pack WARN
  （3 行）；诊断保留（本 boot wg_ros/SW_VLAN/TODO 均 0）；tracefs/debugfs
  终态未挂载（`mount_state_final.txt`）。
- 清理/终态：无 pppoe-client、无 `/ppp active`、无 tc-b15 address/NAT，
  export 0/0；凭据扫描 PPP 用户名/口令 **0/0**（2 处用户名已替换为
  `<USER>`）；单飞锁 holder 1082905 释放（LOCK_FREE）。实例保持
  **Boot #18 / #139** 运行，mgmt ping 3/3、TCP 22/2222。

## 战役状态（2026-12-01T18:20Z，Boot #15–#18）

- **B.2 session/data-plane（核心）：PASS**——LCP 双向、PAP、IPCP（实际
  10.70.0.103）、双向 5/5、快路径 5 次消费、控制帧直通、ppoefp 自动加载
  +refcount；#17 干净实例 5/5 + 5 次消费复验。
- **B.2 G2 网关：FAIL**——T3 错误口令客户端触发**建立侧** provider R-spin
  （pid 1665，3 s stime +291；CLI print/export 16.18/21.18 s 超时），
  pre-fix 建立侧楔死另有第二成因；会话核心能力不受此否定。
- **拆除生命周期：OPEN（已插桩归因）**——#17：`pppoe_release →
  ppp_unregister_channel → ppp_disconnect_channel`，**无 `ppp_release`、
  无 DELLINK**；provider pid 1256 R-spin（Δstime≈282/2.5 s）；ppp0 残留。
  H-TD1 的 DELLINK-first 时序**不被支持**；指向 PPP unit fd 未退役
  （REA 核心 socket 退役契约裁定）。
- **P1**：官方守护进程自动加载路径 0 新增 section-size 告警（#16/#17）；
  plain `modprobe`（compat PATH）仍先试 5.6.3（#15 4 条，已记录）。
- 实例 **Boot #18 运行**，单飞锁 **FREE**；报告
  `$S/board14_wp12h/wp12_board15_wp12h_report.md`。
- 收口剩余：1) 修 ppp unit fd stop/close 退役契约后重跑 T3+G3（provider
  全程响应）；2) 如需 fd 级佐证，补 `/proc/<pid>/fd` 快照；3) 可选 fp stats
  表面/compat modprobe 清理。

## Boot #19 备注（#140 / wp12i / T2a 懒注册；B.2-lifecycle 判别 Phase 1）

- 时间线（UTC）：`2026-12-01T20:26:50Z` 驱动；`D0 01` 断电 **31 s**
  （console_bytes_during_off=0）→ `D0 00` → `AN758X>`；PHY10
  `1fb5f01c: 00a51840`、`1fb5b208: 00000000`；`tftpboot` →
  **`Bytes transferred = 127314111`** → `bootm`；drain 330 s 完成。
- 串口：`/home/free/real/wp11/wp12i-boot19.log` 67,412 B sha256
  `fb447e9055b14ebb6a4f909798b77fb1bd01577c133aad21ac022c98df1d669e`；
  banner `#140 SMP Wed Dec  2 03:41:53 CST 2026`；`Starting kernel`×1；
  0 Unknown symbol/ENOEXEC/Oops/panic；1 条已知 `dev_add_pack` WARN。
- 模块/身份：18/18 Live；imq 24；tc iproute2-7.3.0；`write-sect 0/0`；
  `ppp_generic.ko` 两份均 `8b264fff…`/556,160 B；`pppoe.ko` `8fc1794d…`；
  `slhc.ko` `fd1f58c0…`；`ppoefp.ko` `a0c4493a…`；`modules.dep` `48cfe402…`；
  P1 冷启动早门 0/0/0。
- G2（happy path）：T0 scan PASS；会话 **10.70.0.100/32**；LCP 双向、
  PAP、IPCP、双向 ping 5/5；板 ppp0 tx +5/+280 B，peer ppp0 rx +7/+754 B、
  tx +5/+420 B。**T2a 懒注册实测**：首个 SNPMODE `583.801582` →
  `register_netdev` `583.801586`（Δ=4.0 µs，窗口内 register_netdev 恰 1 次且
  在首个 SNPMODE 之后）；happy path `ppp_release`/`close_fd` = 0。
  快路径观察：ppoefp 已加载但 `fp_dump` 无 prio-16 handler、无 attach 打印、
  5 个回包走 `ppp_input`；按本波 G2 判据不构成失败，Boot #20 归因。
- G3 Phase 1（T3 错误口令负向对照，good session 保留）：peer 记录
  `PAP authentication failed`；provider pid **32197** R 态，Δstime **+1530**/3 s
  （Δutime +85）；`pppoe_release`/`ppp_unregister_channel`/`ppp_disconnect_channel`
  =1/1/1，而 `close_fd`=0、`ppp_release`=0、`unregister_netdevice_queue`=0；
  fds 7/11 `/ros/dev/ppp` 未退役（失败单元新增 12/14 亦保留）；残留
  **ppp0+ppp1**；`/proc/net/pppoe` 空；provider same print 5.64 s、
  active/fresh print/export 各 **14.17/14.17/18.31 s 超时**；无 MTU flush。
  判定：楔死 → **XG040G-PPP-LIFECYCLE-001**（Phase 1 证据）。
- 恢复：断电 31 s → Boot #20。

## Boot #20 备注（#140 / 恢复 + 快路径归因 + B.2-lifecycle Phase 2）

- 时间线（UTC）：`2026-12-01T21:00:04Z` 驱动；`D0 01` 31 s（0 B）→ `D0 00` →
  TFTP **127314111** → `bootm`；串口 `/home/free/real/wp11/wp12i-boot20.log`
  86,523 B sha256 `fc496d50382a1133eda867891acf092e145d3f898895ff128b2f097361d755df`；
  banner #140；CLI up；`write-sect 0/0`；P1 clean；topology 与 peer 3/3 恢复。
- 快路径归因（无预载、守护进程自动加载，board14 #139 同法）：pppoefp 自动
  加载后 `fp_dump` 含 **`16 pppoefp_rx [ppoefp]`**；会话 10.70.0.101；
  正确 arm 后 ping 窗口 `ppoefp_rx` 命中、**consumes ≥5/5**、`ppp_input` ≤2；
  双向 5/5。结论：Boot #19 的快路径异常与本波 **insmod 预载四件**相关，
  **不是 T2a 回归**（#140 T2a 在自动加载路径下快路径正常）。
- G3 Phase 2（已建立 client 经官方 CLI 移除）：provider pid **1277** R 态，
  Δstime **+578**/3 s（Δutime +39）；`pppoe_release`/unregister/disconnect
  =1/1/1；`close_fd`=0、`ppp_release`=0、`unregister_netdevice_queue`=0；
  单元 fd 8/11 `/ros/dev/ppp` 保留（仅 1 个 socket fd 消失）；残留 **ppp0**；
  `/proc/net/pppoe` 空、client 无残留；same/fresh print 0.16 s，但
  active **14.17 s 超时**、`/export terse` **18.18 s 超时**（`/ppp/profile`）。
  判定：Phase 2 亦楔死 → 与 Phase 1 共同确认 **XG040G-PPP-LIFECYCLE-001**；
  T2a 不是生命周期修复。恢复：断电 31 s → Boot #21。

## Boot #21 备注（#140 / 干净恢复 + G4 spot + 终态）

- 时间线（UTC）：`2026-12-01T21:12:37Z` 驱动；`D0 01` 31 s（0 B）→ `D0 00` →
  TFTP **127314111** → `bootm`；串口 `/home/free/real/wp11/wp12i-boot21.log`
  114,230 B sha256 `ade0e3b6a8a1206551aea5ddab7c0fbbf9a1cc8712969d45695b36d5553f9fa3`；
  banner #140；CLI up；`write-sect 0/0`；P1 clean；topology 与 peer 3/3。
- G4 spot（解析修正后功能 PASS）：
  MARK rev3 ro_nl_dump：gz `64c21ccd…`、bin `d0e83db6…`；dump
  `IPT_TARGET table=mangle idx=0 name=MARK rev=3 size=48`；规则计数
  3 pkts/252 B（`new-packet-mark=tc-b19-mark`）。IT-QOS-01：10M/10M 队列
  单象限，实测 **10.23 Mbps**、**dropped 38,465**、reset 后
  6,392,642 B → **328 B**（与测试前 ambient 1 packet 相同；功能性归零）。
  IT-FW-01：NAT baseline 3/3；drop filter 阻断 3/3（计数 3 pkts/252 B）；
  移除后恢复 3/3；无 crash/watchdog。4 处首轮 FAIL 均为
  `print stats` 列格式/严格零解析假信号（`g4_spot_correction.json`）。
- 清理/终态：测试对象全清（client/ppp active/addr/NAT/filter/mangle/queue 无）；
  `write-sect 0/0`；`/export terse` 对新基线 **0 增 0 删**；dmesg 0
  Oops/BUG/panic/Unknown/ENOEXEC/restart/port-audit，2 条已知良性 roscompat
  “watchdog” 启动诊断、1 条已知 `dev_add_pack` WARN（3 行）；section-size/
  module-slhc 警告 0；诊断保留；tracefs/debugfs 已卸载；凭据扫描
  user/pass/wrong = **0/0/0**（`g4g5_correction.json`）。
- 终态实例：**Boot #21 / #140 运行**，mgmt ping 3/3、TCP 22/2222，
  version 7.26beta7，无 pppoe 对象，tracefs 未挂载；export final sha
  `ee68389bba7c026f5f92574df8dfc902ce9619505d41b9bcb736db66ba98d82d`（17 行）。
- 单飞锁释放（holder PID 1134586 → LOCK_FREE）。

## 战役状态（2026-12-01T21:20Z，Boot #19–#21）

- **B.2 session/data-plane（核心）：PASS**——#140 T2a 下 T0/LCP 双向/PAP/IPCP
  （实际地址 10.70.0.100）、双向 5/5、字节计数；T2a 懒注册实测 Δ=4.0 µs；
  #140 自动加载路径快路径 5/5 消费（Boot #20）。
- **B.2 lifecycle：documented-divergence XG040G-PPP-LIFECYCLE-001**——
  T3 建立失败与已建立 client 移除**两阶段均复现** provider R-spin
  （Δstime +1530 / +578 每 3 s）、unit fd 不退役、无 `ppp_release`、
  pppN 残留、provider `/export` 超时；T2a 不是该楔死的修复。
- **T2a**：按厂商 REA 实施并实测生效（懒注册 + release reg_state 守卫），
  保留为官方对齐项；T2b/T2c/T2d/T1 仍未实施。
- 快路径异常归因：与早期 insmod 预载相关，非 T2a；自动加载路径正常。
- 实例 **Boot #21 / #140** 运行；锁 **FREE**；收口波（战役记录 + P-table +
  handoff 重写）可继续。

## Boot #22 备注（#140 / wp12n T2a 懒注册 + stats reg_state 守卫）

- 时间线（UTC）：`D0 01` 31 s（`console_bytes_during_off=0`）→ `D0 00` →
  AN758X> → PHY10 `1fb5f01c=00a51840` / `1fb5b208=00000000` →
  `Bytes transferred = 127324527` → `bootm`；串口
  `/home/free/real/wp11/wp12n-boot22.log` 67,403 B sha256
  `b8f5c6c1…`（副本 `board16_wp12n/logs/serial_boot22_copy.log`）；
  banner #140、imq 24、无 ppp netdev 残留、`write-sect 0/0`、
  free-memory 232.8 MiB。
- 模块身份：板侧 `ppp_generic.ko` = `8d580091571923bb89cbd9ab0d2e336f3a6b9e060a80cb44c72fdd3ebdbbfaa5`
  / 556,784 B（与构建一致）。
- G2 B.2 happy path（client 角色）：会话建立、实际地址 **10.70.0.102/32**、
  板→peer ping **5/5**（avg 885 µs）、peer→板 ping **5/5**（avg 942 µs）、
  `ppp0` rx_bytes **30 → 310** / tx_packets 9 → 14、`fp_dump` handlers=16。
- 归因补充：`t2_ppp_stats_*` 取自 `SIOCGPPPSTATS`，值与 sysfs 表面一致。
- 清理：测试对象全清；`write-sect 0/0`；无 crash。

## Boot #23 备注（#140 / G4 server 角色 + OOM 事故 + 插桩 G3 准备）

- 时间线（UTC）：同驱动，TFTP **127324527** → `bootm`；串口
  `/home/free/real/wp11/wp12n-boot23.log` 69,305 B sha256
  `655cfc574760b4aaef943c21338c51ff754da0f1d718ffcd9824627334a9e37d`；
  实时续捕 `/home/free/real/wp11/wp12n-boot23b.log` 637,336 B sha256
  `83433e02a0fd4e0cb3eba7351272526dba49ae0bc4f694f390d36a6d77deb5f9`。
- G4（server 角色，官方 pppoe-server）判读修正（`40_server/g4_corrected.json`）：
  `G4_board_server_running` 首轮 FAIL 为**解析假信号**（RouterOS
  `print detail` 不打印默认值 `disabled=no`，实测 `/ip dhcp-server print
  detail`、`/interface print detail where name=ether3` 同样不打印）；
  `G4_reg_state_after_ncp_up` **N/A + VACUOUS**（profile=default 无地址池，
  未到 NCP-up；且 `kprobe_events` 空，探针未 arm）；`G4_serial_no_panic`
  **VACUOUS**（脚本扫的是 Boot #22 日志，窗口为空），以 dmesg 全零替代；
  `G4_session_reached_ppp` **PASS**（caller-id `02:DE:AD:BE:EF:07`、
  session-id `0x81000000`）。
- **G4c 取代运行（决定性）**：profile `xg-b23c`
  （local 10.70.0.2 / remote 10.70.0.100）；`addr=10.70.0.100`；
  次序 `first_snpmode 2255.907312` → `register_netdevice 2255.907320`
  （**Δ=8 µs**，与 client 角色 4 µs 同量级）→ 首个入向 PPPoE 帧
  `2257.206607`（+1.30 s）。**官方 server 在 SNPMODE 后才注册 netdev，
  T2a 懒注册在 server 角色同样成立**。计数 `ppp_ioctl=11`、
  `register_netdevice=1`、`ppp_release=0`、`pppoe_rcv_core=15`、
  `ppp_input=15`、`nonmp=0`。
- **OOM 事故（我方 harness 缺陷，非 wp12n）**：`g4c_server_order_b23.py`
  写入 `echo 20480 > buffer_size_kb`（20 MB × 4 CPU ≈ 80 MB，板子仅
  ~90 MB free）→ **44 次 oom-killer 调用、42 次击杀**；首个失败栈为
  `tracing_entries_write → ring_buffer_resize → __rb_allocate_pages →
  warn_alloc`（证明触发源）。**无 panic/Oops/unable/nonmp，write-sect 保持
  0/0**；`events/kprobes/enable=0; tracing_on=0; buffer_size_kb=1408`
  后 MemFree 回到 ~89 MB，uptime 连续。事后实例路由进程 respawn-loop、
  `/export terse` 超时，故断电转 Boot #24。证据 `40_server/oom_incident.json`。
- G3 phase1（Boot #23 内）：探针 16/16 布设 PASS；A 组 T3 负向
  **PASS**（peer `PAP AuthNak` + provider CLI 退化 + `ppp_release=0`）；
  C 组 `unit_close=0`、`ppp_release=0` → **不证伪**。B 组本窗口
  `pppoe_release=1 / unregister=1 / disconnect=1`，但那来自**错误口令
  client 的失败路径**，不是官方 CLI 移除已建立 client，**不构成 B 组证据**。

## Boot #24 备注（#140 / 干净恢复 + 楔死现场活体签名 + P-42 决定性证据）

- 时间线（UTC）：`D0 01` 31 s → `D0 00` → TFTP **127324527** → `bootm`；
  串口 `/home/free/real/wp11/wp12n-boot24.log` 107,436 B sha256
  `3e00ab50236243ff71f3fc87adaef230e07d9da0ee06c9e1bb3944b7b0ece55d`
  （副本 `board16_wp12n/logs/wp12n-boot24-serial.log`）。
- G1 首轮 9/12，两处判据缺陷（已修正）：`modules_18of18` 的硬编码
  18 名清单与本构建不符（实际 insmod 名 `portinfo` 对应 `.ko` 名
  `portinfo_eth5`；`imq` 由 daemon 延迟加载）；`mgmt_ping_3of3` 在新启动
  实例上未先加 192.168.70.1/24 拓扑。修正后（Boot #25）12/12 PASS。
- **G3 phase2 首轮失败根因（三处 harness 缺陷）**：
  1. **tracefs 未挂载**——`/sys/kernel/tracing` 是空目录，
     `kprobe_events`/`tracing_on` 均不存在，所有探针写入落空、计数全 0；
  2. `dbgsh` 以 `echo D_BEGIN; …; echo D_END` 包裹，多行 `for … done`
     被截断；
  3. pppoe-client 即使 `disabled=no` 也创建为 disabled（两次复现），
     必须显式 `enable` 并校验。
- **楔死现场活体签名（P-42 决定性证据，`30_pppoe/w24_live_spin_signature.json`）**：
  官方 CLI remove 已建立 client 后，provider daemon（pid 1276）：
  `/proc/1276/stat` 3.2 s 内 `stime +281 / utime +22` tick（**93% 内核态**）、
  state **R**、单线程；
  `raw_syscalls:sys_enter`（`common_pid==1276`）1.0 s **21,216 次，NR 175
  = `ppoll`**，参数 `(2, f7d39704, 0, 8, …)`；
  `sys_exit` 0.5 s **51,287 次全部 `NR 175 = 0`**（超时、零 fd 就绪，
  立即重新 arm → 紧忙等）；
  `kprobe ppp_poll` 2.0 s **0 命中**，同期阳性对照 `kprobe do_sys_poll`
  1.0 s **62 命中**（机制有效）；
  `kprobe ppp_release` 2.0 s **0 命中**；
  fd 8/11 → `/ros/dev/ppp`（unit fd）全程保留。
  **判读**：事件循环紧忙等 `ppoll` 且 **unit fd 从未进入 poll 集合**，
  故 unit fd 永不 read/close，`ppp_release` 永不发生 → 候选 1 的
  用户态半环**成立**；证伪分支（close(unit fd) 且随后 `ppp_release`）
  未出现。
- 板子管理面（192.168.50.136）在楔死期仍可用（22/2222 开放），
  但 `/ppp active print`、`/ip address print` 超时——PPP 子系统级楔死。
  **注意：测试拓扑地址 192.168.70.1 的 ICMP 由网关代答，不能用作
  板子存活判据。**

## Boot #25 备注（#140 / G1 修正 + G3 B/C 组闭环 PASS）

- 时间线（UTC）：`D0 01` 31 s → `D0 00` → AN758X> → PHY10 ok →
  `Bytes transferred = 127324527` → `bootm` → drain 330 s；串口
  `/tmp/wp12n-boot25b.log`（容器内）→ 固化
  `board16_wp12n/logs/wp12n-boot25-serial.log` 68,972 B sha256
  `f78f583d705bb03c70ac43f2219fa01b4a72113a67ce4a994854f598379b9642`。
  注：首次尝试因我方 `setsid cat /dev/ttyACM1` 采集器抢占串口导致
  `prompt=0`，停掉采集器后重跑成功（全过程断电 ≥31 s）。
- **G1：12/12 PASS**（`10_boot_verify/b25_verify_result.json` +
  `b25_modules_fix.json`）：#140 banner、串口 0 Oops/panic/OOM、
  `ppp_generic.ko` = `8d580091…`、imq 24、无 ppp netdev、
  `write-sect 0/0`、free-memory 232.7 MiB、export 基线、
  拓扑加入后 mgmt ping 3/3、dmesg 无 crash；
  **模块判据修正为「ros.insmod 清单全部 Live（含别名 portinfo→portinfo_eth5）
  + 12 s 重试窗口」→ PASS（19 个 Live）**。
- **G3 B 组：PASS（`30_pppoe/p2b25_verdict.json`）**——官方 CLI 移除
  已建立 client（会话已达 10.70.0.100/32），kprobe 时序：
  `file_close_fd fd=10 @405.364476` → `pppoe_release @405.364485（+9 µs）`
  → `ppp_unregister_channel @405.364491（+6 µs）` →
  `ppp_disconnect_channel @405.364495（+4 µs）`，全链 **19 µs**；
  socket fd 退役（fd 10 原为 `socket:[3056]`，关闭后号码被
  `/ros/dev/log244` 复用，故按 fd 号比较会误判为「未退役」，
  以 kprobe 为准）；**unit fd 8/11 全程保留** `/ros/dev/ppp`。
- **G3 C 组：不证伪（候选 1 成立）**——`file_close_fd` 共 2 次
  （fd 10 = 会话 socket、fd 13 不在任何快照中），**unit fd close = 0**、
  `ppp_release = 0`；证伪分支未出现。
- 楔死复现（第二次干净启动）：remove 后 daemon pid 1291 state **R**、
  `stime +420 / utime +29`、`/ppp active print` **51.23 s 超时**、
  残留 `ppp0`——与 Boot #24 活体签名一致，**XG040G-PPP-LIFECYCLE-001
  在两次独立启动上稳定复现**。
- 收尾（`90_cleanup/b25_closeout.json`，9/9 PASS）：非 PPP CLI 回归
  （identity/ethernet/ip settings/route/logging/interface 全 <3–8 s）；
  探针清空（`kprobe_events` 0 B、`tracing_on=0`）；拓扑与 client 移除；
  `write-sect 0/0`；`/export terse` 对基线 **0 增 0 删**；dmesg 无 crash。
- 终态：板子**断电**（relay `C0 01` 由 `c1 00` → `c1 10`，保持 ≥32 s）。
- 遗留：`imq`/`traffic_gen` 由 daemon 延迟加载，G1 首采时可能尚未 Live
  （已用重试窗口覆盖）；`ppp_release=0` 为候选 1 的预期结果，
  非缺陷。

## 战役状态（2026-12-02T18:00Z，Boot #22–#25）

- **P-42（候选 1）：CONFIRMED**——fd 级 kprobe 在两次独立启动上给出
  一致结论：事件循环紧忙等 `ppoll`（~10 万次/s、恒返回 0）、
  **unit fd 从不进入 poll 集合**（`ppp_poll=0`，阳性对照 62 命中）、
  unit fd 永不 close、`ppp_release=0`、fd 永留。B 组移除链
  （`pppoe_release → ppp_unregister_channel → ppp_disconnect_channel`）
  在 19 µs 内完整成立，socket fd 退役、unit fd 保留。
- **wp12n 真机回归：PASS**——G1 12/12；G2 happy path（Boot #22）
  双向 ping 5/5 + 字节计数增长；G4c server 角色 SNPMODE→register Δ=8 µs；
  全程 0 panic/Oops，`write-sect` 恒 0/0。
- **XG040G-PPP-LIFECYCLE-001**：Boot #24 与 #25 两次复现，
  活体签名已固定（见上）；T2a 不是该楔死的修复（与 Boot #19–#21 结论一致）。
- **事故记录**：Boot #23 OOM 系我方脚本写 `buffer_size_kb=20480` 所致
  （44 次 oom-killer、42 击杀），非 wp12n 缺陷；已修正为禁止写
  `buffer_size_kb`，后续 boot 未再发生。
- 实例 **Boot #25 断电保持**；锁已释放；证据树
  `$S/board16_wp12n/`（`00_preflight`、`10_boot_verify`、`30_pppoe`、
  `40_server`、`90_cleanup`、`logs`、`tools`）。

## Boot #26–#33 备注（#140 / wp12y：组合镜像、-be/-mem 归因、G5 PASS、G6 硬挂）

- 时间线（UTC 2026-12-02T18:38Z – 2026-12-02T21:49Z）：8 次启动，全程
  RAM-only（`write-sect` 恒 0/0），无 `saveenv`/NAND 写入；单飞锁保持。
- **镜像**（`/srv/tftp/xg-md/`，仅 3 个新增文件；505→508、0 删除/0 变更）：
  - 组合 `xg-md-fwdfast-p0-wp12y.itb` = `7c93240f…` / 127,338,591 B
    （新 `en7581_fp.ko` `2d91ac48…` + 补丁 `.mem` `5a566ab8…`）
  - `-be` `xg-md-fwdfast-p0-wp12y-be.itb` = `5a8f5489…` / 127,338,595 B
    （仅新模块，官方 `.mem` `77810ccc…`）
  - `-mem` `xg-md-fwdfast-p0-wp12y-mem.itb` = `04ed9eb1…` / 127,324,531 B
    （仅补丁 `.mem`，旧模块 `09cd90f9…`）
- **Boot #26/#27（组合镜像）**：G1 30/33、27/33；均在
  `/export terse` 阶段失联（返回空、dt≈66 s，随后 ping 失败；
  #27 失联前资源打印 uptime 已达 5m21s ⇒ 非固定时间点）；
  组合镜像判定 **不可用**。
- **Boot #28（`-be`）：G1 34/34 PASS + G5 28/28 PASS**。G5 要点：
  经官方 surface `0x89FE sub 8` 播种学习后，sub-11 映射路径返回真实
  ATU 数据（`port=4=lan4`、MAC `12:83:18:64:a3:50`、`word6=0x100`、
  `loc=2` 动态、vid echo 一致）；key 故障 errno=22；回归
  `0x89fa/0x89f0/0x89f1/sub9/sub4` 全 ret=0；miss 对照干净；0 crash；
  探针已删、学习已恢复关闭。稳定运行 69 min（uptime 4136 s）。
- **Boot #29/#30（`-mem`）**：G1 30/33（relay 空、export 空、ping 空）；
  #29 uptime≈166 s、#30 uptime≈167 s 后 CLI 死、export 36 s 空、
  随后 ping 失败。旧模块无 `fdb_get` 槽 ⇒ sub-11 为静默 no-op（已由
  `readelf -sW` 证实）。
- **Boot #31（`-mem`）**：登录成功（uptime 747 s）；Music 菜单**真的
  可用**：`acl add`、`egress-vlan-tag add vlan-id=10` 均成功（空输出），
  `acl print` 显示真实条目（`table=ingress action=forward`），
  `egress-vlan-tag print` 含 `#0 VLAN-ID 10 lan3/lan4` 及动态条目；
  S1 7 条命令 0.15–0.17 s 正常。随后 `unicast-fdb print` 21 s 无 prompt
  → 板子硬挂（ping 100% 丢包、dbgsh 无路由），串口此后全静默，
  SoC 看门狗复位到 U-Boot。**真机有 switch1（MediaTek-MT7531AE）**，
  故 add 成功而非 QEMU 的 `failure: no such switch`。
- **Boot #32（`-be`，清理）**：`write-sect 0/0`；`/export terse` 对 #28
  基线 **0 增 0 删**（2.6 s / 791 B）；`acl print` = `bad command name acl`
  （官方 `.mem` 下 Music 不可达，无残留）；0 crash/OOM；终态存活。
- **Boot #33（`-mem`，归因专用；串口采集 900 s 全程）**：S1 前后
  **逐字节一致 PASS**；uptime 57 s 执行 `unicast-fdb print` →
  66 s 无 prompt → 串口**全静默**（无 oops/panic/BUG/soft lockup）→
  SoC 看门狗复位（日志第 1281 行第二个 U-Boot banner）。**2/2 确定性
  复现**，且 #31 存活 747 s 才触发 ⇒ 非固定时间复位，
  `unicast-fdb print` 是确定性触发点；挂死点在内核侧（用户态无法产生
  「串口全静默+看门狗复位」），嫌疑在 `0x89FE` 其它子命令或
  `switch_nl` 之外的芯片访问路径（旧模块无 `dump`/`dump2`/`fdb_get` 槽）。
- **G6 判定：未通过（结构性阻塞）**。已证：Music 菜单挂载、print 成功、
  S1 字节一致；阻塞：`unicast-fdb print` 硬挂。按安全门停止，
  证据固化于 `board17_wp12y/14_boot31_g6adds/`（`LOCKUP_NOTE.txt`、
  `serial_boot31_copy.log`）与 `16_boot33_hangattr/`
  （`hangattr_result.json`、`serial_boot33_copy.log`）。
- **学习默认关闭**（结构性发现）：`gsw_dsa_common_half()` 与
  `gsw_ffsw_half()` 对所有端口置 `SA_DIS`；`G0_PORT_VID_DEF=0`；
  `PPBV1` 仅在 `vlan_filtering` 下编程而官方 `set_vlan_opts` 为桩 ⇒
  硬件 PVID 恒 0 ⇒ 学习条目 CVID 恒 0 ⇒ 精确 vid=1 查询结构上不可能
  命中；G5 必须先经 `0x89FE sub 8` 播种。
- 收尾：测试对象仅 #31 的 `acl`/`egress-vlan-tag` 条目（仅存 RAM，
  随硬挂/断电消失）；#32 复核无残留；凭据扫描 0 命中；
  `SHA256SUMS.board17_wp12y` 自校验；单飞锁已释放。
- 终态：板子**断电保持**（relay `C0 01` 由 `c1 00` → `c1 10`，≥32 s；
  ping 100% 丢包；驱动进程 0）。
- 证据树：`$S/board17_wp12y/`（`00_preflight`、`10_boot_verify`、
  `11_attrib_b27`、`11_attrib_b28`、`11_attrib_b29`、`12_boot30_g6`、
  `14_boot31_g6adds`、`15_boot32_be_cleanup`、`16_boot33_hangattr`、
  `build`、`tools`、`logs`）。

---

## Boot #34 备注（2026-12-03，子代理 F6，wp12z2 H1 修复真机复核）

- **目的**：在真硅上验证 H1 修复（`en7581_fp` 后端 `gsw_valid_off()` 拒绝 `0x6000–0x60ff`，模块参数 `block_music_win` 默认 on）是否闭环 `unicast-fdb print` 确定性硬挂（Boot #31/#33 两次复现）。
- **镜像**：`-mem`（Lever B 补丁 `.mem` `5a566ab8…`）**且**换装修复件 `en7581_fp.ko` `21435a37…`；FIT `xg-md-fwdfast-p0-wp12z2-mem.itb` = `ce8c4095…`，127,341,147 B（TFTP 实传同值）；initrd `84b0f599…`；断电 32 s；relay pre `c1 10`。
- **时间**（UTC）：03:09:14 → 03:14:13。
- **G1（PASS，39/39）**：`#140` banner；20 模块 Live；板侧 `en7581_fp.ko` = `21435a37…`/1,211,736 B；`block_music_win` 默认 `Y`；`.mem` = `5a566ab8…`；0 unknown symbol/enoexec/oops/panic/OOM；**write-sect 0/0**；Lever B Music 菜单可达；真机 `switch1 MediaTek-MT7531AE`。
- **G2（PASS，本波核心门）**：`/interface ethernet switch unicast-fdb print` **秒级返回空列表**（uptime 39.75→41.62 s，后续 `/system resource print` 正常）；串口 40.324–40.386 s **10 条 `music-window reg 0x6020 rejected (absent on EN7581)`**（1000 次轮询首读即 -EINVAL）；0 crash。对比 #31/#33：21 s/66 s 无 prompt → 失联 → 串口静默 → 看门狗复位。**硬挂不再复现。**
- **G3（PASS，12/12 重算 + 24 项原始 PASS）**：`0x89FE sub 11` 真实 ATU 命中 `port=4(lan4)` / MAC `12:83:18:64:a3:50` / `word6=0x100` / `loc=2` / 动态；key-fault `-EINVAL`（slot taken）；回归 `0x89fa/0x89f0/0x89f1/sub9/sub4` 全 ret=0；miss 对照干净；守卫未误伤 ATU 窗口 `0x600–0x60c`。
- **G4（PASS，证伪成立）**：sysfs 写 `block_music_win=0`（读回 `N`，无需重载）后同一命令 **76.15 s 无 prompt**、TCP22+ping 双失联、串口窗口 **0 条** reject → `AN7581DRAMC` + 第二个 `U-Boot 2025.01` banner（SoC 看门狗复位，与 #33 同型）。**根因归因正确。**
- **G5（清理）**：板子**断电保持**（relay `C0 01` = `c1 10`，≥32 s，ping 100% 丢包）；单飞锁 `LOCK_FREE`（flight 退出后独立复核）；`/export terse` **2.0 s / 791 B 对 Boot #28 基线 0 增 0 删**（该镜像此前会挂的路径本波正常）；write-sect 断电前最后采集 **0/0**；探针 `/tmp/wp12y_atu`、`/tmp/wp12y_learn` 已删；未创建 Music 对象；凭据扫描 **0 命中**。
- **异常留证**：`b18_g2.py`/`b18_g3.py` 汇总行 `NameError: k`（检查项全部跑完后才崩，JSON 未落盘）→ `tools/b18_reparse.py` 从同一批证据重算（G2 7/7、G3 12/12）；`b18_cleanup.py` 3 条自检 FAIL 为共享 flock/进程组的口径缺陷，flight 退出后独立复核全 PASS。均为脚本缺陷，不影响任何门的数据。
- **串口**：`/home/free/real/wp11/wp12y-boot34-h1.log`（89,896 B，sha256 `78e5d501…`）；副本 `board18_wp12z2/10_boot34_g1/serial_boot34_copy.log`、`90_cleanup/serial_boot34_final.log`。
- **证据树**：`$S/board18_wp12z2/`（`00_preflight`、`10_boot34_g1`、`20_boot34_g2`、`30_boot34_g3`、`40_boot34_g4`、`90_cleanup`、`build`、`logs`、`tools`）；报告 `wp12z2_board34_report.md`；`SHA256SUMS.board18` 自校验。
- **终态**：板子**断电**（`c1 10`，≥32 s）；单飞锁释放；零 git（R-09）；`write-sect 0/0`、export 0/0。
- **遗留**：① `block_music_win` 为 0644 可写，误写 0 会恢复裸下发（建议正式交付改 0444/init 锁定，待证）；② Music 数据面（`acl add` 落芯片槽）仍需 S-9 后端 + S-1 修订，不在本波范围；③ `/export terse` 恢复正常的归因未做专项（假设/待证）。

---

## Boot #35 备注（2026-12-03，子代理 N2，wp12merge 合并件上板；第一次）

- **目的**：把五特性合并生产件 `en7581_fp.ko` `7138491c…`（1,287,776 B）换入 `-mem`（Lever B `.mem` `5a566ab8…`）镜像，RAM-only 上板验证 C8/C3/C1/C2/C4 与扩宽后的 Port 6 SGMII 守卫（0x6000–0x61ff）。
- **镜像**：`xg-md-fwdfast-p0-wp12merge-mem.itb` = **`f8e637a307a30aa9124a2d741cdd06fe453b6858decbc4749687324e3560a4e0`**，127,417,191 B（TFTP 实传同值）；initrd `8a0da186…`/110,180,972 B（仅 `ros/en7581_fp.ko` 一个成员差异）；断电 32 s；relay pre `c1 10`。
- **时间**（UTC）：09:11:47 → 09:16:06。
- **G1（PASS）**：`#140` banner；20 模块 Live；板侧 `en7581_fp.ko` = `7138491c…`/1,287,776 B；`block_music_win=Y`、`probe_write_enable=N`、`probe_radius=Y`；`.mem` = `5a566ab8…`；debugfs `en7581_gsw/probe` 在；0 unknown symbol/enoexec/oops/panic/OOM；write-sect **0/0**；`switch1 MediaTek-MT7531AE`。
- **G2（PASS，36/36）**：`unicast-fdb print` **0.15 s 返回空**（H1 修复保持）；五个官方 print 正常；`0x89FE sub-11` 真实 ATU 命中 `port=4(lan4)`/`12:83:18:64:a3:50`；`wp12v_ioctl` PROBE_RC=0 + PASS_SLOT_TAKEN；`/export terse` 3.4 s/791 B 对 #28 **0/0**；20 条 Port 6 reject；0 crash。
- **G3（部分）**：0x7ffc=`0x75300000`、0x4000/0x1040=`0xdeadbeef`、0x10e0=`0x00000118`；0x6100/0x6110 均 -EINVAL 且零寄存器访问；写 -EPERM 已验证。
- **新发现（G3 附加检查）**：单次 `readl 0x6200` **挂死 AXI 总线** → 看门狗复位回 U-Boot（`AN7581DRAMC` + 第二个 `U-Boot 2025.01`），窗口内 0 oops/panic。0x6200 在守卫域（0x6000–0x61ff）之外。详见 `board19_wp12merge/wp12merge_boot35_hang_0x6200.md`。
- **G4（安全 STOP）**：首触读时板已挂 → rc=30 STOP，**未发任何写**。
- **收尾（PASS）**：断电 `D0 01` = `c1 10`，32 s，ping 100% 丢包；锁释放（verify_exit 全 PASS）。
- **串口**：`board19_wp12merge/35_hang_0x6200/serial_full.log`，86,677 B，sha256 `ff0bbc64…`；副本 `logs/serial_boot35_attempt1.log`。

---

## Boot #36 备注（2026-12-03，子代理 N2，wp12merge 合并件上板；第二次，最终）

- **目的**：同 Boot #35，修正检查谓词、移除 G3 的 0x6200 探针、把 0x6200 移到整轮最后（G8），G4 增加 `0xdeadbeef` 安全门。
- **镜像**：同 Boot #35（`f8e637a3…`，127,417,191 B；initrd `8a0da186…`）。
- **时间**（UTC）：09:21:44 → 09:27:22。
- **G1（PASS）**：同 Boot #35 的 32 项实质检查全过；4 条驱动 EV 行时序自检由 `b19_recheck_ev.py` 重算 **4/4 PASS**。
- **G2（PASS，36/36）**：同 Boot #35（unicast-fdb 0.15 s 空、ATU 命中、export 0/0、20 reject）。
- **G3（PASS，重算）**：0x7ffc=`0x75300000`、0x10e0=`0x00000118`（BC=0x18）、**0x6100/0x6110 -EINVAL 且零寄存器访问**、param=0 写 -EPERM、param=1 写 Port 6 仍 -EINVAL。
- **G4（PASS）**：0x1240 首触=`0x00000000`（已解码）；0x89F2 1000 kbps → ERLCR **`0x00fa878f`**（逐位一致）；清零 EN=0；官方 `egress-rate=1M` → 同 `0x00fa878f`、清零回 0；`ingress-rate` 不动 ERLCR；100 B ping 5/5；终值 0。
- **G5（PASS）**：0x89F5 master（CFC EN=1/mon=lan4 + PCR2 RX_MIR）、port（PCR2 TX_MIR）、删除清位；**lan4 作源**成功（CFC mon=3、PCR4 RX_MIR、板存活 + ping 3/3）；全部回滚；官方 CLI 路径接受并清 CFC。
- **G6（PASS，EXERCISED 22/22）**：官方 `bridge mdb add` → ATU `port=2(lan2)`/`static=1`/`loc=380`；删除即消；MFC=`0x40404000`；桥/端口/mdb 全清。
- **G7（PASS，重算）**：48 具名计数器（含全部 C3 名）；lan2 `tx unicast +30`、lan3 `rx unicast +30`/`rx byte +47072`；静默负向对照全 0；`tx byte` 按设计不发布。
- **G8（CONFIRMED HANG）**：单读 0x6200 不返回 → 看门狗复位回 U-Boot（第二次复现），0 oops/panic；安排在整轮最后，安全。
- **收尾（PASS）**：G8 前采集 write-sect **0/0**、export 3.3 s/867 B；全部测试对象删除；relay `c1 10` 断电 32 s；ping 100% 丢包；锁 `LOCK_FREE`（verify_exit 全 PASS）；凭据扫描 **0 命中**。
- **1 行配置残留（如实登记）**：`/interface ethernet switch port set lan2 egress-rate=0bps ingress-rate=0bps`——G4 用官方 CLI 做方向实测时原生 `set` 写入，设回 0bps 仍保留；仅 RAM，断电消失；`write-sect 0/0`。
- **串口**：`/home/free/real/wp11/wp12merge-boot35.log`，131,385 B，sha256 `381cfb3c…`。
- **证据树**：`$S/board19_wp12merge/`（`00_preflight`、`10_g1`、`20_g2`、`30_g3`、`35_hang_0x6200`、`40_g4`、`50_g5`、`60_g6`、`70_g7`、`80_g8`、`90_cleanup`、`build`、`logs`、`tools`）；报告 `wp12merge_board35_report.md`；`SHA256SUMS.board19` 自校验。
- **终态**：板子**断电**（`c1 10`，32 s）；单飞锁释放；零 git（R-09）；`write-sect 0/0`。
- **遗留**：① 0x6200–0x6fff 为未验证空洞，禁止板级触碰（新约束）；② G6 的多成员并集与 MROUTER/querier 维度仅 QEMU 覆盖，真硅未驱动；③ export 1 行残留（RAM，断电消失）；④ `tx byte` 按设计不发布（非缺陷）。

---

## Boot #37 备注（2026-12-03，子代理 Q1，wp12q1 扩展守卫 0x6000–0x6fff；两次 boot）

- **目的**：按 wp12ap R2 裁定，把守卫从 0x6000–0x61ff 扩到 **0x6000–0x6fff**（Port 6 SGMII + 未解码洞），在真硅上证明 (a) 0x6200/0x6800/0x6fff 单读被零访问拒绝且板子不挂；(b) SYS 块 0x7000/0x701c/0x7ffc 不受影响；(c) secmap `0x6800+n*0x10` 计算族在 variant 39 不可达。
- **源码**：`$R/en7581_fp` + `wp12p3_fdb_delete_backend.patch`（`30f88f5e`）+ `wp12p4_write_guards.patch`（`3ddae2d4`）+ `wp12c5_fdb_dump.patch`（`79f9334f`）→ 并集哈希与 wp12ao §0.4 逐字节一致；再改 `EN7581_GSW_MUSIC_WIN_END` `0x61ff`→`0x6fff`（+注释/日志文本 "Port 6 SGMII + undecoded hole"）。独立补丁 `$S/switch/patches/wp12q1_guard_to_6fff.patch`（`ebe557ba…`，往返验证一致）。
- **ko**：`$R/en7581_fp_work_q1/en7581_fp.ko` = **`0c9553e543f7a0612aa6c44cba204624a2d55a0b42cfa66b03a83c2081825f5c`**，1,312,240 B；5 个 module_param；零 EXPORT_SYMBOL 新增；`Module.symvers` 保持 `8d6da9db…`。
- **QEMU 先验（S-5）**：统一 gate `wp12merge_gate.ko` `44274f03…`（并集源 + p4 + c5 + 新增 Q1 gate）→ `M1=34/0 M3=12/0 M4=47/0 M5=11/0 M6=11/0 M7=9/0`、`P4=23/0`、`Q1=34/0`、**0 Oops**；用户态 `wp12q1_probe` 12/12、`wp12p4_probe` 8/8；生产 ko `MODE=prod` 加载正常。
- **镜像**：`xg-md-fwdfast-p0-wp12q1-mem.itb` = **`926613ed78c62fd6b9d4b54edc4ddc56c49a0e781417674388a66f393bd917d6`**，127,441,651 B（TFTP 实传同值）；initrd `2674eebd…`/110,205,436 B，**仅 `ros/en7581_fp.ko` 1 个成员差异**；`.mem` 保持 `5a566ab8…`；断电 32 s；relay pre `c1 10`。
- **Boot #37-1**（UTC 10:51:16Z）：G1 **39/39**、G2 **36/36**；G3 返回 30，原因是 3 条写路径检查的**脚本谓词缺陷**（洞内写被 `gsw_valid_off` 先行拒绝 → -EINVAL 而非 -EPERM；`probe.c param` 返回写入字节数而非 0），读路径 25 项全过；按 stop 规则自动清理断电（PASS）。**非板级失败**。
- **Boot #37-2**（UTC 10:57:17Z → 11:01:05Z，最终轮）：
  - **G1 PASS 39/39**：`#140`；模块全 Live；板侧 ko=`0c9553e5…`/1,312,240 B；五参数默认 Y/N/Y/Y/Y；`.mem`=`5a566ab8…`；write-sect **0/0**；`switch1 MediaTek-MT7531AE`。
  - **G2 PASS 36/36**：`unicast-fdb print` **0.17 s 空**；五打印正常；`0x89FE sub-11` ATU 命中 port=4/lan4、MAC `12:83:18:64:a3:50`、static=0；`wp12v_ioctl` PROBE_RC=0；export 3.4 s/791 B 对 #28 **0/0**；20 条 `0x6020/0x6040` reject（官方 ufdb 家族）。
  - **G3 PASS 36/36（核心门）**：**0x6200/0x6800/0x6fff 均 -EINVAL、每条 1 条 reject 日志、0 次寄存器访问，板子存活**（Boot #35/#36 同一 0x6200 单读会挂死）；**0x7000=`0x00717fc0`、0x701c=`0x3af90028`、0x7ffc=`0x75300000`、0x5ffc=`0x00000000` 全部可读**；写 0x6200 即使 `probe_write_enable=Y` 仍 -EINVAL。
  - **G4 PASS（reparse）**：15 条 print 全正常；串口+整轮日志 `alloc num:`=0、`purge`=0、`write tpid`=0 → **SAFE_SECMAP_UNREACHABLE**。
  - **G5 PASS（reparse）**：8 条 Boot #34 菜单命令全秒回；窗口内 reject 10 条**全为 `0x6020`**，**0 条 ≥0x6200**；0 crash。
  - **G6 PASS**：write-sect **0/0**；export **0/0**；对象 0 残留；relay `c1 10` 断电 32 s；ping 100% 丢包；锁 `LOCK_FREE`；驱动进程 0。
- **串口**：`/home/free/real/wp11/wp12q1-boot37.log`，109,558 B，sha256 **`1230c0fb0a090d4f97d7a09ad9a3429909074e7fcd14b283907d236a3324db20`**。
- **证据树**：`$S/board20_wp12q1/`（`00_preflight`、`10_g1`、`20_g2`、`30_g3`、`40_g4`、`50_g5`、`90_cleanup`、`build`、`logs`、`tools`）；报告 `wp12q1_board37_report.md`；`SHA256SUMS.board20`（155 条，自校验 155/155 OK）。
- **终态**：板子**断电**（`c1 10`，≥32 s）；单飞锁释放；零 git（R-09）；`write-sect 0/0`、export 0/0。
- **结论**：**扩展守卫在真硅上成立且边界精确，对官方路径已证明足够**。遗留：① 守卫为软件层，`block_music_win=0` 仅加载期可清（0444），运维约束「禁止板级触碰 0x6000–0x6fff」保留为第二道防线；② 0x6200 以上的硅片解码上界仍未实测（守卫已覆盖整段，无需再测）；③ G3/G4/G5 首轮谓词缺陷已按原始证据 reparse 闭环（脚本缺陷，非板级/模块缺陷）。

---

## Boot #38 备注（2026-12-03，板级子代理，WP12c38 最终并集镜像；C5/C6/C19 三特性门；四次启动）

- **目的**：在最终并集镜像（work_lag `en7581_fp.ko` `ed6d7b80…`/1,348,800 B + C6 `switch.ko` `678f0e0d…`/549,336 B）上，以官方 CLI 验证 C5（debugfs ATU 全表 dump）、C6（bridge host add/remove → ATU 条目出现/消失）、C19（/interface/bonding lan3+lan4 → PTGC0=0x4311 → 拆除回 0x1012）。
- **镜像**：`xg-md-fwdfast-p0-wp12c38-mem.itb` = **`d0a31489dc30c0c2e279deda7a9633280f5f7e7402b35a0cb721f7edf1484599`**，127,478,375 B（TFTP 实传同值）；initrd `7bf2edfe…`/110,242,156 B；`.mem` `5a566ab8…`；断电 32 s；relay pre `c1 10`。
- **轮次**：#38-1（G1 长命令捕获中断=脚本缺陷，安全断电）、#38-2（G1 首行提示符粘连=解析缺陷，安全断电）、**#38-3 最终**（G1–G4 PASS、G5 FAIL、G6 PASS）、#38-4（C19 诊断，非验收）。
- **G0（PASS）**：preflight 20/20；relay `C0 01`→13 B `c110…`；断电 32 s 串口 0 B；TFTP 127,478,375 B；PHY10 回读 OK。
- **G1（PASS 56/56）**：#140；板侧 `en7581_fp.ko`=`ed6d7b80…`/1,348,800 B、`switch.ko`=`678f0e0d…`/549,336 B；8 参数正确（`block_music_win`=Y/0444、`block_aclq_win`=Y/0444、`block_qos_win`=Y/0444、`lag_enable`=Y、pair 3/4）；`LAG ready (group 0 pair 3+4, notifier up)`；`.mem`=`5a566ab8…`；write-sect **0/0**；0 crash。
- **G2（PASS 36/36）**：`unicast-fdb print` 0.16 s 空；五打印正常；`0x89FE sub-11` ATU 命中 port=4/lan4、MAC `12:83:18:64:a3:50`、static=0；`wp12v_ioctl` rc=0；export 3.4 s/791 B 对 #28 **0/0**；20 条 `0x6020/0x6040` reject；0 crash。
- **G3 C6（PASS 34/34，真硅首次）**：`bridge host add mac-address=02:dd:57:38:c6:01 … interface=lan2` → ATU 快照 count 10→11，条目 `VID 1 port_mask 0x04 static 1`；`remove` → 回 count 10、条目消失；复做一轮成立；`0x89FE` 交叉 port=2；桥/端口/主机对象清理干净。
- **G4 C5（PASS 26/26）**：debugfs `en7581_gsw/atu` 三次 **43/43/44 ms**，`count=10 table=2048 truncated=0`，seq 递增；与 G3 一致；无 ATU search failed / soft lockup。
- **G5 C19（FAIL，阻断）**：官方 CLI 建 `bond38` 成功，但 stock 6.18 bonding 拒绝 enslave up 的 eth3/eth4（串口 `bond10: (slave eth3/eth4): Error: Device can not be enslaved while up`）；C19 后端未收到事件，PTGC0/1/2 恒 0。
  - **诊断 #38-4**：官方路径对 down 的 eth3 可 enslave（sysfs `bond9:eth3`；eth3 flags 0x1003→0x1002→0x1003），串口出现 `LAG member 3 present, waiting for the other member of pair 3/4`（notifier/core/backend 链路正常）；同窗对照 `0x10e0=0x118`、`0x7ffc=0x75300000` 正常，但 **0x100–0x120 全读 0，且写入文档复位值（PTHS/PTGC0/1/2/SPTC0）后读回仍全 0**。
  - **REA 证据**：官方 5.6.3 `bonding.ko`（`a316a3a9…`）`bond_enslave` @0x1033fc 对 up 从设备执行 `dev_close()` 后继续；stock 6.18 `bond_main.c:1914` 直接 `-EPERM`。→ 需内核 bonding 对齐补丁 + 重建镜像；PTGC 块需机制核实/改判据（可能只写、读恒 0）。
- **G6（PASS）**：对象全清；write-sect **0/0**；export **0/0**（791 B）；relay `c1 10` 断电 ≥32 s；ping 100% 丢包；锁释放；板子**断电**。
- **串口**：最终轮 `board21_wp12c38/logs/serial_boot38_attempt3.log`，109,641 B，sha256 **`e38d72becdb1cbb267c231adcdb9364ed7927856dd0711fdc88dec08e4bfd03b`**；诊断轮 `serial_boot38_diag.log`，82,768 B，sha256 **`ab1a40ef934811f5865987a0ad3d5deca50d44e6056e8065cc3bb49a2794a9d7`**；#38-1 `d30e39a5…`（74,191 B）、#38-2 `7be5e504…`（80,458 B）。
- **证据树**：`$S/board21_wp12c38/`（`10_g1`、`20_g2`、`30_g3`、`40_g4`、`50_g5`、`55_g5diag`、`90_cleanup`、`logs`、`tools`、`attempt1_boot38_1`、`attempt2_boot38_2`、`attempt3_boot38_3`）；报告 `wp12c38_board38_report.md`；REA 证据 `55_g5diag/rea_vendor_bond_enslave.md`；`SHA256SUMS.board21` 自校验。
- **遗留**：① C19 两项阻断（内核 bonding 行为偏差；EN7581 PTGC 块不可读写/不可观测）；② C5 硅上 `-ETIMEDOUT` 不可强制（有界性由墙钟 43 ms + 源码 2056 上限 + QEMU C5.7 三重证明）；③ 服务器操作事件：本 agent 过宽 `pgrep "python3 -"` 误杀另一会话 m3 QEMU 进程 PID 1194149（已在报告 §9 登记，后续清理只用精确 PID/专属模式）。
- **终态**：板卡**断电**（`c1 10`，32 s）；单飞锁释放；零 git（R-09）；`write-sect 0/0`、export 0/0。

---

## Boot #39 备注（2026-12-03，板级子代理，WP12c39，官方对齐 bonding.ko 上板；C19 分支探针；G5' 硬挂；四次启动）

- **目的**：把 Boot #38 并集镜像的 **唯一成员** `ros/lib/modules/6.18.60/.../bonding.ko` 从 stock `f52ec640…`/1,275,648 换成 wp12c19r S-1 官方对齐件 **`6b806fa7…`/1,280,080**（QEMU 已验证“up 从设备 dev_close 后继续”），在真硅上跑 G2 官方奇偶回归 + P0/P1/P2/P4 探针 + G5' C19 官方建链。
- **镜像**：`xg-md-fwdfast-p0-wp12c39-mem.itb` = **`606301b262acdc4fb582837574d3cb37627f3eefec8efe011e1c5f782a1c8ef7`**，**127,482,807 B**（服务器双份 + U-Boot `tftp_bytes` 三方同值）；initrd `21434cc4…`/110,246,588 B；成员差异**仅 bonding.ko**（`b18_verify`：`DIFF_MEMBERS=1`；fp=`ed6d7b80…`、switch=`678f0e0d…`、.mem=`5a566ab8…` 全同）；kernel/fdt 与 #38 逐字节相同；官方 5.6.3 bonding 未动（`a316a3a9…`/164,416）。
- **轮次**：#39-1（G1 尺寸谓词缺陷，60/61，安全断电）、#39-2（G1 61/61 PASS、G2 36/36 PASS、探针脚本崩溃、**G5' 硬挂**，断电）、#39-3（G1/G2 PASS、P1 中途脚本键缺陷、cleanup live PASS，断电）、**#39-4（探针-only 完成：P0/P1/P2/P4 全执行，终局 NameError 后 reparse；cleanup live PASS，断电）**。
- **G0（PASS 24/24）**：外部 flock holder 全程；断电 ping 100% 丢包；relay `C0 01`→`c1 10`；TFTP 127,482,807 B；PHY10 回读 OK；断电 32 s 串口 0 B。
- **G1（PASS 61/61，#39-3）**：`#140`；18 模块 Live（依赖序正确）；板侧 fp=`ed6d7b80…`/1,348,800、switch=`678f0e0d…`/549,336、**6.18.60 bonding=`6b806fa7…`/1,280,080**、5.6.3 bonding=`a316a3a9…`/164,416；8 参数正确（`block_music_win`/`block_aclq_win`/`block_qos_win`=Y 且 0444、`lag_enable`=Y、pair 3/4）；**`LAG ready (group 0 pair 3+4, notifier up)`**；`.mem`=`5a566ab8…`；write-sect **0/0**；0 crash。
- **G2（PASS 36/36，两次）**：`unicast-fdb print` 0.16 s 空；五打印正常；`0x89FE sub-11` 命中 lan4/`12:83:18:64:a3:50`；`wp12v_ioctl` rc=0；export 对 #28 **0/0**；20 条 `0x6020/0x6040` reject；0 crash。→ 官方对齐 bonding.ko 不破坏官方用户态路径。
- **P0/P1/P4（#39-4；PROPOSED 分支 C）**：P0 对照全过（`0x10e0=0x118`、`0x7ffc=0x75300000`、`0x1240=0`、`0x100–0x120` 九项全 0）；P1 六写全 `errno=0`、**六读回全 `0x00000000`**（分支 A 不成立）；P4 `r 0x00`=`0x0`（无鉴别力）；**P2 SKIPPED**：无外部 lan2 源（peer 在 ether3/GDM4，lan2↔lan3 物理短接，#10/#4 拓扑证据），B/C 歧义记录。探针脚本连续三次缺陷（dict 解包、`p1_` 键、终局未定义 `k`）已逐一登记；#39-4 原始逐访问文件完整并 reparse 重建 JSON。
- **G5'（FAIL，安全停，不重试）**：#39-2 中官方 `add name=bond-c19 slaves=lan3` 成功（kernel `bond9`、`LAG member 3 present, waiting for the other member of pair 3/4`、`eth3: link status definitely up`）；随后官方 `set slaves=lan3,lan4` 在活动管理口 lan4 上触发 `dev_close(eth4)` → **管理立即 100% 丢包** → **内核硬挂**：无 `eth4: bond add`、无 `LAG group 0 enabled`、无 `LAG group 0 disabled`、无第二 U-Boot banner；串口最后写入 **18:22:33Z**，最后内核行 `[138.164073]`；板卡不再 ping/TCP。按安全规则精确 PID 停止 G5 进程并断电 ≥32 s。**独立时序实验证明 interval scheduler 首跳=创建+interval，guard（1m30s）首跳前现场已静默 → 硬挂不是 guard remove 路径**；挂点在 dev_close 之后、上层链路通知之前，根因待 REA/QEMU 差分。G5 内的 under-bond 读数/官方 print/snapshot 日志随杀进程丢失，**未补造**。
- **G6（PASS，live）**：#39-4（及 #39-3）live 清理：对象 0 残留、write-sect **0/0**、export 对 #28 **0/0**、tmp 探针清除、relay `c1 10` 断电 ≥32 s、ping 100% 丢包。**如实登记**：#39-2 硬挂轮 cleanup 曾把 #39-1 的旧 export 当本轮证据（stale-export 缺陷，已修复）；本 ledger **不采纳**该轮 export 结论。
- **分支/定位（PROPOSED，交用户裁定）**：**A 不成立、默认 C**（P1 全零 + P2 不可执行；B/C 歧义保留）。声明：**“PTGC0=0x4311 read-back is NOT a failure criterion on this silicon; hardware LAG offload unavailable per probe evidence; software bonding is the official-parity delivery (official net never programs 0x100–0x120)”**；**附加新事实**：当前官方对齐 bonding.ko + 冻结 switch/C19 组合在活动管理口 lan4 上 enslave 会硬挂，故“软件 bonding 即官方奇偶交付”在配置面尚未安全闭环。
- **串口**：#39-2 硬挂 `deb20241a206bde3c0554d88de01433cde9a4d3cde6aaf4b9d676efd546683ac`（99,056 B）；#39-3 `e232c613…ca3b`（101,386 B）；#39-4 `5c98d77b…0fa6`（83,771 B）；#39-1 G1 时点 `a9441717…fe3d`（60,453 B）。
- **证据树**：`$S/board22_wp12c39/`（`00_preflight`、`10_g1`、`20_g2`、`30_probes`、`50_g5`、`90_cleanup`、`build`、`tools`、`attempt1_boot39_1`、`attempt2_boot39_2`、`attempt3_boot39_3`）；报告 `wp12c39_board39_report.md`；`SHA256SUMS.board22` 自校验。
- **终态**：板子**断电**（`c1 10`，≥32 s；ping 100% 丢包）；单飞锁释放；`Module.symvers`=`8d6da9db…`；零构建、零 git（R-09）；Windows 镜像树未写。
- **遗留/下一步**：① **REA** 官方 bond_enslave 的 `dev_set_mac_address`/`dev_open`/错误尾与冻结 switch_core 的 CHANGEUPPER/rx_handler 路径；② **QEMU 差分**（管理口带流量 vs 无流量）；③ S-1 扩展评估官方 `bond_release`（D-3）/错误尾（D-4）；④ 重试前需不依赖 lan4 的官方 CLI 控制通道（板级镜像无串口 Login）；⑤ 探针脚本先在 QEMU/离线桩跑通全路径（本轮连续脚本缺陷的流程改进）。


---

## Boot #40 备注（2026-12-04，板级子代理，WP12c40，官方 C19 模式门上板；T 矩阵；SysRq 诊断；十一次启动（含一次 SysRq 诊断启动））

- **目的**：把 C19 官方模式门件 `en7581_fp.ko=2b03144e…`/1,354,936 上板（其余与 Boot #39 相同：patched bonding `6b806fa7…`、switch `678f0e0d…`、kernel `14d27265…`），执行 C-R3 `boot40_test_plan` 的 T 矩阵（真硅差分），并完成主 agent 追加的 SysRq 双通道诊断。
- **镜像**：`xg-md-fwdfast-p0-wp12c40-mem.itb` = **`accb420a5c89b75b1644377d8506d9a6da41ba9d5dea3084450468ad976d8eb3`**，127,488,943 B（服务器 + U-Boot `tftp_bytes` 同值）；initrd `d30f688c…`/110,252,724 B，唯一成员差异 `ros/en7581_fp.ko`（`ed6d7b80…`→`2b03144e…`）；kernel/fdt 与 #39 逐字节相同；官方 5.6.3 bonding 未动（`a316a3a9…`/164,416）。
- **轮次**（每项独立启动、独立断电）：
  - **T6**（00:09:26→00:16:59Z）：官方 `ethernet set lan4 disabled=yes;:delay 1s;disabled=no`；G2 36/36；**SURVIVED_PORT_TOGGLE**（串口 eth4 link down/up）→ 基础端口关闭路径单独不挂。
  - **T1**（00:17:24→00:30:00Z）：mode-0+模式门，scheduler `set slaves=lan3,lan4`；**SURVIVED**（后端零 LAG 行）。首轮恢复受 D-3 影响，经 OOB `ip link set eth4 up` 恢复管理（测试基建，如实登记）。
  - **T4B**（00:30:33→00:40:22Z）：mode-1 lag_enable=Y；**SURVIVED**，真硅 `LAG member 3 present` → `LAG group 0 enabled: ports 3+4 (bond 1)` → 释放 `LAG group 0 disabled`；`lag_enable_runtime_1` 为提示符前缀谓词假 FAIL（原始为 Y）。
  - **T4A**（00:40:35→00:50:24Z）：mode-1 lag_enable=0；**SURVIVED**（后端静默）。
  - **T1LIVE**（00:50:31→01:00:03Z）：与 #39-2 同一交互 SSH 触发通道（客户端 25 s 超时）；**SURVIVED**（peer 全程可达，恢复后管理返回）→ 触发通道非变量。
  - **T9 a1**（01:00:03→01:07:34Z）：busybox `ip neigh replace` 不支持 → 无刺激；**INCONCLUSIVE**（脚本缺陷）。
  - **T9 a2**（01:07:52→01:15:47Z）：官方 `/ip address`+`/ip arp`+官方 ping（`sent=2` 出帧已证）；ATU `count=0`×13（官方 SA 学习关闭；PSC `SA_DIS`；官方无 learn 控件）；probe 写 `0x108=0x3221` 接受、读回 0 → **功能探针不可执行，H-A/H-B 歧义保留**。
  - **T7**（01:16:31→01:28:18Z）：was_up=0（+30 s 禁 lan4 → +60 s `set slaves=lan3,lan4`）；**SURVIVED**。
  - **T5**（01:28:20→01:38:27Z）：首从=lan4（pre-armed）；**SURVIVED**（后端零 LAG）。
  - **T2**（01:38:28→01:48:14Z）：静默关闭（无管理流量）；**SURVIVED**。
  - **DIAG/SysRq**（01:49:53→01:59:25Z）：Boot #39 未门控镜像；健康态 OOB `h` 与串口 BREAK `h` 均打印 HELP（两通道 PASS）；故意复现 #39-2 **未成功**（peer 可达、板卡存活）→ 无 wedge 窗口，l/t 未执行；断电 32.3 s。诊断例外 `echo 1 > /proc/sys/kernel/sysrq`（RAM）。
- **G0/G1/G2/cleanup**：每轮 preflight 24/24、G1 **61/61**、cleanup **24/24**；T6 轮 G2 **36/36**；每轮 `write-sect 0/0`、`/export` 对 #28 基线 0/0（板可达轮次）。
- **归因**：唯一正例仍为 #39-2（mode-0 + 未门控后端 + 交互触发）；模式门后 mode-0 全变体与 mode-1 后端活跃均存活；基础端口翻转、stock D-5、管理流量-at-close、was_up=1、首从/端口4 均排除为充分原因。**最小必要组合 = mode-0 balance-rr enslave + C19 后端活动**；后端内部确切卡点 待证（强时序敏感；#39 镜像简化复现阴性）。
- **D-3 真硅新发现**：stock 6.18 `bond_release` 不移除后恢复从设备 up（官方 5.6.3 恢复）；T1 首轮 lan4 滞留 DOWN；后续恢复用官方 disable/enable 翻转。建议 S-1 扩展对齐。
- **T8 诊断内核**：`Image.gz=5070fff6…`、`-dbg` FIT `b9506a64…`；QEMU 预验证 roscompat `mod_sysfs_setup` Oops→init panic（PERF_EVENTS 配置增量 ABI 不兼容）→ **T8/Phase D 推迟**；`-dbg` FIT 标注 DO-NOT-BOOT。
- **C19 裁定落盘**：用户 2026-12-04 裁定“硬件 LAG 卸载不可用 → 软件 LAG 官方奇偶交付”；两副本矩阵更新（`a58abb4e…` 相同）；NOTES 追加 WP12 小节；hash 登记 b19/b20/b21/b39 更新为 `2b03144e…`。
- **终态**：板子**断电**（最后 DIAG 断电 32.3 s；ping 100% 丢包）；单飞锁释放；`Module.symvers=8d6da9db…`；零 git（R-09）；Windows 模块镜像树未写；串口日志 11 轮均存 `attempts/<TEST>/90_cleanup/serial_boot40_final.log`。
- **遗留**：① D-3 `bond_release` 对齐；② 后端硬挂确切机制（唯一正例 #39-2，需稳定复现或厂商文档）；③ T9 H-A/H-B（官方学习关闭阻断）；④ T8 需重建 roscompat+18 模块；⑤ T3 端口关闭语义不可按原设计。
---

## Boot #41 备注（2026-12-04，板级子代理，WP12c41，D-3 `bond_release` 恢复 UP 对齐；三次启动）

- **目的**：把 C19R+D-3 并集 `bonding.ko=f684d450…`/1,280,216 B 上板（Boot #40 镜像唯一成员替换），以官方 CLI 验收 `/interface bonding` 删除后从设备 admin UP 恢复（D-3），覆盖 mode-0（模式门后端静默）与 mode-1（后端活动）。
- **镜像**：`xg-md-fwdfast-p0-wp12c41-mem.itb` = **`006631497988ed200e01bad2abb9c534e27fd438e7911a37a923c54cebea8886`**，**127,489,079 B**（TFTP `tftp_bytes` 同值）；initrd `4df645fe…`/110,252,860 B，唯一成员差异 `ros/lib/modules/6.18.60/kernel/drivers/net/bonding/bonding.ko`（`6b806fa7…`→`f684d450…`）；kernel/fdt 与 #40 逐字节相同；`en7581_fp=2b03144e…`、`switch=678f0e0d…`、`.mem=5a566ab8…`、5.6.3 bonding `a316a3a9…` 均不变。
- **轮次**：
  - **#41-1**（02:48:42→03:03:53Z）：**夹具缺陷安全中止**——D-3 scheduler 未设一次性，每 30 s 重复 add/remove；mode-0 首周期有效，mode-1 被后续周期污染；证据 `attempts/41-1_fixture_defect/`。
  - **#41-2**（03:06:05→03:21:13Z）：一次性修复；G1 61/61、G2 36/36；**mode-0 D-3 PASS**（drop 32.0→back 43.7，flags 0x1003，无 OOB）；mode-1 LAG enabled/disabled、无 crash，管理路径未恢复；OOB 未配 ether3 地址 → admin 状态留待 #41-3；存档 `attempts/41-2_mgmt_anomaly/`。
  - **#41-3**（03:21:48→03:31:57Z，最终验收）：测试前官方 CLI 配 ether3 `192.168.70.1/24`（OOB 只读取证）；mode-1 无协助窗口 120 s；+180 s 预置官方端口重初始化（仅清理用）。
- **G0（PASS 24/24）**：外部 flock、板卡断电不可达、relay `c1 10`、FIT/initrd/工具身份、无并发 boot driver。
- **G1（PASS 61/61）**：`#140`；18 模块 Live；板侧 `en7581_fp=2b03144e…`、`switch=678f0e0d…`、**6.18.60 bonding=`f684d450…`/1,280,216 B**、5.6.3 bonding `a316a3a9…` 未动；8 参数正确；`LAG ready`；`.mem=5a566ab8…`；write-sect **0/0**；0 crash。
- **G2（PASS 36/36）**：unicast-fdb 快速空返回；五打印；0x89FE ATU 命中；wp12v_ioctl；`/export` 对 #28 基线 **0/0**；20 条 reject；0 crash。
- **D-3 mode-0（PASS）**：官方 CLI `add name=b41-d3-m0 slaves=lan3,lan4; :delay 10s; remove`；mgmt +32.0 s 下降、**+43.2 s 自行恢复（无 OOB）**；释放后 `eth3/eth4=0x1003`；RouterOS print `0 R lan3`/`1 R lan4`；serial `Enslaving as`×2→`Releasing`×2→`Released all slaves`；后端零 LAG 行；0 crash。
- **D-3 mode-1（内核 PASS；管理路径异常）**：`mode=active-backup`；后端 `LAG member 3 present`→`LAG group 0 enabled: ports 3+4`；释放 `LAG group 0 disabled (member 3 left); remaining member restored`；0 crash；**OOB flags：`eth3=0x1003`、`eth4=0x1003`**，eth4 `state UP`/`LOWER_UP`、`inet 192.168.50.136/24`、路由在 → **D-3 内核恢复成立**。管理路径 +32.0 s 下降、120 s 无协助窗口内未恢复（back=None）；因内核接口/IP/路由正常，判定为**交换端口不转发**；+180 s 预置官方 `disabled=yes/:delay/disabled=no` 恢复（ping 2/2），仅用于 G6、不参与 D-3 判定。
- **异常（C19 teardown，D-3 之外）**：`en7581_gsw_bond_del()` 对最后离开的成员只 `lag_flush_member`、不再 `lag_port_reprogram`（`lag_group_used` 已 false）；若冻结核心释放前已将端口置非转发，SSP/PCR 停留非转发。mode-0 受官方模式门保护不受影响。后端 `.ko` 为冻结件（`2b03144e…`，禁止改动），列入后续修复（建议无条件 `lag_port_reprogram(port)`，幂等）。
- **G6（cleanup 24/24 PASS）**：`write-sect 0/0`；`/export terse` 对 #28 基线 **0/0**；bond/scheduler/script/address 全清；residue/tmp 全清；串口 136,211 B，sha256 **`3b4ef6412bcaa9b58b1c92c032f81d205c9d90bf19a726f738d0bbe9d93fe0f6`**；0 Oops/panic/BUG/soft lockup（既有 packet_hook `dev_add_pack` WARN 同型）；relay `c1 10` 断电 ≥32 s、ping 100% 丢包；锁释放；**板卡 OFF**。
- **D3 机器结果**：`30_d3/d3_result.json` 35 checks，34 PASS，唯一 FAIL=`mode1_mgmt_recovered_no_oob`（上述 C19 异常）；D-3 的 admin UP 检查（mode0/mode1）全部 PASS。
- **证据树**：`$S/board24_wp12c41/`（`00_preflight`、`10_g1`、`20_g2`、`30_d3`、`90_cleanup`、`build`、`tools`、`logs`、`attempts/41-1_fixture_defect`、`attempts/41-2_mgmt_anomaly`）；报告 `wp12c41_board41_report.md`；`SHA256SUMS.b41`（34 项自校验）。
- **终态**：板卡**断电**（`c1 10`，32 s）；单飞锁释放；`Module.symvers=8d6da9db…`；`Image.gz=14d27265…`；零 git（本波不在板级写仓库）。
- **遗留**：① C19 teardown 最后成员端口重放（后续后端窗口）；② mode-0 管理路径恢复约 11 s（用户态行为，内核已按官方语义）。

## Boot #42 — wp12c42 total-assault campaign (2026-12-04)

- FIT `xg-md-fwdfast-p0-wp12c42-mem.itb` sha256 `96ea3aa1bc6806151d8e960127020ac203f46e3cff46354cc1f1a3c73e202e3d` (kernel #141 `6b8e4630…`, en7581_fp `5b900d15…`, packet_hook `b6f4d15f…` both paths, bonding `f684d450…`, switch `678f0e0d…`, fdt `61c47d1d…`); initrd `d33ff97e…`.
- Ledger rows appended: 61 (E=15, H=1, NOT-CLOSED=1, PARTIAL-by-design=1, PASS=43); results.jsonl 72c5106678386ab0 → 0df2f2496f185773.
- Deliverable: `$S/board25_wp12c42/wp12c42_board42_report.md`.
- Board RAM-only; `write-sect 0/0`; powered off; lock released.

## Boot #43 — wp12c43 K1 PPP lifecycle fix (2026-12-04)

- **目的**：实施 CONFIRMED 根因的 K1 修复——6.18.60 `ppp_generic` 对
  `SIOCGPPPSTATS` 只复制 `struct pppstat`（44 B），对齐官方 5.6.3 二进制
  `970e0d34…` 的 `mov x2,#0x2c`；QEMU 预验后 RAM-only 上板复核。
- **镜像**：`xg-md-fwdfast-p0-wp12c43-mem.itb` sha256
  `13b17800ca148e9334ca095e120fabd49415bff11bd773a787842a3485c09bad`，
  127,519,347 B（kernel **#141** `6b8e4630…`、fdt `61c47d1d…`、
  en7581_fp `5b900d15…`、packet_hook `b6f4d15f…` 两路径、bonding `f684d450…`、
  switch `678f0e0d…`、**ppp_generic `6f9851ac…`/556,816 B 两处 6.18.60 路径**；
  官方 5.6.3 ppp_generic `970e0d34…`/44,440 B 未动）；initrd
  `fc1a9c71…`/110,283,124 B，成员差分 `added=[] removed=[] changed=2
  unchanged=1564`；FIT 成员证明 kernel/fdt 与 Boot #42 逐字节相同，
  ramdisk = 新 initrd。
- **轮次**：尝试 1（14:18:44–14:24:41Z）为**判据缺陷**——`session_live`
  查找 `pppoe-client print detail` 中 RouterOS 不输出的
  `link established/status=connected`；实际上会话已活（active uptime 1m32s）
  且全部生命周期检查 PASS（server remove 0.16 s、asff 0、post prints
  0.15–0.17 s），仅行状态被误标 E；证据保留 `attempts/43-1_live_predicate/`。
  尝试 2（14:26:14–14:30:34Z，修正判据为 `/ppp active` 含
  `service=pppoe`+`10.99.0.100`）为**验收轮**。
- **门结果**：G0 preflight PASS；G1 **fails=0**（`#141`、18 模块 Live、
  ppp 双副本 K1、官方 5.6.3 未动、write-sect 0/0、0 crash）；G2 官方奇偶
  **36/36**；PPPoE 生命周期全 PASS：会话建立后 uptime=1s 识别、
  `/ppp active print` 0.16 s、client/server monitor 0.16 s、PPP ping 5/5、
  stats 连贯（字节 0→944）、**`server remove`（活会话）rc=0 / 0.17 s**、
  之后 client/active print 0.16/0.17 s（active 空表）、`/export` 3.33 s；
  asff kprobe **T1/T10/TA = 0**（阳性对照 segv=1）；`ppp`/`ppp-worker`
  均 **S**、3 s stime 增量 **0 tick**。OOB 已武装（板 `ether3 192.168.70.1/24`，
  peer→板 dbgsh 返回 `OOB_ARMED`）。
- **G6 cleanup（25/25 PASS）**：write-sect **0/0**；`/export terse` 对 #28
  基线 **0/0**；residue/tmp/kprobe 清理；串口 0 Oops/panic/BUG/Unknown
  symbol/ENOEXEC/unable/OOM、1 次 `Starting kernel`；relay `D0 01` 断电
  ≥32 s、`c1 10`、ping 100% loss；**板卡 OFF**；单飞锁释放。
- **台账**：追加 4 行 `batch=BOOT43` 全 PASS（`TC-INTERFACE-PPPOE-CLIENT-MONITOR`、
  `TC-INTERFACE-PPPOE-SERVER-MONITOR`、`TC-PPP-ACTIVE`、
  `XG040G-PPP-LIFECYCLE-001`）；`results.jsonl` `0df2f249…` →
  `7bdb95de…`（+4 行）。
- **交付**：`$S/board26_wp12c43/wp12c43_board43_report.md`；补丁
  `$S/ppp_lifecycle/patches/K1_ppp_siocgpppstats_44b.patch`（`42270065…`）；
  仓库 commit/push 见报告 §6。

## Boot #44 — S-11 官方 CLI 全面验收（2026-12-05）

- **镜像**：`xg-md-fwdfast-p0-wp12c43-mem.itb` = `13b17800…` / 127,519,347 B
  （与 Boot #43 同一交付件；内核 #141 `6b8e4630…`；模块 en7581_fp
  `5b900d15…`、packet_hook `b6f4d15f…`（两路径）、bonding `f684d450…`、
  switch `678f0e0d…`、ppp_generic `6f9851ac…`；官方 5.6.3 ppp_generic
  `970e0d34…` 未动；`.mem 5a566ab8…`）。
- **门结果**：G0 preflight 29/29；G1 **69/69**（#141、5 模块哈希、18+ 模块
  Live、write-sect 0/0、0 crash）；G2 官方奇偶 **36/36**。
- **Cat-A 96 项**：**PASS 82 / E 8 / DIFF-V 3 / NOT-CLOSED 3 / FAIL 0**。
  14 项条件项按 PRE-01 对端探针决策；A(R) 拒绝-parity 与 A(OOB) 管理风险
  项均执行（SW-14 mirror target=lan4、SW-15 C19）。
- **关键现场结论**：`/ip vrf` 实测成功 → **C-09 关闭**（B2 旧 FAIL 行被现场
  证据取代）；RSTP **首次板级验收 PASS**（port status inactive↔disabled；
  无链路下 forwarding/blocking 不可观测，已限定口径）；mirror（SW-07/14）
  CFC EN/monitor 正确、清除回基线 0x40，PCR RX_MIR 仅 0x89F5 路径置位
  （Boot #35 parity）；C19 软件 LAG 串口证
  `LAG group 0 enabled: ports 3+4 (bond 1)` → `disabled (member 3 left);
  remaining member restored`，管理链路自愈 **45.1 s**，SSP 0xffff / PCR
  0x00400000。
- **数据面实测（ether3 ↔ OpenWrt Chaos Calmer 15.05.1）**：DHCP client
  `status=bound`（pool 内）与 DHCP server（peer udhcpc 获 192.168.71.150，
  lease bound + 日志）；IPv6 DAc + 双向 ping6；IPv4/IPv6 firewall
  accept/drop 计数；VLAN100 双向 ping；peer uhttpd `/tool fetch` code 200；
  PPPoE 活会话（peer pppd/rp-pppoe）server monitor、活会话 `server remove`
  **0.172 s**、active 空；5M 队列整形（queued 2.68 Mbps vs no-queue
  268 Mbps）。GSW lan2/lan3 无电缆项按 **D-04 记 E**（IF-06/07、
  SW-02/03/08/11）。
- **诚实缺口**：SW-12 storm-rate 属性为 `bad parameter`（与位图模型不符）→
  NOT-CLOSED；SW-13 40 个 DIFF-V 探针中 20 absent / 17 empty / 3 accessible
  → NOT-CLOSED（候选台账修正/REA）；TOOL-06 `inject-pcap` 先提示
  interface/file 后才检查 device-mode → NOT-CLOSED；IP6-04 DHCPv6 客户端
  未 bound（配置级 PASS、数据维度 E）；TOOL-03 `/tool profile`
  `could not start`（E）；TOOL-07 无 server 模式（DIFF-V）；SW-05
  aging-time 属性不存在（DIFF-V）；RT-04 `/routing filter` 无对象表
  （DIFF-V）。
- **台账**：`results.jsonl` `7bdb95de…` → `c72c351f…`（追加 164 行，
  append-only 前缀校验通过）；latest-by-id **PASS 552 / E 121 / DIFF-V 98 /
  NOT-CLOSED 4 / FAIL 8（历史）**，物理行 1,406 / 唯一 ID 1,233。
- **G6**：最终清理以 ~120 条快速连续 CLI 命令执行时，官方 console 进程一次
  `Console has crashed, attempting to reconnect... success`（用户态，不是
  内核 panic；dmesg 0 crash），当次 `/export` 被转义串污染。**Boot #45**
  同 FIT 复核：`/export` 对 #17 基线 **0/0**、write-sect **0/0**、identity
  ax3-lab、0 crash/0 console-crash；断电 35.4 s、板卡 OFF、锁 FREE。
- **交付**：`$S/board27_wp12c44/wp12c44_board44_report.md`；仓库
  `docs/board/reports/board27_wp12c44/`；计划
  `docs/notes/acceptance/wp12s11_acceptance_plan.md`。

## Boot #45 — S-11 G6 复核（2026-12-05）

- 同一 FIT `13b17800…`；Boot #44 最终清理 console 崩溃后的干净复核启动。
- G0/G1 快速复核：`/export` 对 #17 基线 **0/0**；write-sect **0/0**；
  identity ax3-lab；内核 #141；en7581_fp/switch 哈希一致。
- 串口 `wp12c45-boot45.log`：1×`Starting kernel`、0 Oops/panic/BUG/
  Unknown symbol、0 console-crash。
- relay 断电 hold 35.4 s、`c1 10`、ping 100% loss；板卡 **OFF**；单飞锁
  **FREE**（holder 进程组终止后 `flock -n` rc=0）。
- 证据：`$S/board27_wp12c44/90_cleanup/g6_boot45_verify.json`。

## Boot #46 — 短接线闭环主轮（2026-12-05）

- 同一交付 FIT `13b17800…` / 127,519,347 B；内核 #141；G0 29/29、G1 63/63（首跑未注入凭据 1 FAIL，保存后以 rosenv.sh 重跑全 PASS）、G2 36/36。
- 拓扑：lan2↔lan3 短接在位（两口 link-ok）；ether3(2.5G/GDM4)↔peer `192.168.70.2`；lan4 管理；OOB 经 peer→板 2222 `OOB_ARMED`。
- 六个 E 项全关闭：IF-06 PASS、IF-07 PASS（S-11 计划命令缺 `bridge=`，修正后 PASS）、SW-02 PASS（#141 自位排除判据修正：单成员 PCR2=0x40，成员关系由 MFC 0x44+iso bit2 证明）、SW-03 PASS（down SA_DIS/link settings/matrix 0x40，up 恢复；无 post-enable burst，0 watchdog）、SW-08 PASS（48 计数器、tx unicast +30、静默 0）、SW-11 PASS。
- IT-BR-01 E1：**NOT-CLOSED（(c) 扩展）**。短接 GSW 路径注入：wire ingress 100%，CPU punt 间歇（四轮 0/30 帧；后三轮 17/17 帧），失败帧无其他 netdev 承接（交换机内丢弃/滞留）；ATU 无 br MAC 于 GSW 端口；短接非确定性根因，指向交换机/bridge CPU-punt 状态/竞态。
- 重接线项：B-01 PASS（广播双向：ingress br0/eth2 +89、egress lan3 wire +10）；B-05 PASS（MIB rx +30、静默 0）；SW-07 PASS（官方 CLI 仅编程 CFC target，per-port RX_MIR 源位不设置——Boot #35/#44 parity，帧级镜像不可观测）；B-02 FAIL（tagged 数据面 22→19 通过，但 `frame-types=admit-only-untagged` 旁路、VTU100 缺失）。
- IP6-04 F4 REA 后板级重跑 PASS：`request=address` + peer dnsmasq DHCPv6（配置文件/no-nohup）+ ip6tables 546/547 → `status=bound`、`fd00:91::13e/128`、DAc、peer 日志 success。
- 清理：write-sect 0/0；串口 `wp12c46-boot46.log` 417,155 B（`d2935980…`）0 Oops/panic/BUG/watchdog；断电 hold 32.0 s；板卡 OFF。主轮 `/export` 出现清理自身 `ingress-rate=0bps` 两行 + lab 路由临时缺失（2 增 1 删），故执行净启动复核。
- 台账：`9f83d44f…`（1,409 行）→ `5eab6aa67b70889144034369cab11b90a26bc92c7ddb293eba892f8a4d9a3505`（1,424 行，+15，batch `WP12S11R2`；含 IF-07/SW-11/SW-02 首跑 FAIL 与修正 PASS 的 append-only 记录）。
- 证据：`$S/board28_wp12c46/`；仓库 `docs/board/reports/board28_wp12c46/`。

## Boot #46b — G6 复核中止（2026-12-05）

- 原因：主轮 boot driver（root，POST=6 h 持续 drain）未退出，与新 driver 竞争同一串口；U-Boot PHY10 workaround 重试失败、TFTP 停在进度条（未到达内核）。已从容器内 `pkill -f wp12y_boot27` 清理并断电 ≥32 s。
- 未产生有效性结论；由 Boot #46c 取代。

## Boot #46c — G6 净启动复核（2026-12-05）

- 同一 FIT；净启动（单 driver）。`/export` 对 Boot #28 基线 **0/0**；write-sect **0/0**；无 bridge/bond；仅 lab `10.0.2.15/24` 地址与 `0.0.0.0/0 via 10.0.2.2` 路由；dmesg 0 crash。
- 串口 `wp12c46c-boot46c.log` 67,883 B（`3dc9bc70…`），0 Oops/panic/BUG/watchdog/restart_task。
- 断电 ≥32 s、relay `c110…`、板卡 **OFF**；单飞锁 **FREE**。
- 证据：`$S/board28_wp12c46/90_cleanup/g6b/`。

## Boot #47 — B-02 修复 + 竞态统计主轮（2026-12-05）

- 镜像：FIT `xg-md-fwdfast-p0-wp12s11r4-b02.itb` `6a61f872…` / 127,523,887 B；
  内核 `#142`（`44b7a414…`）；fdt `61c47d1d…`；ramdisk `64961af3…`
  （`ros/en7581_fp.ko` `9b87d899…`/1,359,848）。
- 预步骤：canonical `en7581_fp_work_lag` 合并 B-02 补丁
  （`en7581_gsw.c` 907427d7→0b19e2cf）；两树源清单一致；原位/路径映射
  clean 重建均复现 `9b87d899…`；`Module.symvers 8d6da9db…`。
- G0 27/27、G1 69/69（首跑未注入凭据 1 FAIL，rosenv 重跑 PASS）、G2 36/36。
- B-02 **PASS**：admit-only-untagged tagged br0+0（线缆 MIB +10）/
  untagged +16；admit-all +10/+10；PVC ACC_FRM 0x2210=
  `0x810001c0/c2/c1`；VTU100 缺失官方 F5 语义；(b) 子用例判据修正；
  G3 哨兵 A/B（0xffff 软件生效 / 0 让路）PASS。
- 回归 B-01/IF-07/SW-11/IT-BR-02 全 PASS。
- 竞态：staged harness 小数 sleep 缺陷（数据无效，已修复）；修复后
  **板卡在 T+约 66 min 硬复位**（无 Oops/panic/watchdog 签名，U-Boot
  UBI 启动失败停在 `AN758X>`）；复位前官方 CLI 连续超时。串口证据
  `90_cleanup/reset_evidence/serial_boot47_reset.log` `46355a9e…` /
  590,422 B。G6 由 Boot #47b 完成。
- 证据：`$S/board29_wp12c47/`。

## Boot #47b — 竞态重跑与 G6（2026-12-05）

- 同一 FIT 冷启动（`wp12c47b-boot47b.log`）；健康检查 `#142`/
  `en7581_fp 9b87d899…`/write-sect 0/0/lan2-lan3 link-ok；debugfs 手动挂载
  （新 boot 上 `board_preflight` 的 GSW 检查依赖之）。
- harness `--n 50 --atu-n 5`：churn 200/200 + steady 200/200 = 400/400（本 boot 未复现）；ATU/MFC/PCR/PMCR/PSC/VTU 快照稳定
  （br MAC 不在 GSW 口、MFC 0x44、port2/3 matrix 0x40、port6 matrix 0x1c、
  VTU 仅 VID0）。
- G6：/export 0/0（Boot #47c 复核）、write-sect 0/0、断电 hold 32.0s、板卡 OFF、串口 297,331 B（`b6d0d2a8…`）/#47c 74,639 B（`4ab6c6bf…`）0 crash、锁 FREE。
- 台账：`5eab6aa67b70…`（1424 行）→ `9804500ea743…`（1432 行），+8 行，batch `WP12S11R4`。
- 证据：`$S/acceptance_726/punt_race/board_run_20261205T090413Z/`、
  `$S/board29_wp12c47/90_cleanup/`；仓库
  `docs/board/reports/board29_wp12c47/`。

## Boot #48 — items-2/3/4 终局闭环（2026-12-05）

- 目的：wp12s11r5 fp_bridge_active 修复上板门（item 3）、IT-BR-01 CPU-punt
  竞态追猎（item 2，生产相 + cpu_mib 仪器相）、B-02(b) 台账行追加（item 4）。
- 生产镜像：FIT `6cd30b70…`/127,523,887 B（kernel #142 `44b7a414…`；
  packet_hook `315586dc…` 两处；initrd `7b90f779…`）；诊断镜像：
  FIT `216acc09…`（cpu_mib `eee3c881…`，仅 phase 2）。
- 门禁：G0 32/32；G1 **74/74**（含 verdict；verdict 自计 73/73），
  **dmesg 0 `failing symbol_get`**；G2 官方奇偶 **36/36**。
- item-3：桥 `fb-test` 后 `fp_bridge_active`=**1**；无 ETH_P_ALL tap 下
  6 帧 64 B → `fp_bridge_counter [6,636,0,0]`（106 B/帧）；回归
  B-01/IF-07/SW-11/IT-BR-02 V 20/20；parity C1/C2/C5 13/13；C19 有界
  （lan4 drop 32.1 s/back 43.2 s；后端 `LAG group 0 enabled: ports 3+4`
  →`disabled (member 3 left)`；0 crash；PTGC 窗口快照因 RouterOS 脚本
  不支持 shell 重定向而不可得，登记为仪器限制）。
- item-2：phase 1（生产 FIT）按 Boot #46 前奏重建（six 首跑复现 5 项已
  登记缺陷、修正 pass 0 fail、SW-03 #141/#142 语义、无 wedge）后 E1
  4 新桥×(1+3)=16/16；churn N=50=200/200（Wilson [0.9812,1.0]）。
  phase 2（诊断 FIT）：G1 21/21；cpu_mib 标定 valid（背景 2.75 pps，
  est 32.5≈30）；前奏+E1 16/16；板内清洁探针 50/50（45 帧
  cpu/e2rx/fp +1，5 帧背景突发 +16/+9，5 s 背景 1 包）；仪器版
  churn N=30=120/120、steady N=20=80/80。两相共 482 帧全部交付，
  **未复现** Boot #46 的 0/30；IT-BR-01 维持 **NOT-CLOSED**（S-10
  narrowing evidence）。诚实限定：CPU 端口 MIB 被 lan4 管理流量污染
  （SSH 驱动窗口约 48 包/帧），逐帧 H3 判别需用板内清洁探针。
- G6：初清 /export 2 增 1 删（cleanup 自身速率行 + lab 默认路由缺失，
  Boot #46 同型）→ 生产 FIT 验证 boot 14/14：/export 0/0、
  write-sect 0/0、无残留、0 crash、0 symbol_get；断电 hold 32 s、
  relay `c110…`、ping 100% loss、板卡 OFF、锁 FREE。
- 台账：`9804500e…`（1,432 行）→ `4c6cb174…`（1,441 行），+9 行，
  batch `WP12S11R5`（含 item-4 B-02(b) 行）。
- 异常/判据修正：G1 首跑 relay 预查询空回包与 fp_allowed `1 0` 解析；
  item-3 eth2 首字段提示符解析；six/SW-03 首版过期判据；诊断 G1
  debugfs 未挂载；cpu_mib 观测者污染；C19 PTGC 仪器不可得。均保留
  首跑并记录修正。
- 证据：`$S/board30_wp12c48/`；仓库
  `docs/board/reports/board30_wp12c48/`、
  `docs/campaign/bridge2_fidelity/wp12s11r5_*`、
  `docs/exemptions/wp12s11r5_fpba_gpl_export_s1.md`。

## Boot #49 — bridge2 模块化上板（kernel #146，2026-12-05）

- 目的：把标准桥退出 6.18 内建（`CONFIG_BRIDGE=n`），以独立 `bridge2.ko` 在官方派生位置（switch 之后）装载，并在真机完成全量桥行为回归。
- 生产镜像：FIT `b4729890…`/133,886,483 B（kernel `#146` `b73a1054…`/17,088,750 B；fdt `83ba0217…`；initrd `c3d878e3…`/116,771,640 B；`bridge2.ko` `1937f186…`/3,241,824 B）。
- 门禁：G0 34/34；G1 **83/83**（含 verdict；banner `#146`；bridge2 `1937f186…` 两处且位于 switch 之后；dmesg 0 `Unknown symbol`/`exported twice`/`failing symbol_get`；宿主 `Module.symvers` `00124fcf…`）；G2 官方奇偶 **36/36**；B-02 frame-types 矩阵 **22/22**（PVC ACC_FRM 0x2210 三态）；哨兵 A/B **8/8**；回归 B-01/IF-07/SW-11/IT-BR-02 V **65/65**；C1/C2/C5 有界；`fp_bridge_active`=1、`fp_bridge_counter`=[12, 1272, 0, 0]；PPP/monitor 秒级；C19 mode-0 silent + mode-1×2（drop/back m0=31.1/44.1、m1r1=31.1/44.1、m1r2=31.1/44.1）。
- G6：验证 boot 14/14，`/export` 0/0、write-sect 0/0、无残留、0 crash、0 `symbol_get`；断电 hold 32 s、relay `c110…`、ping 100% loss、板卡 OFF、锁 FREE。
- 台账：`4c6cb1746da6…`（1441 行）→ `8880507b9e40…`（1452 行），+11 行，batch `WP12S11R7`。
- 异常/判据修正：staged FIT 的 0x88000000 装载地址因体积增长与 fdt 0x8fc00000 重叠，改由 boot-time 0x87000000 装载（同一 FIT，未重建）；G1 首跑缺 `ROS_*` 凭据/驱动日志 4 项 FAIL，补齐后 83/83（首跑保留）；宿主 `ppp_generic.ko` 被 #146 构建刷新，交付 ramdisk 成员不变。
- 证据：`$S/board31_wp12c49/`；仓库 `docs/board/reports/board31_wp12c49/`、`docs/campaign/bridge2_fidelity/wp12s11r7_*`、`modules/bridge2/`、`kernel/patches/0004-kconfig-bridge2-module-deps.patch`。

## Boot #50 — mesh/ovpn/macsec 真实数据流上板验收（kernel #147，2026-12-06）

- 生产 FIT `c8986d49…`/138,042,735 B（kernel `#147` `1d9d8c86…`；`mesh.ko` `f12cb6d7…`/320,992 B、`ovpn.ko` `e59b61cf…`/511,408 B、`macsec.ko` `a985c919…`/454,456 B 双路径）。
- 装载：0x86000000 被 U-Boot LMB 拒绝（trying to overwrite reserved memory，未启动内核）→ 同一 FIT 从 **0x87000000** 装载成功（tftp_bytes=138,042,735）。
- Boot #50 initrd 使 147.3 MiB rootfs 满载（GC/cfg-store 错误、mode/crossfig 退出、/ipv6 缺失；#49 无此问题）；RAM-only `rdinit=/bin/sh` 删除未使用 5.6.3 参考模块树（+11.7 MiB）后 `exec /init`，userspace 全功能（export 0/0）。
- 门禁：G0 54/54；G1 **91/91**；G2 官方奇偶 **35/35**（export 0/0）；mesh daemon A/B + DHCP 跨短接真实 L2 **PASS**（192.168.111.110 bound、stats/FDB 增长）、0x9aaa 内核封装 **PASS**（50/50；对端 eth4 RX 12 s +54 帧 vs 控制 46 s 8 帧）、0x89f1 **E**；macsec 内核 SecY `prove` **PASS**（0x88E5/0x88B5、计数 +24/+24）、官方 dot1x↔peer MKA **E**（peer QCA SecY 初始化失败）；ovpn 内核 selftest **PASS**、官方 client add **E**（RouterOS action timed out）、peer OpenVPN 2.4.7 + 证书交付/导入 PASS。
- G6：清理 + 验证 boot **15/15**（/export 0/0、write-sect 0/0、无残留、0 crash、0 symbol_get）；断电 hold 32 s、relay `c110…`、ping 100% loss、板卡 OFF、锁 FREE。
- 台账：`8880507b…`（1,452 行）→ `139d74e4…`（1,465 行），+13 行，batch `WP12S11R10`。
- 异常/仪器：0x86000000 被 LMB 拒绝；initrd 满载；peer 无 tcpdump/timeout（pcap 不可用，改对端 RX 计数器）；peer QCA MACsec SecY 失败；ovpn active add 超时；RouterOS sniffer pcap 28 B（0 帧）；client.key 403→chmod 644；uhttpd redirect 临时关闭并恢复。
- 证据：`$S/board32_wp12c50/`；仓库 `docs/board/reports/board32_wp12c50/`。

## Boot #51 — 三合一板级终验（macsec 标准 MKA 首次互通 / ovpn add 修复与数据面首检 / 容量复核，2026-12-06）

- 生产 FIT `e9b97f20…`/126,866,183 B（kernel `#147` `1d9d8c86…`；fdt `83ba0217…`；initrd `b6c836f2…`/109,750,828 B/1,178 成员；`/init` `a61e2478…`）；装载 **0x87000000**（`tftp_bytes=126,866,183`），banner #147。
- G0（预检）与 G1/G2：G1 **84/84**、G2 **37/37**（export 0/0）；rootfs 可用 **15992 KiB**（stat -f /；free-hdd 15.6MiB）、`/ipv6` 与 cfg-store 正常、0 ENOSPC；19 模块按序、双路径哈希、guards/params、dmesg 0 crash/0 symbol_get。
- **Gate 1 macsec（PASS）**：peer staged `macsec1155.ko` + `wpa_supplicant_r11`（`macsec_linux`，CAK/CKN，priority 255；staged 启动脚本 `-f` 缺陷以 RAM-only 修正，新 sha `767a7a73…`）。board `/interface macsec add` 0.2 s → `open-encrypted`、key-server yes、`aes-gcm-128`；双向 ping 5/5；板计数 tx-sc-encrypted 20→44、rx-sc-ok 7→19；peer SecY tx_enc 7→19、rx_ok 28→48、rx_invalid=0；peer eth4 349→409/454→520、macsec0 40→60/14→26。**hostap 标准 MKA ↔ RouterOS dot1x 首次线上互通**。
- **Gate 2 ovpn（官方 add/控制面 PASS；数据面 E）**：CBC/GCM 两轮 add 均 ~0.2 s、无超时；client `b51oc`、ppp 存活、ovpn.ko refcount 1、`/ros/dev/ovpn`；TLS 1.3（CN=b51cli）、PUSH_REPLY、192.168.98.2、monitor connected（AES-256-CBC/SHA256、AES-256-GCM/SHA256）。真实密文数据面双向失败：板 `ovpn_process_rx: decrypt error -74 (EBADMSG)`（39 行）；peer `Authenticate/Decrypt packet error: bad packet ID`/`unknown IP version`；B→P 与 P→B ping 0/5、隧道 TCP fetch 超时；CBC 与 GCM 同型 → ovpn.ko 数据通道（V1/V2 帧格式或密钥安装）真实缺陷（Boot #50 selftest 仅 null crypto），待模块波次 REA 修复后复测。
- **Gate 3/回归**：mesh daemon A/B + DHCP 真实 L2（192.168.111.110 bound）、stats/FDB 增长、0x9aaa 内核 encap 50/50 + peer eth4 burst（控制 8 帧/46 s vs 50 帧/12 s，额外 47.9）**PASS**；0x89f1 E；IT-BR-02 V/B-01/IF-07/SW-11 **65/65**、B-02 **22/22**；容量复核 **9/9**。
- G6：board 对象/地址/证书/文件/sniffer 设置归零；初清 `/export` 仅余 1 行 sniffer 运行态，验证 boot（同一 FIT，只读）后 `/export` 0/0、write-sect 0/0、无残留、0 crash/0 `symbol_get`；peer 服务停止、iptables sha 还原（`b1c60222…`/87 行）、系统 uhttpd/easy-rsa 未动；断电 hold 32 s、relay `c110…`、ping 100% loss、板卡 OFF、锁 FREE。
- 判据修正（首跑保留）：macsec SecY dump 正则（tx_prot）；ovpn cert-fetch 表/ping 回显/`downloaded: 0KiB`/cipher 正则；mesh 模块依赖字段/固定列宽换行。
- 台账：`139d74e4…`（1,465 行）→ `f2b6963300da368eb931a8c442d8a9e0b30acae3425710dd08e0727ea5b84538`（1475 行），+10 行，batch `WP12S11R12`。
- 证据：`$S/board33_wp12c51/`；仓库 `docs/board/reports/board33_wp12c51/`。

## Boot #52 — ovpn 真实密文数据通道板级闭环（2026-12-06）

- 生产 FIT `014e4415…`/126,866,115 B（kernel `#147` `1d9d8c86…`；fdt `83ba0217…`；initrd `a1e80016…`/109,750,764 B/1,178 成员；`/init` `a61e2478…`；相对 Boot #51 仅两个 ovpn.ko 成员 `e59b61cf`→`ea47284c`）；装载 **0x87000000**（`tftp_bytes=126,866,115`），banner #147。
- G1 **84/84**、G2 **37/37**（export 0/0）；rootfs 可用 **16004 KiB**、`/ipv6`/cfg-store 正常、0 ENOSPC。
- **ovpn 真实密文门（PASS）**：CBC（AES-256-CBC/SHA256）与 GCM（AES-256-GCM/SHA256）两轮官方 add 亚秒；client/ppp/refcount 1/模块 sha `ea47284c`；monitor connected；板→peer 与 peer→板 ICMP 5/5；隧道 TCP marker；四计数（0x89f0 值：rx_bytes/rx_packets/tx_bytes/tx_packets）双向增长；peer status bytes 双向增长；板 dmesg **0** 条 `decrypt error`/`rx skb is not ready`；peer **0** 条 `bad packet ID`/`unknown IP version`；板上 null-crypto selftest PASS。
- **回归 spot**：macsec E（NOT-RUN，peer 控制台 USB 适配器丢失；资产 ttyrecv 重推 14/14 PASS）、mesh E（lan3 no-link，DHCP 真实 L2 未成立；0x9aaa encap/cleanup PASS）、桥 IT-BR-02+B-01/IF-07/SW-11 E 与 B-02 E（依赖短接路径）、容量 **9/9** PASS。
- G6：初清 /export 仅余 1 行 sniffer 运行态（cleanup 自身 sniffer 重置行）；同一 FIT 验证 boot（只读）后 /export 0/0、write-sect 0/0、无残留、dmesg/串口 0 crash；peer 侧清理因 USB 控制台适配器缺失记仪器阻断（防火墙基线已由 ovpn/httprec 轮次按 sha256 还原；RAM-only /tmp 测试文件残留）；断电 hold ≥32 s → `c110…`、ping 100% loss、板卡 OFF、锁 FREE。
- 异常（如实）：① MACsec 资产 ttyrecv 重推脚本缺 `/tmp/` 前缀，接收端未启动而 rawsend 阻塞于串口；以串口 SysRq `b` 重启 peer 恢复（peer 内核未 panic，网络侧 ping 正常），修正脚本后重推成功。② 串口读窗口导致首轮 PKI verify 判据未捕获输出，改为单命令 `openssl verify ... > file; echo VF_RC=$?` 后重跑。
- 台账 +14 → `91044c815cd237feffa24babf591b29298bd33a572078f0842d901e0589635cc`（1489 行，batch `WP12S11R13`）。
- 证据：`$S/board34_wp12c52/`；仓库 `docs/board/reports/board34_wp12c52/`。

## Boot #53 — Wave 3A：SW-13 .mem 回退 + mesh 0x89f1 复验 + ovpn V1/TCP 板级首验（2026-12-07）

- **镜像**：`xg-md-fwdfast-p0-wp12s11r13-boot53.itb` sha256 `7dad4eddf3b7950182e02d1c888a0afc26cc518b8cd819c163b65a5c7b0fac48` / 131,488,271 B（kernel **#147** `1d9d8c86…`/17,089,243；fdt `83ba0217…`/24,293；ramdisk `4ac4d9c9…`/114,372,920；基座 mesh kit `9d0f3dce…` + 双路径 `ovpn.ko` `c7f06dab…`/511,544；`ros/nova/lib/console/1073741824.mem`=`77810ccc…`；`/init` `a61e2478…`；mesh kit `m89f1 235107b1…`/`m89f1.aarch64 a52e35ce…`/`m89f1_probe.ko b982b92d…`）。装载 **0x87000000**（`tftp_bytes=131488271`），banner #147。
- **G1 30/30**：19 模块按序、双路径 ovpn `c7f06dab`、`.mem 77810ccc`、5.6.3 树缺席、write-sect **0/0**、dmesg/串口 0 crash。
- **SW-13 板级确认（PASS）**：TAB 补全恰 13 个官方 S1 项（host/port/port-isolation/rule/vlan/edit/export/find/print/reset/reset-counters/set/unset），Music 项 0；40 探针 absent=40（23 bad command name + 17 syntax error）、empty=0/table=0，负控 bad command；S1 官方菜单与 Boot #52 基线一致（六 print 为真实 switch1/lan2/lan3/lan4 官方数据；port 仅 lan3 的 R 标志随链路缺失；reset-counters numbers=0 板级基线为空输出=成功，与 Boot #44 `TC-INTERFACE-ETHERNET-SWITCH-RESET-COUNTERS` 一致）；C5 ATU 3 次 count/table=2048/truncated=0/seq 递增；C6 lan2 静态 FDB 加/删 ATU 命中/消失；0 crash。
- **mesh 0x89f1 复验（PASS 19/19）**：`insmod /ros/m89f1_probe.ko` 后 `m89f1 inline eth2(=lan2) 0/1` → rc=-1 errno=22；`ptr eth2` 与 `ptr switch0`(master) → rc=0 out={0,0}（kernel `switch_index=0`；CLI 1 基显示 `switch1`，两路径一致）；负控 `eth1(=ether3)` → errno=95；aarch64 ptr 同结果；kprobe 观测 `cmd=0x89f1` 且返回 -22/0；daemon 在 mesh port add 时未观测到 0x89f1（runbook 允许，非失败）。台账同 id 追加 `WP12S11R10-MESH-SEQNUM` **PASS**（`results.jsonl` 1489→1490）。
- **事故（如实记录）**：为 ovpn PKI 交付尝试 RouterOS `/tool fetch`，先 `/ip address add 192.168.50.136/24 interface=lan4`，随后 `/ip route add dst-address=192.168.50.112/32 gateway=192.168.50.1`；route 写入后官方用户态（user/sshd/parser/bridge2/led/mtget/fileman 等）级联 TRYTERM/DEAD，管理面失联。**内核无 Oops/BUG/panic**；串口 183,837 B sha256 `8a018ae0136e8709ea7fc6290126027dc8d98ee98c073642c1469dae5497bd01`。断电 ≥32 s 后以同一 FIT 启动 Boot #54 继续。后续改为 dbgsh 文件命名空间推送证书，不再改 RouterOS 路由。
- **终态（Boot #53 段）**：板卡断电 ≥32 s、write-sect 0/0（失联前已核）、锁释放后由 Boot #54 重新持有。

## Boot #54 — Wave 3A 续：ovpn V1/TCP 真密文 + RA-renew + IT-BR-01 窗口（2026-12-07）

- **镜像**：同一 Boot #53 FIT `7dad4edd…`/131,488,271 B；装载 0x87000000，banner #147；G1 **30/30**、write-sect **0/0**。
- **ovpn V1/TCP 板级确认（PASS，5 行矩阵）**：c V2/CBC/TCP、d V2/GCM/TCP、e V1/CBC/TCP、uc V2/CBC/UDP、ug V2/GCM/UDP。每行官方 add 亚秒、monitor connected/encoding 正确、双向 ICMP 5/5、隧道 fetch code 200 + 29 B marker（板 `/file` contents 一致）、板 dmesg 0 decrypt error/EBADMSG、peer 0 AEAD/bad packet ID/unknown IP version；真实密文 pcap（peer 侧）c/d opcode9 43 帧、e opcode6 43 帧、uc/ug opcode9 47/48 帧，密文无 marker，tun0 有 ICMP+HTTP+marker；PUSH_REPLY c/d 含 `peer-id 0`、e 不含（V1）；计数 rx/tx packet c 19/22、d 20/22、e 19/22、uc/ug 19/22。**peer 替换记录**：OpenWrt peer 控制通道不可用（CH341 串口缺失；板→peer TCP 22/23/80/443/2222/8080 全过滤/拒绝），使用同一 OpenVPN 2.4.7 静态二进制 `9fd9353f…` + 同 PKI/配置的特权 LXC `xgser`（lab LAN `192.168.50.114` macvlan），板经 lan4 管理网连接；真实密文仍走板 lan4 硬件路径。台账新行 `WP12S11R13-OVPN-V1TCP` **PASS**。
- **RA-renew 重跑（PARTIAL）**：创建 RA `c53ra`（server-url `http://192.168.50.114:18085/scep/c53`、template `c53tpl`）后 `ra renew numbers=0` 仍 `no such item (4)`，post RA 状态不变、requests 空；负向 `numbers=99` → `no such item`；日志 `certificate,error scep client failure: requesting-ca-capabilities-failed`。官方同状态 parity 未建立，按处置文档进入后备 REA；台账行 `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` **PARTIAL**（测试对象已清理）。
- **IT-BR-01（仍 NOT-CLOSED）**：预检因 `lan3=no-link` 失败；时间盒 3 迭代 steady 臂全部仅 `inject_tx`、无 wire/punt 跳；无 hop trace。按用户令 lan3 排除，不强行改判。
- **回归 spot（lan3 排除）**：内核 veth 不支持（RTNETLINK Not supported）；改用 lan2 单口硬件 FDB spot：bridge/port/host 加→ATU 静态命中→删→ATU 消失（PASS）；mesh lan2 控制面 `active-port-type=ethernet-bridge`（PASS）；mesh 数据面 E（无 lan2↔lan3 短接可用）。Boot #51 仍为 mesh/bridge 硬件数据面权威。
- **终态**：`/interface bridge|mesh|ovpn-client` 空、`/file` 空、`/certificate` 空、`/export terse` 791 B、write-sect **0/0**、dmesg/串口 0 Oops/BUG/panic；串口 242,102 B sha256 `4387019e7b5cc915eecfc5aaf79d43100ebedac921817761b8b800963cb2e9b5`；relay `D0 01` 断电 hold ≥32 s → `c110…`、ping 100% loss、**板卡 OFF**、单飞锁释放。残留：switch host 软缓存动态项 `02:DD:57:38:C6:02`/lan2 timeout=4m15s（ATU 无该 MAC；断电后不复存在）。
- **台账**：Boot #53 mesh 行 + Boot #54 两行，`results.jsonl` 1489→1492，sha `91044c815cd237feffa24babf591b29298bd33a572078f0842d901e0589635cc` → `912f26fc54472a8d1f35fff89d91ff2a2491dbac3539e75dd5a3095569cfac37`。
- **交付**：`$S/board53_wave3a/`（per-item 报告、证据、SHA256SUMS）。


## Boot #55 — Wave 5-B：内核 #149 生产晋级真机回归（2026-12-07）

- **镜像**：FIT `xg-md-fwdfast-p0-boot54-k149-promo.itb` sha256 `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；fdt `83ba0217…`/24,293；ramdisk `9573d4e1…`/99,732,056）；装载 **0x87000000**（`tftp_bytes=116846255`），banner #149。
- **G1 28/28**：22 boot 模块按序（15 base+7 late）、`bridge2_netfilter` 首次上板（`Bridge firewalling registered`）、27 件真实字节与清单全配平、on-demand 5 件（slhc→ppp_generic/mesh/ovpn/macsec/bonding）装载、串口/dmesg 0 Oops/WARN/BUG、write-sect **0/0**。
- **sysctl/D-B**：首跑（测试写入前）官方用户态可见值 **1/0/0/0/0/0 PASS**；重载后 intrinsic **1/1/1/0/0/0**、读 `bridge-nf-call-iptables` 触发 `admin_enable`、写 0→`admin_disable`/写 1→`admin_enable` PASS；每桥 sysfs `1junk` 拒绝、0/1 可写。
- **硬件数据面 56/56**（官方 `use-ip-firewall=yes`；promo `tun.ko` 建 TAP 仪器口 + 真实 `ether3`→OpenWrt peer 线，官方交互式 CLI 编程 + `/ros/iptdump2`/`/ros/iptdump` 内核真值）：ebtables filter 内核 `nentries=1/verdict=-2`、真实 L2+IPv4 帧丢弃（delta=(734,4)）与错端口负例（转发/计数 0）；nat snat `target=snat ethproto=0x0800`，IPv4 源 MAC→`02:11:22:33:44:55`、`mac-protocol=ipv6` 时 IPv6→`02:66:77:88:99:aa`；xt_physdev in/out-bridge-port 命中/负例 + **卸载→refcount0→重加规则自动重载 parity**；IPv4/IPv6 use-ip-firewall 开/关可见性；ARP 转发且 arptables 无 D-B；**metrics 1200/1500 → 分片 1196/452 + 对端重组回包（W4-B2 硬件待证闭环）**。
- **spot 13/13**：bridge2 FDB/ATU、C5 `table=2048 truncated=0 seq` 递增、C6 静态 FDB、mesh 控制面 `ethernet-bridge`、S-11 生命周期。
- **ovpn 18/18**：晋级件 `ovpn.ko 32b82f5f…` 已装载；UDP AES-256-GCM 官方 add 亚秒、monitor connected、双向 ICMP 5/5、隧道 HTTP 200 marker、密文 pcap opcode9=51 且明文 marker=0、板/对端 0 解密错误。
- **清理/终态**：对象/证书/文件全清、`use-ip-firewall` 恢复 `no`、`allow-fast-path` 恢复默认、`keymat-provider default`（清证书时官方新建）删除；**/export 对基线 `board17_wp12y/11_attrib_b28/g1/ros_export_baseline.txt`（`a6fecc31…`）added=0/removed=0（断电前采集，补上一会话遗漏）**；write-sect 0/0；断电 hold 33 s → relay `c110…`、ping 100% loss、**板卡 OFF**；最终串口 378,346 B sha256 `12f6c2ff783931a54e46440b875b16b4c546b147c45d50f25ff6e7b7dec85f29`；Boot #56 **未用**；单飞锁释放；lab 对端容器 macvlan/进程/资产已移除。
- **异常/判据修正（如实）**：① 准备报告 kernel 全称哈希第 51 位笔误（`…f3977b…` vs 实测 `…f3978b…`），以实测件为准；② `out-bridge-port` 规则必须官方 `/interface bridge settings set use-ip-firewall=yes` 才有效，手工写 `bridge-nf-call-iptables` 会被官方 net 守护进程在规则重建时改写（实测多次 admin_enable/disable 竞态），本波以官方开关为准；③ 首跑仪器缺陷（marker 过滤、stats/ping 解析、sysctl 复跑遗留值）保留于 `logs/g1_first_run.log`、`logs/g1_second_run.log`、`logs/datapath_run1..3`。
- **证据**：`$S/board55_w5b/`（`report.md`、`SHA256SUMS`（220 件，`28a12c4e…`）、`10_g1/`、`20_sysctl/`、`30_datapath/`、`40_spot/`、`50_ovpn/`、`90_cleanup/`、`91_g6verify/`）。

### 台账核对（Boot #55）

- `results.jsonl` 新行 **`WP12S11R14-K149-PROMO` PASS**（batch `WP12S11R14`；append-only）。
- 判定面板：G1 28/28、数据面 56/56、spot 13/13、ovpn 18/18、清理 7/7，均 PASS；无 FAIL/PARTIAL 终态行。

## Boot #56 — 用户请求设备启动：生产 #149 FIT 健康启动（kernel #149，2026-12-07）

- **目的**：用户请求启动 XG 设备进入当前生产 FIT（boot54/kernel #149），健康核验后**保持运行**（不执行断电清理）。
- **镜像**：FIT `xg-md-fwdfast-p0-boot54-k149-promo.itb` sha256 `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；fdt `83ba0217…`/24,293；ramdisk `9573d4e1…`/99,732,056）；装载 **0x87000000**（`tftp_bytes=116846255`，0x86000000 未使用），banner `Linux version 6.18.60 … #149 SMP`。
- **协议/身份**：单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder），结束释放；relay `C0 01` → `c1100000000100000000000000`（13 B，c1 前缀；预检与驱动各一次）；通道映射沿用 W5-B（容器 `/dev/ttyACM1` ← host ttyUSB1 控制台；容器 `/dev/ttyUSB0` ← host ttyUSB0 relay）；断电 hold 32 s 期间串口 0 B。
- **启动**：`D0 00` 上电 → U-Boot `AN758X>` prompt（+37 s）；PHY10 workaround 回读 `BMCR=00a51840`/`PMSR=0`；瞬态 `setenv bootargs`（839 B 精确 22 模块行，行 sha `0727438a…`、文件 sha `dbfa45cf…`）覆盖 FIT 旧 12 模块 FDT 值；`tftpboot 0x87000000` → `Bytes transferred = 116846255` → `bootm 0x87000000`；**未 saveenv、无 flash/NAND 写入**。
- **健康（18/18 PASS，`10_health/health_result.json`）**：banner #149；内核 cmdline 22 模块 bootargs 精确；串口 22 条 compat insmod 精确顺序（kernel 消息与 compat 行中线交错，按“删除带时间戳内核行连同换行”重构后 22/22）；`/proc/modules` 22/22 全在且载序一致（switch→bridge2→bridge2_netfilter、nf_tables 先于 ebtables；xt_physdev/xt_misc refcnt 0 仍在，官方用户态后续可按 refcnt 0 卸载——board55 已知行为）；串口与 dmesg **0 Oops/WARN/BUG**；write-sect **0/0**（官方 CLI `/system resource print`）；管理 IP `192.168.50.136` ping 2/2（0% loss）+ SSH banner `SSH-2.0-ROSSSH`；官方 CLI 7.26beta7、board-name `xg-040g-md`、identity `ax3-lab`。
- **终态（用户要求，未断电）**：结束时（uptime 15m54s）复检 **8/8 PASS**：write-sect **0/0**、22 boot 模块仍在、串口/dmesg 0 crash、ping/SSH 正常；**板卡保持 RUNNING**；串口捕获 900 s 归档 `$S/board56_boot_20261207/serial/b56-boot56.log`，68,098 B，sha256 `75a9449809b6449f4d3e4d459a44a1856a2d8021ac5563bad658db85bd3f942b`；单飞锁释放。
- **判据说明（如实）**：串口 kernel 消息与 compat 行中线交错，直接正则仅得 20/22；按内核行重构后 22/22（首跑快照保留于 `10_health/`）。模块 22/22 与 Boot #55 的 20 件不矛盾（后者为 6m20s 后官方按 refcnt 0 卸载 xt_physdev/xt_misc；本 boot 至 15m54s 仍全在）。
- **证据**：`$S/board56_boot_20261207/`（`report.md`、`SHA256SUMS`、`00_preflight/`、`10_health/`、`serial/`、`logs/`；驱动事件 `logs/driver_events_b56.txt`，marker `serial/b56-boot56.log.marker`）。


## Boot #57 — W6-A 官方 `/system/shell` parity 板级确认（kernel #149，2026-12-07）

- **目的**：用户指令“open the official /system/shell command”；执行 RAM-only 重启至 W6-A shell-parity FIT，验证官方 option 包布局门控、官方 console `.mem` 恢复与 SW-13 无回归；结束**保持 RUNNING**（S-6）。
- **镜像**：FIT `xg-md-fwdfast-p0-boot57-k149-shell-parity.itb` sha256 `db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32` / 116,846,263 B（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；fdt `83ba0217…`/24,293；ramdisk `266056d7…`/99,732,056 B。相对 boot54 生产 initrd `9573d4e1…` **仅 2 个成员变化**：`/init` `f659b641…`（option 布局）与 `ros/nova/lib/console/1073741824.mem` 官方 `77810ccc…f7e2`）。装载 **0x87000000**（`tftp_bytes=116846263`；0x86000000 未使用），banner #149。
- **回归确认与修复（如实记录）**：boot54 生产 FIT（`122e793c…`）的 ramdisk `9573d4e1…` 内嵌 **Lever B `.mem` `5a566ab8…0b13`**，即 Boot #54–#56 运行态并非官方 `.mem`；本次 Boot #57 preflight 在运行中的 Boot #56 上经 dbgsh 复读 `.mem`=`5a566ab8…`、`/init`=`a61e2478…`、`/system/shell`→`bad command name shell` 确认。Boot #57 parity initrd 将该成员恢复为官方 `77810ccc…f7e2`，板级 dbgsh 实读一致；SW-13 不再回退。
- **协议/身份**：单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 479776），结束释放；relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀；查询时板卡 RUNNING，驱动内查询同值）PASS；通道映射沿用 W5-B（容器 `/dev/ttyACM1` ← host ttyUSB1 控制台；`/dev/ttyUSB0` ← host ttyUSB0 relay）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00` 上电；U-Boot `AN758X>` prompt；PHY10 workaround 回读 `BMCR=00a51840`/`PMSR=0`；瞬态 `setenv bootargs`（840 B，文件 sha `dbfa45cf6d1cf0c0fd9b563fe42db9496a30ef14a64440a9d77ff68191595f31`；22 模块行与 `$S/bridge2_netfilter/promotion_bootargs_20261207.txt`（`934ec793…`）的 ros.insmod 15 项 / ros.insmodlate 7 项 / delay 逐字一致）覆盖 FIT 旧 12 模块 FDT 值；`tftpboot 0x87000000` → `Bytes transferred = 116846263` → `bootm 0x87000000`；**未 saveenv、无 flash/NAND 写入**。
- **行 a 启动健康（27/27 PASS，`10_health/health_result.json` `8a9f40a9…`）**：banner #149；cmdline 22 模块；串口 22 条 compat insmod 精确顺序（重构后 22/22）；`/proc/modules` 22 个 boot 模块 + `roscompat`（共 23 行），载序 switch→bridge2→bridge2_netfilter、nf_tables 先于 ebtables；串口/dmesg **0 Oops/WARN/BUG**；write-sect **0/0**；guest `.mem`=`77810ccc…f7e2`、`/init`=`f659b641…`；串口 `compat: /bndl/option mounted from /option`、`compat: /pckg/option -> /bndl/option`，Features 行含 option；`/ros/bndl/option` bind 目录、`/ros/ram/pckg/option` 符号链接、`/ros/ram/syscap` 不存在；管理 IP ping 2/2、SSH `SSH-2.0-ROSSSH`。
- **行 b `/system/shell`（9/9 PASS，`20_shell/shell_result.json` `d7ddbaf6…`）**：`/system/shell cmd="echo BOARD_PARITY_OK; id; pwd"` → `BOARD_PARITY_OK`、`uid=0 gid=0`、`/flash/rw/pckg`；`sh cmd="echo ALIAS_PARITY_OK; id"` → `ALIAS_PARITY_OK`、`uid=0`；交互式 `/system/shell` 进入 option 包 bash（`/flash/rw/pckg #`），`echo INTERACTIVE_OK`/`id`/`pwd` 正常，`exit` 返回 CLI；`TAB:/system/` 含 `shell`（转录 `parity_shell_transcript.txt` `4173d2b6…`）。与 W6-A QEMU 结果一致。
- **行 c SW-13 回归（PASS，判据澄清；`30_sw13/sw13_result.json` `82a103dd…`）**：40 探针 **absent=40**（23 `bad command name` + 17 `syntax error`）、empty=0/table=0，负控 `bad command`；TAB 基线 13 项官方 S1 全在、Music **0**；额外 2 项 `prbs`/`debug` 为官方 S1 隐藏子项：`.mem` 记录 `prbs`（VA `0x4002322c`，flags `0x20004288`）于 +0x88、`debug`（VA `0x40093dd4`，flags `0x00004258`）于 +0x58 引用 syscap 表达式对象 `0x40020d58`（`{vtable 0x4020022c, expr 0x4002fd30, len 1}`，表达式字节 `0x12` = feature option；REA `ev_71baaa6f…` = `FUN_000ad504(0x12)`→`hasFeature(0x12)`）。W6-A 使 `hasPackage("option")` 成立后，按官方门控恰好这两项可见（`prbs print` 返回 4 端口；`debug print` 空表），而 `qos`/`l3hw-settings` 无该引用仍 absent，`get` 无该引用且不在 TAB（解析为空表 no such item）——属 option parity 的官方结果，非 Lever B/Music 回归；S1 七菜单与 Boot #53 官方 `.mem` 清洁基线结构一致（host/rule/vlan/port-isolation/reset-counters 完全相同；port 仅 lan3 `R` 链路标志为动态差异；reset-counters 空输出=板级基线）。
- **行 e 终态（用户要求，未断电；`40_final/final_state.json`）**：uptime 复检 **6/6 PASS**：ping 3/3（0% loss）、SSH banner `SSH-2.0-ROSSSH`、write-sect **0/0**、boot 模块在位、dmesg 0 crash；**板卡保持 RUNNING**。串口 900 s 捕获 85,367 B sha256 `d91912976209aa0439317b176ad5a5f64f67efd480caded27acf9743f2889b4a`（`$S/board57_shell_20261207/serial/b57-boot57.log`；驱动事件 `logs/driver_events_b57.txt` `6721890c…`）。
- **台账**：`results.jsonl` 1494→1495 行，新增 `TC-SYSTEM-SHELL-PARITY` **PASS**（batch `W6A-SHELL-PARITY`；append-only），sha 见行后记录。
- **证据**：`$S/board57_shell_20261207/`（`report.md`、`SHA256SUMS`、`00_preflight/`、`10_health/`、`20_shell/`、`30_sw13/`、`40_final/`、`serial/`、`logs/`、`tools/`）。

## Boot #58 — PON Phase B 真机验证（验证 FIT 失败，按 runbook 回退生产 boot54；kernel #149，2026-12-07）

- **目的**：用户指令 PON Phase B 真机首验——EN7581 PON 物理口经 fast-path 框架（en7581_fp provider + airoha-xpon + PONWRT 用户态），含 ponwrt 参数配置与诚实 LOS/no-sync 状态；RAM-only（S-6）。
- **验证镜像**：FIT `xg-md-phaseb-pon-k149-leds.itb` sha256 `7ded0e587a487f911c6b9a123c0ec2dabd09889ff7982807af7f10cd1ffcac37` / **121,430,399 B**（kernel **#149** `5402b2ba…8b6`/17,088,104 B；fdt `53353bb1…`（`pon0-*`→`eth5-*` LED 候选）；ramdisk `ecc92144…`/104,316,208 B）；装载 **0x87000000**（`tftp_bytes=121430399`），banner #149。
- **bootargs**：瞬态 `setenv`，959 B 行（文件 sha `ae88032f…`、行 sha `d6a2c608…`）= 生产 22 模块行 + `ros.bg=…,/usr/sbin/pon-launch` + `ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko` + `ros.insmodpondelay=45`；未 saveenv、无 flash 写。
- **协议/身份**：单飞锁全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>` prompt；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only。
- **行 a（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块 Live**（23 baseline+3 PON；载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口 compat **25 条 insmod 精确顺序**（15 early+7 late+3 PON）；串口/dmesg **0 Oops/WARN/BUG**；guest `.mem`=`77810ccc…f7e2`、`/init`=`343dc269…`（Boot #57 双修复保持）。
- **行 b（FAIL，核心）**：`eth5 ready … QDMA1 provider ready` 与 `QDMA1 started` 成立；`PON data path uses the en7581_fp provider` 自 52.626 s 起 ~100 Hz 刷屏（串口 **83,030 行**），但 `PON resources bound to eth5` **0 次**，xpon probe 未完成。kretprobe：`airoha_xpon_probe`/`airoha_xpon_identity_init`/`en7572_probe` 均返回 **-517（-EPROBE_DEFER）**，同属 deferred-probe kworker 循环。根因：DT 的 `pon-serial@1a`（phandle 0x25）与 `optical-front-end@50/calibration`（phandle 0x2c）位于 `ubi-volume-factory`(volname "ri") 的 nvmem-layout；本 boot UBI 未 attach（`/sys/class/ubi` 仅 `version`、`/sys/bus/nvmem/devices` 仅 mtd0–3），两处 `devm_nvmem_cell_get()` 永久 defer。归类 **P-B-05**（provider 真机运行期绑定）为主、**P-B-04**（EN7572 calibration/BOSA 源）为伴。
- **行 c（FAIL）**：无 omci0/oam0、无 `/sys/class/net/eth5/xpon`、无 `eth5-*` LED triggers；genl xpon family 随 module_init 注册但因 probe 未完成无对象（auth-free dump 工具缺失，PENDING）。
- **行 d（FAIL，诚实）**：pon-launch 14.647 s 启动，134.724 s `timeout after 120s: eth5 xpon/omci0 absent; not starting airoha-pond`；无 airoha-pond；`ponctl list/status/mode set/identity set` 均 `PON device 'eth5' was not found or has no xpon binding` RC=1；`pondctl status/events` RC=1（os error 2）；无假 online。
- **行 e（PENDING-CREDENTIALS）**：官方 CLI 认证不可得（ROS_* 未提供；SSH 仅 banner `SSH-2.0-ROSSSH`；串口 CR 探测无交互 CLI），PON@pon1/waiting-for-link-up 与 bridge/mesh/ovpn 交付集 spot 无法读取；非认证证据：ping 2/2、eth5 down MAC 02:dd:57:d4:b6:f7、23 baseline 模块、官方 daemon 运行。
- **回退（按 runbook）**：断电 ≥32 s → 生产 FIT `xg-md-fwdfast-p0-boot54-k149-promo.itb`（`122e793c…`/116,846,255 B、生产 22 模块 bootargs `dbfa45cf…`）→ banner #149、**23 模块**（22+roscompat，无 PON）、`eth5` down/MAC F7、ping 3/3、`SSH-2.0-ROSSSH`、dmesg crash 0；**板卡保持 RUNNING**。
- **write-sect / export diff**：因官方 CLI 认证不可得，两者记 **PENDING-CREDENTIALS**（无 saveenv、无 flash/NAND 写，RAM-only 证据成立）。
- **串口**：验证 `serial/b58-boot58.log` 7,460,266 B sha256 `5b6d009e816a21242aff50620dde95fac2c19de7679a9965aa8281471760c759`；回退 `serial/b58-rollback-boot54.log` **73815 B** sha256 `d40016d4793b30a34f7abcab14e0ff4f3d36735edb144572a1844bacab586767`。
- **台账**：`results.jsonl` 1495→1496 行（sha `f26284fc…`→`c18489d6…`），新增 `XG040G-PON-PHASEB-001` **FAIL**（batch `PON-PHASEB-B58`）。
- **证据**：`$S/board58_pon_20261207/`（report.md、SHA256SUMS、result_b58.json、serial_analysis_b58.json、20_provider/kprobe_probe_defers.txt、nvmem_ubi_runtime.txt、dtb_nvmem_cells.txt、40_ponwrt/、60_final/、serial/）。

## Boot #59 — PON Phase B DT-parity 修复真机验证（内核 #149，2026-12-08）

- **目的**：验证 Boot #58 根因修复（移除 r70 DTS 两处 UBI nvmem consumer 引用，恢复 m18 DT 语义）在真机上的效果——xpon 经 en7581_fp provider 成功绑定、omci0/oam0 与 eth5-* LED trigger 出现、PONWRT 参数配置生效、状态诚实显示 LOS/no-sync；RAM-only（S-6）。
- **镜像**：FIT `xg-md-phaseb-fix-k149-leds.itb` sha256 `1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4` / **121,430,319 B**（kernel **#149** `5402b2ba…8b6`/17,088,104 B；DTB leds-fix `cd34284b…`/24,213 B；ramdisk `ecc92144…`/104,316,208 B）；TFTP `/srv/tftp/xg-md/`，装载 **0x87000000**（`tftp_bytes=121430319`），banner #149。
- **bootargs**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f…`、行 sha `d6a2c608…`）= 生产 22 模块行 + `ros.bg=…,/usr/sbin/pon-launch` + `ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko` + `ros.insmodpondelay=45`；**未 saveenv、无 flash/NAND 写**。
- **协议/身份**：单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 534437；Boot #58 遗留 orphan holder 509630 已先清理并记录），结束释放；relay `C0 01` → `c1100000000100000000000000`（13 B，`c1` 前缀；板卡因前次中止尝试处于 OFF 态）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>` prompt（+37 s）；PHY10 workaround 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`）。
- **风暴门（PASS）**：`PON data path uses the en7581_fp provider` **恰 1 次**、`PON resources bound to eth5` **恰 1 次**；串口总 **76,068 B**（300 s 增长 45,266 B、5 min 窗口 60,746 B，远低于 1 MB 阈值）；无 deferred-probe 重复、无 default PON serial 警告。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline + 3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；guest `.mem`=`77810ccc…f7e2`、`/init`=`343dc269…`（Boot #57 双修复保持）。
- **行 b Provider + PON 对象（PASS，核心修复证明）**：`PON resources bound to eth5; mode=xgpon, MAC irq=28, PHY irq=29`（56.886 s）；`PON data path uses the en7581_fp provider`（56.809 s）；`PON LED triggers registered: eth5-registration, eth5-los, eth5-online`；`OMCI/OAM raw-PDU interface omci0/oam0 registered`（56.86 s）；`/sys/class/net/eth5/xpon` 链接与 5 项属性齐全；EN7572 erased fallback（calibration unavailable -2、BOB A0/A2 empty、MD32 initialized `los=0x01`）各 1 次；identity 内核默认 none→用户态设置（selftest 记录 eth5 up 前 active=none，launcher ponctl-identity status=0，读回 `4c41420000000001`）。**限制（如实）**：kernel #149 未含 leds-gpio 驱动，DT 平台设备 `leds` 未绑定，led-1/2/3 物理 LED 类设备未实例化，故“LOS 亮、registration/online 灭”的物理呈现不可验证（trigger 已注册、底层 `los=0x01`/`optical_signal=false` 诚实；非本修复引入）；genl xpon family 仍记 PENDING（guest 无 auth-free dump 工具）。
- **行 c PONWRT 用户态（PASS，含 P-B-10 环境修复）**：pon-launch 自检 `kernel PON objects present after 43s`、ponctl-mode/identity status=0、eth5/omci0 up ok、`airoha-pond started pid=1105`、done；`ponctl list`→`device=eth5 controls=oam0,omci0` RC=0；`ponctl mode set xgpon`、`ponctl identity set --serial 4C41420000000001 --registration-id default` 均 RC=0 且 sysfs/ponctl 读回一致；`ponctl status --json` 诚实：`lifecycle=wait-optical-signal`、`optical_signal=false`、`rx_power=-40.0000`、`onu_state=O1`、`service_ready=false`（无假 online）。**新发现 P-B-10**：initramfs `/var/run`→`/rw/run`→`/flash/rw/run` 不存在，launcher fork 的 airoha-pond 在 UnixListener bind ENOENT 退出（串口 `No such file or directory (os error 2)`、selftest `pondctl-status status=256`）；RAM-only 环境修复（`mkdir /var/run` + 权威 `/ros/etc/config/pon` + 重启 airoha-pond pid=1285）后 `pondctl status` RC=0（`channel_available=false`、`backend_state=inactive`、`authentication_status=null`）、`pondctl events` RC=0（`OMCI daemon started`）；下达 initrd/launcher 须自建 `/var/run`。
- **行 d RouterOS 官方面（非认证项 PASS；CLI 行 PENDING-CREDENTIALS）**：管理 IP ping 2/2（0% loss）、`SSH-2.0-ROSSSH`、官方 daemon（loader/net/sstore/moduler 等）运行、eth5 down MAC `02:dd:57:d4:b6:f7`；PON@pon1/waiting-for-link-up 等官方 CLI 行因无 `ROS_*` 记 PENDING-CREDENTIALS（不落盘、不猜、不暴力）；**write-sect 与 /export 同记 PENDING-CREDENTIALS**（RAM-only/无 saveenv 成立）。
- **台账**：`results.jsonl`（append-only，latest-by-id）新增 `XG040G-PON-PHASEB-001` **PASS**（batch `PON-PHASEB-B59`，覆盖 Boot #58 同 ID FAIL 行）；本板账 Boot #59 段。
- **串口**：`serial/b59-boot59.log` **76,068 B** sha256 `e162c63c886e4e318a153b677b4f11d9cb58ccb33cf9df1d4c6c45bcfc1142ca`；driver 事件 `logs/b59_boot_driver.log` sha256 `b0bbc0d0…`；marker `serial/b59-boot59.log.marker` sha256 `63f7d5a7…`。
- **终态**：板卡 **RUNNING**（修复 FIT 栈；无回退条件触发）；单飞锁释放；串口归档；write-sect/export 见上。
- **证据**：`$S/board59_pon_20261207/`（`report.md`、`SHA256SUMS`（80 件，`acde64cb…`）、`result_b59.json`、`run1_result_b59.json`、`00_preflight/`、`10_health/`、`20_provider_pon/`、`30_ponwrt/`、`40_parity/`、`50_final/`、`serial/`、`logs/`、`tools/`）。修复依据 `phaseb_fix_20261207.md` sha256 `17e4bf31…`。

## Boot #60 — PON 菜单层组件真机验证（kernel #149，2026-12-08）

- **目的**：验证 W10-A 交付的菜单层组件——P-B-10 永久修复、pon-provider（program 0x6c）在真实 PON 状态上的行为、WinBox/webfig 注入与缓存键轮换、官方 CLI 无回归（本 FIT 故意不含 CLI `.mem` 注入）、SW-13 字节平价与交付集 spot；RAM-only（S-6）。**判定 PARTIAL**（a/b/d/e/f 成立；行 c 发现 D1/D2 两项缺陷）。
- **镜像**：FIT `xg-md-boot60-w10a.itb` sha256 `09eba386…0018de` / **121,598,987 B**（kernel **#149** `5402b2ba…`/17,088,104 B；DTB leds-fix `cd34284b…`/24,213 B；W10-A initrd `4c02788a…`/104,484,876 B，关键成员 7/7 逐字节核验；pon-launch `bae20198…`、pon-provider `471b29e4…`、trace.so `7a384562…`、WinBox JG `fd362f85…` + roteros.info `c2106323…`）；TFTP `/srv/tftp/xg-md/`，装载 **0x87000000**（`tftp_bytes=121598987`），banner #149；既有 FIT（boot54/boot57/phaseb-pon/phaseb-fix）逐一保留且哈希复核不变。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f…`、行 sha `d6a2c608…`，逐字复用 Boot #58）= 生产 22 模块行 + `ros.bg=…,/usr/sbin/pon-launch` + `ros.insmodpon` 三模块 + `ros.insmodpondelay=45`；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 587760；预检无 stale orphan），结束释放；relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀，板卡运行态）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard **PON_BOUND_OK**（`PON data path uses the en7581_fp provider` 恰 1 次、`PON resources bound to eth5` 恰 1 次，300 s 增长 52349 B）；guest `.mem`=`77810ccc…f7e2`、`/init`=`343dc269…`；官方 loader `50089c18…`/mproxy `e4cf19cd…`/libumsg `e8182610…` 不变；W10-A 三件（launcher/provider/trace.so）与 initrd 成员逐字节一致。
- **行 b P-B-10 永久修复（PASS，板级证明）**：无人工 mkdir/重启；串口 `pon-launch: P-B-10: /var/run ready (airoha-pond socket dir)`（14.653 s、58.007 s 两次），`airoha-pond started pid=1128` 且 ps 同 pid 常驻；socket=`/ros/flash/rw/run/airoha-pond.line0.sock`（RouterOS 根视图 `/ros/var/run→/rw/run`；dbgsh 的 `/var→tmp` 为另一视图，用 `chroot /ros` 复核）；`pondctl status` **RC=0**（`channel_available=false`、`backend_state=inactive`、`authentication_status=null`，诚实无 OLT）、`pondctl events` **RC=0**（`OMCI daemon started`）；launcher 自检亦记录 `pondctl-status status=0`。
- **行 c Provider + 真实 PON 状态（PARTIAL）**：provider 由 loader 启动（pid 980；`hasHandler0=0x1`、publish/`AMap object publish sent`；6 s 采样 jiffies 0→0，无 spin，load≈0.35）。真实状态（官方 genl + driver debugfs 同源核验）：mode=xgpon（`PON resources bound to eth5; mode=xgpon` + debugfs configured/active_mode）、identity `4c41420000000001`、MD32 `los=0x01`、`lifecycle=wait-optical-signal`、`optical_signal=no`、`rx_power=-40.00`（raw 0x0001，诚实 -40 dBm 类）、`onu_state=O1`、`service_ready=no`；provider 映射 8/8 与官方 `ponctl status --json` 一致。**D1（缺陷）**：交付 FIT 未挂载 debugfs——provider 唯一状态源 `/sys/kernel/debug/airoha-xpon-eth5/*` 冷启动不存在，启动 self-test/getall 为空（已观测）；本次按 RAM-only 以 `mount -t debugfs -o ro`（MOUNT_RC=0）复核到真值，但该挂载**不属于镜像**、重启即失。**D2（缺陷）**：`provider_w10a.c:1157` 的 `snprintf(phy, sizeof(phy), "%%s", sig)` 在 frontend 无 `phy_ready` 且 `pcs.signal_detected=1` 时把 `phy_ready` 写成字面量 `"%s"`（应取信号值），需下版一行修复。其余限制：live getall/WinBox 实点 PENDING-CREDENTIALS（当前运行实例因 ro mount 已可真值显示）。
- **行 d WinBox/webfig 注入（PASS；GUI USER-VISIBLE）**：设备 `/ros/home/web/webfig/roteros.info`=`c2106323…`（116 B，`unique: "roteros-49b6827495d96165.jg"`、`size: 950150`、crc/version 保留）、`roteros-49b6827495d96165.jg.gz`=`fd362f85…`（115,168 B），`roteros.jg.gz →` 新名；管理口 HTTP 实测 `roteros.info` 200/116 B、`roteros.jg.gz` 与新唯一文件均 200/115,168 B 且响应体逐字节同哈希。WinBox `Interfaces → PON`（Line/OMCI/OAM/Status 四 tab）实点 PENDING-CREDENTIALS，**USER-VISIBLE 留给用户**。
- **行 e 官方 CLI 未回归 + SW-13（hash-parity PASS；行为 PENDING-CREDENTIALS）**：本 FIT **未装载任何 CLI `.mem` 注入**（console 目录无 `1342177280.mem`）；主 DB 官方 `77810ccc…f7e2`、`/init` `343dc269…`、官方 ELF 哈希不变——与 QEMU 已验证 W10-A 构建**字节平价**；SW-13 40 探针（absent=40/empty=0/table=0）、TAB 15、S1 七菜单与官方 pon1 属性面因无 `ROS_*` 记 **PENDING-CREDENTIALS**（不伪装行为 PASS）。另有 apk 侧 1166016512.mem 等 bundle 属官方运行期视图，非注入。
- **行 f 交付集 spot（非认证项 PASS；CLI spot PENDING-CREDENTIALS）**：bridge2/bridge2_netfilter/switch/packet_hook/en7581_fp/nf_tables/xt_physdev/xt_misc/ebtables/ebtable_*/imq/portinfo/air_en8811h 全在；`/proc/sys/net/bridge/*` 六项存在；`bridge2.ko` `adfb1157…`、`bridge2_netfilter.ko` `630e0878…`、`mesh.ko` `10eb30b5…`、`ovpn.ko` `32b82f5f…`、`macsec.ko` `dac722de…`、`switch.ko` `eb1b254a…`、`packet_hook.ko` `10d7909b…` 设备文件与 initrd 逐字节一致；mesh/ovpn 工具在；loader/mproxy/sstore/moduler/net 等 daemon 运行；管理口 ping 3/3、`SSH-2.0-ROSSSH`。bridge FDB/mesh active-port-type/ovpn CLI spot PENDING-CREDENTIALS；write-sect 与 `/export` 同记 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-MENU-001` **PARTIAL**（batch `PON-MENU-B60`，failures=D1/D2；append-only）；本板账 Boot #60 段。
- **串口/终态**：`serial/b60-boot60.log` **79385 B** sha256 `fbc823455379fcfd72c5f094af3a8963dbf20d68ed0db99f718b0ea3b462d532`；marker `c8cb1f6937db13ff2643c7b98b7e3fcdaacee15345e77c80b99e87a403bbde97`；driver 事件 `29757fd355c64e79842a7a6f0cdaeb443fdb10dbad29495d2889ae93e24fc066`。板卡 **RUNNING**（Boot #60 FIT，未触发回滚）；运行期 debugfs ro 挂载保留（RAM-only，非镜像内容），单飞锁释放，串口归档。
- **证据**：`$S/board60_menu_20261207/`（`report.md`、`SHA256SUMS`、`result_b60.json`、`row_b60.json`、`00_preflight/`、`10_health/`、`20_provider_pon/`、`30_menu/`、`40_menu/provider/`、`50_final/`、`60_spot/`、`serial/`、`logs/`、`tools/`）。W10-A 依据：`$S/pon_campaign/menu_impl_20261207.md`（sha `bfeabcb4…`）。

## Boot #61 — W10-B parser 修正 + D1/D2 真机验证（kernel #149，2026-12-08）

- **目的**：验证 W10-B 的三项交付在真机冷启动的行为——(1) `1342177280.mem` 子菜单（w10sub）注入加载且无崩溃、官方 CLI 面字节平价；(2) D1：init 在 loader 之前只读挂载 debugfs，provider 状态源为真值；(3) D2：`phy_ready` 不再输出字面量 `%s`；RAM-only（S-6）。**判定 PARTIAL**（全部非认证行为门成立；字面客户端 getall/0x223 捕获 PENDING-CREDENTIALS，且发现 provider 启动早于 xpon 驱动的顺序问题）。
- **镜像**：FIT `xg-md-boot61-w10b.itb` sha256 `2af4b821…ee502c` / **121,731,047 B**（kernel **#149** `5402b2ba…`/17,088,104 B；DTB `cd34284b…`/24,213 B；initrd `884100a9…`/104,616,940 B；成员：`/init`=`a1ec8a3a…`（D1）、`pon-provider`=`f7f550ab…`（D2 修复）、`1342177280.mem`=`82453a9a…`（131,976 B）、`1073741824.mem`=`77810ccc…`、`pon-launch`=`bae20198…`、`trace.so`=`7a384562…`、webfig `c2106323…`/`fd362f85…`；FIT kernel/fdt/ramdisk 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`，装载 **0x87000000**（`tftp_bytes=121731047`），banner #149；既有 FIT（boot60/phaseb-fix/boot54/boot57/phaseb-pon）逐一保留且哈希复核不变。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f…`、行 sha `d6a2c608…`，沿用 Boot #60 已证行）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 683392；预检无 stale orphan），结束释放；relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard **PON_BOUND_OK**（provider 恰 1、bound 恰 1，360 s 增长 0 B）；guest 主 DB `77810ccc…`、注入 `.mem` `82453a9a…`、`/init` `a1ec8a3a…`、provider `f7f550ab…`、launcher `bae20198…`、trace `7a384562…`；官方 loader/mproxy/libumsg 哈希不变；console 目录含官方+注入两个 `.mem`。
- **行 b D1 冷启动（PASS；字面 getall PENDING-CREDENTIALS）**：串口 `compat: D1 debugfs mounted ro at /ros/sys/kernel/debug` 恰 1 次且早于 `compat: exec /nova/bin/loader`（offset 28559 < 37953）；`/proc/mounts`=`debugfs /ros/sys/kernel/debug debugfs ro`；provider 命名空间 `/proc/974/root/sys/kernel/debug/airoha-xpon-eth5/*` 真值：mode=xgpon、lifecycle=wait-optical-signal、optical_signal=0、rx_8472=0x0001（-40.00 dBm 类）、signal_detected=1、phy_ready=1、onu_state=O1、onu_id=1023；串口 `MD32 initialized … los=0x01`（56.76 s）、`PON resources bound to eth5; mode=xgpon`（56.89 s）、identity `4c41420000000001`；官方 `ponctl status --json`（launcher 冷启动自检 + 本次实测）与同一 `pon_status_json()` 派生的 getall 期望 **8/8 一致**。**发现**：provider 于 ≈16.0 s 启动（`/proc/974/stat` starttime=1601 jiffies），早于 xpon insmod（52.6 s）与 debugfs 文件出现（≈56.9 s），故一次性启动 self-test 为空——下一波应让 launcher 在 PON objects 就绪后再拉起 provider。字面 `/ros/ram/pon-rep.bin`（仅 GETALL 请求写出）因无 CLI/WinBox 客户端记 **PENDING-CREDENTIALS**。
- **行 c D2（PASS；字面 0x223 捕获 PENDING-CREDENTIALS）**：provider 二进制 `f7f550ab…`（W10-B 修复版）；源码 `snprintf(phy,sizeof(phy),"%s",sig)`；实机分支输入成立（frontend 无 `phy_ready`、pcs.signal_detected=1）→ `pon_status_json` phy="1" → `pon_fill_status` json_bool → getall 0x223=`yes`（派生）；provider 日志/自检无字面 `%s`；QEMU 捕获 `pon-rep-populated.bin`（`09f52576…`）0x223=yes。
- **行 d `.mem` 注入实活（PASS；行为面 PENDING-CREDENTIALS）**：`/ros/nova/lib/console/1342177280.mem`=`82453a9a…`（131,976 B）；官方 parser（pid 1065）`maps` 同时映射 `1073741824.mem@0x40000000` 与 `1342177280.mem@0x50000000`（filename 十进制=base 规则，子菜单记录已装载）；parser/provider `LD_PRELOAD=/trace.so`；`/ros/ram/pon-table.log`/`pon-parser-table.log` 均含 `w10a-table: PRinf/HDinf patched`；串口 `Console has crashed`=0、Oops/WARN/BUG=0；官方树字节平价（主 DB/官方 ELF/webfig 不变，initrd 相对 Boot #60 仅新增该 `.mem`）。SW-13/TAB-15/S1 行为面 PENDING-CREDENTIALS（QEMU 参考 48 探针 0 差异、TAB 15/15）。
- **行 e WinBox/webfig（PASS；GUI USER-VISIBLE）**：`roteros.info`=`c2106323…`（116 B，unique/size 950150 保留）、`roteros-49b6827495d96165.jg.gz`=`fd362f85…`（115,168 B）；管理口 HTTP 三文件 200 且响应体逐字节同哈希；WinBox `Interfaces→PON` 实点 USER-VISIBLE（无凭据，留给用户）。
- **台账**：`results.jsonl` 新增 `XG040G-PON-MENU-002` **PARTIAL**（batch `PON-MENU-B61`；failures=字面 getall PENDING-CREDENTIALS + provider/xpon 启动顺序发现；append-only）；本板账 Boot #61 段。
- **串口/终态**：`serial/b61-boot61.log` **78134 B** sha256 `861bdb8eec42d350c2104217c0a94488e07584d379c0198827928c2b056cb62a`；marker `5f663a82d2bc3eda93d26820e9f93ecc3cbc233a94f3928878d4e3a20e9a686e`；driver 事件 `9e50c52ecadf4d57e71a5a9278013ff6cbd59f62636e7e204aef9eb557fcc88e`。板卡 **RUNNING**（Boot #61 FIT，未触发回滚）；单飞锁释放，串口归档。
- **证据**：`$S/board61_menu_20261207/`（`report.md`、`SHA256SUMS`、`result_b61.json`、`row_b61.json`、`00_preflight/`、`10_health/`、`20_d1/`、`40_mem/`、`50_webfig/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W10-B 依据：`$S/pon_campaign/parser_rea_20261207.md`（sha `c30fce75…`）。

## Boot #62 — 官方 CLI 路径 PON 激活 + W10-C provider/omcimain/package 机制 + Boot #61 顺序修复（kernel #149，2026-12-08）

- **目的**：验证 W10-C 官方 CLI 路径在真机的激活——官方主 DB 的 `/interface ethernet pon` 记录（原样，零修改）经官方 net 的 `PON@<iface>` 对象/hasPackage("pon")/portinfo 厂商 ABI 机制出现，自有 `pon-provider`（官方字段合同）与 `/pckg/pon/nova/bin/omcimain`（官方 Proc 合同）生效；同时闭环 Boot #61 发现的 provider 启动早于 xpon 的顺序缺陷。RAM-only（S-6）。**判定 PARTIAL**：非认证行为门 a/c 全 PASS、b 对象/机制 PASS、d pond/契约探针 PASS；CLI/TAB/WinBox 凭据项 PENDING-CREDENTIALS，且无 OLT 使官方 net 自然延迟 omcimain/bridge。
- **镜像**：FIT `xg-md-boot62-w10c.itb` sha256 `791c2ed5…2eea17` / **121,654,431 B**（kernel **#149** `5402b2ba…`/17,088,104 B；DTB `cd34284b…`/24,213 B；initrd `2fa8a276…`/104,540,316 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=121654431`），既有 FIT（boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）逐一保留且哈希不变。生产 initrd 与 QEMU 已验证 c4 initrd `16adcc3c…` 逐成员对比 1092/1092：唯一差异 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `ed8b6625…` vs 通用 `6281e27c…`），其余 1091 成员逐字节相同。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f…`、959 B 行 sha `d6a2c608…`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 715734；预检 LOCK_FREE、无 stale orphan），结束释放；relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**（UBI mtd3 attach 失败与 Boot #61 基线逐字同形，属 mtdram 既有现象）；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 77,123 B、5 min 窗口 61,616 B（<1 MB）；guest 主 DB `77810ccc…`、`/init` `a1ec8a3a…`（D1）、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`；`1342177280.mem` 已删除（console 目录 0）；官方 loader/mproxy/libumsg 哈希不变。
- **行 b 官方激活标记（PASS，对象直证）**：`compat: bundle overlay: 8`、`/pckg bundle links: 8`；`portinfo: hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554` 1 次、`get_drvinfo #1..#3 dev=eth5 cmd=3` 3 次；官方 net（pid 970）**活堆直证** PON 对象：`PON@eth5 `、`/pckg/pon/nova/bin/omcimain`、`omciibc_devname=eth5`、`PON@eth5 OmciClient::/Proc::`。**措辞更正**：内部 PonTrex 名为 **PON@eth5**（W10-C 预测 PON@pon1；sprintf 参数是内核 iface name），RouterOS 显示名仍为 **pon1**（DT `ethernet@2` `ros-name=pon1`，`eth5/of_node` 指向该节点）。自然启动下官方 net 未 fork/exec omcimain：`eth5` operstate=down、carrier=0（无 OLT），官方 net 将 OmciClient 延迟到 PON link/state 推进——no-OLT 诚实行为，非包缺失。
- **行 c 顺序修复证明（PASS）**：provider 于 **16.1 s** 启动，先记 `PON objects absent at start; acquire deferred`；xpon 于 **56.936 s** `PON resources bound to eth5`；provider 定时器在 **45 s** 后 `PON objects present after 45s (timer); state acquire`，绝对时刻 **61.05 s**（晚于 bound +4.11 s，5 s 粒度），不再是 Boot #61 的 ~16 s 空 self-test。state JSON 已填充：`lifecycle=wait-optical-signal, optical_signal=no, rx_power_dbm=-40.00, phy_ready=1, onu_state=O1, service_ready=no`；debugfs `configured/active_mode=xgpon`、identity `4c41420000000001`、`los=0x01`（MD32）、`rx_power_8472=0x0001`（-40 dBm 类）。
- **行 d OMCIMAIN 桥（PARTIAL，自然 no-OLT 门控）**：pond 常驻 pid 1109、`/var/run/airoha-pond.line0.sock` 在 `/proc/net/unix`、P-B-10 `/var/run ready` 2 次、`pondctl status` RC=0（`channel_available=false`）；is_omci_ready 输入（xpon sysfs + pond socket）齐备。自然态无 omcimain 进程、无 `/ros/ram/omcimain.log`、无 `/ros/ram/omci-bridge.conf`。**受控契约探针**（validator 手工拉起 omcimain 约 45 s，RAM-only，随后 kill 并清理 `/ram` 工件；明确非官方生命周期）：`is_omci_ready=1`；net 连接 1 次并下发 `misc check_ready` 1 次；但 45 s 内 `mib attr set=0`、bridge 未生成——对照 QEMU（virtio carrier up，net 状态 restarting-onu 后下发 11 条 mib set 并生成 `active_serial`），说明官方 net 只在 PON link/configure 状态下发 OMCI 配置向量；本板无 OLT，natural bridge active_serial 不可达。探针清理 PASS（无进程/无 3097 LISTEN，仅 TIME_WAIT）。
- **行 e/f/g（CLI/TAB/WinBox：PENDING-CREDENTIALS，hash-parity 明示）**：官方 `/interface ethernet pon print/detail/value-list/terse/set/monitor`、write-sect、SW-13 48 探针/TAB-15/S1、WinBox PON 实点均因无 `ROS_*` 未执行（不落盘、不猜、不暴破；SSH 仅 banner，串口非交互 CLI）。hash-parity：生产 initrd 与 QEMU c4 仅 portinfo 一成员差异（1091/1092 逐字节相同），QEMU `c5_cli.json`（`77581978…`）、`c5_sw13.json`（`dfe7f427…`，48 探针 0 差异）、`c5_tab15.json`（`67e37d05…`，15/15）适用。板上 dbgsh 可及部分 PASS：parser/loader/net 存活、parser 仅映射官方 `1073741824.mem`、无 Console crash；WebFig `roteros.info=c2106323…`（116 B）、`roteros-49b6827495d96165.jg.gz=fd362f85…`（115,168 B），HTTP 200 且响应体同哈希；WinBox `Interfaces→PON` USER-VISIBLE 留给用户。
- **台账**：`results.jsonl` 新增 `XG040G-PON-MENU-003` **PARTIAL**（batch `PON-CLI-B62`；failures=CLI 凭据项 + 无 OLT 自然 omcimain/bridge 门控 + PON@eth5 措辞更正；append-only，sha `ecc66d1bef4754aadccd0d379bd2e6649e0df07e235c0129082025ba9f7a5baf`→`774dcd58e0af8b28bb2712fb746862518342467320027d9e2b2f260bef43825e`）；本板账 Boot #62 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。
- **串口/终态**：`serial/b62-boot62.log` **77123 B** sha256 `dd64cfebbaea4f2b38e3cc844bb613f5ef4f7300a2317966d34a9a7a26649d46`；marker `b324dcf70eb5cbc72f3fc2e75153990608a778842211b273741d71ce4606a26d`；driver 事件 `1fdd58695af4b4f78900b2200e13959f7ed4df7a3c32bbdc4cdf5590aaac8d11`。板卡 **RUNNING**（Boot #62 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放，串口归档。
- **证据**：`$S/board62_pon_20261207/`（`report.md`、`SHA256SUMS`、`result_b62.json`、`row_b62.json`、`00_preflight/`、`10_health/`、`20_provider/`、`30_omci/`、`40_cli_parity/`、`50_webfig/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W10-C 依据：`$S/pon_campaign/official_pon_cli_20261207.md`（sha `666cc5fd…`）。


## Boot #63 — W10-D WinBox 空白 PON 页修复真机验证（官方 webfig 资产还原 / 自制 JG 移除；kernel #149，2026-12-08）

- **目的**：在 Boot #62 官方 CLI 激活栈之上，按 W10-D 路线 (b) 恢复官方 WebFig 资产（`roteros.info` 指向官方 JG、`roteros.jg.gz` 符号链接回官方 JG、删除自制 `roteros-49b6827495d96165.jg.gz` 注入页），使 WinBox 4.5 的官方 Ethernet 对话框原生 PON 标签成为唯一 PON 表面；RAM-only（S-6）。**判定 PARTIAL**：非凭据行为门 a/b/c 全 PASS；CLI/TAB/WinBox 实点凭据项 PENDING-CREDENTIALS；无 OLT 使 OLT 字段诚实缺省。
- **镜像**：FIT `xg-md-boot63-w10d.itb` sha256 `e16ddea41a50d1728a5375fce2b2c332e195c83007963b09c218ef6eefe879cf` / **121539103 B**（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；DTB `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`/24,213 B；initrd `7872fb02553ad8bc3e28b81844a9105ff2294308429b6fabffde0e089cbfe4fa`/104,424,984 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=121539103`），既有 FIT（boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #62→#63 全树逐成员对比仅 3 处差异**：`ros/home/web/webfig/roteros.info` `c2106323…`→`75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6`、`roteros.jg.gz` 符号链接 `roteros-49b6827495d96165.jg.gz`→`roteros-570de9d592d71b24.jg.gz`、删除自制 JG `fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614`；其余成员逐字节相同（cpio 成员 1329→1328，差 1）。生产 initrd 与 QEMU 已验证 initrd `cf161100aebfc413b41ceed0905244423d059266c3798de8b87ca36580f41fab` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异（板级 eth5 `ed8b6625…` vs 通用 `6281e27c…`）。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder；预检 LOCK_FREE、无 stale orphan；结束 kill 后 flock 探测 FREE，holder pid `774533`）；relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 76930 B（<1 MB）；guest 主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`、官方 loader/mproxy/libumsg 哈希不变；`1342177280.mem` 计数 0。**guest webfig 三件套**：`roteros.info`=`75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6`（116 B）、`roteros-570de9d592d71b24.jg.gz`=`95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`（947,350 B）、`roteros.jg.gz`→官方 JG；自制 JG `fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614` 不存在（目录/roteros.info/符号链接//ram/gum.list 四路核验）。
- **行 b WebFig/WinBox 资产（PASS，文件/HTTP）**：`roteros.info` 内容 `{ crc: 2208956530, size: 947350, unique: "roteros-570de9d592d71b24.jg", version: "7.26beta7" }`；`/ram/gum.list` 重新生成为官方行；管理口 HTTP `roteros.info` 116 B、`roteros.jg.gz` 与直取官方 JG 均 947,350 B 且逐字节同哈希；自制 JG URL 返回 HTTP 404。**自制 Interfaces→PON 页不再注入**，官方客户端原生 PON 标签为唯一表面；板上实点为 USER-VISIBLE/PENDING-CREDENTIALS（需用户 WinBox 4.5 登录点验；QEMU 证据 m02_pon_tab/b01_pon/c04_applied 已证填充与双向写）。
- **行 c provider/omcimain/trace（PASS，哈希不变）**：provider `3e4d075f…`、trace `7a384562…`、omcimain `e53e2624…` 与 Boot #62 完全一致；provider 仍 `PON objects present after 45s (timer); state acquire`、state 已填充（wait-optical-signal/optical no/rx -40.00/phy_ready 1/O1）；pond 常驻、P-B-10 在；串口 `compat: LD_PRELOAD=/trace.so` 标记在；自然无 OLT 下 omcimain 不启动（与 Boot #62 同形，服务于官方 CLI 路径，WinBox 官方页不再使用 provider）。
- **行 d/e 官方 CLI 与 SW-13（surfaces PASS；字面行为 PENDING-CREDENTIALS）**：官方 net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810ccc…` 与预检 Boot #62 逐字节相同。QEMU b63 电池：SW-13 48 探针 absent=40/empty=0/table=0、probe_class_mismatches=0、s1_mismatches=0、console_crashed=0（`b63_sw13_compare.json` 为 PASS）；TAB-15 PASS（`b63_tab15_compare.json`）；hash-parity：生产 initrd 与 QEMU initrd 仅 portinfo 一成员差异。板上 dbgsh 可及部分 PASS：parser/loader/net 存活、parser 仅映射官方 `1073741824.mem`、`Console has crashed`=0；`/interface ethernet pon print/detail/value-list/terse/set/monitor`、write-sect、TAB-15/S1 因无 `ROS_*` 未执行（PENDING-CREDENTIALS）。
- **台账**：`results.jsonl` 新增 `XG040G-PON-WINBOX-001` **PARTIAL**（batch `PON-WINBOX-B63`；failures=WinBox 实点凭据项 + CLI/TAB/S1 凭据项 + 无 OLT 字段缺省；append-only，1500→1501 行，sha `774dcd58e0af8b28bb2712fb746862518342467320027d9e2b2f260bef43825e`→`71688e00b0178c0b7fb773353fbdca00a4c92ac5e554079460438f92ed345a1c`）；本板账 Boot #63 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。
- **串口/终态**：`serial/b63-boot63.log` **76930 B** sha256 `b515c1fa39f8f202ff6f2749e8cdf36d61e699306d1640efb76170d7759d3dd6`；marker `ad8cfd622ea9faabca7b12c84be4230b34decfe417fd4125e37b7379b673b016`；driver 事件见 `logs/b63_boot_driver.log`。板卡 **RUNNING**（Boot #63 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。
- **证据**：`$S/board63_winbox_20261208/`（`report.md`、`SHA256SUMS`、`result_b63.json`、`row_b63.json`、`ledger_section_b63.md`、`00_preflight/`（FIT/成员/webfig 全树差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`、`50_webfig/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W10-D 依据：`$S/pon_campaign/winbox_fix_20261207.md`（sha `23079bdbe9717c6d68944dba6fcf7d6b357f786f53e1978ce556cdf7ddfb7c50`）。


## Boot #64 — W11-A ponwrt 额外字段包真机验证（官方机制 config 子菜单 39 字段；kernel #149，2026-12-08）

- **目的**：在 Boot #63 WinBox 修复栈之上，验证 W11-A 按官方包机制附着的 `/interface/ethernet/pon/config` 子菜单（9 配置 + 30 状态 = 39 字段；独立包 `1342177280.mem` base `0x50000000`；provider fix3 `3020d0ad…`）；RAM-only（S-6）。**判定 PARTIAL**：非凭据行为门 a/b/c(真值面)/d(surfaces)/f(hash-parity) PASS；CLI/TAB/S1/set→UCI 物化凭据项 PENDING-CREDENTIALS；无 OLT 使状态字段诚实空/0。
- **镜像**：FIT `xg-md-boot64-w11a-w10d.itb` sha256 `e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb` / **121674275 B**（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；DTB `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`/24,213 B；initrd `c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393`/104,560,156 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=121674275`），既有 FIT（boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #63→#64 全树逐成员对比仅 2 处**：新增 `ros/nova/lib/console/1342177280.mem`（`fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`，135,027 B）、替换 `ros/nova/bin/pon-provider`（`3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e`→`3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c`）；其余成员逐字节相同（cpio 成员 1328→1329，差 +1）。生产 initrd 与 QEMU 已验证 initrd `9504c46c7bbc0350ed73910c910f5d6c7885324f0dc2a979f0a12fb73b3124ed` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异（板级 eth5 `ed8b6625…`）。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder；预检 LOCK_FREE、无 stale orphan；结束 kill 后 flock 探测 FREE，holder pid `786706`）；relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 76953 B（<1 MB）；guest 主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、新增包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（`/ros/nova/lib/console/1342177280.mem`，135,027 B）、provider `3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig 三件套（info `75dd8dae…`、JG `95d80d1f…`、`roteros.jg.gz`→官方 JG），自制 JG 缺席。
- **行 b 包挂载（PASS）**：parser 进程 maps 恰 **9 个 `.mem`**：官方主 DB `0x40000000` + 官方 7 bundle（`0x40400000/0x41000000/0x43400000/0x43800000/0x45800000/0x48400000/0x4c000000`）+ 新增 `50000000-50021000 r--p 00000000 00:02 2747                               /ros/nova/lib/console/1342177280.mem`（base **0x50000000**，offset 0，官方 `mmap(MAP_FIXED at base)` 规则）；挂载后 0 crash；主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、net `fc7ab1e5…`、parser `7d5843e0…` 不变，官方 PON 数据完整。
- **行 c extras 状态（真值面 PASS；set→UCI PENDING-CREDENTIALS）**：provider `PON objects present after 45s (timer); state acquire`，state 已填充；运行时 `/ros/ram/pon.conf` 在且 provider 读取（mode=xgpon、serial=4C41420000000001；`pon-conf` sha 与 Boot #63 基线一致）；debugfs `line` `configured_mode=active_mode=xgpon`（mode sink 可读）、`frontend/pcs/registration/datapath` 可读；sysfs `/sys/class/net/eth5/xpon/{serial_number,registration_id,service_ready,data_path}` 可读；无 OLT 诚实态 `lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`、`onu_state=O1`、`ploamd_rx/xgem_rx/upstream_bursts_tx=0`，10 s 双采样计数不增长、不伪造 online。**set→/ram/pon.conf UCI 物化未在板上触发**（无 CLI set；provider 日志无 `set fields=`；QEMU W11-A：`set fields=0x9` + `apply (direct driver)` + 9 配置物化证据 `a2e71785…`）。
- **行 d 官方基线（surfaces PASS；CLI 字面 PENDING-CREDENTIALS）**：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher/omcimain/trace 与 Boot #63 逐字节相同；官方 PON 对象仍发布（`AMap object publish sent`）、45 s 状态获取同形；官方 `/interface ethernet pon print/detail/value-list/terse/set/monitor` 因无 `ROS_*` 未执行。
- **行 e 扩展 CLI（PENDING-CREDENTIALS）**：`/interface ethernet pon config print/detail/value-list`、`set numbers=0 <9 配置>` 回读、非法值拒绝均在板上未执行；QEMU W11-A 证据引用逐哈希核验（brief `dae3d7fa…`、detail `1ea1850a…`、vlist `f4da84f2…`、validation `fd0eed8f…`、official `5d970637…`），hash-parity 基础为生产/QEMU initrd 仅 portinfo.ko 差异。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/CLI PENDING）**：QEMU SW-13/TAB 引用 `d325ba1c…`/`28a3f747…`/`4d769435…` 哈希核验；W11-A QEMU 48 探针 token 与 Boot #63 基线逐项相同、TAB-15 含 `config`、0 crash；板上 parser/loader/net 存活、parser 映射官方+新增 mem、串口/provider 无 `Console has crashed`、dmesg 0 crash；板上 TAB-15/S1 字面行为 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-EXTRAS-001` **PARTIAL**（batch `PON-EXTRAS-B64`；failures=CLI/TAB/S1 凭据项 + set→UCI 未触发 + 无 OLT 状态诚实空/0；append-only，1501→1502 行，sha `71688e00b0178c0b7fb773353fbdca00a4c92ac5e554079460438f92ed345a1c`→`c0fece5faae2a453d3b9ca44ef7711f824580e69957ae72fc95e8a1839e11089`）；本板账 Boot #64 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。
- **串口/终态**：`serial/b64-boot64.log` **76953 B** sha256 `8eccaff91ea9c9b7ce094675ddbc4ee0720ef81971a31ee1ca460681b5698987`；marker `1ae20a9e916d269bdef54fc31ee5be145d3ebcef0e80d7ab9af3acb6f78173a0`。板卡 **RUNNING**（Boot #64 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚未触发：Boot #63 FIT `e16ddea4…` 保留于 TFTP。
- **证据**：`$S/board64_extras_20261208/`（`report.md`、`SHA256SUMS`、`result_b64.json`、`row_b64.json`、`ledger_section_b64.md`、`00_preflight/`（FIT/成员/Boot #63→#64 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W11-A 依据：`$S/pon_campaign/extra_fields_20261207.md`（sha `c62f6a7f0496e3f53f5841c5d5b9a5b69a3f0fcc90f631bf09c8a6e0ef80f328`）。


## Boot #65 — W12-A WinBox 官方 PON 页增补（SFP 去页 + 9 配置 + PON Status 30 字段；provider fix6；kernel #149，2026-12-08）

- **目的**：在 Boot #64 官方 PON 页栈之上，验证 W12-A 的 WinBox 增补面——（1）pon1/eth5 的 **SFP 标签去除**（官方 JG `SFP tab on:'sfp'` 改绑能力派生的 `sfprate`(0x40f)，portinfo caps 显式 `& ~0x20`）；（2）官方 PON 标签内新增 **9 个配置参数项**、同对话框新增 **"PON Status" 兄弟标签**承载 **30 个只读状态/计数**（官方 `status` 元素绑定 `config` 子菜单 path `[108,0]` cmd `0xfe0004`）；（3）**provider fix6**（顶层平铺 + 去 0xfe0003 游标）；RAM-only（S-6）。**判定 PARTIAL（0 FAIL；PENDING=CLI/TAB/S1/write-sect 凭据、WinBox 首次打开触发 getall 转储、parser 启动波次观察）**。
- **镜像**：FIT `xg-md-boot65-w12a.itb` sha256 `68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee` / **121794563 B**（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；DTB `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`/24,213 B；initrd `abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8`/104,680,448 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=121794563`），既有 FIT（boot64/boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #64→#65 全树逐成员对比**：新增 `ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz`（`48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`，115,048 B，解压 `a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836`/949,632 B），替换 `roteros.info`（`75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6`→`6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09`）、`roteros.jg.gz` symlink（→新 unique）、`misc/portinfo.ko`（`ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f`→`3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`）、`ros/nova/bin/pon-provider`（`3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c`→`4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`）；其余成员逐字节相同（cpio 成员 1329→1330，差 +1）。生产 initrd 与 QEMU 已验证 initrd `bf11750206886e7abbb3ce97dfc61abe8967d309fbb23258dfd23b099849961b` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异（板级 eth5 vs QEMU 通用），QEMU WinBox 4.5/SW-13 证据按 hash-parity 适用。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder；预检 LOCK_FREE、无 stale orphan；结束 kill 后 flock 探测 FREE，holder pid `820737`）；**预检只读 relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）**；驱动断电前二次 `C0 01` 返回空（如实登记；身份由预检 + console 通道 + SSH banner + dbgsh 预态共同确认）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 73893 B（<1 MB）；guest 主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、provider fix6 `4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（misc 与顶层一致）、net `fc7ab1e5…`、parser `7d5843e0…`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig 新三件套（info `6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09`、JG `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`、`roteros.jg.gz`→新 unique）在，自制 JG 缺席，Boot #64 官方旧 JG 文件仍在但未被引用。
- **行 b 资产在线（PASS）**：HTTP 200 取 `roteros.info` 116 B=`6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09`、`roteros.jg.gz` 115,048 B=`48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`、直取新 unique 同体；served JG 解压 `a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836`/949,632 B；`symlink/unique/size/served body` 全一致；旧官方 JG 直取仍 200=`95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`（保留未引用）。
- **行 c provider fix6（真值面 PASS；getall 形状 PENDING-USER）**：串口 **`static(pon-provider)…peer(108)` = program 0x6c**；provider 日志 start/looper/`hasHandler0=0x1`/publish/45 s timer acquire，state 已填充；**无 spin**（6 s jiffies 增量 0，loadavg 0.00）；运行时 `/ros/ram/pon.conf` 在且被读取（mode=xgpon/serial=4C41420000000001）；无 OLT 诚实 `lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`、`onu_state=O1`，不伪造 online。**config-menu getall/getobj 回复形状未在板上触发**：无客户端，provider 日志无 `handle cmd=`，`/ram/pon-req.bin|pon-rep.bin` 未生成；同哈希 fix6 二进制已在 QEMU q3/q4 产生该形状（`0xfe0013=0`、顶层平铺、无 `0xfe0003` 游标；Mode=xgspon / Our Status=waiting-for-link-up / Obj Count=1、9 配置 + 30 状态可见）；用户首次打开 WinBox PON 页即生成转储可补验。
- **行 d portinfo 能力位（PASS）**：串口/dmesg 3 条 `portinfo: get_drvinfo #N dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1 (sfp-rate masked)`，**caps bit 0x20 已清**；模块参数 `flags=1`、`ifname=eth5`；live `misc/portinfo.ko`=`3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（Boot #64 为 `ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f`）。
- **行 e 官方面（PASS）**：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher/omcimain/trace 与 Boot #64 逐字节相同；官方 CLI 字面行因无 `ROS_*` 未执行（QEMU `official_cli_q3` `0864138b…`、`q4_config_cli` `ae80b24c…` 已核验）。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 与 parser 观察挂账）**：QEMU `sw13_q3_raw` `f4c528bd…`、baseline `b721b372…` 核验，48 探针 token 与 Boot #63 逐项相同（24 bad command + 17 syntax + 1 no such item）；板上 loader/net/mproxy/www 存活、0 `Console has crashed`、dmesg 0 crash。**观察**：本 boot 串口无 `static(parser)` 启动（Boot #63/#64 在 ~32 s 前启动；QEMU 亦启动），loader 启动波次被 32.48 s 终止阶段截断；无认证会话下 user 进程按需启动（telnet `Login:` 提示已服务，pidof user=1287），parser 预期在认证后的 console 命令路径按需启动；不影响 WinBox 面（mproxy/net/www/provider 全活）；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-WINBOXEX-001` **PARTIAL**（batch `PON-WINBOXEX-B65`；failures=CLI/TAB/S1/write-sect 凭据 + getall 转储待用户 + parser 启动波次观察 + 无 OLT 诚实空/0 + WinBox set 只读；append-only，1502→1503 行，sha `c0fece5faae2a453d3b9ca44ef7711f824580e69957ae72fc95e8a1839e11089`→`bc881e331e0aeedd5a0b2c2b543079a7de7025496af7645304925e8503360103`→`9d1c8136f1305b010ca955ba97c0d7c6cf0660b0527f3fc9e2d1b30e707aa7c2`（两次事实性文本修正，见 `logs/ledger_correction.json`））；本板账 Boot #65 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。W12-A 依据：`$S/pon_campaign/winbox_extras_20261208.md`（sha `0e10bbea42d0c17106fc3a8d5876876889ae31ef8dcf75ae014758cad8629661`）。
- **串口/终态**：`serial/b65-boot65.log` **73893 B** sha256 `138ea619c41b0b72c6fe8df86167099b9be81974faf6f4f2353b0342066804fc`；marker `fcdc7ddf2796b333631bc51a61003653a4fa6e0708b46e1fdb644c7f0b9f883e`。板卡 **RUNNING**（Boot #65 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚路径（未触发）：Boot #64 FIT `xg-md-boot64-w11a-w10d.itb` sha256 `e57a8f0f…`（保留于 `/srv/tftp/xg-md/`）。
- **证据**：`$S/board65_winboxextras_20261208/`（`report.md`、`SHA256SUMS`、`result_b65.json`、`row_b65.json`、`ledger_section_b65.md`、`00_preflight/`（FIT/成员/Boot #64→#65 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`30_webfig/`（HTTP 体与 manifest）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`（含 telnet 探针）、`60_final/`、`serial/`、`logs/`、`tools/`）。


## Boot #66 — W13-A WinBox 固定值下拉化 + PON 配置页 Apply 真实 SET（provider fix9 + trace.so HDinf 修正 + JG v13a；kernel #149，2026-12-08）

- **目的**：验证 W13-A 的用户令达成——（1）固定值配置项按官方实现做成下拉：Mode（0x1f0，7 值含空）、OAM Operator（0x1fd，ieee/ctc）、Disable Enhanced Security（0x1fb，空/0/1）经官方 JG `values:{type:'static',map:[…]}` 机制渲染；其余 6 项按字段性质保持文本（官方 number/bool 控件不兼容既有 s 前缀字符串契约，QEMU 已实测）；（2）WinBox PON Config 页 **Apply 真实下发 SET**：官方 libumsg `0xfe0003` 构造/路由依赖 handler 路径 + AMap 注册，根因是 provider 启动 publish 早于 mproxy 就绪而丢失，fix9 在首个 getall 补发注册并以真实 id 优先解析 SET；trace.so HDinf 菜单 id 修正为官方编码 `0x6d010000`；RAM-only（S-6）。**判定 PARTIAL（0 FAIL；PENDING=CLI/TAB/S1/write-sect 凭据、WinBox 实点与首次 Apply 用户动作、无 OLT 诚实空/0）**。
- **镜像**：FIT `xg-md-boot66-w13a.itb` sha256 `f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d` / **121909675 B**（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；DTB `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`/24,213 B；initrd `5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156`/104795560 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=121909675`），既有 FIT（boot65/boot64/boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #65→#66 全树逐成员对比**：仅新增 `ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz`（`ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`，115,241 B，解压 `a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521`/950,472 B），替换 `roteros.info`（`6ef63445…`→`a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a`）、`roteros.jg.gz` symlink（→新 unique）、`ros/nova/bin/pon-provider`（`4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`→`2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`）、`ros/trace.so`（`7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a`→`fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`）；其余成员逐字节相同（`cpio -it` 成员 1330→1331，+1；报告口径 1332 为计数差异，成员集合差证明一致）。生产 initrd 与 QEMU 已验证 initrd `b3fb11281c255f047f781f1bf48ef809bd6c1c144c9f7b62ba643c57c0b79445` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异，QEMU WinBox 4.5/SW-13 证据按 hash-parity 适用。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder pid `867790`；预检 LOCK_FREE→held、无 stale orphan；结束 kill 后 flock 探测 FREE）；**预检只读 relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）**；本 boot 驱动断电前二次 `C0 01` 同样 13 B `c1`（Boot #65 为空，本次正常，如实登记）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 77555 B（<1 MB）；guest 主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、`/init` `a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09`、provider fix9 `2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、trace `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`、portinfo `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（misc 与顶层一致）、net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig 新三件套（info `a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a`、JG `ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`、`roteros.jg.gz`→a9120fe7）在，W12-A JG `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e` 与官方旧 JG `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` 保留但未被引用。
- **行 b 资产在线（PASS）**：HTTP 200 取 `roteros.info` 116 B=`a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a`、`roteros.jg.gz` 115,241 B=`ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`、直取新 unique 同体；served JG 解压 `a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521`/950,472 B；`symlink/unique/size/served body` 全一致；W12-A JG 与旧官方 JG 直取仍 200 且未被引用。
- **行 c provider fix9（PASS；首次 Apply 产物 PENDING-USER）**：串口 **`static(pon-provider)…peer(108)` = program 0x6c**；provider 日志 start/looper/`hasHandler0=0x1`/publish，**首个 getall 触发 `republish on first getall`（实际出现）**；官方 client 以 ~1 Hz getall 刷新（provider 6 s jiffies 增量 5、loadavg 0.00，**无 spin**）；`/ros/ram/pon-req.bin|pon-rep.bin` 已生成，live 回复含 `wait-optical-signal`/`xgpon` 与 0xfe0013（10 处），无 `stopped`、无 `0xfe0003` 游标；acquire 在 **40 s 由首个 getall 触发（request）**，一次性快照为 `stopped/no`（早于 xpon line 状态跃迁），live 回复为 `wait-optical-signal`——如实登记；无 OLT 诚实 `optical_signal=0`/`service_ready=0`/`data_path_configured=0`/`onu_state=O1`，不伪造 online；**`/ram/pon-set.bin` 尚未生成（PENDING-USER：用户首次 WinBox Apply 后出现，QEMU 743 B）**。
- **行 d portinfo 能力位（PASS）**：串口/dmesg 3 条 `portinfo: get_drvinfo #N dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1 (sfp-rate masked)`，**caps bit 0x20 已清**；模块参数 `flags=1`、`ifname=eth5`；live `misc/portinfo.ko`=`3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（与 Boot #65 相同）；served JG 的 **SFP 标签门控 `{name:'SFP',type:'tab',on:'sfprate'}` 恰 1 处、`on:'sfp'` 0 处**（全局 `on:'sfp'` 为其它接口 hassfp 条件；W12-A 公共前后缀逐字节不变）。
- **行 e 官方面（PASS）**：net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815` 与 Boot #65 逐字节相同；trace 为 W13-A 预期变更 `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`；官方 CLI 字面行因无 `ROS_*` 未执行（QEMU `cli_final_qf` `b04f13c0…`、`provider_final_qf` `0aae52e8…` 已核验）。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING-CREDENTIALS）**：QEMU `qf66_matrix.json` `46365de3…`、`qf66_matrix_raw.txt` `5880b75e…`、`matrix.log` `6149247e…` 核验，48 探针 token 序列与 W10-D/W12-A 基线逐项相同；板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；本 boot 串口 `static(parser)` 已启动（Boot #65 未启动的观察在本 boot 未复现）；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-WINBOXAPPLY-001` **PARTIAL**（batch `PON-WINBOXAPPLY-B66`；failures=CLI/TAB/S1/write-sect 凭据 + WinBox 实点/首次 Apply 待用户 + 无 OLT 诚实空/0；append-only，1503→1504 行，sha `9d1c8136f1305b010ca955ba97c0d7c6cf0660b0527f3fc9e2d1b30e707aa7c2`→`901b7ef7b4514214f8defd1ae2bdc6d0dc228ea5f22134886f2e2e19a17adcdf`）；本板账 Boot #66 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。W13-A 依据：`$S/pon_campaign/winbox_apply_20261208.md`（sha `bd7d1a7c9ded9e841bd01a2a0cc723497dafdad65fcb48644c080dd57b7b8b6e`）。
- **串口/终态**：`serial/b66-boot66.log` **77555 B** sha256 `da18eb0c876c05d0d3f144012bb5aa69420aaa78c3886370eca43812f3f9d1c5`；marker `c06a75c0bc1fdce8439148681029970110c659bbafa14287edd1b67c5ab1a5ea`。板卡 **RUNNING**（Boot #66 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚路径（未触发）：Boot #65 FIT `xg-md-boot65-w12a.itb` sha256 `68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee`（保留于 `/srv/tftp/xg-md/`）。
- **证据**：`$S/board66_winboxapply_20261208/`（`report.md`、`SHA256SUMS`、`result_b66.json`、`row_b66.json`、`ledger_section_b66.md`、`00_preflight/`（FIT/成员/Boot #65→#66 差/parity/relay/pre-state）、`10_health/`、`20_provider/`（含 pon-rep.bin 与 getall 解析）、`30_webfig/`（HTTP 体与 manifest）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。



## Boot #67 — W14-A PON 页条目类型修订 + 删除独立 PON Config 页 + provider fix11 生命周期修复（kernel #149，2026-12-08）

- **目的**：验证 W14-A 的用户令达成——（1）**删除** v13a 在 Interfaces.c 插入的独立 `PON Config` 页（用户逐字：“不用隐藏独立pon config页,直接删掉不需要,里面的条目在 pon1→PON 页 都有”），`.mem` `config` 菜单（`1342177280.mem`，base `0x50000000`）保留为数据后端；（2）把 pon1→PON 页内 9 个配置条目改为与 PON Config 页一致的官方类型：Mode→`enm` u1800（7 值含空，宽 110）、OAM Operator→`enm` u1801（ieee/ctc，宽 80）、Disable Enhanced Security→`enm` u1802（0/1，宽 80），其余 6 项文本（用户逐字：“把 pon1→PON 页里的条目属性按照pon config去设置,比如mode条目做成下拉选择等”）；（3）**provider fix11** 生命周期修复：注册与 getall 统一显式对象 id `0x40000108`，重复注册由官方 mproxy `AMap::cmdAddObj` 以 `0xfe0007` 拒绝（根因：fix9 注册缺 `0xfe0001` 由 mproxy 分配新 id，而 getall 对象 id=0，客户端 `AMapMirror` 只按 id 去重→条目增长）；（4）如实声明 status 元素只读（9 行类型正确的下拉/文本选择不提交，写路径仍为官方 CLI）。RAM-only（S-6）。**S-5 特批（用户逐字：“这次特批不用qemu验证 直接上设备验证”，2026-12-08）：本波未跑 QEMU，用户可见行为为板上首验。判定 PARTIAL（0 FAIL；PENDING=CLI/TAB/S1/write-sect 凭据、WinBox 实点 B1–B7、无 OLT 诚实空/0、status 只读官方语义）**。
- **镜像**：FIT `xg-md-boot67-w14a.itb` sha256 `5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f` / **122025035 B**（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；DTB `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`/24,213 B；initrd `f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08`/104910920 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122025035`），既有 FIT（boot66/boot65/boot64/boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #66→#67 全树逐成员对比**：仅新增 `ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz`（`25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`，115,102 B，解压 `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`/949,795 B），替换 `roteros.info`（`a1946fa2…`→`91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409`）、`roteros.jg.gz` symlink（→新 unique）、`ros/nova/bin/pon-provider`（`2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`→`864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`）；其余成员逐字节相同（`cpio -it` 条目 1331→1332，+1）；主 DB `77810ccc…`、包 `fb97c4fb…`、`/init`、omcimain、trace、portinfo、net、parser、launcher、loader、mproxy、libumsg 全部不变。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder pid `902437`；预检 LOCK_FREE→held、无 stale orphan；结束 kill 后 flock 探测 FREE）；**预检只读 relay `C0 01` 两次读取：read1 13 B `c1` 前缀；read2 13 B c1000000000100000000000000（如实登记）**；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 77283 B（<1 MB）；guest 主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、`/init` `a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09`、provider fix11 `864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、trace `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`、portinfo `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（misc 与顶层一致）、net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig W14-A 三件套（info `91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409`、JG `25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`、`roteros.jg.gz`→6d27f169）在，W13-A JG `ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`、W12-A JG `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e` 与官方旧 JG `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` 保留但未被引用。
- **行 b 资产在线（PASS）**：HTTP 200 取 `roteros.info` 116 B=`91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409`、`roteros.jg.gz` 115,102 B=`25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`、直取新 unique 同体；served JG 解压 `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`/949,795 B；`symlink/unique/size/served body` 全一致；W13-A/W12-A/旧官方 JG 直取仍 200 且未被引用。
- **行 c provider fix11（PASS）**：串口 **`static(pon-provider)…peer(108)` = program 0x6c**；provider 日志 start/looper/`hasHandler0=0x1`，启动 publish 与首个 getall 补发均记录 `publish: explicit id inserted` 与 `AMap object publish sent`（各≥2 次）；首个 getall 触发 `republish on first getall`；官方 client 以 ~1 Hz getall 刷新（6 s jiffies 增量 4、loadavg 0.00，**无 spin**）；`/ros/ram/pon-rep.bin` live 回复 `0xfe0001` 标签=2 处且均邻接显式对象 id `0x40000108`（LE `08 01 00 40`，2 处），`0xfe0019=1`，无 `0xfe0003` 游标；连续 3 次采样回复大小/对象 id/计数不变（[7901, 7901, 7901]），证明重复注册被官方 mproxy `AMap::cmdAddObj` 以 `0xfe0007` 拒绝且不产生新对象；无 OLT 诚实 `wait-optical-signal`/`optical=0`/`service_ready=0`/`datapath=0`/`ONU O1`，不伪造 online。
- **行 d JG 页证明（PASS）**：served JG 解压 `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`/949,795 B；**`PON Config` 字面 0 次**（独立页定义删除）；结构 top=127、`status[108,0]`=1、子项 **40**（3 enm + 36 string + 1 tab），前 9 项类型精确（Mode `u1800`/enm/110/7 值含空、OAM Operator `u1801`/enm/80 ieee/ctc、Disable Enhanced Security `u1802`/enm/80 0/1、其余 6 项 string 宽度 110/80），PON Status **30 行**、SFP 标签 `on:'sfprate'` 恰 1、`on:'sfp'` 0；与 W12-A 基线（`a635423a`/949,632 B）**公共前缀 223838 B、公共后缀 725297 B 逐字节相同**，仅中间 9 字段块 497→660 B——官方行/PON Status/SFP 门控字节不变；`.mem` `config` 菜单 `1342177280.mem`=`fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B，包头 VA 基 `0x50000000`，`Pconfig` 与 9 字段名在）保留为数据后端。
- **行 e 官方面（PASS）**：net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815` 与 Boot #66 逐字节相同；trace 为 W13-A 既有变更 `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`；官方 CLI 字面行因无 `ROS_*` 未执行（W13-A QEMU `cli_final_qf` `b04f13c0…`、`provider_final_qf` `0aae52e8…` 已核验；W14-A 按 S-5 未跑 QEMU）。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING-CREDENTIALS）**：W13-A QEMU `qf66_matrix.json` `46365de3…`、`qf66_matrix_raw.txt` `5880b75e…`、`matrix.log` `6149247e…` 核验，48 探针 token 序列与 W10-D/W12-A 基线逐项相同；板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-PAGEFIX-001` **PARTIAL**（batch `PON-PAGEFIX-B67`；failures=CLI/TAB/S1/write-sect 凭据 + WinBox 实点 B1–B7 待用户 + 无 OLT 诚实空/0 + status 只读官方语义；append-only，1504→1505 行，sha `901b7ef7b4514214f8defd1ae2bdc6d0dc228ea5f22134886f2e2e19a17adcdf`→`a5ca1ff6522a0db833a02dd9d962012e1c020f40547f62f6d850baf2d5bbd784`）；本板账 Boot #67 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。W14-A 依据：`$S/pon_campaign/winbox_pagefix_20261208.md`（sha `844cc29a56adc7dc591cf3da2d80956176d6164dc8c7f178b1ae8c140b79d472`；S-5 特批已在该报告 §0/§5/§7 登记）。
- **串口/终态**：`serial/b67-boot67.log` **77283 B** sha256 `cd8ba23a8a3cd6dd3d25f48194a6fe599bf0bfe51d0386edfb85b2a33e799855`；marker `7ea0a385cdfe14d0b15c21a334781108bf4133dcf99cf6b3cea423c6797b2cdd`。板卡 **RUNNING**（Boot #67 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚路径（未触发）：Boot #66 FIT `xg-md-boot66-w13a.itb` sha256 `f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d`（保留于 `/srv/tftp/xg-md/`）。
- **证据**：`$S/board67_pagefix_20261208/`（`report.md`、`SHA256SUMS`、`result_b67.json`、`row_b67.json`、`ledger_section_b67.md`、`00_preflight/`（FIT/成员/Boot #66→#67 差/JG 字节证明/relay 两次读取/pre-state）、`10_health/`、`20_provider/`（含 pon-rep.bin、3 次 getall 采样与解析）、`30_webfig/`（HTTP 体、served JG、结构/字节证明）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。




## Boot #68 — user-requested device boot; local PC boot-script bring-up validation（kernel #149，2026-12-09）

- **目的**：user-requested device boot; local PC boot-script bring-up validation；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot67-w14a.itb` sha256 `5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f` / **122025035 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122025035`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=26; dmesg_crash=0; provider.hasHandler0=1; explicit_id=1; publish=1; republish=0; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-0336f60730) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #149 SMP Mon Dec  7 10:11:46 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot68_20261209_141303.log` **71640 B** sha256 `b45eae7a44de7e8bdddcbd446e747fef2bc257dcddd1d7d6ed5f6153aa17077a`；marker `/home/free/xg-040g-md/logs/board/boot68_20261209_141303.log.marker` sha256 `17143502fd6ea42bdaa7230b78a552762f920bd99e3160ce40daf76cbcbd58e8`；板卡 **RUNNING**（xg-md-boot67-w14a.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b68-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #69 — 用户请求设备启动（xg_boot.sh boot）（kernel #149，2026-12-10）

- **目的**：用户请求设备启动（xg_boot.sh boot）；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot67-w14a.itb` sha256 `5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f` / **122025035 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122025035`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=26; dmesg_crash=0; provider.hasHandler0=1; explicit_id=2; publish=2; republish=1; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-0336f60730) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #149 SMP Mon Dec  7 10:11:46 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot69_20261210_090154.log` **77028 B** sha256 `e60ff304f0f053bc8dcfb6c241bb73aa3dbedcec21c38e1d78793a75ffe5f685`；marker `/home/free/xg-040g-md/logs/board/boot69_20261210_090154.log.marker` sha256 `3445e5e7cd1f3b571d5c86595ce9d82b39a4b11a57a3edcd7c230d167869092a`；板卡 **RUNNING**（xg-md-boot67-w14a.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b69-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #70 — IGMP 0x73 bridge2 board validation (S-7 step 4)（kernel #149，2026-12-10）

- **目的**：IGMP 0x73 bridge2 board validation (S-7 step 4)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot70-igmp.itb` sha256 `c5e0f463f2329f16e77d9ddc8d30001cf7249d54fbec22a220b7b3deeb9e450c` / **122040631 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122040631`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=26; dmesg_crash=0; provider.hasHandler0=1; explicit_id=1; publish=1; republish=0; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-0336f60730) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #149 SMP Mon Dec  7 10:11:46 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot70_20261210_110302.log` **77019 B** sha256 `3c9673112d1ec07a9b93d20465b93a24423caf4fbbc4ed0e45e1278c566abbff`；marker `/home/free/xg-040g-md/logs/board/boot70_20261210_110302.log.marker` sha256 `7db9bcbaeeafd391ba9797f9754ff53b80557881511b6fa1715dfe3656b221b1`；板卡 **RUNNING**（xg-md-boot70-igmp.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b70-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #71 — W16-B AIROHA-POND page + CLI four levels（kernel #149，2026-12-10）

- **目的**：W16-B AIROHA-POND page + CLI four levels；RAM-only（S-6）；由 `xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot71-w16b.itb` sha256 `df6862854e2354f2f08efdf01abbfe9d0ab2027319743e274bd63ae6d52a4082` / **122169003 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122169003`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **结果（FAIL）**：provider 日志缺 'publish: explicit id inserted' (fix11)。
- **证据（如实保留）**：U-Boot prompt=1、tftp_ok=1、tftp_bytes=122169003；banner #149=1、Starting kernel=1、串口 crash=0；provider=1、bound=1、pond=1、OMCI=1、static(pon-provider)=1；guest modules=26、dmesg_crash=0、hasHandler0=1、explicit_id=0、publish=0、republish=0。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot71_20261210_154917.log` **77028 B** sha256 `38abe912377810f560555bd57b554138a2c924aa89d98e1ad6fc1f257c46bca5`；driver 事件 `/home/free/xg-040g-md/logs/board/b71-driver.log`；driver sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*）。


## Boot #72 — W16-B AIROHA-POND page + CLI four levels (fix13 provider health gate)（kernel #149，2026-12-10）

- **目的**：W16-B AIROHA-POND page + CLI four levels (fix13 provider health gate)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot71-w16b.itb` sha256 `df6862854e2354f2f08efdf01abbfe9d0ab2027319743e274bd63ae6d52a4082` / **122169003 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122169003`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=26; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-0336f60730) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #149 SMP Mon Dec  7 10:11:46 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot72_20261210_155557.log` **77038 B** sha256 `cc8965cff90afe310db3416bd9078770db21065c5ab471a0f7bcc250d154f56c`；marker `/home/free/xg-040g-md/logs/board/boot72_20261210_155557.log.marker` sha256 `d083ec4bf4418a81d1b42ed228e82140d1bbe3dbb204ca85a6e3c6f85bcbf005`；板卡 **RUNNING**（xg-md-boot71-w16b.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b72-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #73 — W16-C dialog polish: PON Status restore + SFP removal + actions entry（kernel #149，2026-12-10）

- **目的**：W16-C dialog polish: PON Status restore + SFP removal + actions entry；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot73-w16c.itb` sha256 `cbae64d18f0dea2bc4be811ce6ec3beaa64c4fde700226c3aa6ff39f010fd69e` / **122284431 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122284431`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=26; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-0336f60730) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #149 SMP Mon Dec  7 10:11:46 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot73_20261210_171956.log` **77052 B** sha256 `9a1aff855c123e3ba28456868bde0a16d85520685e779b0a83a869256a12dacd`；marker `/home/free/xg-040g-md/logs/board/boot73_20261210_171956.log.marker` sha256 `b36dba9d4dc41ba5d65e16af9080c3c6d27fff34fa8cbe06f1a86e11160d20e1`；板卡 **RUNNING**（xg-md-boot73-w16c.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b73-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #74 — W-INTEG gap-fix full integration（kernel #149，2026-12-10）

- **目的**：W-INTEG gap-fix full integration；RAM-only（S-6）；由 `xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，892 B 行（文件 sha `3c0c6d2724241403e65f2fea8a099204e486714d3b6de3785cb123320de6fd4a`、行 sha `a7b145d2dda4228e2837e78f0f270d8f177c5954b597b72e5e6913c634135ce8`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **结果（FAIL）**：guest 模块数 64 != 26（Boot #67 基线）。
- **证据（如实保留）**：U-Boot prompt=1、tftp_ok=1、tftp_bytes=124890055；banner #149=1、Starting kernel=1、串口 crash=0；provider=1、bound=1、pond=1、OMCI=1、static(pon-provider)=1；guest modules=64、dmesg_crash=0、hasHandler0=1、explicit_id=0、publish=0、republish=0。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot74_20261210_183750.log` **78707 B** sha256 `4dc63da9ad604907c0f2b2ac56dd83baee66df52d0ae2868ef39cb1799dae7d7`；driver 事件 `/home/free/xg-040g-md/logs/board/b74-driver.log`；driver sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*）。


## Boot #75 — W-INTEG gap-fix full integration (Boot #74 re-run; boot-aware module-count gate)（kernel #149，2026-12-10）

- **目的**：W-INTEG gap-fix full integration (Boot #74 re-run; boot-aware module-count gate)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，892 B 行（文件 sha `3c0c6d2724241403e65f2fea8a099204e486714d3b6de3785cb123320de6fd4a`、行 sha `a7b145d2dda4228e2837e78f0f270d8f177c5954b597b72e5e6913c634135ce8`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot75_20261210_184646.log` **78734 B** sha256 `cb765236478f3e9c8a925ba8c742fcb7cb59e9831d52e5fb47425373d39082a2`；marker `/home/free/xg-040g-md/logs/board/boot75_20261210_184646.log.marker` sha256 `c47aa0119ddf81821865ee53ec216e3a487f717918e41dcfa387aa68a8e63930`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b75-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #76 — emergency RAM-only reboot: clear kernel SUnreclaim slab leak (~249MB, MemAvailable ~6.5MB, active ~10KB/s) after FINAL-ACC wave; same FIT; conntrack enable_hooks fix deferred to next FIT（kernel 6.18.60，2026-12-10）

- **目的**：emergency RAM-only reboot: clear kernel SUnreclaim slab leak (~249MB, MemAvailable ~6.5MB, active ~10KB/s) after FINAL-ACC wave; same FIT; conntrack enable_hooks fix deferred to next FIT；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，892 B 行（文件 sha `3c0c6d2724241403e65f2fea8a099204e486714d3b6de3785cb123320de6fd4a`、行 sha `a7b145d2dda4228e2837e78f0f270d8f177c5954b597b72e5e6913c634135ce8`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot76_20261210_202903.log` **78734 B** sha256 `06bf1325abf92247b1b5b1b763194178cc1071537f7b6d6a974821a1f35a7661`；marker `/home/free/xg-040g-md/logs/board/boot76_20261210_202903.log.marker` sha256 `0d5820ba4f3ecf964e86fdd6d99d39f6031a5f61ec78db80ed0a1b3f3fbbe024`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b76-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #77 — conntrack enable_hooks bootarg + slab differential（kernel 6.18.60，2026-12-10）

- **目的**：conntrack enable_hooks bootarg + slab differential；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot77_20261210_211206.log` **80066 B** sha256 `d007ca612be6e3e10f54d9744a273a50aa0fe9a3f9e3223f60dc5fa45a69416d`；marker `/home/free/xg-040g-md/logs/board/boot77_20261210_211206.log.marker` sha256 `a08c6c7f1df27307a96643842484e37a4348562e1aef597bbefe652dd0b59df5`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b77-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #78 — P0-2 slab differential families A-E + conntrack trigger isolation (fresh continuation of Boot #77; same FIT/bootargs)（kernel 6.18.60，2026-12-10）

- **目的**：P0-2 slab differential families A-E + conntrack trigger isolation (fresh continuation of Boot #77; same FIT/bootargs)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot78_20261210_212440.log` **78795 B** sha256 `a75b21f41c6fb22ae51836b5bf6230d479c0ea300369e150c7e0345c41f1b238`；marker `/home/free/xg-040g-md/logs/board/boot78_20261210_212440.log.marker` sha256 `e45a402ed9bf30706f01327f9610af942a56b9573b4bc137c7d28a95954d5e4a`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b78-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #79 — P0-2 family differential A-E (run before export/traffic_gen load) + controlled traffic_gen trigger + cleanup（kernel 6.18.60，2026-12-10）

- **目的**：P0-2 family differential A-E (run before export/traffic_gen load) + controlled traffic_gen trigger + cleanup；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot79_20261210_213728.log` **78795 B** sha256 `72f645fd95387d36e5fb3ccf474cd8d81a09d322bd071045a6fb8c9e6777d2df`；marker `/home/free/xg-040g-md/logs/board/boot79_20261210_213728.log.marker` sha256 `045bcba96b9bbc42603e1e427daa1f2a7836e8dc4ca53246f091ac7f26e21e3d`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b79-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #80 — terminal clean reboot after P0-2 campaign (clear traffic_gen skb_bin RX-ring slab footprint; same FIT/bootargs)（kernel 6.18.60，2026-12-10）

- **目的**：terminal clean reboot after P0-2 campaign (clear traffic_gen skb_bin RX-ring slab footprint; same FIT/bootargs)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot80_20261210_215208.log` **78785 B** sha256 `9ee6bbb1c7b56e5a044683f099b13d12312d76b58f20b014e6228528f0e75981`；marker `/home/free/xg-040g-md/logs/board/boot80_20261210_215208.log.marker` sha256 `cbb1cb05b29524835ff72c447ad6c8c90ccc76adf8fde276663a0d2c4872ccad`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b80-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #81 — traffic_gen skb_bin S-1 fix: /export trigger no 65920 bump; packet_hook release registry + QEMU-verified modules（kernel 6.18.60，2026-12-10）

- **目的**：traffic_gen skb_bin S-1 fix: /export trigger no 65920 bump; packet_hook release registry + QEMU-verified modules；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot81-skbfix.itb` sha256 `7ba1fb1d1d3d06a90d852dcdaf782747ccc9221d21a2b4c663a21f5298c08a65` / **124903655 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124903655`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot81_20261210_224852.log` **78796 B** sha256 `6fd7d2da4ae56262e03cfd552418bb4ab02947211b984e5e7976c6cdf8704758`；marker `/home/free/xg-040g-md/logs/board/boot81_20261210_224852.log.marker` sha256 `4f6703ba234e0e3796d7b3306d556d3f43c73ed2e4624576977a08d67b042dd4`；板卡 **RUNNING**（xg-md-boot81-skbfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b81-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #82 — iface status F1/F2 ethtool compat (kernel #151, F1 5.6 ethtool dialect + F2 eth0 fixed 10G ksettings)（kernel 6.18.60，2026-12-10）

- **目的**：iface status F1/F2 ethtool compat (kernel #151, F1 5.6 ethtool dialect + F2 eth0 fixed 10G ksettings)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot82-f1f2.itb` sha256 `0016cab31cd348f2e88d8333177e195c5b4906f9acdbc8d8d324cf3905d2968b` / **124904791 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124904791`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #151 SMP Thu Dec 10 23:32:22 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot82_20261210_235202.log` **78787 B** sha256 `84657f1d687aea76e68f34a50a5975707e0efa8366cefdbb352f50b209a23eda`；marker `/home/free/xg-040g-md/logs/board/boot82_20261210_235202.log.marker` sha256 `462c334adf0194ba1e0f76aa8271f54a91fcce6322a7a692f6f63d4f3f2a5bde`；板卡 **RUNNING**（xg-md-boot82-f1f2.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b82-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #83 — Boot #83：consume-fix + backend unified 数据面波次（S-11 六列统计 / SUnreclaim 平坦 / C3 grow bounce / 4 槽消费路径）（kernel 6.18.60，2026-12-11）

- **目的**：Boot #83：consume-fix + backend unified 数据面波次（S-11 六列统计 / SUnreclaim 平坦 / C3 grow bounce / 4 槽消费路径）；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot83-unified.itb` sha256 `914449a1ab57b67e86810d72c858004ad97920dafb195263529cf21dcba98669` / **125026515 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=125026515`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #151 SMP Thu Dec 10 23:32:22 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot83_20261211_125631.log` **80189 B** sha256 `61e33876eff407414f27894800a44af7cf739d1b687037868318af635ce76ce0`；marker `/home/free/xg-040g-md/logs/board/boot83_20261211_125631.log.marker` sha256 `276d02828d1028142d5f2b6d7b16d8151352ec9a35540e216f352b07d1d8517f`；板卡 **RUNNING**（xg-md-boot83-unified.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b83-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #84 — Boot #84: bridge VLAN hw offload (VTU) + sch_rate fixed + MFC kernel #152 + ledgroup/leds-gpio deployment; RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #84: bridge VLAN hw offload (VTU) + sch_rate fixed + MFC kernel #152 + ledgroup/leds-gpio deployment; RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot84-vlanmfc.itb` sha256 `c2147adef8be44bc5efb1cdeb55efbbe292e413e58853c6cd5cf0b57315911f8` / **125147279 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=125147279`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #152 SMP Fri Dec 11 13:23:41 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot84_20261211_143400.log` **78969 B** sha256 `07228e2727db4d2216c295284481812a1190e418f26b124519eb86fb94ef64f2`；marker `/home/free/xg-040g-md/logs/board/boot84_20261211_143400.log.marker` sha256 `dcabfd9361193141b3c86cb2e151148f1499fd1fed6ce695fa9e7927acf71c27`；板卡 **RUNNING**（xg-md-boot84-vlanmfc.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b84-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #85 — Boot #85: recovery rerun (Boot #84 vlan-filtering=no cut management path, kernel alive SysRq) - safe-order VLAN VTU gate + sch_rate + remaining gates; RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #85: recovery rerun (Boot #84 vlan-filtering=no cut management path, kernel alive SysRq) - safe-order VLAN VTU gate + sch_rate + remaining gates; RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot84-vlanmfc.itb` sha256 `c2147adef8be44bc5efb1cdeb55efbbe292e413e58853c6cd5cf0b57315911f8` / **125147279 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=125147279`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #152 SMP Fri Dec 11 13:23:41 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot85_20261211_151551.log` **78993 B** sha256 `c8dabc8275db78356df2313540ef90337504f042d6dc88d8a84d99a861b94e3d`；marker `/home/free/xg-040g-md/logs/board/boot85_20261211_151551.log.marker` sha256 `b4dc7ff7adb58a261b56e95628bdcdb0eb8bc9f0ad0700579124c2ec52b1bda1`；板卡 **RUNNING**（xg-md-boot84-vlanmfc.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b85-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #86 — Boot #86: terminal clean state after Boot #85 VLAN residual L2 storm (set_bridge never invoked, VTU absent, PPBV1/matrix residue); clean-boot verification; RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #86: terminal clean state after Boot #85 VLAN residual L2 storm (set_bridge never invoked, VTU absent, PPBV1/matrix residue); clean-boot verification; RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot84-vlanmfc.itb` sha256 `c2147adef8be44bc5efb1cdeb55efbbe292e413e58853c6cd5cf0b57315911f8` / **125147279 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=125147279`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #152 SMP Fri Dec 11 13:23:41 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot86_20261211_153936.log` **79068 B** sha256 `dac3d68fd7ed9883e6eb3c19251d3e69a91dbb82065f82972db2881705ae8f70`；marker `/home/free/xg-040g-md/logs/board/boot86_20261211_153936.log.marker` sha256 `c26456adf5200a6621b382fcb119f7c52d9edfc24636198b4c4e28016fde673c`；板卡 **RUNNING**（xg-md-boot84-vlanmfc.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b86-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #87 — Boot #87 grand consolidation: kernel #155 + 0017 894d + VLAN arm64 replay + LED naming/x3 + clean seed + NETFIX family + traffic_gen devtmpfs; RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #87 grand consolidation: kernel #155 + 0017 894d + VLAN arm64 replay + LED naming/x3 + clean seed + NETFIX family + traffic_gen devtmpfs; RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot87-grand.itb` sha256 `24b412cdcdf2782fc9f8d99fc6f7719d0b480eb2cb633245e9df86fff461ccea` / **126123979 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=126123979`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #155 SMP Fri Dec 11 18:40:35 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot87_20261211_184808.log` **74645 B** sha256 `5cfe8c19714c79509df355f637b2353d335f87fac1f3b2a5d8cf6311e37fedcc`；marker `/home/free/xg-040g-md/logs/board/boot87_20261211_184808.log.marker` sha256 `07d80fdf39701ce815faaa8c3a1c8c5b5c9b170fe3b08d32638a965665a57db5`；板卡 **RUNNING**（xg-md-boot87-grand.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b87-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #88 — Boot #87 recovery rerun after VLAN D-gate unfiltered loop-pair wedge (br_fdb_update storm, mgmt lost); same grand FIT; D redesigned with lan3 admin-down until VTU verified; RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #87 recovery rerun after VLAN D-gate unfiltered loop-pair wedge (br_fdb_update storm, mgmt lost); same grand FIT; D redesigned with lan3 admin-down until VTU verified; RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot87-grand.itb` sha256 `24b412cdcdf2782fc9f8d99fc6f7719d0b480eb2cb633245e9df86fff461ccea` / **126123979 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=126123979`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #155 SMP Fri Dec 11 18:40:35 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot88_20261211_190149.log` **74703 B** sha256 `0d7e63bca1da09d2a9a89b0116a0e2dd4136c322799238730ff947cca1614d26`；marker `/home/free/xg-040g-md/logs/board/boot88_20261211_190149.log.marker` sha256 `88be463fce268c72fe78ccf8d76fa77e17b163a200c72879a890f69ce54abf30`；板卡 **RUNNING**（xg-md-boot87-grand.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b88-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #89 — Boot #89: VLAN arm64 replay corrective boot (union en7581_fp 5166c4b3 = GDM pause + stats + slots + replay) after pinned 6f9c859f D-gate falsification; RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #89: VLAN arm64 replay corrective boot (union en7581_fp 5166c4b3 = GDM pause + stats + slots + replay) after pinned 6f9c859f D-gate falsification; RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot89-vlanreplay.itb` sha256 `ef6b3a927f74cc35b4bbae3dbe9c59fc5ff262991a6deff390fb7eb4944b2e89` / **126132607 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=126132607`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #155 SMP Fri Dec 11 18:40:35 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot89_20261211_192811.log` **74651 B** sha256 `e75251a6ca1851138237625121d0e7ad0366010d1ae0153203d38bc98e2aeb8a`；marker `/home/free/xg-040g-md/logs/board/boot89_20261211_192811.log.marker` sha256 `8d335569e459c6cb7c837cc0247cd3364775934a089aab7d15dcd01206f693b3`；板卡 **RUNNING**（xg-md-boot89-vlanreplay.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b89-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。


## Boot #90 — Boot #90: L2MTU GDM op corrective module en7581_fp ed5ba802 (union 5166c4b3 + #155 registry handlers, max_mtu=9198); G-gate closure (ether3 mtu 9000 + official traffic-generator grow/bounce); RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #90: L2MTU GDM op corrective module en7581_fp ed5ba802 (union 5166c4b3 + #155 registry handlers, max_mtu=9198); G-gate closure (ether3 mtu 9000 + official traffic-generator grow/bounce); RAM-only；RAM-only（S-6）；由 `xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot90-l2mtu.itb` sha256 `c9144994a65112799b2312715090253dac3b5048c76df0e412dee6a1af0065c2` / **126136835 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=126136835`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **结果（FAIL）**：启动标记等待超时 (90s): PON=0 ping=0 tcp8291=0。
- **证据（如实保留）**：U-Boot prompt=1、tftp_ok=1、tftp_bytes=126136835；kernel banner=1、Starting kernel=1、串口 crash=0；provider=1、bound=1、pond=0、OMCI=0、static(pon-provider)=1；guest modules=未取、dmesg_crash=未取、hasHandler0=未取、explicit_id=未取、publish=未取、republish=未取。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot90_20261211_211641.log` **76754 B** sha256 `7dafe40a5259b87b4bcc4ddfbbebeb74192b45a2262a465a9358afd21a228023`；driver 事件 `/home/free/xg-040g-md/logs/board/b90-driver.log`；driver sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*）。


## Boot #91 — Boot #91: L2MTU GDM op corrective boot after Boot #90 PON-resize wedge; en7581_fp e29a15ed (GDM1/GDM4 max_mtu=9198, WP8-lite PON capped 1600); G-gate (ether3 mtu 9000 + official traffic-generator grow/bounce); RAM-only（kernel 6.18.60，2026-12-11）

- **目的**：Boot #91: L2MTU GDM op corrective boot after Boot #90 PON-resize wedge; en7581_fp e29a15ed (GDM1/GDM4 max_mtu=9198, WP8-lite PON capped 1600); G-gate (ether3 mtu 9000 + official traffic-generator grow/bounce); RAM-only；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot91-l2mtu-ponfix.itb` sha256 `ce31cc432b6b920f526a0f1b9ee8df6a6195b7ff65e5050ac242ddd04c9b6775` / **126136715 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=126136715`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，920 B 行（文件 sha `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`、行 sha `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=65; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #155 SMP Fri Dec 11 18:40:35 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot91_20261211_213004.log` **74676 B** sha256 `936c0e72cbdce97d3933e3d216da4d2d1a9ab78b3fb4746524ae5d83f4b27ea1`；marker `/home/free/xg-040g-md/logs/board/boot91_20261211_213004.log.marker` sha256 `049846445c044bb3ce10acd5a5016aab66c02161e8dff3bf15d41401aa06f5a7`；板卡 **RUNNING**（xg-md-boot91-l2mtu-ponfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b91-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。
