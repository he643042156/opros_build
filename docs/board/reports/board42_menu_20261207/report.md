# Boot #61 — W10-B parser 修正 + D1/D2 真机验证报告（kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非认证行为门全绿）**。行 a/e 全 PASS；行 b（D1）实机冷启动挂载与真值源 PASS；行 c（D2）修复二进制与分支行为 PASS；行 d（`.mem` 注入）装载/映射/无崩溃 PASS。两项挂账：**字面客户端 getall/0x223 捕获 PENDING-CREDENTIALS**（无 RouterOS CLI/WinBox 凭据）；**provider 启动早于 xpon 驱动的顺序问题**（一次性 self-test 为空，设计层跟进）。
- 板卡终态 **RUNNING（Boot #61 FIT）**；未触发回滚。单飞锁全程持有并已释放；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot61-w10b.itb` sha256 `2af4b821eddb2cf78cc2bebafa19006adda5046615cb4c53844a8fc772ee502c` / 121,731,047 B |
| kernel | #149 `5402b2ba…8b6` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `cd34284b…144` / 24,213 B（FIT 成员提取核验） |
| initrd | `884100a9…5d60` / 104,616,940 B（8/8 关键成员逐字节核验） |
| 关键成员 | `/init`=`a1ec8a3a…`（init-d1）、`pon-provider`=`f7f550ab…`（D2 修复）、`1342177280.mem`=`82453a9a…`（131,976 B）、主 DB=`77810ccc…`、`pon-launch`=`bae20198…`、`trace.so`=`7a384562…` |
| bootargs | 瞬态 959 B 行，文件 sha `ae88032f…`、行 sha `d6a2c608…`（沿用 Boot #60 已证行；未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121731047` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀）；断电 `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder（PID 683392）；结束释放 |

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard PON_BOUND_OK（增长 0 B）；`.mem`/`/init`/provider/launcher/trace 哈希与 W10-B 逐字节一致；官方 ELF 不变 |
| b | D1 debugfs 冷启动 | **PASS**；字面 getall PENDING-CREDENTIALS | D1 marker 早于 loader（offset 28559 < 37953）；镜像内 ro 挂载；provider 命名空间见真值（mode=xgpon/rx=-40 类/O1/phy_ready=1）；官方 ponctl 8/8 一致 |
| c | D2 `phy_ready` | **PASS**；字面 0x223 捕获 PENDING-CREDENTIALS | 修复版 `f7f550ab`；分支输入真（frontend 无 phy_ready、pcs.signal_detected=1）；派生 0x223=`yes`、无 `%s`；QEMU `pon-rep-populated.bin` 0x223=yes |
| d | `.mem` 注入实活 | **PASS**；CLI 行为面 PENDING-CREDENTIALS | 文件 `82453a9a…`；parser maps 映射 `1342177280.mem@0x50000000`；`w10a-table: PRinf/HDinf patched`；0 崩溃；官方树字节平价 |
| e | WinBox/webfig | **PASS**；GUI USER-VISIBLE | `c2106323…`/`fd362f85…`、unique/size/symlink 自洽；HTTP 200 且逐字节同哈希 |

## 3. 详细证据

### 3.1 D1（行 b）

- 串口顺序：`compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`（offset 28559）→ `compat: exec /nova/bin/loader`（offset 37953）→ `creating loader`（offset 39414）。
- 挂载：`/proc/mounts` 实测 `debugfs /ros/sys/kernel/debug debugfs ro,relatime 0 0`（镜像行为，非验证者 stopgap）。
- provider 自身命名空间（`/proc/974/root/sys/kernel/debug/airoha-xpon-eth5/*`）：mode=xgpon、lifecycle=wait-optical-signal、optical_signal=0、rx_8472=0x0001、pcs.signal_detected=1、phy_ready=1、onu_state=O1、onu_id=1023。
- 官方 `ponctl status --json`（launcher 冷启动自检 58 s + 本次实测）：mode=xgpon、identity `4c41420000000001`、lifecycle=wait-optical-signal、optical_signal=false、rx=-40.0000、phy_ready=true、onu_state=O1、service_ready=false；与同一 `pon_status_json()` 派生的 getall 期望 8/8 一致（lifecycle/optical/rx/onu/service_ready/mode/temp/volt）。
- **顺序发现**：provider 于 ≈16.0 s 启动（`/proc/974/stat` starttime=1601 jiffies @100Hz），xpon insmod 在 52.6 s、debugfs 文件 ≈56.9 s 出现——一次性启动 self-test 为空。D1 仍保证**按请求**的 getall 读取真值；下一波建议 launcher 在 PON objects 就绪后再拉起 provider。

### 3.2 D2（行 c）

