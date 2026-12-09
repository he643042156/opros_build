# Boot #67 — W14-A PON 页条目类型修订 + 删除独立 PON Config 页 + provider fix11 生命周期修复 真机验证报告

- 日期：2026-12-08（CST）；执行：BOARD 单飞 agent；设备：XG-040G-MD（Airoha EN7581）。
- 依据：W14-A 报告 `$S/pon_campaign/winbox_pagefix_20261208.md`（sha256 `844cc29a56adc7dc591cf3da2d80956176d6164dc8c7f178b1ae8c140b79d472`）；内核 #149（`5402b2ba…`，未改）；RAM-only（S-6），未 saveenv、无 flash/NAND 写。
- **S-5 特批（用户逐字，2026-12-08）：“这次特批不用qemu验证 直接上设备验证”**；本波未启动/未复跑 QEMU，下列 B1–B7 用户可见行为为**板上首验**。
- **判定：PARTIAL（0 FAIL / 4 PENDING）**。a/b/c/d/e/f 六行可测项全部 PASS；PENDING 仅剩官方 CLI/TAB/S1/write-sect 凭据项、WinBox 实点 B1–B7 用户动作、无 OLT 诚实空/0、status 只读官方语义。板卡 **RUNNING（Boot #67）**，单飞锁 **FREE**（结束时释放）。

