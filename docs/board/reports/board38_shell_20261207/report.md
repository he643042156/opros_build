# Boot #57 — W6-A 官方 `/system/shell` parity 板级确认 + 官方 console `.mem` 恢复

- 文档：BOOT57-SHELL-PARITY-20261207
- 日期：2026-12-07（CST；服务器 ax3lab）；板卡 XG-040G-MD（Airoha EN7581）
- 性质：用户指令“open the official /system/shell command”；S-6 RAM-only 常设授权；**结束保持 RUNNING，未做清理断电**
- 单飞锁：`work/cli_test_726/.lock` 全程持有（外部 flock holder PID 479776），结束释放
- 交付根：`$S/board57_shell_20261207/`，其中 `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`

## 0. 结论摘要

| 行 | 内容 | 判定 |
|---|---|---|
| a | 启动健康 + 官方 `.mem` 恢复 + option 布局 | **PASS（27/27）** |
| b | `/system/shell` 命令出现/执行 + `sh` 别名 + 交互式 + exit | **PASS（9/9）** |
| c | SW-13 回归（40 探针 / TAB / S1 七菜单） | **PASS（7/7，TAB 判据澄清见 §5）** |
| d | 台账追加（results.jsonl + 板账） | **完成** |
| e | 终态复检并保持 RUNNING，锁释放，串口归档 | **PASS（6/6）** |

一句话：Boot #57 上官方 `/system/shell` 门控成功打开（option 布局 parity 与 QEMU 一致），guest `.mem` 已从 boot54–#56 的 Lever B `5a566ab8…` 恢复为官方 `77810ccc…f7e2`；SW-13 Music 菜单继续保持 0 泄漏；板卡运行中，锁已释放。

## 1. 镜像与身份

- FIT：`xg-md-fwdfast-p0-boot57-k149-shell-parity.itb`
  - sha256 `db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32` / **116,846,263 B**
  - 成员：kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`（17,088,104 B）、fdt `83ba0217…`（24,293 B）、ramdisk `266056d7…`（99,732,056 B，= boot54 生产 initrd `9573d4e1…` 的成员级替换：仅 `/init` `f659b641…` 与官方 `.mem` `77810ccc…f7e2` 两处变化）
- TFTP：`/srv/tftp/xg-md/xg-md-fwdfast-p0-boot57-k149-shell-parity.itb`（服务器与 TFTP 双份 sha 一致；boot50–54 原位保留）
- 装载：**0x87000000**（0x86000000 未使用）；`tftpboot` → `Bytes transferred = 116846263`；`bootm 0x87000000`；banner `Linux version 6.18.60 … #149 SMP Mon Dec 7 10:11:46 CST 2026`

## 2. 协议与 RAM-only 纪律（R-06/S-6）

