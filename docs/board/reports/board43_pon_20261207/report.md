# Boot #62 — 官方 CLI 路径 PON 激活真机验证（W10-C provider/omcimain/package 机制 + Boot #61 顺序修复；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非认证行为门 a/c 全 PASS；b 对象/机制 PASS；d pond/契约探针 PASS）**。官方 net 已按官方机制创建 **PON@eth5** 对象（活堆直证），portinfo 厂商 ABI、hasPackage("pon") bundle overlay、/pckg/pon/nova/bin/omcimain 合同均在场；自有 pon-provider 的 Boot #61 顺序缺陷已闭环（对象出现后 45 s 定时器获取，state 已填充）。
- 两项挂账：**CLI/TAB/WinBox 字面行为 PENDING-CREDENTIALS**（无 ROS_*，未执行、不伪装）；**无 OLT 导致的自然 omcimain/bridge 门控**——板上 eth5 carrier=0，官方 net 在 PON link/configure 状态前不启动 OmciClient、不下发 mib 配置向量；受控契约探针证明 is_omci_ready=1 且 net 会连接 check_ready，但 bridge active_serial 需 OLT link 才能自然产生。
- 板卡终态 **RUNNING（Boot #62 FIT）**；未触发回滚；单飞锁已释放；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot62-w10c.itb` sha256 `791c2ed5134af0b1eae3c010424b41d63eafffe89d9966d37fb263d1f42eea17` / **121,654,431 B** |
| kernel | #149 `5402b2baef0a377b…` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `cd34284b5cb124ad…` / 24,213 B（同上） |
| initrd | `2fa8a2768bf56c17…` / 104,540,316 B（12/12 关键成员逐字节核验） |
| QEMU 对照 initrd | c4 `16adcc3c5143fee7…`（1092 成员中仅 portinfo 一成员不同） |
| bootargs | 960 B 文件 sha `ae88032f24a6dfa1…`、959 B 行 sha `d6a2c608b1ec289e…`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121654431` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀） |
| 断电 | `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 回读 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder（PID 715734）；预检 LOCK_FREE、无 stale orphan；结束释放 |

- **Hash-parity 证明（明示）**：生产 initrd 与 QEMU 已验证 c4 initrd 全成员对比 `files_prod=1092 / files_qemu=1092`，差异仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 变体 `ed8b6625…` vs 通用 `6281e27c…`）；其余 **1091 成员逐字节相同**，含官方主 DB `77810ccc…`、官方 net、parser、loader/mproxy/libumsg、`/init`、provider、omcimain。QEMU CLI/SW-13/TAB-15 证据因此适用于本镜像（除板级 portinfo shim）。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard provider=1/bound=1；guest 主 DB/init/provider/omcimain/portinfo 哈希；`1342177280.mem` 计数 0 |
| b | 官方激活标记 | **PASS**（对象直证；自然 omcimain 延迟为 no-OLT 诚实行为） | bundle overlay=8、pckg links=8；portinfo magic hook；net 活堆 `PON@eth5`+`/pckg/pon/nova/bin/omcimain`+`omciibc_devname=eth5`；DT `ros-name=pon1` |
| c | 顺序修复证明 | **PASS** | provider 16.1 s 启动、absent deferred；对象 56.936 s 绑定；45 s 后（绝对 61.05 s）acquire；state 已填充（wait-optical-signal/rx -40.00/phy_ready 1/O1） |
| d | OMCIMAIN 桥 | **PARTIAL** | pond pid 1109 + socket + P-B-10 + pondctl RC=0；自然 omcimain/bridge 不存在（carrier=0）；受控探针 is_omci_ready=1、net check_ready=1，但无 mib 向量/bridge（官方 net 需 PON link/configure 状态） |
| e | CLI 行 | **PENDING-CREDENTIALS** | print/detail/value-list/terse/set/monitor 未执行；hash-parity + QEMU c5_cli 期望 |
| f | SW-13 电池 | **PENDING-CREDENTIALS**（dbgsh 可及部分 PASS） | QEMU 48 探针 0 差异、TAB 15/15；板上 parser/loader/net 存活、parser 仅映射官方 DB、0 crash |
| g | WinBox/webfig | **PASS（文件/HTTP）**；PON 实点 USER-VISIBLE | `c2106323…`/`fd362f85…`，HTTP 200 同哈希 |
| h | 台账 | 已写 | `XG040G-PON-MENU-003` PARTIAL；本板账 Boot #62 |
| i | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康

