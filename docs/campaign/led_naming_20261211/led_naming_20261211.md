# XG-040G-MD 收口波：官方 LED 命名（D2）+ system.x3 板级条目（D3）（2026-12-11）

- 文档 ID：`XG040G-LED-NAMING-X3`
- 日期：2026-12-11（CST）
- 角色：LED 收口子代理（REA + 内核 DTS 补丁 + 官方数据文件扩展 + 全栈 QEMU；**未上板、未改官方二进制、未提交**）
- 上游：`pon_campaign/health_family_20261211/health_family_20261211.md`（sha256 `02d716ca7324a65d9d6bece0eb464a8537136f3bc220df4b161087b6a5eb0db5`）
- 规则：R-01（官方二进制为准）、R-07/S-10（REA first）、R-10/S-13（诚实负结果）、S-2（中文）、S-5（先 QEMU）、S-8（官方数据文件结构分析 + 逐次记录 + 可回滚原件）
- 边界：Boot #84 在飞（板卡归其持有），本波**未触碰** `/home/free/xg-040g-md/fwdfast_rea/work/boot84_20261211/` 与 `/tmp/b84fit/` 的写操作（仅只读复制）；本波 DTB 与 system.x3 乘 **Boot #85**。

---

## 0. 结论（先给判定）

| 项 | 判定 | 一句话 |
|---|---|---|
| **D2 官方 LED 命名** | **PASS** | 由官方 `nova/bin/led` 过滤 REA + 官方 `system.x3` 物理类名表推导范式 `<iface>-led` / `<iface>-ledN` 与 `user-led`/`fault-led`/`ledN`；6 个 DTS 节点加 `label`（patch `0014`），生产 DTB 经 fdtput 只加 6 个 label，语义 diff 无其他变化。 |
| **D3 system.x3 板级条目** | **PASS（QEMU）** | 格式全字段逆向并做无损 parse→repack（原文件逐字节复现）；官方 led 硬断言条目数 139，追加第 140 条实测 SIGABRT，改为把 `xg-040g-md` 名称 + 6 个 LED 子项合并进宿主条目 #18（保持 139）；新文件 `0e4c841b…` / 119507 B。 |
| **S-5 全栈 QEMU** | **PASS** | `/sys/class/leds` 出现 6 个新名；`group0/trigger` 读取干净；官方 `nova/bin/led` 输出 `xml config found: xg-040g-md` 并 `+eth5-led/+eth5-led1/+fault-led/+led4/+led5/+user-led 255` 全部绑定，`-leds present-`，无 panic/assert。 |
| **物理点亮/真实 leds-gpio 绑定** | **PENDING-BOOT85** | QEMU virt 无 EN7581 GPIO/板级 DT，物理点亮与 DTS→leds-gpio 真实绑定须 Boot #85 真机目验（PLANNED-BOOT85）。 |

---

## 1. D2：官方 LED 命名

### 1.1 官方枚举过滤（复用健康波 REA 证据）

`nova/bin/led` 的 `FUN_0001d820@0x1d820`（健康波已 REA，本波复用其证据）：

1. `opendir(/sys/class/leds/)` 后逐项 `readdir`；
2. 名称必须**包含子串 `led`**（`__str_find(name,len,"led",0,3) != -1`）；
3. **不得以** `all-leds`、`sfp-`、`:green`、`:blue` **结尾**（`FUN_00015b84` 后缀比较）；
4. **不得以** `system-`、`group` **开头**（`FUN_00015c4c` 前缀比较）；
5. 名称**不得包含** `usb`、`power` 子串。

结论：现 DTS 无 `label` 时 Linux 6.18 `led_compose_name()` 组合出的 `green:power`、`green:wan`、`red:wan`、`green:wan-online`、`green:usb-2`、`green:usb-1` 全部被过滤（不含 `led` 或因 `usb`/`power` 被排除）。

### 1.2 官方命名范式的证据（不是发明）

证据 A：官方 `nova/etc/leds/system.x3` 的 **MAP 节点**（node id `0x39`）给出“逻辑名→物理类名”映射。物理侧（本板 classdev 名应遵循的一侧）实测取值：

- `etherN-led`、`etherN-led1`、`etherN-led2`、`etherN-green-led`、`etherN-yellow-led`；
- `sfp-sfpplusN-led1`、`sfp-sfpplusN-led2`、`sfpN-led`、`sfp-led`；
- `ether21-led1/2`、`sfp1-led`、`cap-led`、`link-act-led`。

