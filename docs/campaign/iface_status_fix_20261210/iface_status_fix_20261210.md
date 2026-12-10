# 接口状态修复波（F1+F2+F3）— Rate/Full Duplex 全局修复、GDM1 固定 ksettings、非 GSW 口统计模型判定

- 日期：2026-12-10 / 2026-12-11（CST）
- 波次：IFACE-STATUS-FIX-20261210
- 角色：实现子 agent（F1/F2/F3 + QEMU + Boot #82 验收；未 push）
- 项目：XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60 `#151 SMP Thu Dec 10 23:32:22 CST 2026`
- 规则：R-01（REA-first/官方二进制为准）、R-02（必要模块）、R-03/S-1（豁免+可回退 patch）、R-05（PON R1–R10；CLI 验收、Linux 侧只读）、R-06（单飞）、R-07（服务器端 REA）、R-08（源码镜像）、R-10（证据）、S-2、S-5（QEMU-first）、S-7、S-10（未知先 REA）
- 上游诊断：`iface_status_diagnosis_20261210.md`（sha256 `132bda12…`）
- 交付根：`$S/iface_status_fix_20261210.md`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign`
- 工作目录：`$W = $S/iface_status_fix_20261210_work/`

## 0. 结论摘要（TL;DR）

| 项 | 判定 | 说明 |
|---|---|---|
| **F1** ethtool 5.6 方言兼容（内核 #151） | **PASS** | `net/ethtool/ioctl.c` 新增 `nwords==3` 5.6.3 分支：调用驱动并回 0x30 基座 + 3×3 字掩码 = **0x54 B**（bit≥74 清零）；现代 `nwords=4` 路径零改动。patch `44cb6361…`，正/反 apply 逐字节验证 |
| **F2** eth0/GDM1 固定 ksettings | **PASS** | `en7581_dp_eth0_ethtool_ops` 增加 `get_link_ksettings`，回 `speed=10000/duplex=full/autoneg=off/port=MII`；patch `083f9ef5…` 往返验证 |
| **F3** 非 GSW 口统计通道 | **判定：官方模型无通道，记录限制** | REA：net 统计唯一契约 = GSW MIB 私有 ioctl 0x89f8/0x89f9；10 组 NETLINK-31 订阅回调均为交换事件通知（L3HW/端口/链路），无计数器；`/sys/class/net/` 字符串用途为 QMI mux/bonding 控制/RPS 队列。API getall 实测：ether2/ether3/pon1 无任何 rx-/tx- 统计属性（18/18/29 属性），lan2-4 有 67 属性（含全部统计） |
| 内核 #151 | **PASS** | Image.gz `f2bfb395…`（17,089,046 B）；banner `#151`；Module.symvers 与 #150 逐字节相同 `d2af9a22…`；`.config` 零 delta `ebc22197…` |
| 模块全量重建 | **PASS** | 55 个（34 OOT + 17 ebtables + 4 PON），vermagic 全对，构建前后 symvers 0-diff |
| QEMU（S-5） | **PASS（正+负）** | #151：nwords=3 → nwords=3/speed=10000/duplex=1/supported bit12/bit74 清零/0x54 哨兵干净；nwords=0→-4；nwords=4→4。#150 负对照：nwords=3 → nwords=-4/零基座/掩码区保持 0xaa |
| Boot #82 | **PASS** | FIT `0016cab3…`；64 模块（boot 健康）/65（会话末，官方用户态按需加载 traffic_gen）；0 串口 crash、0 dmesg crash；write-sect 0/0；PON 标记 1/1/1/1；ping 3/3、TCP 8291 OPEN |
| CLI Rate/Full Duplex | **PASS** | ether2 **10Gbps / full-duplex yes**（F2+F1）；ether3 **1Gbps / full**（auto-negotiation done、supported/advertising/link-partner 列表完整）；lan2/lan3/lan4 **1Gbps / full**；pon1 无光、无 link（无 rate，符合预期） |
| lan2-4 判别测试 | **PASS（数据在 net 侧，复数协议已证）** | API `/interface/ethernet/getall`（及 `print`/`print =stats=`）对 lan2-4 返回 67 属性，含 `rx-bytes/rx-packet/rx-unicast/rx-broadcast/rx-65-127/…/tx-packet/tx-unicast/…/driver-tx-byte` 及实时值；ether2/ether3/pon1 无统计属性 → WinBox 空白残差判定为客户端取数/渲染层 |
| export diff / 内存门 | **PASS** | export body diff 0（两对独立 before/after）；SUnreclaim 42,588→45,664 kB（Δ+3,076 kB < 32 MB）；MemAvailable 211,224 kB > 96 MB |