## 1. 镜像、预检与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot67-w14a.itb` sha256 `5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f` / **122025035 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B（FIT 成员逐字节核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` / 24,213 B（逐字节核验） |
| initrd（生产） | `f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08` / 104910920 B / cpio 条目 1332（含 TRAILER） |
| 基线 initrd（Boot #66） | `5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156` / 104,795,560 B / cpio 条目 1331 |
| TFTP | `/srv/tftp/xg-md/`，`Bytes transferred = 122025035` |
| bootargs | 瞬态 960 B 文件 `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、959 B 行 `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`（未 saveenv） |

- 预检**镜像门 0 FAIL**：FIT 源/TFTP 同哈希、既有 FIT（boot66…phaseb-pon）全部保留且哈希不变、FIT 三成员 3/3、initrd 关键成员 20/20、JG 解压 `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`/949,795 B、bootargs、relay 身份两次读取。预检唯一 FAIL 为 pre-state 检查 ['pre_boot66_pon_conf_seeded']：运行中 Boot #66 的 /ros/ram/pon.conf 已被用户 WinBox Apply 改写（双引号 UCI、pon-set.bin 943 B），非 Boot #67 镜像门；Boot #67 新 RAM 态已回到种子默认（行 c PASS）。
- **Boot #66→#67 全树 delta 精确**：仅新增 `roteros-6d27f169443a12d0.jg.gz`（`25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`，115,102 B）；diff=`roteros.info`、`roteros.jg.gz`（symlink→6d27f169）、`ros/nova/bin/pon-provider`（`2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`→`864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`）；无删除；cpio 条目 1331→1332（+1）。
- 单飞锁外部 flock holder `902437` 全程持有（预检 LOCK_FREE→held；结束 kill 后探测 FREE）；预检只读 relay `C0 01` 两次读取：read1 13 B `c1` 前缀；read2 13 B `c1000000000100000000000000`（如实登记）；`D0 01` 断电 32 s（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only 900 s。

## 2. 验收行

| 行 | PASS | FAIL | PENDING | 判定 |
|---|---|---|---|---|
| a | 26 | 0 | 1 | PARTIAL |
| b | 9 | 0 | 0 | PASS |
| c | 14 | 0 | 0 | PASS |
| d | 6 | 0 | 0 | PASS |
| e | 3 | 0 | 1 | PARTIAL |
| f | 4 | 0 | 2 | PARTIAL |

### 行 a — 启动健康（PASS；write-sect PENDING-CREDENTIALS）

- banner `#149`；26 模块（23 baseline + 3 PON，载序 frontend-core→en7572→xpon）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1，串口 77283 B（<1 MB）。
- guest 哈希：主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B）、`/init` `a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09`、provider fix11 `864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、trace `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`、portinfo `3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915`（misc=顶层）、net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、loader/mproxy/libumsg 不变。
- webfig：`roteros.info` `91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409`（116 B，unique `roteros-6d27f169443a12d0.jg`，size 949795）、`roteros-6d27f169443a12d0.jg.gz` `25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`（115,102 B）、`roteros.jg.gz`→新 unique；W13-A JG `ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`、W12-A JG `48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e` 与官方旧 JG `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` 保留但未被引用；自制 JG 缺席。

### 行 b — WebFig/WinBox 资产在线（PASS）

- HTTP 200：`roteros.info` 116 B=`91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409`；`roteros.jg.gz` 115,102 B=`25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`；直取 `roteros-6d27f169443a12d0.jg.gz` 同体；served JG 解压 `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`/949,795 B。
- symlink/unique/size/served body 全一致；W13-A JG（115,241 B=`ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`）、W12-A JG（115,048 B=`48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e`）与旧官方 JG（947,350 B=`95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f`）直取仍 200、未被引用。

### 行 c — provider fix11 LIVE（PASS）

- 串口 `static(pon-provider)…peer(108)` = program **0x6c**；provider 件 `864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`（Boot #66 fix9 为 `2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`），进程常驻。
- 日志 start/looper/`hasHandler0=0x1`/handler added；**启动 publish 与首个 getall 补发均记录 `publish: explicit id inserted` 与 `AMap object publish sent`（各≥2 次）**；`republish on first getall` 实际出现；官方 client ~1 Hz getall 刷新，6 s jiffies 增量 4、loadavg 0.00，**无 spin**。
- `/ros/ram/pon-rep.bin` live 回复：`0xfe0001` 标签 2 处且均邻接显式对象 id `0x40000108`（LE `08 01 00 40`，2 处）；`0xfe0019=1`；无 `0xfe0003` 游标；连续 3 次采样回复大小/对象 id/计数不变（[7901, 7901, 7901]），证明重复注册被官方 mproxy `AMap::cmdAddObj` 以 `0xfe0007` 拒绝且不产生新对象。
- 诚实状态：无 OLT `lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`、`onu_state=O1`，live 回复含 `wait-optical-signal`/`xgpon`，不伪造 online。

### 行 d — JG 页证明（PASS）

- served JG 解压 `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`/949,795 B；**`PON Config` 字面 0 次**（独立页定义删除）。
- 结构：top=127；`status[108,0]`=1；子项 40（3 enm + 36 string + 1 tab）；前 9 项类型精确——Mode `u1800`/enm/110/7 值含空、OAM Operator `u1801`/enm/80 ieee/ctc、Disable Enhanced Security `u1802`/enm/80 0/1、其余 6 项 string（宽度 110/80）；PON Status 30 行；SFP 标签 `on:'sfprate'` 恰 1、`on:'sfp'` 0。
- 与 W12-A 基线（`a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836`/949,632 B）公共前缀 223838 B、公共后缀 725297 B 逐字节相同，仅中间 9 字段块 497→660 B——官方行/PON Status/SFP 门控字节不变。
- `.mem` `config` 菜单 `1342177280.mem`=`fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`（135,027 B，包头 VA 基 `0x50000000`，`Pconfig` 与 9 字段名在）保留为数据后端；PON 页 status 绑定 `path:[108,0]` 与官方 CLI `/interface ethernet pon config` 继续可用。

### 行 e — 官方面（PASS；CLI 字面 PENDING-CREDENTIALS）

- net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`、parser `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd`、主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、launcher `bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53`、omcimain `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815` 与 Boot #66 逐字节相同；trace 为 W13-A 既有变更 `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`。
- 官方 CLI 字面行因无 `ROS_*` 未执行（W13-A QEMU `cli_final_qf` `b04f13c0…`、`provider_final_qf` `0aae52e8…` 已核验；W14-A 按 S-5 未跑 QEMU）。

### 行 f — SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING）

