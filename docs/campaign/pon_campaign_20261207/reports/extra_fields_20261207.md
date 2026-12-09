# W11-A — ponwrt 额外字段并入官方 PON CLI（官方机制 + Boot #64 / W10-D 合成）

- 日期：2026-12-08（CST）；范围：服务端 REA/语料 + 官方机制实现 + 自有 QEMU + FIT；**未上板、未 git**
- 交付根：`$S/pon_campaign/extra_fields_20261207.md`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 工作目录：`$W = $S/pon_campaign/w11a_20261208`（源码/包/FIT/证据）
- 基线：W10-D Boot #63（initrd `7872fb02…`、官方 webfig 资产恢复、provider/omcimain/trace 保留）；kernel #149 `5402b2ba…`、DTB `cd34284b…` 不变。
- W10-D 输入：报告 `23079bdbe9717c6d68944dba6fcf7d6b357f786f53e1978ce556cdf7ddfb7c50`；其 REA 结论（`0xfe0013` dead 标记、`ASecMap::cmdGetAll` @0x62910 参考形状）已直接用于本波闭环。

---

## 0. 判定

**EXTRA-FIELDS-READY（服务端 + QEMU；板级项见 §8 待证）。**

1. **官方机制裁定（协调者第 5 条）**：官方 7 个 bundle `.mem` 语料 + parser REA 证明官方包**从不扩展既有菜单 schema**，只用同名顶层容器记录追加新子菜单。故按裁定停止 schema 扩展，采用**官方包形态的子菜单附着**：独立包 `1342177280.mem`（base `0x50000000`）克隆 `/interface→ethernet→pon` 同名链，把唯一子菜单 **`config`** 挂在合并后的官方 PON 菜单下。**官方主 DB `77810ccc…` 零修改；未改 `/trace.so`（`7a384562…`）、未扩展 PRinf/HDinf 面；无任何运行期 DB/schema 补丁。**
2. **额外字段全部落地（CLI-only，按用户令 "补充到官方cli中"）**：`/interface ethernet pon config` 提供 **9 个配置字段**（mode、operator-id、disable-enhanced-security、alloc-id-timeout、oam-operator、oam-model、oam-firmware-version、oam-chipset-id、oam-ge-ports）+ **30 个只读状态/计数**。QEMU 实测：
   - `print`（brief）：`Columns: NAME, OMCC-VERSION` + 行 `0 pon1 v1.0`；
   - `print detail` / `print value-list`：**39 字段全部按序显示**；
   - `set numbers=0 <9 配置>`：全部接受并回读；sink 证明：provider "set fields=0x9" + "apply (direct driver)"，`/ram/pon.conf` 按 ponwrt UCI 段落/键物化（`line0/mode=xgspon`、`line0_omci/operator_id=CTCU`、`disable_enhanced_security=1`、`alloc_id_timeout=45`、`line0_oam/operator=ieee`、`model=MODL`、`firmware_version=FW1`、`chipset_id=0011223344556677`、`ge_ports=4`）；
   - 状态字段在 QEMU 无 xpon 后端时**诚实为空/0**（不伪造 online），板上由 debugfs/sysfs/pond 提供真值。
3. **官方对齐字段零回归**：官方 `/interface ethernet pon` 的 7 列、print detail、value-list、set/回读、官方长度校验、monitor、terse 与 W10-C c5 基线**逐字同形**（§6.2）。
4. **W10-D 根因全部吸收**：
   - `0xfe0013=0`（dead 标记）加入对象 payload 与 GETOBJ 顶层，避免 AMapMirror 判 DEAD；
   - GETALL 参考形状补 `0xfe0003` 页尾 + 顶层 `0xfe001d`；
   - **GETALL 分页终止**：续页（from=0）返回空 `0xfe0002` 数组，消除 provider 永远返回同一对象造成的死循环；
   - **自定义 descriptor 的 meta 类型字**必须用官方值类型类 `0x4020064C`（字符串），而不是 descriptor 类 `0x40203200`——这是 detail/value-list 挂起的真正根因；
   - 字段名不得含 `.`（parser 视作路径分隔符），OAM 字段统一连字符；
   - 复用官方 PON print 动作（含其 preset/value-name），自定义 brief 列向量非必需；
   - 只读性由 **set 参数表**（仅 9 配置 + numbers）强制，状态 descriptor 采用官方数据类 flags `0x214`（`0x200` 组合在本实测下不可用）。
