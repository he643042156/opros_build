# Boot #59 — PON Phase B DT-parity 修复真机验证（PASS）

- 文档：BOOT59-PON-PHASEB-FIX-VALIDATION-20261208
- 日期：2026-12-08（CST；服务器 ax3lab）；板卡 XG-040G-MD（Airoha EN7581）
- 性质：Boot #58 根因修复（DT parity，移除两处 UBI nvmem consumer 引用）真机验证；RAM-only（S-6）、官方文件零修改、无 git、无 flash 写
- 依据：`phaseb_fix_20261207.md` sha256 `17e4bf310d565791da7ce053a4e7da4f3a4455c22ee5cc52412c05e0e38d501e`（§4 Boot #59 runbook）；实施 `phaseb_impl_20261207.md` sha256 `c476ed18…`；Boot #58 失败证据 `36e12ab2…`
- 单飞锁：`work/cli_test_726/.lock` 全程持有（Boot #58 遗留 orphan holder PID 509630 已先清理；Boot #59 外部 flock holder PID 534437），结束释放
- 交付根：`$S/board59_pon_20261207/`，其中 `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`

## 0. 结论摘要

| 行 | 内容 | 判定 |
|---|---|---|
| a | 启动健康（banner #149、26 模块、0 crash、Boot #57 双修复） | **PASS**（write-sect PENDING-CREDENTIALS） |
| — | 风暴门（provider 行恰 1 次、5 min 串口 60,746 B） | **PASS** |
| b | Provider + PON 对象（核心修复证明） | **PASS**（LED 物理绑定 PENDING 记录；genl PENDING） |
| c | PONWRT 用户态（pon-launch/ponctl/pondctl、诚实状态） | **PASS**（含 P-B-10 RAM-only 环境修复） |
| d | RouterOS 官方面（PON@pon1 对象 / 交付集 spot） | **PASS（非认证项）**；CLI 行 PENDING-CREDENTIALS |
| e | 台账（results.jsonl + 板账） | **完成**（`XG040G-PON-PHASEB-001` **PASS**；板账 Boot #59） |
| f | 终态 | **RUNNING**（修复 FIT 栈，无回退；锁释放；串口归档） |

一句话：Boot #58 的 `-EPROBE_DEFER` 根因（r70 DTS 两处 UBI nvmem consumer 引用）经 DT parity 修复后在真机闭环——xpon 于 56.886 s 完成 `PON resources bound to eth5; mode=xgpon, MAC irq=28, PHY irq=29`，omci0/oam0、eth5-* LED trigger、sysfs 属性全部成立，无 deferred-probe 风暴；PONWRT `ponctl` 模式/身份配置成功并读回，`ponctl status`/`pondctl status` 诚实显示 `wait-optical-signal`/`optical_signal=false`/`rx_power=-40 dBm`/`O1`，无假 online。两处环境限制如实记录：kernel #149 未含 leds-gpio 驱动（物理 LED 未实例化），以及 Phase B initrd 缺 `/var/run` 致 launcher 的 airoha-pond 首次 bind 失败（经 RAM-only 环境修复后 pondctl 可用；列 P-B-10 下达修复）。

## 1. 镜像、bootargs 与协议