- W13-A QEMU `qf66_matrix.json` `46365de3…`、`qf66_matrix_raw.txt` `5880b75e…`、`matrix.log` `6149247e…` 核验；48 探针 token 序列与 W10-D/W12-A 基线逐项相同。
- 板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。

## 3. 台账与终态（行 g/h）

- `results.jsonl` 新增 `XG040G-PON-PAGEFIX-001` **PARTIAL**（batch `PON-PAGEFIX-B67`；append-only，1505→1505 行，sha `2bb591e2816979b360182e90e590763b6cd52d47457f65ecad1e87f953c20c20`→`2bb591e2816979b360182e90e590763b6cd52d47457f65ecad1e87f953c20c20`）。
- 板账 Boot #67 段 append-only 写入 `BOARD_BOOT_LEDGER.md`（前/后 sha 见 `logs/ledger_append.json`）。
- 终态：板卡 **RUNNING**（Boot #67 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档 `serial/b67-boot67.log`（77283 B sha256 `cd8ba23a8a3cd6dd3d25f48194a6fe599bf0bfe51d0386edfb85b2a33e799855`）。
- 回滚路径（未触发）：Boot #66 FIT `xg-md-boot66-w13a.itb` sha256 `f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d`（保留于 `/srv/tftp/xg-md/`）。

## 4. S-5 例外与约束登记

```yaml
id: WINBOX-PAGE-TYPE-PARITY-20261208
s5_exception:
  verbatim: "这次特批不用qemu验证 直接上设备验证"
  date: 2026-12-08
  scope: 本波全部用户可见行为（B1–B7）板上首验；未启动 QEMU
impact:
  - 官方主 DB/官方 ELF/内核/DTB 零修改；仅我方 JG/webfig overlay 与 provider（fix10 别名 + fix11 生命周期增量）。
  - 独立 PON Config 页删除；PON 页 9 行类型修订；PON Status 30 行与官方 PON 行不变。
  - status 只读：9 行选择不提交；WinBox 写路径不存在，写仍走官方 CLI。
rollback:
  - 整机：Boot #66 FIT f2b47fad。
  - provider：换回 fix9 2c84ce8f；JG：恢复 v13a ed8a5edc 或 W12-A 48475dab。
status: PARTIAL（0 FAIL；PENDING=凭据/用户实点/无 OLT/status 只读）
```

## 5. 证据索引与哈希

| 对象 | 路径/哈希 |
|---|---|
| 本报告 | `$S/board67_pagefix_20261208/report.md` |
| W14-A 依据 | `$S/pon_campaign/winbox_pagefix_20261208.md` `844cc29a56adc7dc591cf3da2d80956176d6164dc8c7f178b1ae8c140b79d472` |
| FIT | `$W/fit67/xg-md-boot67-w14a.itb` `5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f`（122025035 B） |
| JG 解压/gz/info | `6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b` / `25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16` / `91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409` |
| provider fix11 | `864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`（47,724 B） |
| initrd | `f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08`（104910920 B） |
| 串口 | `serial/b67-boot67.log` `cd8ba23a8a3cd6dd3d25f48194a6fe599bf0bfe51d0386edfb85b2a33e799855`（77283 B） |
| getall 回复 | `20_provider/pon-rep.bin`、`20_provider/getall_reply_samples.json` |
| JG 结构/字节证明 | `30_webfig/jg_structure_v14a.json`、`30_webfig/jg_bytediff_served_vs_w12a.json` |

## 6. 待证/遗留

1. WinBox 实点 B1–B7（无独立页、三下拉渲染、开关 ≥5 次计数稳定、官方 PON 行/Apply、页签集合、CLI 基线、48 探针）：PENDING-USER，需用户以 WinBox 4.5 实点。
2. 官方 CLI 字面/`config print` 对象计数/write-sect：PENDING-CREDENTIALS，补验路径 = 用户提供 ROS_* env（零落盘）。
3. status 只读为官方语义；若要求 WinBox Apply 生效，需另行批准 pon1 对话框内 item 元素页签（W14-A §4.4）。
4. 无 OLT：状态字段诚实空/0；OMCI/T-CONT/GEM 协议态无法自然产生。

（完）