证据 B：官方二进制字面量表：`eth0-led` … `eth24-led`（`ethN-led` 为内置默认范式）。

证据 C：官方配置/物理名表（全量扫描 139 个板条目）：`user-led`、`fault-led`、`poe-led`、`gps-led`、`lte-led`、`wlan-led`、`sfp-led`、`led1`…`led5`、`led-ok/up/down/left/right`、`fan-fault-led`、`poe-fault-led`。

证据 D：官方 `rb5009` 重建 DTS（证据目录 `docs/campaign/rb5009_model_20261211/evidence/dts`）使用 `function="user"/"sfp"`（无 label）；官方设备真实 classdev 名由 system.x3 MAP 目标闭环（官方 DTB 本体不可得，RB5009 报告已记 R-10 未决）。

### 1.3 本板选定名（六节点）

PON netdev 为 **`eth5`**（Boot #82 日志：`PON LED triggers registered: eth5-registration, eth5-los, eth5-online`；Boot DTB 的 `linux,default-trigger` 已适配 `eth5-*`），故接口类 LED 取 `eth5-led*` 范式。

| DTS 节点 | GPIO | 原 function/color | 现 class 名（原） | **新 label** | x3 子项（ifname / ledname / flags） | 依据 |
|---|---|---|---|---|---|---|
| `led-0` | 17 | power/green | `green:power` | **`user-led`** | — / `user-led` / 11 | 官方非接口 user 型 LED 模板 `('<none>','user-led',11)`；且绕开 `power` 子串 |
| `led-1` | 18 | wan/green（registration） | `green:wan` | **`eth5-led`** | `eth5` / `eth5-led` / 4 | 官方接口 link LED 模板（`ether1`/`led1` flags 4）；`ethN-led` 为二进制内置范式 |
| `led-2` | 19 | wan/red（LOS） | `red:wan` | **`fault-led`** | — / `fault-led` / 16 | 官方 `fault-led` 模板（flags 16，官方条目均无 ifname） |
| `led-3` | 20 | wan-online/green | `green:wan-online` | **`eth5-led1`** | `eth5` / `eth5-led1` / 1 | 官方第二端口 LED 模板（`ether1`/`led2` flags 1）；`ethN-led1` 同为二进制内置范式 |
| `led-4` | 34 | usb-2/green | `green:usb-2` | **`led4`** | — / `led4` / 11 | USB 名受 `usb` 子串排除，只能取官方通用物理名 `ledN`（wlan60 条目物理名 led1…led4）；user 型 flags 11 |
| `led-5` | 35 | usb-1/green | `green:usb-1` | **`led5`** | — / `led5` / 11 | 同上 |

约束自检：6 个新名均**含 `led`**，且不含 `usb`/`power`、不以 `all-leds`/`sfp-`/`:green`/`:blue` 结尾、不以 `system-`/`group` 开头。

> flags 语义说明：官方值来自同型条目实测（4=接口 link、1=第二 LED、16=fault、11=user 型）；flags 11 的三枚恰好对应官方 “This type is limited to 3 leds” 的 3 LED 上限。flags 的菜单语义未在真机运行验证，属 Boot #85 观察项。

### 1.4 DTS 补丁（交付）

- 路径：`opros_dev/kernel/patches/0014-xg040g-led-naming-official-enumerable.patch`
- sha256：`90938b8a41a87f4a58410dc841bcdef4a5012491d029c76998ea6e1fc16717bc`（1199 B）
- 目标：`arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts`（kernel 树权威件，原 sha256 `7dca67131553cbe85d762f0d691eb5067465b84efd91f326c950d059bddeda3b`）
- 内容：只在根 `leds` 节点 6 个 led-0…led-5 内各加 1 行 `label`；`function`/`color`/`gpios`/`linux,default-trigger`/`panic-indicator` 等**全部不变**。
- 验证：`patch -p1 --dry-run --batch --forward` rc=0；实际应用 rc=0，结果与工作副本逐字节一致。
- 注：DTS 源仍为 `pon0-*` 触发器；Boot DTB 的 `eth5-*` 是既有的二进制适配（phaseb 先例），本补丁不改触发器绑定。

### 1.5 DTB 重建（沿用近期 FIT 波的生产 FDT 配方）

