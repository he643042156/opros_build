# W14-A — WinBox PON 页条目类型修订 + 删除独立 PON Config 页 + 条目增长生命周期修复（Boot #67）

- 波次：W14-A（2026-12-08）；范围：服务端 REA + 实现 + Boot #67 FIT；**未上板、未 git、未触碰 TFTP/继电器/串口/板级锁，AX3 常驻 QEMU 未触碰**。
- 交付根：`$S/pon_campaign/winbox_pagefix_20261208.md`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 工作目录：`$W = $S/pon_campaign/winbox_pagefix_20261208_work`
- 基线：Boot #66（生产 initrd `5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156`，FIT `f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d`）；kernel #149 `5402b2ba…`、DTB `cd34284b…` 未变。
- **S-5 特批（逐字，2026-12-08）：“这次特批不用qemu验证 直接上设备验证”**。本波未启动/未复跑任何 QEMU；下文把“历史波次 QEMU 已证”与“本轮直接上板首验”逐项分开标注。

---

## 0. 判定

**PAGE-FIX-READY（静态/构建口径，Boot #67 镜像已生成）**，全部用户可见行为转为**上板首验**（B 行，见 §7.3）：

1. **PON 页条目类型修订（静态完成）**：pon1→PON 页内已有的 9 个配置条目，其字段类型/取值集合改为与 PON Config 页一致：Mode → 下拉（7 值含空，官方 enm u1800）、OAM Operator → 下拉（ieee/ctc，u1801）、Disable Enhanced Security → 下拉（0/1，u1802），其余 6 项文本；宽度同步为 config 页的 110/80。
2. **独立 PON Config 页删除（静态完成）**：删除 v13a 插入 `Interfaces.c` 的 `{name:'PON Config',type:'map',path:[108,0],…}` 页定义（v14a JG 中 `PON Config` 出现次数 = **0**）；`.mem` `config` 菜单保留为数据后端，PON 页 status 绑定（`path:[108,0]`）继续取数。
3. **条目增长根因修复（静态完成，需裁定）**：根因 = provider 的 AMap 注册省略 `0xfe0001`，mproxy 每次注册分配新 id（≥1），而 getall 回复对象 id=0；客户端 `AMapMirror` 只按 `0xfe0001` 去重，故同一对象出现两行、且多次注册/重启会继续增长。修复 = provider fix11 在注册与 getall 两侧统一固定对象 id `0x40000108`（mproxy AMap 合法区间 [1,0xffffffff]），重复注册被 `0xfe0007` 拒绝而不产生新对象。
4. **只读性必须如实声明**：`status` 是官方只读元素（官方 19 处 status 子字段全部 `ro:1`；status 仅有 `type/c/path/cmd` 属性；W12-A QEMU 实测 status 表单 Apply 不下发 SET）。因此 9 行是**类型正确的只读控件**；WinBox 选择不会提交。写路径仍为官方 CLI `/interface ethernet pon config set`。若用户要求 WinBox 可选并 Apply 生效，最小官方改动是把 `status` 换成官方 `item` 元素（path `[108,0]`、`autostart:1`、带类型字段；官方先例 Services→Web Server item 页签）——按用户“直接删掉独立页、条目在 PON 页都有”的指令本轮**未**实施，仅登记。
5. **provider fix11 基于 fix10（数值别名）+ 生命周期增量**：W13-A 的 fix10（数值枚举别名）此前为探针未出货；本轮为让 PON 页 enm 行有值，必须携带 fix10 的 `insert_aliases`。故 provider 越界增量 = fix10 数值别名 + W14-A 生命周期修正，**需协调者/用户裁定**；回退见 §6.4。

---

## 1. 用户指令（逐字要点）

1. 首报：**“不对,interface单独产生了pon config页,并且里面的条目打开后还一直在加,你应该修订pon1->pon页里面的条目类型”**
2. 澄清：**“注意pon config独立页的条目在 pon1→PON 页内都有,这里只是需要去把 pon1→PON 页里的条目属性按照pon config去设置,比如mode条目做成下拉选择等”**
3. 细化：**“不用隐藏独立pon config页,直接删掉不需要,里面的条目在 pon1→PON 页 都有”**
4. 特批：**“这次特批不用qemu验证 直接上设备验证”**（2026-12-08，S-5 例外，已登记）。

