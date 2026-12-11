# GDM1/GDM4/PON 端口统计的官方语义核定（REA）— XG-040G-MD / RouterOS 7.26beta7 ARM64

- 日期：2026-12-11（CST）
- 角色：只读 REA 研究子 agent；未改任何源码、未上板、未 commit
- 规则：R-01（官方二进制为准）、R-07（二进制分析用 REA；objdump/strings 仅作标注的交叉核对）、R-10（负结果与失败如实记录）、S-2（简报英文/交付中文）
- 结论对象：F3-(a)「官方语义限制：非 GSW 口没有统计」是否必须被推翻

---

## 0. VERDICT（结论先行）

**判定：B — F3-(a) 维持，但必须按本报告的边界修正其表述。**

官方 7.26beta7 ARM64 制品（`routeros-7.26beta7-arm64.npk` + 由其 `boot/kernel` destuff 得到的 `Image726.elf`）中：

1. **不存在 EN7581/EN7523（EcoNet/Airoha）以太网/交换驱动**：vmlinux 全镜像中 `en7581`/`airoha`/`mt7530`/`mt7531`/`gdm` 字符串计数均为 0；`econet,en7523` 只有 1 处（0x89e04c），其仅有的两个 xref（0x3498b4/0x3498d8）位于 PCIe 配置 quirk `FUN_00349824`，与以太网无关。
2. **官方 295 个 .ko 中没有任何模块注册 id=0xe(14)（econet 家族）或 MT7531 家族的 `switch_type`**；能注册 type 的只有 5 个模块，id 为 7/16/17/22/24/28/33/35/41。`switch.ko` 自身 `init_module`（0x108b60）只创建 NETLINK 31 socket，不注册内建 type。
3. 官方 `switch.ko` 的端口模型**只从 DT switch 节点的子节点（`port-number` 属性）创建 switch port**；`0x89f8/0x89f9` 原始寄存器读/写在 **master switch0** 上经 `switch_type->read/write`（ops+0x168/+0x170）执行，**不带端口参数**。官方对 econet 家族的唯一痕迹是：type id==14 时端口号整体 +8（0x102800 行 104）——这只是端口编号偏移，不是 GDM MIB 实现。
4. 因此：**没有官方 EN7581 侧「GDM/PON 经 master ioctl 出统计」的实现可供对齐；F3-(a) 不被官方证据推翻。** F3-(a) 的正确表述应从“框架/官方语义不允许 MAC 直连口统计”修正为“官方制品根本没有 EN7581 平台端口模型与驱动；官方统计模型本身是 switch 端口模型 + 原始寄存器通道，框架并不禁止 GDM 口成为 switch port（econet +8 偏移、port 节点可挂 ethernet phandle 均可容纳）”。

> 如果用户的目标是**stock 原厂固件行为对齐**（而非 MikroTik 官方 RouterOS 语义），则可以做 A 式功能扩展；见 §5 的草图与前置阻塞项。该扩展必须按 S-1 记为“超出官方语义的功能增强”。

### 0.1 判定要点表

| 问题 | 结论 | 关键证据 |
|---|---|---|
| Q1(a) 官方端口表如何填充 | DT switch 子节点 + `port-number`；每节点一个 switch_port netdev，`mac->ports_by_num[]`；官方制品无 EN7581 端口节点/驱动 | E04、E06、E09 |
| Q1(b) GDM/GMAC MIB 是否经同一 0x89f8/0x89f9 可达 | 通道路由是 type 无关的 raw 寄存器读写；但官方无 EN7581 type 实现，无 GDM MIB 映射可证；我方 type 的 read 仅映射 GSW 0x8000 窗口 | E02、E06、E12 |
| Q1(c) PON MAC 是否有统计行 | 官方制品中无任何 PON/switch 模型；PON 在硬件上属于 GDM2，计数器在 FE GDM MIB，不在 GSW 窗口 | E09、E13 |
| Q2 net 如何寻址端口 | 非固定 0..N；按接口逐个 ioctl 0x89f0/0x89f1/0x89fa 发现 switch 成员与身份 | E10 |
| Q3 我方现状 | 只注册 GSW port@2/3/4/6；GDM/PON netdev 无私有 ioctl、无 ethtool 统计；type read 仅 GSW 窗口 | E12 |
| 旧报告 0x308x“MIB 序列” | **更正：是 S17 ACL/队列表访问，不是端口 MIB** | E11 |

