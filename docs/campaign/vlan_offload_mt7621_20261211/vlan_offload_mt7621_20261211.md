# 桥 VLAN 硬件卸载：MT7621 同族官方参考实现与 EN7581 后端落地（XG040G-VLANOFFLOAD-MT7621）

- 文档 ID：`XG040G-VLANOFFLOAD-MT7621`
- 日期：2026-12-11
- 角色：实现子代理（官方 mmips REA 取证 + en7581_fp 后端改造 + QEMU 逻辑 harness；未上板、未提交）
- 规则：S-14（同芯片族官方参考 = RB750Gr3/MT7621A，不再用 Marvell Peridot 做差距判定）、R-07（先 REA，objdump/readelf 仅作事后交叉核对）、S-2（中文交付）、S-13（负结果/方法/未覆盖如实）、S-1（冻结核改动须豁免；本波 **0 项**）
- 上游基线：`work_backend_slots_vlan_20261211/backend_slots_vlan_20261211.md`（Peridot 参考、Part B official-parity negative；本报告按 S-14 对其 Part B 结论作受控推翻/修正）
- 交接目标：Boot #84（PLANNED-BOOT84-PENDING）

---

## 0. 结论摘要

1. **官方同族参考件已取得并入库**：MikroTik 官方 `routeros-7.26beta7-mmips.npk`（URL + sha256 `1a78fdb4…`，与项目 arm64 基线同版本）。解包得 `mediatek_switch.ko`（sha256 `63fa1ef1…`）、mmips `switch.ko`（`fde800e4…`）、mmips `bridge2.ko`（`45a1eafb…`）与用户态 `nova/bin/bridge2`（`c9c09661…`）。
2. **MT7621 后端类型 id**：`mediatek_switch.ko` 注册两个 `switch_type`：**id 51（0x33）** 与 **id 14（0x0e，EN7523 专用；init_module 在 `econet,en7523` 上对 id14 结构体 8 个槽位打补丁）**。两者 VLAN 槽位表相同；RB750Gr3/MT7621 使用 **id 51**（通用 MediaTek 家族）。槽位表 47 项逐项恢复：`+0x5c set_bridge`、`+0x6c port_add_vlan`、`+0x70 port_del_vlan`、`+0x78 flush_vlan`、`+0x7c mdb_set=NULL`、`+0x94 fdb_set=mediatek_fdb_set`、`+0x98 fdb_get=NULL`、`+0xe0/+0xe4`（对应 arm64 ABI 的 `+0x1a0/+0x1a8`）**均为 NULL**。mmips 结构体大小 0xe8（arm64 为 0x200，含内联 phy_ops_store），字节偏移不同、**槽位序号一致**。
3. **VLAN 完整官方链路（MT7621）**：`nova/bin/bridge2` 用户态直接下发私有 ioctl **0x89fe**：
   - **sub 2**（`FUN_004199b4`，word bit18 = `bridge+0x68` = vlan-filtering）→ 冻结核 `switch_ioctl_89fe` case 2 → `type->set_bridge` → `mtk_set_bridge`（REA 0x11858）：bit18 时把每个桥端口 PCR.PORT_VLAN 置 **CHECK 模式(2)**、PVC.EG_TAG 置 0（由 VTU VAWD2 决定出向 tag）、写 **VID 0xfff VTU enable 条目**（VAWD1=`(fid base|port mask)<<16|0x50000001`，VAWD2=0，VTCR=0x80001fff），并写 ACL 条目 0..2/BPC 等辅助规则。
   - **sub 4/5**（`FUN_004195fc`，参数 `flags<<24 | vid_end<<12 | vid_start`，`port=NULL`）→ case 4/5 → `type->port_add_vlan/port_del_vlan` → `mtk_port_add_vlan`（0x13714）/`mtk_port_del_vlan`（0x139b8）：VTU 成员掩码 + VAWD2 每端口 2-bit 出向 tag（0=untagged，2=tagged）；flag bit1=PVID 时写 **PPBV1（PVID）**；删除仅清成员/失效条目，**不动 PVID**。
   - **sub 7**（MSTI/VID 范围）→ `type->flush_vlan` → `mtk_flush_vlan`（0x10a7c）：重写 VAWD1 的 **FID[3:1]=MSTI** 并以 VTCR FUNC=1 提交（= MT753x 的 MSTI 绑定语义；MT7531 无 Marvell 式 SID 字段，FID 即 STP 数据库）。
   - **STP**：`mtk_set_stp`（0x10b40）在 SSP `0x2000+port*0x100` 写 `FID_PST(mst, state)`，MSTI>7 报错返回。