- 串口：`Bytes transferred = 121654431 (7404c9f hex)`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 0；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0。UBI mtd3 `failed to attach` 与 Boot #61 基线**逐字同形**（mtdram 既有现象，非本轮回归）。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 77,123 B，5 min 窗口 61,616 B（阈值 1 MB）。
- guest：主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`；loader/mproxy/libumsg 不变；console 目录 `1342177280.mem` 计数 0。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — 官方激活标记与对象

- `compat: bundle overlay: 8`、`compat: /pckg bundle links: 8`；`/pckg/pon/nova/bin/omcimain` 在 chroot 内可执行（`EXEC_RC=0`），`/ros/bndl/pon/nova/bin/omcimain` 哈希 `e53e2624…`。
- portinfo：`loading (flags=0x1 extra=0x0 ifname='eth5' pon_scan=0)` 1 次；`hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554` 1 次；`get_drvinfo #1..#3 dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1` 3 次。
- 官方 PON 对象：net（pid 970）堆 `0x1bff000–0x1c56000` 只读扫描得到 `PON@eth5 `、`/pckg/pon/nova/bin/omcimain`、`omciibc_devname=eth5`、`PON@eth5 OmciClient::`、`PON@eth5 Proc::`。官方 net 是唯一构造该对象的组件。
- **措辞更正**：内部名为 **PON@eth5**（W10-C 预测 PON@pon1；`sprintf` 的字符串参数是内核 iface name，`+4` 是 RouterOS string 数据偏移，不是跳过 4 字符）。RouterOS 显示名仍为 **pon1**：`/sys/class/net/eth5/of_node` → `.../ethernet@1fb50000/ethernet@2`，该节点 `ros-name=pon1`、`reg=0x02`。
- 自然启动下官方 net 未 fork/exec omcimain（`ps` 无进程、无 `/ros/ram/omcimain.log`）；eth5 `operstate=down`、`carrier=0`（无 OLT）。对象与合同已就绪，进程启动由 PON link/state 推进触发——no-OLT 诚实行为。

### 3.3 行 c — 顺序修复证明

- provider 启动：`/proc/978/stat` starttime=16.1 s；日志 `PON objects absent at start; acquire deferred`（不再有 Boot #61 的 ~16 s 空 self-test）。
- xpon 绑定：`[ 56.936387] PON resources bound to eth5`（MD32 56.824 s、provider data path 56.869 s、launcher objects 57.704 s/43 s）。
- provider 定时器：`PON objects present after 45s (timer); state acquire`；绝对时刻 16.1+45=**61.05 s**，晚于绑定 56.936 s（+4.11 s，5 s 定时器粒度）。
- state JSON：`{"lifecycle":"wait-optical-signal","optical_signal":"no","rx_power_dbm":"-40.00","tx_power_dbm":"-40.00","temperature_celsius":"41.96","voltage_volts":"3.3281","phy_ready":"1","onu_state":"O1","onu_id":"1023","service_ready":"no",…}`。
- debugfs 真值：`configured_mode/active_mode=xgpon`；`rx_power_8472=0x0001`（-40 dBm 类）；`los=0x01`（MD32 串口）；sysfs identity `active_serial_number=4c41420000000001`、`serial_number=4c41420000000001`、`registration_id=default-zero`。

### 3.4 行 d — omcimain / pond

- 自然态：无 omcimain 进程；`/ros/ram/omcimain.log`、`/ros/ram/omci-bridge.conf` 均不存在；`/proc/net/tcp` 无 3097 监听。
- pond：pid 1109 `airoha-pond --line line0`；`/var/run/airoha-pond.line0.sock` 在 `/proc/net/unix`；launcher `P-B-10: /var/run ready` 2 次；`pondctl status --line line0` RC=0，`channel_available=false`、`backend_state=inactive`（无 OLT，诚实）。
- is_omci_ready 输入：`/sys/class/net/eth5/xpon` 存在 + pond socket 存在。
- **受控契约探针（validator 诱发，非官方激活；RAM-only；已清理）**：手工拉起 `/pckg/pon/nova/bin/omcimain`（pid 1373）→ `misc check_ready` 回 `is_omci_ready=1`；net 连接 1 次、`misc check_ready` 1 次；45 s 内 `mib attr set=0`、无 bridge。清理后进程消失、无 3097 LISTEN（仅 TIME_WAIT）。
- 对照 QEMU：QEMU virtio carrier up，net 状态 `restarting-onu`，在 ready=1 后下发 11 条 mib set 并生成桥文件 `active_serial=4d4b544b12345678`（`v5_contract_capture.txt`）。板上 `wait-optical-signal`（无 OLT），net 不下发配置向量。结论：**is_omci_ready=1 是必要条件但非充分条件；mib 向量/bridge 需 PON link/configure 状态**。QEMU 证据按 hash-parity 适用，但板上 natural bridge 无 OLT 不可达，如实挂 PENDING。