---

## 1. 证据基线与制品来源

| 制品 | sha256 | 说明 |
|---|---|---|
| `routeros-7.26beta7-arm64.npk` | `29d3e0c2d0b75b9cf733c1e58f6c8af4588259995eff0c0c2def45e1438196b6` | 官方 7.26beta7 ARM64 system 包（squashfs @0x1000） |
| `rootfs/lib/modules/5.6.3/drivers/net/switch.ko` | `f933371fb3167aefde9a4c4e0c5b2c35e548ac601c44d26b856f6cc0e45e7054` | 由 NPK 直接 `unsquashfs -cat` 提取，哈希与 rootfs 副本、`switch_abi_20261126/sw/switch.ko` 三方一致（E01） |
| `kernel726/Image726.elf` | `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86` | 官方 boot/kernel 经块标签 destuff/xz 得到的 vmlinux（5.6.3，#2 SMP Nov 19 2026） |
| `rootfs/nova/bin/net` | `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95` | 官方 net（ARM32），用户态行为结论文档源 |

分析工具链：服务器端 REA 6.10.1 + Ghidra 12.2（profile digest `79602b89…`）。本波新增的 REA 运行：`search_strings`（econet,en7523）、`inspect_native_instruction`（0x89e04c 的 xref）、`decompile`（0x3498b4 所在函数）、`read_bytes`（9 个 switch_type 实例 id）、`instructions`（switch_port_ioctl 常量枚举）。其余引用复用既有全量语料 `work/pseudocode/`、`work/pseudocode_user/`。

> 说明（来源边界）：本报告所称“官方制品”严格指上述 NPK 与其内核。若用户另有 EN7581 板级包/内核（例如未来版 RouterOS 或板厂 SDK），结论需复跑。R-10 已记录该边界。

---

## 2. Q1 — 官方 switch 端口模型与 0x89f8/0x89f9 通道

### 2.1 (a) 端口表如何填充：DT 子节点 + `port-number`

官方 `switch_init_of_port` @0x107dd0（E04）：
- `of_property_read_variable_u32_array(param_2, "port-number", &local_60, 1, 0)`；失败即 `printk("switch: cannot add port - no port number")` 并 `-EINVAL`。
- 读取 `sfp-plus`/`combo`/`rgmii`/`qsfp*`/`hidden`/`lane-count` 等属性组成 `cfg`，然后对每个 lane 调用 `FUN_00102800`（0x102800）创建 netdev。
- 0x102800 中：`alloc_etherdev_mqs(0x27c0, …)` → 把 `port->id = param_2`（+0x70a）、`port->mac = param_1`（+0x710）；`mac->ports_by_num[port->id] = port`（+0x528）；`register_netdevice()` 后把 `mac->ports[]` 与 bitmap 更新。**端口号是 DT 提供的，不是从 MAC 类型推导的。**
- 端口节点可以引用一个以太网节点（CPU port）：`port@6 { ethernet = <&gdm1>; hidden; }` 这类用法在端口创建时取该节点的 MAC 地址并生成 hidden switch port。

**econet 特判（官方唯一 EN7523 家族痕迹）**：0x102800 行 104：
```
iVar5 = of_machine_is_compatible("econet,en7523");
if (iVar5 != 0)
    param_2 = param_2 + (uint)(*(int *)(*(long *)(*(long *)(lVar6+0xf90)+0xa0)+0x10) == 0xe) * 8;
```
即当 `switch_type->id == 0xe(14)` 时，DT 的 port-number 整体 +8。它证明官方 econet 平台把端口 id 放在 8+ 的 GDM/PSE 区间，但**没有**证明存在 GDM MIB 读取实现（该 type 驱动不在制品内）。

### 2.2 (b) 0x89f8/0x89f9：master-only 的 raw 寄存器通道

