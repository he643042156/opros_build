# en7581_fp 后端槽位补齐 + VLAN offload 判定（XG040G-BACKEND-SLOTS-VLAN）

- 文档 ID：`XG040G-BACKEND-SLOTS-VLAN`
- 日期：2026-12-11
- 角色：实现子代理（后端代码 + 官方 REA 取证 + 逻辑 harness；未上板、未提交）
- 规则：R-07（先 REA，objdump/readelf 仅交叉核对）、S-2（中文交付）、S-13（负结果如实、方法/覆盖/未覆盖齐全）、S-1（冻结核改动须豁免；本波 **0 项**）
- 上游基线：`rb5009_model_20261211.md`（sha256 `98d689fe…`，RB5009/Marvell Peridot type 35 参考）
- 交接目标：Boot #84（PLANNED-BOOT84-PENDING）

---

## 0. 结论摘要

1. **Part A 四个槽位全部实现并挂表**，官方 Peridot（`marvell_amethyst.ko` type 35）同槽全部非 NULL，`set_isolation`（+0x58）与 `ioctl`（+0x198）官方亦为 NULL，我方保持 NULL（官方 parity）：
   - `+0x68 set_mac_address`：官方语义是把 **芯片全局 MAC**（MV88E6XXX_G2_SWITCH_MAC，0x0d，按字节索引写 6 次）写入；EN7581 GSW **没有** switch/port MAC 地址寄存器，故实现为校验 + 后端状态保存（`fp->sw_mac`），端口 netdev 地址由冻结核随后自行更新。
   - `+0x98 set_bridge`：官方按 bridge_id 位域编程端口 802.1Q/L2 policy；EN7581 等价实现是 bit16 清零时把用户端口恢复为 **VLAN-unaware**（PCR matrix / PVC transparent+consistent+accept-all / PVID 0 / 缓存清零），bit19..22 记录到 `fp->bridge_flags`（本芯片无 IGMP-snoop 使能位、无 6393X L2 policy 表）。
   - `+0xd0 flush_vlan`：官方 `mv88e6xxx_msti_set` 记录 VID→MSTI 并提交 VTU SID；EN7581 VTU **没有 SID/STU 字段**（STP 状态按 FID 索引，FID 仅 3 位），实现为 `fp->vid_stid[vid] = bond & 0x3f` 的**记录型**实现。
   - `+0x190 self_test`：官方 flags bit4 = 寄存器 read/write/read poke、bit3 = 全芯片 dmesg dump；EN7581 实现同 flag 契约：bit4 有界 poke（`gsw_valid_off` 守卫），bit3 有界 dump（7 端口控制寄存器 + MFC/VTCR + 16 条 VTU 样本）。
2. **Part B 判定：official-parity negative（官方同样不做硬件 vlan-filtering offload），与 MT7531 RM 的张力已消解**。三条路径逐一 REA 复核：
   - switchdev `PORT_VLAN`：官方 `switch_port_obj_add` 只接受 obj id {2,3}，官方 `bridge2.ko br_switchdev_port_vlan_add` 写入的 obj.id = **1** → 官方返回 `-EOPNOTSUPP`（0xffffffa1），桥回退软件过滤；与我方冻结核一致。
   - NETLINK 31 VLAN（net 的 type 0x202）：官方 `switch_netlink_rx` 对非 4/5/6 op 分派到 `type+0x1a0`，Peridot 的 **+0x1a0 为 NULL** → 静默不编程；我方 +0x1a0/+0x1a8 亦保持 NULL。
   - 私有 ioctl 0x89fe：官方核 sub2/4/5/7 分别分派 `+0x98 / +0xb8 / +0xc0 / +0xd0`，**我方冻结核已有同一分派**；但官方用户态（net/bridge2/dot1x/discover/ptp 全量枚举 + 本次复核）**没有 sub 4/5/6/7 生产者**，只有 bridge2 的 sub 2/3/8/10 与 net 的 sub 1/10。因此 VLAN add/del/flush 在官方 7.26beta7 上不可达，set_bridge 可达。
   - FDB/VLAN 合并路径：FDB 事件携带 VID 进 `fdb_set`→ATU key（C6 已实现），不触发任何 VLAN 过滤编程。
   - 结论：**冻结 `switch.ko` 无需任何 S-1 改动（豁免 0 项）**；MT7531 VTU 硬件真实存在且我方后端已有 VTU 编程（port_add_vlan/del_vlan），但官方控制面不使用它做桥 VLAN 过滤。
