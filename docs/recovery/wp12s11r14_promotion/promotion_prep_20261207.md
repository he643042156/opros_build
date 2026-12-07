# Wave 5-A 生产晋级准备报告（内核 #149 + ebtables 修复 + 最终 promo initrd + Boot #54 FIT）

- 日期：2026-12-07（服务器 `ax3lab`）
- 波次：**Wave 5-A（production promotion PREP）**
- 边界：**零上板**（无 relay/串口/板锁/账本操作）；**零 git 操作**；官方文件零修改；#147 生产件零修改；仅允许的 TFTP 放置（boot54 FIT）已执行
- 生产内核树 `$K`：本波**按授权做基线提升**（两补丁 + #149 config + `.version=149`），**未构建**
- 判定：**PROMO-PREP-READY**

一句话结论：生产模块集已按主代理裁定合并（ebtables 钉 `1592813b…`，其余 26 件逐字节复核通过）；`$K` 已规范化到 #149 且全树仅 5 个文件变化、与 scratch 参考树逐字节一致；`opros_dev` 已暂存 #149 defconfig 与两补丁（无 git）；最终 promo initrd 采用“单份真实 .ko + 符号链接多视图”最小形态，由 193.7 MB 降至 **99,732,056 B**，独立验证 163 个加载视图全部解析到正确哈希；在**最终字节**上完成 QEMU 全矩阵（28/28 PASS），含 ebtables filter/nat 数据面、xt_physdev 卸载后规则触发自动重载、nf_tables 首配、metrics 1196/452；Boot #54 FIT `122e793c…`/116,846,255 B 已通过 6 区布局检查并放入 `/srv/tftp/xg-md/`，boot52/boot53 未动。

---

## 0. 结论速览

| 项 | 结果 | 关键哈希 / 证据 |
|---|---|---|
| 模块清单合并（ebtables supersede） | **PASS** | ebtables 旧 `332834e5…` → 新 **`1592813b…`/326,832 B**；27/27 源文件逐字节复核 OK；清单终版 `70d0f5d3…`（原件 `82b30f35…` 保留） |
| `$K` 规范化 | **PASS** | 仅 5 文件变化：`.config`、`.version`、`net/Kconfig`、`net/netfilter/Kconfig`、`ebtables.c`；全树 104,463 文件；manifest diff `469fda19…` |
| 与 scratch 参考树等价 | **PASS** | 三源码文件与 scratch **逐字节相同**；`.config`/`.version` 与 `build149` 逐字节相同 |
| `opros_dev` 暂存 | **PASS（无 git）** | defconfig `0e24335f`；patch 0005 `2ac07b9b`；patch 0006 `807ab4e3` |
| 最终 promo initrd | **PASS** | **99,732,056 B / `9573d4e1…` / 1,307 成员**；独立验证 163 视图 OK；远低于 135 MB 目标与 147.3 MiB 失败线 |
| 最终字节 QEMU 冒烟 | **PASS 28/28** | 内核 `5402b2ba…` + initrd `9573d4e1…`；0 Oops；ebt filter/nat、physdev 自动重载、nf_tables、metrics 全绿 |
| Boot #54 FIT | **PASS** | `122e793c…` / 116,846,255 B；成员 kernel `5402b2ba`、fdt `83ba0217`、ramdisk `9573d4e1`；布局 6 区 PASS |
| TFTP 放置 | **完成** | `/srv/tftp/xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb`；boot52/53 哈希未变 |
| 纪律 | **合规** | 真板/relay/串口/账本零操作；无 git；#147 四项与 boot52/53 FIT 未动 |

---

## 1. 输入与身份

