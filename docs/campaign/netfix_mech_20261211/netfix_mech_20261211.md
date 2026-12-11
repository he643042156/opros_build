# XG-040G-MD NETFIX 机械批报告（XG040G-NETFIX-MECH）

- 文档 ID：`XG040G-NETFIX-MECH`
- 日期：2026-12-11（CST）
- 角色：NETFIX 战役机械批子 agent（mainline 源码 / 内核配置 / 加载路径管道）；**0 次板卡操作、未 commit**
- 治理：S-15（`AGENT_RULES.md` sha256 `0ef4050df078bf2f2784d9995d41834b960eadc510d4838288ddc0911c6dfcc7`；
  seed-REA 数据面缺口一律全修，R-02 仅用于优先级）；R-01/R-10（官方二进制为准、证据可溯源）；
  S-2（中文交付）；S-5（QEMU 预验证）
- 上游依据：`net_seed_rea_20261211.md`（sha256 `163fc785ff8e4f87704ae401c3155cff9028a71e530389e0390c0fe810dd773b`）
- 交付根 `$V = .../staging/wp12/pon_campaign/netfix_mech_20261211`

---

## 0. 结论（先行）

**总判定：PASS（内核契约面 5/5 闭合）**。CLI 枚举面两项诚实 PARTIAL（`xt_helper`、`ip6t_NPT`
官方 console 未暴露，按“kernel-level load+register = gate”口径闭合）；GDM ethtool 为
`PARTIAL-by-design`（pause 已按真实能力实现，FEC/EEPROM/self-test 诚实缺失；eth0/eth1/eth5
显示需 EN7581 真机）。

| # | 台账 ID | 判定 | 一句话证据 |
|---|---|---|---|
| 1 | `XG040G-NET-QDISC-CODEL` | **PASS** | 内核 #153 `NET_SCH_CODEL=m`；新 `sch_codel.ko`（`ed068090…`）按官方路径入 initrd；QEMU 官方 CLI `kind=codel` + 简单队列 → net 经 libumsg 加载成功（polled=1）；pre-fix initrd 负控制 loaded=0 |
| 2 | `XG040G-NET-QDISC-CAKE-PATH` | **PASS** | chroot 内相对别名 `kernel/net/sched/sch_cake.ko -> ../../../net/sched/sch_cake.ko`；官方 CLI `kind=cake` 简单队列 → `sch_cake` polled=1；负控制 0 |
| 3 | `XG040G-NET-XT-ABSENT` | **PASS（2 项 CLI + 2 项 kernel-gate）** | `xt_tcpmss`：CLI `tcp-mss=` match → loaded=1 且 `tcpmss` 注册；`xt_realm`：CLI `chain=postrouting realm=1` → loaded=1 且 `realm` 注册；`xt_helper`、`ip6t_NPT`：console 未暴露，内核 `insmod rc=0` + match/target 注册（`helper`；`DNPT`/`SNPT`） |
| 4 | `XG040G-NET-XT-EBT-ALIAS` + `XG040G-NET-XT-MAC-PATH` | **PASS（含 S-13 更正）** | 官方 CLI 桥过滤规则 → net 经 chroot 路径加载 **14/14** ebt 匹配模块；`xt_mac`：CLI `src-mac-address` 规则 → loaded=1 且 `mac` 注册。seed E12 对 ebt 的根命名空间判定为假阴性（详见 §2/§3.4） |
| 5 | `XG040G-NET-ETHTOOL-GDM-SUBSET` | **PARTIAL-by-design** | `en7581_fp` 新增 GDM pause ethtool：eth0 固定链路契约只读上报、eth1 经 phylink 读写、eth5 缺失；FEC/EEPROM/self-test 诚实缺失；新 `.ko` `6f9c859f…` QEMU 加载 PASS；屏幕显示待真机 |

**并行边界**：厂商私有件（`xt_ein/ipt_psd/ulog/snif`）、`wglog` genl、`0x894d` 由并行 REA 波负责，
本波未触碰。

---

## 1. 基线与方法