3. **Part C 消费者证据**：`set_mac_address` 有完整链（libumsg `nv::kernelSetMacAddr@0x5dbd8` → `SIOCSIFHWADDR` 0x8924；net/bridge2 多处调用）；`set_bridge` 有完整链（`nova/bin/bridge2 FUN_00029078/FUN_00051388 → FUN_0004a870 → ifreqDataIoctl(0x89fe,{2,ptr})` → 官方 `switch_ioctl` sub2 → `+0x98`）；`flush_vlan` **无官方消费者**；`self_test` 仅经 master `switch0` 的 ethtool `.self_test` 到达（port ethtool self_test 0x5d20 不调用该槽），RouterOS net 有 `SIOCETHTOOL`(0x8946) 传输面但未发现 `ETHTOOL_TEST` 专门调用。
4. 产物：新 `en7581_fp.ko` sha256 **`edc2eeba388aa3c2bbe8dfbeca47545cbbf0583a1b7fddf63ffb3f1557fe6daf`**，vermagic `6.18.60 SMP mod_unload aarch64`，大小 1,577,488 B；逻辑 harness 本机 x86_64 与 aarch64（qemu-aarch64-static）**全部 PASS**。

---

## 1. 官方证据

### 1.1 产物与哈希

| 项 | 值 |
|---|---|
| 官方 NPK | `/home/free/xg-040g-md/fwdfast_rea/work/routeros-7.26beta7-arm64.npk`（sha256 `29d3e0c2…`，见 RB5009 报告） |
| `switch.ko` | `work/rootfs/lib/modules/5.6.3/drivers/net/switch.ko`，sha256 `f933371fb3167aefde9a4c4e0c5b2c35e548ac601c44d26b856f6cc0e45e7054` |
| `marvell_amethyst.ko` | 同目录，sha256 `4a7dfbbb3903c69c966f52c73d032475e26c5a61a2356f877e71bf3192b58acc` |
| `bridge2.ko`（官方 5.6.3） | `work/rootfs/lib/modules/5.6.3/net/bridge/bridge2.ko` |
| RB5009 建模报告 | `…/pon_campaign/rb5009_model_20261211/rb5009_model_20261211.md`（sha256 `98d689fe…`） |

### 1.2 Peridot 四槽语义（REA，按符号名反编译）

| 槽 | 官方函数 | REA 地址 | 语义（逐条指令译读） |
|---|---|---|---|
| +0x68 | `mv88e6xxx_set_mac_address` | 0x100d88 | 6 次 `G2 SWITCH_MAC(0x0d)` 索引写：`0x8000 \| i<<8 \| byte`；只用 `port->mac`，**不使用端口号** → 芯片全局 MAC |
| +0x98 | `mv88e6xxx_set_bridge` | 0x101e18 | bit20→每端口 policy mgmt ctl DATA bit3（PTR 0）；bit19→每端口 Port CTL0(0x04) bit10 `IGMP_MLD_SNOOP`(0x400)；bit21→PTR 0x24 DATA bit1；`(id&0x420000)!=0x400000`→每端口/全局 policy 辅助（0x1044/0xfd4）；bit16 清零→`FUN_00102030(mac, mac->reserved_c0, 0)` 复位；bit23 不被该函数使用（由核心用作 bond 门） |
| +0xd0 | `mv88e6xxx_msti_set` | 0x101b40 | 写 `fdb[0xa61c+vid]=bond`；`FUN_00101de0` 查 VTU 存在；存在则 `G1 VTU_SID(0x03)=bond&0x3f` 并 `VTU_LOAD_PURGE(op=3)` 提交 |
| +0x190 | `mv88e6xxx_debug` | 0x1035d8 | flags bit4：`reserved` 编码寄存器，`len` 为写值，read/write/read + `printk`；bit3：PHY 0..31、内部 PHY、cl22/cl45、scratch、SMI、每端口 75 MIB、ATU/VTU/STU、端口配置、LAG/队列全量 dump 到 dmesg；不填 ethtool data |

### 1.3 官方核分派（switch.ko，REA 按符号名）

