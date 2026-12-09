# Boot #64 — W11-A ponwrt 额外字段包真机验证（官方机制 config 子菜单 39 字段；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非凭据行为门 a/b/c 真值面/d 官方基线/f hash-parity PASS；CLI/TAB/S1 与 set→UCI 物化 PENDING-CREDENTIALS）**。W11-A 按官方包形态在 `/interface/ethernet/pon` 下附着唯一子菜单 `config`，承载 ponwrt 额外 **9 配置 + 30 状态 = 39 字段**；本镜像相对 Boot #63 **仅新增官方机制包 `1342177280.mem`（base 0x50000000）并替换 provider 为 fix3**，其余全树逐字节相同。板上实测：包按官方挂载规则映射于 `0x50000000`，官方主 DB/7 bundle/PON 数据零回归；provider 以新哈希运行并读取 `/ram/pon.conf`；debugfs/sysfs 真值可读且无 OLT 诚实态（wait-optical-signal，不伪造 online）。
- 挂账：**CLI 字面行 PENDING-CREDENTIALS**（`config print/detail/value-list/set/回读/非法值拒绝`、官方 `print/set/monitor`、`write-sect`）；**set→/ram/pon.conf UCI 物化未在板上触发**（需 CLI；QEMU 已证）；TAB/S1 板上复跑凭据门。无 OLT 使 OMCI/T-CONT/GEM 协议态无法产生。
- 板卡终态 **RUNNING（Boot #64 FIT）**；未触发回滚；单飞锁已释放（FREE）；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot64-w11a-w10d.itb` sha256 `e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb` / **121674275 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` / 24,213 B（同上） |
| initrd | `c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393` / 104,560,156 B（关键成员 15/15 + 缺席项/符号链接核验） |
| 新增包 | `1342177280.mem` `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5` / 135,027 B（base `0x50000000`，官方 M3 24B trailer，vtoff/vtsize 0x10000） |
| provider | `3020d0ad…`（fix3；Boot #63 基线 `3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e`） |
| QEMU 对照 initrd | `9504c46c7bbc0350ed73910c910f5d6c7885324f0dc2a979f0a12fb73b3124ed`（与生产 initrd 逐成员对比仅 portinfo.ko 差异） |
| bootargs | 960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121674275` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀） |
| 断电 | `D0 01` hold 32 s（串口 0 B）→`D0 00`；PHY10 回读门；U-Boot `AN758X>` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder；预检 LOCK_FREE→held，结束释放、flock 探测 FREE |

- **Boot #63→#64 全树差证明**：逐成员树哈希对比（files 1091→1092）仅新增 `ros/nova/lib/console/1342177280.mem`、替换 `ros/nova/bin/pon-provider` 两处；cpio 成员 1328→1329（差 +1）。其余全部逐字节相同。计数口径：`cpio -it` 行数不含 `TRAILER!!!` 记录；W11-A 报告的 1329→1330 为含 TRAILER 的同一计数（1328+1→1329+1），成员差值与新增包一致。
- **Hash-parity（QEMU 证据迁移）**：生产 initrd 与 QEMU 已验证 initrd `9504c46c7bbc0350ed73910c910f5d6c7885324f0dc2a979f0a12fb73b3124ed` 全成员逐一对比，仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `ed8b6625…`）不同；其余成员逐字节相同，含官方 net/parser/主 DB/loader/mproxy/libumsg/`/init`/provider/omcimain/新增包。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 + guest 哈希 | **PASS**（write-sect PENDING） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard 1/1、串口 76953 B；主 DB/新增包/provider/init/omcimain/launcher/trace/portinfo/net/parser/loader/mproxy/libumsg 全对；官方 webfig 在、自制 JG 缺席 |
| b | 包挂载 0x50000000 | **PASS** | parser maps 9 个 .mem；新增行 base 0x50000000 offset 0；官方主 DB 0x40000000 + 7 bundle；0 crash；PON 数据完整 |
| c | extras 状态（dbgsh） | **PASS（真值面）**；set→UCI PENDING | provider acquire + state；/ram/pon.conf 在且被读取；debugfs/sysfs mode sink 与状态真值；无 OLT 诚实 wait-optical-signal/0，10 s 计数不增长；set 物化 QEMU 已证 |
| d | 官方基线 | **surfaces PASS**；CLI 字面 PENDING | net/parser/主 DB/launcher/omcimain/trace 与 Boot #63 逐字节相同；官方 PON 对象仍发布；print/set/monitor 未执行（无凭据） |
| e | 扩展 CLI 行 | **PENDING-CREDENTIALS** | config print/detail/value-list/set/回读/非法值拒绝与官方 CLI 需认证；QEMU 证据 `dae3d7fa…/1ea1850a…/f4da84f2…/fd0eed8f…/5d970637…` |
| f | SW-13 | **hash-parity + dbgsh 部分 PASS**；TAB/CLI PENDING | QEMU 48 探针/TAB-15 引用哈希核验；板上 parser/loader/net 存活、映射双 mem、0 Console crash、dmesg 0 crash |
| g | 台账 | 已写 | `XG040G-PON-EXTRAS-001` PARTIAL；板账 Boot #64 |
| h | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康与 guest 哈希

- 串口：`Bytes transferred = 121674275`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 {}；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 76953 B（<1 MB）。
- guest：主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、新增包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、provider `3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`；loader/mproxy/libumsg 不变；官方 webfig `roteros.info`=`75dd8dae…`、`roteros-570de9d592d71b24.jg.gz`=`95d80d1f…`、`roteros.jg.gz`→官方 JG；自制 JG 缺席。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — 包按官方挂载规则映射于 0x50000000

- parser 进程 maps（节选）：
  ```
  50000000-50021000 r--p 00000000 00:02 2747                               /ros/nova/lib/console/1342177280.mem
  40000000-... r--p 00000000 ... /ros/nova/lib/console/1073741824.mem
  ```
- 恰 9 个 `.mem` 映射：官方主 DB + 7 官方 bundle（security/ppp/dhcp/hotspot/advanced-tools/ipv6/wifi）+ 新增包；新增映射 base **0x50000000**、文件偏移 0，符合 parser `0x21e30` 的 `mmap(MAP_FIXED at base)`（VA=FO+base）规则。
- 挂载后 dmesg/串口 0 crash；主 DB/net/parser 哈希不变，官方 PON 数据完整。

### 3.3 行 c — extras 状态真值与 mode sink

- provider 日志：`PON objects present after 45s (timer); state acquire`；state：
  `lifecycle=wait-optical-signal`、`optical=no`、`rx_power=-40.00`、`phy_ready=1`、`onu_state=O1`、`onu_id=1023`、`service_ready=no`、`data_path_configured=no`。
- `/ros/ram/pon.conf`（provider 运行时配置；启动种子）关键项：option device 'eth5'; option mode 'xgpon'; option serial_number '4C41420000000001'; option registration_id ''; option line 'line0'; option device 'omci0'; option omcc_version '0xb0'; option disable_enhanced_security '0'; option vendor_id ''; option equipment_id ''; option hardware_version ''; option software_version ''。
- debugfs `/sys/kernel/debug/airoha-xpon-eth5/line`：`configured_mode=xgpon`、`active_mode=xgpon`（mode sink 已生效于驱动）、`lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`；`frontend/pcs/registration/datapath` 全部可读；`registration onu_state=O1/onu_id=1023`，`pcs phy_ready=1`。
- sysfs `/sys/class/net/eth5/xpon/`：`serial_number=4c41420000000001`、`registration_id=default-zero`、`service_ready=0`、`data_path=configured=0 count=0 pending=0`。
- 诚实性：10 s 双采样关键计数（ploamd/rx_start/tx_packets/rx_packets/CRC）不增长；无 OLT 时不伪造 online，与 W11-A「状态诚实空/0」一致。
- **set→/ram/pon.conf UCI 物化**：板上未触发（无 CLI set；dbgsh 无 provider 消息注入通道——provider 只经 loader/nv 消息总线收命令，无文件/FIFO/套接字输入，`/ram/pon-req.bin|pon-rep.bin` 为 provider 写的调试转储且此处不存在；provider 日志无 `set fields=`；运行时 conf 为启动种子基线）。QEMU W11-A 已证：`cmd 0xfe0003 → set fields=0x9 → apply (direct driver)`，9 配置写入（mode=xgspon、operator_id=CTCU、disable_enhanced_security=1、alloc_id_timeout=45、operator=ieee、model=MODL、firmware_version=FW1、chipset_id=0011223344556677、ge_ports=4；`pon.conf-final.txt` `a2e71785…`）。

### 3.4 行 d/e — 官方基线与扩展 CLI

- surfaces：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810ccc…`、launcher `bae20198…`、omcimain `e53e2624…`、trace `7a384562…` 与 Boot #63 逐字节相同；官方 PON 对象 `AMap object publish sent`、45 s 状态获取同形。
- QEMU 证据引用（逐哈希核验并复制到 `40_cli_parity/qemu_refs/`）：extras_brief `dae3d7fa…`（`Columns: NAME, OMCC-VERSION` + `0 pon1 v1.0`）、extras_detail `1ea1850a…`（39 字段）、extras_vlist `f4da84f2…`、extras_validation `fd0eed8f…`（set rc=0、回读、provider 拒绝 bogus/TOOLONG/abc/99）、official_cli `5d970637…`、pon.conf-final `a2e71785…`、provider-final `715ca08d…`。
- 板上 CLI/TAB/S1 字面行为：PENDING-CREDENTIALS（无 `ROS_*`；SSH 仅 banner；串口非交互 CLI）。

