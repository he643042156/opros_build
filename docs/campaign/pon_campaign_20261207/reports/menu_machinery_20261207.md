# Wave 7-C — ESTABLISHED RouterOS 菜单级扩展机制盘点 + PON 菜单设计输入

- 日期：2026-12-07（CST）；服务器 `ax3lab`
- 角色：子代理 W7-C（只读研究波；**未上板、未 QEMU、未 git、未修改任何官方或既有文件**）
- 工作根 `$R=/home/free/xg-040g-md/fwdfast_rea`；交付根 `$S=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 本文件：`$S/pon_campaign/menu_machinery_20261207.md`
- 约束基线：`$S/AGENT_RULES.md` sha256 `327ed0dc878611d9896dbf9ef9a7432da8e94e9406c6ca62d21afd032d2a69a2`（未修订）。本波按该规则 + 本任务书执行；任务书明确 **PON R7 的“不得恢复 /interface pon”禁令由今日用户指令取代**（见 §5.6）。

---

## 0. 结论速览

| 问题 | 结论 |
|---|---|
| 菜单级扩展机制是否存在且成熟 | **是**。两份权威 skill（`ros-add-cli`、`routeros-route-a-extend`）给出端到端配方；旧 PON 工程（7.23.8 QEMU）已跑通 `/interface pon` 24 配置 + 30 状态 + WinBox 页；本镜像已有 compat_init/roscli/memtool 三项落地构件 |
| 本镜像（7.26beta7 compat）底层构件是否齐全 | **齐**。官方 `libumsg.so`（`e8182610…`）、`loader`（`50089c18…`）、`parser`（`7d5843e0…`）、`mproxy`（`e4cf19cd…`）、主 console DB（`77810ccc…`）、advanced-tools bundle DB（`a9dbf0e7…`）、`roteros.jg.gz`（`95d80d1f…`）均在 `work/rootfs`，且 `compat_init.c` 已内置 roscli CLI 补丁、`/ram/gum.list` 生成、`LD_PRELOAD=/trace.so`、`/ros/bndl/pon` squashfs 试验挂载与 airoha-xpon 适配注释 |
| PON 菜单的组件拆分 | `.mem` 菜单数据（S-8 数据层）＋ 自有 nova provider（自有代码）＋ PRinf/HDinf 运行期内存表补丁（PON R4 允许）＋ WinBox `.jg` 数据注入（纯数据）＋ 内核契约桥（S-9；具体 ABI 由并发 W7-A/W7-B 定义） |
| 最大风险 | **版本漂移**：skill 在 **7.23.8** 验证；本镜像是 **7.26beta7**。`.mem` 模板结构仍在但偏移已变（本波实测 `/tool`=0x1990、`/tool/netwatch`=0x1c44、schema 表 `+0x60/+0x64`、程序标记 `+0x70`）；`libumsg` 的 PRinf/HDinf/vtable 偏移与 provider ABI 必须用 REA 重导（§7 待证） |
| 策略冲突 | `wp12as_s8_s9_feasibility.md` 记录 2026-12-03 用户原话“运行期内存补丁也不行”；但 `AGENT_RULES.md` PON R4 明文允许“内存表补丁/独立 provider”，且本任务书把“runtime table patches”列为既定扩展机制。设计波须落一条范围裁定/偏差记录（§5.7） |
| 判定 | **MACHINERY-MAPPED**（机制已映射，可进入设计波；无阻断项；迁移项均可在 QEMU 前闭环） |

---

## 1. 权威方法源（已全文阅读）

### 1.1 文件与哈希

任务书给定权威目录 `E:\project\ipq_router\XG-040G-MD\doc\20261123-180646\code\skills\`；两份 skill 均在该目录，且与 `.claude/skills/` 副本**逐字节相同**（`diff -q` 通过）。

| 文件 | sha256 |
|---|---|
| `…\doc\20261123-180646\code\skills\ros-add-cli\SKILL.md` | `b7467dd2b29cb93239ddf5d08733a0331128c96be40c81df0e672d7f7a7bce11` |
| `…\doc\20261123-180646\code\skills\routeros-route-a-extend\SKILL.md` | `cd16c26a55d7b5faf56e9ee2798ef5cf84ef4fc59e902364469fccd79314905b` |
| `ros-add-cli\docs\01-console-db.md` | `4633e0afc3018639e355fdb372e379ffcb22b570a28d97d47439e8992d957afa` |
| `ros-add-cli\docs\02-provider.md` | `98679875376e820f1a0648e3ae28b78e987c1e424f926db70a0b38588045b521` |
| `ros-add-cli\docs\03-winbox.md` | `a0da4841c105787335de135c0df4913aa187e859a799916d050ccce76f2bfd93` |
| `ros-add-cli\docs\04-testing.md` | `6a72762ccaf64c1cc23be1fa079c0d5db702233ec73ea46d306413482162c06d` |
| `ros-add-cli\docs\05-adapting.md` | `daeb491bc5f44e49c3d98cba45c28482bffce419cd14c2878abc708b1af3b981` |
| `ros-add-cli\scripts\build-pon-package.py` | `8c64caed1c466861339493421dc20d32eb89a9b4f7d51cf11ff17390aa80ddd8` |
| `ros-add-cli\scripts\relocate-console-db.py` | `19dc00482e674a221c9a08e44251a1eeae603d796d640986a5d5307b7610f861` |
| `ros-add-cli\scripts\install-pon-jg.py` | `1627502f6a7a5be89ac27111c1a49ec0032695e842b89d0e62ecae5b88f53dc9` |
| `ros-add-cli\scripts\inspect-console-db.py` | `bb6dde1e90ca2b102107d5cff487cabd8bd5a4ea7c79a2bfe5be3a3ac3fa69c8` |
| `ros-add-cli\scripts\winbox_pon_check.py` | `5602cba95da354e5750f0acbad3b045e650c707b3bc586cd5e5290998254a24c` |
| `ros-add-cli\examples\pon\pon_provider.c` | `9a7c5ed3076c589dd1052088518effa9720005f21cc010b3e1d4755debf96100` |
| `ros-add-cli\examples\pon\pon_table_min.c` | `af92bff34f60c7ec4f66f29912cdfe7f5d1ffd734037e1becad5addaf2bb364d` |
| `ros-add-cli\examples\pon\pon.jg` | `361a19b36a138e3d0def60fa6f7b2dfafd35457e3f8df11c94de086177722f58` |
| `ros-add-cli\examples\pon\HANDOFF.md` | `e0d2d605426716ecc70c9abf1ade77b5e5aad496ec3aa5fe736917f9187e773d` |

**版本警示（贯穿全文）**：skill 的所有偏移/ABI 均在 RouterOS **7.23.8 ARM32 EABI5** 上验证（`ros-add-cli/SKILL.md` 第 42–61 行、`docs/05-adapting.md` §1）。本镜像为 **7.26beta7**（`roteros.info` 的 `version:"7.26beta7"`），因此 §1 的“配方”必须配合 §2.4 的实测偏移图重新取值；凡未重导者一律标 **待证**。

### 1.2 三层结构（SKILL.md §0）

```
CLI 语法层   console .mem 包数据库（菜单、属性 descriptor、add/set 参数）
                 │  命令消息
                 ▼
服务层       nova provider（Looper + Handler，处理 add/set/getall）
                 │  UCI / netlink / sysfs
                 ▼