| 输入 | 值 |
|---|---|
| #147 生产内核（未动，回滚基线） | `Image.gz 1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` / 17,089,243 B；`Module.symvers b2d2f7c8…`；`.config 3751ad06…`；`.version` 内容 `147`（`5c862790…`） |
| #149 生产候选（scratch，QEMU 已证） | `Image.gz 5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3977b6ee91f651ea` / 17,088,104 B；`Image 86f50f84…`；`.config 0e24335f…`；`Module.symvers b2d2f7c8…`（与 #147 相同） |
| Kconfig 放宽补丁 0001 | `2ac07b9b2aefb9a013b54508b19e6a0bbae5768fa1eba3d7291c10552d164485` |
| ebtables compat 补丁 0002 | `807ab4e3a395910ed06dd104d63fa26114a32cb9297cb744af9ebedc25cf2bc9` |
| 冒烟基座 initrd（未动） | `initrd-w2d3-k149-bnf.cpio` = `e6f4d5377b26c97d15f502757da5a63ea036aacc57d1f78845ad9c0810671fad` / 116,594,256 B |
| #147 生产 FIT（未动） | boot52 `014e441586ab74acea2433067f9f0327dc9be413b343897222f8cd25128431ed` / 126,866,115 B；boot53 `7dad4eddf3b7950182e02d1c888a0afc26cc518b8cd819c163b65a5c7b0fac48` / 131,488,271 B |
| 板级 DTB（复用） | `dtb-k146-br2.dtb 83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08` / 24,293 B |

---

## 2. 模块清单合并（27 件 + ebtables supersede）

### 2.1 主代理裁定落地

- 文件：`$S/bridge2_netfilter/promotion_module_list_20261207.txt`（`$S = …/staging/wp12`），原件已逐字节保留为 `promotion_module_list_20261207.orig.txt` = `82b30f358445f8b54fee94bb46d61a7be8fb46470f0c63af9b1548973ecf6249`。
- 表头新增 2026-12-07 supersede 记录（old struck / new pinned / reason 指向 `ebtables_datapath_20261207.md`，patch 0002 哈希）：
  - 旧：`ebtables.ko 332834e5cddbca9022fdee34c7bba35d7ecb40b160a25bf4ee1d38adaf1afa2a / 327,352 B`
  - 新：**`ebtables.ko 1592813b52ba7acf0ee114cc038272ff04e37986554760a865c49c6ec833c3cc / 326,832 B`**
  - `ebtable_filter.ko 719b5f83…`、`ebtable_nat.ko 1da822e6…` **不变**。
- 额外事实修正：`ppp_generic` 的 deps 由 `-` 改为 `slhc`（modinfo `depends: slhc`）；`slhc.ko` 是基线 initrd 已有 helper，不是第 28 个交付模块。`modules.dep`/`modules.dep.system` 已按此生成。
- 清单终版：**`70d0f5d32d927ef2772ae9c26c6d4f406a4fc3dbdf6e814d75a6a74001fda714`** / 4,915 B。

### 2.2 26 件逐字节复核

除 ebtables 外，清单 27 行的 hash/size 全部与 `kernel149_module_manifest_20261207.txt` 及构建产物逐字节比对：**27/27 OK，0 mismatch**。关键项：

