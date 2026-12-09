# Boot #63 — W10-D WinBox 空白 PON 页修复真机验证（官方 webfig 资产还原 / 自制 JG 移除；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非凭据行为门 a/b/c 全 PASS；d/e surfaces hash-parity PASS）**。WinBox 空白页根因按 W10-D REA 结论处置：不再走自制 provider 页，恢复官方 WebFig 资产，改用官方 WinBox 4.5 原生 PON 标签（Ethernet 对话框内，`0x1388` 门控由官方 net 对象点亮）。本镜像相对 Boot #62 **仅 webfig 引用关系 3 处变化**（官方 `roteros.info`、官方 `roteros.jg.gz` 符号链接、删除自制 JG），其余全树逐字节相同。
- 挂账两项：**WinBox PON 标签实点 USER-VISIBLE/PENDING-CREDENTIALS**（需用户登录点验；QEMU 已给机器证据）；**CLI/TAB/S1 字面行为 PENDING-CREDENTIALS**（无 `ROS_*`，不伪装）。无 OLT 使 OLT 相关字段诚实缺省。
- 板卡终态 **RUNNING（Boot #63 FIT）**；未触发回滚；单飞锁已释放（FREE）；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot63-w10d.itb` sha256 `e16ddea41a50d1728a5375fce2b2c332e195c83007963b09c218ef6eefe879cf` / **121539103 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` / 24,213 B（同上） |
| initrd | `7872fb02553ad8bc3e28b81844a9105ff2294308429b6fabffde0e089cbfe4fa` / 104,424,984 B（关键成员 14/14 + 缺席项/符号链接核验） |
| QEMU 对照 initrd | `cf161100aebfc413b41ceed0905244423d059266c3798de8b87ca36580f41fab`（与生产 initrd 逐成员对比仅 portinfo.ko 差异） |
| bootargs | 960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121539103` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀） |
| 断电 | `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 回读 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder；预检 LOCK_FREE→held，结束释放、flock 探测 FREE |

- **Boot #62→#63 全树差证明**：逐成员树哈希对比（files 1092→1091）仅 `roteros.info`（`c2106323…`→`75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6`）、`roteros.jg.gz` 符号链接（custom→`roteros-570de9d592d71b24.jg.gz`）、删除自制 JG `fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614` 三处；cpio 成员 1329→1328（差 1）。其余全部逐字节相同。
- **Hash-parity（QEMU 证据迁移）**：生产 initrd 与 QEMU 已验证 initrd `cf161100aebfc413b41ceed0905244423d059266c3798de8b87ca36580f41fab` 全成员逐一对比，仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `ed8b6625…` vs 通用 `6281e27c…`）不同；其余成员逐字节相同，含官方 net/parser/主 DB/loader/mproxy/libumsg/`/init`/provider/omcimain。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 + guest 哈希 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard 1/1、串口 76930 B；主 DB/init/provider/omcimain/launcher/trace/portinfo/net/parser/loader/mproxy/libumsg 全对；官方 webfig 资产在、自制 JG 缺席 |
| b | WebFig/WinBox 资产 | **PASS（文件/HTTP）**；PON 实点 USER-VISIBLE | 官方三件套 HTTP 200 同哈希；symlink→官方 JG；自制 JG 四路缺席、URL HTTP 404；无自制 PON 页注入 |
| c | provider/omcimain/trace | **PASS** | 哈希与 Boot #62 全同；provider acquire + state 填充；trace preload 标记在；omcimain 无 OLT 自然不启动（同形） |
| d | 官方 CLI | **surfaces PASS；字面行 PENDING-CREDENTIALS** | net/parser/主 DB 与 Boot #62 逐字节相同；print/detail/set/monitor 未执行（无凭据） |
| e | SW-13 | **hash-parity + dbgsh 部分 PASS；TAB/CLI PENDING** | QEMU 48 探针 0 差异、TAB-15 PASS；板上 parser/loader/net 存活、仅映射官方 DB、0 crash |
| f | 台账 | 已写 | `XG040G-PON-WINBOX-001` PARTIAL；板账 Boot #63 |
| g | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康与 guest 哈希

