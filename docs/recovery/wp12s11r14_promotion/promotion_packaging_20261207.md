# 晋级封装配方：bridge2 / bridge2_netfilter / xt_physdev / ebtables 三件 + nf_tables 前置（Wave 4-B2）

- 日期：2026-12-07
- 波次：W4-B2（封装与 QEMU 验证；**无上板、无 git、未改台账**）
- 目标内核：#149 scratch（6.18.60，`Image.gz 5402b2ba…`）；生产 #147 未动
- 适用范围：晋级波的 initrd 与 compat `ros.insmod` 启动参数
- 判定：**PACKAGING-READY**（本配方全部行 QEMU 通过；metrics 一项按 REA 证据裁定为「不改」，见 `metrics_packaging_20261207.md`）

---

## 0. 一句话结论

官方 RouterOS 的模块可用性不靠「钉住常驻」，而靠两条能力：**用户态按官方相对路径 insmod** 与 **内核 request_module 走 /sbin/modprobe**。兼容环境的模块树必须同时满足 chroot（/ros）与 initramfs 根（/）两个视图，并为 OpenWrt kmodloader 提供扁平层；本配方按此交付，QEMU 实测 xt_physdev/xt_misc/ebtables 三件在空闲卸载后可重新加载，nf_tables 在用户态前装载后首条防火墙规则即可达内核。

---

## 1. 输入与身份

| 项 | 值 |
|---|---|
| #149 内核 | `Image.gz 5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`；`Module.symvers b2d2f7c8…`；`.config 0e24335f…` |
| 基座 initrd | W2-D3 `initrd-w2d3-k149-bnf.cpio e6f4d537…`（Boot #52 树 + canonical bridge2/bridge2_netfilter/xt_physdev） |
| 本波产物 initrd | `initrd-w4b2-promo.cpio` = `4403234e4bec05192838555c7d5bdc2655ca1d71449f4b97e567b02afcae3221`，193,670,744 B，1,341 成员 |
| 构建脚本 | `work/kernel149/w4b2/w4b2_pack.py` = `580345f3…`（newc 外科式追加/替换，目录条目先于文件条目） |
| 机器可读模块表 | `promotion_module_list_20261207.txt` = `82b30f35…` |
| 启动参数文件 | `promotion_bootargs_20261207.txt` = `934ec793…` |
| 反事实 initrd（仅证据，不晋级） | `initrd-w4b2-metrics1500.cpio 09987f6c…`（替换为固定 1500/read-only metrics 的 scratch bridge2） |

模块哈希以 `promotion_module_list_20261207.txt` 为准（27 件：22 个启动模块 + 5 个按需模块）。

---

## 2. 模块树模型（本配方的核心）

### 2.1 官方 5.6.3 证据

- 官方模块树 `work/rootfs/lib/modules/5.6.3/` 的相对路径即官方约定，例如：
  - `net/bridge/bridge2.ko`、`net/bridge/bridge2_netfilter.ko`
  - `net/netfilter/xt_misc.ko`、`kernel/net/netfilter/xt_physdev.ko`
  - `kernel/net/bridge/netfilter/ebtables.ko|ebtable_filter.ko|ebtable_nat.ko`
  - `drivers/net/{packet_hook,phy_helper,switch,imq}.ko`
  - `net/sched/{cls_fw,cls_linear}.ko`、`kernel/net/sched/sch_htb.ko`、`misc/mesh.ko`
- 官方 `nova/bin/net`（`fc7ab1e5…`）的模块路径字符串表含 `kernel/net/netfilter/xt_physdev.ko`（REA 地址 0x187839）与 `kernel/net/bridge/netfilter/ebtable_filter.ko`（0x186f40）；模块装载助手 `FUN_0002a134` 先试 `kernel/net/ipv4/netfilter/<name>.ko`，再试 `kernel/net/netfilter/<name>.ko`；`libumsg.so` 的 `insmod()`（0x52c40）执行 `/lib/modules/<uname.release>/<相对路径>` + `finit_module`。

结论：**用户态看的是 `/lib/modules/<release>/` 下的官方相对路径**，不是扁平目录。

### 2.2 兼容环境的双根问题

兼容内核的 usermodehelper（request_module）在 **initramfs 根命名空间** 解析 `/sbin/modprobe`；官方用户态则 chroot 到 `/ros`。因此同一模块要同时出现在：

| 路径 | 用途 | 必需性 |
|---|---|---|
| `/ros/<name>.ko` | compat `ros.insmod` 的 `/ros%s` 解析；启动列表 | 启动必需 |
| `/ros/lib/modules/6.18.60/<官方相对路径>` | 官方 net/libumsg 的按需 insmod（chroot 视图） | 重载必需 |
| `/lib/modules/6.18.60/<官方相对路径>` | initramfs 根视图；与官方单一根语义对齐 | 对齐/备用 |
| `/ros/lib/modules/6.18.60/<name>.ko` | chroot 内扁平层（如 chroot 内运行 kmodloader） | 兼容层 |
| `/lib/modules/6.18.60/<name>.ko` | **compat kmodloader 只扫描 `<folder>*.ko` 扁平层**，内核 request_module 必需 | autoload 必需 |

