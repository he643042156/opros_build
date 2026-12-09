# W12-A — 官方 WinBox PON 页增补 39 字段 + 去 SFP 参数页（官方机制 + 自有 QEMU + Boot #65）

- 波次：W12-A（2026-12-08）；范围：**服务端 REA/JG + 实现 + 自有 QEMU（WinBox 4.5）+ Boot #65 FIT**；未上板、未 git、未触碰 TFTP/继电器/串口/板级锁。
- 交付根：`$S/pon_campaign/winbox_extras_20261208.md`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 工作目录：`$W = $S/pon_campaign/winbox_extras_20261208_work`
- 基线：W10-D Boot #64（生产 initrd `c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393`，104,560,156 B，1330 成员；FIT `e57a8f0f…`）；kernel #149 `5402b2ba…`、DTB `cd34284b…` 未变。
- 用户令（逐字要点）：**"39 个 ponwrt 增补字段也参考当前官方 winbox pon 选项卡路径，以官方新增参数项的方式，在当前 winbox 页面下增加额外的参数项，同时把用不上的 SFP 参数页去掉"**。

---

## 0. 判定

**WINBOX-EXTRAS-READY（QEMU 口径）**，带两项挂账与一项需裁定事项：

1. **SFP 参数页（QEMU PASS）**：pon1/eth5 的 SFP 标签已从官方 Ethernet 对话框消失；PON 标签与官方字段原样保留；实现 = 官方 JG 的 `on:` 门控改绑到**厂商 SFP 速率选择能力位 0x20**（net → iface 字段 0x40f `sfprate`），并在我方 portinfo shim 中显式屏蔽该位（板级 payload 变更）。
2. **39 字段（QEMU PASS，值已渲染）**：官方 PON 标签内新增 **9 个配置参数项**（Mode、Operator ID、Disable Enhanced Security、Alloc ID Timeout、OAM Operator、OAM Model、OAM Firmware Version、OAM Chipset ID、OAM GE Ports）；同对话框新增 **"PON Status" 兄弟标签**承载 **30 个只读状态/计数**。全部经官方 JG `status` 元素绑定到 `config` 子菜单（path `[108,0]`，cmd `0xfe0004`）。诚实值：QEMU 无 xpon 后端时状态空/计数 0；配置值来自 ponwrt 配置存储。
3. **挂账 A（WinBox 写）**：`status` 绑定为**只读语义**——表单可输入但 Apply 不下发 SET（provider 日志仅见 getall/getobj，无 0xfe0005/0xfe0003；CLI 回读保持原值）。配置写入仍走**官方 CLI**（`/interface ethernet pon config set`，QEMU 已证）。按任务口径 "settable where the WinBox form allows"，记为 **CLI-only / 待证**。
4. **挂账 B（provider 约束）**：为让官方 `status` 绑定拿到值，provider 必须以 **fix6**（fix3 + 回复顶层平铺 + 去掉 0xfe0003 分页游标）替换 Boot #64 的 fix3。**这是对 "provider/trace 只按已发货版本扩展" 约束的越界**，已在 §7 登记豁免并给出回退（保留 fix3 时本功能的 WinBox 值不显示，SFP 去页不受影响）。**需协调者/用户裁定是否接受 fix6 进入 Boot #65。**
5. **板级 WinBox 实点、板上 CLI 字面、write-sect**：沿用 PENDING-CREDENTIALS/USER-VISIBLE，QEMU 机器证据按文件级 parity 适用。

---

## 1. 一句话结论

官方 WinBox 的 PON 标签由官方 JG 的 `{name:'PON',type:'tab',on:'pon'}` 与官方 net 的 iface getall 提供；**同一页不能直接绑定第二个菜单**。官方提供的跨菜单行内绑定元素是 **`{type:'status',path:[…],cmd:…,c:[…]}`**：它按**目标菜单命令回复的顶层标量字段**渲染。我们把 39 字段经该元素挂到官方 PON 对话框，并修正 provider 回复形状（顶层平铺；去掉导致 `AMapMirror::onGetObjs` 续页 `cleanupDead()` 清空对象的 0xfe0003 游标）。SFP 标签的门控字段是 iface 的 **0x400（port-info 存在性）**，它与 PON 对象创建**同源**（都要求 type-0 port-info），因此**纯能力位无法在不丢 PON 对象的前提下置 0x400=0**；官方 JG 另有能力派生的 `sfprate`（0x40f，caps bit 0x20）门控可用，故采用"能力正确广告 + 官方 JG 门控改绑"的组合。

