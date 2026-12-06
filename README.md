# opros_build — XG-040G-MD（Airoha EN7581）RouterOS 镜像构建环境

> **角色**：真机镜像构建环境；**不维护具体源码**。内核后端/补丁来自子模块
> `opros_dev`，通用模块来自子模块 `opros_fwdfast`；本仓负责 FIT/initrd/memtool/
> portinfo/QEMU harness 与项目级文档。
>
> **Provenance**：2026-12-06 从单仓 `opros_fwdfast` @
> `f4effb48cfad41d19df95ddbe3e22346037aa5bc` 拆分；完整历史保留在
> `opros_fwdfast`（原地重构）。设计：`wp12s11r6_split_design.md`
> （sha `cafb2db4…`）。

## 1. 子模块与三仓布局

```
opros_build/
  opros_dev/         # 子模块：平台后端 + 内核补丁/defconfig/DTS + ponwrt 子模块
    ponwrt/          #   嵌套子模块 pin f6977f2
  opros_fwdfast/     # 子模块：通用模块（packet_hook/phy_helper/switch/bridge2/...）
  base/              # PONWRT 基线锚点
  build/             # FIT/initrd/memtool/portinfo/构建编排
  harness/           # QEMU/punt-race/fixtures/gate 薄封装
  docs/              # 项目级文档与板级证据（AGENT_RULES/RESEARCH-STATE/board/campaign/...）
```

克隆：

```bash
git clone --recursive git@192.168.50.112:free/opros_build.git
cd opros_build
git submodule update --init --recursive
git submodule status --recursive
# 期望：opros_dev @<pin>, opros_fwdfast @<pin>, opros_dev/ponwrt @f6977f2
```

**生产构建不得使用 `--remote`**（会浮动到上游 HEAD，破坏 pin 与哈希复现）。
`--remote` 只允许在一次性 clone 中做漂移侦察。

## 2. 当前基线（#147，2026-12-06）

| 项 | 值 |
|---|---|
| 内核 | Linux 6.18.60 `#147`；`Image.gz` `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` / 17,089,243 B |
| `System.map` | `1e99dc1cca91ec4af6937c58974658c887a4116867d94e4394c6cec2de279d56` / 2,970,103 B |
| defconfig | `3751ad06a53c52f20f7953f4f01ff6eab583a14e091d52a9a4b6ff4e4e5a76d1` / 134,126 B（`CONFIG_BRIDGE=n`、`CONFIG_MACSEC=m`） |
| `Module.symvers` | `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` / 565,219 B |
| 生产 FIT（Boot #51） | `xg-md-fwdfast-p0-wp12s11r12-boot51.itb` `e9b97f202b37f81b6f60ff51f229b8cdca4df3a24496280580cc1b2922115c18` / 126,866,183 B |
| 生产 initrd | `b6c836f26a597af49a601e7f4e38ef2b03178f33cb7fc7286297e40bc5ecc658` / 109,750,828 B（1,178 成员，已裁 5.6.3） |
| 板级证据 | `docs/board/reports/board33_wp12c51/`（Boot #51：macsec PASS、ovpn 控制面 PASS/数据面 E、容量 PASS） |

## 3. 构建流程（按序）

### 3.1 前置

- Linux x86_64 构建机；PONWRT 工具链
  `opros_dev/ponwrt/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl`；
- `patch`（GNU patch 2.7.6）、`mkimage`、`dtc`、`qemu-system-aarch64`、Python 3；
- 官方 RouterOS 7.26beta7 材料（用户自备；见 §8）。

```bash
B=$(pwd)
D=$B/opros_dev
F=$B/opros_fwdfast
```

### 3.2 PONWRT 树补丁与构建

```bash
cd "$D/ponwrt"
git apply --check "$D/upstream/ponwrt/patches/0001-xg040g-md-ponwrt-target-changes.patch"
git apply         "$D/upstream/ponwrt/patches/0001-xg040g-md-ponwrt-target-changes.patch"
make -j"$(nproc)"
K="$D/ponwrt/build_dir/target-aarch64_cortex-a53_musl/linux-airoha_an7581/linux-6.18.60"
```

