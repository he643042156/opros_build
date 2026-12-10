# GAP-FIX W-INTEG 集成报告 — 内核 #150 / 全模块重建 / FIT #74 / QEMU 全回归 / Boot #74–#75（2026-12-10）

- 波次：W-INTEG（GAP-FIX 战役最终集成波，批次 3）
- 项目：XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60
- 服务器工作根：`/home/free/xg-040g-md/fwdfast_rea`
- 集成目录：`work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work/`
- 规则：R-01（REA-first/官方二进制为准）、R-02（必要并集）、R-03/S-1、R-06（单飞）、R-08（镜像）、R-09（不推送）、S-2、S-4/S-6（RAM-only）、S-5（QEMU 先验）、S-7 五步、S-10（未知先 REA）
- 交付语言：中文（S-2）；本波由子 agent 执行，主 agent 验收。

---

## 0. 结论摘要

| 项 | 结果 |
|---|---|
| 内核 #150 | PASS：`#149 源码 + 0007–0010 + R-02 配置并集`；banner `#150 SMP Thu Dec 10 18:27:02 CST 2026`；`Image.gz` `d1c0de6a…`（17,088,567 B）；`Module.symvers` `d2af9a22…`（与 #150 首建一致） |
| acct 默认值 REA 裁决 | **官方 7.26beta7 默认 = 1**：`nf_conntrack_acct_pernet_init@0x66dec0` 从 VA `0xa0ec14` 读 1 字节（=0x01）写入 `net->ct.sysctl_acct`（net+0xcc8）；已按 R-01 镜像为 1（补丁 0010） |
| ABI 发现 | `CONFIG_NF_CONNTRACK_PPTP=m` select `NF_CT_PROTO_GRE=y` → `struct nf_ip_net` 增 `nf_gre_net` → `sizeof(netns_ct)` 128→152 B、`offsetof(struct net,gen)` 3032→3056；**#149 构建的 OOT 模块全部失效，必须重建**（本波已全量重建） |
| 模块全量重建 | PASS：34 个 OOT（含 G01 packet_hook、IGMP bridge2、portinfo、en7581_fp 等）+ 17 个 ebtables 家族（config-off 外部构建）+ 4 个 PON 模块；66 个 in-tree 模块按 build150 替换；34/34 OOT rc=0、0 unknown-symbol、vermagic 全部 `6.18.60 SMP mod_unload aarch64`；`build150/Module.symvers` 构建前后 0-diff |
| 加载表工程 | PASS：compat_init 每表 256 B + **U-Boot `CONFIG_SYS_CBSIZE=1024`** 双约束下，采用无扩展名别名 `/1…/60`（early 118 B / late 111 B，bootargs 892 B，setenv 行 910 B<1024）；板级 60 个别名全部 insmod，0 失败（`/proc/modules`=64） |
| initrd / FIT #74 | 生产 initrd `3f422bfb…`（107,775,488 B）；测试 initrd `503d75f4…`；FIT `xg-md-boot74-gapfix.itb` `0d564a52…`（124,890,055 B）；webfig 使用 **JG v18** 三件套（gz `f0e115b4…`/info `c14510dd…`/decompressed `a9871cdf…`）；官方用户态资产逐字节不变 |
| QEMU 全回归（S-5） | PASS：**24 PASS / 0 FAIL / 1 PENDING-CREDENTIALS**（官方 CLI 隧道门；`QEMU_ROS_PASSWORD` 未提供） |
| 板级 Boot | **#74**：功能全绿（banner #150、64 模块、PON 三标记、0 crash；gap 机器门见 §6），但 xg_boot.sh 的“26 模块基线”死阈值判 FAIL（工具阈值误报）；**#75**：同 FIT 重跑，`--expect-modules 64`，脚本判定 **PASS**（modules=64、dmesg_crash=0、ping 3/3、TCP 8291 OPEN、provider fix13）。两 boot 证据均保留 |
| 逐缺口 G01–G20 | 20/20 全部 PASS（模块/QEMU/板级机器门）；官方 CLI/WinBox 业务门按凭据缺失如实 PENDING-CREDENTIALS（§7） |
| 提交 | opros_dev / opros_fwdfast / opros_build 三仓提交完成（§10），**未 push**（R-09） |

---

## 1. 内核 #150（S-7 ①/②）

