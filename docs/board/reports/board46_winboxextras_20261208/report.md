# Boot #65 — W12-A WinBox 官方 PON 页增补真机验证（SFP 去页 + 9 配置 + PON Status 30 字段；provider fix6；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（0 FAIL；所有用户无关行为门 PASS；剩余 PENDING 均为凭据/用户交互或已如实登记的启动波次观察）**。W12-A 在官方 WinBox PON 对话框上完成两件事：① pon1/eth5 的 **SFP 标签不再渲染**（官方 JG 门控由 `on:'sfp'` 改绑能力派生的 `sfprate`，portinfo 显式不广告 caps bit 0x20，同时保留 PON 对象所需的 type-0 port-info）；② 官方 PON 标签内新增 **9 个配置参数项**，并以同对话框 **"PON Status" 兄弟标签**承载 **30 个状态/计数**（官方 `status` 元素绑定 `config` 子菜单；provider fix6 提供顶层平铺且去掉 0xfe0003 分页游标）。
- 板上实测（Boot #65）：FIT/initrd 逐成员核验、Boot #64→#65 差恰为 W12-A 的 4 处替换 + 1 处新增；26 模块、0 crash；webfig 新 JG 经 HTTP 逐字节一致并可解压到 `a635423a…`；provider fix6 以 peer(108)=0x6c 在 loader 注册、45 s 后接管 PON 状态、无 spin；eth5 的 `get_drvinfo` 3 条日志均 `flags=0x1 (sfp-rate masked)`（bit 0x20 已清）。
- 挂账：**CLI/TAB/S1/write-sect PENDING-CREDENTIALS**；**WinBox config-menu getall/getobj 转储 PENDING-USER**（无客户端请求，用户首次打开 WinBox PON 页即触发）；**parser 启动波次观察**（本 boot 未进入 pre-32 s 启动波次；user 进程与 telnet 登录提示按需正常，parser 预期在认证后按需启动；不影响 WinBox 面）；无 OLT 使 30 状态诚实空/0。
- 板卡终态 **RUNNING（Boot #65 FIT）**；未触发回滚；单飞锁已释放（FREE）；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot65-w12a.itb` sha256 `68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee` / **121794563 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` / 24,213 B（未改） |
| initrd | `abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8` / 104,680,448 B（关键成员 17/17 + 缺席项/符号链接核验；cpio 成员 1330） |
| 新增 JG | `roteros-a635423a1a8ed838.jg.gz` `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e` / 115,048 B；解压 `a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836` / 949,632 B |
| roteros.info | `6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09` / 116 B（`unique: "roteros-a635423a1a8ed838.jg"`, `size: 949632`） |
| provider | fix6 `4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`（Boot #64 fix3 `3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c`） |
| portinfo | `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（misc 与顶层一致；Boot #64 `ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f`） |
| QEMU 对照 initrd | `bf11750206886e7abbb3ce97dfc61abe8967d309fbb23258dfd23b099849961b`（与生产 initrd 逐成员对比仅 `misc/portinfo.ko` 一处差异） |
| bootargs | 960 B 文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121794563` → `bootm`；banner #149 |
| 身份 | 预检只读 relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀）；驱动断电前二次查询返回空（如实登记） |
| 断电 | `D0 01` hold 32 s（串口 0 B）→`D0 00`；PHY10 回读门；U-Boot `AN758X>` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder；预检 LOCK_FREE→held，结束释放、flock 探测 FREE |