技术取舍：删除的是 **JG 页定义/Interface 树入口**；`.mem` `config` 菜单作为数据后端保留（PON 页 status 绑定与 CLI 都依赖它）。v14a 证明独立页纯由 JG 插入产生，与菜单存在性无关（§4.2）。

---

## 2. 复现证据（历史 QEMU，W13-A 同一 Boot #66 栈；本轮未复跑）

用户两个症状在 W13-A 的 QEMU 证据中均可复现（同一 JG v13a + provider fix9，与板卡 Boot #66 文件级 parity）：

| 证据（Windows 侧 `doc/20261208_1359/shots_wp13a/`；其中 `qf_mode2_04_after`、`qf_text_02`、`offpon_pon` 亦在 `$S/pon_campaign/winbox_apply_20261208_work/evidence/`） | 内容 |
|---|---|
| `qf_dis_00.png` | Interface 类型栏出现独立 **PON Config** 页签（与 Interface/Ethernet/…/LTE 并列） |
| `qf_mode2_01_form.png` | PON Config 页打开、编辑框打开时列表 **1 行**（状态栏 `1 ✓ 1`） |
| `qf_mode2_04_after.png` | 同一会话 Apply 后列表 **2 行**（状态栏 `2 ✓ 1`），两行值相同 |
| `qf_text_01.png` / `qf_text_02.png` | 文本项测试：Apply 前 1 行、Apply 后 2 行（重复同一现象） |
| `offpon_pon.png` | 官方 PON 标签内 9 个增补条目全部为**纯文本框**（Mode=gpon、Operator ID=W13A、Disable=0、…），Apply 置灰 |

结论：症状 (a) 独立页 = v13a JG 插入；症状 (b) 条目增长 = 每次 Apply/注册把同一对象的另一个 id 实例加入客户端镜像（§3）。用户板上所见与 QEMU 证据同构。

---

## 3. 根因（REA，官方二进制）

工具：REA 6.10.1 + Ghidra 12.2（服务器侧，ARM32）。对象：`libubox.so f4900bf4…`、`libumsg.so e8182610…`、`mproxy e4cf19cd…`（与 W12-A/W13-A 基线一致）。

### 3.1 官方 AMap 注册语义（libubox `AMap::cmdAddObj` @0x185c8，体 0x185c8–0x189d7）

- 读取 `0xff001e`（对象类型，字面量 @0x189dc）与 `0xfe0001`（对象 id，字面量 @0x189e4；VA→file offset 由 REA `address-to-file-offset` 得 0x85c8/0x89dc 交叉核对）。
- **`0xfe0001` 缺省（-1）→ 调 vtable+0xd0 分配一个新 id**（@0x18800）；随后 vtable+0xa4 建对象、`piVar4[1]=id`、`tree_base::insert_unique`（@0x186b4–0x188a0）。
- **显式 id 分支**（@0x18638 起）：id 必须落在 `[AMap+0xf0, AMap+0xf4]`；`Allocator::isAllocated` 为假且树查找到达 end → 调 vtable+0xd4 按该 id 建对象；否则 `nv::errorMsg(0xfe0007)`（id 已存在/重复），**不会替换**。
- 错误字面量：`0xfe0004`（类型/越界）、`0xfe0007`（重复）@0x189e8/0x189ec。

### 3.2 mproxy AMap 的 id 区间 = [1, 0xffffffff]（关键）

- `mproxy` 的 `FUN_0001c0d8` 在 0x1c35c 调用 `AMap::AMap`：汇编实参 r3=**1**、stack[0]=**0xffffffff**（`0x1c348: mvn r3,#0x1; str r3,[sp]`，`0x1c354: mov r3,#0x1`），即 `Allocator(1, 0xffffffff)`。
- `AMap::AMap`（libubox @0x191d0）把该区间存入 `AMap+0xe0` 的 Allocator，对应 cmdAddObj 检查的 `+0xf0/+0xf4`。**故对象 id 0 非法**，显式注册必须 ≥1。

### 3.3 客户端镜像语义（libumsg）

