# W13-A — WinBox 固定参数下拉化 + PON 配置页 Apply 真实 SET（官方机制 + 自有 QEMU + Boot #66）

- 波次：W13-A（2026-12-08）；范围：服务端 REA + 实现 + 自有 QEMU（WinBox 4.5）+ Boot #66 FIT；未上板、未 git、未触碰 TFTP/继电器/串口/板级锁，AX3 常驻 QEMU 未触碰。
- 交付根：`$S/pon_campaign/winbox_apply_20261208.md`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 工作目录：`$W = $S/pon_campaign/winbox_apply_20261208_work`
- 基线：Boot #65（生产 initrd `abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8`，FIT `68f6e198…`）；kernel #149 `5402b2ba…`、DTB `cd34284b…` 未变。
- 用户令（逐字要点）：**“把固定的参数配置项按照官方实现方式做成下拉选择的，比如 mode 配置项，核查下这次补充的所有配置项，都按照这一规则处理，另外 winbox 的 pon 配置页 apply 按钮也要真实的按照 routeros 官方逻辑处理”**。

---

## 0. 判定

**WINBOX-APPLY-READY（QEMU 口径，Boot #66 镜像已生成）**，带两项需裁定/挂账：

1. **固定值参数下拉（PASS）**：Mode（7 值含空）、OAM Operator（ieee/ctc）、Disable Enhanced Security（空/0/1）三项以官方 JG 值列表机制渲染为下拉；选中 → Apply → provider 收到 `0xfe0003` SET → `/ram/pon.conf`/CLI 回读更新。其余 6 项按字段性质使用文本控件（见 §3）。
2. **Apply 真实 SET（PASS）**：PON Config 页（官方 `type:'map'` 编辑对话框）Apply 已真实下发 SET 并经 provider 物化；此前 W12-A 的“只读 status 绑定不下发 SET”问题闭环。
3. **provider fix9（需裁定，类似 fix6）**：为打通 WinBox→provider 的 SET 路由与字段解析，provider 在 fix6 之上做了 3 处最小增量（§4.2）：① 首个 getall 时重发 AMap 对象注册（根因修复）；② SET 字段优先取真实 id（0x1f0/…）而非 getall 镜像中的旧 0xfe01xx 值；③ `/ram/pon-set.bin` SET 原始落盘（诊断证据）。**超出“只按已发货版本扩展”的边界，需协调者/用户裁定**；回退方案见 §6.4。
4. **CLI value-list 增量（登记，非本轮目标失败）**：官方 .mem 枚举值列表机制已 REA 查明（§2.2），但本轮未把 `config` 包描述符改成枚举类型——CLI 解析器仍接受任意字符串，非法值由 provider 拒绝（不落盘、不回显错误）。原因与影响见 §7。
5. **板级 WinBox 实点、板上 CLI 字面、write-sect**：沿用 PENDING-CREDENTIALS/USER-VISIBLE；QEMU 机器证据按 §6.2 parity 适用。

---

## 1. 一句话结论

官方 WinBox 的下拉来自 JG 字段的 `values:{type:'static',map:[…]}` 声明（官方字符串字段样例：APN/Chain/Jump Target）；官方编辑器 Apply 的 SET 构造在 libumsg 内按“handler 路径解码 + 对象 id + 变更字段”生成（`FUN_0007be60`，cmd `0xfe0003`）。我们的 PON Config 页此前不下发 SET 的根因是**对象未被 mproxy AMap 注册**（provider 启动早于 mproxy 就绪，唯一一次 publish 丢失），客户端把 Apply 当作本地动作；在首个 getall 时补发注册后 SET 到达 provider，再修正 SET 解析的字段优先级后落盘闭环。

---

## 2. REA 结论（官方二进制/官方数据）

工具：REA 6.10.1 + Ghidra 12.2（服务器侧，ARM32）；对象：`libumsg.so e8182610…`、`parser 7d5843e0…`、官方主库 `1073741824.mem 77810ccc…`、官方 JG `roteros-570de9d592d71b24.jg.gz 95d80d1f…`（解压 947,187 B）。

### 2.1 JG 枚举/下拉的官方语义

- 官方 JG 元素类型统计：`enm` 1190 个、`defenum` 66 个；`enm` 的 id 前缀全部为 `u`（数值，1080 个）或 `b`（位，15 个），**没有 s 前缀**——官方枚举是数值字段。
- 官方静态值列表两种写法（均有官方样例）：
  - 对象：`{name:'Netmask',type:'enm',id:'ua',values:{type:'static',map:{255:'255.0.0.0 (/8)',…}}}`；
  - 数组：`{name:'Protocol',type:'enm',id:'u321',values:{type:'static',map:['any','802.11','nstreme','nv2']}}`；
  - 空值样例：Quick Set `{name:'Mode',type:'enm',id:'u1',compact:1,radio:1,values:{type:'static',map:['','Router','Bridge']}}`。