5. **SW-13 / TAB / 崩溃**：48 探针判决 token **与 W10-D Boot #63 基线逐项相同**（24 bad command + 17 syntax + 1 no such item，顺序一致）；TAB 基线 14 前缀补全 token **全部在**，`/interface ethernet pon ` 补全 = 官方 10 动作 + **`config`**；串口 `Console has crashed`=0、Oops/panic=0。
6. **Boot #64 FIT**：在 Boot #63 生产 initrd 上合成；kernel/DTB 不变；FIT `e57a8f0f…` / 121,674,275 B；三成员逐字节核验；布局 PASS；生产 vs QEMU initrd 仅 portinfo 变体 1 处不同（1329/1329 其余成员一致）。**未上板、未 TFTP、未 saveenv。**

---

## 1. 用户/协调者裁定（逐字）

1. 用户增量开发令（2026-12-07/08）：
   > "把ponwrt额外多出的字段补充到官方cli中,已经对齐的不用管,做增量开发"
2. 协调者 2026-12-08 技术约束令（取代 RAM 表补丁路线）：
   > "do NOT implement the extra fields via RAM-time table patches (no /trace.so DB-image patching, no in-memory schema extension). Instead, implement by DIRECTLY FOLLOWING THE OFFICIAL IMPLEMENTATION MECHANISM for adding fields"
   > "If your REA finds the official mechanism genuinely cannot express schema-extension of an existing menu (i.e., official packages only attach new sub-menus, never extend existing schemas), STOP and report that evidence with the closest official-pattern alternative (e.g., the official sub-menu attachment form for the extra fields) — do not force a non-official mechanism."
3. 协调者 2026-12-08 W10-D 落地令：按其 REA 的 item-display 机理（`0xfe0013`/`ASecMap::cmdGetAll` @0x62910）闭环；FIT 取 Boot #64 名；WinBox 保持官方原生页（CLI-only 正确）。

---

## 2. 官方 .mem 语料枚举（机制证据）

### 2.1 语料

官方 7.26beta7 rootfs（`$R`）：主 DB `nova/lib/console/1073741824.mem`（base `0x40000000`，sha `77810ccc…`，5967 记录）+ 7 个 bundle：advanced-tools `1166016512.mem`（`a9dbf0e7…`，36 记录）、dhcp `1128267776.mem`（`a926c53c…`，339）、hotspot `1132462080.mem`（`d190d7f1…`，178）、ipv6 `1212153856.mem`（`4b2b81af…`，355）、ppp `1090519040.mem`（`0c0584a8…`，389）、security `1077936128.mem`（`828c17db…`，273）、wifi `1275068416.mem`（`af7b3da3…`，469）。工具 `memtool.py` + 本波 `analyze.py`/`corpus.py`（`corpus.json 6e2dd671…`、`fieldids.json 72303806…`）。

### 2.2 官方附着形态

每个 bundle root 仅含 `export`、`recursive-print` + **同名顶层容器记录**（class 槽偏移 0x…057c、flags `0x00008200`、**零字段**）：advanced-tools→`tool`；dhcp→`ip`/`ipv6`；hotspot→`ip`；ipv6→`interface`/`ipv6`；ppp→`interface`/`ppp`；security→`ip`/`system`/`user`；wifi→`interface`。容器只携带新子菜单（如 ppp `interface` 下 13 个 PPP 类型页、wifi `interface` 下 `wifi`/`batman-adv`）。

### 2.3 schema 扩展否证

bundle 与主 DB 的精确路径冲突共 16 条（含各 root），全部为上述**无 schema 容器记录**；**没有任何 bundle 记录与主 DB 页类菜单（class 槽偏移 0x…cec）共享路径**。全部包字段都落在新菜单的 schema 上（bundle 内具名 schema 菜单：1/19/11/18/19/15/23）。→ 官方机制**不能**扩展既有菜单 schema（协调者第 5 条的 STOP 条件成立，已转入子菜单替代）。

### 2.4 字段 id 惯例

