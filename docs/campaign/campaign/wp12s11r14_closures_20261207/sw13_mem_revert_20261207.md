# SW-13 — console `.mem` 回退官方文件 + QEMU 验证

- 文档 ID：`SW13-MEM-REVERT-20261207`
- 日期：2026-12-07（CST，服务器 `ax3lab`）
- 波次：Wave 2-A（实现 + QEMU；**未上板、未动继电器/串口/TFTP/锁、未做 git 操作**）
- 依据：`$S/acceptance_726/small_items_disposition_20261207.md`（sha256 `a8941be5…e09a1`）§4 SW-13 推荐闭包
- 交付根：`$S/sw13_20261207/`，其中
  `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 生产树与官方 rootfs **零修改**；本波只改 initrd 构建输入（`/ros/nova/lib/console/1073741824.mem` 成员）并在 RAM-only QEMU 中验证。

---

## 0. 结论摘要

| 项 | 结果 | 关键证据 |
|---|---|---|
| **S-8 `.mem` 回退** | **完成** | 官方 `77810ccc…` 逐字节替换 initrd 成员；全文件仅 4 段 / 151 字节差异（= Lever B 补丁的精确逆） |
| **initrd 变体** | **PASS** | `initrd-boot52-k147-sw13-revert.cpio` sha256 `8c908c32…875b9`；1179 成员中仅目标成员变化，其余逐字节相同 |
| **40 探针矩阵（回退例）** | **PASS（40/40 不可达）** | 23 × `bad command name` + 17 × `syntax error`（含子路径）；`empty=0`、`table=0`；对照 absent-menu 探针同型 |
| **S1 七菜单回归** | **PASS（0 mismatch）** | 回退例与对照例 7 条命令输出逐字节一致（6 空 + `no such item`） |
| **TAB 补全** | **PASS** | 回退例精确 13 项（官方 S1 可见集），18 个 Music 项全部消失；对照例 31 项（13 S1 + 18 Music） |
| **内核健康** | **PASS** | guest dmesg `Oops` / `BUG:` / `Kernel panic` 计数 0；#147 内核、20 模块在位 |
| **最终判定** | **PASS** | 见 §6 |

一句话：官方 `.mem` 在 QEMU 中把 Lever B 的 20/17/3 验收噪声完全归零（40/40 不可达），S1 七个菜单与内核健康无回归；回退路线可进入后续板级复核波次。

---

## 1. 差距定位与回退对象

- 板级/生产 initrd 内的 console 数据库成员：
  - 修改件（Lever B）：`ros/nova/lib/console/1073741824.mem`，sha256 `5a566ab8d959db12f317ed55a3b80462d2e18b94ac044a50f45b2f7619200b13`，2,162,712 B；
  - 官方原件：`work/rootfs/nova/lib/console/1073741824.mem`，sha256 `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`，同尺寸（只读，mtime 保持 2026-11-19 18:19:20，本波未改动）。
- 两者差异经机器复核为 **4 段 / 151 字节**，全部是 S-8 Lever B 实验补丁：
  - `0x0227c0..0x0227c2`（3 B）+ `0x0227c4`（1 B）：S1 记录 `0x400227b0` 的 `+0x10/+0x14`；
  - `0x1f9000..0x1f9087`（136 B）+ `0x1f9089..0x1f9093`（11 B）：追加的 37×u32 子向量（含零字节切分）。
- 差异集与 Lever B manifest 的 39 条编辑严格互补（37 个 vector 项 + 2 个头部字段）。官方文件 `0x1f9000..0x1f9093` 为全零空闲区，无任何引用。

---

## 2. S-8 编辑记录

### 2.1 结构分析前提（S-8 a）

- `$S/switch/wp12t_console_mem_structure.md`：容器尾格式（`M3` magic、`vtoff=0x200000`、`vtsize=0x10000`）、记录公共前缀、`VA = file_offset + 0x40000000` 加载契约、子向量 `+0x10/+0x14` 语义、同名兄弟取首个匹配、挂载判据（容器位 `flags & 0x8000` + `+0x70` handler 标记）、memtool 无损往返证明与 `0x1f9000` 空闲区证明。
- `$S/switch/wp12w_music_handler_gate_and_mem_mount.md` §2.1/§2.2：Lever B 补丁的逐字节清单与 initrd newc 字节级替换配方。
- `$S/switch/mem_experiment/1073741824.mem.manifest.json` + `leverB_edit_script.json`：原补丁 39 条字段编辑（old/new/reason/evidence），本次回退即其精确逆。

### 2.2 编辑方式（处置文档 §4.4 方案 1：整体替换）

- 直接从官方只读原件复制到构建输入：
  `reverted/1073741824.mem` = 官方文件逐字节副本（未用编辑器重写）。
- 输出 sha256：`77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`（与官方预期一致）。
- 全量字节 diff（改前 5a566ab8 vs 改后 77810ccc）：

| # | 文件偏移 | 长度 | 改前（Lever B） | 改后（官方） |
|---|---|---|---|---|
| 1 | `0x0227c0..0x0227c2` | 3 B | `00 90 1f` | `58 a1 03` |
| 2 | `0x0227c4` | 1 B | `94` | `4c` |
| 3 | `0x1f9000..0x1f9087` | 136 B | 非零子向量（37×u32） | 全零 |
| 4 | `0x1f9089..0x1f9093` | 11 B | 非零子向量（续） | 全零 |

### 2.3 字段级回退记录

| # | 文件偏移 | VA | 记录 / 字段 | 回退前 | 回退后 | 理由 | 证据 |
|---|---|---|---|---|---|---|---|
| 1 | `0x0227c0` | `0x400227b0` | `/interface/ethernet/switch[S1]` `+0x10` 子向量指针 | `0x401f9000` | `0x4003a158` | 删除 Lever B 追加向量，恢复 S1 原 19 项向量 | wp12t §6；manifest `+0x10` |
| 2 | `0x0227c4` | `0x400227b4` | 同上 `+0x14` 子向量字节长度 | `0x00000094`（37×4） | `0x0000004c`（19×4） | 与 #1 成对恢复 | wp12t §6；manifest `+0x14` |
| 3 | `0x1f9000..0x1f9093` | `0x401f9000..` | S1 追加子向量 `vector[0..36]` | 37×u32：`0x40093dd4`(debug) … `0x40023a10`(unicast-fdb) | 148 B 全零（原空闲区） | 移除 18 个 Music 记录及原 19 项的副本 | wp12t §6 空闲区证明（32,588 B 空闲、零引用） |

- 机器可读记录：`$S/sw13_20261207/sw13_mem_diff.json`（含 37 项 vector 的逐项 `patched_u32/official_u32`、4 段 run、源/输出/回滚哈希、`s8_authorization=true` 语义）。
- 生成脚本：`$S/sw13_20261207/sw13_prepare.py`（只读源 + 复制输出，无任何官方文件写入）。

### 2.4 回滚原件（S-8 e）

- 回滚件 1（补丁文件本体）：`$S/switch/mem_experiment/1073741824.mem`，sha256 `5a566ab8d959db12f317ed55a3b80462d2e18b94ac044a50f45b2f7619200b13`（保留，未动）。
- 回滚件 2（生产 boot52 initrd）：`$S/board34_wp12c52/build/initrd-boot52-k147-ovpnfix-r13.cpio`，sha256 `a1e80016912f03b0e9bb8a080f1d5bf80939a91935428e9589b02ecbf61a0921`（保留，未动）。
- 回退方式：重新用 `wp12w_patch_initrd.py` 把补丁件替换回 initrd，或直接使用上述原 initrd/FIT。

---

## 3. initrd 变体构建与成员证明

- 工具：`$S/switch/mem_mount_evidence/tools/wp12w_patch_initrd.py`（newc 解析/重写；只替换目标成员 payload 与其 `filesize` 字段，断言条目数与其余成员 raw 逐字节相同）。
- 基座：生产 boot52 initrd（`initrd-boot52-k147-ovpnfix-r13.cpio`，`a1e80016…`，109,750,764 B，1179 成员）。
- 命令：
  `wp12w_patch_initrd.py <base.cpio> reverted/1073741824.mem initrd-boot52-k147-sw13-revert.cpio ros/nova/lib/console/1073741824.mem`
- 输出：`$S/sw13_20261207/initrd-boot52-k147-sw13-revert.cpio`，109,750,764 B，sha256 `8c908c3208b3190679f30a0d08a3c7dc78403d51c9f599f2a2b265c2575875b9`。
- 独立成员证明（第二实现解析）：1179 成员；唯一变化成员 = `ros/nova/lib/console/1073741824.mem`（2,162,712 B → 2,162,712 B），其 payload sha256 由 `5a566ab8…` 变为 `77810ccc…`；其余成员 header+payload 全部逐字节相同。
- initrd 内无其它 console `.mem` 副本；该成员即 daemons 实际加载的 `/ros` 视图（guest 内已用 dbgsh 复核，见 §5.5）。
- **未触碰生产 FIT**：`xg-md-fwdfast-p0-wp12s11r13-boot52.itb` / `member_ramdisk.bin` 保持原哈希；本波输出仅存在于 QEMU scratch，不进入 FIT。
- FIT 成员复核：`member_kernel.bin` sha256 `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5`、`member_ramdisk.bin` sha256 `a1e80016912f03b0e9bb8a080f1d5bf80939a91935428e9589b02ecbf61a0921`，均与本波输入一致（mtime 保持 2026-12-06）。

---

## 4. QEMU 实验配置

- 内核：#147 生产件 `arch/arm64/boot/Image.gz`，sha256 `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5`（未重建）。
- DTB：`/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb`，sha256 `7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14`。
- 机器：`-M virt -cpu cortex-a53 -m 2048 -smp 2`；用户态 = boot52 initrd 内官方 RouterOS 7.26beta7。
- bootargs：与本项目 QEMU 既有配方逐字一致（`rdinit=/init`、`ros.elf=/nova/bin/loader`、`ros.keepinit=1`、`ros.dbgsh=2222`、`ros.boardname=xg-040g-md` 等），19 个交付模块按序 insmod（`packet_hook, phy_helper, switch, bridge2, air_en8811h, en7581_fp, xt_misc, cls_linear, cls_fw, ebtables, ebtable_filter, ebtable_nat, portinfo, ipip, sit, ip6_tunnel, ip6_gre, sch_htb, imq`）。
- 自有 scratch 目录与端口（避开并行 ovpn 实例 18890/18891/18893/18995/18996 与 AX3 的 2522/8581/8591/2323）：
  - scratch：`/home/free/xg-ros/qemu-xg/sw13-20261207/`（运行期含 `console.sock`、`monitor.sock`、`console.log`、`qemu.pid`；停止后保留 `console.log`）；
  - hostfwd：SSH `19884`、dbgsh `19822`、HTTP `19880`、telnet `19883`、WinBox `19881`；
  - 未 kill/修改任何非本任务 QEMU 进程。
- 两个顺序实例（同一内核/DTB/bootargs/端口，唯一变量 = initrd 内 console `.mem`）：

| 实例 | initrd | initrd sha256 | guest `.mem` sha256（dbgsh 复核） |
|---|---|---|---|
| 回退例 | `initrd-boot52-k147-sw13-revert.cpio` | `8c908c32…875b9` | `77810ccc…f7e2`（官方） |
| 对照例 | 生产 boot52 initrd | `a1e80016…0921` | `5a566ab8…0b13`（Lever B） |

---

## 5. 验证结果

### 5.1 40 探针矩阵（回退例，`reverted_matrix.json`）

探针模板统一为 `/interface ethernet switch <item> print`（与板级 Boot #44 `fix9b_sw13` 逐条一致）。分类口径沿用板级脚本：`bad command name` / `syntax error` / `bad parameter` 等归为 absent，空输出归 empty，其余归 table。

- **合计：absent = 40，empty = 0，table = 0**（机器分类，`reverted_probe_results.json`）。
- 23 项 `bad command name`；17 项 `syntax error`（均为含 `/` 的子路径探针：`acl/policer`、`l3hw-settings/advanced[/monitor]`、`qos/*`、`unicast-fdb/flush`；parser 在首个未知 token 处以 `line 1 column 31/39/41` 报语法错误，属官方基线同型）。
- 对照 absent-menu 探针 `/interface ethernet switch definitelynotamenu print` → `bad command name definitelynotamenu (line 1 column 28)`。
- 逐条结果全文见 `reverted_matrix_raw.txt`（ANSI 清理后）与 `reverted_matrix.json`；分类明细见 `reverted_probe_results.json`。

| 探针 | 分类 | 首行输出 |
|---|---|---|
| acl | bad_command | bad command name acl (line 1 column 28) |
| acl/policer | syntax_error | syntax error (line 1 column 31) |
| dscp-qos-map | bad_command | bad command name dscp-qos-map (line 1 column 28) |
| dscp-to-dscp | bad_command | bad command name dscp-to-dscp (line 1 column 28) |
| egress-vlan-tag | bad_command | bad command name egress-vlan-tag (line 1 column 28) |
| egress-vlan-translation | bad_command | bad command name egress-vlan-translation (line 1 column 28) |
| ingress-port-policer | bad_command | bad command name ingress-port-policer (line 1 column 28) |
| ingress-vlan-translation | bad_command | bad command name ingress-vlan-translation (line 1 column 28) |
| l3hw-settings | bad_command | bad command name l3hw-settings (line 1 column 28) |
| l3hw-settings/advanced | syntax_error | syntax error (line 1 column 41) |
| l3hw-settings/advanced/monitor | syntax_error | syntax error (line 1 column 41) |
| l3hw-settings/monitor | syntax_error | syntax error (line 1 column 41) |
| mac-based-vlan | bad_command | bad command name mac-based-vlan (line 1 column 28) |
| multicast-fdb | bad_command | bad command name multicast-fdb (line 1 column 28) |
| one2one-vlan-switching | bad_command | bad command name one2one-vlan-switching (line 1 column 28) |
| policer-qos-map | bad_command | bad command name policer-qos-map (line 1 column 28) |
| port-leakage | bad_command | bad command name port-leakage (line 1 column 28) |
| protocol-based-vlan | bad_command | bad command name protocol-based-vlan (line 1 column 28) |
| qos | bad_command | bad command name qos (line 1 column 28) |
| qos-group | bad_command | bad command name qos-group (line 1 column 28) |
| qos/map | syntax_error | syntax error (line 1 column 31) |
| qos/map/ip | syntax_error | syntax error (line 1 column 31) |
| qos/map/vlan | syntax_error | syntax error (line 1 column 31) |
| qos/monitor | syntax_error | syntax error (line 1 column 31) |
| qos/port | syntax_error | syntax error (line 1 column 31) |
| qos/port/reset-counters | syntax_error | syntax error (line 1 column 31) |
| qos/priority-flow-control | syntax_error | syntax error (line 1 column 31) |
| qos/profile | syntax_error | syntax error (line 1 column 31) |
| qos/reset-counters | syntax_error | syntax error (line 1 column 31) |
| qos/settings | syntax_error | syntax error (line 1 column 31) |
| qos/tx-manager | syntax_error | syntax error (line 1 column 31) |
| qos/tx-manager/queue | syntax_error | syntax error (line 1 column 31) |
| reserved-fdb | bad_command | bad command name reserved-fdb (line 1 column 28) |
| rule/reset-counters | bad_command | bad command name reset-counters (line 1 column 33) |
| rule/reset-counters-all | bad_command | bad command name reset-counters-all (line 1 column 33) |
| shaper | bad_command | bad command name shaper (line 1 column 28) |
| stats | bad_command | bad command name stats (line 1 column 28) |
| trunk | bad_command | bad command name trunk (line 1 column 28) |
| unicast-fdb | bad_command | bad command name unicast-fdb (line 1 column 28) |
| unicast-fdb/flush | syntax_error | syntax error (line 1 column 39) |

### 5.2 与处置文档官方基线的逐条对照

- 处置文档 §4.3 的三个官方基线点（QEMU `77810ccc` 剖面）全部复现：
  - `egress-vlan-tag print` → `bad command name egress-vlan-tag (line 1 column 28)`；
  - `ingress-vlan-translation print` → `bad command name ingress-vlan-translation (line 1 column 28)`；
  - `port-leakage print` → `bad command name port-leakage (line 1 column 28)`。
- 处置文档 §4.2 的 20 个“accessible”项（18 Music + `acl/policer` + `qos`）在回退例上全部回到不可达；`qos print` 不再前缀命中 `qos-group`（回退例 `bad command name qos`）。
- 17 个 `syntax error` 是官方 parser 对含 `/` 的子路径探针的基线形态（板级 absent 探针同样记录到 `syntax_error` 类；§4.2 “l3hw-settings 族 absent”与 “qos/* absent”即此类）。

### 5.3 S1 七菜单回归（回退例 vs 对照例）

| 命令 | 回退例输出 | 对照例输出 | 判定 |
|---|---|---|---|
| `/interface ethernet switch print` | 空 | 空 | IDENTICAL |
| `/interface ethernet switch host print` | 空 | 空 | IDENTICAL |
| `/interface ethernet switch port print` | 空 | 空 | IDENTICAL |
| `/interface ethernet switch port-isolation print` | 空 | 空 | IDENTICAL |
| `/interface ethernet switch rule print` | 空 | 空 | IDENTICAL |
| `/interface ethernet switch vlan print` | 空 | 空 | IDENTICAL |
| `/interface ethernet switch reset-counters numbers=0` | `no such item` | `no such item` | IDENTICAL |

机器核验：`s1_regression.txt`，7/7 IDENTICAL，mismatches=0，VERDICT PASS。

### 5.4 TAB 补全

- 回退例（专用单命令会话，`TAB:/interface ethernet switch`）：精确 13 项 = `host, port, port-isolation, rule, vlan, edit, export, find, print, reset, reset-counters, set, unset`；18 个 Music 项**全部消失**（机器检查 `completion_reverted_check.txt`，missing=[]，unexpected=[]，VERDICT PASS）。
- 对照例：31 项 = 13 项 S1 + 18 项 Music（实测 31 项 = 30 个精确 token + 1 个换行拆词 `policer-qos-map`（去空白复原），missing=[]；机器检查 `completion_control_check.txt`，VERDICT PASS）。

### 5.5 内核与 guest 身份

| 项 | 回退例 | 对照例 |
|---|---|---|
| guest `/ros/nova/lib/console/1073741824.mem` sha256 | `77810ccc…f7e2` | `5a566ab8…0b13` |
| `/proc/version` | `6.18.60 … #147 SMP Sat Dec 5 23:41:18 CST 2026` | 同左（同一 #147 内核） |
| dmesg `Oops` / `BUG:` / `Kernel panic` 计数 | 0 | 0 |
| `/proc/modules` 行数 | 20 | 20 |

- 采集方式：`ros_dbgsh.py`（guest TCP 2222 → hostfwd 19822）；原始输出：`dbgsh_reverted.txt`、`dbgsh_control.txt`。
- 未出现 panic/Oops/BUG；实例运行期无异常重启。

### 5.6 对照例（Lever B）的确认作用

- 对照例证明：同一内核/DTB/bootargs/端口下，唯一变量确实是 initrd 内 `.mem`；Lever B 剖面在 QEMU 中可稳定复现（`acl print` 空、补全 31 项）。
- 对照例分类：absent=20、empty=20、table=0；20 个 accessible = 18 Music + `acl/policer` + `qos`（`qos` 为 `qos-group` 前缀缩写），与处置文档 §4.2 的 20 项集合逐条一致（机器分类 `control_probe_results.json`）。
- 该对照与板级 Boot #44 的 20/17/3 差异可由“QEMU 无 switch1 实例”解释（处置文档 §4.2 注：“QEMU 无 switch 时为空表”）。

---

## 6. 判定

**PASS**

判定标准（任务书 + 处置文档 §4.5）：
1. 40 探针全部回到官方基线不可达形态（本波：absent 40/40）；
2. S1 七菜单回归 0 mismatch（本波：0）；
3. 0 Oops/BUG/panic（本波：0）；
4. 官方 rootfs 零修改、生产 FIT 未触碰、无板级操作（本波：满足）。

Lever B 保留方案（处置文档 §4.4 替代方案）未被采用；本次以官方 parity 为准，回退已通过 QEMU 门。

---

## 7. 后续板级复核步骤（下一波，RAM-only）

前提：本回退随新的生产 FIT（新 boot 号；旧 Boot #52 FIT 保留作 A/B 回退）上板。检查项：

1. **`.mem` 身份**：guest 内 `sha256sum /ros/nova/lib/console/1073741824.mem` → 必须精确等于 `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`。
2. **TAB 补全**：`/interface ethernet switch` + Tab → 只应出现 13 项（`host, port, port-isolation, rule, vlan, edit, export, find, print, reset, reset-counters, set, unset`）；18 个 Music 项（`acl, dscp-qos-map, …, unicast-fdb`）不得出现。
3. **40 探针矩阵**：按 §5.1 的同一模板逐条执行 `/interface ethernet switch <item> print`；预期全部 absent（`bad command name` 或官方同型 `syntax error`），`empty=0`、`table=0`。特别核对：`egress-vlan-tag`/`ingress-vlan-translation`/`port-leakage` 在真实 switch1 存在的板级也必须是 `bad command name`（官方 `.mem` 根本不挂载这些记录）。
4. **S1 七菜单**：
   - `switch print`、`host print`、`port print`、`port-isolation print`、`rule print`、`vlan print` → 空输出（与回退前逐字节一致）；
   - `reset-counters numbers=0` → `no such item (/interface/ethernet/switch/reset-counters; line 1)`（同回退前）。
5. **内核健康**：`dmesg` 中 `Oops` / `BUG:` / `Kernel panic` 计数 0；串口无异常重启。
6. **数据面抽检**：C5/C6 等既有 switch 后端验收项（如 VLAN/端口隔离/规则的基本 set/print）抽检不得回归——本次只删 console 数据记录，预期不影响后端；若出现回归，按 S-10 先 REA 后设计。
7. **台账**：追加 `WP12S11-SW-13` 行，status `PASS`，note：
   `official .mem 77810ccc restored from Lever B 5a566ab8; board/QEMU 40/40 bad command name (absent 40/0/0); S1 7 menus unchanged; Lever B removed because no Music switch backend (beyond-parity)`。
8. **回退演练**：确认旧 Boot #52 FIT 可回退（A/B 槽），且回退后 `5a566ab8` 身份与 31 项补全可复现。

---

## 8. 产物清单与哈希

| 文件（绝对路径） | sha256 |
|---|---|
| `$S/sw13_20261207/reverted/1073741824.mem` | `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` |
| `$S/sw13_20261207/initrd-boot52-k147-sw13-revert.cpio` | `8c908c3208b3190679f30a0d08a3c7dc78403d51c9f599f2a2b265c2575875b9` |
| `$S/sw13_20261207/sw13_mem_diff.json` | `589d18010e0de6855e4a2cec475a647bc9adf632085efb91ef843bcf4c93d3da` |
| `$S/sw13_20261207/sw13_prepare.py` | `afddf47eeb5cdce17021310bde1e6214bff52453c8f1ee31a69b8620db055eba` |
| `$S/sw13_20261207/sw13_run.sh` | `cd3ef6ecfade7efde32d2ae1f04c20f3ba0c513d8d307401401d3aea033dd6db` |
| `$S/sw13_20261207/sw13_cli.py` | `b353fe38fe09d8f502851d41713374081ac87e0d16509057a2b388aba4fd6150` |
| `$S/sw13_20261207/sw13_classify.py` | `6d9260a4a52220158bf53af1969a119030007055a08943a86711ed3cb6a0ee70` |
| `$S/sw13_20261207/sw13_probe_matrix.py` | `6170b20f5522ddf6cf579072887e404e6106917694c82db16b7c36d152435b08` |
| `$S/sw13_20261207/sw13_completion_check.py` | `748fcb7261d4292a1b97b94759a2660b5654bcb4cfbb64409e3a384c77a8ef82` |
| `$S/sw13_20261207/reverted_matrix.json` | `46365de3e3f4a1068458dc306c9d183b00e906dab78200e8f215a682d8215ea8` |
| `$S/sw13_20261207/reverted_matrix_raw.txt` | `8274f05b9fdb0597476e02fec7332058fa1214ad03c65980dfae7bf77db8e39e` |
| `$S/sw13_20261207/reverted_probe_results.json` | `4055950878ac8ff94bcb920677d0008ac642ec252b891843c6a4fc195c32bd59` |
| `$S/sw13_20261207/completion_reverted_raw.txt` | `6032c32fe58ba48f4aac54e7d3538594cbc4c66b40e591f5a27277d3b5157330` |
| `$S/sw13_20261207/completion_reverted_check.txt` | `2ef4e2564d47bc7e2c6aabbb1c4d5495ba1b36675a703ff9262a3aadd38322f3` |
| `$S/sw13_20261207/dbgsh_reverted.txt` | `8e362c5c2a7ee50916aef596ebcbe0b11c830baee765c9105db973532691d305` |
| `$S/sw13_20261207/control_matrix.json` | `017acb65938581b4999074e65658c0730eaf4a47a8d72e41baa24f7ab5b3efa9` |
| `$S/sw13_20261207/control_matrix_raw.txt` | `07584dd943bf00ece58c764dcaf7dc8cbabcae14b83ecd8df794f426c9bd7e6e` |
| `$S/sw13_20261207/control_probe_results.json` | `f7764961b2ab91265742fc7c1743ef32d36a1eb45b5ec0ad5975a3832c430efb` |
| `$S/sw13_20261207/completion_control_raw.txt` | `470ff07afb974152c6f124515ab01f56a4caa07e1326b179225a22dcc7ad7a9c` |
| `$S/sw13_20261207/completion_control_check.txt` | `66260efddb2ba9880b03fef97d839210504d386bf40dc4450ddba803a86524dc` |
| `$S/sw13_20261207/dbgsh_control.txt` | `744bba3da46e67b468c244a1b7a9e6086de5558fb6c6c2faa6c44ba8691029f3` |
| `$S/sw13_20261207/s1_regression.txt` | `2bfcb2c02e2149a35b6d519e6a0145b59a0044d35b88b5141584ee2f627e5ef2` |
| `$S/sw13_20261207/SHA256SUMS.sw13` | `db466d8f6955a9d73430b1af90582671f6e440a0a2e6288b82443c8ef494a26e` |

`SHA256SUMS.sw13` 以机器可读形式登记 scratch 目录全部 29 个文件（不含本报告与自身）；上表为主要交付件与全部运行证据索引。

| `$S/sw13_20261207/completion_reverted.json` | `1718d43318f3d2ccfb44eafc0f2ef94e84a12f1b50e98bc8bc2baf97bda262d8` |
| `$S/sw13_20261207/completion_control.json` | `ff16281a6563ab6cb05e3e4aa9bb42491843c82432f97dbb84d6e961ebb4a14e` |
| `$S/sw13_20261207/sanity.json` / `sanity_raw.txt` | `76b0e82f…` / `dddfc1ec…` |
| `$S/sw13_20261207/control_sanity.json` / `control_sanity_raw.txt` | `7c9cf4fd…` / `b109b8e6…` |
| `$S/sw13_20261207/serial_control.log` | `72b04880e876c206a7811dfac2bae5a79ef0c5dba2d5ba20d3eb98ed2415ce9d` |
- QEMU scratch（非交付件，运行态）：`/home/free/xg-ros/qemu-xg/sw13-20261207/console.log`（最后为对照例串口日志）、`console.sock`、`monitor.sock`。
- 未改动：官方 rootfs 全部文件；生产 boot52 FIT/initrd；任何模块源码；任何 git 仓库（本波无 git 操作）。

---

## 9. 合规与自检

- 全程服务器侧 QEMU/RAM-only；**未上板**、未动继电器/串口/TFTP/板锁；未 kill/修改非本任务 QEMU 进程；未使用生产 FIT 构建流程。
- 官方 rootfs 零修改：`find work/rootfs -newermt '2026-12-07 09:00'` 无输出；`.mem` mtime/sha 保持 2026-11-19/`77810ccc…`。
- 未改任何冻结模块源码；未做 git 操作；无凭据落盘（guest 登录仅沿用本地既有测试口令，未写入任何交付文件）。
- S-8 五要素：(a) 结构分析 `wp12t`；(b) 无损工具与字节级成员证明；(c) 逐字段记录 `sw13_mem_diff.json`；(d) 本次任务授权 + 官方原件只读；(e) 回滚原件 `5a566ab8` 与 boot52 initrd 保留。
- 所有 CLI 结果由 pty 会话哨兵归属采集，原始转写与分类 JSON 均留存；未使用推测值。

---

## 10. 待证 / 限制

1. **板级**：本波仅 QEMU；板级 40 探针与 S1 回归待下一波（RAM-only）按 §7 执行。
2. **17 个 `syntax error` 与板级逐字节一致性**：预期一致（parser 同型），但板级仍需留档；若板级出现不同列号/文本，按 S-10 先 REA。
3. **QEMU 与板级差异**：QEMU 无 switch1 实例，Lever B 对照在 QEMU 为空表（20/0/0），板级 Boot #44 的 3 个 table 来自真实 switch 状态注入；不影响回退例 40/40 absent 的判定。
4. 回退例串口 `console.log` 在顺序启动对照例时被 QEMU 启动脚本重建覆盖；回退例的内核健康由 guest dmesg（dbgsh）留档证明。若需串口原文，可在板级复核波次一并抓取。

（完）