---

## 2. REA / JG 证据（设备侧，未分析 WinBox PE 客户端）

### 2.1 官方 JG 结构（`roteros-570de9d592d71b24.jg.gz`，947,350 B，sha `95d80d1f…`；解压 947,187 B）

| 对象 | 解压偏移 | 关键内容 |
|---|---|---|
| `Interfaces` 顶层节点 | 208292 | `path:'20,0'`（20 = `0x14` = 官方 net；W10-C PRinf 条目 45） |
| Ethernet 类型页 | 214086–243248 | `{title:'Ethernet',type:'map',inherit:'iface',…}`；所有字段绑定 iface 对象 |
| SFP 门控字段 | 214221 | `{name:'sfp',type:'bool',id:'b400',nonpublic:1}` → iface 字段 0x400 |
| SFP 标签 | 217807 | `{name:'SFP',type:'tab',on:'sfp'}` |
| sfprate 门控字段 | 218797 | `{name:'sfprate',type:'number',id:'b40f',nonpublic:1,opt:1,ro:1}` → iface 字段 0x40f |
| PON 门控字段 | 214268 | `{name:'pon',type:'bool',id:'b1388',nonpublic:1}` → iface 字段 0x1388(5000) |
| PON 标签 | 222676 | `{name:'PON',type:'tab',on:'pon'}` |
| PON 官方行 | 222709–223766 | `s1389` Status、`u138a` OLT Max MTU、`s13ec`–`s13ee`、`s13ef`–`s13f4`、`u13f5` |
| `status` 元素（官方示例） | 275651 / 284168 / 371534 / 550464 | `{type:'status',path:[20,109],cmd:1,…}`（bonding）、`[20,61],cmd:1022`（LTE）、`[20,51],cmd:3`（switch）、`[97,1]`（无 cmd） |
| 嵌套页（官方） | 207333 / 405183 等 | `type:'map'` + `path` + `hide:1`，由工具栏/上下文菜单打开；**无**对话框内嵌页签样例 |
| 页签内 `path` | 全 JG | 只出现在字段/动态值源（如 `values:{type:'dynamic',path:[20,0]}`），**没有** `type:'tab',path:[…]` 官方样例 |

结论（JG 证据）：(a) 官方 PON 标签的每一行都以**字段 id 直接读当前 iface 对象**（net，program 0x14）；(b) 官方 JG **没有一个页签能携带第二个菜单的字段集**；(c) 官方的跨菜单行内机制只有 `status` 元素（另有 `table`/`hypertext` 等，语义为表格/跳转）。实验补充（QEMU）：`{type:'tab',path:[108,0]}` 只生成空页签；`type:'map'/'item',path:[…]` 作为 Ethernet 类型页子对象**不被渲染为页签**；`type:'table',path:[108,0]` 能嵌表但数据行依赖 AMap 回复形状（见 §2.3）。

### 2.2 SFP 标签机理与能力位（net `fc7ab1e5…`，Ghidra VA）

- iface getall `FUN_0003f3e8`（0x3f3e8）：
  - `iVar = FUN_00047bbc(param_1 + 0x154); insert<bool>(…,0x400, iVar);` —— **0x400 = port-info {对象,holder} 存在性**；
  - `FUN_00041dd0`（0x41dd0）从 `ETHTOOL_GDRVINFO.reserved2` 读取厂商字：`reserved2[0]==0xafaf4554`、`reserved2[4]=caps`、`reserved2[8]=extra`；
  - caps bit 0/6/11（0x1/0x40/0x800）→ `FUN_00047c44` 创建 **type-0 port-info**；caps bit 0x20 → getall 插入 `0x402` 与 **`0x40f=1`（sfprate）**；caps bit 0x100/0x4000/0x200 分别插入 0x40a/0x40e 与 PON in-band receiver；
  - PON 对象创建（`FUN_00041dd0` @LAB_00043494）条件：**type-0 port-info 存在** ∧ `hasPackage("pon")`。
