# W16-C — pon1 对话框打磨：PON Status 恢复 + SFP 去除 + Actions 可行性研究报告

- 日期：2026-12-10（CST）
- 角色：IMPLEMENTATION 子 agent（W16-C；JG-only 变更 + QEMU 全矩阵 + RAM-only Boot #73；未改官方二进制；未 push）
- 基线：设备 RUNNING Boot #72（FIT #71 `df686285…`；JG v16 `3e6f6c9a…` 950,093 B；provider fix13 `0442f064…`；四菜单包 `c2bbbbc1…`；trace.so(4hd) `ba405fa7…`；kernel #149 `5402b2ba…`）
- 交付根：`$S/dialog_polish_20261210.md`，
  `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign`；
  工作目录 `$W = $S/dialog_polish_20261210_work/`；板级证据 `$S/board73_dialogpolish_20261210/`
- 权威输入：用户 2026-12-10 三条 WinBox 实机观察指令（见 §1，明确 SUPERSEDE W16-B 的“pon1 对话框官方字节奇偶”目标）、
  W16-B 报告 `winbox_impl_20261210.md`（`8c0d0867…`）、设计 `editable_tabs_cli_design_20261210.md`（`db2b6f25…`）、
  W12-A 报告 `winbox_extras_20261208.md`（`0e10bbea…`，PON Status 原始构造 + SFP 去页先例）、
  REA 语料 `work/pseudocode_user/nova__bin__net/`（官方 net `fc7ab1e5…`）
- 范围：**仅 JG（WebFig 三件套）**；`.mem` 包、provider fix13、trace.so、kernel、DTB 全部零改动。

---

## 0. 判定摘要

1. **JG v17 已构建**：官方 JG（`3adc422f…`，947,187 B）→ v16（`3e6f6c9a…`，950,093 B，AIROHA-POND item 页不变）
   → v17（**`24a20104eea427ea35fbd827258f8fe16848eff9f8442194cbcd40721b212ec4`**，**952,019 B**；
   gz `cdb790d962a237da9960f5a728b42f9439144e117f87e21698caa3f52ae73e0e`，115,257 B；
   info `18f9ac9739be90dc485bb4267f03fae727329eb704e4944938946d52b993f29e`，116 B）。
   v17 = v16 + ① SFP 门控改绑官方 `sfprate` 字段 ② 恢复官方 `status` 元素承载的只读 PON Status 对话框标签页。
   **逆向证明**：撤销两处编辑后逐字节等于 v16（`inverse_edits_equal_v16=true`）；再撤销 v16 的 item 插入后逐字节等于官方
   （`inverse_item_removal_equals_official=true`）。AIROHA-POND 页字节零改动（四标签 Mode/OMCI/OAM/PON Status 不变）。
2. **SFP 去除（已诊断）**：官方 `{name:'SFP',type:'tab',on:'sfp'}` 消费的是 iface 字段 **0x400（`sfp`）**，
   语义为 **type-0 port-info 存在性**（net getall `FUN_0003f3e8` 插入 `0x400 = FUN_00047bbc(param_1+0x154)`），
   而 port-info 由厂商 caps 位 0/6/11 经 `FUN_00047c44` 创建——这正是 PON 对象创建的同源前提。pon1/eth5 `flags=0x1`
   （caps bit0）→ 0x400=1 → SFP 标签显示。W12-A 的 `caps = flags & ~0x20` 只影响 caps bit 0x20 派生的
   **`0x40f`（`sfprate`）**（只有 port-info 存在且 caps&0x20 时才插入 0x402/0x40f），不影响 0x400。
   据此沿用 W12-A 官方机制先例：把 SFP 标签门控 `on:'sfp'` 改绑官方已有字段 `on:'sfprate'`（唯一 1 处），
   portinfo caps-0x20 屏蔽自 #65 起未变（板级日志 `flags=0x1 (sfp-rate masked)`），**不改 portinfo/kernel**。
3. **PON Status 只读标签页恢复**：在 iface 对话框（Ethernet type page）的 `{name:'Ethernet',type:'tab'}` 之前插入官方
   `status` 元素：`{type:'status',path:[108,0],cmd:16646148,on:'pon',c:[{name:'PON Status',type:'tab'},30 行 s220–s23d]}`
   （W12-A 原始构造，**删去 9 行配置块**；行字节从 V14 原样提取，`width:140,ro:1`）。30 行只读、值来自 provider 0x6c
   的 GETALL 顶层平铺（fix13 未改）。AIROHA-POND 页内 PON Status 标签保持不动（`PON Status` 标签页计数 = 2：对话框 + 页内）。