4. **obj_add 守卫判定**：mmips 官方核 `switch_port_obj_add`（REA 0x12bd4）为 `if ((*(u32*)(obj+4) - 2) > 1) return -EOPNOTSUPP;`，即只接受 **obj id {2,3}（PORT/HOST MDB）**，**PORT_VLAN(1) 与 arm64 官方核同样被拒绝**；桥侧回退软件 8021Q。**冻结核无需 S-1 修订**。
5. **S3 dead-slot 裁定状态**：NETLINK-31 的 `switch_netlink_rx`（REA 0x14d24）按 nlmsg_type 高字节分派：4→`type+0xe4`（端口荷载），5/6 核内处理，其余（含 VLAN 的 **type 0x202**）→`type+0xe0`（mac 荷载）。官方 MTK 后端 `+0xe0/+0xe4` **均为 NULL**（`.rel.data` 在该两字偏移无重定位、字节为 0）。因此：核心**会调度**这两个槽（不是“从未被调度”的死槽），但**没有任何同族官方后端填入**；MT7621 上 NETLINK-31 VLAN 为静默 no-op。S3 裁定应修正为“已调度但官方后端 NULL”，我方保持 NULL（parity）。
6. **bits19-22 判定**：MT7621 官方 `mtk_set_bridge` 只消费 **bit18（vlan-filtering）** 与 **bit21（L2 policy/ACL 条目 3..5）**；bit17/19/20/22 在官方核心里存在但**后端不消费**。旧槽位波将 Peridot 的“bit19=IGMP snoop、bit20..22=policy”映射套到本芯片属**错族映射**。芯片层面 MT7531/M T7530 族**确有 IGMP/MLD snooping 寄存器**（ISC 0x18、IMC 0x1C、每端口 PIC=0x2008+p*0x100；MT7531 RM 行 1486/1557/5000 等），故旧“无等价寄存器”限制记录**须更正为“寄存器存在、官方 MTK 后端未使用”**，列为后续 S-14 候选面（本波不实现）。
7. **实现与验证**：`en7581_fp` 后端按 MT7621 语义重写 `set_bridge`/`port_add_vlan`/`port_del_vlan`/`flush_vlan`/`set_stp`，新增纯逻辑 helper 并由 41 项 harness 在 native x86_64 与 qemu-aarch64 上 **全 PASS（日志逐字相同）**；对内核 #151 构建零告警，`Module.symvers` 构建前后 0 差异；新 `en7581_fp.ko` sha256 **`e5256515…`**（1,649,304 B，vermagic `6.18.60 SMP mod_unload aarch64`）。冻结 `switch.ko` 源码/二进制未改，**S-1 豁免 0 项**。上板门 PLANNED-BOOT84-PENDING。

---

## 1. 官方产物与 REA 方法

| 项 | 值 |
|---|---|
| 参考设备 | RB750Gr3（MediaTek MT7621A，mmips；同芯片族 = MT753x GSW） |
| NPK | `https://download.mikrotik.com/routeros/7.26beta7/routeros-7.26beta7-mmips.npk` |
| NPK sha256 | `1a78fdb421cdf21e9d441a3d9f3c14e70384c1ef153eb53dde7ab57d1f5919a1`（10,849,879 B） |
| 落盘 | `/home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/in/`（新空目录） |
| 解包 | `unsquashfs -q -o 4096 -d rootfs …`（squashfs magic 位于 0x1000，与 arm64 包同构） |
| `mediatek_switch.ko` | sha256 `63fa1ef19b05284cd047873ee122475e85e2da3e41a2d209f6ba65918817a597`，38,648 B |
| mmips `switch.ko` | sha256 `fde800e4d72e7213adb0537ed720df3875bf2f29667925004f9b5c0d07ffc88d`，64,376 B |
| mmips `bridge2.ko` | sha256 `45a1eafb2adcde93a5db14ef445f4595ab63ad79c204dc62402a04610c6be082` |
| mmips `nova/bin/bridge2` | sha256 `c9c0966164aa51db6083bd4d297fc785e9cb0c60d319ebb08a3d58d11475b38c`，324,232 B |
| REA 工具 | 服务器侧 REA 6.10.1 + Ghidra 12.2；MIPS `elf32-rel-o32-arch32r2-standard` lane |

方法说明：

- 全部代码语义来自 **REA 伪代码/证据**（`rea decompile-all` + `REA_GHIDRA_SEED_FILE` 函数种子）；objdump 仅在两处参数集（0x89fe sub4/5 的第 4 参数、set_bridge 的 ACL 调用参数）作**事后交叉核对**，见 §2.6。
- 证据 id、目录与地址约定见 `evidence/EVIDENCE_INDEX.md`；槽位表见 `evidence/01_mediatek_switch_type_slot_map.tsv`。

---

## 2. Phase 1：MT7621 官方模型（逐项）

### 2.1 类型 id 与 47 槽覆盖

`mediatek_switch.ko::init_module`（REA 0x16000）注册 `&DAT_000152d8`（id **14**）与 `&DAT_000151f0`（id **51**）；`of_machine_is_compatible("econet,en7523")` 为真时对 id14 结构体的 `+0x9c/+0xa4/+0xa8/+0xc4/+0xc8/+0xcc/+0x138/+0x13c` 打 8 个函数指针补丁。id51/id14 的 VLAN 相关槽位值逐字节相同（`evidence/01_…tsv`）：