- `AMapMirror::notify` @0x59468：遍历回复 `0xfe0002` 数组，逐对象读 `0xfe0001`（id）与 `0xfe0013`（dead），调 `notifyObj`。
- `AMapMirror::notifyObj` @0x57a28：按 `0xfe0001` 在树中查找；**已存在且 alive → 替换该对象 payload；不存在 → 插入新对象；dead → unlink**。**去重键只有 id**。
- `AMapMirror::onGetObjs` @0x59558：有 `0xfe0003` 游标 → 续页 getall；无游标 → `cleanupDead()`。`cleanupDead` @0x583b8 只删除 dead 标记对象。
- `ASecMap::cmdGetAll` @0x62910：官方回复对象数组的每个对象带 map id；仅在还有后续对象时插 `0xfe0003`。**移除 0xfe0003 游标不是增长根因**：游标只控制分页，去重仍按 id。

### 3.4 与本 provider 的差异（根因结论）

- fix9 的 `publish_pon_object`（源码 §2272）**不发顶层 `0xfe0001`** → mproxy 每次接受注册都分配**新 id**（≥1）。
- fix9 的 getall 回复对象 id 恒为 **0**（`MsgInsertU32(sub, 0xfe0001, 0)`，§1686）。
- 客户端因此把“mproxy 注册对象（id=N）”与“getall 对象（id=0）”视为**两个不同对象** → PON Config 页两行；fix9 的“首个 getall 补发注册”在启动 publish 丢失时会再产生一个 id；provider 重启会继续累加。W13-A QEMU 的 1→2 行（Apply 后）与 mproxy `AMap::cmdSetObj` @0x18a68 / `Handler::notifyChange` 的变更通知路径一致（精确触发时序未单独隔离，登记为推断）。
- **修复不变量**：注册 id 与 getall id 必须相同；且注册必须幂等。

---

## 4. 实现

### 4.1 provider fix11（fix10 + 生命周期修正；需裁定）

- 基线：`provider_fix10.c`（W13-A 数值枚举探针，二进制 `daddbc50…`，47,724 B）。
- 增量：
  1. `#define PON_OBJECT_ID 0x40000108u`（mproxy AMap 合法区间 [1,0xffffffff] 内、远高于顺序分配器；程序标记 0x6c=108）。
  2. `publish_pon_object`：顶层插 `MsgInsertU32(msg, 0xfe0001, PON_OBJECT_ID)`；payload 改为复用 `build_pon_reply(0)` 的 `g_pon_props_vec`（真实配置/状态块），替换旧的 111/222 占位 u32。
  3. `build_pon_reply` 的 getall 对象 id：`0xfe0001 = PON_OBJECT_ID`（与注册一致）。
  4. 保留 fix9 的“首个 getall 补发注册”；重复注册被 `0xfe0007` 拒绝，不产生新对象（幂等）。
- 构建（服务器，与 fix9/fix10 的 GLOB_DAT 形态一致）：`arm-linux-gnueabihf-gcc -marm -O2 -fPIC -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables -nostdlib -nostartfiles -nodefaultlibs -Wl,--dynamic-linker=/lib/libc.so -Wl,-e,_start -o pon-provider-fix11 start.S provider_fix11.c -L<rootfs>/lib -lumsg -luc++ -lc`。
- 产物：源 `provider_fix11.c` sha **`181a30cc571ecafca3b9cb078171ac062e37e1b40863551694dab4e859ead152`**（78,909 B）；二进制 `pon-provider-fix11` sha **`864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a`**（47,724 B，ELF32 ARM EABI5 hard-float EXEC，INTERP `/lib/libc.so`，NEEDED libumsg/libuc++/libc，51 imports）。
- 导入符号与 fix10 参考二进制**逐项相同**（51/51，`comm` 双向空差）；`_ZTVN2nv7HandlerE` 为 `R_ARM_GLOB_DAT`（非 R_ARM_COPY，与已证 fix9/fix10 形态一致）。

### 4.2 JG v14a（数据修订，单一 9 字段块）