| 项 | 结果 |
|---|---|
| relay 行为身份 | `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀；查询时板卡 RUNNING，驱动内查询同值）**PASS** |
| 通道映射 | 沿用 W5-B：容器 `xgser:/dev/ttyACM1` ← host ttyUSB1（控制台）；`/dev/ttyUSB0` ← host ttyUSB0（relay） |
| 断电 | `D0 01` hold **32 s**，期间串口 **0 B**；`D0 00` 上电 |
| U-Boot | `AN758X>` prompt；PHY10 workaround 回读 `BMCR=00a51840`/`PMSR=0` PASS |
| bootargs | 瞬态 `setenv bootargs`（840 B；文件 sha `dbfa45cf6d1cf0c0fd9b563fe42db9496a30ef14a64440a9d77ff68191595f31`），22 模块行与 `promotion_bootargs_20261207.txt`（`934ec793…`）逐字一致（ros.insmod 15 项 + ros.insmodlate 7 项 + delay）；**未 saveenv** |
| flash 写入 | 无 saveenv / 无 flash/NAND 写入；write-sect **0/0**（boot 前、健康检查、终态三次） |
| 串口 | capture-only；`WP12I_DRAIN_CR=0`，未向串口写入 |

## 3. 行 a — 启动健康与 `.mem` 恢复（27/27 PASS）

证据：`10_health/health_result.json` sha256 `8a9f40a948dcd4b5cb18c6e2ba51350d9c11f74fc12189c60433045370338fe2`。

- banner **#149**；内核 cmdline 22 模块 bootargs 精确；串口 22 条 compat insmod 精确顺序（kernel 行重构后 22/22）；`/proc/modules` 22 个 boot 模块 + `roscompat`（共 23 行），载序 `switch→bridge2→bridge2_netfilter`、`nf_tables` 先于 `ebtables`
- 串口与 dmesg **0 Oops/WARN/BUG**
- **guest `/ros/nova/lib/console/1073741824.mem` = `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`（官方，回归修复证明）**；`/init` = `f659b64168960a098e3922d750ef17539ba33ea78435d6cb89e224e1892dc711`
- option 布局（W6-A 设计）：串口出现 `compat: /bndl/option mounted from /option` 与 `compat: /pckg/option -> /bndl/option`；guest `/ros/bndl/option` 为目录（bind 挂载）、`/ros/bndl/option/bin/bash` 存在（703,552 B）、`/ros/ram/pckg/option` 为符号链接 → `/bndl/option`；`/ros/ram/syscap` 不存在；serial `Features:` 行含 **option**（无 `!`）
- 官方 CLI：7.26beta7、board-name `xg-040g-md`、identity `ax3-lab`；write-sect **0/0**；管理 IP ping 2/2 + `SSH-2.0-ROSSSH`

## 4. 行 b — 官方 `/system/shell`（9/9 PASS）

证据：`20_shell/shell_result.json` sha256 `d7ddbaf6823c8ca515da1b76d85215786038f0fa2061ef90ec7fae9e884f77ba`；转录 `20_shell/parity_shell_transcript.txt` sha256 `4173d2b6885619dc4196a309277139872b4836fe53624cebc39f7ae789652a73`。

- `/system/shell cmd="echo BOARD_PARITY_OK; id; pwd"` → `BOARD_PARITY_OK`、`uid=0 gid=0`、`/flash/rw/pckg`，结尾 `done`
- `sh cmd="echo ALIAS_PARITY_OK; id"` → `ALIAS_PARITY_OK`、`uid=0 gid=0`（别名注册生效）
- 交互式 `/system/shell` → 进入 **option 包 bash**（提示符 `/flash/rw/pckg #`），`echo INTERACTIVE_OK`、`id`、`pwd` 输出正常，`exit` 返回 RouterOS CLI
- `TAB:/system/` 含 `shell`
- 与 W6-A QEMU 结果（`PARITY_OK`/`ALIAS_PARITY_OK`/交互式）一致；门控未出现板级差异

## 5. 行 c — SW-13 回归（7/7 PASS，TAB 判据澄清）

证据：`30_sw13/sw13_result.json` sha256 `82a103ddcee6e2cf7e04bfb617ce3da53ec20616530acd2e7893d4055daea742`；`s1_compare_vs_boot53.txt` sha256 `52f54d6b67bdcd586ad1f50c599a915fa3e3d7814359b760c74577ff70b45b87`。