### 3.5 行 f — SW-13 hash-parity 与板上可及部分

- QEMU 引用：`sw13_console_raw.txt` `d325ba1c…`、`tab2.txt` `28a3f747…`、`p1-console.log` `4d769435…`（哈希核验并复制到 `50_sw13/`）；W11-A QEMU 48 探针 token 与 Boot #63 基线逐项相同（24 bad command + 17 syntax + 1 no such item），TAB-15 全含且含 `config`，0 crash。
- 板上 dbgsh：parser/loader/net 存活；parser maps 官方主 DB+7 bundle+新增包；串口/provider `Console has crashed`=0；dmesg 0 crash。
- 板上 TAB-15/S1 七菜单字面行为：PENDING-CREDENTIALS。

## 4. PENDING-CREDENTIALS（零凭据、零落盘、不猜）

1. `/interface ethernet pon config print / print detail / value-list`、`set numbers=0 <9 配置>`、回读与非法值拒绝。
2. 官方 `/interface ethernet pon print / detail / value-list / terse / set / monitor`。
3. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，读数需认证）。
4. SW-13 48 探针 / TAB-15 / S1 七菜单板上复跑（凭据门；QEMU 已绿）。

## 5. 关键发现

1. **官方机制成立**：新增包单独映射于 `0x50000000`，不改官方主 DB schema；parser 同时加载官方 7 bundle + 主 DB + `config` 包，官方 PON 表面零回归。
2. **差异面精确**：Boot #63→#64 全树仅新增包 + provider fix3 两处；cpio 成员 1328→1329（+1）；生产/QEMU 仅 portinfo shim 一处差异。
3. **状态诚实**：无 OLT 时 debugfs/sysfs 给 LOS/wait-optical-signal/O1/全 0 计数，provider state 与 debugfs 一致，不伪造 online；30 状态字段的数据源均可读。
4. **set 物化证据链**：板上因凭据门未触发 set，但 provider fix3 的 `cmd 0xfe0003 → pon_apply_flat → /ram/pon.conf` 路径已由 QEMU 同哈希二进制验证（set fields=0x9 + direct driver + UCI 物化），board 侧运行时 conf 为同一 provider 读取，路径可达性由 provider 日志/hash-parity 支撑。
5. **不变式保持**：官方主 DB/net/parser/loader/mproxy/libumsg/webfig 全部哈希不变；26 模块载序、0 crash、RAM-only 全部保持。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #64 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（holder pid 786706 kill 后 flock 探测 FREE）；串口 `serial/b64-boot64.log` **76953 B** sha256 `8eccaff91ea9c9b7ce094675ddbc4ee0720ef81971a31ee1ca460681b5698987`；marker `1ae20a9e916d269bdef54fc31ee5be145d3ebcef0e80d7ab9af3acb6f78173a0`。
- 回滚路径（未触发）：Boot #63 FIT `xg-md-boot63-w10d.itb` sha256 `e16ddea4…`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/成员/Boot #63→#64 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b64.json`、`row_b64.json`、`ledger_section_b64.md`、`SHA256SUMS`。
- 依据：W11-A `$S/pon_campaign/extra_fields_20261207.md`（sha `c62f6a7f0496e3f53f5841c5d5b9a5b69a3f0fcc90f631bf09c8a6e0ef80f328`）。

（完）