## 1. 根因回顾（诊断书）

1. **Rate/Full Duplex 全局缺失**：官方 net 按 Linux v5.6.3 方言硬编码 `link_mode_masks_nwords=3` 单次调用 `ETHTOOL_GLINKSETTINGS`（REA `FUN_00041dd0@0x41dd0` L425-427、`FUN_00043d08@0x43d08` L129-135）；6.18 `__ETHTOOL_LINK_MODE_MASK_NU32=4` 在调用驱动前拒绝，回 `nwords=-4` + 清零基座（`net/ethtool/ioctl.c:525-578`），net 在 `FUN_0003fe14@0x3fe14` L55-62 读 speed=0 提前 return → 6 口全无 Rate/Full Duplex。
2. **非交换口统计无源**：net 统计只来自 GSW MIB（master 私有 ioctl `0x89f8/0x89f9`）；ether2/ether3/pon1（kernel eth0/eth1/eth5）不在 GSW 端口表。
3. **lan2-4 统计在 net 侧有值**；WinBox 空白剩客户端取数层，需协议级判别。

## 2. F1 — ethtool 5.6.3 方言兼容（S-1 patch）

### 2.1 5.6.3 布局逐字节核对（R-01/R-10）

| 项 | 值 | 证据 |
|---|---|---|
| 5.6.3 最后 link mode | `400000baseCR8_Full_BIT = 73`；`__ETHTOOL_LINK_MODE_MASK_NBITS = 74` | `/home/free/ros-work/linux-5.6.3/include/uapi/linux/ethtool.h`（服务器本地 v5.6.3 源树） |
| 5.6.3 应答结构 | `struct ethtool_link_usettings{base, supported[3], advertising[3], lp_advertising[3]}` = 0x30 + 36 = **0x54 B** | `/home/free/ros-work/linux-5.6.3/net/ethtool/ioctl.c` `store_link_ksettings_for_user()` |
| 6.18 侧 | `NBITS=121` → `NU32=4`；基座仍 0x30 B | `linux-6.18.60-150-src/include/uapi/linux/ethtool.h:2544-2573`、`net/ethtool/ioctl.c:424-425` |
| net 调用形状 | `{cmd=0x4c, nwords=3}` 单次；解析 speed=+4、duplex=+8、supported=+0x30、advertising=+0x3c、lp_advertising=+0x48 | REA net `fc7ab1e5…`：`FUN_00041dd0` L425-427、`FUN_00043d08` L129-135、`FUN_0003fe14` L39/49/55-62/132/134 |

### 2.2 补丁行为

- 仅当 `link_mode_masks_nwords == 3`（5.6.3 方言）时：`memset` → 调 `dev->ethtool_ops->get_link_ksettings()` → 置 `cmd=0x4c`、`nwords=3`、`master_slave_*=UNSUPPORTED`、`rate_matching=NONE` → 以 0x54 B 5.6.3 布局回填。
- 掩码用 `bitmap_to_arr32(..., 96)` 生成三字，第三字再与 bit74 位宽掩码 `0x3ff` 相与，清掉 5.6.3 时代不存在的 bit 74..95（与 5.6.3 内核可产生内容逐字节一致）。
- `nwords==4` 现代路径代码零改动；其他 nwords 继续现代负值握手；`compiletime_assert(sizeof(struct ethtool_link_usettings_56) == 0x54)` 固化布局。
- 无导出符号/无 config 变化：`Module.symvers` 与 #150 逐字节相同（`d2af9a22…`），`.config` 相同（`ebc22197…`）。

### 2.3 交付与回退

| 件 | sha256 | 说明 |
|---|---|---|
| `patches/0011-ethtool-56-link-ksettings-compat.patch` | `44cb636145dc7ee152ec03498664ef5db10c1d45282e130fda22d5ecc7433613` | 118 行；`patch -p1` 正向/反向均逐字节还原（/tmp/rt151） |
| 源码树 | `work/kernel149/linux-6.18.60-151-src` | #150 源树 + patch 0011 |