4. **AIROHA-POND Actions 栏（可行性负数，未实现）**：官方“对话框 action → 页面/窗口”机制存在且语法明确
   （`{name:'…',type:'contextmenu',autostart:1,link:[…],open:'<菜单节点>',tab:'<子页标题>'}`；同一 Actions 栏的
   Cable Test、Torch、Detect Internet State、FDB 等均为此机制），官方语料也有 **item 页目标**先例
   （Packages/Check For Updates、Users/Change Password、Figman/Generate ID）。但 QEMU 实测（自有实例）：
   ① `link:[]` 的对话框 action 条目**不渲染**；② `link:[{dst:'Interface'}]` 可渲染；③ 点击渲染出的条目后，
   **只要目标是 item 页（含官方 Detect Internet、Modem 对照组），WinBox 4.5 进程立即退出（静默，无 WER dump）**；
   官方 action/map/query 目标（Cable Test、Detect Internet State、FDB）正常打开且客户端存活。
   因此“对话框 action → AIROHA-POND item 页”在 WinBox 4.5 上**不可用**，v17 **不包含**该 action 条目
   （避免给用户一个点击即崩的按钮）；页仍从 Interfaces → Configuration 栏可达（现状未变）。未使用任何非官方语法。
5. **QEMU 全矩阵（S-5，自有实例）**：item 页四标签/门控/编辑/Apply/生命周期/DES bool 槽（0→1→0）全 PASS；
   pon1 对话框 = `General PON PON Status Ethernet …`（**无 SFP**、PON Status 在列、官方 11 行、无 9 行配置块）；
   对话框 PON Status 标签渲染只读状态行；Actions 栏保持官方条目、无 AIROHA-POND；CLI 四级 + 负控全 PASS；0 crash。
6. **FIT #73**：`xg-md-boot73-w16c.itb` **`cbae64d18f0dea2bc4be811ce6ec3beaa64c4fde700226c3aa6ff39f010fd69e`**，122,284,431 B；
   initrd `7ac069c1fc8858fa53d04c79ff42e6f50707f0d8fa4e18280e2d665c13747c3e`（105,170,316 B）；
   相对 #71 **成员 diff = 3 个 cpio 条目**（info 替换、`roteros.jg.gz` symlink 替换、新增 `roteros-24a20104eea427ea.jg.gz`），
   kernel/DTB 逐字节同 #71（`5402b2ba…`/24,213 B `cd34284b…`）。
7. **Boot #73**：由 `xg_boot.sh`（sha `614f8e7c…`）自动执行并记账，结果见 §7；板级机器门（HTTP 三件套哈希、JG 结构计数、
   provider fix13、26 模块、0 crash、ping/TCP、portinfo mask、trace 表）见 §7。
8. **诚实挂账**：真机 WinBox 视觉 = PENDING-USER；板上官方 CLI 字面行 / write-sect = PENDING-CREDENTIALS；
   QEMU 门控以“CLI set mode + 重开页”验证（页面构造与 v16 逐字节相同，v16 的下拉门控已由 W16-B 证明）。

---

## 1. 用户指令与“字节奇偶”偏差记录

用户 2026-12-10 基于 Boot #72 的 WinBox 实机观察下达三条指令，并**明确取代 W16-B 的“官方对话框字节奇偶”目标**：

1. **恢复只读 PON Status 标签页进 pon1 对话框**：30 行状态、W12-A 构造、官方 `status` 元素绑定；9 行配置块不进对话框
   （内容已在 AIROHA-POND 页）；AIROHA-POND 页内四标签结构**不动**。
2. **删除 SFP 页**：先诊断（S-10）SFP 门控消费哪个字段、为何当前可见，再按 W12-A 先例（门控改绑 `sfprate`）或等效官方机制移除。
3. **AIROHA-POND → pon1 Actions 栏**：先研究官方 JG 中“对话框 action 打开页面/窗口”的先例与精确语法；可行则实现并 QEMU 点击验证；
   不可行则给出有证据的负数结论并保留 Interfaces Configuration 栏入口，**不实现非官方语法**。

