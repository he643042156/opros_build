# Boot #59 前置修复 — PON probe-defer 根因闭环与 Phase B 修复 FIT

- 文档：BOOT59-PON-PHASEB-FIX-20261207
- 日期：2026-12-07（CST；服务器 ax3lab）；板卡 XG-040G-MD（Airoha EN7581）
- 性质：Wave 9-A；Boot #58 根因闭环（S-10：证据先行）+ 修复 FIT 构建 + QEMU 预验（S-5）；纯服务器侧（无板卡 / 无 git / 无 TFTP / 无串口 / 无锁）
- 输入（sha256）：
  - Boot #58 报告 `36e12ab210060dbb4b7b3eeca77276b61fe2e07b7b5186a4265d9f04adb34eeb`
  - Phase B 实施报告 `c476ed187f1ed01785acdfa2ac5c7d3ccf8d5a274b5c410b918d5d55c9bceeec`
  - m18 真机 boot log `/home/free/real/m18e_boot.log`；m18e FIT 的 FDT（自 `/srv/tftp/m18e.itb` 提取）sha256 `eb7661e48601b67e9077884e41ea70339275532446a384ff229507f3dfd0296f`
  - 当前 r70 参考源 `openwrt-pon-drivers@47ad31349807099cf84c8ca9fb1a3f10120ef9ee`
  - 当前 DTS `$K/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts` sha256 `7dca67131553cbe85d762f0d691eb5067465b84efd91f326c950d059bddeda3b`
  - 内核 #149 config sha256 `0e24335f99e5b4e3c76962b1022ff535640b03cfb6aced24eb2f67d60090bc78`