- FIT：`xg-md-phaseb-fix-k149-leds.itb` sha256 `1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4` / **121,430,319 B**
  - kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`（17,088,104 B）
  - DTB leds-fix `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`（24,213 B，仅删除 4 个 nvmem 属性、保留 eth5-* LED trigger 改名）
  - ramdisk `ecc92144849e4e14063c605136bf068a11778eeb6614bcbd7e47d5c1e4a59cf2`（104,316,208 B，Boot #57 `.mem`/`/init` 双修复保持）
- TFTP：`/srv/tftp/xg-md/xg-md-phaseb-fix-k149-leds.itb`（与修复目录双份 sha 一致；boot52/53/54/57、phaseb pon FIT 原位保留）
- 装载：**0x87000000**；`tftpboot` → `Bytes transferred = 121430319` → `bootm 0x87000000`；banner `Linux version 6.18.60 … #149 SMP`
- bootargs：U-Boot **瞬态** `setenv`，959 B 行（文件 960 B，sha256 `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`；行 sha256 `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）= 生产 22 模块行 + `ros.bg=…,/usr/sbin/pon-launch` + `ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko` + `ros.insmodpondelay=45`；**未 saveenv、无 flash/NAND 写**
- 协议/R-06：relay `C0 01` → `c1100000000100000000000000`（13 B，`c1` 前缀；因前次中止尝试板卡已处于 OFF 态，故为 `c110…`；驱动内 32 s 断电后查询同值）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>` prompt +37 s；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`）
- 操作事件（如实）：首次启动因 TAG 命名错误（日志路径 `b59.log`）在 `power_off` 后被立即中止，**未进入 U-Boot/未引导**；随即以 `b59-boot59` 重新启动，执行完整 32 s 断电 hold 后正常引导。Boot 账面只消耗一次 Linux 启动（#59）。

## 2. 行 a — 启动健康 + 风暴门（PASS；write-sect PENDING-CREDENTIALS）

证据：`result_b59.json`（sha256 `29f2aafb…`）、`logs/serial_analysis_b59.json`（`01bac87d…`）、`logs/watch_b59.json`（`dcf00a22…`）、`10_health/`、`serial/b59-boot59.log`（`e162c63c…`，76,068 B）。

- banner **#149**；cmdline 含 Phase B 三 token（`ros.insmodpon` / `ros.insmodpondelay=45` / `pon-launch`）
- **26 模块 Live** = 23 baseline（22 boot + `roscompat`）+ 3 PON；载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`（45 s 延迟槽）
- 串口/dmesg **0 Oops/WARN/BUG**（串口 crash 模式计数 5 项全 0）
- guest `/ros/nova/lib/console/1073741824.mem` = `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`（官方，Boot #57 修复保持）；`/init` = `343dc26918f133878af76c5338007fd28dff8c45fac39dc1b51830a41234677f`（Phase B init）
- **风暴门 PASS**：`PON data path uses the en7581_fp provider` **恰 1 次**、`PON resources bound to eth5` **恰 1 次**；串口总 **76,068 B**；banner 后 300 s 增长 **45,266 B**；kernel 时间戳 5 min 窗口 **60,746 B**（阈值 1 MB）；无 deferred-probe 重复、无 `default PON serial` 警告
- **write-sect 0/0：PENDING-CREDENTIALS**（官方 RouterOS CLI 认证不可得；RAM-only/无 saveenv 证据成立，字段本身无法读取）

## 3. 行 b — Provider + PON 对象（PASS，核心修复证明）

证据：`20_provider_pon/`（`eth5_xpon_link.txt`、`eth5_xpon_attrs.txt`、`attr_*.txt`、`leds_triggers.txt`、`pon-selftest-kernel-default.txt`、`leds_gpio_driver_state.txt`）、串口。

- `[   52.651877] airoha-en7572 0-0050: BOB using erased fallback: A0=empty A2=empty`（1 次；此前 `PON calibration NVMEM is unavailable (-2)` 1 次）
- `[   56.764175] airoha-en7572 0-0050: MD32 initialized, chip=0x1388 rev=0x007d fw=0x2a los=0x01 …`
- `[   56.809967] airoha-xpon 1fb64000.ethernet: PON data path uses the en7581_fp provider`（**1 次**）
- `[   56.853243] … PON LED triggers registered: eth5-registration, eth5-los, eth5-online`（**1 次**）
- `[   56.863994] … OMCI raw-PDU interface omci0 registered; …`；`[   56.874750] … OAM raw-PDU interface oam0 registered; …`
- `[   56.886457] … PON resources bound to eth5; mode=xgpon, MAC irq=28, PHY irq=29`（**1 次**，核心判据）
- `/sys/class/net/eth5/xpon -> ../../../1fb64000.ethernet`；属性 `serial_number / active_serial_number / registration_id / data_path / service_ready` 齐备；`omci0`/`oam0` 存在
- QDMA1 事件 6 次、`eth5 ready … QDMA1 provider ready` 1 次（`QDMA1 ready` 为 dev_dbg，按 #58 口径以 started+provider ready 证明）
- identity：内核默认 `none`（selftest 在 eth5 up 前记录 `active_serial_number: none`）→ launcher `ponctl-identity status=0` 设置用户批准实验室身份 `4c41420000000001`，当前 sysfs/ponctl 读回一致
- **LED 限制（如实）**：`eth5-*` trigger 已注册且出现在 trigger 列表；但 kernel #149 无 leds-gpio 驱动（`/sys/bus/platform/devices/leds` 存在、`/sys/bus/platform/drivers` 无 leds-gpio、`/proc/modules` 无 led 模块），led-1/2/3 物理 LED 类设备未实例化，故“LOS 亮、registration/online 灭”的物理呈现不可验证。底层状态诚实（MD32 `los=0x01`、`optical_signal=false`）；该缺口与本修复无关，属 #149 配置/initrd 待补项。
- genl `xpon` family：module_init 已注册；guest 无 `/proc/net/genetlink` 且无 auth-free dump 工具 → **PENDING**（同 #58 口径）

