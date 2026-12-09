# Boot #66 — W13-A WinBox 固定值下拉 + Apply 真实 SET 真机验证报告

- 日期：2026-12-08（CST）；执行：BOARD 单飞 agent；设备：XG-040G-MD（Airoha EN7581）。
- 依据：W13-A 报告 `$S/pon_campaign/winbox_apply_20261208.md`（sha256 `bd7d1a7c9ded9e841bd01a2a0cc723497dafdad65fcb48644c080dd57b7b8b6e`）；内核 #149（`5402b2ba…`，未改）；RAM-only（S-6），未 saveenv、无 flash/NAND 写。
- **判定：PARTIAL（0 FAIL）**。a/b/c/d/e/f 六行可测项全部 PASS；PENDING 仅剩官方 CLI/TAB/S1/write-sect 凭据项、WinBox 实点与首次 Apply 用户动作、无 OLT 诚实空/0。板卡 **RUNNING（Boot #66）**，单飞锁 **FREE**（结束时释放）。

## 1. 镜像、预检与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot66-w13a.itb` sha256 `f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d` / **121909675 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B（FIT 成员逐字节核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` / 24,213 B（逐字节核验） |
| initrd（生产） | `5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156` / 104795560 B / cpio `1331` 成员 |
| initrd（QEMU parity） | `b3fb11281c255f047f781f1bf48ef809bd6c1c144c9f7b62ba643c57c0b79445` / 104,794,800 B（仅 portinfo 通用版） |
| TFTP | `/srv/tftp/xg-md/`，`Bytes transferred = 121909675` |
| bootargs | 瞬态 960 B 文件 `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（未 saveenv） |

- 预检 **0 FAIL / 0 PENDING**：FIT 源/TFTP 同哈希、既有 FIT（boot65…phaseb-pon）全部保留且哈希不变、FIT 三成员 3/3、initrd 关键成员 18/18、JG 解压 `a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521`/950,472 B、生产/QEMU parity 仅 `misc/portinfo.ko` 一处差异。
- **Boot #65→#66 全树 delta 精确**：仅新增 `roteros-a9120fe72c49ccc5.jg.gz`（`ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`，115,241 B）；diff=`roteros.info`、`roteros.jg.gz`（symlink→a9120fe7）、`ros/nova/bin/pon-provider`（`4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`→`2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`）、`ros/trace.so`（`7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a`→`fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`）；无删除。`cpio -it` 成员 1330→1331（+1）；报告口径 1332 与实测 1331 差 1（计数口径，成员集合差已证明仅 +1，如实登记）。
- 单飞锁外部 flock holder `867790` 全程持有（预检 LOCK_FREE→held；结束 kill 后探测 FREE）；预检只读 relay `C0 01`→`c1000000000100000000000000`（13 B，`c1`）；**本 boot 驱动断电前二次 `C0 01` 同样 13 B `c1`**（Boot #65 为空，本次正常）；`D0 01` 断电 32 s（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only 900 s。

## 2. 验收行

| 行 | PASS | FAIL | PENDING | 判定 |
|---|---|---|---|---|
| a | 26 | 0 | 1 | PASS |
| b | 8 | 0 | 0 | PASS |
| c | 13 | 0 | 1 | PASS |
| d | 4 | 0 | 0 | PASS |
| e | 3 | 0 | 1 | PASS |
| f | 4 | 0 | 2 | PASS |

### 行 a — 启动健康（PASS；write-sect PENDING-CREDENTIALS）

- banner `#149`；26 模块（23 baseline + 3 PON，载序 frontend-core→en7572→xpon）；串口/dmesg **0 Oops/WARN/BUG**（串口 77555 B，<1 MB）；storm guard `PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1。
- guest 哈希：主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、`/init` `a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09`、provider fix9 `2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、trace `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`、portinfo `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（misc=顶层）、net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、loader/mproxy/libumsg 不变。
- webfig：`roteros.info` `a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a`（116 B，unique `roteros-a9120fe72c49ccc5.jg`，size 950472）、`roteros-a9120fe72c49ccc5.jg.gz` `ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`（115,241 B）、`roteros.jg.gz`→新 unique；W12-A JG `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e` 与官方旧 JG `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` 保留但未被引用；自制 JG 缺席。

### 行 b — WebFig/WinBox 资产在线（PASS）

- HTTP 200：`roteros.info` 116 B=`a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a`；`roteros.jg.gz` 115,241 B=`ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`；直取 `roteros-a9120fe72c49ccc5.jg.gz` 同体；served JG 解压 `a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521`/950,472 B。
- symlink/unique/size/served body 全一致；W12-A JG（115,048 B=`48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`）与旧官方 JG（947,350 B=`95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`）直取仍 200、未被引用。

### 行 c — provider fix9 LIVE（PASS；首次 Apply 产物 PENDING-USER）