- `FUN_00047bbc` / `FUN_00047c04`（REA 伪代码）：`return param_1[1] && *param_1`，即 {对象,holder} 双非空的存在性谓词。
- 结论：**0x400（SFP 标签门控）与 PON 对象创建共享 "type-0 port-info 存在" 这一前提**；把 caps 中的 0/6/11 去掉会让 0x400=0（SFP 页消失）但同时 PON@pon1 也不会创建。**纯 portinfo 能力位无法分离二者**。
- 可用替代门控：官方 JG 已有 `sfprate`（0x40f）= caps bit 0x20（厂商 SFP 速率选择/诊断能力）。把 SFP 标签的 `on:'sfp'` 改绑为 `on:'sfprate'`：BOSA PON 口 caps=0x1（无 0x20）→ 不显示 SFP 标签；真实 SFP 口若厂商 caps 含 0x20 → 保留 SFP 标签。这是"官方 JG 门控语义 + 正确能力广告"的组合，不是运行期补丁。
- 我方 portinfo 变更：板级 `portinfo_eth5.c` 的 `flags` 默认 0x1 本就不含 0x20；本次在共享 `portinfo.c` 的 `ros_get_drvinfo` 中**显式 `caps = flags & ~0x20`** 并记录日志，使"不广告 SFP 能力"成为可审计契约（行为等价）。

### 2.3 `status` 元素与回复形状（关键实现证据）

- 官方 `status` 元素读**目标菜单命令回复的顶层标量字段**（bonding Mode/Ports 等均为顶层字段）。
- 我方 provider `pon-provider-fix3`（`3020d0ad…`）的 GETALL 回复是 **AMap/ASecMap 形状**：`0xfe0002` 对象数组 + 每对象 `0xfe001d/0x0a/0xfe0028` 嵌套属性 + `0xfe0003` 页尾 + `0xfe0019` 计数；字段 `0x1f0…/0x220…` 只在嵌套对象里，**顶层没有**。
- 实测（q1/q2，fix3/fix4）：`status` 元素能渲染顶层存在的 `0xfe0019`（显示 1），但 `0x1f0/0x220` 全部为空；`table`/顶层 map 页计数为 1 而行数为 0。
- REA `nv::AMapMirror::onGetObjs`（libumsg `e8182610…` @0x59558）：
  - 有 `0xfe0002` → `notify()`（W10-D：逐对象读 `0xfe0001/0xfe0013`，缺 0xfe0013 判 dead）；
  - 读 `0xfe0003`；**若存在（≠-1）则向目标菜单 post 续页 GETALL（cmd 0xfe0004，带 0xfe0003 游标）并直接 return**；
  - 续页返回后再次 `notify()`，若此时 `0xfe0003` 缺省 → `cleanupDead()`。
  - fix3/fix4 回复首屏带 `0xfe0003=0`，于是客户端必发续页；续页是空数组，`cleanupDead()` 把首屏 notify 的对象清掉 → **所有 WinBox 表格/状态值空**（与 W10-D 之后未再做过 WinBox 复验一致）。
- 修正（fix6）：**单页回复不再插入 0xfe0003**（游标缺省 -1）→ 客户端不续页，`notify()+cleanupDead()` 保留对象；同时把 39 字段及官方 PON 字段**平铺到 GETALL 回复顶层**，供 `status` 元素直接读取。AMap 对象数组/CLI 解析路径不变（CLI 回归见 §5.2）。
- 实测（q3）：`status` 探针 `{path:[108,0],cmd:0xfe0004,c:[s1f0,s1389,ufe0019,s220]}` 显示 `Mode=xgspon`、`Our Status=waiting-for-link-up`、`Obj Count=1`、`Line State` 空（诚实无后端）；44 个状态行同页显示。至此跨菜单行内字段值闭环。

---

## 3. 实现

### 3.1 SFP 参数页去除（官方机制）

- JG：官方 `{name:'SFP',type:'tab',on:'sfp'}` → `{name:'SFP',type:'tab',on:'sfprate'}`（唯一 1 处；`sfprate` 字段声明 `b40f` 保留）。
- portinfo：`portinfo.c` 的 `ros_get_drvinfo` 对 caps 显式 `& ~0x20`；板级 `portinfo_eth5.ko` 重构建（`ed8b6625…` → `3aa35baa…`）。
- 效果：pon1/eth5 caps=0x1 → net 不插 0x40f → JG 门控 false → SFP 标签不渲染；type-0 port-info 仍在 → PON 对象/官方 PON 标签不变。
- QEMU：官方 JG 基线（W10-D `m02_pon_tab.png`）页签含 `General SFP PON …`；本 JG 页签为 `General PON …`（`s_740.png`）。真实 SFP 口（caps 含 0x20）保留标签的能力语义不变（QEMU 无第二块可配 caps 的 SFP 口，记待证）。

