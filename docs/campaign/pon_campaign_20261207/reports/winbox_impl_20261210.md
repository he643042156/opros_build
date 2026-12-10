# W16-B — WinBox AIROHA-POND 可编辑页（方案 A）+ PON 四级 CLI 实现报告

- 日期：2026-12-10（CST）
- 角色：IMPLEMENTATION 子 agent（W16-B；QEMU 全矩阵 + RAM-only 上板；未改官方二进制；未 push）
- 基线：设备 RUNNING Boot #70（FIT `c5e0f463…`；kernel #149 `5402b2ba…`；provider fix11 `864b45f4…`）
- 交付根：`$S/pon_campaign/winbox_impl_20261210.md`，
  `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`；
  工作目录 `$W = $S/pon_campaign/winbox_impl_20261210_work/`
- 权威输入：设计 `editable_tabs_cli_design_20261210.md`（`db2b6f25…`）、
  trace 机制 `trace_so_mechanism_20261210.md`（`e71b0e05…`）、
  net hook `net_set_hook_20261210.md`（`7fbbf753…`，本波不重开）、
  W12-A `winbox_extras_20261208.md`、W15-A `winbox_item_20261209.md`、
  fix12 源 `provider_fix12.c`（`a33a2c0f…`）
- 用户裁定（逐条落实）：① pon1 对话框回官方字节奇偶（删除 W12-A 两处插入）；
  ② AIROHA-POND item 页内四标签（Mode/OMCI/OAM/PON Status），DES 真复选框，
  Mode 6 非空值+空值；③ CLI 四级 `pon {mode|omci|oam|status}`，`pon config` 整体删除；
  ④ trace.so 同族扩展（HDinf 1→4，PRinf[126] 不变，S-1 增补）；⑤ provider fix13 =
  fix12 + bool 槽支持 + 四菜单同源服务。

---

## 0. 判定摘要

1. **JG v16 已构建并上板**：官方 JG（`3adc422f…`，947,187 B）+ 单条 AIROHA-POND item 页
   = `3e6f6c9a…`（950,093 B，gz `cb30268b…` 115,198 B，info `4378f090…`）。
   反插入逐字节还原官方（`3adc422f…`）；对话区 [213900,243400) 官方字节 sha
   `4a741d39…`。v16 与 vRC1 逐字节相同（设计波 QEMU 全链路已证）。
2. **pon1 对话框回官方奇偶**：W12-A 的 9 行配置块与 PON Status 子标签、SFP 门控
   `on:'sfprate'` 修改全部随官方基线消失；官方 PON 行 11 项 + SFP 标签恢复官方语义
   （QEMU/板上 WinBox OCR 实测）。
3. **四标签页可编辑且 Apply 下发**：WinBox 4.5（QEMU，自有实例）实测
   Mode/OMCI/PON Status 与 OAM 门控、OAM 五字段、OMCI 三字段全部 Apply →
   provider(0x6c) → `/ram/pon.conf` → CLI 读回；DES 复选框布尔槽 `02 18 00 01`
   双向落盘（fix13 唯一增量）三次循环（1→0→1）证据在案。
4. **CLI 四级**：`/interface ethernet pon {mode|omci|oam|status}` 四菜单记录已入
   `1342177280.mem`（`c2bbbbc1…`，137,924 B）；print/detail/value-list/terse、
   set、get(官方克隆语义)、export(官方克隆语义) 均存在；status 只读（无 set 动作，
   `bad command name set`）；`pon config` 整体删除（`bad command name config`）。
5. **trace.so 扩展**：HDinf 路径项 1→4（槽 70 + 279 + 280 + 282），id
   `0x6d010000`；PRinf[126] 不变；QEMU A/B 证明 CLI 派发由 `.mem` marker
   `0xffff006c` 决定、不依赖 HDinf 路径项/id（0hd/1hd/oldid 均可用）；按用户裁定
   保留四条路径（官方编码/同族绑定）。QEMU 与真机 `/proc/<loader>/mem` 四次 dump
   均见四条 path 条目。
6. **provider fix13**：源 `provider_fix13.c`（`e884a21b…`），二进制 `0442f064…`
   （57,664 B）。GET 侧 `MsgInsertBool(0x1802)`；SET 侧接受 4 字节 bool 槽
   （`message::has/get<bool_id>` + `flat_find_bool`）；四菜单共用 program 0x6c /
   handler 0 / object 0（0x40000108），逻辑与菜单名无关。