| 项 | 值 |
|---|---|
| 内核基线 | #152 = build151 `Image.gz c6f9ccf7…`（MFC 双接受）；`.config` = k150 `ebc22197…` |
| 本波内核 | **#153** = #152 源码 + 5 符号配置并集；`Image.gz c898f270…`（§4） |
| 官方 net | sha256 `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`（seed REA 同 sha） |
| 官方模块树 | `work/rootfs/lib/modules/5.6.3/…`（真实文件，精确路径；见 `evidence/official_rootfs_module_evidence.txt`） |
| 本波镜像 | 基础 = Boot #84 ramdisk `b26895c7…`（108,028,640 B）；netfix initrd `6a3c763a…`（108,391,544 B） |
| QEMU 环境 | `qemu-system-aarch64 8.2.2`，kernel #153 + netfix initrd，官方 7.26beta7 userspace（chroot loader），SSH `admin/1`（QEMU 专域，不落盘） |
| 工具链 | `aarch64-openwrt-linux-musl-gcc 14.4.0`（toolchain-15f71509c9），`KBUILD_BUILD_VERSION=153` |

方法链：seed REA 的 T1/T2 表（`0x1d2a58`/`0x1d2cb0`）→ 官方 rootfs 精确路径核对 →
`compat_init.c` 执行上下文核对（chroot `/ros`）→ 内核 #153 配置并集与模块构建 →
可复现 initrd 装配（全哈希钉死）→ QEMU 官方 CLI 正例 + pre-fix initrd 负控制。

---

## 2. 加载路径机制裁定（item 2/4 的前置结论）

**裁定：官方机制 = libumsg 按 net T2 表构造 `/lib/modules/<uname>/<path>` 并 insmod；
官方 rootfs 以精确路径放真实 .ko；官方无 `/sbin/modprobe`、无 modprobe 用 `modules.dep`。
我方服务进程 chroot 到 `/ros`，故 net 的有效路径是 `/ros/lib/modules/6.18.60/<path>`。
修复 = 精确路径放置（+既有根命名空间别名），不引入 modprobe、不跑 depmod。**

证据（全文 `$V/evidence/load_path_mechanism_decision.md`，原始件
`evidence/official_rootfs_module_evidence.txt`）：

1. **官方 rootfs**：`kernel/net/sched/sch_codel.ko`、`sch_cake.ko`、`ebt_ip.ko`、`xt_mac.ko`、
   `xt_tcpmss.ko`、`xt_helper.ko`、`xt_realm.ko`、`ip6t_NPT.ko` 均在 `/lib/modules/5.6.3/<官方路径>`
   为真实文件；`/sbin/modprobe`、`/bin/modprobe`、`/lib/modules/5.6.3/modules.dep` **不存在**
   （仅有 `modules.dep.system` 提示件）。
2. **net 侧**（seed REA）：T1 模块组 + T2 路径表 + `FUN_0002d9a8` 装载器 → libumsg
   （`lib__libumsg.so/0x52c40.c`、`0x52a6c.c`）构造 `/lib/modules/<release>/<path>`。
3. **执行上下文**（决定性）：`build/compat/compat_init.c:3272` `chroot("/ros")` 后才 exec
   `/nova/bin/loader`；QEMU 运行态实测 `net` pid 752 的 `/proc/752/root -> /ros`。
4. **由此更正 seed E12**：seed 以 initramfs 根命名空间解析 `/lib/modules/...`，把 14 个 ebt 匹配
   模块判为 NO；在 /ros 命名空间下 `ros/lib/modules/6.18.60/kernel/net/bridge/netfilter/ebt_*.ko`
   本来就是真实文件。QEMU 官方 CLI 桥过滤规则实测 14/14 加载，**该判定被推翻**（S-13 先例，
   与 GSTATS 同类）。根命名空间别名仍按字面缺口补齐（预 chroot 消费者/belt-and-braces）。

---

## 3. 逐项实现与证据

### 3.1 item 1 — `XG040G-NET-QDISC-CODEL`（PASS）

- 配置：`CONFIG_NET_SCH_CODEL=m`（原 n）；`CONFIG_NET_SCH_FQ_CODEL=y` 保持（内置已覆盖）。
- 构建：`build152/net/sched/sch_codel.ko`，sha256 `ed068090fd25bcd5e716f17c9f3f819e840c63ce832d7e8346119ffe82a1f298`，
  129,368 B，vermagic `6.18.60 SMP mod_unload aarch64`。
