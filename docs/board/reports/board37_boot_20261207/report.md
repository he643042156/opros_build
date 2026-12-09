# Boot #56 — 用户请求设备启动：生产 #149 FIT 健康启动

- 日期：2026-12-07 17:11–17:29 CST（服务器 ax3lab）；板卡 XG-040G-MD（Airoha EN7581）
- 性质：用户请求上电启动（S-6 RAM-only 常设授权）；核验后**保持运行**，未执行断电清理
- 镜像：`xg-md-fwdfast-p0-boot54-k149-promo.itb`
  - sha256 `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B；装载基址 **0x87000000**（0x86000000 未使用）
  - 成员：kernel **#149** `5402b2ba…`（17,088,104 B）、fdt `83ba0217…`（24,293 B）、ramdisk `9573d4e1…`（99,732,056 B）
- 判定：**BOOT #56 HEALTH PASS**（健康 18/18；终态复检 8/8）；结束后板卡 **RUNNING**

## 1. 协议与行为身份（R-06）

| 项 | 结果 |
|---|---|
| 单飞锁 `.lock` | 全程持有（外部 flock holder，PID 记录于 `/home/free/real/wp11/b56/lock_holder.log`），结束释放 |
| relay `C0 01` | `c1100000000100000000000000`（13 B，c1 前缀；预检与驱动各一次）PASS |
| 通道映射 | 与 W5-B 一致：容器 `xgser:/dev/ttyACM1` ← host ttyUSB1（控制台）；`/dev/ttyUSB0` ← host ttyUSB0（relay） |
| 断电静默 | 预检 2 s 读取 0 B；驱动断电 hold 32 s 期间串口 0 B |
| 串口方式 | capture-only；bootm 后未向串口写入（`WP12I_DRAIN_CR=0`）；未用 SysRq |

## 2. 启动序列（驱动事件时间线，marker）

- `D0 01` 断电 hold **32 s**（console 0 B）→ `D0 00` 上电；U-Boot `AN758X>` prompt（+37 s）
- PHY10 workaround：`mw.l 0x1fb5f01c 0x80a51840`，回读 `BMCR=00a51840`、`PMSR=0` PASS
- 瞬态 `setenv bootargs`：**839 B 精确 22 模块行**（15 base + 7 late），行 sha `0727438a…`、文件 sha `dbfa45cf…`，覆盖 FIT 内旧 12 模块 FDT 值；**未 saveenv**
- `tftpboot 0x87000000` → `Bytes transferred = 116846255` → `bootm 0x87000000`
- banner：`Linux version 6.18.60 (free@ubuntu) … #149 SMP Mon Dec 7 10:11:46 CST 2026`；`Machine model: Nokia XG-040G-MD (UBI)`
- 串口捕获 900 s（+965 s `drain_done`），驱动 `DONE size=68098 rc=0`

## 3. 健康证据（18/18 PASS；`10_health/health_result.json`）

| 检查 | 结果 | 关键证据 |
|---|---|---|
| banner #149 | PASS | `10_health/serial_snapshot.txt`、`proc_version.txt` |
| cmdline 22 模块 bootargs | PASS | `proc_cmdline.txt`（`ros.insmod=/packet_hook.ko,…`，`ros.insmodlate=/sit.ko,…/imq.ko`） |
| 串口 22 条 compat insmod 顺序 | PASS | `serial_insmod_order.txt`（kernel 消息中线交错；按“删除带时间戳内核行连同换行”重构后 22/22 精确） |
| `/proc/modules` 22/22 + 载序 | PASS | `proc_modules.txt`、`proc_modules_load_order.txt`：switch→bridge2→bridge2_netfilter、nf_tables 先于 ebtables；xt_physdev/xt_misc refcnt 0 仍在（官方后续可按 refcnt 0 卸载，board55 已知行为） |
| 0 Oops/WARN/BUG | PASS | 串口与 dmesg 双通道 0（`dmesg.txt`） |
| write-sect | **0 / 0** | `cli_system_resource.txt`：`write-sect-since-reboot: 0`、`write-sect-total: 0` |
| 管理 IP 可达 | PASS | ping 192.168.50.136 2/2（0% loss，avg 0.373 ms）；SSH banner `SSH-2.0-ROSSSH`（`ping_mgmt.txt`、`ssh_banner.txt`） |
| RouterOS CLI 身份 | PASS | 7.26beta7、board-name `xg-040g-md`、identity `ax3-lab`（`cli_system_resource.txt`、`cli_system_identity.txt`） |

## 4. 终态与纪律

- 结束复检（uptime 15m54s）**8/8 PASS**（`10_health/final_state.json`）：write-sect **0/0**、22 boot 模块仍在、串口/dmesg 0 crash、ping/SSH 正常
- **板卡保持 RUNNING（未断电）**；单飞锁释放；TFTP 服务保持原状
- RAM-only：无 saveenv、无 flash/NAND 写入；无 git 操作；lan3 未触碰；无破坏性测试与清理
- 凭据仅 `ROS_*`/rosenv 环境（sshpass -e），无回显/落盘

## 5. 串口日志与证据索引

| 文件 | 大小 | sha256 |
|---|---:|---|
| `serial/b56-boot56.log`（900 s 完整捕获） | 68,098 B | `75a9449809b6449f4d3e4d459a44a1856a2d8021ac5563bad658db85bd3f942b` |
| `serial/b56-boot56.log.marker`（事件时间线） | 979 B | 见 SHA256SUMS |
| `serial/uboot_excerpt.txt`（AN758X> 至 banner） | — | 见 SHA256SUMS |
| `logs/driver_events_b56.txt`（EV 全序列，含 tftp_bytes=116846255、DONE rc=0） | — | 见 SHA256SUMS |
| `00_preflight/`（relay 预检、lxc 实时配置、FIT 哈希） | — | 见 SHA256SUMS |
| `10_health/`（18 项检查、终态复检、dmesg/modules/cmdline/CLI 原文） | — | 见 SHA256SUMS |
| `tools/`（b56_health.py、b56_final.py；容器侧 b56_precheck.pl 存于 /home/free/real/wp11/） | — | 见 SHA256SUMS |

（完）