7. **镜像**：FIT #71 `xg-md-boot71-w16b.itb` sha `df686285…`（122,169,003 B）；
   initrd `4c003823…`（105,054,892 B）；成员级 diff = **4 组制品 / 6 个 cpio 条目**
   （包、trace、provider、JG 三件套）；kernel/DTB 与 #70 逐字节相同。
8. **Boot #71 → FAIL（仅陈旧健康门）**：唯一失败项为 xg_boot.sh 的 fix11 启动 AMap
   标记 `publish: explicit id inserted`（W15-B 已证 fix12/fix13 不再发 AMap）。
   全部真实健康门均通过（26 模块、0 crash、hasHandler0=1、PON 标记各 1、TFTP 字节一致）。
   已对 `xg_boot.sh` 做**最小健康门补丁**（记录 sha/备份/patch，安全门零改），同一 FIT
   重启 **Boot #72 → PASS**；Boot #71 FAIL 行如实保留在板账。
9. **诚实挂账**：板上官方 CLI 字面行 / write-sect = PENDING-CREDENTIALS（无 ROS_*）；
   WinBox 4.5 真机视觉 = PENDING-USER；无 OLT 状态诚实空/0；`get`/`export` 为官方
   克隆（值名表沿用 clone 的官方 PON 表，层级字段读取用 print detail/value-list/terse）。

---

## 1. 决策谱系（为什么是方案 A + 四标签页）

| # | 事件 | 结论/依据 |
|---|---|---|
| 1 | W15-A 尝试把可编辑行放进 pon1 对话框的同级标签（vRC2c） | QEMU 实测：标签与行渲染，但 Apply 不入 provider（原生行绑定对话框菜单域 net 0x14）；**同级+可编辑+无浮窗三者不可兼得**（设计 §0/§4.3） |
| 2 | 设计波给出三选一：A 可编辑组级 item 页 / B 同级只读 / C 改官方 net | C 是红线；用户 2026-12-10 裁定 A（vRC1 端到端 QEMU 通过） |
| 3 | net set hook 负结果 | `net_set_hook_20261210.md` 确认不改 net；四菜单绑定自有 program 0x6c |
| 4 | trace.so 裁定 | 用户 2026-12-10：同族扩展 ALLOWED，HDinf 1→4，PRinf 不变，单一 preload，S-1 增补 |
| 5 | 本波实现形式 | item 页 `path:[108,0]`（program 0x6c/object 0），页内四 tab；OMCI/OAM 用 cond 门控；PON Status 用 status 元素（官方 item 页先例 26 例） |

用户可见效果：Interfaces → AIROHA-POND 浮动页（Configuration 栏），
页内标签条 `Mode | OMCI/OAM（门控） | PON Status`；官方 pon1 对话框保持原样。

---

## 2. 构建（逐文件）

### 2.1 JG v16（WebFig 三件套）

构建器：`$W/jg/build_jg_v16.py`（`sha256` 见 SHA256SUMS）。

- 基线：官方 `official_roteros.jg` `3adc422f3f9684cbfb4d408b3c2d98bbd19f3a3274fa49c8ad2db8fa41271109`（947,187 B）。
- 插入点：官方解压偏移 213,042（Detect Internet item 之后）；插入体 2,905 B（vRC1 同体）。
- 结果：
  - JG `roteros-3e6f6c9a5e5e04c1.jg` `3e6f6c9a5e5e04c1284290e8a8e25ca6a97bc9500f1d210bf67bee0ac04486d6`（950,093 B）
  - gz `cb30268bcb64689c61ad0cccbf02043a45c537fbc8690c8f0323352be9e5f9a4`（115,198 B，mtime=0/level 9）
  - `roteros.info` `4378f090860236a7270819716865a8a3c6a48865931bfc8ef24117c87799fcae`（116 B，unique `roteros-3e6f6c9a5e5e04c1.jg`，size 950093，crc 2208956530）
- **官方对话奇偶证明**：
  - 反插入：`out[de:de+1+2905]` 删除后逐字节等于官方（sha `3adc422f…`），脚本内断言；
  - 对话区 [213900,243400) 官方字节 sha `4a741d39…`，v16 同区按插入点映射逐字节相同；
  - 与 vRC1 逐字节相同（`3e6f6c9a…`）——设计波 QEMU 全链路证据可直接沿用。