全语料 3194 个具名 descriptor / 1076 个唯一 id；官方包按功能块分配（dhcp `0x1f4…`、ipv6 `0x3e9/0x7d1…`、ppp `0xb0005…`、wifi `0x1002…/0x7008…/0xb40e…/0xcxxx…/0xdxxx…`、interface 公共 `0x10006…`、标准 `0xfe00xx`）。官方 PON：`0x10006`、`0x13ec–0x13f5`、`0x1388/0x1389/0x138a`、`0xfe000a`。普查显示 `0x1421–0x14ff` 空闲；若改用独立命名空间，建议 `0x1480–0x1488`（9 配置）+ `0x1490–0x14ad`（30 状态），与全官方语料零冲突。本波原型沿用 provider 已实现的 legacy 命名空间 `0x1f0/0x1f9/0x1fb/0x1fc/0x1fd/0x201/0x205/0x206/0x207` + `0x220–0x23d`（与官方 PON `0x13xx` 不相交、同菜单内唯一；与既有 WinBox/Provider 合同一致）。

---

## 3. REA（7.26beta7；Ghidra VA）

- **装载/挂载**：parser `0x21e30` 枚举 `/nova/lib/console` 的全部 `decimal.mem`，按 base 升序 `mmap(MAP_FIXED at base)`（VA=file_offset+base）；compat `overlay_bundles()` 把 `/ros/bndl/<pkg>/**` 复制进 `/ros`——即官方包挂载路径。合并 `FUN_0009ebac` 0x9ebac：过滤 export/recursive-print、排序、按名归组（`FUN_0009b624` 0x9b624 组对象）、递归合并子树；`FUN_00075128` 0x75128 父向量取首个同名可见记录；组内 primary 主导派发。
- **libumsg Handler vtable**：`_ZTVN2nv7HandlerE` `0x8ba34`（43 words，地址点 `0x8ba3c`）；对象偏移：`+0x10 handle`、`+0x1c handleCmd`、`+0x24 cmdGet`、`+0x30/+0x34 cmdGetObj`、`+0x38/+0x3c cmdSetObj`、`+0x40 cmdGetAll`、`+0x44 cmdStopGetAll`、`+0x48 cmdAddObj`；分发体 `nv::Handler::handleCmd` 0x38230（`0xfe000d→+0x24`、`0xfe0004→+0x40`、`0xfe0015→+0x58`、`0xfe0018→+0x44`）。
- **net PON 合同（固定白名单，非 id 透明中继）**：getall `FUN_0003f3e8` 固定插 `0x1388` + `0x13ec–0x13f5` 后调 PonTrex vtable+8；set `FUN_0004052c` 逐一固定读 `0x13ec–0x13f5`；monitor `FUN_000e7470` 插 `0x1389/0x138a`。**不存在任意 provider 字段 id 透传**——额外字段必须走自有 program 0x6c 子菜单。
- **item 机（W10-D 关键结论，已吸收）**：`AMapMirror::onGetObjs` 0x59558 要求 `0xfe0002`；`AMapMirror::notify` 0x59468 读 `0xfe0001`/`0xfe0013`，缺省 `0xfe0013` 返回 -1（非 0）→ `notifyObj(dead=true)` 丢弃对象；`ASecMap::cmdGetAll` 0x62910 参考形状：`0xfe0002` 数组元素为 flatten 对象（含 `0xfe0001`/`0xff001e`），页尾插 `0xfe0003`，`Handler::handleCmd` 追加 `0xfe0019=getCount()`，filter 位 `0x20000000` 时插 `0xfe001d`。parser 侧 `FUN_00059400`/`0x5dca0` 消费 `0xfe0002/0xfe0003/0xfe001d`，`FUN_00054be4`/`0x54d38`/`0x55508` 逐 item 读 `0xfe0028/0xfe001d` 并按 schema descriptor 渲染。

---

## 4. 字段表

### 4.1 配置（9，可写）