> PONWRT pin 是 `f6977f2947eb355b106470354feae3d14868fbdd`；补丁 14 个 diff。
> 只跑 `make target/linux/prepare|compile` 的最小路径仍为**假设/待证**，runbook
> 使用完整 `make`。

### 3.3 内核补丁（reduced 主补丁 + K1 + 0004）

```bash
cd "$K"
patch -p1 -E < "$D/kernel/patches/0001-xg040g-md-realdev-vs-ponwrt.patch"   # 98 文件，无 net/bridge
patch -p1    < "$D/kernel/patches/0001-ros-compact-link-notify.patch"
patch -p1    < "$D/kernel/patches/0002-ros-ppp-siocgpppstats-44b.patch"     # K1
patch -p1    < "$D/kernel/patches/0004-kconfig-bridge2-module-deps.patch"
cp "$D/kernel/config/xg-040g-md-realdev.config" .config
```

- **不再应用 sentinel `0003`**：bridge2 模块化后语义已折叠进
  `opros_fwdfast/modules/bridge2/`（`BR_NOSWITCH=0xffff`、`u16 switch_group`）。
- 主补丁 reduced 由 full-116 删除 `net/bridge/*` 18 条得到；full-116 仅作历史审计，
  见 `opros_dev/kernel/patches/history/`。
- 补丁含 5 个 CRLF 文件块（GNU patch 依赖其触发 CR 忽略启发式）；**不要做换行归一化**。
- K1 与平台补丁都触及 `ppp_generic.c` 的不同 hunk，顺序固定“平台先、K1 后”。

构建：

```bash
export PATH="$D/ponwrt/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin:$PATH"
export STAGING_DIR="$D/ponwrt/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl"
make ARCH=arm64 CROSS_COMPILE=aarch64-openwrt-linux-musl- -j"$(nproc)" Image.gz modules
```

`.version` 是构建计数器（读→加 1→写回）；逐字节复现 #147 还要求同工具链、同配置、
同路径；生产验收以保存的 artifact 为准。

### 3.4 通用模块（opros_fwdfast）

```bash
export KDIR="$K"
export TOOLCHAIN="$STAGING_DIR"
"$F/modules/build_all.sh"
# 顺序：packet_hook → phy_helper → switch_work_c6 → bridge2
#       → cls_linear → cls_fw → imq → 其余 → mesh → ovpn
```

- `bridge2` 必须在 packet_hook 之后；官方装载位置在 switch 之后
  （官方 bridge2.ko 链接期导入 packet_hook 13 符号与 switch 2 符号）。
- 构建脚本在每轮 modpost 前后备份/恢复 `Module.symvers`，结束复核 `b2d2f7c8…`。
- 多仓路径自检：`CHECK_ONLY=1 "$F/modules/build_all.sh"`。

### 3.5 平台后端与 bonding（opros_dev）

```bash
export KDIR="$K" TOOLCHAIN="$STAGING_DIR" COMMON="$F/modules"
"$D/modules/build_backend.sh"          # en7581_fp.ko（alder_eth 默认不构建）
```

bonding.ko 是 **build-time** 构建（补丁不留在内核树）：

```bash
cp "$K/Module.symvers" /tmp/Module.symvers.bak
cd "$K"
patch -p1 < "$D/kernel/patches/wp12c19r_bond_enslave_align.patch"
patch -p1 < "$D/kernel/patches/wp12c19t_bond_release_reopen_align.patch"
make -C "$K" M="$K/drivers/net/bonding" ARCH=arm64 \
     CROSS_COMPILE=aarch64-openwrt-linux-musl- modules
patch -R -p1 < "$D/kernel/patches/wp12c19t_bond_release_reopen_align.patch"
patch -R -p1 < "$D/kernel/patches/wp12c19r_bond_enslave_align.patch"
cp /tmp/Module.symvers.bak "$K/Module.symvers"
```

产物 `bonding.ko` = `f684d450…`/1,280,216 B。