配方依据：phaseb_fix_20261207 §3.2 —— 生产 FDT 用 `fdtput` 做最小二进制修改，避免重新编译引入 phandle 重排与 `/chosen bootargs` 旧版字符串差异。

1. 基线：Boot #83/#84 同源 `leds-fix-nvmem.dtb`，sha256 `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` / 24213 B（`prod-83ba0217.dtb` 删 4 个 nvmem 属性后的生产件，保留 `eth5-*` 触发名）；
2. `fdtput -t s <dtb> /leds/led-N label <name>` ×6；
3. 产物：`dtb/en7581-xg-040g-md-fp-leds-naming.dtb`，sha256 `126e29109267f7c739b75072600513f44c32bd2fa9eb0f3338cc9687f7ee0fa0` / **24349 B**；
4. 语义验证：`dtc -I dtb -O dts -s` 前后 diff **恰好 6 个 `label` 属性新增**，无其他差异（`dtb/fdtput.diff`；前后 dts sha `e327a2b5…` → `24dcfa49…`）；
5. 重编译交叉核验：把同 6 个 label 加到 phaseb `fix.dts` 并把 `pon0-*`→`eth5-*`（Boot 适配），`cpp + dtc` rc=0，产物 `dts/fix-leds-eth5.dtb` sha256 `55d0d7d2…` / 24212 B，decompile 见 6 个 label；与 fdtput 件仅差 phandle/bootargs（phaseb 已记录的预期差异）。

---

## 2. D3：system.x3 板级条目（S-8）

### 2.1 文件与消费者

- 官方文件：`nova/etc/leds/system.x3`（本波基准 `/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/etc/leds/system.x3`）
- 原始 sha256：**`e403c97ac1a86915eb31610406e362803394547b8ebb5fad5e3850a2bd958e86`** / 119044 B / 139 个板条目（`e403c97a` 为 7.26beta7 根；另一份 `6ce0dc12…` 属旧版 rootfs，非本板基准）
- 消费者：`nova/bin/led` 的 `FUN_0001e4bc@0x1e4bc` 主流程 —— `AHolder("/nova/store/led/settings")`、`xml::Document::Document("/nova/etc/leds/system.x3")`（0x1e964 调用），随后 `FUN_000184a8(iter, doc->root, 0x121)` 枚举板条目。
- 读取实现：`libuxml++.so`（sha256 `bd0d312454cc6a4c5d8d67179490246f06743a9da575f5b59e6f73f1f485baef`，REA 全量 148 函数）——`xml::Document::Document` 直接 `mmap` 文件；`xml::Node::find`/`size`、`xml::AttributeList::find/size`、`xml::Attribute::text/get<int>/get<vector<…>>`、`xml::NodeIterator::operator++` 按下列布局就地访问，无二次解析或校验和验证。

### 2.2 文件结构（字段级）

文件即一棵序列化树，根节点在偏移 0；无魔数/无校验和。所有整数小端。

**节点（Node）记录**

| 偏移 | 字段 | 说明 |
|---:|---|---|
| 0x00 | `u32 size` | 记录总长 = `size + 4` |
| 0x04 | `u32 node_id` | 标签哈希：根 `0x72`；板条目 `0x121`；LED 配置 `0x120`；映射 `0x39` |
| 0x08 | `u32 attr_size` | 属性区字节数 |
| 0x0c | … | 属性记录（`attr_size` 字节），其后顺序排列子节点记录，直到记录末尾 |

访问公式（REA）：属性首项 = `node+0xc`；属性区尾 = `node+0xc+attr_size`；子节点区尾 = `node+size+4`；子节点步进 = `child.size+4`。

**属性（Attribute）记录**

| 偏移 | 字段 | 说明 |
|---:|---|---|
| 0x00 | `u32 len` | 记录总长 = `len + 4` |
| 0x04 | `u32 key` | 属性名哈希（见 2.3） |
| 0x08 | `u32 type` | 0=text/blob；1=vector\<bool\>；2/3=int/vector\<int\> |
| 0x0c | `u32 count` | 向量元素数 |
| 0x10 | `u32 blen` | text: 载荷字节数；type 3 int：序列化字节类（观测 v<16→1，v≥16→2） |
| 0x14 | payload | `len-16` 字节；text 数据即 payload；int 值 = payload 前 4 B LE，其后为 `blen` 个 0 字节 |