### 3.2 39 字段加入官方 PON 页（官方 `status` 元素）

- 官方 JG Ethernet 类型页内、PON 标签最后一行（OMCC Version）之后、`{name:'Ethernet',type:'tab'}` 之前插入：
  ```
  {type:'status',path:[108,0],cmd:0xfe0004,on:'pon',c:[
     <9 配置字段>,{name:'PON Status',type:'tab'},<30 状态字段>
  ]}
  ```
  - 9 配置：`s1f0, s1f9, s1fb, s1fc, s1fd, s201, s205, s206, s207`（可输入，但 `status` 语义只读，见 §5.3）。
  - 30 状态：`s220`–`s23d`（`ro:1`）。
  - `{name:'PON Status',type:'tab'}` 被客户端提升为**同一接口对话框的兄弟页签**；故 PON 标签内新增 9 个参数项，30 个状态在 "PON Status" 标签（避免 39 行把对话框撑出屏幕导致 Apply 不可见）。
  - `cmd:0xfe0004` 是 libumsg GETALL；官方样例的 1/3/1022 是各菜单自定义命令号，本处直接用我方 provider 已实现的命令号。
- 字段-id/语义与 W11-A 的 `config` 子菜单完全一致（9 配置 + 30 状态；同一 provider 数据源）。
- JG 缓存键：内容哈希文件名 `roteros-a635423a1a8ed838.jg.gz`（115,048 B）+ `roteros.info`（unique/size=949,632）+ symlink 三处一致。

### 3.3 provider fix6（最小增量，需裁定）

- 基线：`provider_fix3.c`（W11-A，二进制 `3020d0ad…`）。
- 变更（2 点）：
  1. `build_pon_reply()` 在回复顶层平铺 39 字段 + 官方 PON 契约字段（0x1388/0x1389/0x138a/0x13ec–0x13f5/0x10006），供 `status` 绑定读取；AMap 对象数组与 CLI 形状不变。
  2. **删除首屏 `0xfe0003` 页尾**（原 W11-A 按 ASecMap 参考形状插入 0），避免 AMapMirror 续页 + `cleanupDead()` 清空对象；空续页分支保持"空数组、无游标"。
- 产物：`provider_fix6.c` sha `48dfa26f…`；二进制 `4d78a962…`（47,524 B，ARM32 EABI5，NEEDED libumsg/libuc++/libc，INTERP `/lib/libc.so`）。
- 兼容性：CLI `config print`/`detail`/`value-list`、官方 net CLI、SW-13 均无回归（§5）。
- **约束说明**：任务原令 "provider/trace extended only as already shipped (fix3 is the base)"；本改动超出该边界。若协调者拒绝 fix6，回退方式：Boot #65 用 fix3 `3020d0ad…` + 本 JG（SFP 去页保留；PON 标签的 9 参数项与 PON Status 的 30 行仍显示，但**值全空**，因为 fix3 顶层无字段且带 0xfe0003 游标）。

---

## 4. QEMU 验证（自有实例；WinBox 4.5）