| 模块 | sha256 | 大小 (B) |
|---|---|---:|
| packet_hook | `10d7909b…d184fd7` | 1,309,512 |
| phy_helper | `0a2ba9f9…5cce4a21` | 744,856 |
| switch | `eb1b254a…c63be2d` | 549,736 |
| bridge2（canonical） | `adfb1157956619a243652c6b86defcb1350df6f64752d671ea48454200c177ba` | 3,282,392 |
| bridge2_netfilter | `630e08786e50e69a639143a5b7b01309332c21ef0e8c80d0144119a808d9417e` | 250,736 |
| nf_tables | `82620a37c9185740dfa943fa914a1b8019bdc31533d00be255a36445cc6494a3` | 2,915,096 |
| xt_physdev | `ca0ae9f8…d1d8f02573` | 52,128 |
| xt_misc | `d19049e7…1c5646ff` | 147,168 |
| ebtables | **`1592813b…c833c3cc`** | **326,832** |
| ebtable_filter | `719b5f83…9296be35` | 47,768 |
| ebtable_nat | `1da822e6…0c480d3f5d` | 47,664 |
| air_en8811h | `40d6485c…26145ca7` | 110,720 |
| en7581_fp | `5718d9c4…d95a52091` | 1,360,416 |
| portinfo | `ed8b6625…90ed4e4f` | 101,968 |
| ipip | `3467c6a5…20cc0bf` | 119,296 |
| sit | `c251425e…bb12a3c` | 268,096 |
| ip6_tunnel | `ab4590b7…394a1814` | 360,600 |
| ip6_gre | `09f3de3c…d5457eb` | 312,504 |
| sch_htb | `90b9bd42…ba313f78` | 244,120 |
| cls_linear | `36a69be9…b93b2e1` | 132,688 |
| cls_fw | `1c089aba…4aa1bba8` | 117,696 |
| imq | `033a58c3…e95d7a3b60` | 104,304 |
| mesh | `10eb30b5…f49d80c` | 321,248 |
| ovpn | `32b82f5f3e714bf08ec73218a8c00b0aa056609767b9d66f8c54abad24cecd9e` | 511,840 |
| macsec | `dac722de…a27d7cc80ea822` | 455,920 |
| ppp_generic | `91213492…ccc78195bf1` | 558,360 |
| bonding | `f063fdd3…5689cb27d950` | 1,282,456 |

### 2.3 启动顺序（`promotion_bootargs_20261207.txt` = `934ec793…`，未改）

```
ros.insmod=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko
ros.insmodlate=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko
ros.insmoddelay=1
```
`ros.insmod` 216 B、`ros.insmodlate` 80 B，均低于 compat 加载器 255 B 硬限。约束：`bridge2` 在 `switch` 后、`bridge2_netfilter` 在 `bridge2` 后、`nf_tables` 在用户态前。

### 2.4 ovpn 双构建说明（重要、非阻断）

- 晋级钉 `32b82f5f…`（#149 构建树产物，manifest 值）；板级 Boot #53/#54 实际验证的是 `c7f06dab…`（#147 树构建产物）。两者的**源码完全相同**（`ovpn_socket.c 72181154…`、`ovpn_crypto.c 881c1f84…`，均含 W2-C 两项豁免修复），仅构建树/环境不同导致 .ko 字节不同。
- 结论：晋级件功能上等同；上板回归应补一行 ovpn add 冒烟（待证）。

---

## 3. 生产树 `$K` 规范化（#147 → #149 基线提升）

### 3.1 变更前后哈希（全量记账）

`$K=/home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev`

| 文件 | 变更前 sha256 | 变更后 sha256 | 说明 |
|---|---|---|---|
| `.config` | `3751ad06a53c52f20f7953f4f01ff6eab583a14e091d52a9a4b6ff4e4e5a76d1` | `0e24335f99e5b4e3c76962b1022ff535640b03cfb6aced24eb2f67d60090bc78` | = `build149/.config` |
| `.version` | `5c862790153d23a72dd410bb8b36819d51ac248cbaec4f6742efd8e75f20b175`（`147\n`） | `8b8dec72d646d84a9af4b9b8b140fa693f6b6e2826be00136c77071b49b528ad`（`149\n`） | = `build149/.version` |
| `net/Kconfig` | `cc831c4aba6d31b1156d98bf2b9d8f773565f01334a3c7ebb37132fb8cd4a80b` | `c010750057a0faa329b819cd4c9dcb57d885fbfe69aff3517c03bdbd93dc4abd` | = scratch 树 |
| `net/netfilter/Kconfig` | `554ada6aaea408f9dc3ada754b2cf0853d4e168228dc23ee1aa0d837b992d829` | `8e437a02ea51adbad18dfd1b5ed4f299221f04e359785b62e290e907cc597ac5` | = scratch 树 |
| `net/bridge/netfilter/ebtables.c` | `a8d41d45040e872d194c8c842f840786688af380138f08f55f8772f1efcc633d` | `48cc43522da8db16d56f4392975ba802e200d7b340a9e7b229fb6d63bfef6e2a` | = scratch 树 |
| `Module.symvers` | `b2d2f7c8…` | **不变** `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` | 导出面零变化 |
| `arch/arm64/boot/Image.gz` | `1d9d8c86…` | **不变** `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` | 未构建 |