| 槽（mmips 偏移 / arm64 偏移） | id51 值 | id14 值 | 语义（官方函数） |
|---|---|---|---|
| +0x3c / +0x58 set_isolation | NULL | NULL | — |
| +0x44 / +0x68 set_mac_address | NULL | NULL | — |
| +0x58 / +0x90 set_stp | 0x10b40 | 0x10b40 | 每端口 SSP，按 MSTI(FID) 写 STP 状态 |
| +0x5c / +0x98 **set_bridge** | 0x11858 | 0x11858 | 桥字 bit18/bit21 |
| +0x6c / +0xb8 **port_add_vlan** | 0x13714 | 0x13714 | VTU 成员/egress + PVID |
| +0x70 / +0xc0 **port_del_vlan** | 0x139b8 | 0x139b8 | 清成员/失效，PVID 不动 |
| +0x74 / +0xc8 port_set_vlan_opts | 0x113d8 | 0x113d8 | PVC/ PCR 模式微调 |
| +0x78 / +0xd0 **flush_vlan** | 0x10a7c | 0x10a7c | VAWD1 FID=MSTI + VTCR 写 |
| +0x7c / +0xd8 mdb_set | NULL | NULL | switchdev MDB 不卸载 |
| +0x94 / +0x108 fdb_set | 0x105d0 mediatek_fdb_set | 0x105d0 | ATU 写 |
| +0x98 / +0x110 fdb_get | NULL | NULL | 0x89fe sub11 查询无后端 |
| +0xe0 / +0x1a0 reserved_1a0 | **NULL** | **NULL** | NETLINK-31 通用处理器 |
| +0xe4 / +0x1a8 reserved_1a8 | **NULL** | **NULL** | NETLINK-31 端口处理器 |

> 关键交叉证据：`.rel.data` 中 `0x94 → mediatek_fdb_set`（符号级重定位）证明 `+0x94=fdb_set` 的槽位锚点，进而确认 mmips 槽表基址为 `+0x2c`、arm64 为 `+0x38`（同序号、不同字节偏移）。`0x152d0/0x153b8…` 的所谓“非零指针”实为**下一对象 `phy_ops_store`（0x153c0，default_ops=phy_default_ops）**，不是 NETLINK 槽；`+0xe0/+0xe4` 在 `.rel.data` 无重定位且字节为 0。

### 2.2 VLAN 完整官方流（`vlan-filtering=yes` + pvid）

```
/interface bridge set vlan-filtering=yes
  nova/bin/bridge2 (mmips) FUN_004199b4
     word = (bridge+0x28!=0)<<1 | 1 | (bridge+0x68=vlan-filtering)<<2
            | (bridge+0x32)<<3 | (bridge+0x84)<<4 | 其它位
     ioctl(switch0, 0x89fe, {sub=2, &word})
  switch.ko switch_ioctl_89fe case 2  (REA 0x1894c)
     mac->bridge_id = word; type->set_bridge(+0x5c mmips/+0x98 arm64)
  mediatek mtk_set_bridge (0x11858)
     bit18: PCR(port).PORT_VLAN = 2 (CHECK)
            PVC(port).EG_TAG = 0 (disabled; VAWD2 决定 egress tag)
            VAWD1 = (fidbase | cpu/port mask)<<16 | 0x50000001, VAWD2=0,
            VTCR = 0x80001fff (FUNC=1 write, VID 0xfff)
            ACL 0..2 + BPC/RGAC（BPDU/PAE 类辅助规则）
     bit21: ACL 3..5 写入（VAWD1=(0xffff<<16)|0x180/0xc200/0x21，
            VAWD2=(fidbase<<8)|(0..2<<1)|0x80000；ACL mask/rule FUNC 9/0xB）
            否则 ACL 3..5 失效

/interface bridge vlan add vid=100 tagged=... / pvid=...
  nova/bin/bridge2 FUN_004195fc
     ioctl(switch0, 0x89fe, {sub=4 或 5,
            arg = flags<<24 | vid_end<<12 | vid_start})
  switch.ko case 4/5 → type->port_add_vlan/del_vlan(port=NULL, vid, flags)
  mtk_port_add_vlan (0x13714)
     VTU 读; 成员掩码 |=（master 用 mac->port_mask；具体端口用 BIT(id)）
     VAWD1 = (旧 & 0xff00ffff) | PORT_MEM<<16 | 0x50000001 （保留 FID/S_TAG）
     VAWD2: 每端口 2-bit egress（0 untagged / 2 tagged；master 清 bit2 即全 tagged）
     flags bit1 → PPBV1(port)=vid（PVID）
  mtk_port_del_vlan (0x139b8)
     成员掩码 &= ~mask；VAWD2 清对应 2-bit；空则 VAWD1/VAWD2=0；PVID 不动

MSTI/VID 范围（0x89fe sub7）→ type->flush_vlan
  mtk_flush_vlan (0x10a7c): 读 VAWD1; FID[3:1]=MSTI; VTCR=vid|0x80001000
```