- 交付根：`$S/pon_campaign/phaseb_fix_20261207/`，其中 `$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 内核源：`$K = /home/free/xg-040g-md/fwdfast_rea/work/kernel149/linux-6.18.60-149-src`

## 0. 结论摘要

| 行 | 内容 | 判定 |
|---|---|---|
| 根因 | r70 DTS 新增的两处 PON nvmem consumer 引用，在 UBI 卷不可 attach 时经 nvmem core 永久返回 `-EPROBE_DEFER` | **CONFIRMED**（含对 #58 结论的细化） |
| PATH A | boot flow 内只读 attach UBI：**不可行**。内核 1.7 s 已自动 attach mtd3，PEB 741 image_seq 不符 → `-EINVAL`；m18 同错；UBI 无忽略 image_seq 的参数；绕过需改内核源码（主 agent 决策门）或擦写 flash（PON R2 禁止） | **BLOCKED（证据确定）** |
| 决策 | PATH B（B1）：恢复 m18 时代 DT 语义——移除两处 consumer nvmem 引用；**驱动零改动**（m18 与 r70 两文件逐字节一致） | **DONE** |
| 模块/内核 | 未重建、未修改：kernel #149 `5402b2ba…`、initrd `ecc92144…`、Module.symvers `b2d2f7c8…` 全部逐字节不变；PON 模块哈希与 Phase B 相同 | **N/A**（无模块变更） |
| FIT | validation `b81632a6…` / 121,430,327 B；leds `1d3f1030…` / 121,430,319 B；布局 PASS | **READY** |
| QEMU | 26 模块、0 Oops/WARN/BUG、`.mem`/`/init` 双修复保持、launcher 129 s 诚实超时、provider/nvmem 风暴 0 行 | **PASS** |
| 真机 | 修复后的 probe 成功与否需 Boot #59 板证（本波不占板） | **待证** |
| 终判 | **PHASEB-FIX-READY**（修复工件就绪；真机结论由 Boot #59 给出） | |

一句话：Boot #58 的 `-EPROBE_DEFER` 不是驱动退化了 fallback，而是 r70 板级 DTS 给 xpon/en7572 新增了指向 UBI 卷 `nvmem-layout` 的两个 consumer 引用；本板 UBI 因 flash 上 image_seq 冲突（PEB 741）在 1.7 s attach 失败，provider 永不注册，于是 `-517` 永久化。按 m18 实机证据（同一驱动、DTB 无这两个引用、走 erased fallback 后 `los=0x01`、xpon 正常绑定），本波以 DT parity 方式修复，内核/模块/initrd 零改动，仅重建两个修复 FIT；QEMU 全项通过，Boot #59 板证 runbook 见 §4。

## 1. 根因确认（含对 Boot #58 结论的细化）

### 1.1 失败链（确定性）

1. PON 三模块在 compat `ros.insmodpondelay=45` 后载入；`en7581_fp` provider 已就绪（Board #58：`[52.626655] airoha-xpon 1fb64000.ethernet: PON data path uses the en7581_fp provider`）。
2. `airoha_xpon_probe()` → `airoha_xpon_identity_init()`（r70 `airoha-xpon-main.c:617`）→ `devm_nvmem_cell_get(dev, "pon-serial")`（`airoha-xpon-identity.c:57`）；`en7572_probe()` → `en7572_load_bob()` → `devm_nvmem_cell_get(dev, "calibration")`（`airoha-en7572.c:391`）。
3. 两个 cell 分别是 `ubi-volume-factory`（volname **"ri"**）下的 `pon-serial@1a`，与 `ubi-volume-bosa` 下的 `calibration@2`（DTS:1042-1075）；其 nvmem provider 设备是 UBI 卷设备。
4. UBI 未 attach（§1.2），UBI 卷设备不存在；nvmem core 在 nvmem bus 上找不到对应设备即返回 `-EPROBE_DEFER`（`drivers/nvmem/core.c:1101-1112`）；layout cell 查找失败时同样按 `nvmem->layout ? -EPROBE_DEFER : -ENOENT` 返回（`core.c:1452-1461`）。
5. 两个驱动均原样上抛 `-EPROBE_DEFER`（identity.c:58-61；en7572.c:392-395）→ 两设备永久 defer；driver core deferred-probe 循环约 100 Hz；`PON resources bound` 0 次。

### 1.2 UBI 实际是“尝试 attach 并失败”，不是“没人 attach”

Board #58 串口与 m18 串口逐行同构：

- `0x000000020000-0x000010000000 : "ubi"`（mtd3）
- `ubi0: attaching mtd3`
- `ubi0: fixable bit-flip detected at PEB 257`
- `ubi0 error: scan_peb: bad image sequence number 1755713388 in PEB 741, expected 1854686369`
- `ubi0 error: ubi_attach_mtd_dev: failed to attach mtd3, error -22`

证据位置：Board #58 `serial/b58-boot58.log:459-476`；m18 `m18e_boot.log:1766-1783`。

内核判定点：`drivers/mtd/ubi/attach.c:1053-1057` —— `image_seq && ubi->image_seq != image_seq` 即 `ubi_err(...) + return -EINVAL`。该检查用于识别“flash 上混有另一 UBI image 的残留 PEB”。UBI 模块参数只有 `mtd` / `fm_autoconvert` / `fm_debug`（`drivers/mtd/ubi/build.c:1657/1675/1677`），**没有**忽略 image_seq 的只读开关；mtd-utils `ubiattach` 亦无对应选项。

内核 #149 配置并非缺项：`CONFIG_MTD_UBI=y`、`CONFIG_MTD_UBI_NVMEM=y`、`CONFIG_MTD_UBI_BLOCK=y`、`CONFIG_MTD_UBI_FASTMAP=y`、`CONFIG_NVMEM_LAYOUTS=y`（fixed-layout 内建，`drivers/nvmem/layouts/Makefile` 以 `CONFIG_NVMEM_LAYOUTS` 编译）。

结论：**PATH A（boot flow 内只读 attach UBI）在当前 flash 内容上不可实现**。要让它成功，只有两条路：改内核源码放宽 image_seq 检查（内核重建 = 主 agent 决策门），或对 flash 做擦写/重格式化（PON R2 禁止）。m18 时代现场同样是 attach `-22`，并非 UBI 可用。

**attach 序列与 nvmem 注册机制（仅记录，未执行）**：`/proc/mtd` 的 mtd3 名为 `ubi`，与 DTS `partition@20000` 的 `compatible = "linux,ubi"` 匹配；内核内建 UBI 的 mtd notifier 已自动执行等价于 `ubiattach -m 3 -d 0` 的只读扫描，并在 `scan_peb` 的 image_seq 比较处返回 `-EINVAL`（无任何参数可跳过）。假如 attach 成功，流程为：`ubi0` 卷设备出现（volname `ri`/`bosa`）→ of_platform 按 `volumes` 子节点创建 UBI 卷设备 → 卷的 `nvmem-layout`（`compatible="fixed-layout"`，随 `CONFIG_NVMEM_LAYOUTS=y` 内建）注册 nvmem 设备 → `pon-serial@1a { reg=<0x1a 0x0c> }`、`calibration@2 { reg=<0x2 0x200> }` 按 reg 暴露为 cell → `of_nvmem_cell_get()` 找到卷设备后返回 cell。该路径在本板不可达。

### 1.3 m18 vs r70：驱动没有退化，退化在 DT

- 服务器上的 m18 时代源树与 r70 参考源的这两个文件 **diff 0 行（逐字节一致）**：
  - `/home/free/xg-ros/build/wp12a/pon-k6/xpon/airoha-xpon-identity.c`（以及 `/home/free/xg-ros/build/wp12f2/group3/xpon/`）
  - `/home/free/xg-ros/build/wp12a/pon-k6/frontends/airoha-en7572.c`（以及 `wp12f2/group3/frontends/`）
  - PONWRT feed `/home/free/xg-040g-md/src/ponwrt/feeds/pon_drivers/...`（mtime 2026-11-17，早于 m18e.itb 的 2026-11-21）
- m18e FIT 的 FDT 中，`ethernet@1fb64000` 与 `optical-front-end@50` **没有** `nvmem-cells` / `nvmem-cell-names` 属性；而 `ubi-volume-factory/nvmem-layout/pon-serial@1a`、`ubi-volume-bosa/nvmem-layout/calibration@2` 节点仍在（证据 `evidence/m18_dtb_pon_nodes.txt`，FDT sha `eb7661e4…`）。
- 因此 m18 驱动拿到的是 `-ENOENT`（属性不存在）：
  - identity：`-ENOENT` 被静默忽略（`identity.c:62-65`）；m18 日志中 `default PON serial` 警告计数 = 0，`serial_source="none"`，xpon 继续 probe。
  - en7572：打印 `PON calibration NVMEM is unavailable (-2); using erased stock-compatible BOB`（`en7572.c:397-401`），A0/A2 空区告警，`BOB using erased fallback: A0=empty A2=empty`（`en7572.c:436-446`）；随后 MD32 启动 `los=0x01`（m18 log:1892-1894）。
  - m18 xpon 随后绑定成功：`PON LED triggers registered: pon0-…`、`omci0`/`oam0` registered、`PON resources bound to pon0`（m18 log:115-119）。
- r70 的 `en7581-xg-040g-md-fp.dts` 在这两个 consumer 节点新增了引用（DTS:653-654、973-974）→ 同一驱动从 `-ENOENT` 变成 `-EPROBE_DEFER`；因 UBI 永不 attach，`-517` 永久化。

**细化后的根因**：不是“r70 驱动丢掉了 absent-cell fallback”，而是“r70 板级 DTS 新增了两处 nvmem consumer 引用，而该引用在本板 UBI attach 失败的前提下永远无法解析”。P-B-05 主因成立；P-B-04（校准源）为伴。

## 2. 决策

- **PATH A：BLOCKED**（§1.2；非配置缺失，非未尝试）。
- **PATH B：采用 B1（DT parity）**——移除两处 consumer 引用（以及一条随引用失效的注释），完整恢复 m18 时代 DT 语义。
  - 为什么不打“驱动补丁”（B2）：m18 证据证明 vendor 时代驱动本身并无“absent-cell fallback 被 r70 丢弃”的事实（两文件 diff=0）；被丢弃的是 m18 的 **DT 形态**。给参考源加 bounded `-EPROBE_DEFER` 兜底属于无依据的额外偏差，还需重建模块/initrd，违背“最小、可回滚、与 m18 对齐”。
  - B1 的直接效果：两个 probe 在首次尝试即得到 `-ENOENT`，走 m18 既有 fallback；deferred-probe 风暴在源头消失（预期 0 次重复）。
- **保留的未竟项（待证）**：真实工厂 identity/calibration 读取。当前 flash 的 UBI 不能 attach，因此真实 `ri` 卷数据在 boot flow 内不可得。后续可选：
  - (a) 只读 userspace raw-UBI 扫描器（不改内核/驱动；读出 serial 后经 `ponctl identity set`/sysfs 注入；calibration 仍只能 erased fallback）；
  - (b) 内核对 image_seq 不匹配的只读容忍补丁（内核重建 = 主 agent 决策门）。
  - 两者均不在本波范围，记为 P-B-09（待证）。

## 3. 实施记录

### 3.1 DTS 源补丁

- 补丁文件：`patches/0001-dts-xg-040g-md-drop-pon-nvmem-consumer-refs.patch`，sha256 `9a098c4ebdfb0fe17e4f8b99f08bd0b7da16f61e5c2054c4595cbe9ea195667e`
- 内容：
  - `ethernet@1fb64000`：删除 `nvmem-cells = <&pon_serial>;`、`nvmem-cell-names = "pon-serial";`
  - `optical-front-end@50`：删除其紧邻注释、`nvmem-cells = <&pon_calibration>;`、`nvmem-cell-names = "calibration";`
- 基线 DTS `7dca6713…`；补丁后工作副本 `dtb/en7581-xg-040g-md-fp.fix.dts` sha256 `3035dd6fc3b7082f46cc9e4cccb9eddf00f0de525c626b5d9a546250324d17f9`
- `$K` 只读，未修改；补丁仅记录 + 工作副本，可回滚。

### 3.2 生产 FDT 的最小二进制修改

- 基线：Phase B 生产 FDT `prod-83ba0217.dtb` sha256 `83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08`
- 以 `fdtput -d` 删除同 4 个属性 → `dtb/prod-fix.dtb` sha256 `89618c7d5258f8661e7f84758f0a68b22d3d71590f3a198add5e90e9969a48fc`，24293 → 24213 B（-80 B）
- 语义验证：`dtc -I dtb -O dts -s` 规范化后 diff 恰为这 4 个属性删除，无其他差异
- LED 变体：Phase B `dtb-phaseb-leds.dtb` sha256 `53353bb16998af4844345ac52bb72c7f2c117d0c9c0cfe4b07425efb78010fea`，同样删除 → `dtb/leds-fix.dtb` sha256 `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244`；三个 `eth5-*` trigger 改名保留
- 从补丁后 DTS 重新编译亦成功（`dtb/compiled-from-fix-dts.dtb` sha256 `9549d477…`）；其与 prod-fix 的语义差仅为 `/chosen bootargs`（生产 FDT 为旧版字符串，U-Boot 瞬态 setenv 覆盖）与 dtc 重新分配的 phandle 编号。为使 Boot #59 的 DTB 相对生产 FDT 只有预期改动，FIT 采用 **生产 blob 的 fdtput 结果**。

### 3.3 内核 / 模块 / initrd 未变

- 内核 #149 `Image.gz` sha256 `5402b2ba…`（17,088,104 B）；initrd `ecc92144…`（104,316,208 B，1326 成员）逐字节沿用；Boot #57 双修复（官方 `.mem` + option 布局 `/init`）保持。
- **无模块重建**：`build149/Module.symvers` 仍为 `b2d2f7c8…`，与 `Module.symvers.bak_phaseb` 逐字节一致；PON 模块哈希与 Phase B 相同（core `9bee641b…`、en7572 `80123708…`、xpon `d1dd4c56…`）；`pon_xpon_src`/`pon_frontend_src` 未编辑。
- **R-08**：本波未改任何模块源（0 个变更文件），无需 server→Windows 镜像同步（N/A）。
- 因无 attach 步骤（PATH A 被证伪）且无模块载荷变化，initrd 以 `ecc92144…` 原样复用即满足“保留 Boot #57 双修复 + 全部 Phase B 增项”。

### 3.4 Boot #59 FIT

- ITS：`fit/fix-validation.its`（sha `2a78c3a3…`）、`fit/fix-leds.its`（sha `cc729a22…`）
- 产物：
  - `fit/xg-md-phaseb-fix-k149-validation.itb` sha256 `b81632a657df71814af32e33ff5ae2615df84ff3fd087daf86be905cb7fed400`，121,430,327 B
  - `fit/xg-md-phaseb-fix-k149-leds.itb` sha256 `1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4`，121,430,319 B
- `dumpimage`：kernel 17,088,104 B、fdt 24,213 B、ramdisk 104,316,208 B；提取的 fdt 哈希分别等于 `89618c7d…`（validation）/ `cd34284b…`（leds）
- 布局（FIT 装载 0x87000000）：validation `fit_end=0x8e3ce136`、距 fdt 装载 0x8fc00000 余 25,370,313 B；leds `fit_end=0x8e3ce12e`、余 25,370,321 B；`ramdisk_end=0x9637bd2f`、距 0xA0000000 余 164,119,248 B；**PASS**（`fit/fix_layout_check.json` sha `560cdb10…`）

### 3.5 QEMU（自有实例；S-5）

- 配置：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`；kernel #149 `5402b2ba…`、virt DTB `7c1859f6…`、initrd `ecc92144…`；`ros.dbgsh=27992`；端口 27990-27994，socket `/tmp/pbfix9-*`（与常驻 AX3 QEMU / 板卡代理隔离）。
- 结果（`qemu/console.log` sha256 `997c8fac1cb33a39ac1d44f0667b345da24b2bd071b9e1a545e2d87cb10724b3`，42,557 B；另有 run1 对照 `console-run1.log` sha `4691f12d…`）：
  - guest `/proc/modules | wc -l` = **26**；`ls /sys/module` 命中 `airoha_pon_frontend_core`、`airoha_en7572`、`airoha_xpon`、`en7581_fp`、`packet_hook`、`switch`（另有 `airoha_eth` 内建同名模块）
  - guest `dmesg` crash 模式计数 **0**；console crash 模式计数 **0**
  - `.mem = 77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`、`/init = 343dc26918f133878af76c5338007fd28dff8c45fac39dc1b51830a41234677f`（Boot #57 双修复保持）
  - `compat: pon insmod now` 1 次；compat insmod 共 25 行；option 修复两条日志各 1 次
  - launcher：`pon-launch: starting`；`[129.117388] pon-launch: timeout after 120s: eth5 xpon/omci0 absent; no kernel PON backend, not starting airoha-pond`（诚实失败，无假 online）
  - `PON data path uses` 0 行、`nvmem` 0 行（QEMU virt 无 EN7581/xpon 设备节点；属预期）