- **Boot #64→#65 全树差证明**：逐成员树哈希对比（files 1092→1093）仅新增 `ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz`，替换 `roteros.info`、`roteros.jg.gz` symlink、`ros/lib/modules/6.18.60/misc/portinfo.ko`、`ros/nova/bin/pon-provider`；其余全部逐字节相同。cpio 成员 1329→1330（差 +1）。旧官方 JG `roteros-570de9d592d71b24.jg.gz` 仍在镜像/guest 内但未被 info/symlink 引用。
- **Hash-parity（QEMU 证据迁移）**：生产 initrd 与 QEMU 已验证 initrd `bf11750206886e7abbb3ce97dfc61abe8967d309fbb23258dfd23b099849961b` 全成员逐一对比，仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915` vs QEMU 通用 `6281e27c…`）不同；其余成员逐字节相同，含官方 net/parser/主 DB/loader/mproxy/libumsg/`/init`/provider fix6/omcimain/新增 JG。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 + guest 哈希 | **PASS**（write-sect PENDING） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard 1/1、串口 73893 B；主 DB/包/init/provider fix6/omcimain/launcher/trace/portinfo/net/parser/loader/mproxy/libumsg 全对；webfig 新三件套在、旧官方 JG 未引用、自制 JG 缺席 |
| b | webfig/WinBox 资产在线 | **PASS** | HTTP info/JG/直取新 unique 均 200 且逐字节一致；served JG 解压 a635423a…/949,632 B；symlink/unique/size 全一致；旧 JG 保留未引用 |
| c | provider fix6 在线 | **PASS（真值面）**；getall 形状 PENDING-USER | peer(108)=0x6c 注册；start/publish/45 s acquire/state；无 spin；/ram/pon.conf 被读取；无 OLT 诚实态；getall/getobj 转储待用户首次打开 WinBox |
| d | portinfo caps bit 0x20 | **PASS** | `get_drvinfo … flags=0x1 (sfp-rate masked)` ×3；bit 0x20=0；模块参数 flags=1/ifname=eth5；live 3aa35baa… |
| e | 官方面 | **PASS**；CLI 字面 PENDING | net/parser/主 DB/launcher/omcimain/trace 与 Boot #64 逐字节相同；QEMU CLI 证据哈希核验；print/set/monitor 未执行（无凭据） |
| f | SW-13 | **hash-parity + dbgsh 部分 PASS**；TAB/S1 与 parser 观察挂账 | QEMU 48 探针/TAB-15 引用核验；loader/net/mproxy/www 存活、0 Console crash、dmesg 0 crash；telnet Login: 与 user 按需启动；parser 未入 boot 波次（观察） |
| g | 台账 | 已写 | `XG040G-PON-WINBOXEX-001` PARTIAL；板账 Boot #65 |
| h | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康与 guest 哈希

- 串口：`Bytes transferred = 121794563`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 {}；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0；`Console has crashed` = 0。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 73893 B（<1 MB）。
- guest：主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、provider fix6 `4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`、net `fc7ab1e5…`、parser `7d5843e0…`；loader/mproxy/libumsg 不变；webfig `roteros.info`=`6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09`、新 JG=`48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`、`roteros.jg.gz`→新 unique；旧官方 JG=`95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` 在但未引用；自制 JG 缺席。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — webfig/WinBox 资产经 HTTP 在线

- `GET /webfig/roteros.info` → 200，116 B，sha `6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09`，内容 `unique: "roteros-a635423a1a8ed838.jg"`, `size: 949632`。
- `GET /webfig/roteros.jg.gz`（symlink）→ 200，115,048 B，sha `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`，Content-Type `application/x-gzip`。
- `GET /webfig/roteros-a635423a1a8ed838.jg.gz`（直取 unique）→ 200，同体 `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`。
- 解压 served body → sha `a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836` / 949,632 B。
- `GET /webfig/roteros-570de9d592d71b24.jg.gz` → 200，947,350 B，sha `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`（旧官方文件保留但 info/symlink 均不引用）。
- 结论：WinBox 4.5 启动时拉取的 JG 缓存键（unique/size）与实际服务体一致，SFP 去页与 9+30 字段的 JG 内容在板端在线。

### 3.3 行 c — provider fix6 真值与 mode sink

- 串口：`static(pon-provider)…peer(108)`（0x6c）启动；provider 日志 `start → looper constructed → hasHandler0=0x1 → handler added, running → publish … → AMap object publish sent → PON objects present after 45s (timer); state acquire`。
- state：`lifecycle=wait-optical-signal`、`optical=no`、`rx_power=-40.00`、`phy_ready=1`、`onu_state=O1`、`onu_id=1023`、`service_ready=no`、`data_path_configured=no`。
- 无 spin：6 s 采样 jiffies 增量 0、loadavg 0.00。
- `/ros/ram/pon.conf`（启动种子）：option device 'eth5'; option mode 'xgpon'; option serial_number '4C41420000000001'; option registration_id ''; option line 'line0'; option device 'omci0'; option omcc_version '0xb0'; option disable_enhanced_security '0'; option vendor_id ''; option equipment_id ''; option hardware_version ''; option software_version ''。
- debugfs `line`：`configured_mode=xgpon`、`active_mode=xgpon`、`lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`；`registration onu_state=O1`；`pcs/frontend/datapath` 可读。
- **getall/getobj fix6 形状**：板上无客户端请求 → provider 日志无 `handle cmd=`，`/ros/ram/pon-req.bin|pon-rep.bin` 未生成，记为 **PENDING-USER**。同哈希 fix6 二进制在 QEMU q3/q4 已产生形状：回复含 `0xfe0013=0`、顶层平铺 39 字段 + 官方 PON 字段、**无 0xfe0003 游标**；WinBox status 探针显示 Mode=xgspon / Our Status=waiting-for-link-up / Obj Count=1，PON Status 30 行可见（q4 OCR `s_740.png`/`s_810.png`）。用户首次打开 WinBox PON 页即触发板上转储，可用本报告的 `20_provider/fix6_shape_parse` 逻辑补验。

### 3.4 行 d — portinfo 能力位

- 串口/dmesg（3 条）：`portinfo: get_drvinfo #N dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1 (sfp-rate masked)`，即 `caps = flags & ~0x20` 生效，**bit 0x20 = 0**。
- 模块参数：`/sys/module/portinfo_eth5/parameters/flags = 1`、`ifname = eth5`；hook 日志 `hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554`。
- 语义：0x400（type-0 port-info）保持，PON 对象/官方 PON 标签不变；0x40f（sfprate）不再插入 → 官方 JG 的 SFP 标签门控为 false。真实 SFP 口若 caps 含 0x20 仍保留标签（能力语义未破坏；板上无第二块 SFP 口，待证）。