用户态生产者证据（mmips `nova/bin/bridge2`，REA）：`FUN_004199b4`（0x4199b4，set_bridge word，bit18 取 `bridge+0x68`，与字符串 “vlan-filtering is disabled” 分支同源 0x432fe0）；`FUN_004196cc`（0x4196cc，word=0 的清桥调用）；`FUN_004195fc`（0x4195fc，sub `5 - add_flag` 的 VLAN 范围 add/del）；`FUN_00419688`（0x419688，sub 3）；ops vtable 位于 0x44a5d8/0x44a5dc/0x44a634/0x44a664。项目既有审计 `wp12at_bridge_vlan_offload_audit.md` §7c 还记录了 **Boot #12 kprobe**：官方 `bridge2` 经 `switch_port_ioctl → … → sock_ioctl` 实际调用 `en7581_gsw_port_add_vlan/del_vlan/set_vlan_opts`，与本波 mmips 生产者证据一致。

### 2.3 两处“非 ioctl”路径的官方行为

- **switchdev PORT_VLAN**：官方 mmips 核 `switch_port_obj_add`（0x12bd4）`(obj->id - 2) > 1 → 0xffffff86`，只收 {2,3}；`PORT_VLAN(1)` 被拒，桥回退软件。与 arm64 官方核逐位一致。
- **NETLINK-31 VLAN（type 0x202）**：`switch_netlink_rx`（0x14d24）高字节 2 落入 else 分支 → `type+0xe0`；MTK 后端该槽 NULL → 静默不编程。`+0xe4`（高字节 4 的端口消息）亦 NULL。

### 2.4 obj_add 守卫判定（Phase 1 第 3 问）

**官方 mmips 与官方 arm64 守卫完全相同**：只接受 obj id 2/3；`PORT_VLAN(1)` 被 `-EOPNOTSUPP` 式错误码拒绝（mmips 返回 `0xffffff86`，arm64 为 `0xffffffa1`，均为拒绝语义）。因此：

- **冻结 `switch.ko` 不需要任何 S-1 修订**；官方没有“家族参数化”的 PORT_VLAN 接受路径。
- 桥 VLAN 的官方硬件路径**不是** switchdev，而是用户态 bridge2 → 私有 ioctl 0x89fe；该分派在冻结核中已存在（`switch_port.c:2103-2175`：case 2/4/5/7/9/11）。

### 2.5 set_bridge 位语义与 bits19-22（Phase 1 第 4 问）

- 用户态构造（FUN_004199b4）：bit16 恒置 1；bit17←`+0x28`；bit18←`+0x68`（vlan-filtering）；bit19←`+0x32`；bit20←`+0x84`；bit21..23 由 `+0xfa/+0xfb/+0x134` 派生。
- 官方 MTK 后端只消费 **bit18** 与 **bit21**；bit17/19/20/22 未被读取。冻结核心另用 **bit16**（master 事件门）与 **bit23**（bond 门）。
- Peridot 的 bit19=IGMP/MLD snoop、bit20..22=L2 policy 是**另一族 ABI**，不能套用到 MT753x。
- **MT7531 RM 证实的芯片能力**：IGMP/MLD snooping 控制寄存器存在（ISC 0x18、IMC 0x1C；每端口 PIC=0x2008+p*0x100）。但官方 MTK 后端**没有**在 set_bridge 里写这些寄存器。→ 旧限制记录“无 IGMP-snoop 使能位/无等价寄存器”**更正为**“寄存器存在，官方同族后端未使用；列为 S-14 后续候选能力，本波不实现”。
- bit21 的 ACL 0..2/3..5 是 L2 policy（BPDU/PAE/规则表），不是 VLAN 成员；本波记录为候选，未实现（见 §6）。

### 2.6 方法边界与交叉核对

- REA 覆盖：mediatek_switch.ko 112 函数 + 种子补充 33 函数；mmips switch.ko 249 函数 + 种子补充 23 函数；mmips bridge2.ko 764 函数；mmips `nova/bin/bridge2` 全量反编译。重点函数均逐条阅读伪代码。
- objdump 交叉核对（R-07 允许的事后核对）：
  1. `switch_ioctl_89fe` case 4/5 的第 4 参数：反编译丢参；objdump 显示 `a3 = arg>>24`（flags），确认 `port_add_vlan(mac, NULL, vid, flags)`。
  2. `mtk_set_bridge` 的 ACL/VAWD1 调用：objdump 确认 `VAWD1=(fidbase|0x74)<<16|0x50000001`、VTCR=0x80001fff、ACL 条目 3/4/5 的字面量。
- 未覆盖：用户态 bridge2 的 VLAN 对象字段语义只追到 `+0x68`=vlan-filtering 与 flags 字节，未逐字段命名全部位；NETLINK-31 TLV 未逐字段解析（不影响 NULL 槽结论）。