- 基线：W12-A 最终 JG 解压 `a635423a1a8ed838…`（949,632 B，**不含** PON Config 页）。
- 变更：唯一一处替换 status 元素（`[2,'c',5,'c',99]`，`type:'status',path:[108,0],cmd:0xfe0004,on:'pon'`）的前 9 个子字段，采用 W13-A v13b **QEMU 已证的数值枚举构造**：

  | # | 名称 | 类型 | id | 宽度 | values |
  |---|---|---|---|---|---|
  | 1 | Mode | `enm` | `u1800` | 110 | `['','gpon','xgpon','xgspon','epon-1g','epon-10g-1g','epon-10g-10g']` |
  | 2 | Operator ID | `string` | `s1f9` | 110 | — |
  | 3 | Disable Enhanced Security | `enm` | `u1802` | 80 | `['0','1']` |
  | 4 | Alloc ID Timeout | `string` | `s1fc` | 80 | — |
  | 5 | OAM Operator | `enm` | `u1801` | 80 | `['ieee','ctc']` |
  | 6 | OAM Model | `string` | `s201` | 80 | — |
  | 7 | OAM Firmware Version | `string` | `s205` | 110 | — |
  | 8 | OAM Chipset ID | `string` | `s206` | 110 | — |
  | 9 | OAM GE Ports | `string` | `s207` | 80 | — |

- 数值来源：provider fix11（fix10 基线）在回复顶层 `insert_aliases(rep)` 写入 `0x1800/0x1801/0x1802`（字符串契约不变，双向别名）。
- 字节证明：`base 949,632 → v14a 949,795`（+163 B）；公共前缀 **223,838 B**、公共后缀 **725,297 B**；中间块 497 B → 660 B，差异仅上述 9 字段。官方 PON 行、PON Status 30 行、SFP 门控、其余 JG 全部字节不变。
- 结构校验（jgparse）：顶层 127 对象；`PON Config` 页定义 **0**；`status[108,0]` **1**；status 子项 40 = 9 配置 + 1 PON Status tab + 30 状态；SFP tab 唯一且 `on:'sfprate'`。
- 产物：解压 sha **`6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b`**（949,795 B）；gz `roteros-6d27f169443a12d0.jg.gz` sha **`25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16`**（115,102 B）；`roteros.info` sha **`91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409`**（`{ crc: 2208956530, size: 949795, unique: "roteros-6d27f169443a12d0.jg", version: "7.26beta7" }`）；symlink 目标文本 sha **`13edff50c2fc824dcd0b5895685a2d6ec9c2ef5d19607fc4a9dee1b93841e7e5`**。

### 4.3 独立页删除的技术口径

- v13a 报告已证独立页是 `Interfaces.c` 末尾的 840 B `type:'map'` 页定义；v14a 以 W12-A 基线重建，天然无该页。删除 JG 页定义后：
  - Interface 类型栏不再出现 PON Config 页；
  - `.mem` `config` 菜单（`1342177280.mem`，`fb97c4fb…`）仍在，PON 页 status 绑定 `path:[108,0]` 与官方 CLI `/interface ethernet pon config` 继续可用；
  - 因此“删页不删菜单”的数据后端要求满足。

### 4.4 只读性与最小可编辑方案（如实登记）

- 官方 status 元素是只读展示：官方 status 子字段均带 `ro:1`（抽查 bonding/LTE/switch/traffic-flow/RADIUS 等；如 bonding Mode `{type:'enm',id:'u1',ro:1,values:…}`）；status 自身属性仅 `type/c/path/cmd`；W12-A QEMU 实测 status 表单 Apply 不下发 SET。
- 本波把 9 行改为**官方枚举/文本类型**后，PON 页显示的是类型正确的控件（下拉/文本），但**选择不会提交**；这是元素语义，不是 provider 缺陷。
- 若后续要求 WinBox 可选并 Apply 生效，最小官方改动：在 pon1 对话框内加官方 `item` 元素（`{title:'PON Config',type:'item',path:[108,0],autostart:1,c:[9 个带类型字段]}`）。官方先例：Services 页的 `{title:'Web Server',type:'item',path:[70,2],autostart:1}` 成为同一对话框的页签，可编辑且 Apply 走 SET；该做法会新增一个**对话框页签**（不是 Interface 树独立页）。本轮按用户“条目在 PON 页都有、直接删独立页”的指令未实施。

---

## 5. 本轮验证口径（无 QEMU，S-5 特批）

- 本轮**未启动 QEMU**、未复跑 WinBox；全部结论来自：官方二进制 REA、JG 结构/字节证明、initrd 成员级逐字节对比、FIT 成员哈希核验、provider 导入符号 parity。
- 下列行为为**历史波次 QEMU 已证**（可作为间接依据）：
  - Q1：v13b 数值枚举构造（Mode u1800/OAM u1801/Disable u1802）+ fix10 别名在 map 页显示/提交正常（W13-A §3）。
  - Q2：fix9 的 AMap 注册使 Apply 真实下发 `0xfe0003` 并落盘（W13-A §5.2）。
  - Q3：SFP 页门控 `on:'sfprate'` 去除 SFP 标签、PON Status 30 行、官方 PON 行有值（W12-A/W13-A）。
  - Q4：独立页存在与 1→2 行增长（§2 截图）。