### 1.1 构建口径

- 源码树：`work/kernel149/linux-6.18.60-150-src`（由 #149 源树复制）；objtree `work/kernel149/build150`。
- 工具链：`/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl`
  （`toolchain-15f71509c9`，与 #149 现行 `.config` 的 `CONFIG_CC_VERSION_TEXT` 一致；不用另一份 `0336f60730`）。
- 应用顺序（每步 S-1 证据已在波次报告中）：
  1. `0007-roscompat-arpn-pneigh.patch`（W-PROV，G17；`9721af8b…`）
  2. `0008-rhlp-auto-helper-assign.patch`（R-HLP；`2c4f3916…`，5 文件 +152/−21）
  3. `0009-appmark-destroy-conntrack-hook.patch`（W-G02；`93d2445a…`）
  4. `0010-acct-default-official-parity.patch`（本波 REA 裁决；`1d057b64…`）
- 配置并集（R-02，相对 #149 仅 23 行变化 = 14 直写 + 9 隐含）：
  `NET_SCH_SFQ=m`、`NET_SCH_RED=m`、`# NET_SCH_DEFAULT is not set`（官方默认 pfifo_fast 对齐）、
  `NETFILTER_XT_TARGET_REDIRECT=m`、`NETFILTER_XT_TARGET_NETMAP=m`、
  `NETFILTER_XT_MATCH_CONNBYTES/STATISTIC/STRING=m`、
  `NF_CONNTRACK_{FTP,IRC,SIP,TFTP,PPTP,H323}=m`；
  隐含 `NF_NAT_{FTP,IRC,SIP,TFTP,PPTP,H323}=m`、`NF_CT_PROTO_GRE=y`、`TEXTSEARCH_{KMP,BM,FSM}=m`。
  逐行 diff 已核：无其他变化（`build149/.config` vs `build150/.config`）。

### 1.2 `nf_conntrack_acct` 默认值 REA 裁决（R-01）

- 官方镜像：`work/kernel726/Image726.elf` sha256 `2c79f464…`（arm64，链接基址 0x1000）。
- 方法：REA 字符串搜索 `nf_conntrack_acct`@`0x904bb0`；Ghidra 对数据指针采用“未应用重定位”语义，
  指针扫描无果 → 改走调用链：REA 反编译 `nf_conntrack_init_net`（入口 `0x666b28`，
  pseudocode `FUN_00666a68`，evidence `ev_5b926e72…`）得到 pernet init 调用序列；
  逐项排除 `0x668d00`（expect init，`net+0xc54=0`，REA 反编译 evidence `ev_d4d56ea6…`），
  定位 `nf_conntrack_acct_pernet_init = 0x66dec0`。
- 指令（REA 调用链 + objdump 交叉核对，R-07d）：
  `adrp x1,0xa0e000; ldrb w1,[x1,#3092]`（VA `0xa0ec14`）`; str w1,[x0,#3272]`（net+0xcc8）`; ret`。
- 数据（REA read-bytes，`ev_5b579813…`，complete=true）：`0xa0ec14 = 01 00 00 00 …`。
- **裁决：官方默认 = 1（true）**。上游 5.6.3 GPL 源为 false、官方二进制为 true（与 R-HLP 的 helper
  默认由 false→true 同型）。按 R-01 在 #150 中镜像为 `static bool nf_ct_acct __read_mostly = true;`。
- 运行时验证：QEMU + 板级 `/proc/sys/net/netfilter/nf_conntrack_acct = 1`；appmark layer7 的
  计数/10 包截止语义因此与官方一致。

### 1.3 ABI 重要发现（R-10）

`NF_CONNTRACK_PPTP=m` select `NF_CT_PROTO_GRE=y`；`struct nf_ip_net`（嵌于 `struct netns_ct`）
在 `CONFIG_NF_CT_PROTO_GRE` 下新增 `struct nf_gre_net gre`（list_head 16 B + timeouts[2]×4 B = 24 B）：

- DWARF 实测（build149/build150 vmlinux）：`sizeof(struct netns_ct)` **128 → 152 B**；
  `offsetof(struct net, ct)` 2888 不变；`offsetof(struct net, gen)` **3032 → 3056**。