- **40 探针**：`absent=40`（23 `bad command name` + 17 `syntax error`）、`empty=0`/`table=0`；负控 `definitelynotamenu` → `bad command name`
- **TAB 基线 13 项**（host/port/port-isolation/rule/vlan/edit/export/find/print/reset/reset-counters/set/unset）**全部在**；**Music 项 0**
- **额外 2 项 `prbs`/`debug` 的判据澄清（官方 option 门控，非回归）**：
  - 官方 `.mem` 的 S1 子向量（19 项）含隐藏子项 `debug/get/qos/l3hw-settings/prbs/recursive-print`；实测仅 `prbs`/`debug` 新增可见
  - 结构证据（memtool 解析官方 `1073741824.mem` `77810ccc…`）：`prbs`（VA `0x4002322c`，flags `0x20004288`）在记录 +0x88、`debug`（VA `0x40093dd4`，flags `0x00004258`）在 +0x58 引用同一 syscap 表达式对象 `0x40020d58`（`{vtable 0x4020022c, expr 0x4002fd30, len 1}`），表达式字节 `0x12` = feature **option**（REA `ev_71baaa6f…`：`FUN_000ad504(0x12)` → `hasFeature(0x12)`）
  - `qos`/`l3hw-settings` 无该引用，仍 absent；`get` 无该引用且不在 TAB（解析为空表 `no such item`）
  - 行为：`/interface ethernet switch prbs print` 返回 4 端口（lan2/lan3/lan4/switch1-cpu）；`debug print` 空表
  - 结论：W6-A 使 `hasPackage("option")` 成立后，官方门控恰好放出这两项；这是用户指令“打开官方 /system/shell”的官方语义结果，**不是 Lever B/Music 泄漏**。SW-13 的“13 项”判据成立于 option 关闭剖面；option 打开后官方 TAB 全集为 **15 项（13 基线 + prbs + debug）**
- **S1 七菜单**：与 Boot #53 官方 `.mem` 清洁基线（`s1_menus.json`；注意不用含 C6 测试残留动态 host 项的 `s1_menus_final.json`）结构一致：switch1/MT7531AE、host、port、port-isolation、rule（空）、vlan（空）、reset-counters（空）均相同；`port` 仅 lan3 的 `R` 链路标志为动态差异（用户令 lan3 忽略，不计回归）

## 6. 行 d — 台账

- `results.jsonl`：1494 → **1495** 行；新增行 `TC-SYSTEM-SHELL-PARITY` **PASS**，batch `W6A-SHELL-PARITY`，time `2026-12-07 21:24:10`；文件 sha256 `02b0e41021af9012338ffcce36ed287ed4c20bb7db92c80c54ee8fab75549c69` → **`f26284fcfdfe16a3757f85245cb00df3b606fc43fe7ea0550c1848e41e107079`**
- 板账 `opros_build/docs/board/BOARD_BOOT_LEDGER.md`：追加 **Boot #57** 段（含 boot54–#56 Lever B `.mem` 回归的如实记录）；sha256 `6ebeef7d5d0c6d8a3804742380fc7c35567b9d7ca8fb900350e23c144719c48f` → **`e8cc586301727375ccac82c3faa723d3dfa0c571152a1cf9f60f63c928bb8ae6`**（1319 行）

## 7. 行 e — 终态（保持 RUNNING）

证据：`40_final/final_state.json`。复检 **6/6 PASS**：

- ping 3/3（0% loss）、SSH banner `SSH-2.0-ROSSSH`
- write-sect **0/0**、boot 模块在位（22 + roscompat）、dmesg 0 crash
- **板卡保持 RUNNING，未断电**；单飞锁释放
- 串口 900 s 捕获：`serial/b57-boot57.log`，**85,367 B**，sha256 `d91912976209aa0439317b176ad5a5f64f67efd480caded27acf9743f2889b4a`；驱动事件 `logs/driver_events_b57.txt` sha256 `6721890c3a9f7f3180bf8b90e20c09cb5374aa02c78e07832d246e55f8f503b1`

## 8. 回归发现与修复记录（如实）