### 2.7 CLI “H” 标志与官方文档口径（Phase 1 第 5 问）

- 桥端口的 H 标志是 `nova/bin/bridge2` 的端口硬件卸载状态；它与交换机类型/端口能力绑定。官方文档（项目既有审计 `wp12at…` §7c 转述）称 MT7621/MT7531/EN7523 自 v7.1 起支持桥 HW vlan-filtering；**文档未点名 EN7581**。
- 本波未在项目语料中找到该 MikroTik 文档的一手文件（按任务提示的路径检索无果）；因此 H 标志与文档口径以“项目既有审计转述 + Boot #84 实测”为准，S-13 记录该来源等级。

---

## 3. Phase 2：映射到 EN7581

1. **寄存器同构**：EN7581 GSW 沿用 MT753x 寄存器偏移：VTCR 0x90 / VAWD1 0x94 / VAWD2 0x98；PCR 0x2004+p*0x100；PIC 0x2008+p*0x100；PVC 0x2010+p*0x100；PPBV1 0x2014+p*0x100；SSP 0x2000+p*0x100。MMIO 窗口 0x8000，7 端口，CPU 端口 6，用户端口 {2,3,4}（`en7581_gsw_regs.h`）。
2. **FID 适配**：官方 MTK 默认桥接 FID=0（`mediatek_fdb_set` ATA2 不置 FID，VLAN VAWD1 低字 0x50000001），我们既有驱动以 **FID=1** 作为桥接过滤库（ATU/VTU/SSP 一致使用）。为不破坏已工作的数据面，本波保持 FID=1 平台不变量，并定义 **MSTI0→FID1、MSTI1..7→数字 FID** 的映射（`en7581_fid_from_msti()`），`flush_vlan()` 与 `set_stp()` 共用，保持 VID 绑定与 STP 状态一致。该项在报告中登记为受控平台适配（非冻结核改动）。
3. **端口掩码**：官方 master 形态用 `mac->port_mask`；我方等价为 `USER_PMAP|BIT(CPU_PORT)`（bits 2,3,4,6）。单端口形态用 `BIT(port->id)`。CPU 成员保留，保证 tagged 桥流量可达 CPU。
4. **flags**：`0x89fe sub4` 的 `arg>>24` 直接映射：bit1=PVID、bit2=UNTAGGED（`en7581_vlan_flag_pvid/untagged()`），与官方 MTK 后端解释一致。

---

## 4. Phase 3：实现

### 4.1 变更文件与行号（权威树 `git/opros_dev/modules/en7581_fp`）

| 文件 | 变更 |
|---|---|
| `en7581_slots_logic.h` | MT753x 桥字解码（bit16/18/21/23，17/19/20/22 诊断位）；`en7581_msti_from_bond()`/`en7581_fid_from_msti()`；`en7581_vlan_flag_pvid/untagged()`；`en7581_port_vlan_mode()`（CHECK=2/MATRIX=0）；`en7581_pvc_vlan_aware()/unaware()`；`en7581_vtu_member_vawd1()`（MTK 成员合成）；`en7581_vtu_vawd1_set_fid()`（MSTI→FID） |
| `en7581_gsw.c` | `en7581_gsw_set_stp()`（1568 行，改按 MSTI/FID 写 SSP，MSTI>7 报错）；`en7581_gsw_port_add_vlan()`（1744 行，MTK 成员/egress/PVID，master 形态；按 vlan_filtering 门控 VTU，PVID 在门外）；`en7581_gsw_port_del_vlan()`（1846 行，MTK 清成员/失效、PVID 不动）；`en7581_gsw_set_bridge()`（2006 行，bit18→PCR CHECK/PVC/VTU enable，桥字 0→standalone unaware 复位；bit21 仅记录）；`en7581_gsw_flush_vlan()`（2088 行，VAWD1 FID=MSTI + VTCR 写）；删除已死的 `gsw_vlan_update()` |
| `en7581_gsw_regs.h` | 新增 `EN7581_GSW_PORT_CHECK_MODE = PORT_VLAN(2)` |
| `en7581_fp.h` | `igmp_snoop` → `vlan_filtering`（bridge bit18）及注释 |
| `en7581_switch_ops.c` | 槽位注释改为 S-14/MT7621 口径；NULL 槽说明更新（MTK 同族后端亦 NULL） |

补丁：`patches/01_en7581_fp_mt7621_vlan.patch`（777 行，`patch -p1` 正向/反向均已字节级验证）。行号见交付时的 `grep -n` 记录。

### 4.2 关键语义（与官方逐条对应）