- **配置 delta**（相对 #147 `.config` 备份）：**仅 2 行新增**，无其它漂移：
  ```
  +CONFIG_BRIDGE_NETFILTER=y
  +CONFIG_NETFILTER_XT_MATCH_PHYSDEV=m
  ```
  delta 文件 `w5a/config_delta_147_to_149.diff` = `0e1e893a…`（与 scratch 报告的 `3c4e30e4…` 内容相同，仅 diff 头路径/时间戳不同）。
- **全树级证明**：变更前 manifest `7e7784cafcba30ed355669708e11a951fde0ba9768b1d7900b141673e00dd6a9`（104,463 文件）→ 变更后 `20fd9d6505e99406914714b21da9292dd0575d21311d415df23cb154dffc842d`（104,463 文件）；逐文件 diff `K_manifest_diff.txt` = `469fda19…`，**恰为上述 5 个文件**，无新增/删除文件、无 .orig/.rej。
- **scratch 等价**：`net/Kconfig c0107500…`、`net/netfilter/Kconfig 8e437a02…`、`ebtables.c 48cc4352…` 与 `work/kernel149/linux-6.18.60-149-src` 对应文件逐字节相同；`.config 0e24335f…` 与 `.version 8b8dec72…` 与 `build149` 逐字节相同。
- **未构建**：本波未在 `$K` 执行任何 make；生产候选仍是 scratch `build149` 的 QEMU 已证产物。

### 3.2 回滚指令（已验证 dry-run）

备份目录（与 #147 逐字节相同）：
`/home/free/xg-040g-md/fwdfast_rea/work/kernel149/w5a/K_before_backup/`
（`.config 3751ad06…`、`.version 5c862790…`、`net/Kconfig cc831c4a…`、`net/netfilter/Kconfig 554ada6a…`、`ebtables.c a8d41d45…`）

```bash
cd /home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev
R=/home/free/xg-040g-md/fwdfast_rea/git/opros_dev/kernel/patches
patch -p1 -R < $R/0006-ebtables-compat-arm32-mwt-align.patch
patch -p1 -R < $R/0005-kconfig-bridge-netfilter-without-bridge.patch
B=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/w5a/K_before_backup
cp $B/.config .config
cp $B/.version .version
```
两条 `patch -p1 -R --dry-run` 均 RC=0（已在 `$K` 实测 dry-run，无写入）。回滚后应恢复：`.config 3751ad06…`、`.version` 内容 `147\n`、`net/Kconfig cc831c4a…`、`net/netfilter/Kconfig 554ada6a…`、`ebtables.c a8d41d45…`、`Image.gz 1d9d8c86…`、`Module.symvers b2d2f7c8…`。

---

## 4. `opros_dev` 暂存（无 git）

| 暂存路径 | sha256 | 大小 |
|---|---|---:|
| `kernel/config/xg-040g-md-realdev-k149.config` | `0e24335f99e5b4e3c76962b1022ff535640b03cfb6aced24eb2f67d60090bc78` | 134,188 |
| `kernel/patches/0005-kconfig-bridge-netfilter-without-bridge.patch` | `2ac07b9b2aefb9a013b54508b19e6a0bbae5768fa1eba3d7291c10552d164485` | 1,178 |
| `kernel/patches/0006-ebtables-compat-arm32-mwt-align.patch` | `807ab4e3a395910ed06dd104d63fa26114a32cb9297cb744af9ebedc25cf2bc9` | 843 |