| CLI 名 | id | ponwrt 键/取值（repos @ a903fcc8） | sink |
|---|---|---|---|
| mode | 0x1f0 | `line0/mode`：''/gpon/xgpon/xgspon/epon-1g/epon-10g-1g/epon-10g-10g（`netlink.rs:53-94`） | genl `xpon` SET_LINE（cmd 2, IFINDEX=1, MODE=2） |
| operator-id | 0x1f9 | `line0_omci/operator_id`（默认 "CTC"） | `/ram/pon.conf` → `/etc/config/pon` 物化；pond 重启生效 |
| disable-enhanced-security | 0x1fb | `line0_omci/disable_enhanced_security` 0/1 | 同上 |
| alloc-id-timeout | 0x1fc | `line0_omci/alloc_id_timeout` 秒（默认 30，0=不限） | 同上 |
| oam-operator | 0x1fd | `line0_oam/operator`：ieee/ctc（默认 ctc） | 同上 |
| oam-model | 0x201 | `line0_oam/model`（4B） | 同上 |
| oam-firmware-version | 0x205 | `line0_oam/firmware_version`（≤127） | 同上 |
| oam-chipset-id | 0x206 | `line0_oam/chipset_id`（8B/16 hex） | 同上 |
| oam-ge-ports | 0x207 | `line0_oam/ge_ports` 1..64（默认 1） | 同上 |

### 4.2 状态（30，只读；display-only）

`0x220 line-state`、`0x221 optical-signal`、`0x222 rx-power`、`0x223 phy-status`、`0x224 xgtc-state`、`0x225 onu-state`、`0x226 onu-id`、`0x227 upstream-tx-armed`、`0x228 data-path-configured`、`0x229 service-ready`、`0x22a xgtc-rx`、`0x22b ploamd-rx`、`0x22c xgem-rx`、`0x22d upstream-bursts-tx`、`0x22e ploamu-tx`、`0x22f xgem-tx`、`0x230 omci-channel-online`、`0x231 loid-auth`、`0x232 omci-rx-messages`、`0x233 omci-tx-messages`、`0x234 omci-parse-errors`、`0x235 tcont-count`、`0x236 gem-port-count`、`0x237 gem-iwtp-count`、`0x238 vlan-rule-count`、`0x239 vlan-ids`、`0x23a data-path-state`、`0x23b active-alloc-id`、`0x23c active-gem-id`、`0x23d data-path-errors`。来源：ponwrt `ponctl status`（line/frontend/registration/datapath/counters）与 `pondctl STATUS/DATAPATH`（OMCI/OAM）；sink：debugfs `/sys/kernel/debug/airoha-xpon-eth5/*`、sysfs `/sys/class/net/eth5/xpon/*`、`/var/run/airoha-pond.line0.sock`。语义逐项对应 `repos_inventory_20261207.md §2.6`；无 OLT 时诚实空/0。

---

## 5. 实现

### 5.1 官方包 .mem

- `$W/1342177280-probe15.mem` sha256 **`fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5`**（135,027 B；base `0x50000000`，M3 24B trailer，vtoff `0x10000`/vtsize `0x10000`）。构建器 `$W/build_extra_full.py` sha **`c26f94229756ae55b5c8d836f981933e28ca451ca413d7d4696d1ca4ac4d2d5e`**。
- 记录链：root → `interface` 克隆（0x4001fd58）→ `ethernet` 克隆（0x40021040）→ `pon` 克隆（0x400210d8）→ **`config`**（唯一新子菜单；克隆官方 advanced-tools `/tool/netwatch` 记录 0x45801c44，class 0x45810cec，flags `0xa0009a88`，marker `0xffff006c`，parent=pon）。
- schema：39 对 `{descriptor,type=0xb}`；descriptor 克隆官方 PON `loid` 0x40081960 的完整 0x18 字节形态，**meta = `{0x4020064C,0x40008,field_id,0x4020064C}`（官方字符串值类型类）**；help 统一串；配置 flags `0x214`（可写，set 表约束），状态 flags `0x214`（只读由 set 表强制）。
- 动作：`print` 复用官方 PON print 记录 0x40031654（preset/值名列表原样）；`get`/`export` 克隆自 PON；`set` 克隆 PON set 0x400316d0，参数表 = `numbers`(0x40031778) + 9 配置 descriptor。
- 名称：`config` 同时匹配既有 `trace.so` HDinf[70] 路径 `/interface/ethernet/pon/config`（**preload 未扩展**）。

### 5.2 provider（program 0x6c）修复件