- 下列行为为**本轮直接上板首验**（B 行，见 §7.3）：enm 行在 status 元素内的渲染、独立页消失、≥5 次开关稳定计数、官方 PON 行/Apply 无回归、CLI 对象计数稳定。

---

## 6. Boot #67 FIT 与 runbook

### 6.1 镜像

| 项 | 值 |
|---|---|
| 描述 | `xg-md-boot67-w14a-pon-pagefix` |
| FIT | `$W/fit67/xg-md-boot67-w14a.itb` sha256 **`5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f`** / **122,025,035 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`（17,088,104 B；FIT 成员逐字节核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`（24,213 B；未改；FIT 成员逐字节核验） |
| initrd（生产） | `$W/fit67/initrd-boot67-v14a.cpio` sha256 **`f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08`** / **104,910,920 B** / 1332 成员（+TRAILER = 1333 entries） |
| 基线 | Boot #66 生产 initrd `5024403b…`（104,795,560 B，1331 成员 + TRAILER） |
| 变更成员 | `ros/nova/bin/pon-provider` = `864b45f4…`（原 `2c84ce8f…`）；`ros/home/web/webfig/roteros.info` = `91dd088c…`（原 `a1946fa2…`）；新增 `ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz` = `25cf3cdc…`；`roteros.jg.gz` symlink → `roteros-6d27f169443a12d0.jg.gz`（原 `roteros-a9120fe72c49ccc5.jg.gz`）；**除上述 3 改 1 增外，其余成员逐字节不变**（`diffs/initrd_boot67_member_diff.txt`） |
| 不变量 | 主 DB `77810ccc…`、包 `fb97c4fb…`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、trace `fbd6e72b…`、pon-launch `bae20198…`、portinfo `3aa35baa…`、kernel/DTB 未动 |
| 布局 | fit_start 0x87000000 → fit_end **0x8e45f44b**（距 FDT 0x8fc00000 余 **24,773,557 B**）；ramdisk_end **0x9640d048**（距 0xA0000000 余 **163,524,536 B**）；`mkimage -l`/`dumpimage` 通过 |
| 建议 TFTP | `/srv/tftp/xg-md/xg-md-boot67-w14a.itb`（由主 agent 放置；本波未触碰 TFTP） |

### 6.2 启动（R-06；RAM-only；未执行）

1) 单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only。
2) U-Boot **瞬态** bootargs：逐字复用 Boot #61/#63/#66 已证 959 B 行（文件 `ae88032f…`/行 `d6a2c608…`；22 模块、`ros.bg=…,/usr/sbin/pon-launch`、`ros.insmodpon=…`、`ros.insmodpondelay=45`），**不 saveenv、不写 flash**。
3) `tftpboot 0x87000000 xg-md/xg-md-boot67-w14a.itb` → 断言 `Bytes transferred = 122025035` → `bootm 0x87000000`。
4) 串口核对：`#149` banner；`compat: D1 debugfs…`；`PON resources bound to eth5`；provider 日志出现 `publish: explicit id inserted`、`AMap object publish sent`、`republish on first getall`；portinfo `flags=0x1 (sfp-rate masked)`；0 Oops/BUG。
5) 文件不变量：主 DB `77810ccc…`、`/init a1ec8a3a…`、provider `864b45f4…`、omcimain `e53e2624…`、trace `fbd6e72b…`、pon-launch `bae20198…`、包 `fb97c4fb…`、portinfo `3aa35baa…`、webfig（`91dd088c…`/`25cf3cdc…`/symlink→`roteros-6d27f169443a12d0.jg.gz`）。
6) 官方 CLI（PENDING-CREDENTIALS）：`/interface ethernet pon print/detail/value-list/terse`、`set` 合法/非法、`monitor 0 once`；`config print/detail`（对象计数应为 1，重复 print ≥5 次不增长）、`config set` 9 配置回读、非法值不落盘。
7) WinBox（USER-VISIBLE）：见 §7.3 B 行。
8) SW-13 48 探针 / TAB / S1 七菜单：QEMU 历史已绿；板上复跑仍凭据门。
9) `write-sect-since-reboot=0` / `write-sect-total=0`：PENDING-CREDENTIALS；RAM-only 成立。
10) 回滚：断电 ≥32 s → TFTP 启动 Boot #66 FIT `f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d` → `bootm`；**板卡保持 RUNNING**。

