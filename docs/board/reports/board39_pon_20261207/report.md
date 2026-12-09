# Boot #58 — PON Phase B 真机验证（失败回退生产 boot54）

- 文档：BOOT58-PON-PHASEB-20261207
- 日期：2026-12-07（CST；服务器 ax3lab）；板卡 XG-040G-MD（Airoha EN7581）
- 性质：用户指令 PON Phase B 真机首验（en7581_fp provider + airoha-xpon + PONWRT）；RAM-only、S-6 常设授权
- 依据：`phaseb_impl_20261207.md` sha256 `c476ed187f1ed01785acdfa2ac5c7d3ccf8d5a274b5c410b918d5d55c9bceeec`（§8 Boot #58 runbook）；设计 `design_20261207.md` sha256 `4890c384…`
- 单飞锁：`work/cli_test_726/.lock` 全程持有（flock holder PID 509627/509629），结束释放
- 交付根：`$S/board58_pon_20261207/`，其中 `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`

## 0. 结论摘要

| 行 | 内容 | 判定 |
|---|---|---|
| a | 启动健康（banner #149、26 模块、0 crash、双修复 `.mem`/`/init`） | **PASS**（write-sect 子项 PENDING-CREDENTIALS） |
| b | Provider 绑定（核心 Phase B 证明） | **FAIL** — xpon probe 永久 `-EPROBE_DEFER`，`PON resources bound` 0 次 |
| c | PON 对象（omci0/oam0、sysfs、genl、LED） | **FAIL**（对象未创建；genl 子项 PENDING） |
| d | PONWRT 用户态（pon-launch/pond/ponctl/pondctl） | **FAIL（诚实）** — launcher 120 s 超时，无 pond，无假 online |
| e | RouterOS 官方面不变 + 交付集 spot | **PENDING-CREDENTIALS**（无官方 CLI 认证；非认证证据已采） |
| f | 台账（results.jsonl + 板账） | **完成**（`XG040G-PON-PHASEB-001` **FAIL**；板账 Boot #58） |
| g | 终态 | **RUNNING**（按 runbook 回退生产 boot54 FIT；锁释放；串口归档） |

一句话：Phase B 验证 FIT 在真机成功引导（#149、26 模块、0 crash、Boot #57 双修复保持），但 EN7581 PON 后端在 probe 早期被**工厂 NVMEM 依赖**阻断——`pon-serial`/`calibration` 两个 nvmem cell 位于未 attach 的 UBI 卷 `ri` 的 nvmem-layout，`devm_nvmem_cell_get()` 对 `airoha_xpon_identity_init` 与 `en7572_probe` 永久返回 `-EPROBE_DEFER`，形成 ~100 Hz deferred-probe 循环；xpon 资源绑定、omci0/oam0、LED 与 PONWRT 全部未成立。按 runbook 断电 ≥32 s 回退生产 boot54 FIT，设备保持 RUNNING。

## 1. 镜像、bootargs 与协议

- FIT：`xg-md-phaseb-pon-k149-leds.itb` sha256 `7ded0e587a487f911c6b9a123c0ec2dabd09889ff7982807af7f10cd1ffcac37` / **121,430,399 B**
  - kernel **#149** `5402b2ba…8b6`（17,088,104 B）、fdt `53353bb1…`（Phase B LED 生产候选：`pon0-*`→`eth5-*`）、ramdisk `ecc92144…`（104,316,208 B，Boot #57 双修复 + PON 模块/用户态）