## 4. 行 c — PONWRT 用户态（PASS，含 P-B-10 环境修复）

证据：`30_ponwrt/`（`pon-selftest.log`、`ps_pond.txt`、`ponctl_*.txt`、`pondctl_*.txt`、`pond_runtime.log`、`pond_runtime_env.txt`）。

- pon-launch 自检（`/ros/ram/pon-selftest.log`）：`kernel PON objects present after 43s`；`config: mode=xgpon serial=4C41420000000001 registration_id=default`；`ponctl-mode status=0`；`ponctl-identity status=0`；`eth5 up: ok`；`omci0 up: ok`；`ponctl-status status=0`；`airoha-pond started pid=1105`；`done`
- `ponctl list` → `device=eth5 controls=oam0,omci0 xpon=/sys/class/net/eth5/xpon` RC=0
- `ponctl --device eth5 mode set xgpon` → `configured=xgpon active=xgpon` RC=0
- `ponctl --device eth5 identity set --serial 4C41420000000001 --registration-id default` → `serial_number: 4c41420000000001 / active_serial_number: 4c41420000000001 / registration_id: default-zero` RC=0；sysfs 读回一致
- `ponctl status --json` 诚实无 OLT：`lifecycle=wait-optical-signal`、`optical_signal=false`、`rx_power_dbm=-40.0000`、`onu_state=O1`、`service_ready=false`、`serial_configured=true`、`registration_id_configured=false`；**无假 online**
- **P-B-10（新发现）**：initramfs `/var/run` → `/rw/run` → `/flash/rw/run` 不存在；launcher fork 的 airoha-pond 在 `UnixListener::bind("/var/run/airoha-pond.line0.sock")` 处 ENOENT 退出（串口 `PON agent selected OMCI…` 后 `No such file or directory (os error 2)`；selftest `pondctl-status status=256`）。**RAM-only 环境修复**（不改官方文件/不写 flash）：compat 命名空间 `mkdir /var/run`、以权威 `/ros/etc/config/pon` 覆盖 compat 旧默认（device pon0→eth5）、重启 `/ros/usr/sbin/airoha-pond --line line0`（pid 1285）。随后：
  - `pondctl status --line line0` RC=0：`channel_available=false`、`authentication_status=null`/`not-reported`、`backend_state=inactive`、`rx_messages=0/tx_messages=0/parse_errors=0`、`data_path_candidate_count=0`
  - `pondctl events --line line0` RC=0：`{"kind":"lifecycle","message":"OMCI daemon started"}`
  - 结论：PONWRT 参数配置与诚实状态成立；但下达 initrd/launcher 必须自建 `/var/run`（P-B-10），否则 pondctl 不可用。

## 5. 行 d — RouterOS 官方面（非认证项 PASS；CLI 行 PENDING-CREDENTIALS）

证据：`40_parity/`、`00_preflight/ssh_banner_pre.txt`。

- 管理 IP `192.168.50.136` ping 2/2（0% loss）；SSH banner `SSH-2.0-ROSSSH`
- 官方 daemon 运行：`/nova/bin/loader`、`/nova/bin/net`、`/nova/bin/sstore`、`/nova/bin/moduler` 等；内核 `eth5` 存在、MAC `02:dd:57:d4:b6:f7`、down（无 OLT）
- **PON@pon1 / waiting-for-link-up 与交付集 spot（bridge FDB/mesh/ovpn）：PENDING-CREDENTIALS** —— 执行环境无 `ROS_*`（未提供，不落盘、不猜、不暴力）；SSH 仅 banner，串口控制台非交互 CLI。未判定为回归：无证据表明交付集行为变化，缺口仅为读取通道。
- write-sect 与 `/export` 同记 **PENDING-CREDENTIALS**；RAM-only/无 saveenv 成立。

## 6. 行 e — 台账（完成）

- `results.jsonl`（append-only，latest-by-id）：1496 → **1497** 行，sha `c18489d6…` → `ea87f52d…`；新增 **`XG040G-PON-PHASEB-001` PASS**（batch `PON-PHASEB-B59`），覆盖 Boot #58 同 ID FAIL 行；追加日志 `90_ledger/results_jsonl_append.log`
- 板账 `opros_build/docs/board/BOARD_BOOT_LEDGER.md`：追加 **Boot #59** 段；sha `05e187b7…` → `47e02497…`；追加日志 `90_ledger/board_ledger_append.log`