- 影响：所有经 `net_generic()` 或依赖 `struct net` 后续偏移的 #149 构建模块在 #150 上会崩溃。
  QEMU 首轮即复现：旧 ebtables.ko（#149 源树产物）在 `ebt_pernet_init` 读 `net->gen` 崩溃
  （`Unable to handle kernel paging request at 0000465000000ca0`）。
- 处置：按 #150 全量重建所有 OOT/外部模块（§2）；RHLP 报告“struct net 布局不变”的结论仅对 RHLP
  补丁本身成立，配置并集引入的 24 B 偏移已记录在 `opros_dev/kernel/PATCHES.md` §6。

### 1.4 产物身份（ax3lab）

| 产物 | sha256 | 说明 |
|---|---|---|
| `Image.gz` | `d1c0de6a76169e263e39bed5274f6f51be3a19871992af4b5c14b2c79d61e8cf` | 17,088,567 B；banner `#150 SMP Thu Dec 10 18:27:02 CST 2026` |
| `Image` | `eee8c020a5d9aa096f816a8cc9304d413c59ec7082d2a34f62c3c5c90d9301e8` | |
| `vmlinux` | `45e452510eb390582361a34f8532122ea3b7745e07273ffca06c7e540fe45c32` | |
| `System.map` | `da7f6ac4b791efc4d8339ca5ee625094ad7eaf5bd70e4c672a3f4f3d0eca2fd8` | |
| `Module.symvers` | `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530` | #150 全量构建与 acct 重链后均不变 |
| `.config` | `ebc22197ec9d3fd758ae716f1cdf6891e3db7d5b366e6c28d8d7af78daaacd66` | = `opros_dev/kernel/config/xg-040g-md-realdev-k150.config` |

- 与 R-HLP 的 QEMU 先验构建 `build150pre`（`96e4ebd4…`，config 与 #149 逐字节相同 160bf0e5）关系：
  同源码+同 RHLP 补丁，但最终 #150 另有 appmark 钩子、acct 默认与配置并集，故 `Image.gz` 必然不同；
  `build150pre` 仅作为 R-HLP 机制的 QEMU 证据保留，不作为交付内核。

---

## 2. 模块全量重建（S-7 ③ 前置，R-08）

构建基线：`build150/Module.symvers`（`d2af9a22…`）；工具链同 §1.1；所有模块 rc=0、vermagic
`6.18.60 SMP mod_unload aarch64`、modpost 无 `undefined!`；构建前后 `Module.symvers` **0-diff**。

### 2.1 OOT 恢复模块（34 个，全部按 #150 重建）

`packet_hook`（G01，tunnel 管理器）、`phy_helper`、`switch`（switch_work_c6 变体）、`bridge2`（IGMP 0x73）、
`bridge2_netfilter`、`xt_misc`、`cls_linear`、`cls_fw`、`imq`、`mesh`、`ovpn`、`mpls_fp`、`pppoefp`、
`l2tp`、`vxlan2`、`unicl`、`traffic_gen`、`dot1x`、`romon`、`en7581_fp`（en7581_fp_work_lag）、
`portinfo`（portinfo_eth5）、`appmark`、`sch_pcq`、`proto_agr`、`sch_agr`、`ipt_same`、`xt_tarpit`、
`xt_tls`、`xt_layer7`、`pptp`、`sstp`、`nf_conntrack_rtsp`、`nf_nat_rtsp`、`ros_prov`。

完整逐模块哈希与源路径：`gapfix_integ_20261210_work/modules/manifest.tsv` 与
`manifest/INTEG_MANIFEST.json`（`modules_oot`）。代表值：
`packet_hook 2d6febbb…`、`bridge2 eeddd25c…`、`en7581_fp 2cafd147…`、`appmark 0237a879…`、
`sch_pcq 9c58a3f7…`、`xt_layer7 535ff9c9…`、`pptp 9ba391f6…`、`sstp 0f032a80…`、
`ros_prov 658c3b4b…`。相对各波 .ko 哈希不同属预期（新 symvers + 同工具链重建）。

### 2.2 配置外/平台模块（外部构建，21 个）