- TFTP：`/srv/tftp/xg-md/xg-md-phaseb-pon-k149-leds.itb`（与 `$W/fit/` 双份 sha 一致；boot52/53/54/57 原位保留）
- 装载：**0x87000000**；`tftpboot` → `Bytes transferred = 121430399`；`bootm 0x87000000`；banner `Linux version 6.18.60 … #149 SMP`
- bootargs：U-Boot **瞬态** `setenv bootargs`，959 B 行（文件 960 B，sha256 `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`；行 sha256 `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）
  - 基础 = 生产 22 模块行（`board55_w5b/00_preflight/bootargs_b55.txt`，`dbfa45cf…`）
  - 追加：`ros.bg=…,/usr/sbin/pon-launch`；`ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko`；`ros.insmodpondelay=45`
  - 其余 `ros.insmoddelay=1`、insmod 15 项、insmodlate 7 项、`ros.netif=eth4`、`ros.dbgsh=2222`、IP 等逐字不变；**未 saveenv、无 flash/NAND 写**
- 协议/R-06：relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>` prompt；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`）
- 串口：`serial/b58-boot58.log`，**7,460,266 B**，sha256 `5b6d009e816a21242aff50620dde95fac2c19de7679a9965aa8281471760c759`；驱动事件 `logs/driver_events_b58.txt` sha256 `e72aa8e225b657ba56d9f62786848adfd723f71f40affe6158d604e8c52920da`

## 2. 行 a — 启动健康（PASS，write-sect PENDING-CREDENTIALS）

证据：`result_b58.json`（sha256 `e805ac61…`）、`serial_analysis_b58.json`（`5cfbd2a1…`）、`10_health/`。

- banner **#149**；cmdline 含 Phase B 三 token（`ros.insmodpon` / `ros.insmodpondelay=45` / `pon-launch`）
- **26 模块 Live** = 23 baseline（22 boot + `roscompat`）+ 3 PON；PON 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`（45 s 延迟槽，串口 `compat: pon insmod deferred` → `compat: pon insmod now`）
- 串口 compat **25 条 insmod 精确顺序**：15 early（packet_hook…ipip）+ 7 late（sit…imq）+ 3 PON；`roscompat` 单独先载
- 串口/dmesg **0 Oops/WARN/BUG**（串口 0 命中；dmesg crash 计数 0）
- guest `/ros/nova/lib/console/1073741824.mem` = `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`（官方，Boot #57 修复保持）；`/init` = `343dc26918f133878af76c5338007fd28dff8c45fac39dc1b51830a41234677f`（Phase B init，含 option 布局 + PON insmod）
- Boot #57 的 option 布局两条串口日志仍在：`compat: /bndl/option mounted from /option`、`compat: /pckg/option -> /bndl/option`
- **write-sect 0/0：PENDING-CREDENTIALS** —— 官方 RouterOS CLI 认证不可得（见 §6），串口控制台经 CR 探测无交互 CLI；RAM-only/无 saveenv 证据成立，但该字段本身无法读取

## 3. 行 b — Provider 绑定（FAIL，核心）

证据：`20_provider/`（`dmesg_provider_line_count.txt`、`dmesg_resources_bound_count.txt`、`kprobe_probe_defers.txt`（`bf11d8d9…`）、`nvmem_ubi_runtime.txt`（`1bd8c10e…`）、`dtb_nvmem_cells.txt`（`6e26a631…`））。

**成立的证据（部分）**：

- `[    2.821056] en7581_fp 1fb50000.ethernet: eth5 ready: GDM2 PON netdev MAC 02:dd:57:d4:b6:f7, QDMA1 provider ready`
- `QDMA1 started: 32 RX rings, 4 TX rings, RX slot capacity 1664 B`（4 次；`QDMA1 ready` 为 `dev_dbg`，本 boot 未打印）
- `[   52.626655] airoha-xpon 1fb64000.ethernet: PON data path uses the en7581_fp provider`（provider `symbol_get` 成功）

**失败证据**：

- 上述 provider 行自 52.626 s 起以 **~100 Hz 刷屏**，串口共 **83,030 行**（last 899.745811 s），deferred-probe kworker `u17:0` 持续占 CPU
- `PON resources bound to eth5` **0 次**；`/sys/class/net/eth5/xpon` 不存在；omci0/oam0 不存在
- kretprobe（tracefs）：
  - `airoha_xpon_identity_init` ret=`0xfffffffffffffdfb`（**-517 = -EPROBE_DEFER**）
  - `airoha_xpon_probe` ret=`0xfffffdfb`（-517）
  - `en7572_probe` entry + ret=`0xfffffdfb`（-517），与 xpon 同属同一 deferred-probe 循环（~10 ms/轮）

**根因（确定性）**：

- xpon 节点 `/soc/ethernet@1fb64000`：`nvmem-cells = <0x25>`、`nvmem-cell-names = "pon-serial"`；`0x25` = `ubi-volume-factory`(volname **"ri"**) `nvmem-layout` 下 `pon-serial@1a { reg=<0x1a 0x0c> }`
- EN7572 节点 `/soc/i2c0@1fbf8000/optical-front-end@50`：`nvmem-cells = <0x2c>`、`nvmem-cell-names = "calibration"`；`0x2c` 同属该 UBI 卷 nvmem-layout
- `airoha_xpon_identity_init()` 的 `devm_nvmem_cell_get(dev, "pon-serial")` 与 `en7572_probe()` 的 `devm_nvmem_cell_get(dev, "calibration")` 对 `-EPROBE_DEFER` 原样返回
- 本 boot UBI 未 attach：`/sys/class/ubi` 仅 `version`（无 ubi0/volume）；`/sys/bus/nvmem/devices` 仅 mtd0–3（mtdram/all_flash/bl2/ubi mtd 设备，无 nvmem 布局设备）；`/proc/mtd` 中 `ubi` 分区存在但未 attach → nvmem provider 永不注册 → 两个 probe 永久 defer