- 放置：`ros/lib/modules/6.18.60/kernel/net/sched/sch_codel.ko`（真实文件）+
  `lib/modules/6.18.60/kernel/net/sched/sch_codel.ko`（根别名 → `/ros/…`）。
- QEMU：官方 CLI `/queue type add … kind=codel` + `/queue simple add … queue=nf-type/nf-type`
  （add-only 不触发 qdisc 安装，必须由实际队列消费）；net 异步加载后 `sch_codel` 在
  `/proc/modules` = 1（`evidence/qemu/t1b_codel_cli.txt`）。
- 负控制：pre-fix Boot #84 initrd 同操作 CLI 均 rc=0（net 忽略 insmod ENOENT），但模块 loaded=0
  （`evidence/qemu/n1_codel.txt`）。

### 3.2 item 2 — `XG040G-NET-QDISC-CAKE-PATH`（PASS）

- 原状：仅 `ros/lib/modules/6.18.60/net/sched/sch_cake.ko`；net 请求 `kernel/net/sched/sch_cake.ko`。
- 修复（chroot 命名空间）：相对符号链接
  `ros/lib/modules/6.18.60/kernel/net/sched/sch_cake.ko -> ../../../net/sched/sch_cake.ko`
  （相对目标在 chroot 与根两个命名空间均正确）；根别名指向同一真实文件。
- 未重编译 sch_cake（`NET_SCH_CAKE=m` 配置上下文零变化；Boot #84 件 `8a53999b…` 与
  #153 build `2bfbe94e…` 同源同配置，选用已部署件，最小改动）。
- QEMU：官方 CLI `kind=cake` 简单队列 → `sch_cake` polled=1（`t2b_cake_cli.txt`）；负控制 loaded=0。

### 3.3 item 3 — `XG040G-NET-XT-ABSENT`（PASS；子判定 2 CLI + 2 kernel-gate）

| 模块 | 符号 | 构建 sha256 / B | 官方请求路径 | 驱动方式 |
|---|---|---|---|---|
| `xt_tcpmss`（**match**；target `xt_TCPMSS` 为内置 y） | `NETFILTER_XT_MATCH_TCPMSS=m` | `0705b02b5edd37d64caefa53daa80a5ca12637ca5d50d318bd7f1a1b51e791b0` / 52,032 | `kernel/net/netfilter/xt_tcpmss.ko` | 官方 CLI `/ip firewall mangle add chain=prerouting protocol=tcp tcp-mss=1400-1500 action=accept` → loaded=1、`tcpmss` 注册（`t3a2_tcpmss_cli.txt`） |
| `xt_helper` | `NETFILTER_XT_MATCH_HELPER=m` | `bb1ef412a6e3bf064f330c49d7144f684da74d0459038025548ed2c375c8ca93` / 55,368 | `kernel/net/netfilter/xt_helper.ko` | console 无 `helper` matcher（`bad parameter helper`）→ kernel gate：`insmod rc=0`、`helper` 注册、`rmmod` 复原（`t3c_helper_gate.txt`） |
| `xt_realm` | `NETFILTER_XT_MATCH_REALM=m` | `800d28be73625feeff98997667581c7688578c896d4c809f0ae5ac2904a8fbd2` / 47,200 | `kernel/net/netfilter/xt_realm.ko` | 官方 CLI `/ip firewall mangle add chain=postrouting realm=1 action=accept` → loaded=1、`realm` 注册（`t3b2_realm_cli.txt`；prerouting 被 RouterOS 拒绝，属官方语义） |
| `ip6t_NPT` | `IP6_NF_TARGET_NPT=m` | `df0833e8819a45f6edb1a4bacbd83d108b76b93561d49e54c078c3a8101d200a` / 70,424 | `kernel/net/ipv6/netfilter/ip6t_NPT.ko` | console 无 NPT action（`action=snpt` 语法错）→ kernel gate：`insmod rc=0`、`DNPT`/`SNPT` target 注册（`t3d_npt_gate.txt`） |

- 全部精确路径放置于 `ros/lib/modules/6.18.60/kernel/…` + 根别名。
- 诚实边界：`xt_helper`/`ip6t_NPT` 的官方 CLI 枚举面不可驱动；按任务口径以
  “kernel-level load+register = gate（同 sch_rate 先例）”闭合，子判定记为 PARTIAL-CLI。