- 范围限制：QEMU virt 无 EN7581 PON 设备、无名为 “ubi” 的 mtd，因此真实 UBI attach、probe、QDMA1/GDM2/PCS/oracle 语义不可验证；这些留 Boot #59。attach 步骤不作为本修复的一部分（PATH A 被证伪），故 QEMU 的“attach 干净失败”项记为 N/A。

## 4. Boot #59 真机 runbook

### 4.1 镜像

- 推荐：`xg-md-phaseb-fix-k149-leds.itb` sha256 `1d3f1030…` / 121,430,319 B（LED trigger 与驱动 `eth5-*` 命名一致，满足 LED 验收）
- 备选：`xg-md-phaseb-fix-k149-validation.itb` sha256 `b81632a6…` / 121,430,327 B（生产 FDT；trigger 仍为 `pon0-*`，LED 绑定不成立，其余同）
- 建议 TFTP 路径：`/srv/tftp/xg-md/xg-md-phaseb-fix-k149-leds.itb`（由主 agent 放置；本波未触碰 TFTP）

### 4.2 启动

- R-06 全套：单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only、U-Boot **瞬态** `setenv`、不 `saveenv`。
- bootargs：**逐字复用 Boot #58 的 959 B 行**（文件 `$S/board58_pon_20261207/00_preflight/bootargs_b58.txt` sha256 `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`，行内容 sha256 `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）。本修复不需要任何 bootargs 变化：