**归类**：**P-B-05**（provider 真机运行期绑定）为主；**P-B-04**（EN7572 calibration/BOSA 源）为伴。均属 runbook §9 待证项；非 P-B-01（QDMA1/GDM2 序列已见 started/provider ready）、非 P-B-03（未到复位路径）。

## 4. 行 c — PON 对象（FAIL）

证据：`30_pon_objects/`。

- `omci0`/`oam0`：**不存在**（`/sys/class/net` 无匹配；xpon probe 未执行到 `create_control_rtnl`）
- `/sys/class/net/eth5/xpon`：**不存在**
- genl `xpon` family：module_init 的 `genl_register_family()` 已随模块加载执行（模块 Live），但因 probe 未完成无对象可查；guest 无 `/proc/net/genetlink` 且无 auth-free `genl` 工具 → 子项 **PENDING**
- LED：DT 已重命名 `eth5-*`（fdt `53353bb1…`），但 `eth5-*` trigger 由 xpon probe 的 `airoha_xpon_leds_create()` 注册，未执行；`/sys/class/leds` 仅 `en7581-gsw:0f:green:lan-1`
- 预期“LOS 亮、registration/online 灭”因 trigger 未注册而无法呈现

## 5. 行 d — PONWRT 用户态（FAIL，诚实）

证据：`40_ponwrt/`。

- **pon-launch 已运行**：串口 `compat:… pon-launch: starting (template /pon/pon.conf, runtime /ram/pon.conf)`（14.647322 s）；自检日志 `pon-selftest.log`（`d423bfc9…`）仅两行
- **120 s 超时**：`[  134.723581] pon-launch: timeout after 120s: eth5 xpon/omci0 absent; no kernel PON backend, not starting airoha-pond`
- `airoha-pond`：**未启动**（launcher 在 fork 前超时；ps 无进程）
- `ponctl list` → `ponctl: no PON device with an xpon binding was found`，RC=1
- `ponctl --device eth5 status --json` / `mode set xgpon` / `identity set --serial 4C41420000000001 --registration-id default` → 均 `ponctl: PON device 'eth5' was not found or has no xpon binding`，RC=1
- `pondctl status/events --line line0` → `No such file or directory (os error 2)`，RC=1
- **无假 online**：未出现任何伪造 lifecycle/optical_signal/rx_power 数据；PONWRT 在无后端时干净失败

## 6. 行 e — RouterOS 官方面（PENDING-CREDENTIALS）

证据：`50_parity/`、`00_preflight/ssh_banner.txt`。

- **凭据缺口**：本次执行环境无 `ROS_USER/ROS_PASSWORD/SSHPASS`（环境变量为空）；按主 agent 指令不落盘、不猜/不暴力。SSH 22 仅能读 banner `SSH-2.0-ROSSSH`；**串口控制台不是交互 CLI**（向容器 `/dev/ttyACM1` 侧 CR 探测仅回显 CR，无 login/CLI prompt）→ 官方 `PON@pon1`/`waiting-for-link-up`、`/interface ethernet`、bridge FDB、mesh 控制面、ovpn 等官方 CLI 行无法读取
- 已采非认证证据：管理 IP ping 2/2（0% loss）；`SSH-2.0-ROSSSH`；内核 `eth5` 存在、MAC `02:dd:57:d4:b6:f7`、down；portinfo 在 Boot #58 仍 hook eth5（串口 dmesg）；23 baseline 模块在位；官方 daemon（loader/parser/net/bridge2 等）运行
- **未判定为回归**：无任何证据表明交付集行为变化；缺口仅为读取通道

## 7. 回退与终态（按 runbook）

任何行 FAIL 的处置：断电 ≥32 s → 生产 boot54 FIT → 保持 RUNNING。