官方 master `switch_ioctl` @0x107240（E02）：
- 0x89f9（批量写，最多 24 对）：逐对调用 `(**(code **)(*(long *)(param_1+0x920)+0x170))(lVar5, addr, val)`。
- 0x89f8（单读/批量读，最多 24 个）：`(**(code **)(*(long *)(param_1+0x920)+0x168))(lVar5, addr)`（单读，count==0）或按 `addr + i*4` 循环读（批量）。
- `param_1+0x920` 是 `switch_mac->type`；`lVar5 = param_1+0x880` 是 `switch_mac` 自身。**调用签名 (mac, raw_addr[, val]) 中没有端口号。**
- 我方冻结 ABI 静态断言吻合：`read=0x168`、`write=0x170`、`update_stats=0x178`（`en7581_abi_check.c:176-180`）。

**端口 netdev 不提供原始寄存器读写**：REA `instructions` 对官方 `switch_port_ioctl` @0x106800 的常量枚举（E03）只有 `0x89fe/0x89fa/0x89f5/0x89f4/0x89f3/0x89f2/0x89f0`（default 覆盖 0x89f1）；**不存在 0x89f8/0x89f9**。端口 ioctl 只回答身份/子命令（0x89fa 返回 `port->id`，见其反编译行 312-313；0x89f0 返回 `mac+0xc` 并 copy 16 字节身份；0x89f1 返回 `mac+0x10` switch index）。因此“每端口 MIB 读取”必须由 net 用端口 id 组出 raw 地址，再发给 **switch0 master** 的 0x89f8。

### 2.3 (c) GDM/PON 覆盖：官方制品中完全缺席

- **vmlinux（Image726.elf）**：`en7581`/`EN7581`/`airoha`/`mt7530`/`mt7531`/`GDM`/`gdm`/`register_switch_type`/`switch_init_of`/`switch%d`/`rb,switch-mt7531ae` 计数全为 0；`econet,en7523` 仅 0x89e04c 一处（E09-A）。其 xrefs 为 0x3498b4/0x3498d8，均在 `FUN_00349824`（PCIe 配置字节 0x3c/0x3d 的 en7523 quirk），**不是网络驱动**（E09-B、REA_vmlinux_FUN_00349824.json.txt）。
- **vmlinux 内嵌 DTB**：仅 2 个 FDT——`MA53m`（`qcom,ipq5332`）与 of unittest 测试 DTB；没有 EN7581/EN7523 板级 DTB（E08）。
- **官方 295 个 .ko**：import `register_switch_type` 的只有 `alder_eth(41)`、`hk_eth(22)`、`marvell_amethyst(28/35/33)`、`prestera_dx_mac(16/17/24)`、`ath8327(7)`；**没有 id 14（econet）或 MT7531 家族**（E06）。`mtk_eth.ko` 不注册 type，只 import `switch_get_ethtool_stats/alloc_switchdev`，其私有 ioctl（`mtk_do_priv_ioctl` @0x10c5c4）是另一套 0x89f1/0x89f2 语义（小地址 GSW 读写），不提供 switch 框架端口身份。
- **switch.ko 本身**：`init_module` 0x108b60 只建 NETLINK 31；无内建 type；compatible 表（22 个 `rb,switch-*` + `econet,en7523`，E05）是数据表，`rb,switch-mt7531ae@0x10c0f8` 无 Ghidra 引用，且没有驱动模块实现它。
- **PON**：官方制品中 PON 只作为 GDM2 MAC 存在（与我们的 DTS 一致），没有任何 switch 端口行或 PON 统计模型。

**Q1 直接回答**：官方 EN7581 内核侧**不服务** GDM1/GDM4/PON 的 MIB/统计——不是因为它被框架禁止，而是因为官方 7.26beta7 ARM64 制品里根本没有 EN7581/EN7523 的以太网/交换驱动与端口模型。F3-(a) 不被推翻；但其归因应由“官方语义限制（非 GSW 口无统计）”改为“官方制品对该平台无实现”。

---

## 3. Q2 — net 如何寻址端口（不是固定端口集）

官方 net 的语料（`work/pseudocode_user/nova__bin__net/`，sha256 `fc7ab1e5…`）显示：