### 3.4 item 4 — `XG040G-NET-XT-EBT-ALIAS`（14）与 `XG040G-NET-XT-MAC-PATH`（PASS）

- **14×ebt 匹配**（`ebt_802_3/arp/arpreply/dnat/ip/ip6/limit/mark/mark_m/pkttype/redirect/snat/stp/vlan`）：
  - 更正：chroot 命名空间内 `ros/lib/modules/6.18.60/kernel/net/bridge/netfilter/ebt_*.ko`
    已是真实文件（Boot #84 即如此）；seed E12 的“必然 ENOENT”是根命名空间假阴性。
  - QEMU 官方 CLI：`/interface bridge add` + `/interface bridge filter add chain=input
    mac-protocol=ip ip-protocol=6 action=accept` → net 加载 **14/14**（`t4c_ebt_cli.txt`）。
  - 按字面缺口仍补根命名空间别名 `lib/modules/6.18.60/kernel/net/bridge/netfilter/ebt_*.ko
    -> /ros/…`（预 chroot 消费者/一致性；不复制字节）。
- **xt_mac**：真缺口——chroot 内仅 `net/netfilter/xt_mac.ko`，net 请求
  `kernel/net/netfilter/xt_mac.ko`。修复：相对链接
  `ros/.../kernel/net/netfilter/xt_mac.ko -> ../../../net/netfilter/xt_mac.ko` + 根别名。
  QEMU 官方 CLI `/ip firewall filter add chain=input src-mac-address=…` → loaded=1、`mac` 注册
  （`t4b2_mac_cli.txt`）。
- 未引入 modprobe、未运行 depmod；`modules.dep`/`modules.dep.system` 仅按 LED 波惯例追加
  提示行（信息性；装配日志 `evidence/initrd_assembly.log`）。
- 负控制（pre-fix initrd）：ebt 14/14 仍加载（`n4_ebt.txt`）——证明 ebt 的“缺口”是命名空间
  判定问题而非供给问题；codel/cake/tcpmss 则 loaded=0（n1/n2/n3），证明修复因果。

### 3.5 item 5 — `XG040G-NET-ETHTOOL-GDM-SUBSET`（PARTIAL-by-design）

实现（`opros_dev/modules/en7581_fp/en7581_dp.c`，补丁
`patches/0001-netfix-gdm-pause-ethtool.patch`，sha256 `fc86d7c9…`，正/反 round-trip 逐字节）：

- **eth0（GDM1，内部 10G 交换机导管）**：`get_pauseparam` 上报 DTS 固定链路契约
  （`speed=10000, full-duplex, pause`；同一契约见 GSW CPU 口 fixed-link）：`autoneg=0,
  rx_pause=1, tx_pause=1`；无 `set_pauseparam`（固定链路不可协商，诚实地 `EOPNOTSUPP`）。
- **eth1（GDM4，EN8811H，2500base-x）**：`get_pauseparam`/`set_pauseparam` 转发
  `phylink_ethtool_get/set_pauseparam`；EN8811H 2.5GBASE-T AN 解析 pause（驱动
  `phy_resolve_aneg_pause`，且 `RATE_MATCH_PAUSE` 依赖 pause 做限速匹配），是真实能力。
- **eth5（GDM2/PON）**：无 pause 语义，回调保持缺失（`EOPNOTSUPP`）。
- **FEC/EEPROM/self-test：诚实缺失**（不注册回调）：2500BASE-X/1G GDM 链路无 MAC FEC
  （6.18 phylink 亦无 FEC helper）；GDM MAC 无 EEPROM（SFP EEPROM 挂在 switch 口
  eth2..eth4，由已冻结 `switch_port` ethtool_ops 覆盖）；无 MAC self-test 引擎。
  依据：PONWRT 参考驱动 `ros-kernel/linux-6.18.60/drivers/net/ethernet/airoha/airoha_eth.c`
  的 ethtool_ops 仅 drvinfo/link/ksettings（L4381-4386）；DTS GDM1 fixed-link pause、
  GDM4 phylink 到 EN8811H（`en7581-xg-040g-md-fp.dts`）。