- 官方**字符串字段**的值列表写法：`type:'string'` + `values`（官方为 dynamic）——`APN s385 values:{type:'dynamic',path:[120,104]}`、防火墙 `Chain s14 values:{type:'dynamic',path:[20,30]}`、`Jump Target s15`。QEMU 实测（本波）：把 `values:{type:'static',map:[…]}` 用于 `type:'string'` 的 s 前缀字段，WinBox 4.5 渲染为**带箭头的下拉框**，选项集合与声明逐项一致，选中值以字符串回传。→ **下拉的官方充分声明是 JG 的 values**；WinBox 不读取 .mem 值列表。
- **关于“官方第 41 信号”**：现有证据（JG 中每个可编辑枚举都带 values；WinBox 仅从会话获取 JG 数据；QEMU 中仅 JG 声明即可渲染并提交）支持“**WinBox 下拉渲染的唯一声明来源是 JG values**，console .mem 值列表只服务 CLI 补全/校验（§2.2）”，未观察到 schema 声明向 WinBox 自动派发的路径。因此本波把“同一声明”落在 JG（CLI 与 WinBox 使用同一组官方字符串值），CLI 值列表增量另记 §7。
- 实测踩坑：`map` 的对象形式**只接受数值键**；字符串键（如 `{gpon:'gpon'}`）会使 WinBox 4.5 在登录阶段拒绝 JG（连接对话框停留/失败），Node `vm` 语法校验仍通过——说明客户端 JG 求值器对键类型有约束。数组形式 `['','gpon',…]` 合法但键为 0..N，字符串值无法回显（下拉空白），故字符串枚举选“string+static 数组 + 值即键”的组合时须用值列表数组仅作**选项集合**、字段值仍为字符串（QEMU 已验证选中/回显/提交）。
- **空值项（重要实测）**：WinBox 4.5 的枚举控件**不渲染空字符串选项**。两种构造均验证：① string+values（数组含 `''`）下拉只显示 6 个非空值；② 官方数值枚举构造（u-id + `map:['',…]`，临时探针 u1800/u1801/u1802）下拉同样不显示空项（选项按字母序，空项不可选）。官方页面佐证：Quick Set 的官方 `Mode` 枚举 `map:['','Router','Bridge']`（`radio:1`）在 WinBox 4.5 中只渲染 `Router/Bridge` 两个 radio，无空选项。→ “空”是**默认/未设置态**，官方 UI 不提供空选项；CLI `config set mode=` 仍可置空。该行为与官方一致，非我方缺陷。
- `defenum` 只出现在 union/autoset 子元素（官方样例 `{type:'defenum',defid:0,defname:'auto',values:{type:'dynamic',path:[88,22]}}`），不是独立下拉控件。

### 2.2 官方 .mem 枚举/值列表声明（CLI 侧机制）

主库描述符类型字（descriptor +0x00 的类指针，均为主库内 VA）：

| 类 VA | 语义 | 样例 |
|---|---|---|
| `0x40200f40` | 枚举字符串类型 | `arp`、`protocol-mode`、`frame-types`、`ether-type` |
| `0x40203200` | 普通字符串 | `name`、`loid` |
| `0x40202c48` | 数值 | `mtu`、`pvid` |
| `0x40202710` | 布尔 | `vlan-filtering`、`fast-forward` |

枚举描述符的**值列表**挂在描述符尾部（描述符 0x38 字节）：
- `+0x20` = 值对象指针向量 begin；`+0x24` = 向量字节长度（单个值对象时=4）；`+0x28` = end（begin+4）。
- 向量内容为 1 个指针 → **值对象**（0x18 字节）：`{0x4020023c, 0, 属性描述符 VA, help VA, 值名表 VA, 表字节长度}`。
- 值名表项 12 字节：`{u32 code, u32 0, 名项 VA}`；名项 12 字节：`{0x108, 名字符串 VA, 描述字符串 VA}`。
- 实例：`/interface ethernet speed` 描述符 `0x4007f2d0` → 向量 `0x40112390` → 值对象 `0x40172478` → 表 `0x4019f53c`，长度 `0x174`=372=31 项（31 个速率名）；`protocol-mode` 描述符 `0x4007d364` → 值对象 `0x40171760` → 表 `0x4019e768`，长度 `0x30`=48=4 项（none/rstp/stp/mstp，已逐项核对）。
- 解析器 `parser`：值列表解析 `FUN_0006ef14`（“input does not match any value of %n”/“ambiguous value…”字符串 @0xc23b7/0xc23dc，Ghidra VA），按描述符 `+0x20/+0x24` 遍历值对象并调用其 vtable `+0x20` 匹配方法。→ CLI 的“值列表/前缀匹配/非法值拒绝”由 .mem 描述符类型决定，与 JG 下拉同源（同一组值名表），但 WinBox 只消费 JG。

### 2.3 菜单程序/对象路径编码与 W10-A HDinf 补丁错位（关键修复）