**偏差记录（如实）**：W16-B 交付的 v16 对话区与官方逐字节相同（`4a741d39…` 对话区 sha）；v17 **有意偏离**该奇偶：
- SFP 标签门控字段 `sfp` → `sfprate`（1 处，官方字段、官方门控语义）；
- Ethernet tab 前新增 1 个官方 `status` 元素（PON Status 标签 + 30 行）。
除这两处外，对话区其余字节与官方逐字节相同（逆向移除证明）；本次偏差为用户明示指令，可回退（§10）。

---

## 2. SFP 门控诊断（S-10：REA 先行，无猜测）

### 2.1 结论

- pon1 上 SFP 标签可见的**驱动字段**是 iface getall 的 **bool 0x400（JG 名 `sfp`，id `b400`）**，不是 SFP 模块在位、
  也不是 `hassfp`（那是 QuickSet 的 cond 字段，与本对话框无关）。0x400 的语义是 **type-0 port-info {对象,holder} 存在性**。
- 我们的 portinfo（eth5）`flags=0x1`，caps bit0 命中 → net 为 pon1 创建 type-0 port-info（这同时是 PON 对象创建的前提，
  因此**不能**清 0/6/11 位来隐藏 SFP，否则 PON 标签/对象一起消失）。
- portinfo 自 W12-A 起 `caps = flags & ~0x20`；该位只决定 net 是否插入 `0x402/0x40f`（`sfprate`），**不决定 0x400**。
  故官方 `on:'sfp'` 恒为真 → SFP 标签显示；W16-B 恢复官方字节后即复现用户所见。

### 2.2 REA 证据（官方 net `fc7ab1e5…`；语料 `work/pseudocode_user/nova__bin__net/functions/`）

| 函数 | 行为 |
|---|---|
| `FUN_0003f3e8`（0x3f3e8.c L117–L128） | `uVar4 = FUN_00047bbc(param_1 + 0x154); insert<bool_id>(0x400, uVar4);` → **0x400 = port-info 存在性**；`if (portinfo) { if (caps & 0x20) { insert<bool>(0x402,…); insert<bool>(0x40f,1); } }` → **0x40f 仅由 caps bit 0x20 派生** |
| `FUN_00041dd0`（0x41dd0.c L122/152/163/174） | ethtool 结果魔术字 `local_48 == -0x5050baac`（0xafaf4554）时 `caps = local_44`（reserved2[4]）；caps bit 0（0x1）/0x40/0x800 各调用 `FUN_00047c44` 创建 type-0 port-info |
| `FUN_00047c44`（0x47c44.c） | port-info 对象构造（malloc 0x84；含 rate/tree/定时器等），即 0x400 的 `{对象,holder}` 来源 |
| `FUN_00047bbc`（0x47bbc.c） | `return param_1[1] && *param_1;`（对象与 holder 双非空的存在性谓词）→ 0x400 取值 |

### 2.3 JG 证据（官方 JG，偏移为官方解压字节）

- `{name:'sfp',type:'bool',id:'b400',nonpublic:1}` @ 214,221/214,245（Ethernet type page 字段声明）
- `{name:'SFP',type:'tab',on:'sfp'}` @ **217,807**（唯一 1 处）
- `{name:'sfprate',type:'number',id:'b40f',nonpublic:1,opt:1,ro:1}` @ 218,797（字段声明；`{name:'Rate Select',…,on:'sfprate'}` 也使用该字段）
- 同页官方 action 先例 `{name:'Power Cycle',type:'contextmenu',globalbutton:1,…,on:'poe',open:'Interfaces',tab:'Power Cycle'}`（证明 `on:` 可门控 contextmenu）

### 2.4 采用方案与理由

- v17 将唯一 1 处 `{name:'SFP',type:'tab',on:'sfp'}` 改为 `{name:'SFP',type:'tab',on:'sfprate'}`
  （W12-A 已用同一改法在 Boot #65 QEMU/真机通过；当时板级日志 3 条 `flags=0x1 (sfp-rate masked)` 证明 0x40f 不插入）。
- 能力语义保留：真实 SFP 口若厂商 caps 含 0x20，仍会插入 0x40f，SFP 标签仍显示（本板无第二块 SFP 口，QEMU 亦无，待证）。
- **零 kernel/portinfo 改动**：caps-0x20 屏蔽自 #65 起在 portinfo 成员中未变，仅复用其既有契约。

---