### 3.6 initrd（5.6.3 裁剪约定）

1. 用**用户自备**的官方 RouterOS 7.26beta7 rootfs 转制基线 initrd（本仓不提供）；
2. 用 `build/initrd/b18_patch_initrd.py` / `mkinitrd_trim_ovpn.py` 替换成员；
3. **生产 initrd 必须排除 `*/lib/modules/5.6.3` 参考树**（Boot #50 ENOSPC 根因；
   400 成员 / 11,111,437 B）。规则与证据见 `build/initrd/TRIM_563_CONVENTION.md`；
4. 用 `verify_initrd_boot51.py` 做独立成员证明。

当前成员来源（子模块布局）：

| initrd 成员 | 源路径 |
|---|---|
| `packet_hook.ko` | `opros_fwdfast/modules/packet_hook/packet_hook.ko` |
| `phy_helper.ko` | `opros_fwdfast/modules/phy_helper/phy_helper.ko` |
| `switch.ko` | `opros_fwdfast/modules/switch_work_c6/switch.ko` |
| `bridge2.ko` | `opros_fwdfast/modules/bridge2/bridge2.ko` |
| `mesh.ko` / `ovpn.ko` | `opros_fwdfast/modules/{mesh,ovpn}/…ko` |
| `xt_misc.ko` / `cls_fw.ko` 等 | `opros_fwdfast/modules/…` |
| `en7581_fp.ko` | `opros_dev/modules/en7581_fp/en7581_fp.ko` |
| `bonding.ko` | `$K/drivers/net/bonding/bonding.ko`（build-time 产物） |
| `ppp_generic.ko` | `$K/drivers/net/ppp/ppp_generic.ko` |
| `macsec.ko` | `$K/drivers/net/macsec.ko`（#147 `CONFIG_MACSEC=m`） |

官方 loader 解析 `/ros/lib/modules/6.18.60/…`（chroot `/ros`）；mesh/ovpn/macsec
等需同时放内核命名空间与 `/ros` 镜像路径。

### 3.7 FIT（ITS 0x87000000 规则）

- 当前生产 ITS：`build/fit/xg-md-fwdfast-p0-wp12s11r12-boot51.its`；
- **U-Boot 装载基址唯一允许 `0x87000000`**；`0x86000000` 在 Boot #50 被 LMB
  `trying to overwrite reserved memory` 拒绝，`0x88000000` 亦禁用；
- 内存映射：kernel `0x82000000`、fdt `0x8FC00000`、ramdisk `0x90000000`；
- 新 ITS 必须用 `fit_layout_check_boot51.py` 检查 6 区不重叠、均在 512 MiB DRAM、
  FIT 源区位于 Boot #50 已证明区间 `[0x87000000,0x8F3A5D6F)` 内；
- 生成模板可用 `build/fit/gen_its.py`（`--kernel/--fdt/--ramdisk`），再 `mkimage -f`。

```bash
tftpboot 0x87000000 xg-md-fwdfast-p0-wp12s11r12-boot51.itb
bootm 0x87000000
```

## 4. QEMU / 门禁

```bash
export INITRD=<patched initrd.cpio>
export KDIR=<patched kernel tree>
export QEMU_DIR=$PWD/harness/qemu
$QEMU_DIR/wp12c19r_run.sh start
"$PWD/harness/gate/run_gate.sh"      # 薄封装：构建 wp12merge_gate.ko（源码在 opros_dev）
```

QEMU fixture：`harness/fixtures/virt-qemu-2g2c.dtb`（sha `7c1859f6…`）；
3 级子模块 pin 通过 `git submodule status --recursive` 核对。boot / merge gate
的详细判据见 `harness/README.md`、`docs/RESEARCH-STATE.md` 与板级报告。

## 5. 产物哈希（#147 基线）