- 官方 HDinf 64 位 id（libumsg `HDINF_BASE 0x872d8`，stride 0x38）编码：`((program+1)<<8 | (menu_index+1)) << 16`。实例：`/ip/address` `0x15020000`（program 20→0x15，JG path[1] 1→+1=2）、`/interface/list` `0x155b0000`（JG 90→0x5b）、`/interface/list/member` `0x155c0000`、`/system/identity` `0x19020000`。
- 解码器：libumsg `FUN_0006ef7c`（按 dword 非零字节数决定分量个数）+ `FUN_00075b68`（按 `id>>24`/`u16@6`/`id>>8` 等逐项减 1）还原为 `[program, menu_index]` 路径。`/ip/address` 解为 `[20,1]`，与 JG path 完全一致。
- **W10-A 的 trace.so HDinf 补丁写了 `((108+1)<<8)|0 = 0x6D00`，少了左移 16 位且 object 未 +1**；按官方解码会得到 `[255,255]`（错误路径）。本波修正为 `(((108+1)<<8)|1)<<16 = 0x6D010000`（`trace_fix.c`，sha `f80ce106…`；`-nostdlib` 构建，`trace_fix_nostd.so` sha `fbd6e72b…`，6,084 B；NEEDED 无 ld-linux，与官方 trace.so 的加载方式对齐）。
- QEMU 实测：修复前内存表值 `0x00006d00`；修复后 loader/mproxy 均为 `0x6d010000`（`wp13a_hdfix` 探针输出 “already 6d010000”）。

### 2.4 WinBox Apply 的 SET 构造与路由

- 客户端 set 构造 `libumsg FUN_0007be60`：从对象句柄解码目标路径写入 `0xff0001`；`0xfe000c`=标志；`param_3==-1` 时 cmd `0xfe000e`（settings 单对象），否则 cmd `0xfe0003` + `0xfe0001`=对象 id；经 `Handler::exchangeMessage` 发出。
- `AMapMirror` 刷新 `0x59734`（getall + `0xfe0003` 分页游标）、`onGetObjs 0x59558`（读 `0xfe0002`/`0xfe0001`/`0xfe0013`）；mproxy 对象注册 `libubox AMap::cmdAddObj 0x185c8`（校验 `0xff001e` 类型、解析 `0xfe0026` payload、通知订阅者）。
- 结论：Apply 不是“页面上有字段就发 SET”；客户端按对象的 handler 路径与 AMap 注册关系构造/路由。provider 启动时的唯一一次 publish 若早于 mproxy 就绪会丢失，客户端随后只能直连 getall（页面可见），但 Apply 变成无目标 local 动作（绿 OK、值回退）——与本波观察完全一致。
- **修复**：provider 在首个 `0xfe0004`（客户端已连上、mproxy 必已就绪）补发一次 AMap 注册。QEMU 对照：fix7（对象类型 0，无补发）无 SET；fix8（补发）SET 到达（`set fields=0x20`）；fix9（补发+字段优先级）SET 到达且落盘。

### 2.5 实测 WinBox SET 消息形状（`/ram/pon-set.bin`，743 B，QEMU qf）

- 顶层变更字段：`0x1f0` 类型 `0x21`（字符串）长度 4 `"gpon"`（仅变更字段）。
- 随后是 `0xfe0026` 嵌套 message（0x24b 字节）= 上一次 getall 的 props 镜像，内含 `0xfe0100..`/`0x1f0..`/状态字段的**旧值**（例如 `0x1f0` 空串在镜像末尾）。
- 因此 provider 必须先取真实 id（`0x1f0/…`）再退回 `0xfe0100+i` 别名；否则被镜像里的旧空值覆盖（fix8 的行为，CLI 回读为空的根因）。
- 数值枚举探针（u1800）实测：SET 中字段 `0x1800` 为 flat 类型 **0x09**（单字节索引，值为 map 下标 1=gpon），非 0x21 字符串；fix10 的 `flat_find_small` 同时接受 0x09/0x25，为官方数值枚举构造的交叉证据。

---

## 3. 9 个配置字段控制类型终表

| # | field id | 名称 | 性质 | 最终控件（官方机制） | 依据/实测 |
|---|---|---|---|---|---|
| 1 | 0x1f0 | mode | 枚举 7 值（含空） | **下拉**：`type:'string'` + `values:{type:'static',map:['','gpon','xgpon','xgspon','epon-1g','epon-10g-1g','epon-10g-10g']}`；客户端渲染 6 个非空项，空=默认/未选态（与官方 Quick Set Mode 行为一致；CLI 可置空） | 官方 string+values 机制；QEMU 下拉选项与提交验证 |
| 2 | 0x1fd | oam-operator | 枚举 2 值 | **下拉**：`map:['ieee','ctc']` | 同上；QEMU 选 ctc→CLI ctc |
| 3 | 0x1fb | disable-enhanced-security | 布尔 0/1（含空） | **下拉**：`map:['','0','1']`（官方值列表形式；WinBox 布尔 checkbox 仅绑定 b 位/二进制字段，s 前缀字符串字段无法回显/提交） | 官方“checkbox/list”之 list 分支；QEMU 选 0→CLI 0 |
| 4 | 0x1fc | alloc-id-timeout | 数值（秒，0=unlimited） | 文本（字符串数值，页内校验提示由客户端 min/max 不适用；provider 校验 0..86400） | 官方 number 控件绑定 u 前缀/二进制值，s 前缀字符串字段显示为默认值；为避免改变已证 CLI/provider 字符串契约，保留文本 |
| 5 | 0x207 | oam-ge-ports | 数值 1..64 | 文本（provider 校验 1..64） | 同上；QEMU 改 8→CLI 8 |
| 6 | 0x1f9 | operator-id | 自由文本 | 文本 `type:'string'` | QEMU 回显/提交 |
| 7 | 0x201 | oam-model | 文本 ≤4B | 文本 | 同上 |
| 8 | 0x205 | oam-firmware-version | 文本 ≤127 | 文本 | 同上 |
| 9 | 0x206 | oam-chipset-id | 8B/16 hex 文本 | 文本 | 同上 |