1. **boot54 生产 FIT 内嵌 Lever B `.mem`**：`122e793c…` 的 ramdisk `9573d4e1…` 中 `ros/nova/lib/console/1073741824.mem` = `5a566ab8…0b13`，即 **Boot #54–#56 运行态并非官方 `.mem`**。
2. **Boot #56 运行态复核（本次 preflight）**：dbgsh 实读 `.mem`=`5a566ab8…`、`/init`=`a61e2478…`（生产 init）、`/ros/ram/pckg/option` 为**目录**（非符号链接）、无 `/ros/bndl/option`、无 `/ram/syscap`；`/system/shell` 与 `sh` 均 `bad command name`。证据 `00_preflight/`（`preflight_result.json` sha256 `1721949b…`）。
3. **Boot #57 修复**：parity initrd 将上述成员恢复官方 `77810ccc…f7e2`，并把 `/init` 换为 `f659b641…`；板级 dbgsh 实读一致（§3）。

## 9. 纪律、限制与判据修正（如实）

- **无 git 操作**；**官方二进制/官方 `.mem` 零修改**（`.mem` 为 initrd 成员整体替换，非编辑）；无 flash/NAND 写入；lan3 未触碰；无破坏性测试；凭据仅 `ROS_*`/`SSHPASS` 环境，无回显落盘。
- 本波未做 option 全量功能回归（busybox/WebFig option 菜单等），只做启动健康、shell 与 SW-13。
- 工具判据修正（首跑保留）：① `/proc/modules` 首行带 compat 提示符 `~ #` 且顺序为“新→旧”，需去前缀并反转；② TAB 捕获首行与 prompt 同行，Boot #53 脚本直接丢弃该行会静默丢失 `host`，本波改为去前缀保留；③ S1 对比基线应使用 Boot #53 清洁态 `s1_menus.json`，`s1_menus_final.json` 含 C6 测试残留动态 host 项。
- 后台 SSH 等待脚本的 banner 探测方式超时（exit 124）为脚手架伪影；以直连 ping/SSH 与驱动事件为准，不影响判定。

## 10. 证据索引（sha256）

| 文件 | sha256 |
|---|---|
| `10_health/health_result.json` | `8a9f40a948dcd4b5cb18c6e2ba51350d9c11f74fc12189c60433045370338fe2` |
| `20_shell/shell_result.json` | `d7ddbaf6823c8ca515da1b76d85215786038f0fa2061ef90ec7fae9e884f77ba` |
| `20_shell/parity_shell_transcript.txt` | `4173d2b6885619dc4196a309277139872b4836fe53624cebc39f7ae789652a73` |
| `30_sw13/sw13_result.json` | `82a103ddcee6e2cf7e04bfb617ce3da53ec20616530acd2e7893d4055daea742` |
| `30_sw13/s1_compare_vs_boot53.txt` | `52f54d6b67bdcd586ad1f50c599a915fa3e3d7814359b760c74577ff70b45b87` |
| `30_sw13/tab_completion.txt` | `cb06d324bbfaaebac80f949ca71055dfbb16d456e22128e8698eeea91cf5338a` |
| `10_health/dbg_mem_sha.txt` | `235116eab16f3a3334b198944c041f1addc3975ea7a24c11fa9a98a4e86c2d84` |
| `00_preflight/preflight_result.json` | `1721949b9ba621914f587176102e211a81c33a2f538cca3ae963117f4711c9de` |
| `serial/b57-boot57.log` | `d91912976209aa0439317b176ad5a5f64f67efd480caded27acf9743f2889b4a` |
| `logs/driver_events_b57.txt` | `6721890c3a9f7f3180bf8b90e20c09cb5374aa02c78e07832d246e55f8f503b1` |
| 镜像 FIT | `db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32` |
| bootargs 文件 | `dbfa45cf6d1cf0c0fd9b563fe42db9496a30ef14a64440a9d77ff68191595f31` |
| 官方 `.mem` | `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` |
| `/init`（parity） | `f659b64168960a098e3922d750ef17539ba33ea78435d6cb89e224e1892dc711` |
| W6-A campaign | `1a68cdd1b93462c70c2480d4b86221c65fd22f35402b9c51d95b761fa063c967` |

（完）