### 6.3 板上 WinBox 验收行（B 行，全部首验）

| 行 | 检查 | 期望 |
|---|---|---|
| B1 | Interface 类型栏 | **无** PON Config 页；Interface/Ethernet/…/LTE 等官方页不变 |
| B2 | pon1 → PON 标签 | 官方行不变；9 个增补行仍在，顺序/名称不变；Mode、OAM Operator、Disable Enhanced Security 呈**下拉**且选项集合分别为 6 个非空官方值、ieee/ctc、0/1；其余 6 项文本 |
| B3 | 稳定计数 | pon1 对话框开/关 ≥5 次：9 个配置行与 30 个状态行始终各 1 份，无新增/重复；CLI `config print` 对象计数恒 1 |
| B4 | 官方 PON 行/Apply | Status/Vendor ID/Serial/LOID 等官方行有值；官方行编辑 + Apply 行为与 Boot #66 一致（PENDING-CREDENTIALS 复核 CLI） |
| B5 | 页签 | `General / PON / PON Status / Ethernet / Loop Protect / Overall Stats / Rx Stats / Tx Stats / Status / Traffic`；**无 SFP**；PON Status 30 行 |
| B6 | CLI 基线 | `pon print/detail/monitor`、`config print/detail/set` 同形；`set 0` 仍作用于唯一对象（内部 id 变为 0x40000108，CLI 序号仍为 0） |
| B7 | 稳定性 | SW-13 48 探针 42 token 与 W10-D/W12-A 基线逐项相同；0 crash / 0 Oops |

---

## 7. 豁免/约束登记

```yaml
id: WINBOX-PAGE-TYPE-PARITY-20261208
user_orders:
  verbatim: |
    "不对,interface单独产生了pon config页,并且里面的条目打开后还一直在加,你应该修订pon1->pon页里面的条目类型"
    "注意pon config独立页的条目在 pon1→PON 页内都有,这里只是需要去把 pon1→PON 页里的条目属性按照pon config去设置,比如mode条目做成下拉选择等"
    "不用隐藏独立pon config页,直接删掉不需要,里面的条目在 pon1→PON 页 都有"
    "这次特批不用qemu验证 直接上设备验证"（2026-12-08，S-5 例外）
reason: |
  - 独立页：v13a JG 在 Interfaces.c 插入的 type:'map' 页定义是唯一显示来源；删除页定义即可，.mem config 菜单保留为数据后端。
  - 条目类型：status 元素是官方跨菜单行内绑定；其子字段可用官方 enm/number/bool/string 类型。按 v13b 已证数值枚举构造修订 9 字段，使 PON 页与 config 页控件类型一致。
  - 增长：官方 AMap::cmdAddObj 缺 0xfe0001 即分配新 id；AMapMirror::notifyObj 只按 id 去重；fix9 注册 id 与 getall id 不一致是根因。fix11 统一固定 id 并幂等注册。
impact:
  - 官方主 DB/官方 ELF/内核/DTB 零修改；仅我方 JG/webfig overlay 与 provider（fix10 别名 + 生命周期增量，需裁定）。
  - 独立 PON Config 页删除；PON 页 9 行类型修订；PON Status 30 行与官方 PON 行不变。
  - status 只读：9 行选择不提交；WinBox 写路径不存在，写仍走官方 CLI（与用户删页指令一致）。
validation:
  - 静态：REA 生命周期链、JG 结构/字节证明、initrd 成员 diff、FIT 成员哈希、provider 导入 parity。
  - 动态：按 S-5 特批直接上板；B1–B7 为首验行。
rollback:
  - provider：换回 fix9 2c84ce8f（生命周期回退，类型行仍显示但 u1800 无值）。
  - JG：恢复 v13a ed8a5edc（独立页回归）或 W12-A 48475dab。
  - 整机：Boot #66 FIT f2b47fad。
status: PAGE-FIX-READY（静态/构建口径；动态首验=板上 B1–B7）
```

---

## 8. 待证