审计说明：
- 固定值项（1/2/3）全部下拉，规则一致；自由文本/数值项不套用下拉（用户令针对“固定的参数配置项”）。
- **数值枚举对照（未出货）**：按官方 `u` 前缀枚举 + `map:['',…]` 构造了 u1800(模式)/u1801(OAM Operator)/u1802(Disable) 探针，并实现 provider 数值别名（fix10，双向映射）；QEMU 验证显示值与提交均正常，但 UI 结果与 string+values 相同（空项仍不显示、选项按字母序），且需要额外 provider 面。为保持 provider 最小改动（本波仅 fix9），最终镜像采用 string+values 构造；fix10/JG v13b 仅作官方机制交叉证据留档（`provider_fix10.c`、`jg_v13b/`、`fit66/xg-md-boot66b.itb`）。
- 第 3 项优先尝试官方 `type:'bool'` checkbox：QEMU 实测在 s 前缀字符串字段上不能回显 "1"、点击不改变表单状态（控件期望 b 位）。改官方值列表 list 后显示/提交均正确。
- 第 4/5 项优先尝试官方 `type:'number'`：QEMU 实测在 s 前缀字符串字段上显示 0/1 默认而非 45/4，编辑后校验与 wire 类型都不兼容既有字符串契约（Provider fix6/CLI 均按字符串 `0x21` 编解码）。保留文本是保持“同一 provider 契约 + 官方 CLI 语义”的最小方案；如需数值微调控件，建议后续波次给 provider 增加数值别名（u 前缀）并单测 wire 类型，属**待证/后续**。

---

## 4. 实现

### 4.1 trace.so：HDinf 菜单 id 修正（见 §2.3）

- 源：`trace_w10a.c` 一行改为 `hd[0x24/4] = ((((PON_PROGRAM_ID + 1) << 8) | 1) << 16)`；`-nostdlib` 共享库构建（避免 ld-linux-armhf 依赖，与官方 trace.so 的 NEEDED 对齐）。
- 产物：`trace_fix_nostd.so` sha256 `fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88`，6,084 B。
- 说明：属既有 `RUNTIME-PATCH-SCOPE-20261207` 的 PRinf/HDinf RAM 表补丁范围（修正编码错误，非新增面）。

### 4.2 provider fix9（fix6 + 3 处最小增量；需裁定）

1. **首个 getall 补发 AMap 注册**（`pon_handle_cmd` 内 `republished` 一次性标志调用 `publish_pon_object`）：修复启动 publish 丢失导致 Apply 无目标（根因）。
2. **SET 字段优先级**：`pon_apply_flat` 先查真实 id（`0x1f0/0x1f9/…`），再退回 `0xfe0100+i` 旧别名；避免被 `0xfe0026` 镜像中的旧空值覆盖。
3. **`/ram/pon-set.bin`**：SET flatten 原始字节落盘（诊断证据；743 B 实测）。
- 源：`provider_fix9.c` sha256 `69433718c797250a8185583a5931e204403e8fa551b6909ecfe0d66fcd33ab20`；二进制 `pon-provider-fix9` sha256 `2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20`，47,632 B，ARM32 EABI5 EXEC，NEEDED libumsg/libuc++/libc，INTERP `/lib/libc.so`。
- 附带：对象 `0xff001e` 类型取 0（与 JG path[1] 的官方语义一致；fix7 起）。其必要性未单独隔离（与补发同轮验证），如实登记。
- 兼容性：CLI `config print/detail/set`、官方 `pon print/detail/monitor` 无回归（§5）；非法值仍拒（§5.4）。

### 4.3 JG v13a（官方格式数据）

- 基线：W12-A 最终 JG `roteros-a635423a1a8ed838.jg.gz`（`48475dab…`，含 `SFP tab on:'sfprate'` 与官方 PON 选项卡的 `status` 39 字段绑定）。
- 变更：在 `Interfaces.c` 末尾（`LTE eSIM` 之前）**唯一一处插入 840 B** 的 PON Config 页：
  `{name:'PON Config',title:'PON Config',type:'map',path:[108,0],nameval:'Mode',autostart:1,nonaddable:1,autorefresh:1000,c:[Line tab + 9 字段（§3）]}`。