- `FUN_00041dd0` @0x41dd0（每接口初始化）行 467/475：对接口名调用私有 ioctl **0x89f0** 与 **0x89f1**，结果分别存入 iface+0xd8/+0xdc（E10-10.1）。
- `FUN_00063410` @0x63410：
  - 非 `switch` 名接口：0x89f1 取得 **switch 索引**，用它查找/创建 switch 对象并命名 `switch{idx+1}`（行 84、139）；0x89f0 取得 **switch 类型/variant**，经 `FUN_00063290` 写入 switch 对象 +0x1c 并刷新 capabilities（行 147-148，E10-10.2）。
  - `switch` 名接口：0x89fa 取得端口/能力字段（行 58、161、267、314；E10-10.3）。
- 寄存器访问包装 `FUN_00060384`（0x89f8 读）、`FUN_000603d4`（0x89f9 单写）、`FUN_00060418/0x6047c`（0x89f9 批量写）都以**接口名字符串**定位 netdev（`*(int *)(param_1+100)+0xc`），而不是固定端口号（E10-10.4）。

**结论**：net **不迭代固定 0..N 端口表**；它按接口逐个询问内核 switch 身份（0x89f0/0x89f1/0x89fa），据此把接口归入 `switchN` 对象。若内核让 ether2/ether3/pon1 的 netdev 正确回答这些 ioctl，net 无需任何用户态改动就会把它们当作 switch 端口的候选。

**诚实挂账（R-10）**：net 的**统计填充函数**（把 Q44c…Q4c7 等值写入接口对象的点）仍未在语料中定位；语料存在运行期填充分派表边界（旧报告 §7 已记录）。因此“net 用端口 id 组 0x4xxx MIB 地址”的具体公式**尚未证明**——但 `FUN_0008f9bc`（"apply s17"）已证 net 在同一 switch 抽象里使用 `port * 0x100 + 0x10c` 的每端口寄存器寻址，是唯一的间接线索。

---

## 4. Q3 — 我方 en7581_fp 后端现状

来源：`work/fwdfast_kmod/en7581_fp_work_lag`（canonical，含 `en7581_switch_ops.c`、`en7581_stats.c`、`en7581_txrx.c` 等；E12）。

1. **端口模型**：`en7581_main.c:796` 注册 `en7581_switch_type`，`EN7581_SWITCH_TYPE_ID = 51`（0x33，我方自有 id，非官方 id）。master port 来自板级 DTB `en7581-xg-040g-md-fp-p0.dtb` 的 `switch@1fb58000`（compatible `rb,switch-mt7531ae`）：`port@2/3/4`（lan2/lan3/lan4）+ `port@6`（CPU，`ethernet=<GDM1>`）。GDM1/GDM4/PON 的 netdev（eth0/eth1/eth5）由 `en7581_dp.c` 单独创建，**不在** master port 模型中。
2. **read/write ops**：`en7581_switch_ops.c:287-295` → `en7581_gsw_reg_read/write` → `gsw_valid_off()`（`en7581_gsw.c:316-343`），只允许 `off <= EN7581_GSW_REG_MAX(0x7ffc)`、4 字节对齐且 `off+4 <= fp->sw.size(默认 0x8000)`；窗口基址 0x1fb58000。**FE/GDM MIB 寄存器（GDM_BASE+0xf4/0x104…）不在该窗口，当前 0x89f8 路径不可达。**
3. **GDM/PON netdev 表面**：`en7581_dp_eth0/eth1_netdev_ops`（`en7581_dp.c:673-695`）无 `ndo_do_ioctl/ndo_siocdevprivate/ndo_eth_ioctl`；ethtool ops 只有 `get_drvinfo/get_link/get_link_ksettings`（无 `get_strings/get_sset_count/get_ethtool_stats`）。PON（eth5）同族。故 net 的 0x89f0/0x89f1 在这些口上直接失败 → 不会加入 switch 对象 → 统计页 `hideonempty` 整列空白。这正是实机现象的代码级解释。
4. **已有硬件 MIB 定义**：`en7581_regs.h:203-227` 已含上游 airoha_eth 的 59 个 `REG_FE_GDM_*`（MIB_CFG、TX/RX OK pkt/byte、drop、BC/MC、runt/long、长度桶等），只是尚未接入任何“每端口统计”通道。
5. **en7581_stats.c** 只是 fast-path 的 per-CPU 聚合（packet_hook fp 统计），不提供 GDM MIB，也不经 0x89f8。