### 3.5 行 e/f — 官方基线与 SW-13

- surfaces：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher `bae20198…`、omcimain `e53e2624…`、trace `7a384562…` 与 Boot #64 逐字节相同；loader/mproxy/libumsg 不变。
- QEMU 证据引用逐哈希核验并复制到 `40_cli_parity/qemu_refs/`：official_cli_q3 `0864138b…`、q4_config_cli `ae80b24c…`、q3/q4 console、WinBox OCR `aafd28ff…`、截图 `s_740` `9c27f69a…`/`s_810` `c4edb549…`、SW-13 `sw13_q3_raw` `f4c528bd…`/baseline `b721b372…`。
- SW-13：QEMU 48 探针 token 与 Boot #63 基线逐项相同（24 bad command + 17 syntax + 1 no such item）；板上 loader/net/mproxy/www 存活、0 Console crash、dmesg 0 crash。
- **parser 启动波次观察（如实登记）**：本 boot 串口无 `static(parser)` 启动（Boot #63/#64 在 ~32 s 前启动 parser；QEMU q3/q4 亦启动），loader 启动波次被 32.48 s 终止阶段截断。无认证会话下 `/nova/bin/user` 按需启动（telnet 返回 `Login:` 提示，pidof user=1287），说明 console 前端可用；parser 预期在认证后的 console 命令路径按需启动。该现象不影响 WinBox 面（WinBox 数据路径为 mproxy/net/www/provider），但官方 CLI 需在凭据轮复核；若 CLI 异常，可按回滚路径回 Boot #64。

## 4. PENDING-CREDENTIALS / PENDING-USER（零凭据、零落盘、不猜）

1. `/interface ethernet pon config print / print detail / value-list`、`set numbers=0 <9 配置>`、回读与非法值拒绝。
2. 官方 `/interface ethernet pon print / detail / value-list / terse / set / monitor`。
3. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，读数需认证）。
4. SW-13 48 探针 / TAB-15 / S1 七菜单板上复跑（QEMU 已绿）。
5. WinBox 首次打开 pon1 PON 页触发 config-menu getall/getobj → `/ros/ram/pon-req.bin|pon-rep.bin` 生成，可补验 fix6 形状。
6. 官方 CLI 认证会话下复核 parser 按需启动（本 boot 观察项）。

## 5. 关键发现

1. **SFP 去页与 PON 对象可分离**：0x400 与 PON 对象同源，不能靠清 0/6/11 位实现；W12-A 用官方 `sfprate`(caps 0x20) 门控 + portinfo 显式 `& ~0x20`，板上 3 条 `sfp-rate masked` 日志证明能力广告正确，PON 对象/官方标签保持。
2. **W12-A 差异面精确**：Boot #64→#65 仅新增 1 个 JG、替换 info/symlink/portinfo/provider 四处；生产/QEMU 仅 portinfo 一处差异；26 模块、0 crash、RAM-only 全部保持。
3. **webfig 资产闭环**：新 JG 在板端镜像与 HTTP 服务体逐字节一致，unique/size/symlink 三者一致，WinBox 4.5 的缓存键可直接命中。
4. **fix6 真值面成立**：provider 以 0x6c 注册、45 s 接管真实 xpon 状态、无 spin；无 OLT 时诚实 wait-optical-signal/O1/全 0，不伪造 online。
5. **启动波次观察**：fix6/W12-A 镜像的 loader 启动波次在本 boot 被 32.48 s 终止阶段截断，parser/fileman/ppp/user 未预启动；user 已证按需启动、登录提示正常；parser 预期认证后按需启动。此观察不改变 WinBox 面判定，但列入凭据轮复核清单。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #65 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（holder pid 820737 kill 后 flock 探测 FREE）；串口 `serial/b65-boot65.log` **73893 B** sha256 `138ea619c41b0b72c6fe8df86167099b9be81974faf6f4f2353b0342066804fc`；marker `fcdc7ddf2796b333631bc51a61003653a4fa6e0708b46e1fdb644c7f0b9f883e`。
- 回滚路径（未触发）：Boot #64 FIT `xg-md-boot64-w11a-w10d.itb` sha256 `e57a8f0f…`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/成员/Boot #64→#65 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`30_webfig/`（HTTP 体与 manifest）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`（含 telnet 探针）、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b65.json`、`row_b65.json`、`ledger_section_b65.md`、`SHA256SUMS`。
- 依据：W12-A `$S/pon_campaign/winbox_extras_20261208.md`（sha `0e10bbea42d0c17106fc3a8d5876876889ae31ef8dcf75ae014758cad8629661`）。

（完）