- 差异证明：与 W12-A 基线的公共前缀 301,442 B + 公共后缀 648,190 B 完全逐字节相同（949,632 + 840 = 950,472 B）；官方 PON 页/SFP 门控/PON Status 区域零改动。
- 产物：解压 sha256 `a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521`（950,472 B）；gz `roteros-a9120fe72c49ccc5.jg.gz` sha256 `ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b`（115,241 B）；`roteros.info` sha256 `a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a`（unique/size 950472）。

---

## 5. QEMU 验证（自有实例 qf；WinBox 4.5；QEMU 专域凭据 admin/1）

实例：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`；kernel #149 `5402b2ba…`；virt DTB `7c1859f6…`；initrd = **Boot #66 QEMU parity** `initrd-boot66-qemu.cpio`（sha `b3fb1128…`，仅 portinfo 为通用 `6281e27c…`）；自有端口 349xx，AX3 常驻 QEMU 未触碰。

### 5.1 启动/健康

- `Linux 6.18.60 #149`；loader/mproxy/pon-provider 常驻；`lsmod` 37 行（含依赖）；loadavg 0.03。
- `/ros/ram/pon-table.log`：两组 `w10a-table: PRinf/HDinf patched`（loader+mproxy）。
- provider：`hasHandler0=0x1`、publish 全链、`PON objects absent at start; acquire deferred`、首个 getall 时 `republish on first getall` + 二次 publish；诚实 no-OLT（`waiting-for-link-up`/计数 0）。
- 崩溃扫描：串口 `Oops|BUG:|Call trace|kernel panic|segfault|Console has crashed` 计数 **0**。
- 件哈希：`/ros/trace.so fbd6e72b…`、`/ros/nova/bin/pon-provider 2c84ce8f…`、`/ros/home/web/webfig/roteros-a9120…jg.gz ed8a5edc…`、`roteros.info a1946fa2…`、symlink 指向正确；`/ram/gum.list` 唯一/大小同步。

### 5.2 WinBox：下拉 + Apply 真实 SET（逐项）

| 操作 | 结果 | 证据 |
|---|---|---|
| Interfaces → PON Config 页 | 页签出现；编辑框 9 行，值来自 provider（Mode=gpon、Operator ID=W13A、Disable=1、Alloc=45、OAM Operator=ieee、Model=MODL、FW=FW1、Chipset=0011…、GE=4） | `qf_mode2_01_form.png` |
| Mode 下拉 | 选项恰为 `gpon/xgpon/xgspon/epon-1g/epon-10g-1g/epon-10g-10g`（6 个非空官方值；空=默认/未选态，客户端不渲染空标签——官方 Quick Set Mode `map:['','Router','Bridge']` 同样只显示 Router/Bridge）；选 gpon → Apply → provider `cmd=0xfe0003` → CLI `mode="gpon"` | `qf_mode2_02_list.png`、`qf_mode2_04_after.png`、provider 日志 `set fields`+CLI 回读 |
| OAM Operator 下拉 | 选项 ieee/ctc；选 ctc → Apply → CLI `oam-operator="ctc"` | `qf_oam_02_list.png`、`qf_oam_04_after.png` |
| Disable Enhanced Security 下拉 | 选项 空/0/1；选 0 → Apply → CLI `disable-enhanced-security="0"` | `qf_dis_02_list.png`、`qf_dis_04_after.png` |
| Alloc ID Timeout（文本） | 45→60 → Apply → CLI `alloc-id-timeout="60"` | `qf_text_01.png`/`qf_text_02.png` |
| OAM GE Ports（文本） | 4→8 → Apply → CLI `oam-ge-ports="8"` | 同上 |
| 汇总 | 官方 PON 选项卡只读镜面同步显示最终值：Mode gpon / Operator W13A / Disable 0 / Alloc 60 / OAM Operator ctc / Model MODL / FW FW1 / Chipset 0011223344556677 / GE 8 | `offpon_pon.png` |
| provider 侧 | `handle cmd=0xfe0003` ×N、`set fields=0x21`、`apply (direct driver)`；非法 `mode=bad` 被拒（`rejected field=0xfe0100 / value=bad`） | `/ros/ram/pon-provider.log`、`/ram/pon-set.bin` |

### 5.3 官方 PON 页 / PON Status / SFP（Boot #66 JG）