| 产物 | sha256 | 大小 |
|---|---|---|
| `packet_hook.ko` | `315586dcec081f900657ea30405604c4345f3965ad45fe92e4719858a3899a4e` | 1,308,744 B |
| `bridge2.ko` | `1937f1866a72da31bea012890a0eedaaafa2270d958717803a369b11ec5b6027` | 3,241,824 B |
| `switch.ko` | `678f0e0d5a411cc49843566a5879099691b66d1dbcebfee0603ebe727aa9f039` | 549,336 B |
| `en7581_fp.ko` | `9b87d899dc4f8bf8e383cb7db14ea0dd5f8aa4edf1cc3c73599b973f1eaa6450` | 1,359,848 B |
| `bonding.ko` | `f684d450bb3f2853adb200fbb96e25c0836951f2f418972beafa527fbd372dac` | 1,280,216 B |
| `ppp_generic.ko` | `6f9851ace2f1bc3a6c1c304cbcb1c8f1e8c4cd65a20e991859981829695420cb` | 556,816 B |
| `mesh.ko` | `f12cb6d77b031159719c316db7a661ae95a527717f913dc310657d69a5f861b4` | 320,992 B |
| `ovpn.ko` | `e59b61cf3e29d11a9bd20cd7d9b2dd846b85a302cb5c27da6166a9b094aeb141` | 511,408 B |
| `macsec.ko` | `a985c919bcc5280a61f370a0913d2b72d4b836423618387d77fd13e7fc5943dd` | 454,456 B |

## 6. 构建脚本与路径纪律

| 文件 | 作用 |
|---|---|
| `build/build_modules.sh` | 两阶段编排：fwdfast `build_all.sh` → dev `build_backend.sh`，统一产物哈希 |
| `build/fit/gen_its.py` | 由 `--kernel/--fdt/--ramdisk` 生成 ITS（默认 Boot #51 地址） |
| `harness/gate/run_gate.sh` | `wp12merge_gate.ko` 薄封装（源码在 `opros_dev/tests/`） |
| `build/initrd/*`、`build/fit/*` | 成员替换/裁剪/布局校验 |
| `build/memtool/*`、`build/portinfo/*` | `.mem` 工具 / portinfo |

可执行脚本必须用环境变量或相对路径；`/home/free` 只允许作为文档历史引文出现。
`CHECK_ONLY=1` 可用于 layout 冒烟（不编译）。

## 7. 已知未闭环（与 #147/Boot #51 对齐）

1. **ovpn 数据面**：官方 add/控制面 PASS；CBC/GCM 真实密文 HMAC/解密 E
   （Boot #51 Gate 2）。
2. **bridge2_netfilter**：官方独立 `bridge2_netfilter.ko` 尚未移植；桥 iptables
   （非 ebtables）暂缺。
3. **ebtables 模块化**：内核不再构建 `ebtables.ko` 家族；#142 期预编译件在 #146/#147
   可装载，长期需外部模块重建。
4. **bridge2 3 个 MikroTik 私有 helper ABI** 精确性待证（无消费者）。
5. **`switch_sched_mc_flood_update`**：bridge2 中仍为 TODO（现有 switch.ko 已导出）。
6. **alder_eth** 仅 IPQ9574 参考，默认不构建；Marvell 不做 SDK/88E/88X 恢复（用户裁定）。
7. **`docs/board/reports/board30..33`** 体量大（证据包）；已按设计 D9 全量保留。

## 8. 外部输入（不包含）

官方 RouterOS bundle/rootfs/`.mem`、由 rootfs 转制的 initrd、FIT/ITB 成品、许可证/
身份/密钥、构建产物（`.o/.ko/.cmd/Module.symvers` 等）、串口原始日志/证据目录。
本仓只含工具、脚本、文本报告与项目级文档。

## 9. 校验与纪律

- `SHA256SUMS`：本仓 tracked 内容（子模块 gitlink 与自身除外）；
  `git submodule status --recursive` 记录三 pin；
- 补丁 dry-run：PONWRT `git apply --check` 14/14；reduced 0001 `98/98 rc=0`；
  compact/K1/0004/bonding 按 runbook 顺序 dry-run；
- credscan：交付前扫描凭据模式，结果记录在 `MANIFEST.md`；
- 不重写历史、不 force-push；单仓历史保留在 `opros_fwdfast`。