- **ebtables 家族（17）**：`CONFIG_BRIDGE=n` 导致树内不构建；以 `ebtbuild150`（源 = 150-src
  `net/bridge/netfilter/*.c`，`-I<srctree>/net/bridge`）对 build150 外部构建：
  `ebtables bb177dc2…`、`ebtable_filter 3777364a…`、`ebtable_nat fe3f851b…` + 14 个 ebt_* match。
  首轮 QEMU 的崩溃正是旧 ebtables 未替换所致；重建后板级 `ebtables/ebtable_filter/ebtable_nat` Live，
  `/proc/net/ip_tables_targets` 完整。
- **PON 平台模块（4）**：`airoha-pon-frontend-core 920f812e…`、`airoha-en7572 d786fd1c…`、
  `airoha-paged-bosa 8b357bf7…`（phaseb baseline frontend_src）、
  `airoha-xpon d866244f…`（pon_xpon_src，`-I frontend_src -I pon_provider`）。
  板级 45 s `ros.insmodpon` 全部加载，PON 三标记（provider/bound/pon-launch）全 1。
- trex PON 兼容模块（`ros/bndl/pon/**`）未重建：源码（`/home/free/xg-040g-md/pon/compat/trexmods`）
  不引用 `net_generic`/`struct net` 字段，且由 PON bundle 按需加载、本 boot 未加载；保留原字节并登记为
  诚实遗留（§8）。

### 2.3 树内模块替换（66 处真实文件）

以 build150 输出映射替换 initrd 中所有可映射的 in-tree `.ko`（含 `kernel/` 前缀与 no-kernel 两种视图，
如 `net/netfilter/nft_ct.ko` 与 `kernel/net/netfilter/nft_ct.ko`）；抽取核对：
`nft_ct.ko = d5b95391…`（= build150 产物）。不可映射的旧件仅：
`nf_reject_ipv4/6.ko`（#150 配置为 built-in `=y`，旧模块冗余、未加载）与 `sch_rate.ko`
（RouterOS 自定义 qdisc，GPL 源缺失，未加载）——均登记为诚实遗留。

---

## 3. 加载表工程（compat_init 256 B + U-Boot 1024 B 双约束）

- `compat_init` 的 `load_extra_modules()` 每个表 `char insb/lateb/ponb[256]`——超过 255 B 尾部截断
  （W-G02 警告）。
- 进一步发现 U-Boot `an7581_nokia_xg-040g-md_defconfig` 无 `CONFIG_SYS_CBSIZE` → Kconfig 默认 **1024**；
  `nvedit.c` 将 `setenv bootargs` 值截断到 CBSIZE−1。首版 1073 B bootargs 会丢失尾部
  （`ros.insmodpon` 等），不可上板。
- 方案（brief 指定的“multiple lists / compact entries”）：保留三个槽位（insmod/insmodlate/insmodpon），
  将 entry 改为**无扩展名数字别名** `/1…/60`（`finit_module` 不要求 `.ko` 后缀）：
  - early（32 项，含基线 15 + sha1/slhc/ppp_generic + 14 helper 对）= **118 B**；
  - late（28 项，含基线 7 + pptp/sstp + sched/ts/xt/vendor 补齐 + ros_prov）= **111 B**；
  - bootargs 行 **892 B**，`setenv` 命令行 **910 B < 1024**。
  - `/ros/INSMOD_MAP.txt` 记录别名→模块→路径映射；initrd 内同时保留官方路径与 `ros/lib/...`、
    `lib/modules/6.18.60/...`、`kernel/` 与 no-kernel 双视图符号链接。
- 验证：QEMU 与板级 boot 日志逐条 `compat: insmod /1…/60`；板级 `/proc/modules`=64
  （60 列表模块 + roscompat + PON 3 = 64），0 `finit_module failed`、0 unknown-symbol。

---

## 4. initrd / FIT #74 / 用户态资产

| 工件 | sha256 | 大小 |
|---|---|---|
| 生产 initrd `initrd-boot74-gapfix.cpio` | `3f422bfbf375d037281ca29f2ae1e51d47b133ec7296f1a6c7cf7b7ee0ae30d4` | 107,775,488 B |
| 测试 initrd `initrd-boot74-gapfix-test.cpio`（+7 QEMU 测试件） | `503d75f4d6d89162ea1a3d94732ecade21c1f8adcdd0ad8bb48289a95756f1e4` | — |
| FIT `xg-md-boot74-gapfix.itb` | `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` | 124,890,055 B |
| ITS `boot74.its` | `770942d2…`（boot74.its 内容见 `fit/SHA256SUMS.boot74`） | — |
| DTB `leds-fix-nvmem.dtb`（#73 不变） | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` | 24,213 B |