### 3.5 行 e/f/g — CLI、SW-13、WinBox

- CLI：无 `ROS_USER/ROS_PASSWORD/SSHPASS`；SSH 仅 banner `SSH-2.0-ROSSSH`；串口控制台非交互 CLI。`/interface ethernet pon print/detail/value-list/terse/set/monitor`、非法值校验、`get value-name` 官方空输出行为均未复跑，记 PENDING-CREDENTIALS。
- SW-13/TAB/S1：同样 PENDING-CREDENTIALS。QEMU 参考：`c5_sw13.json`（`dfe7f427…`）48 探针 0 decision-token 差异；`c5_tab15.json`（`67e37d05…`）15/15；`c5_cli.json`（`77581978…`）print/detail/value-list/set/monitor 全 PASS。
- 板上 dbgsh 可及：parser（pid 1069）/loader/net 存活；parser maps 仅 `1073741824.mem@0x40000000`，无 `1342177280.mem`；`Console has crashed`=0。
- WebFig：`roteros.info=c2106323…`（116 B）、`roteros-49b6827495d96165.jg.gz=fd362f85…`（115,168 B），管理口 HTTP 两文件 200 且响应体同哈希。WinBox `Interfaces → PON` 实点与官方字段消费为 USER-VISIBLE，留给用户。

## 4. PENDING-CREDENTIALS（零凭据、零落盘、不猜）

1. `/interface ethernet pon print / print detail / value-list / terse / count-only / set / monitor` 及非法值校验（官方 CLI 认证）。
2. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，但官方读数需认证）。
3. SW-13 48 探针、TAB-15、S1 七菜单。
4. WinBox 登录后 `Interfaces → PON` 四 tab 实点、官方字段消费与双向同步（用户操作）。
5. `get <numbers> value-name=...`：W10-C 已证官方基线对本镜像同样空输出（官方行为，非本实现缺陷）；如需复跑仍要凭据。

## 5. 关键发现

1. **PON@eth5 vs PON@pon1（文档更正）**：官方 net 的内部 PonTrex 名使用内核 iface name（eth5），RouterOS 显示名由 DT `ros-name=pon1` 决定；W10-C §2.1 的 “PON@pon1” 是预期而非实测。CLI 行 NAME 仍应为 pon1；内部名以 net 活堆为准。
2. **omcimain 启动门控**：官方 net 在 PON link/state 推进前不 fork/exec OmciClient；只要 carrier=0（无 OLT），即使 is_omci_ready=1 也不会下发 11 条 mib set，因此 `/ram/omci-bridge.conf` 不会自然出现。该行为与 QEMU（carrier up）差异由官方二进制状态机决定，不是 W10-C 实现缺陷。板级要验证 bridge 需真实 OLT 或后续 REA 确认的可控状态注入（本轮未做，遵守官方行为）。
3. **顺序修复闭环**：provider 由 16.1 s 一次性空读改为对象出现后（56.9 s→61.05 s，定时器 45 s）获取，state 已填充；Boot #61 的缺陷消失。
4. **Hash-parity**：生产 initrd 与 QEMU c4 仅 portinfo 一成员差异；官方 net/parser/主 DB/provider/omcimain/`/init` 逐字节相同，QEMU 行为证据可迁移。
5. **基线同形**：UBI mtd3 attach 失败与 Boot #61 串口逐字相同，非本波回归；storm guard 通过。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #62 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（外部 holder 结束释放）；串口 `serial/b62-boot62.log` **77123 B** sha256 `dd64cfebbaea4f2b38e3cc844bb613f5ef4f7300a2317966d34a9a7a26649d46`；marker `b324dcf70eb5cbc72f3fc2e75153990608a778842211b273741d71ce4606a26d`；driver 事件 `1fdd58695af4b4f78900b2200e13959f7ed4df7a3c32bbdc4cdf5590aaac8d11`。
- 回滚路径（未触发）：Boot #61 FIT `xg-md-boot61-w10b.itb` sha256 `2af4b821…ee502c`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/initrd/成员/hash-parity/relay/pre-state）、`10_health/`、`20_provider/`（provider 日志/state/ordering/debugfs/sysfs）、`30_omci/`（pond/natural/controlled probe）、`40_cli_parity/`、`50_webfig/`、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b62.json`、`row_b62.json`、`ledger_section_b62.md`、`SHA256SUMS`。
- 依据：W10-C `$S/pon_campaign/official_pon_cli_20261207.md`（sha `666cc5fd895d132b29214d5ef444955c2893730a6518583abc7c70750a040489`）；W10-B `parser_rea_20261207.md`（sha `c30fce75…`）。

（完）