| 入口 | 符号/地址 | 分派事实 |
|---|---|---|
| 端口 ndo_set_mac | `switch_port_set_mac_address` 0x6b0 | 校验（组播/全零→`-EADDRNOTAVAIL`）后调用 `type+0x68(port_addr, sa)`，随后 `eth_hw_addr_set` |
| master ioctl | `switch_ioctl` 0x6ba0 | `0x89fe`：sub2 读 4 字节到 `mac+0x5b38` 并调 `+0x98`；sub4/5 区间循环 `+0xb8/+0xc0`（port=NULL）；sub7 区间循环 `+0xd0(mac, arg>>24, vid)`；sub9 `+0xa0`；sub0 `+0x198` |
| master ethtool self_test | `switch_self_test` 0xb80 | 打印 isolation/bond 状态（flags bit3）后 `type+0x190(mac, flags, reserved, len, data_low)`；port ethtool `switch_port_self_test` 0x5d20 **不调用** +0x190（自带 mdio/MMD poke） |
| switchdev obj | `switch_port_obj_add` 0x2100 / `_del` 0x20a8 | `(obj->id - 2) > 1` → `-EOPNOTSUPP`，即只接受 id 2/3 |
| NETLINK 31 | `switch_netlink_rx` 0x4670 | op4→`type+0x1a8(port,payload)`；op5/6 核内处理；其余 op→`type+0x1a0(mac,payload)`（按 switch_index 过滤） |

### 1.4 官方 `bridge2.ko` 的 VLAN 对象 id

`br_switchdev_port_vlan_add`（0x223e0）在栈上构造对象并把 `obj.id` 写为 **1**，随后 `switchdev_port_obj_add()`；与官方 `switch_port_obj_add` 的 {2,3} 接受集直接冲突 → 官方必然 `-EOPNOTSUPP`。这与先前 `wp12e_vtu_rea.md` Q4（部署二进制复核）一致。

---

## 2. Part B 判定（GAP-1/6）：official-parity negative

### 2.1 路径矩阵

| # | 候选路径 | 官方行为 | 证据 | 我方当前 | 判定 |
|---|---|---|---|---|---|
| 1 | switchdev `PORT_VLAN`（内核 bridge2） | `-EOPNOTSUPP`，桥走 `vlan_vid_add()` 软件路径 | obj_add 只接受 2/3；官方 bridge2 obj.id=1 | 冻结核同样只接受 2/3 | **parity（否）** |
| 2 | NETLINK 31 VLAN（net type 0x202） | 分派 `+0x1a0`，Peridot 该槽 NULL → 静默不编程 | `switch_netlink_rx` 0x4670；Peridot 覆盖表 +0x1a0/+0x1a8 NULL；net 的 VLAN add 走 type 0x202（wp12e §2.4：`FUN_0017d590→FUN_00060300→SwitchNetlink::send`） | 冻结 `sw_nl_input` 对 VLAN 类返回 `-EOPNOTSUPP`；后端 +0x1a0/+0x1a8 NULL | **parity（否；应答形态有差异，见 2.3）** |
| 3 | 私有 ioctl `0x89fe` sub2/4/5/7 | 核**有**分派到 `+0x98/+0xb8/+0xc0/+0xd0`；官方用户态**无** sub4/5/6/7 生产者 | `switch_ioctl` sub2/4/5/7；wp12e §2.4 全量枚举 + 本次复核 | 冻结核已有同一分派；后端 add/del 已实现（C 系列），本波补 flush_vlan/set_bridge | **分派 parity；VLAN 增删不可达** |
| 4 | FDB/VLAN 合并路径 | FDB 事件带 VID 进 `fdb_set`→ATU key，不编程 VLAN 过滤 | 冻结核 `switch_dev.c` FDB 工作项 + C6 实现 | 已实现 | **不构成 VLAN offload** |

### 2.2 结论

- 官方 7.26beta7 **不使用**桥 VLAN 过滤的硬件 offload；`vlan-filtering` 在官方也是软件路径。MT7531 RM 的 VTU 能力真实存在，但我方与官方一样只在私有 ioctl（且官方用户态无生产者）路径上使用它。
- 冻结 `switch.ko` **无需改动**：PORT_VLAN 拒绝逻辑、0x89fe 分派、NETLINK 31 分派均已与官方一致到槽位级。**S-1 豁免：0 项**（见 `S1_EXEMPTIONS.md`）。
- 与 vendor 文档的张力消解：手册描述的是芯片能力，不是 RouterOS 控制面的使用事实；S-13 记录此负结果。