- 页内容（构建期字节）：Mode tab + `mode` enm `u1800`（`['','gpon','xgpon','xgspon','epon-1g','epon-10g-1g','epon-10g-10g']`，7 值）；cond 门控
  `omcifam value:[0,1,2,3]` / `oamfam value:[4,5,6]`；OMCI tab：Operator ID `s1f9` max4、
  Disable Enhanced Security `b1802`（真 bool 复选框）、Alloc ID Timeout `u1803` 0..86400；
  OAM tab：`u1801` ieee/ctc、`s201`/`s205`/`s206`、`u1804` 1..64；PON Status tab：
  `{type:'status',path:[108,0],cmd:16646148}` + 30 行 `s220–s23d` 只读。
- 板上服务：HTTP 200；`/webfig/roteros.info` = `4378f090…`，`/webfig/roteros.jg.gz` 与
  直取 unique 文件均 = `cb30268b…`；解压 = `3e6f6c9a…`/950,093 B；结构计数：
  `AIROHA-POND`=1、`Disable Enhanced Security`=1、`PON Status`=1、7 值 map=1、
  `PON Config`=0。

### 2.2 自有数据包 `1342177280.mem`（四菜单，config 删除）

构建器：`$W/pkg/build_four_menus.py`；校验器：`verify_four_menus.py`。

- 基线：`evidence_boot61/1342177280.mem`（`82453a9a…`，与 W11-A 同一 clone 链模板；
  链 root→interface→ethernet→pon 逐字节保留）。
- 结果：`1342177280-fourmenus.mem` `c2bbbbc142c857e747d35ac4761d76030b693619fcaaed80a82567add1d98e0e`
  （137,924 B；payload 137,900 + M3 24 B trailer；base 0x50000000）。
- 结构（verify_four_menus.py 机检）：
  - `pon` 子向量 1→4 槽（新向量 VA 0x50021a9c；旧 1 槽向量保留为死数据）；
  - 四菜单记录：`mode`/`omci`/`oam`/`status`，class 0x45810cec（netwatch 克隆），
    parent=pon，marker `0xffff006c`；
  - schema 字段：mode [0x1f0]；omci [0x1f9,0x1fb,0x1fc]；oam [0x1fd,0x201,0x205,0x206,0x207]；
    status 0x220–0x23d（30 项）；
  - 动作：mode/omci/oam = print(自定义 brief)+get+export+set（set 参数=numbers+本层
    descriptor）；status = print+get+export（无 set）；
  - `config` 记录不存在（机检断言）；与 probe15（`fb97c4fb…`）共享前缀 [0,0x20384)
    仅 pon 子向量接线 5 字节与基线既有的旧槽首项差异（S-8 逐记录 diff 见
    `verify.json`）。
- 回滚原件：Boot #70 包 `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`。

### 2.3 trace.so（HDinf 1→4）

源：`$W/trace/trace_fix13.c`；四变体：
`trace-4hd.so`（生产）`ba405fa7…` 6,256 B；`trace-0hd.so` `43dc5754…`；
`trace-1hd.so` `128bfd6a…`；`trace-4hd-oldid.so` `92ccdf8f…`（id 0x6d00）。
构建：`arm-linux-gnueabihf-gcc -marm -O2 -fPIC -shared -nostdlib -fno-stack-protector`，
无 NEEDED（与官方 load 方式一致）。

- PRinf[126] 不变：`pon-provider` len 12 pid 0x6c + net/mproxy feature 复制。
- HDinf 槽选择（全表 dump `evidence/trace/hdinf_full_table.txt`，298 项）：
  槽 70 `gasprofile`、279 `wlccfgrule`、280 `wlccfg`、282 `wlcdpathcfg`
  （均 path=NULL、名字不在 PRinf，属本板不存在的 wireless/caps-man program 死条目）；
  新路径 `/interface/ethernet/pon/{mode,oam,omci,status}`；id `0x6d010000`
  （编码 `((program+1)<<8|(object+1))<<16`，object 0）。
- 真机与 QEMU live dump（`/proc/<loader>/mem`）均读出四条完整条目
  （name/路径/长度/id），见 §6。

### 2.4 provider fix13

源 `$W/provider/provider_fix13.c`（`e884a21b…`），start.S 沿用 `1ebcc3a8…`，
二进制 `$W/provider/pon-provider-fix13` `0442f064…`（57,664 B，ARM32 EABI5，
NEEDED libumsg/libuc++/libc，INTERP /lib/libc.so）。构建配方与 fix11/fix12 相同
（`-nostdlib -Wl,--dynamic-linker=/lib/libc.so -Wl,-e,_start -L<rootfs>/lib -lumsg -luc++ -lc`）。