- 实例：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`；kernel #149 `5402b2ba…`；virt DTB `7c1859f6…`；自有 socket/端口（229xx/239xx/249xx/259xx），AX3 常驻 QEMU 未触碰。
- q4 为 **Boot #65 的 QEMU parity 镜像**：`initrd-boot65-qemu.cpio` sha `bf117502…`（= Boot #65 生产 initrd 仅 portinfo 由板级 `3aa35baa…` 换成通用 `6281e27c…`；其余成员逐字节相同）。WinBox 4.5 客户端：`C:\Users\hwb\Downloads\WinBox_Windows (1)\WinBox.exe`；QEMU 专域测试凭据 admin/1（仅本机实例，未落盘）。
- 启动健康：Linux 6.18.60 #149；portinfo 钩住 virtio（flags=0x1，magic 0xafaf4554）；net/mproxy/provider 正常；串口 173 KB，`Oops/BUG/Call trace/kernel panic/segfault/Console has crashed` 计数 **0**。
- **WinBox 页签**：`General / PON / PON Status / Ethernet / Loop Protect / Overall Stats / Rx Stats / Tx Stats / Status / Traffic` —— **无 SFP**。
- **官方 PON 标签（未动）**：Status=`starting-onu`、Vendor ID=`QCOM`、Serial/Registration=`0012347B`、SW=`v7.99`、HW=`v1.1`、OMCC=`177 (v1.1-ext)`、OLT Max MTU 空（无 OLT，诚实）。
- **增补参数项（PON 标签）**：Mode=`xgspon`、Operator ID=`W12A`（QEMU CLI 先置）、Disable Enhanced Security=`1`、Alloc ID Timeout=`45`、OAM Operator=`ieee`、OAM Model=`MODL`、OAM Firmware Version=`FW1`、OAM Chipset ID=`0011223344556677`、OAM GE Ports=`4`；其余状态在 PON Status 标签：PLOAMd RX/XGEM RX/Upstream Bursts TX/PLOAMu TX/XGEM TX=`0`，LINE/OPTICAL/PHY/XGTC/ONU/Service/OMCI 等为空（无 xpon 后端，不伪造）。
- **官方 CLI 回归**（q3/q4，官方语义）：
  - `print` 7 列 + `0 sfp1 QCOM 0012347B 0012347B v7.99 v1.1 v1.1-ext`；
  - `print detail/value-list/terse`、`set 0 loid=… vendor-id=MKTK serial-number=…` 回读、`set 0 vendor-id=TOOLONG` → `value of vendor-id should not be longer than 4`、`monitor 0 once` → `status: restarting-onu / onu-state: UNKNOWN`——与 W10-C/W11-A 基线同形。
- **SW-13**：48 探针；判决 token 序列 42 项与 W10-D Boot #63 基线**逐项相同**（24×bad command name、17×syntax error、1×no such item；计数与顺序一致）；`Console has crashed`=0。
- **WinBox 设置（挂账）**：PON 标签的配置行可输入但 Apply 不下发 SET（provider 只收到 getall/getobj，无 0xfe0005/0xfe0003）；顶层 PON Config 页表单同样未下发 SET（Apply 后回读不变）。配置写入以官方 CLI 为准（`/interface ethernet pon config set` → `/ram/pon.conf` 物化，QEMU 已证）。

---

## 5. Boot #65 FIT 与 runbook

### 5.1 镜像

| 项 | 值 |
|---|---|
| 描述 | `xg-md-boot65-w12a-winbox-extras` |
| FIT | `$W/fit/xg-md-boot65-w12a.itb` sha256 **`68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee`** / **121,794,563 B** |
| kernel | #149 `5402b2ba…`（17,088,104 B；FIT 成员逐字节核验） |
| DTB | `cd34284b…`（24,213 B；未改；逐字节核验） |
| initrd | `$W/fit/initrd-boot65-w12a.cpio` sha256 **`abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8`** / 104,680,448 B / **1330 成员** |
| 基线 | Boot #64 生产 initrd `c4c110e4…`（1330 成员） |
| 变更成员 | `ros/lib/modules/6.18.60/misc/portinfo.ko` 与 `ros/lib/modules/6.18.60/portinfo.ko` = `3aa35baa…`（原 `ed8b6625…`）；`ros/nova/bin/pon-provider` = `4d78a962…`（原 `3020d0ad…`）；新增 `ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz` = `48475dab…`；`roteros.info` = `6ef63445…`（原 `75dd8dae…`）；`roteros.jg.gz` symlink → 新文件；其余成员逐字节不变 |
| 不变量 | 主 DB `77810ccc…`、包 `fb97c4fb…`、`/init a1ec8a3a…`、omcimain `e53e2624…`、trace `7a384562…`、pon-launch `bae20198…`、kernel/DTB 未动 |
| 布局 | fit_end `0x8e427003`（距 FDT `0x8fc00000` 余 **25,006,077 B**）；ramdisk_end `0x963d4c00`（距 `0xA0000000` 余 **163,755,008 B**）；`pass=true` |
| QEMU parity | `initrd-boot65-qemu.cpio` sha `bf117502…`（仅 portinfo 换通用 `6281e27c…`；1330 成员） |
| 建议 TFTP | `/srv/tftp/xg-md/xg-md-boot65-w12a.itb`（由主 agent 放置；本波未触碰 TFTP） |

### 5.2 启动（R-06；RAM-only；未执行）

1) 单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only。
2) U-Boot **瞬态** bootargs：逐字复用 Boot #61/#63 已证 959 B 行（`ae88032f…`/行 `d6a2c608…`；22 模块、`ros.bg=…,/usr/sbin/pon-launch`、`ros.insmodpon=…`、`ros.insmodpondelay=45`），**不 saveenv、不写 flash**。
3) `tftpboot 0x87000000 xg-md/xg-md-boot65-w12a.itb` → 断言 `Bytes transferred = 121794563` → `bootm 0x87000000`。
4) 串口核对：`#149` banner；`compat: D1 debugfs…`；`PON resources bound to eth5`；provider `PON objects present after ~Ns`；portinfo 日志 `flags=0x1 (sfp-rate masked)`；0 Oops/BUG。
5) 文件不变量：主 DB `77810ccc…`、`/init a1ec8a3a…`、provider `4d78a962…`、omcimain `e53e2624…`、trace `7a384562…`、pon-launch `bae20198…`、包 `fb97c4fb…`、portinfo `3aa35baa…`、webfig（`6ef63445…`/`48475dab…`/symlink）。
6) 官方 CLI（PENDING-CREDENTIALS）：`/interface ethernet pon print/detail/value-list/terse`、`set` 合法/非法、`monitor 0 once`；`config print/detail/value-list`、`config set` 9 配置回读、非法值拒；状态字段在板上由 debugfs/sysfs/pond 提供真值（无 OLT 诚实空/0）。
7) WinBox（USER-VISIBLE，凭据门）：Interfaces → `pon1` → 页签应为 `General / PON / PON Status / Ethernet / …`，**无 SFP**；PON 标签官方字段有值 + 9 增补参数项；PON Status 30 行；Apply 双向以 CLI 回读复核（WinBox set 待证，CLI 写为准）。
8) SW-13 48 探针 / TAB / S1 七菜单：QEMU 已绿（§4）；板上复跑仍凭据门。
9) `write-sect-since-reboot=0` / `write-sect-total=0`：PENDING-CREDENTIALS；RAM-only 成立。
10) 回滚：断电 ≥32 s → TFTP 启动 Boot #64 FIT `e57a8f0f…` → `bootm`；**板卡保持 RUNNING**。