---

## 5. 仅当目标是 stock 原厂固件对齐时：A 式扩展草图（未实现，非官方语义）

> 触发条件：用户希望“原厂 XG-040G-MD 固件那样 6 口都有统计”，而不是要求与 MikroTik 官方 RouterOS 语义一致。上游 `airoha_update_hw_stats()`（`airoha_eth.c:2114-2145`，E13）证明 EN7581 的 GDM1–GDM4 各有完整 MIB（FE 寄存器，非 GSW），原厂固件就是把它折进 netdev stats64/ethtool。RouterOS net 不吃 ethtool 统计，所以必须走它自己的 switch 通道。

**方案（最小侵入，保持现有数据路径）**：
1. `en7581_dp.c`：给 eth0/eth1/eth5 的 netdev_ops 增加 `ndo_siocdevprivate`，实现官方 switch_port_ioctl 的身份语义：
   - `0x89f1` → 返回 switch0 的 `switch_index`（与 master 一致）；
   - `0x89f0` → 返回与 switch0 相同的 variant，并按官方语义 copy 16 字节身份；
   - `0x89fa` → 返回合成的 port id（建议落在 GDM/PSE 区间 8/9/…，与 econet +8 证据一致）；
   - 其余 0x89f0–0x89fe 按官方端口语义返回 `-EINVAL`/`-EOPNOTSUPP`。
2. `en7581_switch_ops.c` / `en7581_gsw.c`：扩展 `en7581_ops_read`（0x89f8）在合成 port id 对应的 MIB 页地址上做**只读**翻译：把 net 的 `0x4000 + port*0x100 + off`（MT7530 页格式；待 Q2 阻塞项确认）映射到 `REG_FE_GDM_*`（GDM_BASE+0x104…，64 位 H/L 合并），`en7581_ops_write` 对这些地址返回 `-EINVAL`。
3. 不改官方 net/JG/console DB；不需要新增 DT 端口节点（若采用官方 DT 端口方案，switch.ko 会新建 netdev，与 eth0/eth1/eth5 的 QDMA/GDM 数据路径和 MAC 所有权冲突，工作量和风险更大）。
4. 按 S-1 需记录：理由（stock 原厂对齐/用户可见字段完整性）、影响面（GDM/PON 只读计数页）、验证（QEMU 预验证 + RAM-only 上板）、可回滚 patch。

**前置阻塞项（必须先 REA 闭环）**：net 统计填充函数及其 MIB 地址公式未定位（Q2 挂账）。在确认公式前，方案第 2 步的地址翻译属于推测，不应开工。建议下一波：以 Q44c/Q4ab 等 JG 字段 id 为种子，恢复 net 运行期填充分派表（旧报告 §7 的 pointer table `0x1c48ac/0x1c48c4` 路径），定位统计读取点。

---

## 6. 更正、负结果与挂账（R-10）

1. **旧报告 0x308x“MIB 序列”更正**：`FUN_0006de90`@0x6de90 写 0x3088–0x309c 六参数后写 0x3080 并轮询 bit26；`FUN_0006de58`@0x6de58 写 0x3080（`param_3<<0x1b | param_4<<0x14 | param_5 | 0x80000000`）。其两个调用者 `FUN_0006ea3c`（打印 `rule:`/`mask:`/`acco:`）与 `FUN_00071f04`（`loaded %u rules`，写 0x3064=0xf、0x3060=0x3c）明确是 **S17 ACL/队列表装载/导出**，不是每端口 MIB（E11）。我方后端也把 0x3080–0x309f 标为 "S17 ACL/queue window，EN7581 上不存在"（`en7581_gsw.c:197-222`）。旧报告“net 统计=0x308x MIB capture”一句不成立；但“net 无 SIOCETHTOOL GSTATS 路径”的 12/12 枚举结论仍成立，故“内核私有通道是唯一扩展统计可能来源”这一主线不变。
2. **net 统计填充点未定位**：语料边界/运行期分派表缺失；本波未强行猜测（R-10）。
3. **官方 EN7581 驱动缺席是来源边界结论**：我们检查的是 7.26beta7 ARM64 system NPK（295 .ko）与 destuffed vmlinux。NPK 的 `boot/` 为空，板级 DTB 不在制品内。若另有 EN7581 板级包，需重跑本清单（E09 的命令可直接复用）。
4. **`pseudo_core` 语料快照不匹配**：其 `decompile-index.json` 的 target_sha256 为 `7d6c4071…`，与当前 `Image726.elf`（`2c79f464…`）不同（Image726.elf 在 2026-11-24 22:33→22:41 间被替换过）。本报告只使用与该 sha 匹配的 `pseudo_netcore`（2c79f…）以及直接对当前文件执行的新 REA 查询；`pseudo_core` 的地址仅作旁证且已标注。
5. **econet +8 的解释边界**：它证明官方 econet 家族端口 id 进入 8+ 区间，但未证明其 GDM MIB 服务；不得据此单独判定 A。
6. **`al.ko` 身份澄清**：`al.ko` 是 Annapurna Labs Alpine（PCIe/MSI-X、`al_eth_*`），不是 Airoha；与本问题无关。