fix13 增量（cumulative on fix12）：

1. **GET 侧**：alias `0x1802`（Disable Enhanced Security）由 `MsgInsertU32` 改为
   `message::insert<bool_id>`（`MsgInsertBool`），回复中为真 bool 槽；
2. **SET 侧**：优先 `message::has<bool_id>/get<bool_id>`（0xfe000e item 页消息），
   否则 `flat_find_bool` 识别 4 字节槽 `[id u24][0|1]`，最后兼容旧 enum 槽；
   fix12 的 `flat_find_small` 只认 0x09/0x25，故复选框写入此前不落盘；
3. **四菜单 handler 结构**：program 0x6c / handler 0 / object 0（0x40000108）不变；
   0xfe0003（CLI set，带 object id）/0xfe0004（CLI getall）/0xfe000d/0xfe000e
   （item 页 GET/SET）与 fix12 一致，逻辑与菜单名无关；四层字段由 parser 按各自
   schema 过滤，provider 统一按 field id 应用，写入同一 `/ram/pon.conf` 对象。
- 证据：QEMU `/ros/ram/pon-set.bin` 原始 SET 偏移 0x48 = `02 18 00 01`（bool 槽），
  provider 日志 `bool slot value=0x1` / `bool flat slot value=…`；`pon-rep.bin`
  偏移 0x26 = `02 18 00 01`（GET bool），0x56 = `08 01 00 40`（0xfe0001=0x40000108）。

---

## 3. 三个 trace.so A/B 答案（QEMU，自有实例，S-10）

方法：同一 FIT70 基底 initrd，仅换 trace 变体；启动后 SSH 执行同一组四菜单
print/set 命令，并用 `/proc/<loader>/mem` 读 live 表。证据：
`evidence/trace/ab_0hd.txt`、`ab_1hd.txt`、`ab_oldid.txt`、`live_table_4hd.txt`。

| # | 问题 | 实验 | 答案 |
|---|---|---|---|
| ① | 每条菜单是否必须有自己的 HDinf 路径项？ | 负控 0hd（仅 PRinf）与 1hd（仅槽 70→mode）：四菜单 print/set/status 全部可用；0hd 的槽 70/279/280/282 保持原 `gasprofile/wlccfgrule/wlccfg/wlcdpathcfg`（path=NULL） | **不需要**。CLI 派发由 `.mem` 菜单 marker `0xffff006c` 决定，HDinf 路径项对四级 CLI 路由非必需；按用户裁定仍保留四条（同族扩展、与官方编码一致，且对其它消费者/未来兼容有益） |
| ② | 四条路径的 id 第二分量？ | 4hd（`0x6d010000`）vs 4hd-oldid（`0x6d00`，pre-W13-A 值）：两者四菜单 CLI 行为完全相同 | CLI 派发对 id 不敏感；生产采用 `((0x6c+1)<<8|(0+1))<<16 = 0x6d010000`（官方编码；官方表样例 netwatch2 `id_hi=0x34020000`；W13-A probe 读回 “already 6d010000”）。设计文档旧的 `{0,0x6d00}` 确认是 W13-A 前错误值 |
| ③ | 3 个死槽选谁？ | libumsg 全 HDinf 表 dump（298 项）；选 path=NULL 且名字不在 PRinf 的 wireless/caps-man 死条目：279/280/282（+ 复用 70） | 选定 **70/279/280/282**；0hd/1hd/4hd live dump 显示未选中槽保持原值、选中槽四条完整生效，无副作用 |

生产 trace.so 的 live 表（QEMU 与真机一致）：

```
PRinf[126] name='pon-provider' len=12 pid=0x6c
HDinf[ 70] name='pon-provider' path='/interface/ethernet/pon/mode'   len=28 id_hi=0x6d010000
HDinf[279] name='pon-provider' path='/interface/ethernet/pon/oam'    len=27 id_hi=0x6d010000
HDinf[280] name='pon-provider' path='/interface/ethernet/pon/omci'   len=28 id_hi=0x6d010000
HDinf[282] name='pon-provider' path='/interface/ethernet/pon/status' len=30 id_hi=0x6d010000
```