### 2.3 方法边界与未覆盖

- 覆盖：官方 `switch.ko` 的 obj_add/del、netlink_rx、switch_ioctl、master/port self_test、set_mac 全部 REA 反编译；官方 `bridge2.ko` VLAN 对象构造 REA；官方用户态 net/bridge2/dot1x/discover/ptp 的 0x89fe/0x8924/0x8946 调用面（既有全量伪代码 + 本次复核）。
- 前序证据：`work/fwdfast_kmod/realdevice_merge/staging/wp12/gsw/wp12e_vtu_rea.md` §2.4（官方用户态 0x89fe 全量枚举、net type 0x202 VLAN 面、部署 switch.ko obj_add/sw_nl_input 复核）。
- 未覆盖/未闭环：
  1. NETLINK 31 VLAN 消息的完整 TLV 语义未逐字段反编译（不影响“官方后端 +0x1a0=NULL → 不编程”的结论）。
  2. 我方冻结 `sw_nl_input` 对 VLAN 类回 `-EOPNOTSUPP` 应答，官方为静默；两者都不触达硬件，但用户态错误日志形态可能不同。按“官方二进制为准”原则，若上板发现 net 因该应答报错，可作为后续 S-1 候选把 sw_nl_input 对齐到官方“NULL 即静默”的分派形状；本波不预改。
  3. 无真机，无法做 VLAN 过滤数据面负向对照。

---

## 3. Part C 用户态消费者

| 槽/路径 | 官方消费者证据 | 结论 |
|---|---|---|
| +0x68 set_mac_address | `libumsg.so nv::kernelSetMacAddr@0x5dbd8` → `ioctl(fd,0x8924,ifreq)`（SIOCSIFHWADDR）；net 调用点 `0x4ccb4:190`、`0xfa670:110/119`、`0x529bc:68`、`0x48ae0:89`；bridge2 调用点 `0x2bdb4:48`、`0x5c37c`、`0x16128`、`0x2b30c` | **可达**（对端口 netdev eth2..eth4 生效；具体改哪个名字由配置决定） |
| +0x98 set_bridge | `nova/bin/bridge2 FUN_00029078@0x29078`（调用者 `FUN_0005132c`）与 `FUN_00051388@0x51388` → `FUN_0004a870@0x4a870`（构造 `{u32 sub,u32 arg}`）→ `nv::ifreqDataIoctl(cmd=0x89fe)`；官方核 sub2=bridge id | **可达**（目标 ifname 由配置字符串给出；上板用 kprobe 确认命中 switch0） |
| +0xd0 flush_vlan | 无。官方 net/bridge2/dot1x/discover/ptp 均无 `0x89fe sub7`；bridge2 仅 sub2/3/8/10，net 仅 sub1/10（wp12e §2.4 + 本次全量复核） | **不可达（记录型实现）** |
| +0x190 self_test | 仅 master `switch0` 的 ethtool_ops `.self_test = switch_self_test`（官方 0xb80）；触发命令为 `ETHTOOL_TEST`（SIOCETHTOOL 内 cmd 0x1f）。RouterOS net 大量使用 `SIOCETHTOOL(0x8946)`（0x43d08/0x451d0/0x2185c/0x2b154/0x4a314/0x654e4/0x41dd0 等），但未发现 `ETHTOOL_TEST` 专门调用 | **口径可达（通用 ethtool 诊断）；RouterOS 专门调用未证实** |

---

## 4. 实现

### 4.1 文件与行数

| 文件 | 变化 | 行数 |
|---|---|---|
| `en7581_slots_logic.h`（新） | 纯逻辑：bridge 位解码、VLAN-unaware PVC 值、MSTI/VID 区间、poke 合法性、MAC 合法性、VAWD1/VAWD2 编码 | 153 |
| `en7581_fp.h` | `struct en7581_fp` 增加 `sw_mac[6] / bridge_flags / vid_stid[4096] / igmp_snoop` | 579（总） |
| `en7581_gsw.h` | 4 个原型 | 380（总） |
| `en7581_gsw.c` | 4 个槽实现 + `gsw_port_vlan_unaware_locked` + `gsw_selftest_reg`；`gsw_vlan_update()` 改用 harness 覆盖的 VAWD1/VAWD2 编码助手 | 4652（总） |
| `en7581_switch_ops.c` | 4 个 wrapper + 挂表；NULL 槽注释改为官方 parity 口径 | 414（总） |