---

## 7. 证据文件与哈希

目录：`$S/evidence/`（`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gdm_stats_rea_20261211`）

| 文件 | 内容 |
|---|---|
| E01_provenance.txt | NPK/switch.ko/vmlinux/net 的来源与 sha256；NPK 直接提取哈希 |
| E02_switch_master_ioctl_0x89f8.md | master switch_ioctl 0x89f8/0x89f9 伪代码行号摘录（0x107240） |
| E03_switch_port_ioctl_constants.txt | 端口 ioctl 指令级常量枚举（REA instructions，证明无 0x89f8/0x89f9） |
| E04_switch_port_model.md | switch_init_of_port / 每端口 netdev / econet +8 特判 |
| E05_switch_compat_table.txt | switch.ko 22 个 compatible 字符串 + REA 字符串地址 + 无 xref 结果 |
| E06_switch_type_registrars.txt | 5 个注册模块与 9 个 type id 读数；无 id 14 |
| E08_vmlinux_dtb.txt | 内嵌 FDT（MA53m / unittest） |
| E09_official_no_en7581_driver.txt | vmlinux 字符串计数、econet 唯一 xref、模块清单 |
| E10_net_port_discovery.md | net 0x89f0/0x89f1/0x89fa 端口发现与 0x89f8/0x89f9 包装 |
| E11_net_acl_not_mib.md | 0x308x = S17 ACL 的更正证据 |
| E12_backend_state.md | 我方端口模型/ops/GDM netdev 现状 |
| E13_upstream_gdm_mib.md | 上游 airoha_eth GDM MIB 硬件事实与寄存器 |
| REA_vmlinux_search_econet.json.txt / REA_vmlinux_xrefs_econet.json.txt / REA_vmlinux_FUN_00349824.json.txt | 本波 vmlinux REA 原始输出（含 limitations） |

`SHA256SUMS` 见同目录（覆盖本报告与全部 evidence 文件及关键制品）。

---

## 8. 附：官方 switch_type id 普查

| 模块 | 静态实例地址 | id(dec) | id(hex) |
|---|---|---|---|
| ath8327.ko | 0x105e00 | 7 | 0x07 |
| prestera_dx_mac.ko | 0x18ac98 | 16 | 0x10 |
| prestera_dx_mac.ko | 0x18aee8 | 17 | 0x11 |
| prestera_dx_mac.ko | 0x18b6f8 | 24 | 0x18 |
| hk_eth.ko | 0x10dbf8 | 22 | 0x16 |
| marvell_amethyst.ko | 0x105660 | 28 | 0x1c |
| marvell_amethyst.ko | 0x1059c0 | 33 | 0x21 |
| marvell_amethyst.ko | 0x105810 | 35 | 0x23 |
| alder_eth.ko | 0x11a398 | 41 | 0x29 |
| **en7581_fp（我方）** | `en7581_switch_type` | **51** | **0x33** |

官方无 id 14（econet/EN7523）实现；`switch.ko` 的 +8 特判因此在本制品集中没有可绑定的 type 驱动。