示例（原始文件首字节）：`00 d1 01 00 | 72 00 00 00 | 00 00 00 00` → 根 `size=0x1d100`（=119040=文件长-4）、`id=0x72`、`attr_size=0`，子节点从 `0xc` 开始，首条即 `0x121` 板条目（`size=0x49,id=0x121,attr_size=0x41`）。

**属性键（实测语义）**

| key | 语义 | 载体 |
|---:|---|---|
| `2` | 板名：明文 text **或** 20 B SHA1 名称摘要 | 板条目属性；MAP 节点目标名也用 key 2 |
| `0x27` | 板条目匹配模式 flags（1/4/…） | 板条目属性 |
| `0x96` | 匹配辅助 vector\<bool\>（官方 L009 等条目） | 板条目属性 |
| `0xe0` | defconf 参数名（如 `defconfLte`、`L009`） | 板条目属性 |
| `0xab` / `0xc3` | 板级约束（市场/硬件选项） | 板条目属性 |
| `0x11f` | 接口名（`ether1`、`eth5`、`wlan60-1`…） | LED 配置子项 |
| `0x11c` | LED 名（逻辑或物理类名） | LED 配置子项、MAP 子项 |
| `0x26` | LED 配置 flags（4/5/6/8/9/10/11/16/17/18/…） | LED 配置子项 |

### 2.3 匹配逻辑（REA，0x1ea48–0x1f0dc）

`FUN_0001e4bc` 对 139 个 `0x121` 条目逐条、逐属性（key==2）执行：

- 取同条目 `0x27` flags（无则 0）：
  - flags==1：`strstr(board_env, 明文名) == board_env`（前缀/全等）；
  - flags==4：`SHA1(board_env)` 与 20 B 摘要比较；
  - 其他（无 flags）：取 `0x96`：
    - 有 `0x96`：按最小长度与内部名串比较；
    - 无 `0x96`：与 `getBoardName()` **字符串相等**，或与 `SHA1(getBoardName())` 摘要相等；再按存在性检查 `0xe0`/`0xab`/`0xc3` 约束。
- `getBoardName()`：`libumsg.so@0x4bcbc` → `/dev/flash` ioctl **0x80204605**；本移植由 `roscompat` 返回模块参数 `board_name`，init 以 `board_name=<ros.boardname>` 传入 → 运行期 **`xg-040g-md`**。
- `getMarketName()`：ioctl **0x80204636**；compat 返回全 0（空串）。

### 2.4 官方硬约束：条目数必须 139

`nova/bin/led` 在匹配前执行 `cmp r9,#0x8b` 并在失败时 `__assert_fail("bnum == 139","trigger.cpp",0x344,"loadXmlConfig")`（0x1ea1c–0x1ea34）。

**负控制（实测）**：先按“追加第 140 条”实现并在 QEMU 运行官方二进制，得到：

```
xg-040g-md,
Assertion failed: bnum == 139 (trigger.cpp: loadXmlConfig: 836)
died with signal 6 ... Aborted (core dumped)
led_rc=134
```

证据：`evidence/qemu/append140_assert.txt`；140 条文件保留为 `rootfs/system.x3.append-attempt.bin`（不用于交付）。

### 2.5 合并设计（保持 139）

宿主条目：索引 **#18**，偏移 `0x181b`，`id=0x121`，属性只有两条 20 B SHA1 名称摘要（`5bbe6bcf…`、`4b7f756c…`），无 `0x27/0x96/0xe0/0xab/0xc3`，子项仅 1 个（`0x120 ifname=wlan60-1 flags=5`）。选择理由：

- 无 flags → 明文名走 `getBoardName()` 等值匹配（与 L009 同类路径），无需计算/伪造摘要；
- 保留原两条摘要 → 原宿主板仍可按摘要匹配，行为不破坏；
- 子项极少 → 对宿主板的增量最小；
- 该条目无 60GHz 实机在本项目内，侧影响可控。

**逐项变更**（见 `rootfs/change_record.json`）：

1. 宿主条目属性追加：`key=2, type=0, count=0, blen=10, payload="xg-040g-md"`；
2. 宿主条目子项追加 6 个 `id=0x120`：

| ifname | ledname | flags(0x26) |
|---|---|---|
| — | `user-led` | 11 |
| `eth5` | `eth5-led` | 4 |
| — | `fault-led` | 16 |
| `eth5` | `eth5-led1` | 1 |
| — | `led4` | 11 |
| — | `led5` | 11 |

flags 记录按官方模板逐字节构造（int32 LE + `blen` 个 0；11/4/1 为 `blen=1`、16 为 `blen=2`）。