- 构建：`en7581_fp.ko` sha256 `6f9c859f92d5cdc8037926d6a99c8a924a3ed79e064376a1c4e07643a70056f8`，
  1,651,056 B，vermagic `6.18.60 SMP mod_unload aarch64`，depends `switch,packet_hook,phy_helper`；
  `Module.symvers` 构建前后零差异（`d2af9a22…`）。
- QEMU gate：模块加载成功（`en7581_fp: loaded (switch_type id 51)`），initrd 内 sha 匹配
  （`t5_gdm_ethtool_gate.txt`）；**eth0/eth1/eth5 的 ethtool 显示需 EN7581 真机** →
  `PARTIAL-by-design`，真机显示留给未来协调 boot。

---

## 4. 内核 #153 身份与 ABI

| 项 | 值 |
|---|---|
| 口径 | #153 = #152 源码 + `kernel/config/xg-040g-md-realdev-k153.config` + `kernel/patches/0015-netfix-config-union.patch`（源码零改动） |
| 配置 delta | 5 符号：`NET_SCH_CODEL=m`、`NETFILTER_XT_MATCH_TCPMSS=m`、`NETFILTER_XT_MATCH_HELPER=m`、`NETFILTER_XT_MATCH_REALM=m`、`IP6_NF_TARGET_NPT=m`（`NET_SCH_FQ_CODEL=y`、`NET_SCH_CAKE=m` 无 delta） |
| `.config` | sha256 `8f29086d060c9d344bd19fc7f9e16294963c2e05920036fd2570cdb86c1a9150` |
| 补丁 0015 | sha256 `17f01c7dd9beb9af21a593dd7166efd0d0d8ade17b1fa24f34561ec270d3e3f5`；应用到 k150 副本逐字节得 k153（`8f29086d…`），`patch -R` 恢复 `ebc22197…` |
| `Image.gz` | sha256 `c898f2708ffc36f0dbc771f2bbb960f26c48ba77b712b3fa48f087ba4c5f3821` / 17,092,557 B |
| `Image` | sha256 `25eb3e1223b5d15b8b924a19a29674096c3f3146e114ff760b92ca62eb927ae1` |
| `vmlinux` | sha256 `f2bc4e15e0c06a518f43b16f3b0a9e3056ba9964ad8277efe1991179a4be4f55` |
| `System.map` | sha256 `43d5d9669072f63ecfb7597b718e6fbc1e053cb1774ef3f87de77a4b26ee2fb0` |
| `Module.symvers` | sha256 `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530`（**零变化**；与 #150/#151/#152 逐字节相同 → 既有 65 模块 OOT 集 CRC 兼容） |
| banner | `#153 SMP Fri Dec 11 17:02:02 CST 2026`（`KBUILD_BUILD_VERSION=153`） |
| 构建目录 | `work/kernel149/build152`（源码 `linux-6.18.60-151-src`，含 0012 MFC 补丁） |

> ABI 说明：本波仅新增 =m 模块，不改任何 built-in 结构/导出；`Module.symvers` 与 #152
> 逐字节相同，netns/ABI 无变化。新增模块自身不导出符号。

`PATCHES.md` 已追加 §8 记录本内核（`kernel/PATCHES.md` sha256 `70866057…`，追加时 flock）。

---

## 5. 模块集与 initrd 装配

- 可复现装配脚本：`build/assemble_netfix.py`（输入/输出/每个 .ko 全哈希钉死；
  base = Boot #84 ramdisk `b26895c7…`）。
- 输出：`initrd/initrd-netfix-k153.cpio`，sha256
  `6a3c763abc58e6a9210917c2a3b47c3554b9d71b686199f48a1ad0dc94820290` / 108,391,544 B /
  1,727 entries（+29）；重复运行逐字节一致（`evidence/initrd_assembly.log`）。
- 放置表：`evidence/module_placements.tsv`（每模块：net 请求路径 /ros 真实路径/链接目标 /
  内容 sha16 / pre-fix 状态）。
- 路径可达性：`evidence/netfix_reachability.txt`（125 条 net .ko 请求，chroot 与根双命名空间）；
  chroot-unreachable 72 = 42 条内置覆盖（`x_tables`/`iptable_*`/`nf_nat` 等，insmod 失败无害）
  + 厂商私有/本波外件（`xt_ein`、`ipt_psd`、ulog/snif 家族等）+ 其他平台件；本波 7 条目标路径
  （codel/cake/tcpmss/helper/realm/NPT/mac）与 14 ebt 全部 `ros:YES root:YES`。