### 4.2 关键映射

- **set_mac_address**：`en7581_mac_usable()` 拒绝组播/全零；`fp->sw_mac` 保存。EN7581 GSW 无 MAC 寄存器（MT7531 RM §2.4.1 仅有 ATU MAC 表；in-tree `mt7530` 驱动无 MAC 编程钩子）。
- **set_bridge**：`en7581_bridge_decode()`：bit16 bridged、bit19 igmp、bit20..22 policy、bit23 bond gate。bit16 清零 → `gsw_port_vlan_unaware_locked()`（PCR=`MATRIX_MODE`；PVC=`TRANSPARENT|EG_CONSISTENT|ACC_ALL`；PPBV1=0；`st->pvid/frame_types/vlan_filtering` 清零），与官方 Peridot “bit16 清零才复位端口 VLAN 上下文、逐端口 802.1Q 模式另由 sub6 驱动”的形状一致。bit19..22 无本芯片等价物，记录不写寄存器。
- **flush_vlan**：`fp->vid_stid[vid] = bond & 0x3f`；不重写 VTU FID（FID 仅 3 位、ATU 按 FID 学习，重键会破坏已学习表项）；VTU 无 SID/STU 字段。函数注释与报告均显式声明。
- **self_test**：bit4 → `en7581_selftest_poke_valid()` + `gsw_valid_off()` 双重守卫后 read/write/read；`len==0` 时只读（安全偏差：避免 ethtool 默认 len 清寄存器）。bit3 → 7 端口 PCR/PVC/PPBV1/SSP + MFC/VTCR + 16 条 VTU 样本 dmesg dump。
- **VTU 编码重构**：`gsw_vlan_update()` 的 add/del 路径改用 `en7581_vtu_vawd1()` / `en7581_vtu_vawd2_member()`；`en7581_gsw.c` 用 `static_assert` 对 `IVL_MAC/VTAG_EN/FID/VLAN_VALID/PORT_MEM/ETAG_CTRL_P` 做编译期一致性校验，harness 用字面值 `0x50040003` 与 VAWD2 位运算做单元测试。

---

## 5. 构建

| 项 | 值 |
|---|---|
| 构建树 | scratch `work/fwdfast_kmod/en7581_fp_slots_build`（源=权威树副本） |
| KDIR | `work/kernel149/build151`（源 `linux-6.18.60-151-src`，内核 #151） |
| 工具链 | `/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl`（GCC 14.4.0 `toolchain-15f71509c9`，与内核 #151 一致；无 compiler-diff 警告） |
| KBUILD_EXTRA_SYMBOLS | `switch/Module.symvers`、`phy_helper/Module.symvers`、`packet_hook/Module.symvers` |
| Module.symvers 纪律 | 构建前后 `cmp` 确认 build151/Module.symvers **未变**（并已从备份恢复一次） |
| 新 `en7581_fp.ko` | `artifacts/en7581_fp.ko`，sha256 **`edc2eeba388aa3c2bbe8dfbeca47545cbbf0583a1b7fddf63ffb3f1557fe6daf`**，1,577,488 B，vermagic `6.18.60 SMP mod_unload aarch64`，depends `switch,packet_hook,phy_helper` |
| 基线（改前） | `en7581_fp_work_lag/en7581_fp.ko` sha256 `d699dd29…`（Boot #75/#150 线） |
| 符号自检 | `nm`：`en7581_gsw_set_mac_address@0xb5a0`、`set_bridge@0xb6c0`、`flush_vlan@0xb880`、`self_test@0xb980` 均为 T |

`switch.ko` **未重建、未改动**（Part B 无 S-1 变更）。

---

## 6. Harness（QEMU 预验证）

- 源：`harness/en7581_slots_harness.c`；逻辑头：`en7581_slots_logic.h`（与内核同一份）。
- 断言 26 项：bridge 位解码 6、PVC VLAN-unaware 值 1、flush_vlan 参数/掩码 5、poke 边界 5、MAC 合法性 5、VAWD1/VAWD2 编码 4。
- 运行：
  - 本机 x86_64 `gcc -O2 -Wall -Wextra`：`RESULT PASS`（28 行，sha256 `fea8bbbb…`）。
  - aarch64 `-static` + `qemu-aarch64-static`：**同一日志逐字相同**，`RESULT PASS`。