**结果**：

| 项 | 原始 | 新文件 |
|---|---|---|
| 路径 | `rootfs/system.x3.orig`（另存 `rootfs/rollback/system.x3.orig`） | `rootfs/system.x3.xg040g` |
| sha256 | `e403c97ac1a86915eb31610406e362803394547b8ebb5fad5e3850a2bd958e86` | `0e4c841be93ea3629e3a1b6c977988efb78b943743351a777bcdd3d9ad4afdc8` |
| 大小 | 119044 B | 119507 B（+463 B） |
| 板条目 | 139 | **139（不变）** |
| 宿主子项 | 1 | 7（原 wlan60-1 + 本板 6） |

### 2.6 无损 parse/repack（S-8 要求）

工具：`scripts/x3lib.py`（全树 parse → 重算每个 `size`/`len`/`attr_size` → 重新序列化）+ `scripts/x3merge_xg040g.py` + `scripts/x3dump.py`（独立结构校验器，全文件 `ERRORS 0`）。

- 原始文件：parse→repack **逐字节相等**（119044 B，sha256 `e403c97a…` 不变），139 条目；
- 新文件：parse→repack **逐字节相等**（119507 B，sha256 `0e4c841b…` 不变），139 条目，宿主条目 = 3 个名称属性 + 7 个子项；
- 独立 dumper 对新文件递归遍历 `ERRORS 0`。

### 2.7 S-8 义务清单

| 义务 | 落点 |
|---|---|
| 结构分析（字段级） | 本报告 §2.2–2.3；REA 证据 `evidence/rea/libuxml*`、`evidence/x3_official_summary.txt`（139 条目全量摘要，sha `83d12e17…`） |
| 逐次变更记录 | `rootfs/change_record.json`（sha256 `10f0480690395deeb2042585af1be239d2afa4baadb5b983665fe51de26c92ae`） |
| 可回滚原件 | `rootfs/rollback/system.x3.orig`（sha256 `e403c97a…`，逐字节=官方原件） |

---

## 3. S-5 全栈 QEMU 验证

### 3.1 环境

- `qemu-system-aarch64 -M virt -cpu cortex-a53 -m 1536 -smp 2`；
- kernel：`Image.gz-152`（sha256 `c6f9ccf71ade765cbedec982f59c21faec9722d2916fa8cbf63bcf3d0e970f1f`，Boot #84 同源，只读复制）；
- DTB：QEMU virt 标准 `virt-qemu-2g2c.dtb`（sha256 `7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14`）。**EN7581 板级 DTB 无法在 virt 启动**（实测空输出，见 §3.4 限制）；
- initrd：`/tmp/b84fit/initrd-boot84-vlanmfc.cpio` 只读复制后，仅替换 `ros/nova/etc/leds/system.x3` 并新增 QEMU-only 六类名 stand-in 模块；产物 `qemu/initrd-ledn.cpio` sha256 `92dce1bdad0e4349d2e0577889ecb257d2b736942aa43a8a2e103cc7fb0bd688` / 108068792 B；guest 内 `wc -c /ros/nova/etc/leds/system.x3` = **119507**；
- QEMU-only stand-in：`qemu/leds_naming_test/leds_naming_test.ko`（sha256 `2032d68d421f6c7f84bfce1efaf5f850eee04c97dad84675ba59af40dba051fb` / 39488 B，vermagic `6.18.60 SMP mod_unload aarch64`），注册与 DTS label **完全同名**的 6 个 LED classdev；
- 官方用户态：`ros.elf=/nova/bin/loader`、`ros.boardname=xg-040g-md`、`ros.dbgsh=2222`；`ledgroup.ko` 由官方 `led` 无条件加载；`leds-gpio.ko` 另行 on-demand insmod（与 Boot #84 部署手法一致）；
- 独立端口（38380/38381/38383/38384/38392）与独立 `/tmp/ledn_qemu/`，不与在飞 QEMU 冲突。

### 3.2 结果

1. `/sys/class/leds`（stand-in 加载后）：

```
eth5-led  eth5-led1  fault-led  group0 group1 group2 group3  led4  led5  user-led
```

2. `group0/trigger` 读取干净：

```
[none] timer heartbeat default-on netdev group0.0..0.7 group1.0..1.7 group2.0..2.7 group3.0..3.7
```