- 回退镜像：`xg-md-fwdfast-p0-boot54-k149-promo.itb` sha256 `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B；生产 22 模块 bootargs 文件 `dbfa45cf…`
- 装载：0x87000000，`tftp_bytes=116846255`，banner **#149**
- 回退健康（`60_final/rollback_health.json`，sha256 `4588490f…`）：23 模块（22 boot + roscompat；PON 模块 0）、cmdline 无 `ros.insmodpon`、`eth5` down/MAC F7（WP8-lite 生产形态）、ping 3/3、`SSH-2.0-ROSSSH`、dmesg crash 0
- 回退串口：`serial/b58-rollback-boot54.log`，**73815 B**，sha256 `d40016d4793b30a34f7abcab14e0ff4f3d36735edb144572a1844bacab586767`
- 终态：**板卡 RUNNING（生产 boot54 栈）**；write-sect 与 `/export` 因无官方 CLI 记 **PENDING-CREDENTIALS**；无 saveenv/无 flash 写；单飞锁释放；串口归档

## 8. 台账

- `results.jsonl`：1495 → **1496** 行，sha `f26284fc…` → `c18489d6…`；新增行 **`XG040G-PON-PHASEB-001`**，status **FAIL**，batch `PON-PHASEB-B58`（append-only；`90_ledger/results_jsonl_append.log`）
- 板账 `opros_build/docs/board/BOARD_BOOT_LEDGER.md`：追加 **Boot #58** 段（purpose/result/serial/write-sect/export diff）

## 9. 证据索引（sha256）

| 文件 | sha256 |
|---|---|
| `serial/b58-boot58.log` | `5b6d009e816a21242aff50620dde95fac2c19de7679a9965aa8281471760c759` |
| `logs/driver_events_b58.txt` | `e72aa8e225b657ba56d9f62786848adfd723f71f40affe6158d604e8c52920da` |
| `result_b58.json` | `e805ac6153b7fff3efcddfe7a3885fca277edc5c40a86f9d21e844a9d329c190` |
| `serial_analysis_b58.json` | `5cfbd2a18f09960463843fb8b30b06486b28c3454a185138620a6d48512d7871` |
| `20_provider/kprobe_probe_defers.txt` | `bf11d8d9ac6910cbd17b5d0bb5119ba745371ee108e5520db09497a68abeaf6e` |
| `20_provider/nvmem_ubi_runtime.txt` | `1bd8c10e73a0ae2522b6b8403460d48ff5fccfe72bfc847b229daad58733c46e` |
| `20_provider/dtb_nvmem_cells.txt` | `6e26a631ec551bd93495d37255000680a3f5cc4d0c918eca1886b492713060c9` |
| `40_ponwrt/pon-selftest.log` | `d423bfc9fce0c9ebdad2862231b9b51a9acf337360c615984f50425c0159fc50` |
| `00_preflight/bootargs_b58.txt` | `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392` |
| `60_final/rollback_health.json` | `4588490f0e4c19f4c917df4afd33d75d8bc2855d20d944ce557caa94454b27ae` |
| `60_final/pre_rollback_state.json` | `dce1b9fe0e9ecec774b7e3ed04c67c6363d4b9a446b7ede491ddb6b63885408a` |
| 验证 FIT | `7ded0e587a487f911c6b9a123c0ec2dabd09889ff7982807af7f10cd1ffcac37` |
| phaseb runbook | `c476ed187f1ed01785acdfa2ac5c7d3ccf8d5a274b5c410b918d5d55c9bceeec` |

## 10. 判据修正与限制（如实）

1. **串口交错重构**：内核 printk 会插入 compat 输出行中间（如 `compat: insmod /air[52.626]…\noha-en7572.ko`）。正确重构需删除“时间戳+整条内核消息+其换行”后再正则；修正前首跑解析 artifact（early 15 缺 2、late/pon 空）保留于首跑输出，不构成数据。
2. `QDMA1 ready` 为 `dev_dbg`，默认不打印；行 b 以 `QDMA1 started` + `eth5 ready … QDMA1 provider ready` 证明 QDMA1/provider 就绪。
3. `/proc/modules` 中 portinfo 模块名为 `portinfo_eth5`（首跑基线检查口径已修正）。
4. 串口控制台不是官方 CLI；主 agent 指定的“串口 official CLI”通道在本 compat 栈不成立（CR 无 prompt），官方 CLI 仅 SSH 认证通道，本次不可得。
5. 本轮不做任何代码/参数绕过（如 `serial_number` 模块参数或 UBI attach）；按 runbook 失败回退，修复留待后续波次（建议：compat init 在 PON insmod 前 attach UBI `ri` 卷，或显式传入 PON serial/registration，或 identity 对 nvmem defer 有界回退）。
6. 未触碰 lan3；未做破坏性测试；官方文件零修改；无 git 操作。