- **webfig JG v18**（主 agent 确认，W16-D）：`roteros-a9871cdfe5e966c3.jg.gz`
  `f0e115b49b074da2878eef5c69f8e3eb24e2dd9c77b6e2e2744c84bf26831083`（115,193 B）、
  `roteros.info` `c14510dd4ef774795011a056dc411a6bf8d47c68b4918f8154c88f0bab82b579`（116 B）、
  解压 JG `a9871cdfe5e966c3b3005ba4296cdc920c8d6c3395894715e00e5e1fed5f454f`（950,106 B）；
  symlink `roteros.jg.gz → roteros-a9871cdfe5e966c3.jg.gz`。v17 载荷已从 #74 initrd 移除。
  该 v18 = v17 去 AIROHA-POND 页内 `PON Status` tab（[214033,215946)，1,913 B 连续块），
  dialog 的 PON Status tab 保留（用户验收裁定）。
- 官方用户态资产逐字节不变（initrd 抽查）：`net fc7ab1e5…`、`loader 50089c18…`、
  `mproxy e4cf19cd…`、`parser 7d5843e0…`、`libumsg e8182610…`、主 DB `77810ccc…`、
  包 `c2bbbbc1…`、`trace.so ba405fa7…`、provider fix13 `0442f064…`、官方 `bridge2 38870f2c…`。

---

## 5. QEMU 全回归（S-5，自有实例，已清理）

实例：`-M virt -cpu cortex-a53 -m 2048 -smp 2`，kernel `d1c0de6a…`，DTB `7c1859f6…`，
测试 initrd `503d75f4…`，bootargs 含 `nf_conntrack.enable_hooks=1`（等价官方启用 conntrack hook 运行态），
自有端口 37180/37181/37183/37184/37192、socket `/tmp/gapfix74/`；未触碰 AX3 QEMU（pid 162848）
与 W16-D 实例。

| 域 | 门 | 结果 |
|---|---|---|
| 健康 | banner `#150`、`/proc/modules`、dmesg 0 crash、60 insmod | PASS |
| 模块 | 全 gap 模块 Live、0 unknown-symbol、0 Oops | PASS |
| 注册 | `ip_tables_targets` REDIRECT/NETMAP/SAME/TARPIT；`matches` connbytes/statistic/string/tls/layer7/appmark | PASS |
| appmark | `/dev/appmark`；`selftest` 0 failures；stats | PASS |
| layer7 | `l7test` 16/16（含 checkentry/match/notifier/confirm） | PASS |
| pcq | `pcqtest add lo …/show/del`，kind=pcq opts_len=72 | PASS |
| 打包 | `agr_smoke` simple 0x9000 + compr 0x9001/LZW 双模式端到端 | PASS |
| PPTP/SSTP | `g16_smoke` GRE 回环 + TLS 记录 CBC/GCM 回放 | PASS |
| helper 真实路径 | 真实内核 TCP→2121，`helper=ftp-2121`（helper 以 `ports=21,2121` 重载，R-HLP 同法） | PASS |
| NF 注册/sysctl | `nf_conntrack_helper=1`、`nf_conntrack_acct=1` | PASS |
| ros_prov | arpn 6 列/state、boot_part_size=0、written_sectors、ros_prbs ENOENT | PASS |
| 官方 CLI 隧道 add | eoip/gre/ipip（官方 CLI） | **PENDING-CREDENTIALS**（`QEMU_ROS_PASSWORD` 未提供） |

判定文件：`qemu/evidence/gapfix74_qemu_verdict.final.json`（24 PASS / 0 FAIL / 1 PENDING），
transcript/console 同目录；首轮 debug 记录（含旧 ebtables ABI 崩溃）按 R-10 保留。

---

## 6. 板级 Boot #74 / #75（RAM-only，单飞，脚本）

### 6.1 Boot #74（功能全绿；脚本阈值误报）

- FIT `0d564a52…`；bootargs 892 B（文件 `3c0c6d27…`，行 `a7b145d2…`）；断电 32 s；U-Boot prompt、
  TFTP 124,890,055 B、bootm OK；`write-sect=0`（无凭据，CLI 未执行 → PENDING-CREDENTIALS）。