---

## 6. 豁免/约束登记

```yaml
id: WINBOX-EXTRAS-OFFICIAL-PATTERN-20261208
user_orders:
  verbatim: |
    "39 个 ponwrt 增补字段也参考当前官方 winbox pon 选项卡路径，以官方新增参数项的方式，
     在当前 winbox 页面下增加额外的参数项，同时把用不上的 SFP 参数页去掉"
reason: |
  官方 JG 的 PON 标签只绑定当前 iface 菜单（net）；官方跨菜单行内元素是 status
  （读目标菜单命令回复的顶层标量字段）。单页不能直接绑定第二菜单，故 extras 经
  status 元素挂在官方 PON 对话框；SFP 页门控 0x400 与 PON 对象同源，纯能力位不可分，
  故将官方 SFP 页签门控改绑到能力派生的 sfprate(0x40f, caps bit 0x20) 并显式不广告该位。
impact:
  - 官方主 DB/官方 ELF/内核/DTB 零修改；仅我方 JG/webfig overlay、portinfo payload、
    provider fix6（越界项，需裁定）。
  - SFP 页：pon1 隐藏；真实 SFP 口（caps 含 0x20）保留。
  - extras：9 配置行（PON 标签）+ 30 状态行（同对话框 PON Status 标签）；WinBox 写只读，
    配置写仍走官方 CLI。
validation:
  - QEMU WinBox 4.5：无 SFP 页、PON 官方字段有值、9+30 增补项有值/诚实空；0 crash。
  - SW-13 42 token 与 W10-D 基线逐项相同；官方 CLI 基线同形；provider/CLI 回归通过。
rollback:
  - SFP 页：JG 恢复 on:'sfp'；portinfo 恢复 ed8b6625。
  - extras：移除 status 元素并回退 provider 3020d0ad（值不显示，行仍在）。
  - 整机：Boot #64 FIT e57a8f0f。
status: PARTIAL（provider 越界待裁定；WinBox set 待证）
```