- 接口 `sfp1` 对话框页签：`General / PON / PON Status / Ethernet / Loop Protect / Overall Stats / Rx Stats / Tx Stats / Status / Traffic` —— **无 SFP**。
- PON 标签：官方字段原样（Status=starting-onu、Vendor ID=QCOM、Serial/Registration=0012347B、SW=v7.99、HW=v1.1、OMCC=177 (v1.1-ext)、OLT Max MTU 空=诚实无 OLT）+ 9 个增补配置行（值见 §5.2 汇总）。
- PON Status 标签：30 个只读状态/计数行（Line State…GEM IWTP Count；计数 0/状态空=诚实无 OLT）。
- SFP 标签门控仍为官方 `{name:'SFP',type:'tab',on:'sfprate'}`（全 JG 唯一一处 `on:'sfprate'`，`on:'sfp'` 0 处）。
- 证据：`offdlg5_02_dialog.png`（页签栏）、`offpon_pon.png`（PON 行）、`offtabs_status.png`（PON Status 行）。

### 5.4 官方 CLI 基线与非法值

- `/interface ethernet pon print`：7 列 + `0 sfp1 QCOM 0012347B 0012347B v7.99 v1.1 v1.1-ext`。
- `print detail` / `monitor 0 once`：`status: starting-onu / onu-state: UNKNOWN`（诚实非 online）。
- `/interface ethernet pon config print detail`：39 字段全量显示；`set numbers=0 mode=… operator-id=…` 后回读一致。
- 非法 `set numbers=0 mode=bad`：解析器接受，provider 拒绝（不落盘、无值变更）；CLI 不显示官方 “input does not match any value” 错误（见 §7 增量）。
- 完整 transcript：`evidence/cli_final_qf.txt`。

### 5.5 SW-13 与回归

- SW-13：48 条（1 对照 + 40 探针 + 7 S1）；判决 token 序列 42 项与 W12-A/W10-D 基线逐项相同：**24×bad command name、17×syntax error、1×no such item**；6 个 S1 空表；`Console has crashed`=0。
- 产物：`sw13/qf66_matrix.json`、`sw13/qf66_matrix_raw.txt`、`sw13/matrix.log`。
- 官方主库、内核、DTB、portinfo、包、omcimain 等未改（仅 trace/provider/JG/roteros.info 四类我方资产变化）。

---

## 6. Boot #66 FIT 与 runbook

### 6.1 镜像

| 项 | 值 |
|---|---|
| 描述 | `xg-md-boot66-w13a-winbox-apply` |
| FIT | `$W/fit66/xg-md-boot66-w13a.itb` sha256 **`f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d`** / **121,909,675 B** |
| kernel | #149 `5402b2ba…`（17,088,104 B；FIT 成员逐字节核验） |
| DTB | `cd34284b…`（24,213 B；未改；逐字节核验） |
| initrd（生产） | `$W/fit66/initrd-boot66-v13a.cpio` sha256 **`5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156`** / 104,795,560 B / **1332 成员** |
| initrd（QEMU parity） | `$W/fit66/initrd-boot66-qemu.cpio` sha256 **`b3fb11281c255f047f781f1bf48ef809bd6c1c144c9f7b62ba643c57c0b79445`** / 104,794,800 B（仅 portinfo 换通用 `6281e27c…`） |
| 基线 | Boot #65 生产 initrd `abfc5edd…`（104,680,448 B，1331 成员） |
| 变更成员 | `ros/trace.so`=`fbd6e72b…`（原 `7a384562…`）；`ros/nova/bin/pon-provider`=`2c84ce8f…`（原 `4d78a962…`）；`ros/home/web/webfig/roteros.info`=`a1946fa2…`（原 `6ef63445…`）；新增 `ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz`=`ed8a5edc…`；`roteros.jg.gz` symlink → 新文件；其余成员逐字节不变（W12-A 的 `roteros-a635…jg.gz` 保留未引用） |
| 不变量 | 主 DB `77810ccc…`、包 `fb97c4fb…`、`/init a1ec8a3a…`、omcimain `e53e2624…`、trace 外的官方 ELF、portinfo `3aa35baa…`、kernel/DTB 未动 |
| 布局 | fit_end `0x8e4431ab`（距 FDT `0x8fc00000` 余 **24,890,965 B**）；ramdisk_end `0x963f0da8`（距 `0xA0000000` 余 **163,639,896 B**）；`pass=true` |
| 建议 TFTP | `/srv/tftp/xg-md/xg-md-boot66-w13a.itb`（由主 agent 放置；本波未触碰 TFTP） |

### 6.2 启动（R-06；RAM-only；未执行）