## 3. PON Status 只读标签页恢复（W12-A 语义）

- 构造（v17 构建器 `build_jg_v17.py`，`status_elem_len=1922`）：
  `{type:'status',path:[108,0],cmd:16646148,on:'pon',c:[{name:'PON Status',type:'tab'},<30 行>]},`
  插入点 = Ethernet type page 内 `{name:'Ethernet',type:'tab'}` 之前（若页面内 marker 唯一性断言）；9 行配置字段**不插入**。
- 30 行：`s220 Line State … s23d Data Path Errors`，行字节与 V14（W12-A 原始构造）逐字节相同（`width:140,ro:1`），
  构建器断言 30 行且同时存在于 item 页（v17 中该行块出现 2 次：对话框 + item 页）。
- 语义：官方 `status` 元素读目标菜单 GETALL 回复的**顶层标量字段**（W12-A §2.3 已由 QEMU + REA `nv::AMapMirror::onGetObjs` 证明）；
  provider fix13 的 GETALL 顶层平铺（fix6 起）直接提供 `s220–s23d` 值，`on:'pon'` 使其仅在 PON 口径的接口对话框中生效。
- 客户端把 `{name:'PON Status',type:'tab'}` 提升为同一 iface 对话框的兄弟标签页（W12-A 原语义），页内 AIROHA-POND
  四标签结构不变（页内 PON Status 标签保留）。
- 只读：行 `ro:1`；provider 对 status 字段无 SET 路径（CLI `pon status set` 亦为 `bad command name set`）。

---

## 4. AIROHA-POND Actions 栏可行性研究（负数结论 + 证据）

### 4.1 JG 语料：机制与语法

- 对话框 Actions 栏由 dialog 页面 `c:` 中的 action 型条目组成；页面打开型条目为：
  `{name:'<按钮名>',type:'contextmenu',autostart:1,link:[<字段映射>],open:'<菜单节点名>',tab:'<子页面标题>'}`。
- 官方先例（同一 Ethernet 对话框 Actions 栏）：`{name:'Cable Test',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Interfaces',tab:'Cable Test'}`；
  同栏还有 `Torch`,`Reset Traffic Counters`,`Blink`,`Reset MAC Address`,`Reset Counters`。