- 串口：banner `#150`、Starting kernel、0 crash；`PON data path uses the en7581_fp provider`=1、
  `PON resources bound to eth5`=1、`pon-launch: done`、OMCI/pond 标记=1；ping 3/3、TCP 8291 OPEN。
- guest：modules=**64**、dmesg_crash=0、provider fix13 `0442f064…`。
- **脚本判定 FAIL**：xg_boot.sh 内硬编码“guest 模块数必须 = 26（Boot #67 基线）”。本集成**故意**
  加载 60 个新增/变更模块（64 = 26 基线 + 38），属**工具阈值误报**，非缺陷。
- 机器门补证（`board74/gates.txt`）：`/proc/modules` 64、targets/matches 全、arpn 6 列、
  `boot_part_size=0`、`written_sectors=0`、`ros_prbs` ENOENT、`/dev/{appmark,pptp,sstp,ppp}` 全、
  dmesg 0 crash、`nf_conntrack_{helper,acct}=1`。

### 6.2 Boot #75（脚本判定 PASS）

- 修正工具：`xg_boot.sh` 新增 `--expect-modules N`（默认 26），健康门改用该基线；本轮
  `--expect-modules 64`，同 FIT 重跑。
- **PASS**：kernel banner `#150`、Starting kernel、串口 crash=0、provider/bound/pond/OMCI=1、
  ping 3/3、TCP 8291 OPEN；guest modules=**64**、dmesg_crash=0、provider fix13；
  串口 `boot75_20261210_184646.log` `cb765236…`（78,734 B）；
  `board75/gates.txt` 机器门与 #74 一致。
- 板卡终态：**RUNNING Boot #75**（FIT #74 镜像）；未触发回滚。
- 备注：板账（BOARD_BOOT_LEDGER.md）标题在脚本中硬编码“kernel #149”，#74/#75 两行标题因此
  显示 #149；同一行的 guest version 明确为 `#150 SMP Thu Dec 10 18:27:02 CST 2026`。
  脚本已在 #75 结束后修正为“kernel 6.18.60”（新 sha `74f0e7dd…`，见 §10），后续 boot 不再出现该字样。

### 6.3 板级机器门汇总（#75，dbgsh 只读）

| 门 | 观测 |
|---|---|
| 模块 | 64 Live；60 别名全部 insmod；PON 三模块 + ros_prov + roscompat |
| NF target | `TARPIT`、`SAME`、`NETMAP`、`REDIRECT`（+官方既有） |
| NF match | `appmark`、`tls`、`string`、`statistic`、`connbytes`、`layer7`（+官方既有） |
| conntrack | `nf_conntrack_helper=1`、`nf_conntrack_acct=1` |
| G17 | `/proc/net/arpn` 6 列，state 0x2/0x8 |
| G18 | `/sys/kernel/boot_part_size` = `0`（无换行；ros_prov 注册 0644） |
| G19 | `/sys/class/mtd/mtd0/written_sectors` = 0（RAM-only） |
| G20 | `/sys/class/net/*/ros_prbs` ENOENT（官方 parity） |
| 设备 | `/dev/appmark`(10:265)、`/dev/pptp`(10:263)、`/dev/sstp`(10:264)、`/dev/ppp`(108:0) |
| crash | 串口/dmesg 0 Oops/WARN/BUG/Unknown symbol |
| 用户态 | provider fix13 `0442f064…`；PON 三标记；ping/TCP8291 |

---

## 7. 逐缺口终态表（G01–G20）

判定口径：PASS = 本波在 QEMU/板级机器门证实的交付行为（模块加载、注册、数据路径或 provider 格式）；
官方 CLI/WinBox 业务级动作需凭据，逐条以 PENDING-CREDENTIALS 挂账（§8），不影响内核/模块交付判定。