- 说明：槽位逻辑是硬件无关层，按 S-5 先在 QEMU 用户态跑通；EN7581 寄存器语义仍以真机为准。

---

## 7. S-1 豁免

本波 **0 项**冻结核改动。`switch.ko` 源码与二进制均未变；Part B 的“等效 VLAN 分发”经 REA 证明与官方一致到槽位级，无需 S-1 修订。详见 `S1_EXEMPTIONS.md`。

---

## 8. 上板门（PLANNED-BOOT84-PENDING）

| 门 | 判定内容 |
|---|---|
| G1 | 模块加载成功，`nm/modinfo` 四符号在位，vermagic 匹配 |
| G2 | 建/删桥时 `kprobe en7581_gsw_set_bridge` 命中（官方 bridge2 sub2 消费者可达性） |
| G3 | 对 eth2 执行 `SIOCSIFHWADDR` 时 `en7581_gsw_set_mac_address` 命中，`dmesg` 有 `switch MAC … stored` |
| G4 | 全程无 panic/oops；bridge 转发、PON 数据面不受影响 |
| G5 | `flush_vlan`/`self_test` 预期不被调用（官方消费者为负/仅通用 ethtool）；如被调用，dump/poke 输出有界 |

---

## 9. 负结果与限制（R-10/S-13）

1. `flush_vlan` 官方用户态生产者**不存在**：本波实现为记录型，不能声称 MSTP/STU 已 offload。
2. `set_bridge` 的 bit19..22 在 EN7581 GSW 无对应寄存器；只记录不编程。bit 的完整用户态命名（FUN_00029078 配置字段语义）未闭环。
3. `set_mac_address` 在 EN7581 无硬件目标寄存器；实现为软件状态。
4. `self_test` 的 `len==0` 只读是本波**有意的安全偏差**（官方无条件写）。
5. 冻结 `sw_nl_input` 对 VLAN 类回 `-EOPNOTSUPP` 与官方静默的应答差异未改（无硬件影响；如需完全对齐另立 S-1）。
6. 无真机 VLAN 过滤数据面负向对照。

---

## 10. 交付清单

| 文件 | 说明 |
|---|---|
| `backend_slots_vlan_20261211.md` | 本文档 |
| `en7581_fp_backend_slots_vlan_20261211.patch` | `patch -p1` 可正向/反向；含新文件 `en7581_slots_logic.h` |
| `S1_EXEMPTIONS.md` | S-1 豁免记录（0 项） |
| `ledger_append_XG040G-BACKEND-SLOTS-VLAN.tsv` | 台账行 |
| `edits.py` / `edits_applied.diff` | 可复现的锚定编辑脚本与应用结果 |
| `harness/` | `en7581_slots_harness.c`、build/run 脚本、native+QEMU 日志 |
| `artifacts/en7581_fp.ko` | 新模块（sha256 见 §5） |
| `rea_marvell/`、`rea_switch/`、`rea_bridge2/` | 本次 REA 证据（按符号名反编译 JSON） |
| `SHA256SUMS` | 全部交付件哈希 |

---

## 11. 合并补记（XG040G-EN7581-MERGE，2026-12-11）

### 11.1 事件与树身份核实

- S-11 波（`XG040G-ETHSTATS-S11`，patch `642ed21f…`）与本波各交付过一个 `en7581_fp.ko`：S-11 = `66403c48…`（1,612,056 B），本波合并前 = `edc2eeba…`（1,577,488 B）。两者都不能单独上板：前者缺本波 4 个槽位，后者缺 S-11 统计。
- **树身份核实（R-10 修正交接说明中的事实）**：
  - `kernel149/modsrc/en7581_fp_work_lag` 确为 pre-F2 旧副本：`en7581_dp.c` md5 `cf51cef4…`，`en7581_dp_gdm1_get_link_ksettings` 出现 **0** 次。
  - 但 S-11 实际构建源是 `work/fwdfast_kmod/en7581_fp_ethstats_s11`（S-11 报告 §1 已记录 canonical 更正）：其 `en7581_dp.c` 与本波权威 12-10 基线仅差 S-11 的 3 个 hunk。
  - `nm 66403c48` 含 `en7581_dp_gdm1_get_link_ksettings` / `en7581_dp_gdm_get_link_ksettings` → **66403c48 已含 F2**。
  - 结论修正：S-11 不是“stale pre-F2”构建，而是“含 F2、缺本波槽位”的构建。无论口径如何，`66403c48` 与 `edc2eeba` 均被统一模块取代、**不得上板**。