- 源 `$W/provider_fix3.c` sha **`1564c0877773841ae402e250c49513a7ca93d17a4272456b479010795567b07a`**（W10-C `provider_w10c.c` 最小增量）；二进制 `$W/pon-provider-fix3` sha **`3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c`**（ARM32 EABI5，NEEDED libumsg/libuc++/libc）。
- 增量（全部有 W10-D/本波 REA 依据）：
  1. `build_pon_reply()` 对象 payload（`sub`）与 `props` 顶层插 `0xfe0013=0`（AMapMirror dead 标记）；
  2. GETALL 页尾插 `0xfe0003=0`（ASecMap 0x62910 参考形状）；
  3. **分页终止**：请求 `0xfe0003` from != `0xffffffff` 时返回空 `0xfe0002` 数组且不带 `0xfe0003`（消除同一对象无限续页）；
  4. 回复顶层插 `0xfe001d`（flatten `sub`），供 parser `FUN_0002dc90`/`0x59400` 合并；
  5. GETOBJ 回复顶层插 `0xfe0013=0`；
  6. set 路径无改动（`pon_apply_flat` + `pon_driver_apply`：mode→genl SET_LINE、身份→sysfs、其余→`/ram/pon.conf`）。
- 迭代中定位并修正的四类挂起根因：descriptor meta 类型字错误（`0x40203200`→`0x4020064C`）、GETALL 无限分页、`0xfe0013` 缺失、字段名含 `.`（parser 路径分隔符）。自定义 brief 列向量非必需，最终复用官方 PON print 动作。

---

## 6. QEMU 验证（自有实例）