- **set_bridge**：`bit18` → 所有用户端口 `PCR.PORT_VLAN=CHECK(2)`、`PVC=(USER, EG_TAG=0（disabled）, ACC_ALL)`；写 VID 0xfff VTU enable 条目（`VAWD1=IVL|VTAG|PORT_MEM(CPU)|FID1|VALID`，`VAWD2=0`，`VTCR=0x80001fff`）。`bit18` 拉低且 `bit16=0`（桥字 0）→ 端口回 standalone unaware（PVID=0/frame_types/ACC_ALL/PCR matrix/PVC transparent+consistent）；`bit16=1 且 bit18=0` → 官方矩阵模式 + PVC consistent。`bit21` 仅记录（ACL 候选）。
- **port_add_vlan**：master `port=NULL` 掩码 = `USER_PMAP|BIT(6)`；VTU 读改写，保留 FID/S_TAG，`PORT_MEM|=mask`，强制 `0x50000001`；VAWD2 每端口 egress（0/2）；`flags bit1` 时逐端口写 PPBV1；`vlan_filtering` 未开时**只写 PVID**（官方能力位门控）。
- **port_del_vlan**：清成员/egress；空则 VAWD1/VAWD2=0；PVID 不动；VID0 永久 catch-all 不失效。
- **flush_vlan**：读 VAWD1，`FID[3:1]=en7581_fid_from_msti(bond)`，VTCR 写提交；无效条目不写（官方无条件写；等价安全化）。
- **set_stp**：`FID_PST(fid,state)`，mst≤7；MSTI0→FID1（平台适配）。

### 4.3 受控偏差（S-13 明示，均可一行回退）

1. **master 形态的 UNTAGGED 位**：官方 `mtk_port_add_vlan` 在 `port==NULL` 时执行 `flags &= ~4`（全 tagged egress）；我方**保留 bit2 语义**（access VLAN 需要 untagged 出向），CPU 端口仍按同值处理。理由：MT7531 RM §2.5.3/§2.5.4 要求 CHECK 模式 VTU 命中后由 VAWD2 决定 egress tag，access 端口若强制 tagged 将与 RouterOS 访问口语义冲突；Boot #5 观测到的 VID1 UNTAGGED add 也说明用户态会传该位。**Boot #84 用 access/trunk 双场景验证；若官方行为确认为全 tagged，可改回 `flags & ~4` 一行。**
2. **FID 1 vs 官方 FID 0**：平台已工作的过滤库编号；MSTI 映射保持一致性（§3.2）。
3. **VID 0 catch-all**：保留既有 init 条目；官方无显式同构写法，但语义等价（默认成员表）。
4. **ACL 0..2/3..5 未实现**：bit21 与 bit18 的 ACL 辅助规则属 L2 policy，非 VLAN 成员；本波不写入 ACL 表，记录为后续候选（官方调用参数与字面量已取证，见 `evidence/mtk_0x11750.c`、`mtk_0x1114c.c`、`mtk_0x10fa0.c`）。BPDU/PAE 仍由既有 `gsw_trap_frames()`（BPC/RGAC1/2 送 CPU）覆盖。

---

## 5. Phase 4：验证

### 5.1 构建（内核 #151，与波前一致）

| 项 | 值 |
|---|---|
| 构建树 | scratch `work/fwdfast_kmod/en7581_fp_vlan_mtk_build`（源 = 权威树副本） |
| KDIR | `work/kernel149/linux-6.18.60-151-src` + `O=work/kernel149/build151` |
| 工具链 | `/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl`（GCC 14.4.0，与 #151 一致） |
| KBUILD_EXTRA_SYMBOLS | switch/phy_helper/packet_hook `Module.symvers` |
| Module.symvers 纪律 | 构建前后 `cmp` **未变**（每次失败/成功构建均核对，未触发恢复） |
| 结果 | **零 error / 零 warning** |
| 新 `en7581_fp.ko` | sha256 **`e52565158c7a22b8e9913e90161a9f7aba4750022c963937e4719b8744aa3c8c`**，1,649,304 B，vermagic `6.18.60 SMP mod_unload aarch64`，depends `switch,packet_hook,phy_helper` |
| 符号 | `nm`：set_stp@0xa800、port_add_vlan@0xaf00、port_del_vlan@0xb248、set_bridge@0xb6a0、flush_vlan@0xb9a0（均为 T） |
| 冻结核 | `switch.ko` 源码/二进制未改；无 S-1 |

### 5.2 QEMU 逻辑 harness（S-5）

- 源：`harness/en7581_mtk_vlan_harness.c`；逻辑头与内核同一份 `en7581_slots_logic.h`。
- 断言 **41 项**：桥字解码 8、VLAN flags 6、MSTI/FID 9、VAWD1 合成/清零 6、VAWD2 4、PCR/PVC/PVID 编码 5、VLAN 范围 3。
- 运行：
  - native x86_64 `gcc -O2 -Wall -Wextra`：`RESULT PASS`（日志 sha256 `22ec834c…`）。
  - aarch64 `-static` + `qemu-aarch64-static`：**同一日志逐字相同**，`RESULT PASS`。
- 说明：逻辑层硬件无关，按 S-5 先 QEMU 通过；EN7581 寄存器语义仍以真机为准。