```
console=ttyS0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.netif=eth4 ros.cpuhide=1 ros.norename=1 ros.dbgsh=2222 ros.ip=192.168.50.136 ros.netmask=255.255.255.0 ros.gw=192.168.50.1 ros.insmoddelay=1 ros.insmod=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko ros.insmodlate=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko sysrq_always_enabled=1 ros.netlater=10 panic=0 panic_on_warn=0 ubi.fm_autoconvert=1 ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko ros.insmodpondelay=45
```

- `tftpboot 0x87000000 …` → 断言 `Bytes transferred = 121430319`（leds）或 `121430327`（validation）→ `bootm 0x87000000`。

### 4.3 预期串口（判定依据）

- UBI 失败的 6 行原样保留（与 #58 相同；**预期，不是回归**）。
- PON 载入（约 52-56 s）后，以下消息各出现 **恰 1 次**，无重复：
  - en7572：`PON calibration NVMEM is unavailable (-2); using erased stock-compatible BOB`；`BOB A0 calibration area is empty; …`；`BOB A2 calibration area is empty; …`；`BOB using erased fallback: A0=empty A2=empty`；`MD32 started …`；`MD32 initialized, chip=0x1388 … los=0x01 …`；`state[probe] …`
  - xpon：`PON data path uses the en7581_fp provider`；`PON LED triggers registered: eth5-registration, eth5-los, eth5-online`；`OMCI raw-PDU interface omci0 registered; …`；`OAM raw-PDU interface oam0 registered; …`；`PON resources bound to eth5; mode=xgpon, MAC irq=…, PHY irq=…`