S-1 增补：`winbox_impl_20261210_exemptions.yaml`（RUNTIME-PATCH-SCOPE-20261207-SUPP-W16B）。

---

## 4. QEMU 全矩阵（S-5；自有实例）

实例：kernel #149 `Image.gz 5402b2ba…`、DTB `virt-qemu-2g2c.dtb 7c1859f6…`、
initrd `initrd-boot70-w16b.cpio`（FIT70 ramdisk 基底 + QEMU portinfo + v16 + 四菜单包 +
trace-4hd + fix13）、端口 SSH 36984/dbgsh 36992/telnet 36983/http 36980/winbox 36981、
socket `/tmp/w16b/*`；WinBox 4.5 经 Windows 本地隧道 18997。

| ID | 用例 | 结果 | 证据 |
|---|---|---|---|
| Q1 | 页渲染四标签 | **PASS**：`Mode OMCI PON Status`（OMCI 家族）；`Mode OAM PON Status`（OAM 家族） | OCR `p1_page`/`g_oam_after`/`g_omci_after`；截图 shots/ |
| Q2 | DES 复选框 bool 槽往返 | **PASS**：勾选→Apply→CLI `disable-enhanced-security="1"`；取消→0；再勾选→1；`pon-set.bin 02 18 00 01`；日志 `bool slot value=0x1/0x0/0x1` | `evidence/winbox/w16b/json/*`、`evidence/cli/qemu_pon-set.hexdump.txt` |
| Q3 | Mode 门控 | **PASS**：空/xgspon→OMCI；epon-10g-10g→OAM；下拉含 7 项（空+6 非空） | OCR gating steps |
| Q4 | 9 字段编辑+Apply 回读 | **PASS**：OAM 5 字段（ieee/MODL/FW1/0011223344556677/8）与 OMCI 3 字段（AB/1/60）均落 `/ram/pon.conf` 且 CLI 读回；非法值 `failure: invalid value` 且不落盘 | `evidence/cli/qemu_cli_matrix.txt`、`evidence/winbox/w16b/json/w16b_omci.json` |
| Q5 | PON Status 30 行 | **PASS**：OCR 首屏 21 行 + value-list/terse 全 30 行；计数 0、无 OLT 诚实空 | `shots/st_status.png`、CLI transcript |
| Q6 | 官方 pon1 对话框奇偶 | **PASS**：标签条 `General SFP PON Ethernet …`（SFP 回归官方 `on:'sfp'`）；PON 行仅官方 11 项（Status/OLT Max MTU/PLOAM/LOID/…/OMCC），无 9 配置行、无 PON Status 子标签 | `shots/pon_tab.png`、JG 反插入证明 |
| Q7 | CLI 四级 print/set/get/export；status 无 set；config 删除 | **PASS**（print/set/status 负控/config 负控）：`Columns: MODE` + 值；detail/value-list/terse 正常；status set → `bad command name set`；config → `bad command name config`；get/export 为官方克隆命令（见 §7 挂账） | `evidence/cli/qemu_cli_matrix.txt` |
| Q8 | CLI↔WinBox 双向同步 | **PASS**：CLI set mode=xgspon 后页回显；WinBox Apply 后 CLI 读回 | transcripts + OCR |
| Q9 | 官方 CLI 零回归 | **PASS**：`pon print/detail/value-list/terse` 与 W10-C 基线同形；`set 0 vendor-id=TOOLONG` 官方错误原文 | transcript |
| Q10 | SW-13/TAB | 未在本实例重跑（W10-C/W12-A 基线在案；菜单集合由 .mem 机检）；板上 PENDING-CREDENTIALS | — |
| Q11 | 官方资产零改 | **PASS**：guest 内 net/loader/mproxy/parser/libumsg/主 DB//nova/bin/bridge2 全官方哈希 | §6 |
| Q12 | 无崩溃 | **PASS**：dmesg 0 crash；provider 常驻无 spin | health |

附加 A/B：trace 三问（§3）；lifecycle：Apply 后重开页面值保持（operator-id AB/60，
DES 勾选态由 CLI 复核），再 Apply 稳定（`evidence/winbox/w16b/json/w16b_lifecycle.json`）。

---

## 5. 镜像与 Boot