3. 官方 `nova/bin/led` 实际运行（`chroot /ros /nova/bin/led`，stdout 记录，`evidence/qemu/led_binary_run.log`）：

```
xg-040g-md,
xml config found: xg-040g-md
trigger: wlan60-1 5 0
trigger:  11 1
trigger: eth5 4 1
trigger:  16 1
trigger: eth5 1 1
trigger:  11 1
trigger:  11 1
error: while loading config from store: This feature is not supported on this board! (16646150)
discover ifaces 2
waiting for: 2
triggers updated: [none] timer heartbeat default-on netdev group0.0 ... group3.7
+eth5-led	255
+eth5-led1	255
+fault-led	255
+led4	255
+led5	255
+user-led	255
-leds present-
```

说明：
- `xml config found: xg-040g-md` → D3 条目被官方二进制选中；
- `+<name> 255` ×6 → 6 个类名全部被枚举并完成 trigger/亮度绑定；
- `trigger: wlan60-1 5 0` 是宿主条目原有 wlan60-1 子项（0 个 LED），无害；
- `led_rc=143` 是测试脚本 `timeout 10` 的 SIGTERM，不是崩溃；
- boot-time 官方 `led` 服务（loader 启动）在新 x3 下进入 `RUNNING` 并保持存活（无 assert）；
- 控制台全文无 panic/Oops/BUG（`grep` 仅命中 cmdline 中 `panic=0` 字样）；`leds_naming_test: registered 6 classdevs`。
- `error: while loading config from store: This feature is not supported on this board!` 为官方 `/nova/store/led/settings` 加载门的既有提示，非致命、不影响后续枚举/绑定；真机 Boot #85 复核。

4. 负控制：140 条追加 → `Assertion failed: bnum == 139` / SIGABRT（§2.4），证明“保持 139”的设计是官方二进制契约要求。

### 3.3 不能在本 QEMU 证明的项（PLANNED-BOOT85）

| 项 | 原因 | 去向 |
|---|---|---|
| 物理 LED 点亮/颜色/闪烁 | QEMU virt 无 EN7581 pinctrl/GPIO，无板级 `/sys/firmware/devicetree/base/leds` | Boot #85 真机目验（用户视觉） |
| DTS `label` → leds-gpio 真实 classdev 绑定 | 同上；`leds-gpio.ko` 在 virt insmod rc=0 但注册 0 个类设备 | Boot #85 真机 `/sys/class/leds` 实读 |
| PON `eth5-*` trigger 与 LED 驱动的联动 | virt 无 airoha-xpon（pon-launch 120 s 超时） | Boot #85（Boot #82 已证 PON 触发注册） |
| 官方 LED 菜单/WinBox 视觉 | 需真机 + CLI/WebFig 目验 | Boot #85 |

### 3.4 板级 DTB 的 QEMU 探测（负结果）

以 `-M virt -dtb leds-fix-nvmem.dtb` 启动 kernel #151：串口 0 字节输出、无任何 console 行（超时）。结论：EN7581 板级 DTB 不能用于 QEMU virt；QEMU 验证采用 virt DTB + 同名类名 stand-in，绑定层留给真机。

---

## 4. Boot #85 staging

本波**不触碰** Boot #84 在飞目录与 FIT 工作区。stage 于 `.../staging/wp12/pon_campaign/led_naming_20261211/`：

| 产物 | 路径 | sha256 | 大小 |
|---|---|---|---|
| FIT fdt 成员 | `dtb/en7581-xg-040g-md-fp-leds-naming.dtb`（同 `boot85/`） | `126e29109267f7c739b75072600513f44c32bd2fa9eb0f3338cc9687f7ee0fa0` | 24349 B |
| initrd 内 system.x3 | `rootfs/system.x3.xg040g`（同 `boot85/`） | `0e4c841be93ea3629e3a1b6c977988efb78b943743351a777bcdd3d9ad4afdc8` | 119507 B |
| initrd 替换脚本 | `boot85/apply_x3_to_initrd.py` | `26b8820f859ad562f60e078140d65368ebd7cc4a0d703c9c21ecae1241429cda` | 1470 B |
| Boot #85 说明 | `boot85/README_BOOT85.txt` | `605cd3af438615b96ebc6ae13f7dc4bd0c1c1cc80cccc22ffa30b8ee2e7fa121` | 1110 B |
| DTS 补丁 | `patches/0014-…patch`（同时装入 `opros_dev/kernel/patches/`） | `90938b8a…` | 1199 B |