---

## 6. QEMU 全栈验证（官方 CLI）

实例：kernel #153 + netfix initrd，`qemu-system-aarch64 8.2.2 -M virt -cpu cortex-a53 -m 2048
-smp 2`；官方 userspace 经 `compat_init` chroot `/ros` 启动；SSH `admin/1`（QEMU 专域）。
日志：`evidence/qemu/console-netfix.log`（sha256 见 SHA256SUMS）。

| 测试 | 结果 | 关键量 |
|---|---|---|
| t0 启动/命名空间 | PASS | `#153`；net pid 752；`/proc/752/root -> /ros`；基线 codel/cake/xt_*/ebt_ip 全 0 |
| t1b CoDel（CLI） | PASS | type add rc=0、simple queue rc=0、`sch_codel` before 0 → polled 1 |
| t2b CAKE（CLI） | PASS | type add rc=0、simple queue rc=0、`sch_cake` before 0 → polled 1 |
| t3a2 tcpmss（CLI） | PASS | `tcp-mss=1400-1500` rule rc=0；`xt_tcpmss` polled 1；`tcpmss` match 注册 |
| t3b2 realm（CLI） | PASS | `chain=postrouting realm=1` rc=0；`xt_realm` polled 1；`realm` 注册 |
| t3c helper（kernel gate） | PASS | `insmod rc=0`；模块 1；`helper` match 注册；`rmmod` 复原 |
| t3d ip6t_NPT（kernel gate） | PASS | `insmod rc=0`；`DNPT`/`SNPT` target 注册；CLI `action=snpt` 语法错（如实记录） |
| t4b2 xt_mac（CLI） | PASS | `src-mac-address` rule rc=0；`xt_mac` before 0 → polled 1；`mac` 注册 |
| t4c ebt 14（CLI） | PASS | 桥过滤规则 rc=0；ebt 模块 **14/14**（`ebt_802_3…ebt_vlan`） |
| t5 en7581_fp gate | PASS | 模块加载（switch_type id 51）；initrd 内 sha `6f9c859f…` 匹配 |

负控制（同 kernel #153 + **pre-fix** Boot #84 initrd，`evidence/qemu/console-netfixneg.log`）：

| 测试 | 结果 | 关键量 |
|---|---|---|
| n1 CoDel | PASS（预期失败面） | CLI 接受但模块 loaded=0 |
| n2 CAKE | PASS（预期失败面） | CLI 接受但模块 loaded=0 |
| n3 tcpmss | PASS（预期失败面） | CLI 接受但模块 loaded=0 |
| n4 ebt | PASS（S-13 更正） | pre-fix 即 14/14 加载 → ebt 缺口为根命名空间假阴性 |

测量学注意：首轮脚本（`netfix_cli*.py` v1/v2）在“配置删除后 net 立即卸载模块组”与异步加载上
出现假 FAIL；第 3 轮（`netfix_cli3.py`）改为“配置存续期间轮询 /proc/modules”后全部通过。
两轮原始记录均保留（t1_codel/t2_cake/t3a_tcpmss 等 v2 件）以满足 R-10。

---

## 7. 诚实边界与续点

1. **GDM ethtool（item 5）**：QEMU virt 无 EN7581 GDM 硬件，eth0/eth1/eth5 的 pause/FEC
   显示与 `/interface ethernet monitor` 行为需真机协调 boot；本波只证模块加载与符号绑定。
   FEC/EEPROM/self-test 的“缺失”判定基于 PONWRT 参考驱动 + DTS + 无对应 MAC 引擎；
   官方 5.6.3 vmlinux 内置 EN7581 驱动的逐回调对照仍是续点（未在本波做，避免超出机械批范围）。
2. **xt_helper / ip6t_NPT**：console `.mem` 未暴露 matcher/action；内核加载+注册已闭合。
3. **eBt 14 的“别名”**：功能可达性在 chroot 下原本成立；根别名是为字面缺口/预 chroot 消费者
   补齐。若后续 boot 采用不同 chroot 布局，需重新核对 `compat_init` 的 chroot 目标。