### 5.1 FIT #71 / initrd（成员级）

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot71-w16b.itb` sha256 `df6862854e2354f2f08efdf01abbfe9d0ab2027319743e274bd63ae6d52a4082` / 122,169,003 B（TFTP 字节一致） |
| kernel | #149 `5402b2ba…` / 17,088,104 B（逐字节同 #70） |
| DTB | `cd34284b…` / 24,213 B（逐字节同 #70） |
| initrd | `initrd-boot71-w16b.cpio` `4c003823…` / 105,054,892 B；成员 1332→1333（+1） |
| 成员 diff | **4 组制品**：①包 `fb97c4fb…`→`c2bbbbc1…`（135,027→137,924 B）；②trace `fbd6e72b…`→`ba405fa7…`（6,084→6,256 B）；③provider `864b45f4…`→`0442f064…`（47,724→57,664 B）；④JG 三件套（info `91dd088c…`→`4378f090…`；symlink→`roteros-3e6f6c9a5e5e04c1.jg.gz`；新增 gz `cb30268b…` 115,198 B）。cpio 层计 **6 个条目变化**（3 个内容替换 + info + symlink + 1 个新增文件），其余逐字节保留（`inv_diff.json`） |
| 布局 | fit_end 0x8e4826ab（距 FDT 余 24,631,637 B）；ramdisk_end 0x964302ac（距 0xA0000000 余 163,380,564 B） |
| 登记 | `/srv/tftp/xg-md/`；`bin/fit_sha256.txt` 追加（脚本校验通过） |

### 5.2 Boot #71（FAIL；仅陈旧健康门）

- 通过：单飞锁、relay C0 01（`c1000000000100000000000000` 13 B）、D0 01 断电 32 s（串口 0 B）、
  PHY10 回读、瞬态 setenv（959 B 行 `d6a2c608…`，不 saveenv）、TFTP `tftp_bytes=122169003`、
  banner #149、串口 crash=0、PON 标记各 1、guest 26 模块、dmesg 0 crash、
  provider `hasHandler0=0x1`。
- 唯一失败项：`provider 日志缺 'publish: explicit id inserted' (fix11)`。
  该标记是 fix11 的启动 AMap 发布日志；W15-B 已证 mproxy 拒绝远程 cmdAddObj，
  fix12/fix13 按用户裁定改走 item page，板级路径刻意不发 AMap 流量。
- 处置：对 `xg_boot.sh` 做**最小健康门补丁**（before `dc3190d3…` → after `614f8e7c…`；
  备份 `xg_boot.sh.bak_w16b_pre_fix13_health`；patch 文件在 `fit71/`；
  锁/继电器/断电/setenv/FIT sha/写盘纪律零改动）；仅当 prov_id<1 且 provider sha
  非 fix12/fix13 时才判失败，hasHandler0 仍为独立强制门；账本 guest 行追加 provider_sha。
  登记：`winbox_impl_20261210_exemptions.yaml`（XG-BOOT-HEALTH-GATE-FIX13-20261210）。
- Boot #71 FAIL 行如实保留在板账（第 1512 行起），串口
  `boot71_20261210_154917.log` 77,028 B sha `38abe912…`。

### 5.3 Boot #72（同 FIT，补丁后）

- 结果：**PASS**（`xg_boot.sh` 退出码 0；板账自动追加 Boot #72）。
- 镜像：同一 FIT `xg-md-boot71-w16b.itb` `df686285…` / 122,169,003 B；`tftp_bytes=122169003`。
- 协议与安全：单飞锁全程持有；relay C0 01 13 B；D0 01 断电 32 s（串口 0 B）→ D0 00；
  U-Boot `AN758X>`；PHY10 回读门；瞬态 959 B bootargs（`d6a2c608…`，未 saveenv）；
  串口 capture 240 s。
- 行 a 健康：banner #149、Starting kernel；串口 crash **0**；
  provider/bound/pond/OMCI/static(pon-provider) 标记各 **1**；ping 3/3、TCP 8291 OPEN。
- guest 只读：modules=**26**；dmesg_crash=**0**；`hasHandler0=1`；
  `provider_sha=0442f064…`（fix13）；kernel #149。
- 串口：`boot72_20261210_155557.log` 77,038 B sha `cc8965cf…`；marker `d083ec4b…`。
- 板账 after sha `31c4fa12…`；板卡 **RUNNING**（未回滚）。
- 说明：FIT 编号 #71、Boot #71 FAIL（仅陈旧健康门）与 Boot #72 PASS（同 FIT）均如实
  保留在板账；Boot #72 的健康门补丁登记见 exemptions YAML。

---

## 6. 板级 machine 证据（Boot #72 运行态，dbgsh/HTTP 只读）

- 内核/模块：`Linux version 6.18.60 … #149`；`/proc/modules` = **26**；dmesg crash = **0**。
- 官方资产零改（guest sha256）：
  - net `fc7ab1e5…`、loader `50089c18…`、mproxy `e4cf19cd…`、parser `7d5843e0…`、
    libumsg `e8182610…`、主 DB `77810ccc…`、`/nova/bin/bridge2` `38870f2c…`。