用法：Boot #85 以自身 base initrd 运行 `apply_x3_to_initrd.py base.cpio out.cpio`（只替换 system.x3 成员；ledgroup/leds-gpio 等其余成员逐字节保持），FIT 的 fdt 成员换成新 DTB。已用 Boot #84 initrd 演示：产出 `0a9ac0c8…` / 108029104 B，system.x3 校验一致。

---

## 5. 台账、镜像与可回滚

- **台账**：CAMPAIGN `results.jsonl`（`/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl`）以 `flock` 单飞追加 `XG040G-LED-NAMING-X3`（status PASS）：行数 1538→1539，追加前 sha `cc5c0a06…`，追加后 sha `16c0f1bd…`；行副本 `ledger_row_XG040G-LED-NAMING-X3.json`。
- **R-08 镜像**：本波变更源/产物镜像至 Windows `E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod\realdevice_merge\staging\wp12\pon_campaign\led_naming_20261211\`（DTS patch、x3 新件/原件/回滚件、脚本、证据、报告）。
- **回滚**：`rootfs/rollback/system.x3.orig`（官方原件）；DTB 基线 `cd34284b…`；DTS 补丁可 `patch -R` 撤销。

---

## 6. 限制与诚实负结果

1. QEMU stand-in 模块只验证**用户态契约**（过滤/匹配/枚举/绑定），不等价于 leds-gpio 真实绑定；真机绑定与物理点亮是 Boot #85 的判据。
2. 宿主条目（wlan60-1 摘要板）在本次修改后多出 6 个本板 LED 子项；其原名称摘要保留、匹配行为不变，但该板若运行将获得 6 个额外配置（引用 eth5/led4/led5 等不存在的对象）。这是保持 139 约束下的最小侵入取舍；原件可回滚。
3. flags 11/4/16/1 取自官方同型模板，菜单/触发类型的运行期语义未在真机验证。
4. `getMarketName()` 在 compat 返回空串；本条目依赖 `getBoardName()` 明文等值路径。若官方真机以市场名匹配，需 Boot #85 复核（`xml config found` 是否仍然出现）。
5. DTS 源触发器仍为 `pon0-*`，Boot DTB 使用 `eth5-*`（既有适配）；本补丁只加 `label`，不改变该差异。
6. 140 条追加负控制仅证明“条目数必须 139”；未证明其他官方文件版本是否同样硬编码（本版 7.26beta7 实测如此）。

---

## 附录 A：关键命令（可复现）

```sh
# DTS patch
patch -p1 --dry-run --batch --forward < patches/0014-xg040g-led-naming-official-enumerable.patch
# DTB (production-FDT recipe)
cp leds-fix-nvmem.dtb new.dtb
fdtput -t s new.dtb /leds/led-0 label user-led      # ... led-1..led-5
dtc -I dtb -O dts -s old.dtb > a.dts; dtc -I dtb -O dts -s new.dtb > b.dts; diff a.dts b.dts
# x3 lossless + merge
python3 scripts/x3lib.py  # parse/repack API
python3 scripts/x3merge_xg040g.py
# QEMU helper (server-side dbgsh client)
python3 scripts/ledn_dbg.py 38392 < cmds.txt
```

## 附录 B：证据索引

| 证据 | 路径（pon_campaign/led_naming_20261211/ 下） |
|---|---|
| REA libuxml++ 全量 | `evidence/rea/libuxml/`（148 函数，index sha 见 manifest） |
| REA getMarketName | `evidence/rea/libumsg_boardname/0x5c204.c` |
| x3 官方全条目摘要 | `evidence/x3_official_summary.txt` |
| x3 结构 dump（新文件） | 由 `scripts/x3dump.py` 生成（报告内摘录） |
| fdtput 语义 diff | `dtb/fdtput.diff`、`dtb/before.fdtput.dts`、`dtb/after.fdtput.dts` |
| DTS 重编译交叉件 | `dts/en7581-xg-040g-md-fp.fix-leds-eth5.dts`、`dts/fix-leds-eth5.dtb` |
| QEMU 控制台 | `qemu/qemu-console.log`（sha `2613b23a…`）、`evidence/qemu/qemu-console-merged139.log` |
| 官方 led 运行日志 | `qemu/led_binary_run.log`（sha `ce6af04f…`） |
| 140 条负控制 | `evidence/qemu/append140_assert.txt` |
| 变更记录 | `rootfs/change_record.json` |