- provider 件 `2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`（Boot #65 fix6 为 `4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148`），进程常驻；串口 `peer(108)` = program **0x6c**；日志 start/looper/`hasHandler0=0x1`/publish。
- **re-publish 路径实测触发**：日志出现 `republish on first getall`（首个 `0xfe0004` 时补发 AMap 注册）；此后官方 client 以 ~1 Hz getall 刷新，provider 6 s jiffies 增量 5、loadavg 0.00，**无 spin**。
- `/ros/ram/pon-req.bin|pon-rep.bin` 已生成：live 回复 7,738 B，含 `wait-optical-signal`/`xgpon`、0xfe0013（10 处）、顶层 0x1f0/0x1389，无 `stopped`、无 `0xfe0003` 游标。
- **观察（如实登记）**：acquire 在 **40 s 由首个 getall 触发（request）**，一次性状态快照为 `lifecycle=stopped/optical_signal=no`（早于 xpon line 状态跃迁）；live getall 回复与 debugfs 均为 `wait-optical-signal`、optical=0、service_ready=0、datapath=0、ONU O1，诚实无 OLT、不伪造 online。
- **`/ram/pon-set.bin` 尚未生成**：fix9 在首次真实 Apply 时落盘原始 SET（QEMU 743 B）。用户首次 Apply 后该文件出现，可用 dbgsh 复查；本行记为 PENDING-USER。

### 行 d — portinfo 能力位与 SFP 门控（PASS）

- 串口/dmesg 3 条 `portinfo: get_drvinfo … dev=eth5 … -> flags=0x1 (sfp-rate masked)`，**caps bit 0x20 已清**；模块参数 `flags=1`、`ifname=eth5`；live `misc/portinfo.ko`=`3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（与 Boot #65 相同）。
- served JG 的 SFP 标签门控：`{name:'SFP',type:'tab',on:'sfprate'}` 恰 1 处、`on:'sfp'` 0 处；全局 `on:'sfp'` 45 处均为其它接口 `hassfp` 条件（W12-A 公共前后缀逐字节不变，非 PON 页 SFP 标签）。

### 行 e — 官方面（PASS；CLI 字面 PENDING-CREDENTIALS）

- net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815` 与 Boot #65 逐字节相同；trace 为 W13-A 预期变更 `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`。
- 官方 CLI `/interface ethernet pon print/detail/value-list/terse/set/monitor`、`config print/detail/value-list/set/回读/非法值拒`、write-sect 0/0：**PENDING-CREDENTIALS**（无 `ROS_*`，不猜、不落盘）；QEMU W13-A `cli_final_qf`（`b04f13c0…`）与 `provider_final_qf`（`0aae52e8…`）按 hash-parity 适用。

### 行 f — SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING-CREDENTIALS）

- QEMU `qf66_matrix.json` `46365de3…`、`qf66_matrix_raw.txt` `5880b75e…`、`matrix.log` `6149247e…` 哈希核验；48 探针 token 序列与 W10-D/W12-A 基线逐项相同。
- 板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；本 boot 串口 `static(parser)` 已启动（Boot #65 的 parser 启动波次观察未复现）；TAB-15/S1 七菜单字面 PENDING-CREDENTIALS。

## 3. 用户可见验收（USER-VISIBLE）

**用户现在可以打开 WinBox → `pon1`（或 Interfaces → PON Config）→ PON 标签**：

- Mode / OAM Operator / Disable Enhanced Security 为下拉；选项集合与官方 JG values 一致（Mode 6 个非空项，空=默认态；OAM Operator=ieee/ctc；Disable=0/1）。
- 修改后点 **Apply** → 官方 SET（`0xfe0003`）经 fix9 到达 provider 并物化，可用官方 CLI `config print detail` 回读；**首次 Apply 后 `/ram/pon-set.bin` 将生成**（诊断用，743 B 量级）。
- 官方 PON 标签/PON Status 标签保持只读镜面；SFP 标签对 pon1 仍不出现。

## 4. 结论与遗留

- **达成**：W13-A 的三项核心（下拉、Apply 真实 SET、trace.so HDinf 修正）在真机栈上具备与 QEMU 同哈希的可执行证据；provider fix9 的 re-publish 在板上实际触发；无回归（0 FAIL）。
- **遗留**：①凭据项（CLI/TAB/S1/write-sect）PENDING-CREDENTIALS；②WinBox 实点与首次 Apply 由用户完成（`/ram/pon-set.bin` 为补验标志）；③无 OLT 环境，状态字段诚实空/0；④provider 日志因 1 Hz getall 以 ~1.8 MB/h 增长（诊断冗余，非 spin；如需长期运行可后续降噪）；⑤`cpio -it` 1331 与报告口径 1332 的计数差异已解释。
- **回滚**：Boot #65 FIT `xg-md-boot65-w12a.itb` sha256 `68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee`（保留于 TFTP）；本次未触发。

## 5. 证据

`$S/board66_winboxapply_20261208/`：`report.md`、`SHA256SUMS`、`result_b66.json`、`row_b66.json`、`ledger_section_b66.md`、`00_preflight/`、`10_health/`、`20_provider/`、`30_webfig/`、`40_cli_parity/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`；串口 `serial/b66-boot66.log`（77555 B，sha256 `da18eb0c876c05d0d3f144012bb5aa69420aaa78c3886370eca43812f3f9d1c5`）。

（完）