1. **enm 在 status 元素内的渲染**（B2）：v13b 已证 enm 在 map 页显示/提交；status 内为官方同类元素（bonding Mode 先例），但本轮无 QEMU。若板上显示为文本而非下拉，回退构造 = 同位置 string+values（Mode `s1f0`/OAM `s1fd`/Disable `s1fb`，值集合同 §4.2），仅换 JG 数据、不动 provider；已登记为可选回退。
2. **status 只读**：9 行选择不会 Apply；这是官方语义。若用户要求可选提交，最小官方改动 = pon1 对话框内 `item` 元素页签（§4.4），需另行批准。
3. **稳定计数**（B3）：需板上开/关 ≥5 次 + CLI `config print` ≥5 次实测；QEMU 未复跑。
4. **官方 PON 行/Apply 无回归**（B4）：板上 WinBox 实点 + CLI 回读（PENDING-CREDENTIALS）。
5. **CLI 对象 id 变更**：内部 id 0→0x40000108；CLI 序号/`set 0` 语义不变（解析器按序号映射 id），但需板上 CLI 字面复核（PENDING-CREDENTIALS）。
6. **AMap id 区间**：由 mproxy 构造实参推得 [1,0xffffffff]；0x40000108 远高于顺序分配器，碰撞概率极低。若板上 provider 日志出现 `0xfe0007` 导致 Apply 异常，回退 §7 rollback。
7. **fix10 数值别名裁定**：本轮为 enm 行取值必须携带；若拒绝，按 §8 第 1 条回退 string+values + fix9 生命周期修正。
8. **真实 SFP 口**：沿用 W12-A 挂账（板上无 SFP 口）。
9. **板级 CLI 字面/write-sect/export**：PENDING-CREDENTIALS。

---

## 9. 证据索引与哈希

`$W = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/winbox_pagefix_20261208_work`

| 对象 | 路径/哈希 |
|---|---|
| 本报告 | `$S/pon_campaign/winbox_pagefix_20261208.md` |
| JG 解压 | `$W/jg_v14a/roteros-6d27f169443a12d0.jg` `6d27f169…`（949,795 B） |
| JG gz | `$W/jg_v14a/roteros-6d27f169443a12d0.jg.gz` `25cf3cdc…`（115,102 B） |
| roteros.info | `$W/jg_v14a/roteros.info` `91dd088c…` |
| JG 字节证明 | `$W/diffs/jg_v14a_bytediff.txt`（prefix 223,838 / suffix 725,297 / mid 497→660） |
| provider 源/件 | `$W/provider_fix11.c` `181a30cc…`；`$W/pon-provider-fix11` `864b45f4…`（47,724 B） |
| provider diff | `$W/diffs/provider_fix10_to_fix11.diff` |
| initrd | `$W/fit67/initrd-boot67-v14a.cpio` `f4d91a38…`（104,910,920 B） |
| initrd 成员 diff | `$W/diffs/initrd_boot67_member_diff.txt`（仅 3 改 1 增，其余成员逐字节同） |
| FIT | `$W/fit67/xg-md-boot67-w14a.itb` `5e40a32c…`（122,025,035 B） |
| FIT 成员哈希 | `$W/diffs/fit67_hashes.txt`（kernel `5402b2ba…`、DTB `cd34284b…`、ramdisk `f4d91a38…`） |
| FIT 构建 | `$W/fit67/boot67.its`、`boot67.spec`、`mkimage_boot67.log` |
| REA 快照 | `$W/rea/`（cmdAddObj/notify/notifyObj/cleanupDead/onGetObjs/cmdGetAll/cmdSetObj、mproxy 构造实参） |
| 历史 QEMU 截图 | `shots_wp13a/qf_mode2_01_form.png`、`qf_mode2_04_after.png`、`qf_text_01.png`、`qf_text_02.png`、`qf_dis_00.png`、`offpon_pon.png`（Windows 本地与 `$S/pon_campaign/winbox_apply_20261208_work/evidence/`） |

基线（不变）：官方 JG `95d80d1f…`、主 DB `77810ccc…`、libumsg `e8182610…`、libubox `f4900bf4…`、mproxy `e4cf19cd…`、kernel #149 `5402b2ba…`、DTB `cd34284b…`、Boot #66 initrd/FIT `5024403b…`/`f2b47fad…`、W12-A JG `48475dab…`、v13a JG `ed8a5edc…`。

（完）