## 7. 终态（行 f）

- 板卡 **RUNNING**，运行 Boot #59 修复 FIT（Phase B leds 候选生产栈）；未触发回退（§4.5 回退未使用）
- 终态复检（`50_final/final_state.json`，sha256 `328b8cd8…`）：banner #149、26 模块、xpon 绑定、omci0/oam0、pond 存活、ping 3/3、SSH-2.0-ROSSSH、dmesg crash 0
- 串口归档：`serial/b59-boot59.log` 76,068 B sha256 `e162c63c886e4e318a153b677b4f11d9cb58ccb33cf9df1d4c6c45bcfc1142ca`；marker `serial/b59-boot59.log.marker` sha256 `63f7d5a7…`；driver 事件 `logs/b59_boot_driver.log` sha256 `b0bbc0d0…`
- 单飞锁释放（holder 534437 终止，`flock -n` 验证 FREE）

## 8. 新发现 / 待证

- **P-B-10（新）**：Phase B initrd/launcher 未创建 `/var/run`（`/rw`→`/flash/rw` 不可用），airoha-pond 首次启动 bind ENOENT；RAM-only 修复后 pondctl 可用。下达构建须在 launcher 启动 pond 前 `mkdir -p /var/run`（或把 socket 路径改为 `/ram/run`）。
- **LED 物理绑定**：#149 未含 leds-gpio 驱动，DT `leds` 平台设备未绑定；如需物理 LOS/registration/online 灯，需在内核配置内建或 initrd 提供 `leds-gpio`。
- genl xpon family：仍缺 guest auth-free dump 工具（PENDING，同 #58）。
- P-B-09（真实工厂 serial/calibration raw-UBI 读取）不变：本 boot 仍走 erased fallback（m18 parity）。

## 9. 证据索引（sha256）

| 文件 | sha256 |
|---|---|
| `serial/b59-boot59.log` | `e162c63c886e4e318a153b677b4f11d9cb58ccb33cf9df1d4c6c45bcfc1142ca` |
| `serial/b59-boot59.log.marker` | `63f7d5a74a9700e2e55fae8d7b2ae8211e5bd92af84c3a7bf48595e1e7ade7e3` |
| `logs/b59_boot_driver.log` | `b0bbc0d069e711b5b4ed7002afeb98a194b3e94f7a6a7bba2b3bee099aae5983` |
| `result_b59.json` | `29f2aafbd5a095ff45df13b0c5809c4bd6147cdbf54e4ac3398be7c923aeeea2` |
| `run1_result_b59.json`（首跑快照） | `e5ba5bc11b063cbade0d975057aa917249b35b34c22f245d9df475c886554e68` |
| `logs/serial_analysis_b59.json` | `01bac87d6d46de765c14c08968872e4babb82c4d694520dea2b9fc56ecd05621` |
| `logs/watch_b59.json` | `dcf00a2249266d385abc7be0b7e68d1dac257085685f26d194350dc528433be2` |
| `00_preflight/preflight_result.json` | `98dca3ddea04044bea1ad2f2183f53889d29e68edf58ccece591e09e476c0d98` |
| `50_final/final_state.json` | `328b8cd81c40e316ed94ef8cdd27f7f066d717ac5a6d93084bd165141d73b1b3` |
| `30_ponwrt/pond_runtime.log` | `e16fea7004ff53522c691bc9a4c2ef7614cd27d6e1b366a6a5b97e3fba2db565` |
| `logs/pond_failure_events.txt` | `9c3aab593055efdea65821ae54807c1b32c22b8bc073f99562962eadee64a8b3` |
| `00_preflight/relay_ident_raw.txt` | `f63bd0e9ad5e3948996e7d597a804cfb2ae03717a89a0abe55809544c8748689` |
| 修复 FIT leds | `1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4` |
| 完整清单 | `SHA256SUMS`（含本报告） |

## 10. 合规

- 无 git；官方文件零修改；无 flash/NAND/U-Boot env 写；未 saveenv；串口 capture-only；单飞锁 + 行为级身份验证 + 断电 32 s。
- 凭据零落盘/零转录（无 `ROS_*`，官方 CLI 行如实 PENDING-CREDENTIALS）。
- 修复 FIT/DTB/bootargs/内核/initrd 均有哈希；失败/限制与首跑快照保留，不只留成功样本。
- 板卡保持 RUNNING；锁释放；串口归档。