- 全 JG 语料解析（204 个 `type:'contextmenu'`，`jg_resolve.py` 机检）：`open` 解析到顶层菜单节点、`tab` 解析到该节点子页标题；
  目标类型覆盖 action/map/query/doit/**item**。item 页目标先例：
  `Packages` → `Check For Updates`（`type:'item',path:[24,24],hide:1`）、`Users` → `Change Password`、`Figman` → `Generate ID`。
- `on:` 门控在 contextmenu 上有官方先例（Port Mapping `on:'nat'`、Power Cycle `on:'poe'`），可作为“仅 pon1 显示”的官方门控。

### 4.2 QEMU 实验（自有实例；A/B 变体注入 JG，WinBox 4.5 实点）

| 变体（均为官方语法） | 渲染到 Actions 栏 | 点击结果 |
|---|---|---|
| A/B/E/G/H：`link:[]`（无门控/`on:'pon'`/`group:'Tools'`；AIROHA-POND 或 Detect Internet/State 目标） | **否** | — |
| C：`link:[{dst:'Interface'}],on:'pon',open:'Interfaces',tab:'AIROHA-POND'` | 是 | **WinBox 进程退出** |
| F：同 C、无 `on:` | 是 | **WinBox 进程退出** |
| D/N：`link:[{dst:'Interface'}],on:'pon',open:'Interfaces',tab:'Cable Test'`（官方 action 页目标） | 是 | 正常打开 Cable Test，客户端存活 |
| L：`…tab:'Detect Internet State'`（官方 map 页目标，hide:1） | 是 | 正常，客户端存活 |
| M：`…tab:'FDB'`（官方 map 页目标） | 是 | 正常，客户端存活 |
| I：`…tab:'Detect Internet'`（**官方 item 页**目标） | 是 | **WinBox 进程退出** |
| T：`…tab:'Modem'`（**官方 item 页**目标） | 是 | **WinBox 进程退出** |
| P/U：`put` 常量 link 或 `conv` link（无对象上下文）→ AIROHA-POND item | 是 | **WinBox 进程退出** |

- 退出证据：点击后 `tasklist /FI "IMAGENAME eq WinBox.exe"` 中该会话 pid 消失（其它 WinBox 进程不受影响）、
  全屏截图 WinBox 从桌面消失、无 WER dump；`click2/clicks/*.json` + `*_fullscreen.png`。
- 结论：**WinBox 4.5 的对话框 action 打开 item 页会终止客户端**（官方 item 页同样复现；action/map/query 目标正常）。
  这不是我们的页/菜单/字段造成的（官方 Detect Internet、Modem 对照组同样崩溃），属于客户端对
  “dialog action → item page”的不可用路径。语料中的 item 目标 contextmenu 先例并不能在对话框 Actions 栏安全使用。

### 4.3 判定与替代

- **不实现** pon1 对话框 AIROHA-POND action 条目（v17 中 `name:'AIROHA-POND',type:'contextmenu'` 计数 = 0）；
  避免上线一个点击即崩的按钮。页仍从 **Interfaces → Configuration 栏**（Detect Internet 下方的 AIROHA-POND）可达，现状不变。
- 部分替代（仅陈述、未实现）：把 AIROHA-POND 条目在 Interfaces 子页列表中前置（官方 ordering，无新语法）可让 Configuration 栏条目更靠前；
  按“页结构不动”的指令本次未做。其它官方机制（hypertext/table/button）均非“打开 item 页”语义，不作为替代。

---

## 5. JG v17 构建与证明

- 构建器：`$W/build/build_jg_v17.py`（sha 见 SHA256SUMS）；输入为 v16（`3e6f6c9a…`）与 V14 行源（`roteros-v14a.jg`）。
- 编辑 1（SFP）：`{name:'SFP',type:'tab',on:'sfp'}` → `on:'sfprate'`，断言全文件唯一 1 处。
- 编辑 2（PON Status）：在 Interfaces→Ethernet（`inherit:'iface'`）页内 `{name:'Ethernet',type:'tab'}` 前插入 1,922 B status 元素（30 行、无 9 行配置块）。
- 结构机检（构建器内断言）：
  - `sfp_tab_sfprate=1`，`sfp_tab_official=0`；
  - `PON Status` 标签页 = 2（对话框 + item 页），30 行块出现 = 2；
  - 对话框 status 元素 = 1；AIROHA-POND item 页 = 1；action 条目 = 0；
  - `PON Config` 页计数 = 0。
- 逆向证明：移除两处编辑 → 逐字节 = v16（`inverse_edits_equal_v16=true`）；移除 v16 item 插入 → 逐字节 = 官方（`inverse_item_removal_equals_official=true`）。
  即除两处用户指令编辑外，整个 JG（含对话区其它官方行）与 v16/官方逐字节相同。
- 产物：`roteros-24a20104eea427ea.jg` 952,019 B / gz 115,257 B / info 116 B（unique `roteros-24a20104eea427ea.jg`，size 952019，crc 2208956530）。

---

## 6. QEMU 全矩阵（S-5；自有实例，W16-C）

- 实例：kernel #149 `Image.gz 5402b2ba…`、DTB `virt-qemu-2g2c.dtb 7c1859f6…`、
  initrd `initrd-boot73-w16c.cpio`（FIT70 家族 ramdisk 基底 + QEMU portinfo + v17 三件套 + 四菜单包 + trace-4hd + provider fix13）：
  矩阵首次启动用构建 `2867bdf9…`；归档副本为该构建的等价重建 **`39d540b6…`**
  （cpio inode/mtime 导致外层 sha 非确定；成员逐一核验相同：v17 gz `cdb790d9…`/info `18f9ac97…`、provider `0442f064…`、
  trace `ba405fa7…`、包 `c2bbbbc1…`、QEMU portinfo `6281e27c…`）。
  端口 SSH 37084/dbgsh 37092/telnet 37083/http 37080/winbox 37081；WinBox 4.5 经 Windows 本地隧道 18998。
  （另建 v16 对照实例 37184/37181，用于 Apply 路径对照；结束后清理。）
- 机检基线：guest HTTP `roteros.info`=`18f9ac97…`；`roteros.jg.gz`=`cdb790d9…`；解压=`24a20104…`/952,019 B；
  modules=37（QEMU）、dmesg crash=0、provider `hasHandler0=0x1`、官方资产 net/loader/mproxy/parser/libumsg/主 DB/bridge2 哈希不变。

| ID | 用例 | 结果 | 证据 |
|---|---|---|---|
| Q1 | AIROHA-POND 页四标签（Mode/OMCI/PON Status；OAM 家族时 Mode/OAM/PON Status） | **PASS**：tab strip `Mode OMCI PON Status`；`Mode OAM PON Status` | `qemu/winbox_windows/winbox/finalA/runA.json`、`oam2/oam2.json`、截图 |
| Q2 | 页内 PON Status 30 行 | **PASS**：`Line State` 等行渲染；CLI `status print value-list` 30 行 | `finalA`、`qemu/qemu_cli_matrix.txt` |
| Q3 | 门控（xgspon→OMCI；epon-10g-10g→OAM） | **PASS**（CLI set mode + 重开页：两种家族标签正确）；页面构造与 v16 逐字节相同（v16 下拉门控 W16-B 已证） | `runA.json`（OMCI 家族）、`oam2.json`（OAM 家族） |
| Q4 | OMCI 编辑 + Apply + 生命周期；DES bool 槽 | **PASS**：Operator ID=AB、Alloc=60 落盘；DES 0→1（Run C）→0（DES-off），CLI 读回 `disable-enhanced-security="1"`→`"0"`；重开页 AB 保持。注：Mode 为空时客户端拒绝提交并显示 `Error in Mode - Selection expected!`（页既有校验，v16 相同）；QEMU 先以 CLI set mode 再验证 Apply，真机用户先在 Mode 下拉选择即可 | `runC/runC.json`、`desoff`、`apply2/`、CLI transcripts |
| Q5 | OAM 5 字段编辑 + Apply | **PASS**：`oam-operator=ieee oam-model=MODL oam-firmware-version=FW1 oam-chipset-id=0011223344556677 oam-ge-ports=8` | `oam2.json`、CLI transcript |
| Q6 | pon1 对话框：无 SFP；PON Status 在列；官方 PON 行；无 9 行配置块 | **PASS**：strip `General PON PON Status Ethernet`；SFP 计数 0；PON 标签 Status/OLT Max MTU/PLOAM/LOID/…/OMCC 11 行；无 Operator ID/Disable Enhanced Security/Alloc ID/OAM 行 | `runA.json` `dialog_tab_strip/dialog_pon`、`dialog_pon.png` |
| Q7 | 对话框 PON Status 标签只读状态行 | **PASS**：状态行（Optical Signal/RX Power/PHY/XGTC/ONU/…/XGEM TX=0 等）渲染；行源 30 项（结构性计数 + CLI 30 行） | `runA.json` `dialog_status`、`dst_110.png` |
| Q8 | Actions 栏（负数验证） | **PASS**：Actions 仅官方 Torch/Reset Traffic Counters/Cable Test/Blink/Reset MAC Address/Reset Counters；**无 AIROHA-POND**；客户端存活 | `runA.json` `actions` |
| Q9 | CLI 四级 print/detail/value-list/terse；set；负控 | **PASS**：四级全通；`status set`→`bad command name set`；`config`→`bad command name config`；`mode=gpon`/`alloc-id-timeout=999999`/`operator-id=ABCDE`→`failure: invalid value`；官方 `pon set 0 vendor-id=TOOLONG`→官方错误原文 | `qemu/qemu_cli_matrix.txt` |
| Q10 | 官方资产零改 | **PASS**：guest sha256 net `fc7ab1e5…`、loader `50089c18…`、mproxy `e4cf19cd…`、parser `7d5843e0…`、libumsg `e8182610…`、主 DB `77810ccc…`、bridge2 `38870f2c…` | `oam_tab_20261210_work/.../guest_health`/transcripts |
| Q11 | 0 crash | **PASS**：guest dmesg crash=0；provider 常驻（0:12 CPU，无 spin） | guest_health |
| Q12 | Actions 负实验的客户端退出（如实） | action→item 页 probe 使 **WinBox 客户端**退出（非 guest 崩溃）；最终 JG 不含该 action，Q1–Q8 会话无客户端退出 | `qemu/winbox_windows/winbox/clicks/*.json`、`probes/` |

---

## 7. FIT #73 与 Boot #73

### 7.1 FIT #73

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot73-w16c.itb` sha256 `cbae64d18f0dea2bc4be811ce6ec3beaa64c4fde700226c3aa6ff39f010fd69e` / 122,284,431 B |
| kernel | #149 `5402b2ba…` / 17,088,104 B（逐字节同 #71） |
| DTB | `cd34284b…` / 24,213 B（逐字节同 #71） |
| initrd | `initrd-boot73-w16c.cpio` `7ac069c1…` / 105,170,316 B；成员 1334→1335（+1） |
| 成员 diff | **3 个 cpio 条目**：①info `4378f090…`→`18f9ac97…`（116 B 同长）②symlink `roteros.jg.gz` 目标 `roteros-3e6f6c9a5e5e04c1.jg.gz`→`roteros-24a20104eea427ea.jg.gz` ③新增 `ros/home/web/webfig/roteros-24a20104eea427ea.jg.gz` 115,257 B；其余逐字节保留（`00_preflight/inv_diff.json`） |
| 布局 | fit_end 0x8e49e98f（距 FDT 余 24,516,209 B）；ramdisk_end 0x9644c58c（距 0xA0000000 余 163,265,140 B） |
| 登记 | `/srv/tftp/xg-md/`；`bin/fit_sha256.txt` 追加（脚本校验通过） |

### 7.2 Boot #73（由 `xg_boot.sh` 执行并自动记账）

- **结果：PASS**（`xg_boot.sh` 退出码 0；板账自动追加 Boot #73；板卡 RUNNING，未回滚）。
- 镜像：同一 FIT `xg-md-boot73-w16c.itb` `cbae64d1…` / 122,284,431 B；`tftp_bytes=122284431`。
- 协议与安全：单飞锁全程持有；relay `C0 01` 13 B；`D0 01` 断电 hold 32 s（串口 0 B）→ `D0 00`；U-Boot `AN758X>`；
  PHY10 回读门；瞬态 959 B bootargs（`d6a2c608…`，未 saveenv）；串口 capture 240 s。
- 行 a 启动健康：banner #149=1、Starting kernel=1；串口 crash **0**；`PON data path uses the en7581_fp provider`=1、
  `PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；
  ping 3/3、TCP 8291 OPEN；串口 0 Oops/WARN/BUG。
- guest 只读（dbgsh）：modules=**26**；dmesg_crash=**0**；provider `hasHandler0=1`；`provider_sha=0442f064…`（fix13）；kernel #149。
- 串口：`boot73_20261210_171956.log` **77,052 B** sha256 `9a1aff855c123e3ba28456868bde0a16d85520685e779b0a83a869256a12dacd`；
  marker `b36dba9d4dc41ba5d65e16af9080c3c6d27fff34fa8cbe06f1a86e11160d20e1`；板账 after sha `5033b9a6…`。

### 7.3 板上机器门（`board_gates_w16c.py`，只读 dbgsh + HTTP；全部 PASS）

- **HTTP 三件套（逐字节）**：`/webfig/roteros.info` = `18f9ac97…`（116 B）；`/webfig/roteros.jg.gz` 与直取
  `/webfig/roteros-24a20104eea427ea.jg.gz` 均 = `cdb790d9…`（115,257 B）；解压 = `24a20104…` / **952,019 B**；三项 expected 全部 match。
- **JG 结构计数**：`{name:'SFP',type:'tab',on:'sfprate'}`=1；官方 `on:'sfp'` 门控=**0**；
  `{name:'PON Status',type:'tab'}`=2（对话框 + 页内）；对话框 status 元素（`path:[108,0],cmd:16646148,on:'pon'`）=1；
  30 行块（s220/s23d 各）=2；AIROHA-POND item 页=1；`name:'AIROHA-POND',type:'contextmenu'`=**0**（未交付 action）；
  `PON Config`=0；官方 PON tab=1；官方 `s1389`=1、`u13f5`=1；`jg_structure_pass=true`。
- **我方成员在线**：trace `ba405fa7…`、provider `0442f064…`、包 `c2bbbbc1…`、info `18f9ac97…`、gz `cdb790d9…`；
  symlink `roteros.jg.gz -> roteros-24a20104eea427ea.jg.gz`。
- **官方资产零改**：net `fc7ab1e5…`、loader `50089c18…`、mproxy `e4cf19cd…`、parser `7d5843e0…`、libumsg `e8182610…`、
  主 DB `77810ccc…`、bridge2 `38870f2c…`。
- **SFP 能力位证据**：dmesg `sfp-rate masked` = **3** 行（portinfo caps bit 0x20 清；0x400 保留，PON 对象/官方 PON 行不变）。
- **trace live 表**：PRinf[126] `pon-provider` pid 0x6c + HDinf 70/279/280/282 四条路径、id `0x6d010000`（loader pid 962）。
- **风暴/接口快照**（与既有健康门合并判读）：`/proc/net/dev` 无异常 error/fifo，除管理口 eth4（RX dropped 373，属既有管理流量）外
  drops 均为 0；pon1/eth5 载波 down（无 OLT，诚实空）、0/0 包；`ifconfig` 无异常碰撞/overrun。
- 进程：loader 962 / mproxy 963 / pon-provider 975 / parser 1066 常驻；`write-sect=PENDING-CREDENTIALS`（无 ROS_*）。

---

## 8. 台账

- 板账：`$REPO/docs/board/BOARD_BOOT_LEDGER.md` 由 `xg_boot.sh` 自动追加 Boot #73 段。
- 结果台账：`$REPO/docs/campaign/ledger/results.jsonl` 追加 `XG040G-PON-DIALOGPOLISH-001`（append-only，含 before/after sha；
  追加日志 `board73_dialogpolish_20261210/90_ledger/results_jsonl_append.log`）。

---

## 9. 诚实挂账

| 项 | 状态 | 说明 |
|---|---|---|
| 真机 WinBox 视觉（pon1 无 SFP、PON Status 标签与 30 行、Actions 栏无 AIROHA-POND、页四标签） | **PENDING-USER** | 需用户实点；QEMU 截图/OCR 在案；板上 HTTP/JG 结构机检在案 |
| 板上官方 CLI 字面行（四级 print/set/get/export、config 负控、write-sect） | **PENDING-CREDENTIALS** | 板上无 ROS_* 凭据（R-05/PON R10）；QEMU 全矩阵转录在案 |
| QEMU 下拉实时门控 | **PENDING（方法替代）** | 本波 QEMU 下拉点击自动化不稳定，改用 CLI set mode + 重开页验证门控；页面构造与 v16 逐字节相同，v16 的下拉门控已由 W16-B Q3 证明 |
| Actions 栏 AIROHA-POND 条目 | **NEGATIVE（不交付）** | 官方机制存在但 WinBox 4.5 对话框 action → item 页会终止客户端（官方 item 页对照组同样复现）；保留 Configuration 栏入口 |
| 无 OLT | **诚实空/0** | 30 状态字段空/计数 0；不伪造 online |
| 真实 SFP 口回归 | **待证** | 本板/QEMU 无第二块 caps 含 0x20 的口；`sfprate` 门控能力语义保留 |
| QEMU initrd 外层可复现性 | **已记录** | cpio inode/mtime 使外层 sha 非确定；成员哈希逐一核验一致（§6），功能等价 |

---

## 10. 回滚

- 仅需回退 WebFig 三件套为 #71 的 v16 三件套（info `4378f090…`、symlink→`roteros-3e6f6c9a5e5e04c1.jg.gz`、gz `cb30268b…`），
  或直接回退 FIT 为 #71 `df686285…`；kernel/DTB/provider/trace/包均未动，无需其他回滚。
- v17 JG 原件、构建器、逆向证明脚本均在 `$W/build/`；官方 v16/官方 JG 原件哈希在案。

---

## 11. 文件与哈希

见同目录 `SHA256SUMS.dialog_polish_20261210`（覆盖报告、构建器、v17 三件套、QEMU 证据、FIT #73 材料、板级证据目录）。
关键件速查：

| 件 | sha256 |
|---|---|
| v17 JG | `24a20104eea427ea35fbd827258f8fe16848eff9f8442194cbcd40721b212ec4` |
| v17 gz / info | `cdb790d962a237da9960f5a728b42f9439144e117f87e21698caa3f52ae73e0e` / `18f9ac9739be90dc485bb4267f03fae727329eb704e4944938946d52b993f29e` |
| FIT #73 / initrd #73 | `cbae64d18f0dea2bc4be811ce6ec3beaa64c4fde700226c3aa6ff39f010fd69e` / `7ac069c1fc8858fa53d04c79ff42e6f50707f0d8fa4e18280e2d665c13747c3e` |
| 未动成员 | provider `0442f064…`、trace `ba405fa7…`、包 `c2bbbbc1…`、kernel `5402b2ba…`、DTB `cd34284b…` |

（完）
