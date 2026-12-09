# Boot #60 — PON 菜单层组件真机验证报告（kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL**。行 a/b/d/e/f 成立；行 c 的 provider 运行时本体成立，但发现两项真实缺陷：**D1** 交付 FIT 未挂载 debugfs（provider 唯一状态源冷启动缺失）；**D2** provider `phy_ready` 的 `"%%s"` 格式化缺陷输出字面量 `"%s"`。8 项行为面因无官方凭据记 **PENDING-CREDENTIALS**（不伪造）。
- 板卡终态 **RUNNING（Boot #60 FIT）**；未触发回滚。为让当前实例可实点真值，本次按 RAM-only 只读挂载 debugfs（**非镜像内容，重启即失**）。
- 单飞锁全程持有并已释放；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot60-w10a.itb` sha256 `09eba3868357fa10e04fc3615a2a9c2a996123a30af7a6cef4aa11784d0018de` / 121,598,987 B |
| kernel | #149 `5402b2ba…8b6` / 17,088,104 B |
| DTB | leds-fix `cd34284b…` / 24,213 B（未改） |
| initrd | W10-A `4c02788a…` / 104,484,876 B（pon-launch `bae20198…`、pon-provider `471b29e4…`、trace.so `7a384562…`、JG `fd362f85…`、roteros.info `c2106323…`） |
| bootargs | 瞬态 959 B 行，文件 sha `ae88032f…`、行 sha `d6a2c608…`（逐字复用 Boot #58；未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121598987` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀，RUNNING）；断电 `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder（PID 587760），预检无 stale orphan；结束释放 |

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；`.mem` `77810ccc…`、`/init` `343dc269…`；官方 ELF 不变；storm guard PON_BOUND_OK（增长 52349 B） |
| b | P-B-10 永久修复 | **PASS** | 无人工干预自建 `/var/run`（14.653 s/58.007 s 日志）；`airoha-pond started pid=1128` 同 pid 常驻；`pondctl status`/`events` RC=0（channel_available=false 诚实） |
| c | Provider 真实 PON 状态 | **PARTIAL** | loader 启动 pid 980、handler0=0x1、publish、无 spin；真值 mode=xgpon/identity `4c41420000000001`/los=0x01/rx=-40.00/O1/service_ready=no 与官方 genl 8/8 一致；**D1** debugfs 未随镜像挂载；**D2** `phy_ready` 输出 `"%s"` |
| d | WinBox/webfig 注入 | **PASS**；GUI **USER-VISIBLE** | 文件哈希 `c2106323…`/`fd362f85…` 与 W10-A 一致；symlink/unique/size 自洽；HTTP 200 且响应体逐字节同哈希 |
| e | 官方 CLI 未回归 + SW-13 | **hash-parity PASS**；行为 **PENDING-CREDENTIALS** | 无 CLI `.mem` 注入；主 DB `/init`/官方 ELF 与 QEMU 已验证构建字节平价；40 探针/TAB/S1/pon1 属性面需认证 |
| f | 交付集 spot | **非认证 PASS**；CLI **PENDING-CREDENTIALS** | 模块/refcnt、bridge-nf 六 sysctl、7 个交付 `.ko` 哈希逐字节一致、mesh/ovpn 工具、官方 daemon、管理口 ping/SSH |

## 3. 行 c 详情与两项缺陷（需要下版处置）

- **菜单机制在位**：`/ros/ram/pon-table.log` 两组、`/ros/ram/pon-parser-table.log` 一组 `w10a-table: PRinf/HDinf patched`；loader(967)/mproxy(968)/parser(1071)/pon-provider(980) 的 `/proc/<pid>/environ` 均为 `LD_PRELOAD=/trace.so`（唯一 preload；官方 ELF 哈希未变）。证据 `40_menu/table_patch_ldpreload.txt`。
- **真实状态（官方 genl 与 driver debugfs 同源口径）**：`configured_mode=xgpon`、`active_mode=xgpon`、`lifecycle=wait-optical-signal`、`optical_signal=0`、`rx_power_8472=0x0001`（provider 整数 SFF 换算 `-40.00` dBm，与官方 `ponctl` `-40.0000` 一致）、`pcs.phy_ready=1`、`xgtc_sync=hunt`、`onu_state=O1`、`service_ready=0`；dmesg `PON resources bound to eth5; mode=xgpon, MAC irq=28, PHY irq=29`、`MD32 initialized … los=0x01`。
- **D1（集成缺口）**：provider 状态源只读 `/sys/kernel/debug/airoha-xpon-eth5/{line,frontend,pcs,registration,datapath}`。交付 FIT 从未挂载 debugfs（启动后 `/proc/mounts` 无 debugfs、目录不可见、provider 启动 self-test 全空）。本次以 `mount -t debugfs -o ro` 复核到真值（MOUNT_RC=0，RAM-only，非镜像内容）。下版建议：initramfs/launcher 挂载 debugfs，或 provider 改用官方 genl/sysfs 源。
- **D2（代码缺陷）**：`provider_w10a.c:1157` `snprintf(phy, sizeof(phy), "%%s", sig)` 本意为 `"%s"`；本板 `frontend` 无 `phy_ready` 而 `pcs.signal_detected=1`，触发回退分支后 Status 的 `phy_ready` 显示字面量 `"%s"`。建议下版一行修复并重编 provider。
- **其余**：live getall/WinBox 实点需认证（当前运行实例已因 ro mount 可真值显示）；`pcs_sync` 源键在 debugfs 中不存在，provider 如实为空。

## 4. PENDING-CREDENTIALS（零凭据，不落盘、不猜）

`write-sect`/`/export`、SW-13 40 探针、TAB 15、S1 七菜单、官方 `/interface ethernet pon` 属性面、WinBox `Interfaces → PON` 实点与双向同步、bridge FDB/mesh active-port-type/ovpn 官方 CLI spot、live getall。

## 5. 终态与用户可见项

- 板卡 **LEFT RUNNING**（Boot #60 FIT）；单飞锁 **FREE**；串口 `serial/b60-boot60.log` 79385 B sha256 `fbc823455379fcfd72c5f094af3a8963dbf20d68ed0db99f718b0ea3b462d532`；driver 事件 sha256 `29757fd355c64e79842a7a6f0cdaeb443fdb10dbad29495d2889ae93e24fc066`；marker `c8cb1f6937db13ff2643c7b98b7e3fcdaacee15345e77c80b99e87a403bbde97`。
- **USER-VISIBLE（需用户亲自）**：WinBox 登录后打开 **Interfaces → PON**（Line/OMCI/OAM/Status 四 tab）。**当前运行实例**因本次 RAM-only ro mount 可显示真值（mode/lifecycle/rx/onu_state 等）；`phy_ready` 会显示字面量 `"%s"`（D2）。**冷启动后**若未修复 D1，状态字段将为空。另可核对官方 `/interface ethernet pon` 属性页（官方平权，主 DB 未动）。
- 回滚路径（未触发）：断电 ≥32 s → Phase B leds FIT `1d3f1030…` → RUNNING。

## 6. 证据索引

- `00_preflight/`（preflight_result.json、relay_identity_b60_raw.txt、w10a_initrd_members.json）、`10_health/`、`20_provider_pon/`（pon-selftest.log、pondctl_status/events）、`30_menu/`（webfig 文件与 HTTP）、`40_menu/provider/`（provider 日志、debugfs 原始/解析、provider_vs_genl_consistency.json、debugfs_boot_gap_evidence.txt）、`50_final/`、`60_spot/`、`serial/`、`logs/`（serial_analysis_b60.json、watch_b60.json）、`tools/`、`result_b60.json`、`row_b60.json`、`ledger_section_b60.md`、`SHA256SUMS`。
- W10-A 依据：`$S/pon_campaign/menu_impl_20261207.md`（sha `bfeabcb4…`）。

（完）