S-1 豁免条目：`iface_status_fix_20261210_exemptions.yaml`（F1-ETHTOOL-56-DIALECT：理由/影响面/验证/回退）。

## 3. F2 — GDM1（ether2）固定 ksettings

- 位置：`en7581_fp_work_lag/en7581_dp.c`（构建源 = opros_dev `modules/en7581_fp`）。
- 新增 `en7581_dp_gdm1_get_link_ksettings()`：`memset` 后回 `SPEED_10000 / DUPLEX_FULL / AUTONEG_DISABLE / PORT_MII / XCVR_INTERNAL`，并加入 `en7581_dp_eth0_ethtool_ops`。
- 语义依据：GDM1 是内部固定 10G 交换机 conduit，`en7581_dp_gdm_open()` 保持 carrier 常开；诊断书 F2 指定该固定值。eth1（GDM4/phylink）与 eth5（GDM2/PON）原有回调不变。
- 回退 patch `patches/f2-en7581-dp-gdm1-ksettings.patch` sha256 `083f9ef5b55e36ff7d7512117ec281684c6fb786c00ad2805b0fa6ec6e21348b`，正/反 apply 逐字节验证。

## 4. F3 — 非 GSW 口统计通道（REA 判定）

### 4.1 REA 过程与证据（R-07）

- 目标：官方 net `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`（`work/rootfs/nova/bin/net`）。
- REA seed：`REA_GHIDRA_SEED_FILE` 声明 `0x17b834/0x17b844/0x17b848/0x17c69c/0x17c6c4` 为 function（Ghidra 运行期分派表未恢复函数）。
- `FUN_0017b834`（组 0x202 回调）REA 伪代码：`(**(code **)(**(int **)(param_1 + 4) + 0x68))()` —— 虚分派 thunk，不解析计数。
- 指针表 `0x1c4780..0x1c48e0`（REA read-bytes，complete=true；`rea/rb_table.json`）解析出 `SwitchNetlink::start()`（`FUN_0017d788`）订阅的 10 组回调：
  - 0x203 → `FUN_0017eda0`：L3HW init 状态（TLV attr[4..6]，写对象 +0x58，失败重启 l3hw）；
  - 0x202 → `FUN_0017b834`：虚分派 thunk；
  - 0x300 → `FUN_00183ec8`：端口状态（attr[5]/attr[6]&1 → `FUN_000d4064`）；
  - 0x205/0x206/0x207 → `FUN_0017ed4c/0017ece0/0017ec60`：端口/模块状态（`0xfe→0` 否则 `port-100000`），无计数；
  - 0x108/0x800/0x801/0x803 → `FUN_0017b81c/0017b800/0017b7ec/0017b7d8` 等 thunk；
  - 表内另有 `FUN_001819fc`：链路状态序列化（5 个属性）。
- 字符串搜索（REA，`statistics|sys/class/net|rx_bytes|rx-bytes|tx_bytes|tx-bytes`）仅命中 `/sys/class/net/`、`/sys/class/net/%s/queues`、`packet statistics`。xref 核对：`/sys/class/net/` 用于 QMI mux（0x167c70）、bonding 控制写（0x4ccb4/0x524fc）、接口名拼装；`/sys/class/net/%s/queues` 用于 RPS 队列配置写（0xcd3f8）；**无 `/statistics/`、`rx_bytes`、`tx_bytes` 读取**。
- `packet statistics` 字符串（0x197f35）REA xrefs 结果为空（无可分析入引用）→ 数据标签，非统计路径。

### 4.2 判定

**官方 7.26beta7 net/内核模型不存在“非 GSW 口计数器通道”。** 统计唯一契约是 master 私有 ioctl `0x89f8/0x89f9` 读 GSW MIB（MT753x MIB 窗口）；NETLINK-31 订阅均为通知型事件（L3HW/端口/链路），无计数器属性，也无 net 侧消费路径。ether2/ether3/pon1 对应的 GDM1/GDM4/GDM2 不在 GSW 端口表内，因此官方语义下没有统计源；若要“补上”，必须新增 net 侧消费代码（官方 ELF，PON R1/R4 禁止修改）或伪造 MIB 数据（R6 禁止假计数器）。→ 按诊断书选项 (a) 记录为**官方模型限制**，本波不实现统计通道。