- 命名沿既有结构（`0005/0006` 续号；`config/xg-040g-md-realdev-k149.config` 新版本文件，**未覆盖** #147 的 `xg-040g-md-realdev.config`）。
- **未执行任何 git 命令**（无 add/commit/push）。

---

## 5. 最终 promo initrd（最小单份 + 符号链接多视图）

### 5.1 规模解析

| 项 | 值 |
|---|---|
| 基座（W2-D3） | `116,594,256 B` / 1,197 成员 / `e6f4d537…` |
| 移除（27 件旧多副本 + 旧 dep） | 72 成员 / `33,251,549 B` |
| 新增真实 `.ko`（27 份，每模块仅 1 份） | `16,036,120 B` |
| 新增符号链接 / 目录 / dep / 调试工具 | 182 成员；其中 `/ros/iptdump2` = `14ed1dbb…`/328,248 B |
| **最终** | **`99,732,056 B` / 1,307 成员 / `9573d4e1205ff418c3d6f02ee185ba3f9afcd99af1b1680c8eb67a4405e72768`** |

- 对比：boot52 initrd 109,750,764 B；boot53 initrd 114,372,920 B；本件 **比 boot52 小 10.0 MB、比 boot53 小 14.6 MB**，远低于 135 MB 目标；相对 147.3 MiB（154.5 MB）失败线余量 54.8 MB。
- 形态：每个模块只有 **1 份真实字节**，位于官方 chroot 相对路径 `/ros/lib/modules/6.18.60/<rel>`；其余视图全部为符号链接：
  - `/ros/<name>.ko`（boot 22 件）→ `lib/modules/6.18.60/<rel>`（compat init `open()`/`finit_module` 跟随符号链接）；
  - `/ros/lib/modules/6.18.60/<name>.ko`（chroot 扁平层）→ `<rel>`（官方 moduler 若走扁平路径可用）；
  - `/lib/modules/6.18.60/<rel>` 与 `/lib/modules/6.18.60/<name>.ko`（initramfs 根视图）→ 绝对 `/ros/lib/modules/6.18.60/<rel>`（compat kmodloader `glob`/`/sbin/modprobe` 可用）；
  - 历史 `kernel/` 与 `net/` 备用相对路径、以及短名 `bnf/xpd/nft/ae/ebt/ebtf/ebtn` 全部为指向同一真实字节的符号链接。
- 依赖文件：`lib/modules/6.18.60/modules.dep` = `4270394b…`（去重合并，`ppp_generic → slhc`）；`ros/lib/modules/6.18.60/modules.dep.system` = `65053c9e…`（27 件 + `slhc` helper）。
- **“ebtables 在每个出现路径都是 1592813b”**：由独立验证器对每个 `*ebtables.ko`/`ebt.ko` 路径做符号链接解析后哈希复核，全部命中 `1592813b…`。

### 5.2 独立验证（验证器 = `ade6f3e2…`）

`w5a/initrd_verify.json` = `9754f45e…`，**VERDICT PASS**：

- 163 个模块视图（27 件 × chroot 真实/扁平/initramfs 相对/扁平 + boot + alias + 备用路径）逐视图解析到期望 sha256；
- 1,124 个非托管基座成员逐字节保留；
- 27 个模块各恰有 1 份真实副本（`managed_real_copies=27`）；全镜像真实 `.ko` 共 153 件（其余 126 件为基座 PON/依赖模块，未触碰）；
- 无重名成员、单 TRAILER、无尾随字节。

构建器：`w5a/build_final_initrd.py` = `35265e45…`；验证器：`w5a/verify_final_initrd.py` = `ade6f3e2…`。

---

## 6. QEMU 最终字节冒烟（PASS 28/28）

### 6.1 精确输入