1) 单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only。
2) U-Boot **瞬态** bootargs：逐字复用 Boot #61/#63 已证 959 B 行（`ae88032f…`/行 `d6a2c608…`；22 模块、`ros.bg=…,/usr/sbin/pon-launch`、`ros.insmodpon=…`、`ros.insmodpondelay=45`），**不 saveenv、不写 flash**。
3) `tftpboot 0x87000000 xg-md/xg-md-boot66-w13a.itb` → 断言 `Bytes transferred = 121909675` → `bootm 0x87000000`。
4) 串口核对：`#149` banner；`compat: D1 debugfs…`；`PON resources bound to eth5`；provider `republish on first getall`；portinfo 日志 `flags=0x1 (sfp-rate masked)`；0 Oops/BUG。
5) 文件不变量：主 DB `77810ccc…`、`/init a1ec8a3a…`、trace `fbd6e72b…`、provider `2c84ce8f…`、omcimain `e53e2624…`、pon-launch `bae20198…`、包 `fb97c4fb…`、portinfo `3aa35baa…`、webfig（`a1946fa2…`/`ed8a5edc…`/symlink）。
6) 官方 CLI（PENDING-CREDENTIALS）：`/interface ethernet pon print/detail/value-list/terse`、`set` 合法/非法、`monitor 0 once`；`config print/detail/value-list`、`config set` 9 配置回读、非法值不落盘。
7) WinBox（USER-VISIBLE）：Interfaces → `pon1` → 页签 `General / PON / PON Status / Ethernet / …`，**无 SFP**；PON 标签官方字段 + 9 增补项；PON Status 30 行；Interfaces → **PON Config** 页 → 编辑行 → 下拉选择/文本修改 → **Apply** → CLI/`/ram/pon.conf` 回读变化（与 QEMU §5.2 同法）。
8) SW-13 48 探针 / TAB / S1 七菜单：QEMU 已绿（§5.5）。
9) `write-sect-since-reboot=0` / `write-sect-total=0`：PENDING-CREDENTIALS；RAM-only 成立。
10) 回滚：断电 ≥32 s → TFTP 启动 Boot #65 FIT `68f6e198…` → `bootm`；**板卡保持 RUNNING**。

### 6.3 板上 WinBox 验收要点

- PON Config 页三处下拉：Mode 7 项（首项空）、OAM Operator 2 项、Disable 3 项；选项集合与 §3 完全一致。
- 任一改动 → Apply → 官方 CLI `config print detail` 回读变化；再打开页面回显新值。
- 非法值无法经下拉注入；CLI 强制非法值不落盘（provider 拒绝）。
- 官方 PON 页/SFP/PON Status 三态与 QEMU §5.3 一致。

### 6.4 provider fix9 回退（若裁定拒绝）

- 回退为 fix6 `4d78a962…`（Boot #65 件）：JG 下拉仍渲染，但 Apply 不下发 SET（W12-A 只读态），PON Config 页恢复“仅显示”语义；其余（SFP 去页、PON Status、官方页）不变。
- 回退操作：Boot #66 生产 initrd 只把 `ros/nova/bin/pon-provider` 换回 fix6，重建 FIT；无需改 JG/trace。

---

## 7. CLI value-list 增量说明（有意差异）

- 官方 .mem 枚举值列表机制见 §2.2；本轮 `config` 子菜单的 9 个描述符**保持普通字符串类型**（未加 `0x40200f40` 类与值名表）。
- 行为差异：CLI `config set mode=bad` 不报官方 “input does not match any value of mode”，而是经 parser 下发、provider 校验拒绝（值不变）。WinBox 侧不受影响（下拉从 JG values 生成，无法选非法值）。
- 原因：① provider 契约（官方 PON 字段 5000/5001/5002/5100–5109）与 CLI 既有字符串 `0x21` 编解码已证；② .mem 值列表类型会改变 parser 的取值/编码路径（值对象→code 还是字符串）需单独 QEMU 归零测试；③ 用户令核心是 WinBox 下拉 + Apply，本轮先保证该目标与既有 CLI 契约零回归。
- 建议后续波次：以 `config` 包为试样，按 §2.2 构建枚举描述符+值名表，单测 `config set mode=…` 的 wire 类型与 `value-list`/`?` 渲染；若 parser 发字符串则直接落地，若发 code 则在 provider 增加 code↔字符串映射并回归本报告 §5。

---

## 8. 豁免/约束登记

```yaml
id: WINBOX-APPLY-OFFICIAL-MECHANISM-20261208
user_orders:
  verbatim: |
    "把固定的参数配置项按照官方实现方式做成下拉选择的，比如 mode 配置项，核查下这次补充的所有配置项，
     都按照这一规则处理，另外 winbox 的 pon 配置页 apply 按钮也要真实的按照 routeros 官方逻辑处理"
reason: |
  - 下拉：官方 WinBox 对字符串字段的唯一值列表机制是 JG 的 values 声明（官方 APN/Chain/Jump Target 同型），
    故 9 字段按性质分别使用 string+static values（固定值）与 string（自由文本/数值字符串）。
  - Apply：官方 SET 构造/路由依赖 handler 路径与 AMap 注册（REA FUN_0007be60/FUN_0006ef7c/FUN_00075b68、
    libubox cmdAddObj 0x185c8）；根因为 provider 启动 publish 丢失，补发后即恢复。
  - trace.so HDinf id 编码修正：W10-A 值少了 <<16 与 object+1，按官方 HDinf 样例（/ip/address 0x15020000 等）修正。
impact:
  - 官方主 DB/官方 ELF/内核/DTB 零修改；仅我方 JG/webfig overlay、trace.so、provider fix9（越界项，需裁定）。
  - PON Config 页新增（Interfaces 类型页签最后一项）；官方 PON 页/PON Status/SFP 门控不变。
  - CLI 值列表：本轮保持字符串描述符（增量登记，见 §7）。
validation:
  - QEMU WinBox 4.5：3 下拉 + 6 文本；Apply→provider SET→CLI 回读闭环；SFP 无页；PON Status 30 行；0 crash。
  - SW-13 42 token 与 W10-D/W12-A 基线逐项相同；官方 CLI print/detail/monitor 同形。
rollback:
  - provider：换回 fix6 4d78a962（Apply 转只读，其余不变）。
  - JG：恢复 W12-A 最终 JG 48475dab；trace：恢复 7a384562。
  - 整机：Boot #65 FIT 68f6e198。
status: PARTIAL（provider fix9 越界待裁定；CLI value-list 增量登记；板级实点为凭据门）
```