| ID | 缺口 | 终态 | 证据/备注 |
|---|---|---|---|
| G01 | packet_hook tunnel 管理器（7 隧道类型） | **PASS** | 模块 `2d6febbb…` 板级 Live；QEMU 官方 net 7/7 add + modify/delete；官方 CLI 板级 add PENDING-CREDENTIALS |
| G02 | appmark（/dev/appmark + 8 ioctl + xt match） | **PASS** | 板级 `/dev/appmark` + match 注册 + acct=1；QEMU selftest 0 failures；apptraffic/resolver live 消费 PENDING-USER |
| G03 | sch_pcq | **PASS** | 模块 Live；QEMU pcq add/show/del；官方 `/queue type` CLI PENDING-CREDENTIALS |
| G04 | sfq / red / 默认 qdisc | **PASS** | `sch_sfq/sch_red` Live；`NET_SCH_DEFAULT=n`（官方 pfifo_fast 口径）；官方 queue CLI PENDING-CREDENTIALS |
| G05 | proto_agr + sch_agr 打包 | **PASS** | 两模块 Live；QEMU simple+compr 端到端；discover/PACKER 能力源未证实（按官方“有模块、能力不可达”语义，不宣称） |
| G06 | xt_REDIRECT | **PASS** | 注册于 `ip_tables_targets` |
| G07 | xt_NETMAP | **PASS** | 同上 |
| G08 | ipt_SAME | **PASS** | 同上（SAME） |
| G09 | xt_tarpit | **PASS** | 同上（TARPIT） |
| G10 | xt_layer7 | **PASS** | 注册 + QEMU l7test 16/16 |
| G11 | xt_tls | **PASS** | match 注册（net 确实使用，W-NF 反转认定） |
| G12 | xt_connbytes | **PASS** | match 注册 |
| G13 | xt_statistic | **PASS** | match 注册 |
| G14 | xt_string | **PASS** | match 注册 + ts_kmp/bm/fsm |
| G15 | conntrack helpers ×7 对 | **PASS** | 14 模块 Live；自动附着机制（RHLP，默认 1）QEMU 正例+真实 TCP 路径 PASS；service-port 实流 CLI PENDING-CREDENTIALS |
| G16 | pptp + sstp | **PASS** | 模块 Live + `/dev` 节点；QEMU GRE/TLS 回环 PASS；真实对端 PENDING-BOARD |
| G17 | /proc/net/arpn | **PASS** | 板级 6 列格式/state；pneigh 修复在 #150（PATCHES §6） |
| G18 | /sys/kernel/boot_part_size | **PASS** | 板级 `0`、无换行 |
| G19 | written_sectors | **PASS** | 板级 mtd0=0；RAM-only |
| G20 | ros_*prbs | **PASS** | 默认 ENOENT（官方 EN7581 无提供者，官方 parity） |

---

## 8. 诚实遗留 / PENDING 行

1. **PENDING-CREDENTIALS（官方 CLI/WinBox 业务门）**：`ROS_*` 凭据不在本会话，以下未执行：
   隧道 add/del（G01）、`/queue type` pcq/sfq/red 与 qdisc 回显（G03/G04）、
   `/ip firewall` redirect/netmap/same/tarpit/layer7/tls/connbytes/statistic/string 规则与流量、
   `service-port` ftp/sip/h323/irc/pptp/tftp/rtsp 实流（G15）、appmark `/app` 统计（G02）、
   ebtables 规则、WinBox v18 页面视觉复核；`write-sect=0` CLI 读取亦 PENDING-CREDENTIALS
   （串口/RAM-only 与 `/sys` 计数为 0 已证）。
2. **PENDING-USER / PENDING-BOARD**：G05 discover 的 PACKER 能力源、G16 真实 PPTP/SSTP 对端互通、
   G02 官方 apptraffic/resolver 的 live 打开。
3. **trex PON 兼容模块未重建**：源码不触及 `net_generic`/`struct net` 偏移，按官方 bundle 按需加载；
   本 boot 未加载，未做 ABI 实证。若后续 PON 业务加载失败，按 S-10 REA-first 处置。
4. **旧件残留（未加载）**：`nf_reject_ipv4/6.ko`（配置 built-in）、`sch_rate.ko`（无 GPL 源）。
   保留在官方模块树路径以维持文件存在性；未 insmod。
5. **板账标题字样**：#74/#75 标题由脚本硬编码显示“kernel #149”，实际 guest version 为 #150；
   脚本已修正，条目按 append-only 保留不改写。
6. **G05 静态模块表播种函数**：审计待证项残留（不影响 G03/G04 判定，见 W-G34 §7.4）。
7. **QEMU CLI 隧道门**：仅有凭据时执行（本会话未提供）。

---

## 9. 规则符合性