## 5. 内核 #151 与全模块重建

### 5.1 内核身份

| 产物 | sha256 | 说明 |
|---|---|---|
| `Image.gz` | `f2bfb3954bd9143f6417cc95068a4f6119e0d91b3dbaa6fb2a98cd2fd41c3063` | 17,089,046 B；banner `#151 SMP Thu Dec 10 23:32:22 CST 2026` |
| `Image` | `66794e7d8dac657978dc341e3b3ce5be374e295803ef1b783315502d9a3b29ed` | |
| `vmlinux` | `db1e498fe70364ad4745dfaf440bfa32a56e0902553a3c12dee83e85d87a1bba` | |
| `System.map` | `2d360e848a0cb8c982adaba0c722fb23e260b02429cbd935271ca9093355d87a` | |
| `Module.symvers` | `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530` | 与 #150 逐字节相同 |
| `.config` | `ebc22197ec9d3fd758ae716f1cdf6891e3db7d5b366e6c28d8d7af78daaacd66` | 与 #150 逐字节相同（NO config delta） |

构建：`linux-6.18.60-151-src` + `O=build151`，`make -j10 Image.gz modules`，5m18.8s，RC=0，无 error。

### 5.2 模块全量重建（W-INTEG）

- 55 个：34 OOT + 17 ebtables（`ebtbuild151`）+ 4 PON（frontend 3 + xpon 1）。
- 全部 rc=0、无 `undefined!`、vermagic `6.18.60 SMP mod_unload aarch64`；`build151/Module.symvers` 构建前后 **0-diff**。
- 关键件：`en7581_fp.ko d699dd291e5307642c7b65c33ddbb39d1a8f707eb1d49bf944fd470555ea6d29`（含 F2）、`traffic_gen.ko ec08979b245008796ba1c11eec23aee228de978ccc383ea0135038f284723f88`（保持 skb_bin 修复）、`packet_hook.ko 9f697dab73dbe2cbf08d28fb66aa8c9a132f2250c5efd9769872ea28e6ba6ddf`。
- 逐模块清单：`modules/manifest.tsv`（sha256 `9586be77ea1f9ee233712d2424ab69141b7d4f57f4e927bb16f7ae74e172c630`）。

### 5.3 FIT / initrd

- FIT `xg-md-boot82-f1f2.itb` sha256 `0016cab31cd348f2e88d8333177e195c5b4906f9acdbc8d8d324cf3905d2968b`，**124,904,791 B**（基底 = Boot #81 FIT 同一 DTB/ITS 结构）。
- 成员差异 vs Boot #81（`xg-md-boot81-skbfix.itb` `7ba1fb1d…`，124,903,655 B）：
  - kernel：`Image.gz-150 d1c0de6a…` → `Image.gz-151 f2bfb395…`；
  - ramdisk：`initrd-boot81-skbfix.cpio a5ca42a5…` → `initrd-boot82-f1f2.cpio 9a983169…`；
  - fdt：`leds-fix-nvmem.dtb cd34284b…` **不变**（24,213 B）。
- initrd 由 boot73 base 全量重装：1684 成员、576 个 .ko 成员，全部替换为 #151 重建件 / build151 in-tree 件（相对 Boot #81 有 172 个 .ko 成员哈希变化，无新增/删除成员）；加载表 early/late 118/111 B 不变。

## 6. QEMU 预验证（S-5）

- 环境：ax3lab，QEMU 8.2.2 aarch64 virt，`-M virt -cpu cortex-a53 -m 512 -smp 2`；内核 #151 Image 与 #150 Image 各一轮；独立实例，无 AX3 QEMU 触碰。
- 驱动：静态 aarch64 `/init`（`f1test_init.c`）加载 `f1test_module.ko`（dummy netdev，`get_link_ksettings` 回与 F2 相同的固定 10G/full 值，并置 supported bit12 / advertising bit5 / lp bit12 / **bit74** 用于布局校验），随后按官方 net 的调用形状发 `SIOCETHTOOL(0x8946)`：
  1. 5.6 方言：`{cmd=0x4c, nwords=3}`，缓冲 0x80（0x54 之后填 0xaa 哨兵）；
  2. 现代握手：`nwords=0`；
  3. 现代全量：`nwords=4`，缓冲 0x80（0x60 之后哨兵）。