- 无 `default PON serial` 警告（`-ENOENT` 静默，与 m18 一致）；默认 identity 为 `none`，由 launcher/ponctl 设置。
- launcher 应在 120 s 窗口内看到 eth5/xpon/omci0 并启动 `airoha-pond`（不再超时）。
- **风暴预算与中止判据**：正常启动串口应 ≤ ~250 KB；若 `PON data path uses` 计数 > 2，或 5 分钟内串口 > 1 MB，即判定修复未生效 → 立即按 §4.5 回退并抓取现场。修复生效时 deferred-probe 重复行应为 **0**。

### 4.4 验收行（Boot #58 b/c/d 重跑 + 诚实状态）

- **b**：`PON resources bound to eth5` ≥ 1；`/sys/class/net/eth5/xpon` 存在；provider 行恰 1 次；无 deferred-probe 刷屏；`QDMA1 started` 仍见。
- **c**：`omci0`/`oam0` 存在；genl family `xpon`（若 guest 仍无 auth-free genl 工具，按 #58 口径记 PENDING）；`/sys/class/leds` 可见 `eth5-*` trigger，LOS 亮、registration/online 灭（BOSA 无信号，los=0x01）。
- **d**：launcher 自检通过并启动 `airoha-pond`；`ponctl list` 找到 eth5；`ponctl mode set xgpon`、`ponctl identity set --serial 4C41420000000001 --registration-id default` 成功并可回读；`ponctl status --json` 诚实（lifecycle=wait-optical-signal、optical_signal=false、rx_power≈-40、未注册）；`pondctl status/events` 可用；无假 online。
- 说明：identity 来源为 `none`→用户态设置；工厂真实 serial 因 UBI 不可读不在本轮范围（§5）。