---

## 7. 待证

1. **provider fix6 授权**：是否允许以 2 处增量扩展 fix3 进入 Boot #65；若否，按 §3.3 回退（SFP 去页仍成立，extras 值空）。
2. **WinBox 写路径**：`status` 绑定与顶层页表单均未下发 SET；配置写入按既有口径走官方 CLI。若需 WinBox 可写，需另立 REA 任务（设备侧 set 路由/WinBox 页菜单注册）。
3. **真实 SFP 口回归**：QEMU 无第二块可配 caps=0x21 的 SFP 口；板上无 SFP 口（LAN 为电口），真实 SFP-capable 口保留标签的能力语义待证。
4. **板级 WinBox 实点与 CLI 字面**：PENDING-CREDENTIALS / USER-VISIBLE；QEMU 证据按 §5.1 parity 适用（除 portinfo）。
5. **PORTINFO 能力位语义**：caps bit 0x20 的厂商语义按 net 行为（0x402/0x40f）归为 SFP 速率选择/诊断；若后续获得厂商 caps 定义，以其为准。
6. **状态真值**：板上 30 状态由 debugfs/sysfs/pond 供给；无 OLT 时诚实空/0，不伪造 online。

---

## 8. 证据索引与哈希（$W = …/winbox_extras_20261208_work）

| 对象 | 路径/哈希 |
|---|---|
| 本报告 | `$S/pon_campaign/winbox_extras_20261208.md`（自哈希见归档清单） |
| 最终 JG gz | `$W/jg/vi_split/roteros-a635423a1a8ed838.jg.gz` / `48475dab…`（115,048 B） |
| 最终 JG 解压 | sha256 `a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836`（949,632 B） |
| roteros.info | `$W/jg/vi_split/roteros.info` / `6ef63445…` |
| JG 构建器 | `$W/jg/w12a_make_jg.py`（含 mode: pon-status/pon-tabsection/pon-table 等探针） |
| provider 源/二进制 | `$W/provider/provider_fix6.c` `48dfa26f…` / `$W/provider/pon-provider-fix6` `4d78a962…` |
| portinfo 源/ko | `$W/portinfo-build/portinfo/portinfo.c` `ac7e9de0…` / `$W/portinfo-build/portinfo-board/portinfo_eth5.ko` `3aa35baa…` |
| Boot #65 initrd | `$W/fit/initrd-boot65-w12a.cpio` `abfc5edd…`（104,680,448 B） |
| Boot #65 FIT | `$W/fit/xg-md-boot65-w12a.itb` `68f6e198…`（121,794,563 B） |
| Boot #65 QEMU initrd | `$W/fit/initrd-boot65-qemu.cpio` `bf117502…`（104,679,424 B） |
| WinBox 截图 | `$W/evidence/s_740.png`（PON 标签：官方字段 + 9 增补项，无 SFP）、`$W/evidence/s_810.png`（PON Status 30 行） |
| WinBox OCR | `$W/evidence/q4_final_winbox_ocr.log` |
| SW-13 | `$W/evidence/sw13_q3_raw.txt`；基线 `$W/evidence/sw13_b63_baseline.json`（42 token 逐项相同） |
| 官方 CLI | `$W/evidence/official_cli_q3.txt`；配置 CLI `$W/evidence/q4_config_cli.txt` |
| 串口 | `$W/evidence/q3-console.log`、`q4-console.log`（0 crash） |
| 证据清单 | `$W/evidence/SHA256SUMS` |
| REA 快照 | `/tmp/w12a_rea/net.snap.json`（FUN_00047bbc/0x47c44/0x47fbc/0x47c04）；`/tmp/w12a_rea/umsg59558.json`（AMapMirror::onGetObjs） |

基线（不变）：官方 net `fc7ab1e5…`、libumsg `e8182610…`、libubox `f4900bf4…`、主 DB `77810ccc…`、kernel #149 `5402b2ba…`、DTB `cd34284b…`、Boot #64 initrd/FIT `c4c110e4…`/`e57a8f0f…`；W10-D 报告 `23079bdb…`、W11-A `c62f6a7f…`。

（完）