- 结果（console-new/old.log，sha256 `56302970292fd088be74558712642c0a691e470d3990190e20eee8fb2398c6b8`/`2eeb0cb2e6cd633fc479441e6aadc84c970d294b0ddd2472d6580c5321b09954`）：
  - **#151 正向 PASS**：compat `ret=0 nwords=3 cmd=0x4c speed=10000 duplex=1 port=2 autoneg=0 sup0=0x1000 sup2=0x0 adv0=0x20 lp0=0x1000`；sentinel_0x54=OK；F2SEM 10G/full；handshake `nwords=-4 speed=0`；modern `nwords=4 sup2=0x400 adv0=0x20 lp0=0x1000`；sentinel_0x60=OK。
  - **#150 负对照 PASS**：compat `nwords=-4 speed=0 duplex=0`，掩码区保持 `0xaaaaaaaa`（原缺陷签名逐项复现）；modern 路径与 #151 完全一致（回归基线）。
- 复现器源码与 initrd 哈希：`qemu/src/f1test_init.c c79adae3…`、`f1test_module.c 6153b382…`、`initrd-f1test.cpio 796b4a80…`。

## 7. Boot #82 板级验收

- 单飞锁 `work/cli_test_726/.lock` 全程持有；断电 32 s；U-Boot 瞬态 setenv；PHY10 回读门；未 saveenv/无 flash 写。
- FIT `xg-md-boot82-f1f2.itb` `0016cab3…`（124,904,791 B，TFTP 字节一致）；串口日志 `/home/free/xg-040g-md/logs/board/boot82_20261210_235202.log` **78,787 B** sha256 `84657f1d687aea76e68f34a50a5975707e0efa8366cefdbb352f50b209a23eda`。
- 启动健康 **PASS**：banner/Starting kernel 各 1；串口 crash 行 0；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；guest version `#151 SMP Thu Dec 10 23:32:22 CST 2026`；boot 健康 `modules=64`、`dmesg_crash=0`。
- 板账：`BOARD_BOOT_LEDGER.md` 追加 Boot #82（after sha256 `3d198603686d7d33df2f0386f2b8f1a711e7206c23911ecee2571ce492b1711c`）。
- **write-sect 0/0**（`/system resource print`：write-sect-since-reboot=0、write-sect-total=0）。
- 会话末模块 65（期望集 64 个 + 官方用户态按需加载 `traffic_gen`；`portinfo` 载入名为 `portinfo_eth5`，集合完备）；0 dmesg crash。
- 内存门：MemFree 219,644→212,208 kB；MemAvailable 218,540→**211,224 kB**（>96 MB）；SUnreclaim 42,588→**45,664 kB**（Δ **+3,076 kB** < 32 MB）。
- export body diff **0**（主对：settle_4 与 after 文件同哈希 `f38e0ec8…`；重试对亦 0）。

### 7.1 官方 CLI `/interface ethernet monitor <if> once`

| 接口（内核名） | status | rate | full-duplex | 其他 |
|---|---|---|---|---|
| ether2（eth0，GDM1） | link-ok | **10Gbps** | **yes** | supported 空（内部 conduit 无掩码；符合 F2 语义） |
| ether3（eth1，GDM4/2.5G） | link-ok | **1Gbps** | **yes** | auto-negotiation: done；supported/advertising = 100M-half/full、1G-full、2.5G-baseT；link-partner-advertising = 10M/100M/1G |
| lan2（eth2） | link-ok | **1Gbps** | **yes** | tx/rx-flow-control no；phy10 寄存器 |
| lan3（eth3） | link-ok | **1Gbps** | **yes** | phy11 |
| lan4（eth4） | link-ok | **1Gbps** | **yes** | phy12 |
| pon1（eth5） | 无 link（无光） | — | — | monitor 仅回 name（无 status 行）；按预期不显示 rate |

> 说明：`print detail` 中 ether2/lan2-4 的 `advertise=""` 是驱动掩码能力（GDM1 固定无掩码；switch/phy_helper 的 `get_settings` 不发布 link mode），非 F1 ABI 问题；ether3 的 advertise 列表完整证明 5.6 掩码布局被官方 net 正确解析。

## 8. lan2-4 判别测试（协议级 getall）