### 5.3 上板门（PLANNED-BOOT84-PENDING；主代理排期）

| 门 | 判定 |
|---|---|
| G1 | `insmod en7581_fp.ko` 成功，vermagic/depends 匹配，5 个 VLAN 槽符号在位 |
| G2 | kprobe：`set_bridge`、`port_add_vlan`、`port_del_vlan` 在 bridge2 配置 vlan-filtering/pvid/VLAN 时命中；`comm=bridge2`（对齐 Boot #12 归因） |
| G3 | **真实卸载证据（PON R6）**：`/interface bridge set vlan-filtering=yes` + 端口 `pvid`/`bridge vlan add` 后，dbgsh 读 VTCR/VAWD1/VAWD2 可见 VID 条目（成员/PVID/egress 与配置一致）；PCR(port) PORT_VLAN=2；PPBV1=PVID |
| G4 | CLI `/interface bridge port print` 的 **H 标志**出现；`/interface bridge vlan print` 与硬件条目一致 |
| G5 | 数据面：access↔trunk 转发 + 计数增长；**负向对照** vlan-filtering=off（软件路径）与 on（硬件）对比；`/export` diff 0；无 panic/oops；PON 数据面不受影响 |
| G6 | 回退：卸载/重载模块、桥字 0 复位路径无残留（PVID/PCR/PVC 回 standalone unaware） |

---

## 6. 限制与负结果（S-13）

1. **bit21 ACL/L2 policy（官方 ACL 3..5）与 bit18 的 ACL 0..2 辅助规则未实现**：属 L2 policy，不决定 VLAN 成员；已取证官方调用参数，列为 S-14 后续候选。
2. **IGMP/MLD snooping 寄存器存在但官方 MTK 后端不使用**：ISC/IMC/PIC 地址已取证（MT7531 RM）；本波不实现、不声称 parity 缺口。
3. **NETLINK-31 `+0x1a0/+0x1a8` 保持 NULL**：官方同族后端 NULL；核心会调度到 NULL（静默），与官方一致。若未来接入，属超 parity S-1/后端扩展。
4. **master UNTAGGED 语义为受控偏差**（§4.3.1），待 Boot #84 双场景裁决。
5. **FID 编号平台适配**（MSTI0→FID1）非官方字面量；逻辑一致性由 `set_stp()`/`flush_vlan()` 共用映射保证。
6. **STP slot 的调用面**：官方核的 `set_stp` 由桥/隔离路径调用；我方冻结核当前只以 mst=0 调用（与官方 FUN_00015b28 的 mst=0 一致），mst 1..7 已按官方实现但暂无调用者。
7. **无真机**：VTU/PCR/PPBV1/H 标志/转发计数均为 Boot #84 门，不在本波声明。
8. **文档来源等级**：MikroTik 文档声明经项目既有审计转述，未取到一手文件；H 标志以实测为准。
9. **bridge2 用户态 VLAN 对象 flags 未逐位命名**：已证 bit1/bit2 语义与官方核一致；其余位未闭环。
10. **配置顺序契约**：VTU 成员更新按官方能力位门控（`fp->vlan_filtering`），因此 vlan-filtering 切换时必须先 sub2（set_bridge）后 sub4/5（VLAN 范围）；官方后端使用同一能力位（`mac+0x2e0a & 4`），顺序契约相同。若 bridge2 在极端时序下反序下发，需要 Boot #84 的 kprobe 事件序确认。
11. **官方 set_bridge 的 BPC/RGAC 辅助写（0x24/0x28/0x2c/0x30/0x34）未逐步复刻**：我方保留 init 时 `gsw_trap_frames()` 的 BPC/RGAC1/2 BPDU/PAE 送 CPU 配置；两者目的相同、字面量不同，属待上板确认项。

---

## 7. 对既有记录的修正（S-14）

| 旧记录 | 旧口径 | 本波证据 | 新口径 |
|---|---|---|---|
| slots wave Part B | “官方同样不做硬件 vlan-filtering；桥 VLAN 走软件” | mmips bridge2 有 0x89fe sub2/4/5 生产者；MTK 后端真实写 VTU/PCR/PVC/PVID；Boot #12 kprobe 归因 bridge2 | **推翻**（限定域：私有 ioctl VLAN 路径；switchdev/NETLINK-31 仍为否） |
| slots wave §9.2 | set_bridge bit19..22 无等价寄存器 | MTK set_bridge 消费 bit18/bit21；MT7531 有 ISC/IMC/PIC snooping 寄存器 | **更正**：寄存器存在、官方后端未用；Peridot 位映射不适用 |
| slots wave §9.1 / flush_vlan | “VTU 无 SID/STU，记录型” | MTK 用 FID[3:1] 作 STP 数据库，官方 `mtk_flush_vlan` 实写 | **更正**：实现为 FID=MSTI 实写（平台映射 MSTI0→FID1） |
| slots wave Part B 行2 | NETLINK-31 VLAN +0x1a0 NULL → 静默 | MT7621 同族后端 +0xe0/+0xe4 亦 NULL | **维持**（同族复核通过） |
| slots wave Part B 行1 | PORT_VLAN obj id=1 被拒 | mmips 核守卫 `(id-2)>1` 与 arm64 相同 | **维持**（无需 S-1） |
| S3 dead-slot 裁定 | “从未被调度” | 核心对非 4/5/6 nlmsg 均调度 +0xe0/+0xe4 | **修正**：“已调度、同族官方后端 NULL” |