> W2-D3 的 reload 失败根因：其 initrd 把 `xt_physdev.ko` 追加到 `ros/lib/modules/6.18.60/kernel/net/netfilter/`，但没有同时加入父目录条目。newc 解包时父目录不存在，文件条目被静默跳过；而 `net/netfilter/` 下的副本不是 net 期望的 `kernel/` 路径，故规则重加时物理匹配缺失。本波用「目录先于文件」修复并已在 QEMU 归因验证：删除该文件则重加规则失败，恢复则成功。

### 2.3 依赖文件

- `/ros/lib/modules/6.18.60/modules.dep.system`（新加）：官方 moduler 的 `modules.dep.*` 解析格式，行为 `<模块名>: <依赖模块名…>`（无 `.ko` 后缀）。moduler（`nova/bin/moduler`，`modprobed` 为同文件符号链接）在启动时扫描 `/lib/modules/<release>` 下所有 `modules.dep.*`，构建依赖树并用 `finit_module` 装载。
- `/lib/modules/6.18.60/modules.dep`（替换）：保留基座已有 5 行，追加本波全部模块的「相对路径: 依赖相对路径」。注意 **compat kmodloader（OpenWrt ubox）不解析 modules.dep**，此文件用于兼容/PON 约定与人工核对，不承担装载职责。
- 依赖关系（取自各 .ko 的 modinfo depends）：`switch→phy_helper,packet_hook`；`bridge2_netfilter→bridge2`；`xt_misc→packet_hook`；`ebtable_filter/nat→ebtables`；`en7581_fp→switch,packet_hook,phy_helper`；`imq→cls_linear,cls_fw`；`mesh→packet_hook`；`ip6_gre→ip6_tunnel`。

---

## 3. 启动列表与顺序（canonical 文件名）

### 3.1 两段式列表（各占一个 255 B 缓冲）

compat init 的 `cmdline_val()` + `snprintf(buf,0x100,"%s",value)` 决定每个参数值最多 255 B（含 NUL）；`ros.insmodlate` 是独立的第二个 255 B 缓冲，`ros.insmoddelay` 用 32 B 缓冲解析秒数，缺省 45 s。本配方：

```
ros.insmod=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko
ros.insmodlate=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko
ros.insmoddelay=1
```

- `ros.insmod` = **216 B**；`ros.insmodlate` = **80 B**；均低于 246 B 实测安全线，远低于 255 B 硬限。
- 全部为 **canonical 文件名**（`/xt_physdev.ko`，不是 `/xpd.ko`）。W2-D3 实测短名 `/xpd.ko` 行打印成功但模块未加载；canonical 名正常。
- 顺序约束：`bridge2` 在 `switch` 之后；`bridge2_netfilter` 在 `bridge2` 之后；`nf_tables` 在用户态启动前（base 段）；`xt_misc` 在 `packet_hook` 之后；`imq` 在 `cls_linear/cls_fw` 之后；`ip6_gre` 在 `ip6_tunnel` 之后。
- 未进启动列表的按需模块（mesh/ovpn/macsec/ppp_generic/bonding）由各自守护进程按官方相对路径装载；模块树与依赖文件已备齐。

### 3.2 文件名与路径约定

- `/ros/%s` 由 compat init 拼接，条目以 `/` 开头最稳；不带 `/` 时先试 `/ros/<name>`，失败再试相对根路径。
- 模块文件权限：`/ros` 下 0755；`/lib/modules` 下 0644。

---

## 4. nf_tables 前置

- 6.18 的 `nf_tables` 是 `=m`；官方 5.6.3 树中无 `nf_tables.ko`（内建）。若用户态启动前未装载，RouterOS 的 `/ip/firewall/filter` 规则显示 INVALID 且内核无规则（W2-D3 已证）。
- 本配方把 `nf_tables.ko` 放入 base 段（第 6 位，位于 bridge2_netfilter 之后、xt 模块之前）。
- QEMU 实测：启动后**第一次**配置 `/ip/firewall/filter add chain=forward action=drop`，`iptdump` 立即看到 IPv4 filter 表 5 条目（4 条默认 + 1 条新规则），无 INVALID。

---

## 5. 保留/自动加载 parity（结论：不钉住模块）