数据/驱动层  /etc/config/<pkg>、generic netlink、sysfs、debugfs
```

WinBox 是第四条边：页面 `path:[program_id, object_id]` → mproxy/AMap → **同一个 provider 的 getAll/set**。硬性结论：CLI 与 WinBox 必须共用 provider 的字段映射和同一份配置存储，否则无法双向同步（SKILL.md §0）。

### 1.3 console `.mem` 包数据库机制（SKILL.md §1–§3；docs/01）

1. **镜像即文件**：`.mem` 文件名十进制 = 加载地址；文件内指针为绝对 VA。当前镜像实测：`/nova/lib/console/1073741824.mem` → base `0x40000000`；advanced-tools bundle `1166016512.mem` → base `0x45800000`（§2.3、§2.4）。搬运模板用 `relocate-console-db.py SRC OLD NEW DST`，把所有落在旧镜像范围的 4 字节指针加 delta（脚本逐 4 字节扫描；`docs/01` §1）。
2. **模板选择**：列表对象（可 add/print/set）用 advanced-tools 的 `/tool/netwatch`；单对象竖排用 `/system/identity`；接口类型页用 `/interface/ethernet`（SKILL.md §2）。PON 采用 netwatch 类。
3. **生成步骤**（`build-pon-package.py`，7.23.8 常量）：
   - 记录偏移：`ROOT=0xec0`、`TOOL=0x1924`、`MENU=0x1bd8`、`ADD=0x2158`、`SET=0x218c`、`NAME_DESC_OFF=0x2d14`；schema 表 `0x2390`；print preset `0x2aec`；brief 列向量 `0x4228` 记录、`0x4234/+0x4238` 字段。
   - 把包内 `/tool` 记录改名 `interface`，netwatch 改名目标菜单，parent 指回；root 子向量只留该父菜单。
   - 每个属性一个 5-dword 本地 descriptor：`{vtable=0x000ce830, flags=0x00000200, 0, name_ptr, meta_ptr}`，meta=`{0x000cc274, 0x00040008, field_id}`。`flags=0x200` 才是可写属性；`0xa14` 会被 parser 当系统/只读值，add/set 参数被静默丢弃。
   - 三处表：菜单 schema `{descriptor,type=11}` 对（原地覆盖前 N 项，不移动表地址；尾部模板命令参数保留）；add 参数表 = 扁平 descriptor 指针数组；set 参数表 = 同数组 **+ 模板 `number` descriptor（netwatch 为 `0x2238`）**，否则 `set` 没有目标对象、静默不发消息。
   - print preset 向量（action `+0x28/+0x2c`，7 项 brief/stats/value-list/terse/detail/raw/ptf）：无参数 `print` 用第 0 项；要 `/system/resource/print` 风格纵向 `item: value`，把第 0 项改指向模板的 value-list（索引 2）。要表格再改 brief 列向量，每列 `{descriptor, 0x00200000}`。
   - 程序标记：菜单记录 `+0x78` 写 `0xffff0000 | (handler_id << 8) | program_id`；PON 用 `0xffff006b`（handler 0、program 0x6b），必须与 PRinf/HDinf 补丁及 provider 注册一致。
   - 打包：`mksquashfs pkg out.sqfs -noappend -comp xz`（6.18 内核只启用 XZ squashfs），安装为 `/bndl/<pkg>`；`nv::hasPackage()` 要求 `/bndl/<pkg>` 是 squashfs；compat init 把 `/bndl/<pkg>` overlay 到 `/ros` 并建立 `/pckg/<pkg>`。
4. **字段 ID 规则（关键）**：`print`/`detail`/`terse`/`export`/REST 按 descriptor metadata `field_id` 在 getAll 对象的**顶层字段**取值。若 id 只出现在嵌套 `0x0a`，命令能 add/set 但读取/表格全空。PON 第二版直接把配置 id 改为 WinBox 字段 `0x1f0..0x207`（SKILL.md §3.3；`docs/01` §5；`HANDOFF.md` §2）。
5. **只读状态与配置分离**（SKILL.md §3.4 第 6 条）：状态 descriptor flags `0x200`、type 11，field id 用独立范围（PON `0x220..`），**不加入 add/set 参数表**；provider getAll 顶层填这些 id 后 value-list/detail/REST 自动显示。父菜单 `print` 只显示状态的做法：状态 descriptor 写到 schema 表开头，menu `+0x6c` 缩短为 `N*8`；配置 descriptor 留在 add/set 参数表并放进克隆的 `config` 子菜单 schema。
6. **子菜单**：克隆父 menu 记录（PON 示例 0x8c 字节），改 name/parent/child vector/schema/description 与 `+0x78` marker；child vector 只放 print/get/export；`config` 保持原属性名，`omci`/`oam` 用无前缀 descriptor（field id 不变）。父 child vector 追加子菜单指针（向量可移动）。Tab 补全的是子命令，不是属性名。

### 1.4 nova provider 机制（SKILL.md §4；docs/02）

1. 进程：普通 RouterOS 程序，链接官方 `libumsg.so`/`libc.so`；`LooperC2(looper, 0, program_id, …)`（27 参数）创建 loader socket；`HandlerC1(handler)`；复制官方 `_ZTVN2nv7HandlerE`（43 words），`vptr=&vt[2]`，替换 `vt[6]`（handle）与 `vt[9]`（handleCmd）；`LooperAddHandler(looper, 0, handler)`（页面 object 0）；`LooperRun(looper)`。
2. 命令 ID：getAll/print `0xfe0004`；add `0xfe0005`；set `0xfe0003`/`0xfe0018`；WinBox Apply 也是 `0xfe0003`；`0xfe0002` 是配置变更通知（忽略）。
3. 属性解析：消息 `flatten` 后按 `3 字节 field_id | 0x21 | 1 字节长度 | 数据` 扫描；CLI 与 WinBox 用同一组 field id（PON `0x1f0+i`）。
4. getAll 回复：对象 id 从 0 开始；顶层字段覆盖 descriptor metadata id；嵌套 `0x0a` 可放旧 CLI 副本（print 不读）；分页尾 `0xfe0019=<last id>、0xff0003=<count>、0xff0006=<count>`。缺 `0xfe0019` 会让 parser 反复请求同一页。
5. add/set ack：**空 ack**，只复制 request id/type/FROM→TO；带对象 id 会让单对象菜单 "action timed out"。ack 先于驱动操作；netlink `SO_RCVTIMEO`（示例 300 ms），设备缺失不得阻塞 CLI。
6. 驱动下发示例（airoha-xpon）：generic netlink family `xpon`、`SET_LINE=2`、attrs `IFINDEX=1`、`MODE=2`；身份写 `/sys/class/net/pon0/xpon/{serial_number,registration_id}`；状态读 debugfs `/sys/kernel/debug/airoha-xpon/{line,frontend}`；缺文件返回 unknown，不 fallback 到 shell。
7. 禁止：`system()`/`execve()` 调 `ponctl`/`ros-pon` 作为运行时实现；改官方二进制；ack 前阻塞；把 `0xfe0002` 当 set（`docs/02` §7–§8）。

### 1.5 WinBox 页面机制（SKILL.md §5；docs/03）

1. `roteros-<hash>.jg.gz` 是 JavaScript 对象数组（不是 JSON）；顶层数组元素是左侧根菜单；`Interfaces` 菜单的 `c:[...]` 是接口类型/直接 map 页。
2. 正确做法：把目标作为 **Interfaces 的直接子项**，单个 `type:'map'` 页面：`{name:'PON',title:'PON',type:'map',path:[107,0],autorefresh:1000,autostart:1,nameval:'Mode',nonaddable:1,c:[…]}`。两种错误：追加到顶层数组 → 出现在根菜单；把“外层分组 + 内层页”整组塞进 Interfaces → 空白 type tab。
3. 字段：`id:'s1f0'` ↔ provider 字段 `0x1f0`（`s`=string、`u`=u32、`b`=bool、`enm`=enum、`m`=message_id）；`type:'tab'` 之后的字段归该标签页；`ro:1` 只读；`width` 才成为列表列；字段 id 不得重复（重复会让表单显示新值、提交旧值）；`path:[program_id, object_id]` 必须与菜单标记/provider 注册一致。
4. 注入：`install-pon-jg.py` 找到顶层 `Interfaces` 对象，在其 `c:[` 末尾插入页面；幂等（已有 `path:[107,0]` 跳过）；gzip `mtime=0` 可复现。**必须轮换缓存键**：把修改后的 JG 改名为内容哈希名 `roteros-<12hex>.jg.gz`，更新 `roteros.jg.gz` 符号链接、`roteros.info` 的 `unique`/`size`（本镜像还须保持 `version` 字段），否则已缓存客户端永远不拉新页。
5. 验证：真实 WinBox/webfig；PON 出现在 Interfaces 类型列表，点击可见 Line/OMCI/OAM/Status 标签与 CLI 值；`winbox_pon_check.py` 是 Windows GUI/OCR 模板。

### 1.6 `routeros-route-a-extend` 补强：PRinf/HDinf 与运行期表补丁

1. 合规模型：官方文件不改；允许运行时内存注入——`LD_PRELOAD=/trace.so` 在 loader/mproxy 构造时改写 `libumsg` 的 PRinf/HDinf 只读表；独立 provider 进程；自有 `.jg.gz` 与 `/roscli.conf`（route-a §0）。
2. 数据流：WinBox `path:[a,b]` → mproxy（表已补丁）→ loader 按 peer/program id 路由 → provider（loader 已剥 program id，TO[0]=本地 handler/object id）→ handler 0 构造 reply。
3. 程序槽：当前 PON 占 `calea`（PRinf 第 8 项，id 107/0x6b；HDinf slot 19 → `prog=pon-provider`，path `/interface/pon`）。PRinf 项布局（7.23.8，stride 0x1c）：`+0x00 name ptr +0x04 name len +0x08 program id +0x0c feature ptr +0x10 flags +0x14 extra +0x18 1`；HDinf（stride 0x38）：`+0x00 PRinf backref +0x04 prog ptr +0x08 prog len +0x0c path ptr +0x10 path len … +0x20/+0x24 64-bit id`。
4. 选槽规则：不要复用已占 slot；优先 `isSuppressed`/未使用 PRinf 项；feature 指针复制 `net`（已启用 license），flags/extra 复制 `mproxy`（单例调度）；HDinf 的 `hd[0]` 回指 PRinf；**loader、mproxy、parser 三份 libumsg 都是独立副本，都要补丁**（服务器生产版 `pon_table_min.c` 的 `is_target()` 已显式包含 parser，见 §3.1）。
5. 两种扩展方式：A1 同一 provider 多 object（注册 handler 0..N）；A2 新 provider/新二进制（新 PRinf 名字对应 `/nova/bin/<name>`）。
6. CLI 另一路径：`/roscli.conf` 的 `<menu> <name> <clone> [clear set]` 行，把菜单 clone 到 `/system/shell`（只有一个位置参数 `cmd`），单 token 可直接用、多 token 须引号/`cmd=`/`/system openwrt` 包装。route-a §5 明确它是回退方案；**§10.5 推荐原生包数据库 `.mem`**。
7. 已知限制（7.23.8）：`/interface/pon print detail` 在 `/interface` 父菜单下受子菜单 grammar 限制；根级 `/pon`（`PON_ROOT=1`）可正常 `print detail`；REST `/rest/interface/<name>` 只返回 `.id`（JG 字段映射不经 REST）；print/export 的列渲染仍引用模板 descriptor 类。

### 1.7 【专项】属性页 / 属性级命令机制要点（供后续“新增 PON 属性标签页”使用）

本节把两份 skill 中所有与“属性页/属性级命令（settable/gettable properties per add/set/getall）”有关的规则集中列出；后续新增 PON 属性/标签页即照此执行。

1. **一个属性 = 一个 descriptor**：5 dwords（`vtable` 从模板复制、`flags`、0、name 指针、meta 指针）；`flags=0x200` 才是可写属性；`flags=0xa14` 是系统/只读值，parser 会丢弃 add/set 参数。meta 三 dwords，第三项 = `field_id`（`docs/01` §3、SKILL.md §3.3）。
2. **field_id 三处一致**：console descriptor metadata、provider `pon_map[]`、WinBox `id:'s<hex>'` 必须同号；且 field_id 必须出现在 provider getAll 回复的**顶层**字段，否则 `print`/`detail`/`terse`/`export`/REST 全空（SKILL.md §3.3/§4.5；docs/02 §3–§4）。
3. **三处表 + 两处 preset**：
   - 菜单 schema 表（7.23.8 `+0x68/+0x6c`；7.26beta7 netwatch 类实测 `+0x60/+0x64`）：`{descriptor,type}` 对；原地覆盖前 N 项；
   - add 参数表（action `+0x18/+0x1c`）：扁平 descriptor 指针数组；
   - set 参数表：同数组 + 模板 `number` 目标对象 descriptor（7.23.8 netwatch `0x2238`），否则 set 静默无消息；
   - print preset 向量（action `+0x28/+0x2c`，7 项）：默认 print 用第 0 项；纵向 `item: value` 指向 value-list；
   - brief 列向量：每列 `{descriptor, 0x00200000}`，终端宽度决定列数。
4. **属性级命令 ID 与消息**：getall/print `0xfe0004`；add `0xfe0005`；set `0xfe0003`/`0xfe0018`；WinBox Apply `0xfe0003`；`0xfe0002` 通知忽略。字段编码 `3B field_id | 0x21 | 1B len | data`（顶层扁平）。add/set ack 必须为空（request id/type/FROM→TO），驱动操作在 ack 之后（SKILL.md §4；docs/02 §2–§5）。
5. **getAll 回复形状**：单对象 id 0；`0xff001e`=对象类型（program id）；顶层属性字段；可选嵌套 `0x0a`；外层 `0xfe0002` message_array（元素是 flatten 后的 8 字节 begin/end vector，不是 message*）、`0xfe0019`=last id、`0xff0003/0xff0006`=count；缺 request id/type/TO 会让 mproxy 重试甚至死循环（route-a §3、docs/02 §4）。
6. **状态属性页**：只读属性不加进 add/set 参数表；schema 放状态 descriptor、flags `0x200`、type 11（`0xa14`+type 13 会让 `print terse` 变空）；field id 独立范围。父菜单 print 显示状态 = schema 表开头放状态 + `+0x6c` 缩短；配置属性放 `config` 子菜单 schema 与 add/set 表（SKILL.md §3.4 第 6 条）。
7. **子菜单/标签页**：克隆父 menu 记录，改 name/parent/child vector/schema/description/marker；child vector 放 print/get/export；`config` 保留前缀名，`omci`/`oam` 用无前缀名（field id 不变）；Tab 补全子命令而非属性名（SKILL.md §3.4 第 7 条）。
8. **WinBox 属性页**：单个 `type:'map'` 页挂在 `Interfaces.c`；`type:'tab'` 字段分组（PON 示例 Line/OMCI/OAM/Status）；`ro:1` 只读；`width` 列；`autorefresh:1000`；id 唯一；`path:[prog,obj]` 与菜单标记一致；`nonaddable:1` 单对象（SKILL.md §5；docs/03 §2–§3）。
9. **新增/改属性流程**（docs/05 §3、§5）：选模板类（netwatch/identity/ethernet）→ 在模板 DB 中定位 menu/add/set/schema/descriptor 偏移 → 改包内名字/parent/属性列表/程序标记 → 属性数量变化时同步 schema 长度、add 参数 N、set 参数 N+number、provider `pon_map[]`、JG 字段列表 → 重新生成包/provider/页面 → 双向测试。
10. **属性变更面速查**（route-a §10.4）：program 名/id/path → 表补丁常量 + provider 默认 id；页面字段/列/tab → `.jg`；get 数据/字段映射 → provider `pon_map[]`/`build_pon_reply()`；set/校验/落盘 → `validate_pon_field()`/`cfg_set_one()`；状态 → 状态读取函数 + 状态字段；CLI 菜单 → `.mem` 生成器/`roscli.conf`。
11. **属性级验收（双向同步）**（SKILL.md §6；docs/04）：CLI add/set → 配置存储；CLI → WinBox（autorefresh ≤1 s）；WinBox Apply → CLI/配置；非法值拒绝且不落盘；重启后菜单仍在（包/补丁随启动注入）；官方文件 hash 不变；每步留命令、输出、artifact hash。

---

## 2. 本镜像（7.26beta7 compat）机制现状

### 2.1 官方用户态身份与哈希（work/rootfs）

| 文件 | sha256 | 说明 |
|---|---|---|
| `work/rootfs/lib/libumsg.so` | `e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394` | nova 消息库；注意本版在 `/lib/`，不是 `nova/lib/` |
| `work/rootfs/lib/libc.so` | `602fce64b23fb92598f98855159fae31369a55dd05498d2f7b664e0362e76f55` | 官方 libc（provider 链接目标） |
| `work/rootfs/nova/bin/loader` | `50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660` | 按 PRinf 启动 `/nova/bin/<name>` |
| `work/rootfs/nova/bin/parser` | `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd` | 加载 `/nova/lib/console/*.mem` |
| `work/rootfs/nova/bin/mproxy` | `e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751` | WinBox 消息代理；HDinf 路由 |
| `work/rootfs/nova/bin/net` | `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95` | 官方 control plane（switch 契约清单引用） |
| `work/rootfs/nova/lib/console/1073741824.mem` | `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` | 主 console DB（SW-13 已验证状态） |
| `work/rootfs/bndl/advanced-tools/nova/lib/console/1166016512.mem` | `a9dbf0e7ba12b27bf831a2df3fead5faacba43f28ef8655d3868d1585ecc465d` | 模板 bundle DB（131,096 B；7.26beta7） |
| `work/rootfs/home/web/webfig/roteros.jg.gz` → `roteros-570de9d592d71b24.jg.gz` | `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` | WinBox 主菜单（947,350 B） |
| `work/rootfs/home/web/webfig/roteros.info` | `75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6` | `{crc,size,name,unique,version:"7.26beta7"}` |

官方 `.mem` 地址图（由文件名十进制换算 + 本波实测）：主 DB `0x40000000`；security `0x40400000`；ppp `0x41000000`；dhcp `0x43400000`；hotspot `0x43800000`；advanced-tools `0x45800000`；ipv6 `0x48400000`；wifi `0x4C000000`。**`0x50000000` 空闲**（skill PON 包地址）。

### 2.2 compat_init.c 的既有注入点（本镜像的实际机制）

`git/opros_build/build/compat/compat_init.c` sha256 `99d90545350a1e8fe1e13783b3b1d0f150eb89b12f9f2393c29a57b52bbf24de`；其构建配方见 `build/compat/COMPAT_BUILD.txt`（`aarch64-linux-gnu-gcc -static`；链接 `roscli.c`，helper sha256 `8750bb9c…`）。

| 机制 | 源码位置/行为 | 对 PON 菜单的意义 |
|---|---|---|
| `/ros` 来源双路径 | `main()` 尝试 `mount("/dev/vda","/ros","squashfs",MS_RDONLY)` 或 ext4；失败则使用 initramfs 内的 `/ros`（注释 “using /ros from the initramfs”）。生产 initrd 里确有 `ros/nova/lib/console/1073741824.mem` 成员（SW-13 §3） | PON 菜单文件/提供者必须放进 initrd 的 `/ros` 树；生产路径是可写 RAM |
| `install_cli_commands()` | 打开 `/ros/nova/lib/console/1073741824.mem`，用 `roscli_*` 在内存中查/加 `/system/openwrt`（clone `/system/shell`，clear `0x2000/0x4000`，set `0xa2c`），再应用 `/roscli.conf`；`roscli_save()` 写回 | 证明主 console DB 的**运行期编辑能力**已落地；但改主 DB 会破坏 SW-13 身份哈希，PON 应优先独立 `.mem` 包（§5.8） |
| `make_gum_list()` | 开机从 `/ros/home/web/webfig/<bundle>.info` 按顺序（wave2, secure, ppp, ipv6, hotspot, dhcp, advtool, roteros）拼 `/ros/ram/gum.list` | 只要在 initrd 里改好 `roteros.info`，`gum.list` 开机自动重建，**不需要**手工改 `/ram/gum.list` |
| `overlay_bundles()` / `register_bundle_pckg()` | 遍历 `/ros/bndl/*` 把文件 overlay 到 `/ros`；为每个包建 `/ram/pckg/<pkg> → /bndl/<pkg>` 符号链接 | 可把 PON 包放入 `/ros/bndl/pon`（overlay 后 `.mem` 进入 `/ros/nova/lib/console`）；普通目录的 `hasPackage()` 为 false（squashfs 才为 true），但 parser 直接扫 `/nova/lib/console`，不依赖 hasPackage |
| `LD_PRELOAD=/trace.so` | chroot 后若 `/trace.so` 存在，loader/mproxy 环境带 `LD_PRELOAD=/trace.so`（`msg("compat: LD_PRELOAD=/trace.so")`） | PRinf/HDinf 表补丁的既定落点；**全镜像只此一个 preload 槽**，所有表补丁须合并 |
| `mount_test_squash()` | `ros.sqtest=1` 时把 `/dev/vdb` squashfs 挂到 `/ros/bndl/pon`（QEMU 试验钩子） | 旧 QEMU PON 包的挂载方式；真机生产不走 `/dev/vdb`，走 initrd 成员/overlay |
| airoha-xpon 适配注释 | `load_extra_modules()` 注释：“On the real XG-040G-MD the airoha-xpon probe creates a pon0/xpon sysfs link… binding xpon after net is up keeps the instance link stable… keep eth5 administratively up” | 说明本镜像已预期 airoha-xpon 驱动与 `pon0/xpon` sysfs；与旧 provider 的 `/sys/class/net/pon0/xpon/*` 路径吻合 |

另：`roscli.c`（`/home/free/ros-fwd/tools/roscli.c` sha256 `8750bb9cd20c8fd78d9262061a835d1f87a722acc542cf4d6a96defa511d094b`，`roscli.h` sha256 `fcccb001c05aeeaba1126bdd922367c6f4485deb48bf86a464908de8d9fa3fb9`）是**自包含的 console DB 编辑器**（不依赖 libumsg），记录字段 `+0x04 flags/+0x0c name/+0x10 vec/+0x14 veclen/+0x18 parent`，可 clone 记录并保存；它是 `/roscli.conf` 的低成本 CLI 菜单路径，但 clone 只有单一 `cmd` 位置参数，不能表达属性页。

### 2.3 本镜像 console `.mem` 结构知识（S-8 基础）

`$S/switch/wp12t_console_mem_structure.md` sha256 `8bcd003ccd97bce91aa80941a455e05c4639796416690fe26cdc87b6e07dd9d5`（服务器/仓库同哈希）。要点：

- 容器：载荷 `0..vtoff`；vtable 区 `vtoff..vtoff+vtsize` 文件内全零，由 parser 加载时按 129 个 tag 合成；尾部 24 字节 `M3`：`magic=0x334d,total,swapflag,vtoff,vtsize`。主 DB：`vtoff=0x200000,vtsize=0x10000`；advanced-tools：`vtoff=0x10000,vtsize=0x10000`（本波实测）。
- 加载契约：文件名十进制 = base；`mmap(base, size-24, MAP_FIXED)`；**VA = 文件偏移 + base**；无任何 flags/parent 丢弃扫描。
- 记录公共前缀：`+0x00 class 槽（合成）/+0x04 flags/+0x08 0/+0x0c name/+0x10 子向量/+0x14 字节长度`；记录长度随 class 变化（0x28/0x30/0x34/0x38/0x3c/0x44…），**固定 0x78 假设会错位**。
- 挂载判据（数据驱动，二层）：①父向量同名记录**取首个匹配**；②子项成立需 `(flags & 0x8000) != 0` 且 `(mark >> 16) == 0xffff`（容器位 + handler 标记）。该二元判据只对 `/interface/ethernet/switch` 家族 27/27 实测成立，**不得外推到全树**。
- 工具 `board2x_tools/memtool.py` sha256 `00d2918af9bca9ed7124849f5191f4db31fff30c2caf9c57ce777b333315c090`：`info/dump/find/diff/export-json/verify` 只读；`patch` 写模式必须 `--i-have-s8-approval`，自动写 manifest、拒绝越过载荷/vtable 尾；主 DB 往返**逐字节相同**（同 sha256）。

### 2.4 7.26beta7 advanced-tools 模板实测（本波新增证据）

对 `work/rootfs/bndl/advanced-tools/nova/lib/console/1166016512.mem`（`a9dbf0e7…`，131,096 B）的 `/tmp` 只读副本运行 `memtool.py info/find/dump`（官方文件未动）。结果：

| 项 | 7.26beta7 实测 | 7.23.8 skill 常量 | 结论 |
|---|---|---|---|
| root 记录 | VA `0x45800ee0`（file `0xee0`），children=2 | `ROOT=0xec0` | **偏移不同** |
| `/tool` 记录 | VA `0x45801990`（file `0x1990`），flags `0x00000a20` | `TOOL=0x1924` | **偏移不同** |
| `/tool/netwatch` | VA `0x45801c44`（file `0x1c44`），flags `0xa0009a88`，mark `0xffff0133`（+0x70） | `MENU=0x1bd8`；mark +0x78 | **偏移与标记位置均不同** |
| 菜单 schema 表 | record `+0x60/+0x64` → `0x45802278`，字节长 `0x228`（69 对；前 3 对 type `0xb`） | `+0x68/+0x6c` → `0x2390` | **结构仍在，字段位置变了** |
| add 参数表 | `add+0x18/+0x1c` → `0x45802a58`，长 `0xa0`（40 指针） | `ADD=0x2158`，flat vector | **语义相同，偏移不同** |
| set 参数表 | `set+0x18/+0x1c` → `0x45802b04`，长 `0xa0`（40 指针） | `SET=0x218c`，flat vector + number | **语义相同，偏移不同；set 目标 descriptor 语义待证** |
| print preset | `print+0x28/+0x2c` → `0x45802a04`，长 `0x1c`（7 项） | `0x2aec`，7 项 | **顺序实测为 brief/stats/value-list/terse/detail/raw/ptf**（按选项记录 name 验证） |
| 属性 descriptor 模板 | `0x45802c14`：flags `0x200`，name `'name'`，meta `0x4580434c` = `{0x4581064c, 0x00040008, 0x00fe0010}` | `{0x000ce830,0x200,0,name,meta}`；meta `{0x000cc274,0x00040008,field_id}` | **仅 meta 第一 dword 随版本变（合成 class VA），其余语义一致** |
| 命令参数 descriptor | `0x458021a8`：flags `0x1000a1c`，name `'copy-from'`，meta 指回 menu 记录 | `number`=`0x2238` | **7.26beta7 的 set 目标 descriptor 须 QEMU 确认（待证）** |

**结论**：模板类（netwatch 可 add/set/print）在 7.26beta7 完整存活，属性页生成算法可复用；但 `build-pon-package.py` 的所有硬编码偏移必须按上表重导，且属性数量/子菜单克隆长度需按 7.26beta7 记录尺寸重新确认。该重导属于设计波工作，不构成本波阻断。

### 2.5 WinBox 7.26beta7 结构实测

- `roteros.info`：`{ crc: 2208956530, size: 947350, name: "roteros.jg", unique: "roteros-570de9d592d71b24.jg", version: "7.26beta7" }`。
- 解压后 947,187 字节；顶层存在 `{name:'Interfaces',icon:5,prio:99,c:[{name:'Interface',title:'Interface',type:'map',path:[20,0],…}`，即 `install-pon-jg.py` 的查找算法（顶层 `name:'Interfaces'` → 首个 `c:[` → 末尾插入 map 页）在 7.26beta7 仍适用。
- 官方 main `roteros.jg.gz` 是符号链接：新页注入必须走“内容哈希新文件名 + 更新 symlink + `roteros.info` unique/size”流程（`install-pon-jg.py` 已实现；本镜像 `compat_init.make_gum_list()` 会在开机时按新 info 重建 `/ram/gum.list`）。

### 2.6 运行期/RAM-only 模型

- 生产启动：U-Boot 瞬态 `bootargs`（22 模块行，839 B）→ FIT（`xg-md-fwdfast-p0-boot54-k149-promo.itb`，`122e793c…`，116,846,255 B）→ initrd（`9573d4e1…`，99,732,056 B，symlink 视图形态）→ `compat_init` → chroot `/ros` → loader/mproxy。
- initrd 成员级补丁工具已有两套：`b18_patch_initrd.py`（sha256 `087202ff4979e76aba6a752e77d149bae841742c445efa2ede0c4ecc261c9613`，newc 解析/重写）与 `wp12w_patch_initrd.py`（sha256 `88a128c6c2e6053f2559efc03556ca558e229a12836ff5db414397ba6de07a0e`，只替换目标成员 payload/filesize 并断言其余成员逐字节相同；SW-13 用它替换 `ros/nova/lib/console/1073741824.mem`）。
- 所有运行期改动重启即消失（RAM-only，PON R2）；PON 菜单的 `.mem`/provider/`trace.so`/JG 都应作为 initrd 成员在构建期放入，**不写 flash**。

---

## 3. 前作清单（路径 + sha256 + 可复用性）

### 3.1 旧 PON 工程（7.23.8 QEMU 验证；`/home/free/xg-ros/pon/`）

| 文件 | sha256 | 作用 | 对 PON 菜单的可复用性 |
|---|---|---|---|
| `provider/pon_provider.c` | `e3206995a2540f27dd6847514ce862e07b1a4a8e8d66db111de59bd36e71cd93` | 完整 provider（57,004 B）：Looper/Handler、24 配置 + 30 状态、WinBox 状态、驱动下发、UCI 存储 | **设计蓝本**；ABI/偏移需按 7.26beta7 重导后重编 |
| `provider/pon_table_min.c` | `af92bff34f60c7ec4f66f29912cdfe7f5d1ffd734037e1becad5addaf2bb364d` | 生产 PRinf/HDinf 表补丁（4,817 B；loader/mproxy/parser 三角色） | **代码可复用**；偏移/槽位/名称需重导 |
| `provider/pon_table.c` | `16c9185474908f431bcfd9d63f4c3b4c7e7bcc1809228f10b1cd35824efa1127` | 带 dispatch/AMap 诊断的表补丁 | 诊断参考 |
| `provider/pon.jg` | `361a19b36a138e3d0def60fa6f7b2dfafd35457e3f8df11c94de086177722f58` | WinBox 页面（1,827 B；Line/OMCI/OAM/Status 字段） | **可直接作为页面骨架**；字段 id/程序 id 可调 |
| `provider/start.S` | `1ebcc3a84db931b5878d34f8f145a79bb052a3b733257c87da6eee4f1575fb81` | RouterOS `__libc_start_main` 入口 | 可复用（按工具链确认） |
| `provider/build-compat-initrd-xg.sh` | `cec998f7d0bfad914b929e164f03322b9b60c04849f384218dd1a8e07ce11c1d` | 旧 QEMU initrd 构建：staging `pon-provider`/`ssltest`/`calea`、`trace.so`、JG、`roscli.conf`、mock | staging 配方参考；生产路径需按本镜像 initrd 工具重写 |
| `provider/build-pon-table-min.sh` | `9df8a21ea8712709c63525dd90c0281fdf26fcb0b7e3329ec6ed5d2efdfcfc7b` | 表补丁编译（armv7 soft-float，链接官方 libumsg/libc） | **编译配方可复用** |
| `provider/build-pon-table.sh` | `38b4f285a5d53fe282688f31833caa8e7183c510a380cffd4f669c2d2fdbac03` | 诊断版编译 | 参考 |
| `provider/parser_trace.c` | `dc67906cfdf7c0cd1a3aebbff8e6dbf8d197ffdf5d313a634e1f85a8dfd4d580` | parser 表补丁跟踪 | 诊断参考 |
| `ros-pon.sh` | `ac85496eebc16bd3750d0654eb6293f3dcbc2c1f4021eff534eef13074598b31` | PON 配置/状态模型（UCI xpon/omci/oam；14,087 B） | **参数模型权威来源**（24 配置字段 + 状态键） |
| `mock/config` | `5a8e761d5c0e0cd488dc1a3f4761276a5adf7242d784a610478884ac5e11f017` | QEMU mock 配置 | 测试参考 |
| `mock/ponctl` / `pondctl` | `0685cc72adbd1321c7e207cdc029b79bb5adf8c1af320877f27ed4f6179311e5` / `2c95d11999932a3da6a5f1f115d218e4b62e91d8158bb5a872d39dbd5a9e60c0` | QEMU mock 状态 | 测试参考 |

旧工程构建产物（`/home/free/xg-ros/build/`）：`pon-provider` `992cc2ebb3b1b45063c7e43e616d0fb792b3de1b6a44cd2c8a1bd162422cbe83`、`pon-table-min.so` `5a076e222638b5f23e57900588067b4a5c6cbce899f7b935b756a6de69569554`、`pon-package.mem` `df75abc03e555d052ad8d1cb2c4df0989ac34c233f401c52bcb99de2bdeb8b86`（与 `HANDOFF.md` §5 的最终值一致）、`pon-package.sqfs` **`9c1137b2ecea830e6a63672af42e832b0c3c556f1a6bc962e4aba7e6de860e47`（当前文件哈希；HANDOFF 记录的 `48a511b33861852f56b1dd4a8a133e8f2eb674b148a87b5e9caf471cca9f3bb2` 是 11-18 旧构建，11-19 重建后已变——引用时以现文件为准）**。

### 3.2 本工程 `.mem`/工具前作

| 文件 | sha256 | 作用 |
|---|---|---|
| `$S/board2x_tools/memtool.py` | `00d2918a…`（同 §2.3） | 7.26beta7 主 DB 无损解析/回写；S-8 工具 |
| `$S/switch/wp12t_console_mem_structure.md` | `8bcd003c…` | 结构分析文档（S-8 a） |
| `$S/switch/mem_evidence/06_mount_edit_draft.md` | `f701f62e90d67cf64421a1dc3deb56b3cd2958914221c3241fb09172985f62f7` | Lever A/B 挂载编辑草案 |
| `$S/switch/wp12w_music_handler_gate_and_mem_mount.md` | `58adc6113a42f578cfc45fec72e514419d07a8587e18eb3cb7e4150504bf5944` | Music handler 门控 + initrd newc 字节级替换配方 |
| `$S/switch/mem_mount_evidence/tools/wp12w_patch_initrd.py` | `88a128c6c2e6053f2559efc03556ca558e229a12836ff5db414397ba6de07a0e` | 生产 initrd 成员替换工具 |
| `build/compat/compat_init.c` | `99d90545…` | 运行期注入总控（§2.2） |
| `/home/free/ros-fwd/tools/roscli.c` | `8750bb9c…` | console DB 编辑器（clone/roscli.conf） |

### 3.3 可复用性矩阵（结论）

| 组件 | 复用度 | 迁移工作 |
|---|---|---|
| `.mem` 生成算法（descriptor/schema/add/set/preset/子菜单） | 高 | 按 §2.4 的 7.26beta7 偏移重写常量；set 目标 descriptor 语义 QEMU 确认 |
| provider 骨架（Looper/Handler/命令/回复/ack） | 高 | 用 REA 重导 7.26beta7 `_ZTVN2nv7HandlerE`、`LooperC2/HandlerC1` 符号与偏移；重编 |
| 表补丁（PRinf/HDinf） | 高 | 重导 PRINF/HDINF base/stride/count、vtable 偏移、可用槽位；三角色保留 |
| WinBox `.jg` 注入 | 高 | 算法可直接用；`roteros.info` 增加 version 字段保持；程序 id 若变需改 `path` |
| 状态解析/驱动下发 | 中 | 路径/ABI 以 W7-A/W7-B 的驱动契约为准；`/etc/config` 不存在需换存储 |
| `roscli.conf` CLI clone | 低（回退） | 只能单 `cmd` 字符串，不能属性页；仅在原生 `.mem` 不可行时保底 |

---

## 4. PON 菜单组件映射

### 4.1 需求分解

用户指令：PON 需要 RouterOS 菜单级集成（参数配置 + 状态显示），内核驱动按扩展网卡模式、经当前数据面框架注册管理（(2)/(3) 由 W7-A/W7-B 覆盖）。W7-C 负责 (1)：把“配置项/状态项”映射为 RouterOS 菜单命令/属性，并给出各层的落点。

### 4.2 CLI 命令/属性枚举（沿用旧工程已验证模型）

**父菜单 `/interface pon`（30 个只读状态属性，value-list 纵向打印）**：

| field_id | 属性名 | 状态键（provider） | 含义 |
|---|---|---|---|
| 0x220 | line-state | lifecycle | 线路生命周期（含 LOS/未注册等） |
| 0x221 | optical-signal | optical_signal | 光信号存在（LOS 的反面） |
| 0x222 | rx-power | rx_power_dbm | 收光功率 |
| 0x223 | phy-status | phy_ready | PHY 就绪 |
| 0x224 | xgtc-state | xgtc_sync | XGTC 同步状态 |
| 0x225 | onu-state | onu_state | ONU 状态 |
| 0x226 | onu-id | onu_id | ONU ID |
| 0x227 | upstream-tx-armed | upstream_tx_armed | 上行发射使能 |
| 0x228 | data-path-configured | data_path_configured | 数据路径已配置 |
| 0x229 | service-ready | service_ready | 业务就绪 |
| 0x22a | xgtc-rx | xgtc_rx | XGTC 收计数 |
| 0x22b | ploamd-rx | ploamd_rx | PLOAMd 收计数 |
| 0x22c | xgem-rx | xgem_rx | XGEM 收计数 |
| 0x22d | upstream-bursts-tx | upstream_bursts_tx | 上行突发计数 |
| 0x22e | ploamu-tx | ploamu_tx | PLOAMu 发计数 |
| 0x22f | xgem-tx | xgem_tx | XGEM 发计数 |
| 0x230 | omci-channel-online | channel_available | OMCI 通道在线 |
| 0x231 | loid-auth | authentication_meaning | LOID 认证结果 |
| 0x232 | omci-rx-messages | rx_messages | OMCI 收消息 |
| 0x233 | omci-tx-messages | tx_messages | OMCI 发消息 |
| 0x234 | omci-parse-errors | parse_errors | OMCI 解析错误 |
| 0x235 | tcont-count | tcont_count | T-CONT 数 |
| 0x236 | gem-port-count | gem_port_count | GEM Port 数 |
| 0x237 | gem-iwtp-count | gem_iwtp_count | GEM IWTP 数 |
| 0x238 | vlan-rule-count | vlan_rule_count | VLAN 规则数 |
| 0x239 | vlan-ids | vlan_ids | VLAN 列表 |
| 0x23a | data-path-state | backend_state | 数据路径状态 |
| 0x23b | active-alloc-id | active_alloc_id | 当前 Alloc-ID |
| 0x23c | active-gem-id | active_gem_id | 当前 GEM-ID |
| 0x23d | data-path-errors | backend_error | 数据路径错误 |

**配置属性（24 个，add/set 参数表 + `config` 子菜单 schema）**：

| field_id | CLI 名 | UCI 段/键 | 说明 |
|---|---|---|---|
| 0x1f0 | mode | line0/mode | gpon/xgpon/xgspon/epon-1g/epon-10g-1g/epon-10g-10g |
| 0x1f1 | serial-number | line0/serial_number | 16 hex 或 4 字符 vendor + 8 hex |
| 0x1f2 | registration-id | line0/registration_id | default / 72 hex / ≤36 字节文本 |
| 0x1f3–0x1fc | omci.loid, loid-password, vendor-id, equipment-id, hardware-version, software-version, operator-id, omcc-version, disable-enhanced-security, alloc-id-timeout | line0_omci/* | 10 项 |
| 0x1fd–0x207 | oam.operator, loid, loid-password, vendor-id, model, equipment-id, hardware-version, software-version, firmware-version, chipset-id, ge-ports | line0_oam/* | 11 项 |

**子菜单**：`/interface pon config print`（24 配置）；`/interface pon omci print`（10，无前缀）；`/interface pon oam print`（11，无前缀）。父菜单 Tab 补全给子命令（config/omci/oam/print/get/export 等），不是属性名。

**WinBox 页**：`Interfaces → PON`，`path:[107,0]`，`autorefresh:1000`，`nameval:'Mode'`，`nonaddable:1`；标签页 Line（Mode/Serial/LOID/Line State/Registration ID）、OMCI（11）、OAM（10）、Status（0x208–0x211：lifecycle/onu-state/data-path/rx-power/tx-power/temperature/voltage/xgtc-rx/bursts/parse-errors）。

### 4.3 用户点名的状态项映射与缺口

| 用户要求 | 已有字段 | 说明 |
|---|---|---|
| LOS | `0x221 optical-signal`（bool）+ `0x220 line-state`（lifecycle） | 旧模型以 optical_signal=false 表示 LOS；provider 从 `ponctl status --json` 或 debugfs 取 |
| sync | `0x223 phy-status`、`0x224 xgtc-state`、`0x229 service-ready`、`0x225 onu-state` | 同步分层：PHY→XGTC→业务 |
| 光功率 | 收光 `0x222 rx-power`；**发光/温度/电压只在 WinBox 0x20c/0x20d/0x20e** | **缺口**：若 CLI 父菜单 print 要显示 Tx power/temperature/voltage，需新增状态 descriptor（如 0x23e–0x240，id 不得与 WinBox 页重复的约束要按 §1.7 第 2/8 条处理：可让 WinBox 页面改用同号或让状态页使用新号） |
| serial | 配置 `0x1f1 serial-number`；状态模型无独立 serial 字段 | 可选择新增只读状态 `serial`（如 0x241）从 `/sys/class/net/pon0/xpon/serial_number` 读回，或在 Line 页显示配置值 |
| 其他 | ONU ID、LOID 认证、OMCI 计数、T-CONT/GEM/VLAN、数据路径状态与错误 | 已在 30 状态内 |

> 注：上表字段/键来自旧工程 `pon_provider.c`/`build-pon-package.py`/`ros-pon.sh`；**最终参数/状态集合以 W7-A 的 PON 用户态/内核 ABI 盘点为准**。若 W7-A 暴露的键不同，`pon_map[]`/状态表/`.mem` descriptor 三处同步改。

### 4.4 组件拆分与注入点

| 层 | 组件 | 规约 | 落点 | 注入方式（RAM-only） | 回滚 |
|---|---|---|---|---|---|
| CLI 语法 | PON 菜单 `.mem` 包（菜单/descriptor/schema/add/set/preset/子菜单） | **S-8 数据层**（结构分析 + 逐字段记录 + 回滚） | initrd 内 `/ros/nova/lib/console/1342177280.mem`（base 0x50000000），或 `/ros/bndl/pon/nova/lib/console/1342177280.mem` 由 `overlay_bundles()` 复制 | 构建期放入 initrd 成员；parser 启动时加载 | 移除该成员即回到官方行为 |
| 服务 | 自有 nova provider（`/nova/bin/pon`） | 自有代码（PON R1 允许“独立 provider”） | initrd `/ros/nova/bin/pon` | loader 按 PRinf 名字启动（需表补丁） | 移除二进制 + 表补丁 |
| 路由 | PRinf/HDinf 运行期表补丁（程序名/id、path `/interface/pon`、feature/flags、hd[0] 回指） | PON R4 允许“内存表补丁”；三角色 loader/mproxy/parser | initrd `/ros/trace.so`（唯一 LD_PRELOAD 槽） | `compat_init` 在 chroot 后注入 `LD_PRELOAD=/trace.so` | 移除 `/trace.so` |
| WinBox | `roteros-<hash>.jg.gz` 新页 + `roteros.jg.gz` symlink + `roteros.info` | 纯数据（官方文件零修改；改的是 initrd 内副本） | initrd `/ros/home/web/webfig/` | 构建期注入；`make_gum_list()` 开机重建 `/ram/gum.list` | 恢复原 symlink/info/文件 |
| 内核桥 | 驱动 ABI（sysfs/debugfs/generic netlink/ioctl，最终由 W7-A/W7-B 定） | **S-9**（复用官方既有注册机制/契约号段；不改官方 ELF；不改冻结调度层） | provider 内 C 代码（socket/sysfs/debugfs）；内核驱动由 W7-A/B | provider 运行时直接调用；无新用户态可见协议 | 卸模块 + 移除 provider |
| 配置存储 | provider 自有配置（PON 配置值） | 自有代码 | **本镜像无 `/etc/config`**（rootfs `/etc` 只有固件文件）；候选 `/ram/pon.conf` 或运行时创建 `/etc/config/pon` | provider 打开/写入（RAM） | 删除文件 |

**注入链路（一次启动）**：initrd 成员 → compat_init → `/ros` chroot → `LD_PRELOAD=/trace.so` 改写 libumsg 表（loader/mproxy/parser）→ loader 启动 `/nova/bin/pon` → parser 加载 `1342177280.mem` → mproxy 按 HDinf 把 `path:[0x6b,0]` 路由到 provider handler 0 → CLI add/set/getall 与 WinBox Apply 共用 provider 字段映射与配置存储。

### 4.5 内核契约桥选项排序（S-9 视角）

| 排序 | 选项 | 既有先例/出处 | 对 provider 的要求 | 对内核/驱动的要求 | 适配性评估 |
|---|---|---|---|---|---|
| 1 | **sysfs + debugfs**（`/sys/class/net/pon0/xpon/*`、`/sys/kernel/debug/airoha-xpon*`） | 旧 provider `pon_provider.c` 第 17–19/991–1009 行；`compat_init` 注释明确预期 `pon0/xpon` sysfs | 普通 C open/read/write；状态文本解析；无协议版本 | 驱动导出属性文件（W7-A/B） | 状态读取最简、最稳；配置写入适合少量标量（mode/serial/reg-id）；结构化能力弱 |
| 2 | **generic netlink `xpon`**（`SET_LINE=2`，attrs IFINDEX/MODE） | 旧 provider 第 539–764 行；PONWRT airoha-xpon ABI | `socket(AF_NETLINK,NETLINK_GENERIC)`、CTRL_CMD_GETFAMILY、ACK+`SO_RCVTIMEO` | 驱动注册 genl family 并保持 ABI（W7-A/B） | 适合模式/线路等结构化配置；需 ABI 稳定性与错误码；与数据面框架一致性好 |
| 3 | **SIOCDEVPRIVATE ioctl 0x89F0–0x89FE** | 官方 switch 契约清单：本板用户态真正在用的控制通道；S-9 要求优先复用官方号段 | ioctl(fd, 0x89Fx, &req)；需知道子命令/结构 | netdev 实现 ioctl 分派（W7-A/B 若采用） | 官方 RouterOS 习惯路径，但 PON 不是 switch；除非框架已定义 PON 子命令，否则不建议新造语义 |
| 4 | **NETLINK 27/29/30/31** | 项目既有事实：27/29/30/31 为 RouterOS 控制面；31 与 switch 绑定（`wp12s_switch_contract_inventory.md`） | 需按协议构造消息 | 对应内核 family | 与 PON 无既有语义；S-9 明确“官方已定义契约号段优先复用，不新造用户态可见协议”——PON 不应占用/重解释这些家族 |
| 5（否决） | **UMSG 直接发给官方 `net` handler** | 官方 `net` 无 PON handler；PON 菜单 handler 是我们自己的 | — | — | 不可行；且会让菜单逻辑依赖官方 net 的未定义行为 |

**排序原则**：先看 W7-A/W7-B 已选的“当前数据面框架”契约（用户约束 3）；菜单 provider 只做该契约的客户端，**不得另开第二条控制路径**。若框架同时提供 sysfs + genl，则状态走 sysfs/debugfs、配置走 genl（或框架指定的 ioctl），并在 provider 内统一校验/回滚。

---

## 5. 约束清单（菜单集成必须逐条满足）

### 5.1 官方二进制零修改（R1/R4，任务书硬规则）
- `/nova/bin/*`、`/nova/lib/*`、`loader`、`mproxy`、`parser`、`net`、`libumsg`、`libc`、官方 console `.mem`、官方 bundle 全程只读；本波基线哈希见 §2.1，任何构建后须复核不变。
- 允许的只是：自有 `.mem` 数据文件、自有 provider、自有 `/trace.so` 表补丁、自有 JG 副本、自有内核模块（W7-A/B）。PON R4 明文：“运行期只允许内存表补丁/独立 provider；不得写入或替换官方二进制；不得用 LD_PRELOAD/注入改写官方 ELF 的**磁盘内容**；补丁必须说明只影响 RAM、重启消失。”

### 5.2 S-8（官方 `.mem` 等数据文件修改）
五要素缺一不可：结构分析文档 + 无损解析/回写工具；逐字段 diff/理由/依据/验证；修改后哈希登记、原件可回滚；只经 initramfs RAM 生效、不写 flash；行为以官方二进制为准、超官方奇偶须显式标注。
- 本镜像已有 `wp12t` + `memtool.py`（主 DB）作为结构分析与工具基础；PON 包若基于 advanced-tools 模板生成，还须补一份 **7.26beta7 advanced-tools 记录/偏移分析**（本报告 §2.4 已给初版实测，设计波补全 descriptor/命令表语义）。

### 5.3 S-9（新增平台后端模块/内核契约）
- 允许新增平台后端模块，经官方既有注册机制挂接；不修改官方用户态 ELF；不修改冻结模块调度层；官方契约号段（0x89F0–0x89FE、NETLINK-31）优先复用，不新造用户态可见协议；仍走 S-7 五步（REA→源码→QEMU→RAM 上板→入库）与 S-1 证据格式。
- 对菜单层的影响：provider 只使用 W7-A/B 选定的契约；若框架新增 PON 后端模块，菜单 provider 必须消费同一契约。

### 5.4 PON R1–R10（继承，除 R7 菜单禁令外全部有效）
- R1 官方用户态原样；禁止修改/替换/重打包/patch 官方 ELF/库/console `.mem`；只允许增加自有内核/兼容层代码、initramfs 组件、启动参数、RAM 运行期补丁/独立 provider。
- R2 只 RAM 启动、不写 flash；验收须 `write-sect-since-reboot=0` 与 `write-sect-total=0`。
- R3 不克隆身份/license；测试 MAC 只用实验室地址。
- R4 见 §5.1。
- R5 只通过 SSH/Telnet/WinBox Terminal 的交互式 RouterOS CLI 配置/读取；REST/API 不作为验收证据；Linux/compat shell 只读观测。
- R6 不谎报 offload；无真实计数器/寄存器/负向对照不判 PASS。
- R7 **菜单禁令已被今日用户指令取代**（见 §5.6）；其余“PON 作为普通以太口”的语义以 W7-A/B 为准。
- R8 可复现与证据：源码/脚本、构建命令、哈希、验收记录；每例清理，export 0/0。
- R9 仅实验室授权使用。
- R10 凭据不入库（不写文档/脚本/提交）。

### 5.5 任务书硬规则（本波）
- 不上板、不 QEMU、不 git；官方文件零修改；不落凭据；不派生 agent；不写交接文档。

### 5.6 PON R7 菜单禁令的取代记录（设计波必办）
- `AGENT_RULES.md` PON R7 原文：“不得恢复自定义 nova provider/console `.mem`/WebFig PON 菜单；`/interface pon` 必须返回 `bad command name pon`。”
- 本任务书明确：该禁令由**今日用户指令**取代（PON 菜单级集成是用户明确要求）。设计波须按 S-1 格式落一条**豁免/偏差条目**：记录用户原话、时间、影响面（`/interface pon` 从 `bad command name` 变为可用菜单；官方基线探针输出改变）、回滚方式（移除 `.mem`/provider/trace.so/JG 即恢复 `bad command name`）、验证证据。
- 这是**有意的 beyond-parity 偏差**，不是官方行为；所有验收报告须显式标注。

### 5.7 2026-12-03“运行期内存补丁也不行”引语的范围冲突（须裁定并记录）
- `wp12as_s8_s9_feasibility.md`（sha256 `ffc7ec147c149c44418b3a5af8916ed6527f2775f52985a4e3b7c5a777a2945`）记录用户 2026-12-03 原话：“官方 RouterOS ELF 一律不得修改——磁盘不行，运行期内存补丁也不行。” 该文据此把 C17/C18/C20–C25 全判 (v)。
- 但 `AGENT_RULES.md` PON R4（现行常设规则）明文允许“内存表补丁/独立 provider”，且本任务书把 runtime table patches 列为既定扩展机制。
- 处理建议：设计波在开工前落一条**范围裁定**：确认 2026-12-03 引语只适用于 switch Class B 波次，PON 菜单沿用 PON R4；若用户本意是全局禁止运行期表补丁，则本方案的表补丁层不可用，需退化为 **纯 `.mem` + 独立 provider 但无 PRinf/HDinf 路由**（不可行，因为 loader 不会启动 provider、mproxy 不会路由）或 **roscli.conf shell clone**（仅单 `cmd`，不能属性页）——即 PON 菜单需求将无法按属性页实现。故该项必须在设计波第一步裁定，不得默认跳过。

### 5.8 SW-13 官方 `.mem` 已验证状态不得回归
- 官方主 DB `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`；SW-13（sha256 `e769d594a098b5d85002663e8c7992b1158bd1c9a4e5426fd8decfe26234e733`）在 QEMU 回退例验证：40 探针 **absent 40/0/0**、S1 七菜单 7/7 IDENTICAL、TAB 补全精确 13 项、0 Oops/BUG/panic、20 模块在位。
- 对 PON 菜单的约束：
  1. **不要改主 DB**（roscli 路径虽可用，但会改变 guest 内 `sha256sum /ros/nova/lib/console/1073741824.mem`，与 SW-13 §7 检查项冲突）。优先独立 `.mem` 包（0x50000000），主 DB 保持 `77810ccc`。
  2. PON 菜单挂在 `/interface` 下，不改 `/interface/ethernet/switch` 子树；SW-13 的 40 探针/TAB-13/S1 七菜单预期不受影响，但设计波仍须在 QEMU 里复跑同一套 SW-13 检查作为回归门。
  3. 若 PON 包放进 `/ros/bndl/pon` 由 `overlay_bundles()` 复制，须确认复制不覆盖任何官方文件（包内只含 `nova/lib/console/1342177280.mem` 等自有路径）。

### 5.9 模块表预算（ros.insmod）
- `compat_init.load_extra_modules()` 每个列表 `char insb[256]`（`ROS_INSMOD_RESOLUTION.txt` sha256 `9a11888f…`；`load_module_list()` 同 256 缓冲）。
- Board #56 实测（`proc_cmdline.txt` sha256 `bfb2f451…`）：`ros.insmod` **15 项 / 216 B**；`ros.insmodlate` **7 项 / 80 B**；合计 296 B。
- 余量：早列表 256−216 = **40 B**（足够一个短名 PON 模块，如 `/airoha_eth.ko` 14 B、`/airoha_xpon.ko` 16 B，但要含逗号/路径）；晚列表 176 B 余量。若 W7-A/B 需要多个/长名模块，应放 `ros.insmodlate`，或改 `compat_init` 缓冲（自有代码，须 QEMU/上板证据）。DTB 内旧 bootargs 只有 12 模块，上板必须瞬态 setenv（839 B），不 saveenv。

### 5.10 initrd 双路径与容量
- `/ros` 可能来自 initramfs（生产）或 `/dev/vda` 只读挂载（QEMU/兼容）；PON 组件必须放 initrd 的 `ros/...` 成员，才能在生产路径生效。
- 生产 initrd 为 symlink 视图形态（99,732,056 B）；新增成员（`.mem` ~30 KB + provider ~35 KB + trace.so ~6 KB + JG ~950 KB）约 1 MB，须用 `b18_patch_initrd.py`/`wp12w_patch_initrd.py` 的成员级工具，验证成员数/其它成员逐字节不变。

### 5.11 单一 LD_PRELOAD 槽
- `/trace.so` 是全镜像唯一 preload（`compat_init` 仅在 `/trace.so` 存在时设 `LD_PRELOAD`）。若未来还有其他表补丁（如 PON + Music），必须合并为一个 `.so`，否则后加载者覆盖 `LD_PRELOAD`（环境只有一个值）。

### 5.12 WinBox 缓存与 gum.list
- 注入后必须轮换 `roteros.info` 的 `unique`/`size`（本镜像含 `version:"7.26beta7"`，保持不变）；`roteros.jg.gz` symlink 指向新内容哈希文件；`make_gum_list()` 开机自动重建 `/ram/gum.list`，**不要**手写 `/ram/gum.list`（会被覆盖）。

### 5.13 配置存储
- 官方 rootfs 无 `/etc/config`（`work/rootfs/etc` 只有 `.fwf`/license 等）；旧 provider 的 `/etc/config/pon` 在真机不存在。设计候选：`/ram/pon.conf`（tmpfs，RAM-only 语义最清晰）或 provider 启动时 `mkdir -p /etc/config` 后创建（同样 RAM-only，但污染官方目录树语义）。须在设计中定稿并写入 provider。

### 5.14 验收口径
- 只走交互式 RouterOS CLI（PON R5）；WinBox 用真实客户端 + `winbox_pon_check.py` 模板；REST 不作为证据；每步留 transcript/截图/哈希；非法值拒绝不落盘；重启后菜单仍存在（由 initrd 重新注入）。

### 5.15 凭据/身份/合规
- 不写任何凭据（R10）；不克隆 license/身份（R3）；仅实验室（R9）；无 flash 写（R2）。

---

## 6. 开放问题（设计波输入）

| # | 问题 | 建议默认 | 依据/待办 |
|---|---|---|---|
| Q1 | 菜单挂 `/interface pon` 还是根 `/pon`？ | **`/interface pon`**（接口类型的官方命名惯例），保留 `PON_ROOT=1` 作为 grammar 对照 | SKILL.md §3/§5；route-a §10.5 提到 `/interface` 下 `print detail` 限制、根级 `/pon` 可正常 `print detail`；7.26beta7 须 QEMU A/B |
| Q2 | 复用 calea 槽/id 0x6b 还是新程序槽？ | 先用 REA 在 7.26beta7 PRinf 表中找 `isSuppressed`/未用项；若 calea 仍空闲则复用 0x6b（旧页面 `path:[107,0]` 不变） | route-a §2；7.23.8 的 PRINF_CALEA=8 不能直接假定 |
| Q3 | provider ABI（`_ZTVN2nv7HandlerE`、`LooperC2` 27 参数、字符串 helper） | 用服务器端 REA（`work/pseudocode_user/lib__libumsg.so`，target sha256 `e8182610…`）重导；skill 的 7.23.8 常量仅作参考 | `docs/05-adapting` §1；R-07 要求 REA |
| Q4 | 状态字段是否补 Tx power/temperature/voltage/serial？ | 建议补：新增状态 descriptor（0x23e+），provider 顶层同号；WinBox Status 页保持 0x20c–0x20e 或改用新号，避免 id 重复 | §4.3；SKILL.md §5、route-a §4（id 唯一） |
| Q5 | 配置存储位置 | `/ram/pon.conf`（或 provider 私有路径），避开官方 `/etc/config`；CLI/WinBox 共用 | §5.13 |
| Q6 | 状态来源：sysfs/debugfs vs `ponctl/pondctl` | 优先 debugfs/sysfs（skill 禁止 exec）；若 W7-A 的 PON 用户态提供 ponctl 且无 sysfs 等价物，再评估受控 exec（须记录偏差） | docs/02 §7–§8；旧 provider 新版有 exec fallback（§3.1），需取舍 |
| Q7 | PON 模块放早列表还是晚列表 | 按 W7-A/B 的依赖顺序；早列表余 40 B，一个短名模块可放；多个/长名放晚列表或扩缓冲 | §5.9 |
| Q8 | R7 豁免/2026-12-03 范围裁定 | 设计波第一步落两份记录（§5.6/§5.7），再开工 | 规则要求 |
| Q9 | `.mem` 包安装方式：直接 `/nova/lib/console/` vs `/bndl/pon` overlay | 直接放 `/ros/nova/lib/console/1342177280.mem` 最简单；`/bndl/pon` 方案须确认 `hasPackage`/overlay 行为 | §2.2、§2.3 |
| Q10 | 多 PON 线（pon0/pon1）还是单对象？ | 单对象（object 0）先落地；多对象需 AMap 分页/add/remove，成本高 | docs/05 §4 |
| Q11 | provider 启动方式：loader 按 PRinf 自动启动 vs `ros.bg` 手工启动 | 优先 loader 自动（PRinf name → `/nova/bin/pon`）；`ros.bg=/nova/bin/pon` 作为诊断 | route-a §6；旧工程 `pon-provider-start` 是诊断 |
| Q12 | WinBox 程序 id/对象 id | 若 Q2 复用 0x6b 则 `path:[107,0]` 不变；否则同步改 `pon.jg`/HDinf | SKILL.md §5 |

---

## 7. 待证清单（设计波必须闭环）

1. **7.26beta7 `libumsg.so`**：`_ZTVN2nv7HandlerE` 地址；由它反推 base；PRinf/HDinf 的 base 偏移、stride（可能仍是 0x1c/0x38）、count；`nv::Handler` vtable 的 `handle`/`handleCmd` 槽索引；`LooperC2`/`HandlerC1` mangled 符号存在性（REA，服务器端；target `e8182610…`）。
2. **7.26beta7 可用程序槽**：`isSuppressed`/未使用 PRinf 项；feature 指针（复制 `net`）与 flags/extra（复制 `mproxy`）的实际字段值；calea/id 0x6b 是否空闲。
3. **7.26beta7 `.mem` 生成常量全图**：本报告 §2.4 已给 root/tool/netwatch/schema/add/set/print/descriptor 的初版实测；还须确认：set 目标 descriptor（`copy-from` 0x458021a8 是否等价于 7.23.8 的 `number`）、brief 列向量位置、子菜单克隆记录长度（7.23.8 为 0x8c）、`+0x78` 在 7.26beta7 是否仍为 marker（本波实测 netwatch 的 marker 在 `+0x70`，与 wp12t 的 switch 类一致；7.23.8 的 `+0x78` 不能沿用）。
4. **7.26beta7 parser 加载行为**：新增 `/nova/lib/console/1342177280.mem` 是否被 `getAllDirs` 扫描（wp12t 显示主循环扫 `/nova/lib/console`；bundle overlay 后路径相同）；是否需要 `hasPackage` 为真。
5. **`/interface pon` grammar**：7.26beta7 下 `/interface pon print`/`print detail`/`set 0`/`add` 的行为；若受父菜单 grammar 限制，评估根级 `/pon` 变体（`PON_ROOT=1`）。
6. **WinBox 7.26beta7**：真实 WinBox 4.0.x 下 `Interfaces.c` 插入后的类型标签/标签页/双向同步；`roteros.info` 轮换后的缓存行为。
7. **provider 状态/配置契约**：W7-A/W7-B 最终 PON ABI（sysfs/debugfs/genl/ioctl 的路径、命令、属性、超时）；菜单 provider 的字段模型与其逐项对齐。
8. **状态缺口**：Tx power/temperature/voltage/serial 的 CLI 状态 descriptor 方案与 WinBox id 唯一性。
9. **配置存储**：`/ram/pon.conf` vs 运行时 `/etc/config`；CLI 与 WinBox 共用；重启即失的语义告知。
10. **SW-13 回归**：新增 PON 包后，主 DB 仍 `77810ccc`；40 探针 absent 40/0/0；TAB-13；S1 七菜单 7/7；QEMU 复跑。
11. **模块表**：PON `.ko` 名称与位置（早/晚列表）及 255B 预算；`ros.insmod`/`ros.insmodlate` 最终行。
12. **表补丁三角色**：7.26beta7 的 parser 是否也加载 libumsg（旧工程按角色 parser 打补丁），以及 loader/mproxy/parser 三份副本的表地址是否一致（各自的 base 由 vtable 反推，不能假定相同）。

---

## 8. 判定

**MACHINERY-MAPPED**

理由：
1. 菜单级扩展的完整机制在权威 skill、旧 PON 工程与本镜像 compat_init/roscli/memtool 中均有落地证据；不是从零设计。
2. PON 菜单的组件拆分（`.mem` 数据 / provider / 表补丁 / WinBox / 内核桥 / 配置存储）清晰，注入点（initrd `/ros`、`/trace.so`、`/nova/lib/console`、`roteros.info`）全部为 RAM-only 且可回滚。
3. 7.26beta7 的迁移风险已具体化为可执行项：模板 DB 结构实测存活（偏移已给出）、libumsg ABI 用既有 REA 语料重导、parser 加载/grammar/WinBox 用 QEMU 验证（S-5）。
4. 约束清单完整；两个政策口（PON R7 取代、2026-12-03 引语范围）已显式列出，须在设计波第一步落记录，但不构成机制性阻断。

未发现必须先改官方二进制才能实现的环节；未发现缺少工具或数据源的环节。进入设计波的前置动作见 §5.6/§5.7/Q1–Q3。

---

## 附录 A — 官方输入哈希基线（本波只读核对）

| 文件 | sha256 |
|---|---|
| `work/rootfs/lib/libumsg.so` | `e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394` |
| `work/rootfs/lib/libc.so` | `602fce64b23fb92598f98855159fae31369a55dd05498d2f7b664e0362e76f55` |
| `work/rootfs/nova/bin/loader` | `50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660` |
| `work/rootfs/nova/bin/parser` | `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd` |
| `work/rootfs/nova/bin/mproxy` | `e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751` |
| `work/rootfs/nova/bin/net` | `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95` |
| `work/rootfs/nova/lib/console/1073741824.mem` | `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` |
| `work/rootfs/bndl/advanced-tools/nova/lib/console/1166016512.mem` | `a9dbf0e7ba12b27bf831a2df3fead5faacba43f28ef8655d3868d1585ecc465d` |
| `work/rootfs/home/web/webfig/roteros-570de9d592d71b24.jg.gz` | `95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f` |
| `work/rootfs/home/web/webfig/roteros.info` | `75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6` |
| `$S/AGENT_RULES.md` | `327ed0dc878611d9896dbf9ef9a7432da8e94e9406c6ca62d21afd032d2a69a2` |
| `$S/handoff_20261207_1655/HANDOFF.md` | `da17de513064d8fdd1f80a87d6db2a1794b0e41d790d1fa2e35d38b4c98b4ac3` |
| `$S/board56_boot_20261207/10_health/proc_cmdline.txt` | `bfb2f45161127fce9bf4d2aa44e095b89494e267cdfc58cf1f4226611d0d931b` |
| `$S/board56_boot_20261207/report.md` | `fa43dac1c31ba09b7f5807809e78889af0275103b720784bd7f7d80bcdb4338b` |

## 附录 B — 引用文件索引（服务器，全哈希）

- `$S/switch/wp12t_console_mem_structure.md`（`8bcd003ccd97bce91aa80941a455e05c4639796416690fe26cdc87b6e07dd9d5`）
- `$S/board2x_tools/memtool.py`（`00d2918af9bca9ed7124849f5191f4db31fff30c2caf9c57ce777b333315c090`）
- `$S/acceptance_726/sw13_mem_revert_20261207.md`（`e769d594a098b5d85002663e8c7992b1158bd1c9a4e5426fd8decfe26234e733`）
- `$S/acceptance_726/small_items_disposition_20261207.md`（`a8941be504d71254e46de059bd863a6d05ce464bc8dd3259ae4bf47ed96e09a1`）
- `$S/switch/wp12w_music_handler_gate_and_mem_mount.md`（`58adc6113a42f578cfc45fec72e514419d07a8587e18eb3cb7e4150504bf5944`）
- `$S/switch/mem_evidence/06_mount_edit_draft.md`（`f701f62e90d67cf64421a1dc3deb56b3cd2958914221c3241fb09172985f62f7`）
- `$S/switch/mem_mount_evidence/tools/wp12w_patch_initrd.py`（`88a128c6c2e6053f2559efc03556ca558e229a12836ff5db414397ba6de07a0e`）
- `$S/switch/wp12s_switch_contract_inventory.md`（`8253a2cbbd6d71ac4a7ee4687d0ddc0e3611b453e9ca2d57a39742e7ffea7e3f`）
- `git/opros_build/build/compat/compat_init.c`（`99d90545350a1e8fe1e13783b3b1d0f150eb89b12f9f2393c29a57b52bbf24de`）
- `git/opros_build/build/initrd/ROS_INSMOD_RESOLUTION.txt`（`9a11888f2f5715830a4b8781c69aa55763a90a4037f6ea12729d7b7bedd86f9a`）
- `git/opros_build/build/initrd/b18_patch_initrd.py`（`087202ff4979e76aba6a752e77d149bae841742c445efa2ede0c4ecc261c9613`）
- `git/opros_build/opros_dev/docs/notes/switch/wp12as_s8_s9_feasibility.md`（`ffc7ec147c149c44418b3a5af8916ed6527f2775f52985a4e3b7c5a777a2945`）
- `/home/free/xg-ros/pon/**`（§3.1 全表）
- Windows 权威 skill：`E:\project\ipq_router\XG-040G-MD\doc\20261123-180646\code\skills\{ros-add-cli,routeros-route-a-extend}\**`（§1.1 全表）

（完）