- 方法：官方 `api` 服务（8728，出厂即启用，未做任何服务启停）上执行协议级请求：`/interface/ethernet/getall`、`/interface/ethernet/print`、`/interface/ethernet/print =stats=`、`.proplist` 变体；捕获原文 `board82/api_getall.json`（sha256 `95e514cb4586c49edf388e8230191e69ab461fa1ebe3db126ea8a068f8ba9058`）。
- **getall / print / print =stats= 三者对 6 个接口各回 6 行数据；lan2/lan3/lan4 每行 67 个属性**，其中统计属性全部在场并有实时值（捕获时刻）：

| 属性 | lan2 | lan3 | lan4 |
|---|---:|---:|---:|
| rx-bytes | 25,102 | 25,168 | 989,429 |
| rx-packet | 153 | 154 | 8,227 |
| rx-unicast | 0 | 0 | 7,330 |
| rx-broadcast | 36 | 36 | 796 |
| rx-65-127 | 42 | 43 | 553 |
| tx-packet | 154 | 153 | 7,447 |
| tx-unicast | 0 | 0 | 7,283 |
| tx-65-127 | 43 | 42 | 429 |
| driver-tx-byte | 12,506 | 12,444 | 6,204,766 |
| rx-drop / rx-fcs-error / tx-collision… | 0 | 0 | 0… |

- 同批捕获中：**ether2 / ether3 各 18 个属性、pon1 29 个属性，均不含任何 `rx-*`/`tx-*` 统计属性**（与 CLI `print stats` 三列空白一致）。
- `.proplist=name,rate,full-duplex` 只回 `name`：Rate/Full Duplex 不是对象 getall 属性，而由 monitor/status 数据路径提供（本波已在 CLI monitor 修复并验证）。
- **判别结论**：lan2-4 的 Rx/Tx 统计字段在 net 对象模型/协议层完全可服务且带值（CLI `print stats` 与 API getall 同源同值）。WinBox 若仍显示空白，残差在 WinBox 客户端取数请求形状/渲染层（例如按字段 id 请求时未请求/getall 后未渲染），**不构成内核或 net 契约缺陷**；本波按“数据在场 = 契约满足，显示异常记为客户端残差”闭环。
- F3 交叉印证：ether2/ether3/pon1 在 getall 中连统计属性名都没有 → 非 GSW 口无统计源是官方对象模型的结构性限制（§4）。

## 9. 验收门与遗留

| 门 | 结果 |
|---|---|
| F1 回退验证 + 5.6 布局逐字节 | **PASS**（patch 正/反 apply 逐字节；0x54/bit74 掩码；compiletime_assert） |
| QEMU 正 + 负 | **PASS** |
| Boot #82 CLI Rate/Duplex | **PASS**（ether2 10G/full；ether3/lan2/lan3/lan4 1G/full；pon1 无光） |
| F3 判定 | **PASS（REA 证据；无通道）** |
| lan2-4 判别测试 | **PASS（API 层数据在场；WinBox 残差 = 客户端）** |
| export diff 0 / write-sect 0 / 内存门 | **PASS**（0；0/0；ΔSUnreclaim +3,076 kB） |
| 内核 config delta | 0（`.config` 与 #150 逐字节相同） |
| 模块 64+、0 crash | **PASS**（boot 健康 64；会话末 65；0 串口/dmesg crash） |

遗留（诚实挂账）：
- F3：非 GSW 口统计按官方模型限制记录；若用户要求超出官方奇偶，需另行授权并设计 net 侧消费（本波不做）。
- lan2-4 的 `advertise`/`supported` 掩码为空：switch/phy_helper 的 `get_settings` 不发布 link mode（官方同源行为）；本波验收字段为 Rate/Full Duplex，已修复。
- pon1 无光无 link：monitor 仅显示 name；与 F1/F2 无关。
- WinBox 空白（若仍存在）：客户端取数/渲染层残差；协议级证据见 §8。

## 10. 证据与哈希

- 本报告 sha256 见 `$S/SHA256SUMS.iface_status_fix_20261210`。
- 目录：`$W/{patches,kernel,modules,fit,qemu,board82,rea,logs}`；板级证据 `$W/board82/{transcripts,exports,api_getall.json}`。
- 关键哈希见各节；完整清单见 `SHA256SUMS.iface_status_fix_20261210`。