### 4.5 失败回退

- 任一验收行失败：断电 ≥32 s → 生产 boot54 FIT（sha256 `122e793c…`，116,846,255 B）→ `bootm` → 保持 RUNNING；串口归档；按 S-10 追加证据行并重开根因。

## 5. 待证更新

- **P-B-05（provider 真机运行期绑定）**：根因 **CLOSED（服务器侧证据）**；状态转为“修复就绪，Boot #59 板证待定”。阻塞点已从 provider/QDMA1 明确为 factory nvmem，且本修复按 m18 语义绕开。
- **P-B-04（EN7572 calibration/BOSA 源）**：本板 BOSA 校准区在 m18 与 #58 均不可经 UBI 读取；erased fallback 行为已由 m18 真机证明（MD32 启动、los=0x01）。真实 BOB 数据读取仍 **待证**。
- **P-B-09（新增，建议编号）**：只读 raw-UBI 扫描读取 `ri` 卷 → 真实 PON serial/registration（用户态注入），以及（可选）`bosa` 卷 calibration 真实值；需单独 RE/实现/验证，不改 flash、不改内核。
- **P-B-06（LED 绑定）**：依赖 leds FIT；本波提供修复后的 leds FIT。

## 6. 合规

- 无板卡 / relay / 串口 / 锁 / TFTP 启动操作；无 git；官方文件零修改；`$K` 只读未改；无凭据；无 flash/NAND 写。
- QEMU 为自有实例、独立端口/socket；未触碰常驻 AX3 QEMU 与板卡代理资源。
- 所有变更限于 `$S/pon_campaign/phaseb_fix_20261207/` 与报告文件；可回滚（补丁/N/A 模块）。