- `provider_w10a.c`（sha `0d42d9ee…`）`snprintf(phy, sizeof(phy), "%s", sig)`；板上二进制 `f7f550ab…` 与 W10-B 修复件一致。
- 实机触发分支：frontend 无 `phy_ready`，pcs.signal_detected=1 → phy="1" → `pon_fill_status` json_bool → 0x223=`yes`（派生）；provider 日志/自检无字面 `%s`。
- QEMU 参考：`pon-rep-populated.bin`（`09f52576…`）顶层 0x223=yes。板上字面 getall 回复需客户端触发，记 PENDING-CREDENTIALS。

### 3.3 `.mem` 注入（行 d）

- 文件：`/ros/nova/lib/console/1342177280.mem` sha256 `82453a9a…`，131,976 B；`hexdump` 头部 M3/VA 形态正常。
- parser（`/nova/bin/parser`，pid 1065）`/proc/1065/maps`：
  - `40000000-40210000 r--p … /ros/nova/lib/console/1073741824.mem`
  - `50000000-50021000 r--p … /ros/nova/lib/console/1342177280.mem`
  （filename 十进制=VA base；子菜单记录已由官方 parser 装载）
- 表补丁/LD_PRELOAD：`/ros/ram/pon-table.log` 与 `pon-parser-table.log` 含 `w10a-table: PRinf/HDinf patched`；parser/provider `LD_PRELOAD=/trace.so`。
- 崩溃面：串口 `Console has crashed`=0；dmesg/串口 0 Oops/WARN/BUG。
- 字节平价：主 DB `77810ccc…`、官方 loader/mproxy/libumsg 不变、webfig 文件不变；initrd 相对 Boot #60 仅新增该 `.mem`（`cpio` 成员差 1）。
- CLI 行为面（SW-13/TAB-15/S1、官方 `/interface ethernet pon print`）PENDING-CREDENTIALS；QEMU W10-B 参考：48 探针 0 差异、TAB 15/15、0 crash。

### 3.4 WinBox/webfig（行 e）

- `roteros.info`=`c2106323…`（116 B，`unique: "roteros-49b6827495d96165.jg"`、`size: 950150`）、`roteros-49b6827495d96165.jg.gz`=`fd362f85…`（115,168 B）、`roteros.jg.gz →` 新名；HTTP 三文件 200 且响应体逐字节同哈希。
- WinBox `Interfaces → PON`（Line/OMCI/OAM/Status 四 tab + 新增 w10sub 子菜单面）：USER-VISIBLE 留给用户实点（无凭据）。

## 4. PENDING-CREDENTIALS（零凭据，不落盘、不猜）

`write-sect`/`/export`、字面客户端 getall（`/ros/ram/pon-rep.bin`）与 0x223 字段捕获、SW-13 40 探针、TAB 15、S1 七菜单、官方 `/interface ethernet pon` 属性面、WinBox 实点与双向同步、bridge/mesh/ovpn 官方 CLI spot。

## 5. 终态与用户可见项

- 板卡 **LEFT RUNNING**（Boot #61 FIT）；单飞锁 **FREE**；串口 `serial/b61-boot61.log` 78134 B sha256 `861bdb8eec42d350c2104217c0a94488e07584d379c0198827928c2b056cb62a`；driver 事件 sha256 `9e50c52ecadf4d57e71a5a9278013ff6cbd59f62636e7e204aef9eb557fcc88e`；marker `5f663a82d2bc3eda93d26820e9f93ecc3cbc233a94f3928878d4e3a20e9a686e`。
- **USER-VISIBLE（需用户亲自）**：WinBox 登录后打开 **Interfaces → PON**；本镜像含 `1342177280.mem` 子菜单（w10sub），官方 PON 页/属性面保持原样。`phy_ready` 在 getall/WinBox 中应为 `yes`（非 `%s`）；状态值来自 D1 镜像内 debugfs ro 挂载。
- 回滚路径（未触发）：断电 ≥32 s → TFTP 启动 Boot #60 FIT `xg-md-boot60-w10a.itb`（`09eba386…`，保留于 `/srv/tftp/xg-md/`）或 Phase B leds FIT `1d3f1030…`。

## 6. 证据索引

- `00_preflight/`（preflight_result.json、relay_identity_b61_raw.txt、w10b_initrd_members.json、fit_member_manifest.json、fit_layout_dumpimage.txt）、`10_health/`、`20_d1/`（debugfs 原始/解析、provider 命名空间、provider 日志/自检、ponctl status、provider_vs_genl_consistency.json）、`40_mem/`（注入头、parser maps、表补丁、LD_PRELOAD）、`50_webfig/`（文件与 HTTP）、`60_final/`、`serial/`、`logs/`（serial_analysis_b61.json、watch_b61.json、driver 日志）、`tools/`、`result_b61.json`、`row_b61.json`、`ledger_section_b61.md`、`SHA256SUMS`。
- W10-B 依据：`$S/pon_campaign/parser_rea_20261207.md`（sha `c30fce75…`）。

（完）