- 官方 net 在规则删除导致引用归零后会 `rmmod` 对应 xt 模块（`libumsg rmmod` 0x51cec → `delete_module(name, 0x880)`；net 的 `FUN_000e75fc` unloadAll；moduler `FUN_0002707c` 对 EBUSY 重试 10 次 × 100 ms）。
- 规则重新添加时，官方 net 按其静态路径表（`kernel/net/netfilter/<match>.ko`）用 `finit_module` 重新装载；不依赖「模块常驻」。
- 因此晋级封装**不应**用常驻引用钉住三件；正确做法是保证相对路径、父目录与依赖文件齐备，使按需重载必然成功。QEMU 已按「卸载→重载→数据面」闭环验证（见报告矩阵 R2/R3）。
- 扁平层是 compat kmodloader 的补丁式适配：OpenWrt kmodloader 只 glob `<folder>*.ko`，与官方 RouterOS 的模块管理器不同；晋级镜像必须同时提供扁平层，否则内核 request_module 路径对未扁平化的模块失败。

---

## 6. 复现步骤

1. 准备源码与工具链：
   `export PATH=/home/free/xg-040g-md/src/ponwrt/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin:$PATH`
2. 基座：`work/kernel149/w2d3/initrd/initrd-w2d3-k149-bnf.cpio`（`e6f4d537…`）。
3. 生成：`cd work/kernel149/w4b2 && python3 -I w4b2_pack.py`；产物 `initrd/initrd-w4b2-promo.cpio`（`4403234e…`）。
4. 启动参数取 `promo/boot_base.txt` 与 `promo/boot_late.txt`，拼接为 `ros.insmod=` 与 `ros.insmodlate=`，加 `ros.insmoddelay=1`。
5. QEMU 自验（自有实例，端口 239xx）：`run_qemu.sh` 以 `INITRD=<产物> INSTMODS=<base> EXTRA_BOOTARGS="ros.insmodlate=<late> ros.insmoddelay=1"` 启动。
6. 上板前检查：`/proc/modules` 逐项核对（不能只看 `compat: insmod` 行）；`/ros/lib/modules/6.18.60/kernel/...` 与扁平层文件存在；`modules.dep.system` 存在。

---

## 7. 本波 QEMU 验证行（摘要）

| 行 | 断言 | 结果 |
|---|---|---|
| P0 | base 15 + late 7 = 22 模块按序装载；0 Oops/WARN | PASS |
| P1 | 双根 + 扁平层文件存在；modules.dep.system 内容正确 | PASS |
| P2 | nf_tables 用户态前装载；首次防火墙规则达内核 | PASS |
| P3 | xt_physdev 空闲卸载→重加规则自动重载→physdev match 安装 | PASS |
| P4 | 重载后 IPv4 帧 3/3 丢；负例 3/3 转发 | PASS |
| P5 | xt_misc rmmod→modprobe 扁平层重载 | PASS |
| P6 | ebtables 三件 rmmod→modprobe 扁平层按依赖重载 | PASS |
| P7 | 删除 chroot 相对路径文件→重载失败；恢复→成功（归因） | PASS |
| P8 | metrics：br0 MTU 1200/端口 1500，1628B IP → 1196/452（官方有效行为，见 metrics 报告） | PASS |

---

## 8. 晋级清单（哈希以文件为准）

- initrd：`4403234e4bec05192838555c7d5bdc2655ca1d71449f4b97e567b02afcae3221`
- 启动参数：`934ec793c0b83306fe718e2fac51e856e975d6b7b4e68efe82f9579a7fb3d359`
- 模块表：`82b30f358445f8b54fee94bb46d61a7be8fb46470f0c63af9b1548973ecf6249`
- 关键模块：bridge2 `adfb1157…`（21 导出不变）、bridge2_netfilter `630e0878…`、xt_physdev `ca0ae9f8…`、ebtables 三件 `332834e5/719b5f83/1da822e6`、nf_tables `82620a37…`
- 生产 #147 四项哈希未变（Image.gz `1d9d8c86…`、Module.symvers `b2d2f7c8…`、.config `3751ad06…`、.version 147）。

---

## 9. 待证 / 交接

1. **真机上板回归**：真实 lan 口、真实 switch 驱动下的 net 路径表与 moduler 行为；本波仅 QEMU。
2. **ebtables 规则下发**：数据面属 W4-B1 交付集；本波只验证 ebtables 三件的装载/重载可用性，不宣称 ebtables 过滤数据面通过。
3. **扁平层落盘方式**：正式镜像是否接受多份副本的体积；如不接受，可在 init 中以 bind/symlink 实现同一语义，需另行验证 kmodloader 对符号链接的处理。
4. **模块签名/安全启动**：官方镜像未启用模块签名；若后续开启需补充签名步骤。
5. **moduler 的 modules.dep.system 兼容性**：本波只按官方格式静态核对并与 QEMU 启动共存；未触发 moduler 的按需装载路径。

---

（完）