- R-01/S-10：acct 默认值、ABI 偏移、ebtables 崩溃均 REA/证据先行；无猜测实现。
- R-02：CONFIG 仅必要并集（14 直写+9 隐含），逐行 diff 核对；无范围蔓延。
- R-03/S-1：packet_hook G01 修订沿用波次豁免条目；内核补丁 0007–0010 独立可回退。
- R-06：板级两次 boot 均经 xg_boot.sh 单飞锁、relay 行为级身份验证、断电 32 s、RAM-only；
  未触碰管理口做破坏性测试；AX3 QEMU 未触碰。
- R-07：所有官方二进制结论经服务器端 REA（函数/地址/evidence 见 §1.2 与各波报告）；
  objdump/raw 字节仅作 REA 后交叉核对并标注。
- R-08：模块源码镜像（见 §10 与 Windows 同步记录）。
- R-09：三仓已 commit，**未 push**。
- R-10：哈希/串口/transcript/负结果（#74 阈值 FAIL、首轮 ebtables 崩溃）全部保留。

---

## 10. 提交与交付物

### 10.1 提交（无 push，R-09）

- `opros_dev` commit `6767a13`：`kernel/patches/0007–0010`、`kernel/config/xg-040g-md-realdev-k150.config`、`kernel/PATCHES.md`（#150 身份/ABI/acct REA 记录）。
- `opros_fwdfast` commit `0ae7bb7`：13 个新模块源（appmark/sch_pcq/proto_agr/sch_agr/ipt_same/xt_tarpit/xt_tls/xt_layer7/pptp/sstp/nf_conntrack_rtsp/nf_nat_rtsp/ros_prov）+ `packet_hook/tunnel.c`（G01）+ `docs/campaign/gap_fix_20261210/`（10 波报告 + 豁免）+ 重生成 `SHA256SUMS(.modules)`。
- `opros_build`：本仓本次提交（board74 证据、板账、results.jsonl、闭环报告；在报告生成后提交，commit id 见 `git log -- docs/board/reports/board74_gapfix_20261210`）。
- 三仓均**未 push**；凭据零落盘。

### 10.2 交付物索引

- 本报告：`staging/wp12/pon_campaign/gapfix_integ_20261210.md`
- 集成目录：`staging/wp12/pon_campaign/gapfix_integ_20261210_work/`
  - `kernel/`：`Image.gz-150`、`vmlinux` 哈希记录、补丁与 config 记录
  - `modules/`：`manifest.tsv`、`ko/`、`Module.symvers.build150`、构建日志
  - `initrd/`：生产/测试 cpio + `*.manifest.json`（成员、替换、别名、webfig）
  - `fit/`：`boot74.its`、`Image.gz-150`、`leds-fix-nvmem.dtb`、`xg-md-boot74-gapfix.itb`、`SHA256SUMS.boot74`
  - `qemu/evidence/`：verdict/transcript/console（final 与 run1/2 debug）
  - `board74/gates.txt`、`board75/gates.txt`、`logs/`、`scripts/`（构建/装配/QEMU/板级采集）
  - `manifest/INTEG_MANIFEST.json`：全量工件哈希与 acct REA evidence。
- 板级证据：`git/opros_build/docs/board/reports/board74_gapfix_20261210/`（串口、driver、gates、
  ledger 片段、results.jsonl 追加日志、报告/清单副本）。
- 板账：`git/opros_build/docs/board/BOARD_BOOT_LEDGER.md` 追加 Boot #74（阈值 FAIL）与 Boot #75（PASS）。

---

## 11. 附：本轮关键决策记录

1. **acct=1 走内核镜像而非 initrd 运行时**：官方二进制默认即 1（REA），镜像最忠实且无 init 改动。
2. **加载表用无扩展名数字别名**：同时满足 compat_init 256 B 与 U-Boot CBSIZE 1024；不改 init 二进制。
3. **ebtables/PON 外部重建**：`CONFIG_BRIDGE=n` 下 ebtables 不在内核构建图；PON 为平台后端；
   两者均按 #150 头文件/符号重建，避免 `net::gen` 偏移崩溃。
4. **Boot #75 作为脚本判定最终行**：#74 的 FAIL 是死阈值误报，修正工具后同 FIT 复跑获 PASS；
   两次证据均保留，不覆盖、不改写板账历史。