- 我方成员在线：trace `ba405fa7…`、provider `0442f064…`、包 `c2bbbbc1…`、
  webfig info `4378f090…`、gz `cb30268b…`、symlink → `roteros-3e6f6c9a5e5e04c1.jg.gz`。
- provider：`hasHandler0=0x1`，进程常驻；串口 `static(pon-provider)… peer(108,…)`。
- trace live 表：§3 末表（真机 loader pid 966 / libumsg base 0xf7cfe000）。
- HTTP：三件套全 200；解压 JG `3e6f6c9a…`；结构检查同 §2.1。
- write-sect / 官方 CLI 字面 / WinBox 视觉：PENDING（见 §7）。

---

## 7. 诚实挂账

| 项 | 状态 | 说明 |
|---|---|---|
| 官方 CLI 字面行（`/interface ethernet pon … print/set/monitor`、四级 print/set/get/export、`config` 负控、write-sect） | **PENDING-CREDENTIALS** | 板上无 ROS_* 凭据（R-05/PON R10）；不猜、不暴破。QEMU 全矩阵转录在案 |
| WinBox 4.5 真机视觉（四标签、门控、Apply、复选框、官方 pon1 对话框） | **PENDING-USER** | 需用户实点；QEMU 截图/OCR 在案；板上 `/ros/ram/pon-set.bin` 将在用户首次 Apply 后出现 |
| `get` / `export` 层级值 | **PARTIAL（官方克隆语义）** | 两命令为官方 PON 克隆：`get 0 value-name=<name>` 的值名表沿用克隆的官方 PON 表（层级字段名如 `mode` 返回官方 `input does not match any value of value-name`）；`export` 输出标准导出头。层级字段读取以 `print detail/value-list/terse` 为准（schema 驱动，已证）。若要 get/export 按层值名工作，需另立 REA 任务解析 action 的 +0x34 名称表（设计 §6.3/Q7 未要求） |
| gpon Apply | **按用户裁定保留** | Mode 下拉含 gpon；provider 校验拒绝（驱动 mac_supported=false），返回官方风格 `failure: invalid value`，不静默、不落盘（符合“6 个非空值全保留”） |
| 无 OLT | **诚实空/0** | 30 状态字段空/计数 0；不伪造 online |
| Boot #71 FAIL | **如实保留** | 仅陈旧 fix11 AMap 标记门；真实健康门全过；Boot #72 补丁后 PASS |
| SW-13/TAB 板上字面 | PENDING-CREDENTIALS | QEMU 未重跑（基线在案）；菜单集合已由 .mem 机检 |

---

## 8. 文件与哈希

见同目录 `SHA256SUMS.winbox_impl_20261210`（覆盖报告、exemptions、`$W` 全部构建器/源码/
证据、board71 证据目录、FIT71 材料）。关键件速查：

| 件 | sha256 |
|---|---|
| v16 JG | `3e6f6c9a5e5e04c1284290e8a8e25ca6a97bc9500f1d210bf67bee0ac04486d6` |
| v16 gz / info | `cb30268bcb64689c61ad0cccbf02043a45c537fbc8690c8f0323352be9e5f9a4` / `4378f090860236a7270819716865a8a3c6a48865931bfc8ef24117c87799fcae` |
| 四菜单包 | `c2bbbbc142c857e747d35ac4761d76030b693619fcaaed80a82567add1d98e0e` |
| trace-4hd.so | `ba405fa79641687cd1ed69abe7906e681e15996538948ee114f78860464b721d` |
| provider fix13 源/件 | `e884a21b5a4655dd2e784a34e1f29ed1950cd9f50c8721c55ec021dac3cd1de1` / `0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004` |
| FIT #71 | `df6862854e2354f2f08efdf01abbfe9d0ab2027319743e274bd63ae6d52a4082` |
| initrd #71 | `4c0038239743830f5c31ca5167511465aa91810bfe7f095f8ce8b818afb81c0e` |

（完）