### 11.2 合并过程与冲突

- 方法：在权威树 `work/fwdfast_kmod/en7581_fp_work_lag` 执行 `patch -p1 < ethstats_s11_20261211/patches/en7581_fp_ethstats_s11.patch`（sha256 `642ed21f56d086632598cd5759181568d15fef56d8c508f4ff470d2d6cfcb9c5`）；被触及文件先备份为 `*.bak_s11_merge`；应用日志 `merge_work/s11_apply.log`。
- **无语义冲突**。`Makefile` / `en7581_dp.c` / `en7581_main.c` 直接命中（dp.c 中 F2 的 `get_link_ksettings` 与 S-11 上下文一致）；`en7581_fp.h` 的 Hunk #1 因本波新增的 13 行槽位状态块产生 **+13 行 offset**，patch 自动落位。
- 合并后逐文件核对：
  - `en7581_dp.c`、`en7581_main.c`、`Makefile` 与 S-11 工作树**逐字节一致**（F2 未回退）；
  - `en7581_fp.h` = S-11 工作树 + 本波槽位块（diff 仅该 13 行）；
  - `en7581_ethstats.c` 新增 401 行。
- S-11 的 `ethstats_s11_exemptions.yaml` 继续有效（后端扩展授权）；本波 S-1 豁免仍为 0。

### 11.3 统一构建

| 项 | 值 |
|---|---|
| 构建树 | scratch `work/fwdfast_kmod/en7581_fp_merged_build`（权威合并树副本） |
| KDIR / 工具链 | `kernel149/build151`；openwrt-ppe-nss GCC 14.4.0 `toolchain-15f71509c9` |
| 符号 | `KBUILD_EXTRA_SYMBOLS` = switch/phy_helper/packet_hook；build151 `Module.symvers` 构建前后 **UNCHANGED** |
| 产物 | `artifacts/en7581_fp_unified.ko`，**1,644,304 B**，sha256 **`4dc11753c2cf7891ed1fd58f9db6f22752228abeb939ce987e765b2906ac64b3`**，vermagic `6.18.60 SMP mod_unload aarch64`，depends `switch,packet_hook,phy_helper` |
| 编译 | 0 warnings（仅既有 `missing MODULE_DESCRIPTION()`），无 toolchain mismatch |
| 依赖面 | `nm -u` 与本波合并前产物 **diff 为空**（无新增未定义符号/导出） |

grep 级三合一确认（`nm` / `strings`）：

- F2：`en7581_dp_gdm1_get_link_ksettings@0xeb20`、`en7581_dp_gdm_get_link_ksettings@0xe848`；
- S-11：`en7581_ethstats_get_sset_count/get_strings/get_stats` + dmesg 标记 `GDM/PON port model registered: … (RouterOS 126-slot ethtool stats block)`；
- 本波槽位：`en7581_gsw_set_mac_address@0xb5e0`、`en7581_gsw_set_bridge@0xb700`、`en7581_gsw_flush_vlan@0xb8c0`、`en7581_gsw_self_test@0xb9c0`。

### 11.4 双 harness（合并树）

- 槽位 harness（26 断言）：native x86_64 **PASS**；aarch64 + `qemu-aarch64-static` **PASS**（`harness/harness_native_merged.log`、`harness/harness_qemu_aarch64_merged.log`）。
- S-11 统计 harness：`harness/ethstats_logic_harness_merged.py`（相对原 harness 仅两处路径重定向：SRC→合并权威树，冻结 `switch_port.c`→canonical `switch_work_c6`）；输出 `status PASS`、`block_u64 126`、`block_bytes 1008`、`valid_slots 31`、`failures []`（`harness/ethstats_harness_merged.log`）。

### 11.5 取代关系与上板

- 统一模块 `4dc11753…` 是唯一 Boot #83 候选；**`66403c48` 与 `edc2eeba` 均不得上板**。
- 上板除 §8 的 G1–G5 外增加：`dmesg | grep 'GDM/PON port model registered'`（应含 `eth0=eth0 eth1=eth1 eth5=eth5`）与 `/interface ethernet print stats` 六口有值（重点 ether2/ether3/pon1）。
- 台账行：`XG040G-EN7581-MERGE`，状态 **PLANNED-BOOT83-PENDING**。