| 项 | 值 |
|---|---|
| 内核 | `build149/arch/arm64/boot/Image.gz` = `5402b2ba…`（banner `#149`） |
| initrd | `w5a/initrd/initrd-w5a-promo.cpio` = **`9573d4e1…`** |
| DTB | `/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb` = `7c1859f6…` |
| bootargs | `promotion_bootargs_20261207.txt` 的 216 B base + 80 B late + `ros.insmoddelay=1` |
| 实例 | 自有 QEMU `-M virt -cpu cortex-a53 -m 2048 -smp 2`；端口 24984/24932/24980/24983/24981/24990/24991；socket 全在 `w5a/qemu/`；**未触碰永久 AX3 QEMU（PID 1382）** |
| 串口全文 | `w5a/qemu/console.log` = `ae773e11…`（banner `Linux version 6.18.60 … #149`，22 行 `compat: insmod`） |

### 6.2 矩阵（`S0_smoke_matrix.json` = `af5c4f5f…`，`SHA256SUMS` = `a4fe154f…`）

| 组 | 行 | 结果 | 关键证据 |
|---|---|---|---|
| A | 22 启动模块按序 + LIFO、bridge2 在 switch 后、27 件全在、guest 哈希 spot | **PASS** | `A3_proc_modules_boot.txt`、`A5_proc_modules_27.txt`；`A6_guest_module_hashes.txt` 含 `1592813b/adfb1157/82620a37` |
| B | nf_tables 首配达内核 | **PASS** | `/ip/firewall/filter add` 后 `IPv4 filter entries=5`（`B2_nft_iptdump.txt`） |
| C | ebtables **filter**：SET→内核 `nentries=1`、`verdict=-2`；L2/IPv4 正例丢弃；错端口负例（eth1 入向转发、eth2 入向丢弃）；移除恢复 | **PASS** | `C2_kernel_filter_rule.txt`、`C3/C6`、`C8_kernel_filter_empty.txt` |
| C | ebtables **nat**：SET→内核 `nentries=1 target='snat' ethproto=0x0800`；IPv4 源 MAC 改写 `02:11:22:33:44:55`；L2 与 `mac-protocol=ipv6` 负例不改写；IPv6 正例改写 `02:66:77:88:99:aa`；移除恢复 | **PASS** | `C9_kernel_nat_rule.txt`、`C10_nat_probes.json`、`C12_kernel_nat_neg.txt`、`C13/C14` |
| D | xt_physdev 空闲卸载 → 规则触发自动重载 → match 安装 → 丢弃/负例转发 | **PASS** | `D1_physdev_after_remove.txt`（模块已消失）、`D3_physdev_reloaded.txt`（Live）、`D4_physdev_iptdump.txt`（`in='eth2'`）、`D5_physdev_probes.json`（ether3 入向丢、ether1 入向转发）、`D7_physdev_stats.txt`（drop 1 包/45 B） |
| F | metrics：br0 MTU 1200 → **1196/452** | **PASS** | `net_dev_queue` tracepoint：eth1 上 `len=1210` 与 `len=466`（IP 1196/452）；peer2 **两片均收到**（`F2_metrics_fragments.json`：1196 MF=1 off=0；452 MF=0 off=1176）；`F2e_net_dev_queue_trace.txt` = `21362ab3…` |
| G | dmesg 错误扫描 | **PASS** | `G1_dmesg_errscan.txt` = `(no error-pattern lines)` |
| E | 扁平层 `/sbin/modprobe` 重载（最小符号链接形态证明） | **PASS** | `E1_xtmisc_modprobe.txt`、`E2_ebtables_modprobe.txt`（三件按依赖重载；RM/MP 输出见证据） |

- 全程 **0 Oops / 0 panic**；`uname` = `6.18.60 #149 SMP … aarch64`。
- D 组的顺序要点（已固化进冒烟脚本）：RouterOS 在编程规则时会重写 `bridge-nf-call-iptables`，必须在**规则 add 之后**同时写 `/proc/sys/net/bridge/bridge-nf-call-iptables=1` 与 `/sys/class/net/br0/bridge/nf_call_iptables=1`，physdev 数据面才生效（上板回归须照此顺序）。
- 环境备注（**待证/非阻断**）：早期 QEMU 运行中，`ether1/3` 为 RouterOS `only-hardware-queue`（noqueue），第二帧 back-to-back TX 偶发被 vendor C2b 路径以 `QDISC_DROP` 丢弃（`skb:kfree_skb location=__dev_queue_xmit+0x530`，`queue_stopped_drop++`）；最终权威运行两片均到达 peer2。该抖动属 QEMU virtio TX 队列特性，上板需复核“两片都到达对端口”。