4. **modules.dep**：未重新生成（官方无 modprobe）；追加行仅供信息，不作为加载路径依据。
5. **/pckg 叠加**：运行时 mtd rootfs 是否提供 6.18.60 模块树未在本波取证（同 seed 边界）。
6. 配置并集不改 built-in ABI；但任何后续 `=y`/结构变更仍须重验 `Module.symvers` 与 OOT 集
   （本波已证零变化）。

---

## 8. 交付物、台账与 R-08

### 8.1 交付物（`$V`）

| 文件 | 说明 |
|---|---|
| `netfix_mech_20261211.md` | 本报告 |
| `artifacts/` | 新 `.ko`（5 个 in-tree + `en7581_fp.ko`）、`Image.gz-153`、`Module.symvers-153` |
| `patches/0001-netfix-gdm-pause-ethtool.patch` | 模块源码补丁（正/反逐字节） |
| `patches/0015-netfix-config-union.patch` | 内核配置并集补丁（k150→k153） |
| `kernel-config-k153.config` | #153 全量配置（= `opros_dev/kernel/config/xg-040g-md-realdev-k153.config`） |
| `build/assemble_netfix.py`、`build/build_kernel153.log`、`build/build_en7581_fp_netfix.log` | 可复现构建/装配 |
| `initrd/initrd-netfix-k153.cpio` | netfix 全栈 initrd（`6a3c763a…`） |
| `qemu/` | 正/负控制启停脚本与 CLI 驱动 |
| `evidence/` | 机制裁定、官方 rootfs 证据、放置表、可达性、QEMU transcripts/console |
| `SHA256SUMS` | 全部交付件哈希 |

仓库落盘（未 commit）：`opros_dev/kernel/config/xg-040g-md-realdev-k153.config`、
`opros_dev/kernel/patches/0015-netfix-config-union.patch`、
`opros_dev/modules/en7581_fp/en7581_dp.c`（+ `patches/0001-netfix-gdm-pause-ethtool.patch`）、
`opros_dev/kernel/PATCHES.md` §8；`opros_build/docs/campaign/netfix_mech_20261211/`（报告副本）。

### 8.2 台账行

`XG040G-NETFIX-MECH`（append-only，flock CAMPAIGN `docs/campaign/ledger/results.jsonl`）；
状态 PASS；note 内嵌逐项子判定（见 §0 表）；ops=0；failures=[]。

### 8.3 R-08 镜像

`E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod\en7581_fp\` 从服务器规范源
`opros_dev/modules/en7581_fp` 整树同步：33 个文件逐文件 SHA-256 零差异
（`en7581_dp.c` = `fefa62b9…`，即本波修改后）；无 `.o/.ko/.cmd/.mod/.mod.c` 构建产物。
镜像内 6 个历史 `wp12c*` 补丁文件早于本波存在、服务器规范树无对应件，未动（历史遗留，已记录）。

---

## 附录 A：复现关键命令

```bash
# 内核 #153
cp <repo>/kernel/config/xg-040g-md-realdev-k150.config <O>/.config
patch -p1 -d <repo> < <repo>/kernel/patches/0015-netfix-config-union.patch   # 生成 k153 内容
make -C <src> O=<O> ARCH=arm64 CROSS_COMPILE=aarch64-openwrt-linux-musl- \
     -j12 KBUILD_BUILD_VERSION=153 Image.gz modules
# initrd
python3 $V/build/assemble_netfix.py
# QEMU（正/负）
$V/qemu/run_netfix_qemu.sh start   # 37484/37492
$V/qemu/netfix_cli3.py
$V/qemu/run_netfix_neg.sh start    # 37584/37592, pre-fix initrd
$V/qemu/netfix_negctl.py
```

## 附录 B：配置 delta（5 行）

```
CONFIG_NETFILTER_XT_MATCH_HELPER=m      # was: not set
CONFIG_NETFILTER_XT_MATCH_REALM=m       # was: not set
CONFIG_NETFILTER_XT_MATCH_TCPMSS=m      # was: not set
CONFIG_IP6_NF_TARGET_NPT=m              # was: not set
CONFIG_NET_SCH_CODEL=m                  # was: not set
```