---

## 9. 待证

1. **provider fix9 裁定**：是否接受 3 处增量（补发注册/字段优先级/SET 落盘）进入 Boot #66。回退见 §6.4。
2. **对象类型 0 的必要性**：fix7 起 `0xff001e=0` 与官方 path[1] 语义一致，但未与“类型 108 + 补发”组合单独对照；如实登记。
3. **空枚举项**：WinBox 4.5 对 string+values 与官方 u 枚举两种构造均不显示空字符串选项（官方 Quick Set Mode 同）；空值只能经 CLI/默认态表达。若用户要求界面可选“空”，属客户端能力之外，需另立方案（如专用清空动作）。
4. **数值控件（可选）**：如需官方 number 微调控件，需 provider 数值别名 + wire 类型单测；本轮保留文本，且 fix10 数值枚举探针已验证 u 别名双向可行（未出货）。
5. **CLI value-list**：见 §7；需要在 parser 值列表类型上做一次专门的 QEMU 归零。
6. **板级 WinBox 实点与 CLI 字面**：PENDING-CREDENTIALS / USER-VISIBLE；QEMU 证据按 §6.1 parity 适用（除 portinfo）。
7. **真实 SFP 口回归**：QEMU 无第二块可配 caps=0x21 的 SFP 口；能力语义待板证（沿用 W12-A 挂账）。
8. **状态真值**：板上 30 状态由 debugfs/sysfs/pond 供给；无 OLT 诚实空/0。

---

## 10. 证据索引与哈希

`$W = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/winbox_apply_20261208_work`

| 对象 | 路径/哈希 |
|---|---|
| 本报告 | `$S/pon_campaign/winbox_apply_20261208.md` |
| JG 构建产物 | `$W/jg_v13a/roteros-a9120fe72c49ccc5.jg.gz` `ed8a5edc…`；`roteros.info` `a1946fa2…` |
| JG 解压 | sha256 `a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521`（950,472 B） |
| trace 源/件 | `/tmp/wp13a/tracebuild/trace_fix.c` `f80ce106…`；`trace_fix_nostd.so` `fbd6e72b…` |
| provider 源/件 | `$W/provider_fix9.c` `69433718…`；`$W/pon-provider-fix9` `2c84ce8f…` |
| Boot #66 initrd | `$W/fit66/initrd-boot66-v13a.cpio` `5024403b…`；QEMU `b3fb1128…` |
| Boot #66 FIT | `$W/fit66/xg-md-boot66-w13a.itb` `f2b47fad…`（121,909,675 B） |
| WinBox 截图 | `$W/evidence/{qf_mode2_02_list,qf_mode2_04_after,qf_oam_02_list,qf_oam_04_after,qf_dis_02_list,qf_dis_04_after,qf_text_01,qf_text_02,offpon_pon,offtabs_status,offdlg5_02_dialog}.png` |
| CLI transcript | `$W/evidence/cli_final_qf.txt` `b04f13c0…` |
| provider 证据 | `$W/evidence/provider_final_qf.txt` `0aae52e8…`；`/ram/pon-set.bin`（QEMU guest） |
| SW-13 | `$W/sw13/qf66_matrix.json`、`qf66_matrix_raw.txt`、`matrix.log` |
| 官方数值枚举探针（未出货） | `$W/provider_fix10.c` `e7e2c7f8…`；`$W/pon-provider-fix10` `daddbc50…`；`$W/jg_v13b/roteros-a213d936c1556b67.jg.gz` `9f3f6d21…`；`$W/fit66/xg-md-boot66b.itb` `04ca29cc…`（v13b 探针）；`roteros.info` `451da13e…` |
| QEMU 串口 | `/tmp/wp13a/qf-console.log`（0 crash） |
| 探针工具 | `wp13a_hdfix.c`、`wp13a_wb_pm.py`、`wp13a_wb_enum.py`、`wp13a_wb_view.py`（Windows 侧，本目录） |

基线（不变）：官方 JG `95d80d1f…`、主 DB `77810ccc…`、libumsg `e8182610…`、parser `7d5843e0…`、kernel #149 `5402b2ba…`、DTB `cd34284b…`、Boot #65 initrd/FIT `abfc5edd…`/`68f6e198…`、W12-A JG `48475dab…`。

（完）