---

## 7. Boot #54 FIT

- ITS：`w5a/fit/xg-md-fwdfast-p0-boot54-k149-promo.its` = `cf83372a…`；`mkimage` 日志 `8a9008d3…`。
- **FIT**：`xg-md-fwdfast-p0-boot54-k149-promo.itb` = **`122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B**。
- 成员（dumpimage 提取 + sha256）：kernel `5402b2ba…`（17,088,104 B）、fdt `83ba0217…`（24,293 B）、ramdisk `9573d4e1…`（99,732,056 B）。
- 布局检查（`fit_layout_check_boot54.json` = `9f0e5a7e…`，**VERDICT PASS**）：
  - FIT 源区 `[0x87000000, 0x8DF6EEAF)`；距 fdt `0x8FC00000` 裕量 **29,954,385 B**；完全落在 Boot #50 已证区间内（≤ `0x8F3A5D6F`）；
  - ramdisk `[0x90000000, 0x95F1CA58)`，距 DRAM 顶 `0xA0000000` 裕量 **168,703,400 B**；
  - kernel-gz 包含于 kernel 运行区；6 区两两不重叠；全部在 512 MiB DRAM 内。
- TFTP：`/srv/tftp/xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb`（644，`122e793c…`）；**boot52 `014e4415…` 与 boot53 `7dad4edd…` 哈希未变**。

---

## 8. 下一波（上板回归）精确输入

### 8.1 装载

```
tftpboot 0x87000000 xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb
bootm 0x87000000
```
- **0x86000000 禁用**（Boot #50 U-Boot LMB 拒绝）；0x87000000 为已证基址。
- 预期 banner：`Linux version 6.18.60 … #149 SMP`。

### 8.2 U-Boot bootargs（必须由 env 覆盖；FIT 内 FDT 的旧 bootargs 不可依赖）

> FIT 内 `dtb-k146-br2.dtb`（`83ba0217…`）的 `/chosen/bootargs` 仍是旧的 12 模块列表且 `ros.insmoddelay=45`。Boot #53 驱动通过 `setenv bootargs` 覆盖；Boot #54 **必须**同样处理，否则只会加载旧 12 件。

```
setenv bootargs "console=ttyS0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.netif=eth4 ros.cpuhide=1 ros.norename=1 ros.dbgsh=2222 ros.ip=192.168.50.136 ros.netmask=255.255.255.0 ros.gw=192.168.50.1 ros.insmoddelay=1 ros.insmod=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko ros.insmodlate=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko sysrq_always_enabled=1 ros.netlater=10 panic=0 panic_on_warn=0 ubi.fm_autoconvert=1"
```
（Boot #53 还携带测试向 `ros.kroute=…`；如需保持同环境可原样保留，不影响本晋级件。）

### 8.3 回归范围（建议最低集）