实例：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`；kernel #149 `5402b2ba…`、virt DTB `7c1859f6…`；测试 initrd = Boot #63 QEMU initrd `cf161100…` + 本包 + provider fix3（`initrd-qb.cpio` sha `9504c46c…`）；bootargs 同 W10-C c4；hostfwd 21984/21992/21983/21980；socket `/tmp/w11a/*`（AX3 常驻 QEMU 未触碰）。CLI 经 QEMU 测试镜像 SSH（admin/1，W10-C 既有测试口令，仅本机 QEMU）。

### 6.1 扩展子菜单（39 字段）

- `config print`（brief，`extras_brief_final.txt` `dae3d7fa…`）：
  ```
  Columns: NAME, OMCC-VERSION
  # NAME  OMCC-VERSION
  ;;; PON line
  0 pon1  v1.0
  ```
- `config print detail`（`extras_detail_final.txt` `1ea1850a…`）：39 字段全部按序显示（mode … oam-ge-ports，line-state … data-path-errors；计数器如实 `0`，无 xpon 后端字段诚实为空）。
- `config print value-list`（`extras_vlist_final.txt` `f4da84f2…`）：39 字段纵排全部显示。
- `config set numbers=0 mode=xgspon operator-id=CTCU disable-enhanced-security=1 alloc-id-timeout=45 oam-operator=ieee oam-model=MODL oam-firmware-version=FW1 oam-chipset-id=0011223344556677 oam-ge-ports=4`：rc=0；provider 日志 `set fields=0x9` + `apply (direct driver)`；`/ram/pon.conf`（`a2e71785…`）按 UCI 段落/键全部物化；`print detail` 回读 9 值一致。
- **校验（provider 语义）**：`config set numbers=0 mode=bogus` → provider `rejected field=0xfe0100 value=bogus`；`operator-id=TOOLONG` → `rejected 0xfe0109`；`alloc-id-timeout=abc` → `rejected 0xfe010c`；`oam-ge-ports=99` → `rejected 0xfe0117`；回读保持 `xgspon/CTCU/45/4` 不变（set 命令 rc=0 = provider 按官方语义先 ack 再校验）。mode 词汇表与长度/数值约束均按 ponwrt 定义执行（`extras_validation_final.txt` `fd0eed8f…`）。
- 状态诚实性：QEMU 无 EN7581 xpon 后端，debugfs 不存在，状态字段保持空/0（不伪造 online）；板上由 debugfs/sysfs/pond 提供真值（§8）。

### 6.2 官方对齐字段回归（`official_cli_final.txt` `5d970637…`）

`print`（7 列 + `0 sfp1 QCOM 0012347B 0012347B v7.99 v1.1 v1.1-ext`）、`print detail`、`print value-list`、`set loid/loid-password/vendor-id/serial-number/registration-id` 后回读、`set vendor-id=TOOLONG` → 官方校验拒绝、`monitor 0 once`（restarting-onu / UNKNOWN）、`print terse`——与 W10-C c5 基线逐字同形。**PASS（对齐字段未动）。**

### 6.3 SW-13 / TAB / 崩溃

- SW-13：交互式串口/pty 单会话跑完 48 探针；判决 token 序列与 W10-D Boot #63 基线**逐项相同**：24× `bad command name X`、17× `syntax error (line L column C)`、1× `no such item`（`/interface ethernet switch reset-counters numbers=0`），其余为空表；`Console has crashed`=0（`sw13_console_raw.txt` `d325ba1c…`）。
- TAB：14 个基线前缀补全 token **全部存在**；`/interface ethernet pon ` 补全 = `disable edit enable export find monitor print reset set` **+ `config`**；`/interface ethernet pon config ` 补全含 `edit export print set` 等（`tab2.txt` `28a3f747…`）。
- 崩溃：串口日志 `Console has crashed`=0、`Oops/Call trace/segfault/kernel panic`=0（`p1-console.log` `4d769435…`）。

---

## 7. Boot #64 FIT 与 runbook

### 7.1 镜像

| 项 | 值 |
|---|---|
| 描述 | `xg-md-boot64-w11a-w10d-extraflds` |
| FIT | `$W/fit/xg-md-boot64-w11a-w10d.itb` sha256 **`e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb`** / **121,674,275 B** |
| kernel | #149 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`（17,088,104 B；FIT 成员逐字节核验） |
| DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`（24,213 B；未改；逐字节核验） |
| initrd | `$W/fit/initrd-boot64-w11a.cpio` sha256 **`c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393`** / 104,560,156 B / 1330 成员 |
| 基线 | Boot #63 生产 initrd `7872fb02…`（1329 成员）+ 包 `fb97c4fb…` + provider `3020d0ad…`（替换，净 +1 成员） |
| 布局 | fit_end `0x8e409a23`（距 FDT `0x8fc00000` 余 **25,126,365 B**）；ramdisk_end `0x963b761c`（距 `0xA0000000` 余 **163,875,300 B**）；`fit_layout_boot64.json` `1dd01ffd…`，`pass=true` |
| 布局证明 | mkimage 成员 Data Size 与源一致；独立 FDT 解析三成员 sha256 与源逐字节相同（§7.3） |
| 建议 TFTP | `/srv/tftp/xg-md/xg-md-boot64-w11a-w10d.itb`（由主 agent 放置；本波未触碰 TFTP） |

### 7.2 组成与不变量（生产 initrd 成员核验）

官方主 DB `77810ccc…`、官方 webfig（`roteros.info 75dd8dae…`、`roteros.jg.gz → roteros-570de9d592d71b24.jg.gz` `95d80d1f…`，无自制 JG）、`/init a1ec8a3a…`、omcimain `e53e2624…`、trace.so `7a384562…`（未改）、pon-launch `bae20198…`、portinfo 板级 `ed8b6625…`、新增包 `fb97c4fb…`、provider `3020d0ad…`。生产 initrd 与 QEMU 验证 initrd 全成员比对：**1330/1330，仅 `portinfo.ko` 一处不同**（板级 `ed8b6625…` vs 通用 `6281e27c…`），其余 1329 成员逐字节相同——QEMU 证据按 hash-parity 适用于本 FIT（除 portinfo）。

### 7.3 FIT 成员逐字节核验（独立 FDT 解析）

`kernel sha 5402b2ba… (17,088,104 B) = 源；fdt cd34284b… (24,213 B) = 源；ramdisk c4c110e4… (104,560,156 B) = 源；pass=true`。

### 7.4 板上 runbook（R-06；RAM-only；未执行）

1) 单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only。
2) U-Boot **瞬态** bootargs：逐字复用 Boot #61/#63 已证 959 B 行（`ae88032f…`/行 `d6a2c608…`；22 模块、`ros.bg=…,/usr/sbin/pon-launch`、`ros.insmodpon=…`、`ros.insmodpondelay=45`），**不 saveenv、不写 flash**。
3) `tftpboot 0x87000000 xg-md/xg-md-boot64-w11a-w10d.itb` → 断言 `Bytes transferred = 121674275` → `bootm 0x87000000`。
4) 串口核对：`#149` banner；`compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`；`PON resources bound to eth5`；provider `PON objects present after ~Ns (timer); state acquire`；0 Oops/BUG。
5) 文件不变量：主 DB `77810ccc…`、`/init a1ec8a3a…`、provider `3020d0ad…`、omcimain `e53e2624…`、trace `7a384562…`、launcher `bae20198…`、包 `fb97c4fb…`、webfig 官方三件套（`75dd8dae…`/`95d80d1f…`/symlink）。
6) 官方 CLI（PENDING-CREDENTIALS）：`/interface ethernet pon print`（官方 7 列 + `0 pon1 …`）、`print detail/value-list/terse`、`set` 合法值回读、非法值拒绝、`monitor 0 once`（无 OLT 诚实非 online）。
7) **扩展 CLI**：`/interface ethernet pon config print`（NAME/OMCC-VERSION + `0 pon1 …`）；`config print detail` / `value-list`（39 字段）；`config set numbers=0 mode=… <9 配置>` 后回读；**状态字段在板上有 debugfs 真值**（line-state/optical-signal/rx-power/…/counters；无 OLT 时 LOS/未注册/计数不增长，不伪造 online）；`mode` 写入触发 genl SET_LINE（可由 xpon 驱动日志/状态复核）。
8) WinBox：官方 Ethernet 对话框 PON 标签（W10-D 路径，本波不改 JG/provider 用途）；我方扩展为 CLI-only（用户令 "补充到官方cli中"）。
9) SW-13 48 探针 / TAB-15 / S1 七菜单：QEMU 已绿（本报告 §6.3）；板上复跑仍凭据门。
10) `write-sect-since-reboot=0` / `write-sect-total=0`：PENDING-CREDENTIALS；RAM-only 成立。
11) 回滚：断电 ≥32 s → TFTP 启动 Boot #63 FIT `e16ddea4…`（`xg-md-boot63-w10d.itb`）→ `bootm`；**板卡保持 RUNNING**。

---

## 8. 豁免记录

```yaml
id: EXTRA-FIELDS-OFFICIAL-MECHANISM-20261208
user_orders:
  incremental: |
    "把ponwrt额外多出的字段补充到官方cli中,已经对齐的不用管,做增量开发"（用户 2026-12-07/08）
  official_mechanism: |
    "do NOT implement the extra fields via RAM-time table patches ... implement by DIRECTLY
    FOLLOWING THE OFFICIAL IMPLEMENTATION MECHANISM for adding fields ... If ... the official
    mechanism genuinely cannot express schema-extension of an existing menu ... STOP and report
    that evidence with the closest official-pattern alternative (e.g., the official sub-menu
    attachment form for the extra fields) — do not force a non-official mechanism."（协调者 2026-12-08）
  w10d_input: |
    按其 REA 的 item-display 机理（0xfe0013 dead 标记、ASecMap::cmdGetAll @0x62910 参考形状）
    闭环；FIT 取 Boot #64；WinBox 保持官方原生页（CLI-only）。
reason: |
  官方语料/REA 证明官方包从不扩展既有菜单 schema，只追加新子菜单；故以官方包形态在
  /interface/ethernet/pon 下附着唯一子菜单 config，承载 ponwrt 额外 9 配置 + 30 状态字段。
impact:
  - 新增独立包 1342177280.mem（base 0x50000000）；官方主 DB 77810ccc... 与全部官方文件零修改。
  - provider 0x6c 最小增量（W10-C 源 + 0xfe0013/0xfe0003/分页终止/0xfe001d）；trace.so 7a384562... 未改。
  - WinBox 官方页不受影响；扩展面仅 CLI；RAM-only，断电即回 Boot #63 行为。
validation:
  - QEMU：extras print/detail/value-list 39 字段全显；9 配置 set/回读 + /ram/pon.conf 物化；
    官方 7 列/detail/value-list/set/校验/monitor/terse 与 W10-C c5 逐字同形；
    SW-13 48 探针 token 与 W10-D 基线逐项相同；TAB 基线全含 + config；0 crash。
  - FIT Boot #64：三成员逐字节核验、布局 PASS、生产/QEMU initrd 仅 portinfo 1 处差异。
rollback: 移除 initrd 成员 ros/nova/lib/console/1342177280.mem 并还原 provider 3e4d075f...（或整机回 Boot #63 e16ddea4...）。
status: APPROVED（用户/协调者令在档；QEMU 全绿；板上项见待证）
```

---

## 9. 产物与哈希

| 对象 | 路径（$W=$S/pon_campaign/w11a_20261208） | sha256 |
|---|---|---|
| 本报告 | `$S/pon_campaign/extra_fields_20261207.md` | 自哈希见归档清单 |
| 包（39 字段） | `$W/1342177280-probe15.mem` | `fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5` |
| 构建器 | `$W/build_extra_full.py` | `c26f94229756ae55b5c8d836f981933e28ca451ca413d7d4696d1ca4ac4d2d5e` |
| provider 源/二进制 | `$W/provider_fix3.c` / `$W/pon-provider-fix3` | `1564c087…` / `3020d0ad…` |
| Boot #64 initrd | `$W/fit/initrd-boot64-w11a.cpio` | `c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393` |
| Boot #64 FIT | `$W/fit/xg-md-boot64-w11a-w10d.itb` | `e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb` |
| Boot #64 ITS / layout | `$W/fit/boot64.its` / `fit_layout_boot64.json` | `cbd3c76a…` / `1dd01ffd…` |
| QEMU initrd | `$W/artifacts/final/initrd-qb.cpio` | `9504c46c7bbc0350ed73910c910f5d6c7885324f0dc2a979f0a12fb73b3124ed` |
| 官方 CLI 回归转录 | `$W/artifacts/final/official_cli_final.txt` | `5d970637…` |
| extras brief/detail/vlist | `$W/artifacts/final/extras_{brief,detail,vlist}_final.txt` | `dae3d7fa…` / `1ea1850a…` / `f4da84f2…` |
| SW-13 / TAB | `$W/artifacts/final/sw13_console_raw.txt` / `tab2.txt` | `d325ba1c…` / `28a3f747…` |
| 校验转录 | `$W/artifacts/final/extras_validation_final.txt` | `fd0eed8f…` |
| provider 日志 / pon.conf | `$W/artifacts/final/pon-provider-final.log` / `pon.conf-final.txt` | `715ca08d…` / `a2e71785…` |
| QEMU 串口日志 | `$W/artifacts/final/p1-console.log` | `4d769435…` |

基线（不变）：主 DB `77810ccc…`、trace.so `7a384562…`、omcimain `e53e2624…`、launcher `bae20198…`、kernel #149 `5402b2ba…`、DTB `cd34284b…`、Boot #63 initrd/FIT `7872fb02…`/`e16ddea4…`、W10-D 报告 `23079bdb…`。

---

## 10. 待证

1. **板上**：Boot #64 启动/健康/文件不变量；官方 CLI 行（`pon1`）；extras `config print/detail/value-list` 与 `set` 回读；**状态/计数真值**来自 debugfs/sysfs/pond（无 OLT 时 LOS/未注册/计数不增长，不伪造 online）；`mode` genl SET_LINE 的驱动侧生效证据；WinBox 官方 PON 标签实点；write-sect 0/0——均 PENDING-CREDENTIALS/环境受限，QEMU 证据按 hash-parity 适用。
2. **无 OLT 限制**：olt-max-mtu、OMCI 认证/数据通道、T-CONT/GEM/VLAN 等协议态无法自然产生；扩展状态在板上应显示诚实空/0 或调试真值。
3. **id 方案**：本波沿用 legacy `0x1f0/0x220` 命名空间（与既有 provider/WinBox 合同一致）；若主 agent 要求独立 official-style 块，可迁移 `0x1480–0x14ad`（全语料零冲突），provider 加映射即可。
4. **WinBox 扩展**：本波按用户令 CLI-only；未新增 WinBox 消费（官方页由 net 提供，W10-D 已闭环）。