---

## 8. 交付清单

| 文件 | 说明 |
|---|---|
| `vlan_offload_mt7621_20261211.md` | 本文档 |
| `patches/01_en7581_fp_mt7621_vlan.patch` | 777 行；正向/反向 `patch -p1` 字节验证 |
| `evidence/00_artifact.txt` | NPK URL/sha/解包/模块哈希 |
| `evidence/01_mediatek_switch_type_slot_map.tsv` | 47 槽 × id51/id14 × arm64 偏移 |
| `evidence/mtk_*.c`、`core_*.c`、`bridge2user_*.c` | REA 伪代码证据（函数级） |
| `evidence/06_mt7531_rm_citations.md` | MT7531 RM/寄存器头引用（含 IGMP snooping 寄存器） |
| `evidence/07_prior_corpus_crossrefs.md` | Boot #5/#12、wp12e、wp12at、文档口径 |
| `evidence/EVIDENCE_INDEX.md` | 证据 id/地址约定/方法边界 |
| `exemptions/S1_EXEMPTIONS.md` | S-1 豁免 0 项 |
| `harness/` | harness 源 + native.log + qemu.log（逐字相同） |
| `artifacts/en7581_fp.ko` | sha256 `e5256515…`（1,649,304 B） |
| `ledger_append_XG040G-VLANOFFLOAD-MT7621.tsv` | 台账行（含“推翻 Part B”注记） |
| `SHA256SUMS` | 全部交付件哈希 |

---

## 9. 台账行（摘要）

```
XG040G-VLANOFFLOAD-MT7621  后端/VLAN
contract: en7581_fp 按 S-14 同芯片族（RB750Gr3/MT7621A mmips）官方语义实现桥 VLAN 硬件路径：
          set_bridge(bit18/bit21)、port_add_vlan/port_del_vlan(0x89fe sub4/5)、flush_vlan(FID=MSTI)、
          set_stp(MSTI)；保留 mdb_set；+0x1a0/+0x1a8 保持 NULL。
official: mediatek_switch.ko sha 63fa1ef1…（id51/id14，0x11858/0x13714/0x139b8/0x10a7c/0x10b40）；
          mmips switch.ko sha fde800e4…（obj_add 0x12bd4、netlink_rx 0x14d24、0x89fe 0x1894c）；
          bridge2 user sha c9c09661…（0x4199b4/0x4195fc）。
userspace: bridge2 → ioctl 0x89fe sub2/4/5（Boot #12 kprobe 归因）；switchdev PORT_VLAN 被拒；
          NETLINK-31 0x202 → NULL 槽。
ours: IMPLEMENTED（受控偏差：master UNTAGGED 保留、FID0→1 适配、ACL/IGMP 候选）
evidence: 新 ko sha256 e5256515…；harness 41/41 native+qemu-aarch64 PASS；switch.ko 未改；S-1 0 项。
class: 新增 + 推翻旧负结果（S-14）    severity: 高
note: 明确推翻 2026-12-11 slots wave Part B 的 official-parity negative——其参考族为 Marvell Peridot；
      S-14 指定 RB750Gr3/MT7621A 后，私有 ioctl VLAN 路径为官方实时路径；switchdev/NETLINK-31 的“否”
      部分维持。上板门 PLANNED-BOOT84-PENDING。
```

---

## 10. 附：关键 REA 地址速查

| 对象 | 地址 |
|---|---|
| mediatek init_module / set_bridge / flush_vlan / port_add / port_del / set_stp | 0x16000 / 0x11858 / 0x10a7c / 0x13714 / 0x139b8 / 0x10b40 |
| mediatek ACL 辅助（entry/mask-rule/invalidate/defaults） | 0x1114c / 0x10fa0 / 0x110d0 / 0x11750 |
| mediatek 类型实例（id51/id14） | .data 0x151f0 / 0x152d8（结构体 0xe8） |
| mmips switch.ko obj_add / netlink_rx / ioctl 0x89fe / pre_start / self_test | 0x12bd4 / 0x14d24 / 0x1894c / 0x10cbc / 0x10fa0 |
| mmips switch.ko 槽分派锚点 | pre_start +0xa4/+0xa8/+0xb8；self_test +0xd8；FUN_00015b28 +0x58 |
| bridge2 user set_bridge/清桥/范围/ vtable | 0x4199b4 / 0x4196cc / 0x4195fc / 0x44a5d8,0x44a5dc,0x44a634 |