- 串口：`Bytes transferred = 121539103`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 {}；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 76930 B（<1 MB）。
- guest：主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`；loader/mproxy/libumsg 不变；console 目录 `1342177280.mem` 计数 0。
- **webfig 资产**：`roteros.info`=`75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6`（116 B）、`roteros-570de9d592d71b24.jg.gz`=`95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`（947,350 B）、`roteros.jg.gz`→官方 JG；自制 JG `fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614` **不存在**（目录/roteros.info/符号链接//ram/gum.list 四路核验）。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — WebFig/WinBox 资产在线

- guest 目录：官方 JG 947,350 B 与官方 info；符号链接 `roteros.jg.gz -> roteros-570de9d592d71b24.jg.gz`。
- `/ram/gum.list` 由 `roteros.info` 重新生成为官方行（unique 570de9、size 947350；无自制条目）。
- HTTP（管理口）：`/webfig/roteros.info` 200/116 B sha `75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6`；`/webfig/roteros.jg.gz` 与 `/webfig/roteros-570de9d592d71b24.jg.gz` 均 200/947,350 B sha `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`；`/webfig/roteros-49b6827495d96165.jg.gz` 返回 HTTP 404。
- **无自制 PON 页注入**：自制 JG 是 W10-A `Interfaces→PON` 页载体，现四路缺席；官方 WinBox 4.5 原生 PON 标签（Ethernet 对话框内，`b1388`=5000 门控 + `s1389/u138a/s13ec–s13f5` 字段）为唯一表面。QEMU 机器证据：`m02_pon_tab.png`/`b01_pon.png`/`c04_applied.png`（填充 + 双向写 LOID）；板上实点为 USER-VISIBLE（用户点验）。

### 3.3 行 c — provider/omcimain/trace 仍加载（哈希不变）

- provider `3e4d075f…`、trace `7a384562…`、omcimain `e53e2624…` 与 Boot #62 完全一致；`/pckg/pon/nova/bin/omcimain` 可执行。
- provider 日志仍 `PON objects present after 45s (timer); state acquire`；state 已填充（`wait-optical-signal`/optical no/rx -40.00/phy_ready 1/O1）；pond 常驻、socket 在。
- 串口 `compat: LD_PRELOAD=/trace.so` 标记在（官方 CLI 路径仍加载 trace；WinBox 官方页不再使用 provider）。
- 自然无 OLT：eth5/pon1 carrier=0，官方 net 持 PON@eth5 对象但不 fork/exec omcimain——与 Boot #62 同形，非回归。

### 3.4 行 d/e — 官方 CLI 与 SW-13

- surfaces：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810ccc…` 与预检 Boot #62 逐字节相同（未修改官方文件）。
- QEMU：`b63_sw13_compare.json`（sha `b721b372907355f8`）48 探针 absent=40/empty=0/table=0、probe_class_mismatches=0、s1_mismatches=0、console_crashed=0、verdict PASS；`b63_tab15_compare.json`（sha `f7f40343b493d8e3`）verdict PASS、bad=[]。
- 板上 dbgsh：parser/loader/net 存活；parser maps 仅官方 `1073741824.mem`、无 `1342177280.mem`；`Console has crashed`=0。
- 板上 CLI/TAB/S1 字面行为：PENDING-CREDENTIALS（无 `ROS_*`；SSH 仅 banner，串口非交互 CLI）。

## 4. PENDING-CREDENTIALS（零凭据、零落盘、不猜）

1. WinBox 4.5 → Interfaces → `pon1` → PON 标签实点（用户操作；预期 Status 诚实非 online，身份/QCOM/v7.99/v1.1/OMCC 来自官方 net 对象）。
2. `/interface ethernet pon print / print detail / value-list / terse / set / monitor` 与非法值校验（官方 CLI 认证）。
3. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，读数需认证）。
4. SW-13 48 探针 / TAB-15 / S1 七菜单板上复跑（凭据门；QEMU 已绿）。

## 5. 关键发现

1. **修复面精确**：Boot #62→#63 全树仅 webfig 三处差异（info 内容、JG 符号链接、自制 JG 删除），其余 1327 个文件/链接逐字节相同；cpio 成员 1329→1328（差 1）。「官方文件零修改」成立：官方 JG/info 为原厂资产，本次只恢复引用关系。
2. **WinBox 表面切换**：自制 `Interfaces→PON` 页移除后，官方客户端原生 PON 标签成为唯一 PON 表面；不再依赖自制 provider 对象（其 `0xfe0013` DEAD 标志缺陷仅留档，未实施）。
3. **QEMU→板证据链**：生产 initrd 与 QEMU initrd 仅 portinfo shim 一成员差异；QEMU 的 WinBox 4.5 填充/双向写/SW-13/TAB-15 证据按 hash-parity 适用。
4. **不变式保持**：官方主 DB/net/parser/loader/mproxy/libumsg 全部哈希不变；provider/omcimain/trace 仍在（官方 CLI 路径用）；26 模块载序、0 crash、RAM-only 全部保持。
5. **计数口径**：W10-D 报告记 Boot #62 基线 1330、Boot #63 为 1329 名成员；本次 `cpio -it` 实测为 1329→1328（Δ=−1 一致）。两者差 1 属计数口径差异，本次验收以全树逐成员字节对比为准（差集恰为 3 处 webfig 变化）。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #63 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（holder pid 774533 kill 后 flock 探测 FREE）；串口 `serial/b63-boot63.log` **76930 B** sha256 `b515c1fa39f8f202ff6f2749e8cdf36d61e699306d1640efb76170d7759d3dd6`；marker `ad8cfd622ea9faabca7b12c84be4230b34decfe417fd4125e37b7379b673b016`。
- 回滚路径（未触发）：Boot #62 FIT `xg-md-boot62-w10c.itb` sha256 `791c2ed5…2eea17`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/成员/webfig 全树差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`、`50_webfig/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b63.json`、`row_b63.json`、`ledger_section_b63.md`、`SHA256SUMS`。
- 依据：W10-D `$S/pon_campaign/winbox_fix_20261207.md`（sha `23079bdbe9717c6d68944dba6fcf7d6b357f786f53e1978ce556cdf7ddfb7c50`）。

（完）