1. **启动健康**：banner `#149`；22 个 boot 模块按序（`/proc/modules` LIFO 判读，勿只看 `compat: insmod` 行）；补载 `slhc` 后 `ppp_generic` 成功；27 件全在；0 Oops/BUG/panic。
2. **ebtables filter**：`/interface/bridge/filter add chain=forward action=drop` → 内核 `nentries=1`/`verdict=-2`；真实 lan 口帧丢弃；错 in-interface 负例转发；移除恢复；计数器增长。
3. **ebtables nat**：`src-nat to-src-mac-address=… mac-protocol=ip` → 内核 `nentries=1 target=snat`；IPv4 源 MAC 改写；`mac-protocol=ipv6` 负例；移除恢复。
4. **xt_physdev**：规则删除后模块被 net 卸载；**先 add 规则、后重写** `/proc/sys/net/bridge/bridge-nf-call-iptables=1` 与 `/sys/class/net/br0/bridge/nf_call_iptables=1`；确认 `xt_physdev` 自动重载且 `match physdev in=…`；in/out-bridge-port 丢/转发与负例。
5. **nf_tables**：用户态首条 `/ip/firewall/filter` 规则达内核（entries≥5）。
6. **metrics**：br0 MTU 1200、端口 1500，1628 B IPv4 → 分片 IP 1196（MF=1）+ 452（frag_off=1176）；**上板须确认两片都到达对端口**（QEMU 最终运行已两片到达；早期运行有 only-hardware-queue 抖动）。
7. **交付集 spot**：switch/bridge2/en7581_fp 既有板级行；mesh/ovpn/macsec/ppp_generic/bonding 装载；ovpn 补一行 add 冒烟（`32b82f5f…` vs 板级已证 `c7f06dab…` 同源）。
8. **纪律**：RAM-only，不写 flash/NAND/U-Boot env（除本次 setenv 运行期变量）；账本由板级波按规程处理。

### 8.4 交付件哈希速查

| 件 | sha256 | 大小 |
|---|---|---:|
| Boot #54 FIT | `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` | 116,846,255 |
| 最终 promo initrd | `9573d4e1205ff418c3d6f02ee185ba3f9afcd99af1b1680c8eb67a4405e72768` | 99,732,056 |
| 内核 #149 | `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3977b6ee91f651ea` | 17,088,104 |
| DTB | `83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08` | 24,293 |
| 模块清单终版 | `70d0f5d32d927ef2772ae9c26c6d4f406a4fc3dbdf6e814d75a6a74001fda714` | 4,915 |
| 启动参数 | `934ec793c0b83306fe718e2fac51e856e975d6b7b4e68efe82f9579a7fb3d359` | 726 |

---

## 9. 纪律、未决项与判定

### 9.1 纪律复核

- 真板、relay、串口、板锁、账本：**零操作**；仅 `/srv/tftp/xg-md/` 放入 boot54 FIT（任务授权）。
- git：**零操作**；`opros_dev` 仅工作树新增 3 文件。
- 官方文件：只读；`work/rootfs/` 零修改。
- #147 生产件：`Image.gz 1d9d8c86…`、`Module.symvers b2d2f7c8…`、boot52/boot53 FIT 与其 initrd 全部未变（哈希复核）。
- 并发：仅永久 AX3 QEMU（PID 1382）；本波自有实例/端口/socket，全部收尾停止。

### 9.2 待证（明确）

1. **真板 EN7581**：全部 QEMU 行需在真实 lan/ether 口复跑（尤其 ebtables filter/nat 数据面、physdev、metrics 两片到达）。
2. **moduler 守护进程按需装载**：本波提供 `modules.dep.system` 并按官方格式静态核对；实际由 `nova/bin/moduler` 触发的装载未执行（其机制与已证的官方 net `finit_module` 路径同源）。
3. **QEMU only-hardware-queue 抖动**：第二帧 back-to-back TX 偶发 QDISC_DROP；最终运行正常。上板复核两片到达。
4. **ovpn 双构建**：`32b82f5f…`（晋级）与 `c7f06dab…`（板级已证）同源；上板 ovpn add spot。
5. **FDT bootargs 覆盖依赖**：FIT 内 FDT 旧 bootargs 必须被 U-Boot env 覆盖（见 §8.2）。

### 9.3 判定

**PROMO-PREP-READY**：模块清单合并、`$K` 规范化、`opros_dev` 暂存、最终 initrd（≤ 包络且重载能力已证）、最终字节 QEMU 矩阵 28/28 PASS、Boot #54 FIT 与 TFTP 放置均完成；无阻断项。上板回归按 §8 执行。

---

（完）