## 7. 证据索引（sha256）

| 文件 | sha256 |
|---|---|
| 修复 FIT validation | `b81632a657df71814af32e33ff5ae2615df84ff3fd087daf86be905cb7fed400` |
| 修复 FIT leds | `1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4` |
| prod-fix.dtb | `89618c7d5258f8661e7f84758f0a68b22d3d71590f3a198add5e90e9969a48fc` |
| leds-fix.dtb | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` |
| DTS 源补丁 | `9a098c4ebdfb0fe17e4f8b99f08bd0b7da16f61e5c2054c4595cbe9ea195667e` |
| 补丁后 DTS | `3035dd6fc3b7082f46cc9e4cccb9eddf00f0de525c626b5d9a546250324d17f9` |
| 修复布局检查 | `560cdb10559be2940cc046748407340177b30df0c257e302813b6d1b45efcd18` |
| QEMU console（clean） | `997c8fac1cb33a39ac1d44f0667b345da24b2bd071b9e1a545e2d87cb10724b3` |
| QEMU guest checks | `e3890b3f4ae8c7a6a60aaf9b1e0613634f1d1e9c9d1d59df1f0ce6aa56cac16e` |
| m18e FDT | `eb7661e48601b67e9077884e41ea70339275532446a384ff229507f3dfd0296f` |
| 内核 #149 Image.gz | `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` |
| Phase B initrd | `ecc92144849e4e14063c605136bf068a11778eeb6614bcbd7e47d5c1e4a59cf2` |
| Module.symvers | `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` |
| 完整清单 | `$S/pon_campaign/phaseb_fix_20261207/SHA256SUMS` |

（完）
