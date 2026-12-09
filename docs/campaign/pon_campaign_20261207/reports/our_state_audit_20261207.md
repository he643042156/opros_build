# Wave 7-B：我方 PON 现状审计与集成差距清单

- 日期：2026-12-07（服务器时间 UTC）
- 范围：**只读审计**（内核树、DT/FDT、数据面框架源码、既有 PON 项目资产、生产 initrd、已归档板级证据）
- 纪律：无上板、无 QEMU、无 git、官方文件零修改、`$K` 只读；板卡证据仅取已归档件（`$S/board53_wave3a/`、`$S/board55_w5b/`、`$S/BOARD_BOOT_LEDGER.md`、`/home/free/real/*.log`）
- 判定：**STATE-MAPPED**（现状全部可溯源；不阻塞设计波，但"今天直接跑通 PON"存在两项硬阻断，见 §8/§0）
- 参照约束：本目录 `AGENT_RULES.md`（`327ed0dc…`）与 PON 项目 R1–R10（`E:\project\ipq_router\XG-040G-MD\doc\20261123-180646\HARD-RULES.md`）。R7 仍有效：PON 必须是普通以太口 `pon1`，不得恢复自定义 `/interface pon` 菜单。

---

## 0. 一句话结论

**内核、DT、框架、initrd、既有 PON 资产五面均已定位并有源码/证据支撑；PON MAC 驱动源码在场（PONWRT feed，out-of-tree），PON PCS 已内建并导出符号，DT 的 PON 节点在源码与生产 FDT 中都完整；但当前生产镜像里的 `pon1` 只是一个 carrier-off 的 GDM2/`eth5` 空壳，且驱动与 fast-path 后端的数据面 API 互斥、initrd 里的 PON 模块是 ABI 变更前的旧件。两硬阻断：(1) 旧模块与 #149 的 `struct net_device`/`net_device_ops` 布局不一致；(2) `airoha-xpon` 只接受 `airoha_eth` 自建的 PON netdev，而本板 GDM2 由 `en7581_fp` 拥有。**

**保留判定：STATE-MAPPED / NOT-BLOCKED（对设计波）；BOARD-BLOCKED（对"立刻运行 PONWRT 用户态"）。**

---

## 1. 方法与证据口径

- 源码事实：全部给出 `$K` 或 `$R` 的绝对路径 + 行号；跨文件推导标注"源码推导"。
- 板级事实：只引已归档文件（Boot #53/#55 报告/CLI/dmesg；`/home/free/real` 的历史启动日志）。
- 二进制：**未做裸反汇编**；仅用 `modinfo`/`readelf -d`/`sha256sum`/`file` 做打包与 ABI 指纹核对，符合 R-01。
- 关键根路径缩写：
  - `$K=/home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev`
  - `$K149=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/linux-6.18.60-149-src`
  - `$B149=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build149`
  - `$R=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod`
  - `$S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
  - `$A=/home/free/xg-040g-md/src/ponwrt`（PONWRT 源码树）
  - `$AF=$A/feeds/pon_drivers`、`$AU=$A/feeds/pon_userspace`

---

## 2. 内核审计

### 2.1 基线身份（#149）

| 项 | 值 | 证据 |
|---|---|---|
| 生产内核 | `Image.gz 5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B | `$S/board55_w5b/00_preflight/fit_members/kernel.bin` 实测 hash |
| 生产 `.config` | `0e24335f99e5b4e3c76962b1022ff535640b03cfb6aced24eb2f67d60090bc78` | `$K/.config` 实测 |
| `.version` | `149\n`（`8b8dec72…`） | `$K/.version` 实测 |
| 生产 FIT | `/srv/tftp/xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb` = `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B | 实测 hash + `dumpimage -l` |
| FIT 成员 | kernel 17,088,104 B；fdt 24,293 B（load `0x8fc00000`）；ramdisk 99,732,056 B（load `0x90000000`）；TFTP 源缓冲基址 `0x87000000` | `dumpimage -l` + `$S/bridge2_netfilter/promotion_prep_20261207.md:235,247-250` |
| `$K` 内旧产物 | `Image.gz 1d9d8c86…`（#147 era）、DTB `5945c2a1…`（非生产 FDT） | 实测；**勿以 `$K` 内 .dtb/Image.gz 判现状** |
| #149 真实构建树 | `$K149`/`$B149`；`$K149` 的 DTS 与 `$K` 逐字节相同 | `sha256sum`+`diff -q` |

> 说明：`$K` 是 #149 的**源码/配置**基线，但树内 `Image.gz`/`.dtb` 是旧构建产物；生产字节以 boot54 FIT 与 `$B149` 为准。任务简报中"FDT 83ba0217…（load 0x87000000）"应理解为 TFTP/FIT 源区基址 `0x87000000`，FDT 成员自身加载地址为 `0x8fc00000`。

### 2.2 PON 相关内核配置（`$K/.config`）

| 符号 | 值 | 行 | 对 PON 的意义 |
|---|---|---|---|
| `CONFIG_ARCH_AIROHA` | `y` | 307 | SoC 平台 |
| `CONFIG_NET_VENDOR_AIROHA` / `CONFIG_NET_AIROHA` | `y` / `y` | 2187/2189 | 内建 `airoha_eth`（含 PON API，作为 vmlinux 导出符号存在） |
| `CONFIG_NET_AIROHA_NPU` | `y` | 2188 | NPU 内建（本波不启用） |
| `CONFIG_NET_AIROHA_FLOW_STATS` | not set | 2190 | PON/PPE 流统计关闭 |
| `CONFIG_AIR_EN8811H_PHY` | `m` | 2430 | 2.5G PHY 模块（先例） |
| `CONFIG_PCS_AIROHA` | `y` | 2516 | PCS 公共层内建 |
| `CONFIG_PCS_AIROHA_AN7581` | `y` | 2517 | **PON PCS 内建**（`an7581-pcs-pon`） |
| `CONFIG_PCS_XPCS` | not set | 2514 | 不用 XPCS |
| `CONFIG_I2C_MT7621` | `y` | 2712 | en7572 光前端（i2c0） |
| `CONFIG_FW_LOADER` | `y` | 1665 | en7572 MD32 固件 |
| `CONFIG_DEBUG_FS` | `y` | 4693 | `airoha-xpon/{line,frontend,pcs,...}` 状态面 |
| `CONFIG_MTD_UBI_NVMEM` | `y` | 1919 | UBI volume nvmem（bosa/ri） |
| `CONFIG_NVMEM_LAYOUTS` | `y` | 3995 | `fixed-layout` 随 `NVMEM_LAYOUTS` 内建（`drivers/nvmem/layouts/Makefile:6`） |
| `CONFIG_MODULES` / `MODVERSIONS` / `MODULE_SIG` | `y` / **not set** / **not set** | 737/743/745 | 模块可加载；**无 CRC/签名校验，ABI 漂移是静默的** |
| `CONFIG_COMPAT` | `y` | 450 | ARM32 RouterOS 用户态 |

结论：**PON 所需的内核底座（PCS、NVMEM、I2C、FW_LOADER、DEBUG_FS、模块支持）在 #149 配置中齐备**；没有独立的 `CONFIG_*XPON*`（驱动为 out-of-tree，无 Kconfig 符号）。

### 2.3 PON MAC 驱动是否在内核树内？

- **不在。** 全树检索 `an7581-xpon-mac` 只命中 DT：`$K/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts:634`；`$K/drivers`、`$K/include` 无匹配。
- 内建 `airoha_eth`（`$K/drivers/net/ethernet/airoha/airoha_eth.c`）**确实带有完整 PON 数据面代码与导出 API**（见 §5.2），但其 `of_match` 只有 `airoha,en7581-eth` / `airoha,an7583-eth`（`airoha_eth.c:5142-5144`）；本板 DTS 的 eth 节点是 `rb,eth-en7581-fp`（`en7581-xg-040g-md-fp.dts:1334`），所以 **`airoha_eth` 内建但永不 probe**。
- `CONFIG_NET_AIROHA=y` 因此仅提供符号（vmlinux 导出），不提供设备实例。

**PON PCS（在内核树内且内建）：**

- `$K/drivers/net/pcs/airoha/pcs-airoha-common.c:1709` 匹配 `airoha,an7581-pcs-pon`；`:1622` 调 `devm_fwnode_pcs_add_provider()` 注册 fwnode PCS provider。
- 导出符号在 `Module.symvers:6120-6123`：`airoha_pcs_pon_config_rx/retrain_rx/stop_rx/get_rx_status`。
- 也就是说：**PON 的"PHY/SerDes 半边"已经在我们树内；缺的是"MAC 半边"驱动与数据面。**

**PON MAC / 光前端 / 用户态的实际源码位置（out-of-tree，来自 PONWRT feed）：**

| 组件 | 源码 | 版本/产物 |
|---|---|---|
| PON MAC | `$AF/airoha-xpon/src/airoha-xpon-*.c`（main/control/ploam/xgpon/epon/omci/oam/netlink/identity/diagnostics/leds/crypto/mode） | `PKG_RELEASE:=70`；`airoha-xpon.ko` |
| 光前端 | `$AF/airoha-pon-frontends/src/airoha-en7572.c`、`airoha-pon-frontend-core.c`、paged BOSA | `kmod-airoha-en7572 r13`；`airoha-en7572.ko`、`airoha-pon-frontend-core.ko` |
| 用户态 | `$AU/airoha-ponctl`（Rust，0.2.0）、`$AU/airoha-pon-daemons`（Rust，0.3.0，产出 `airoha-pond`/`pondctl`）、`$AU/airoha-pon-debug` | `ponctl`、`airoha-pond`、`pondctl` |

> 两个参考仓（`openwrt-pon-drivers`/`openwrt-pon-userspace`）由并发 agent 盘点中；本节只列**我方服务器上既有 PON 项目资产**（`$A/feeds`），不重复仓库盘点。

---

## 3. DT / FDT 现状

### 3.1 源与产物身份

| 项 | 值 |
|---|---|
| 板级 DTS 源 | `$K/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts`，1684 行，`sha256 7dca67131553cbe85d762f0d691eb5067465b84efd91f326c950d059bddeda3b` |
| SoC dtsi | `$K/arch/arm64/boot/dts/airoha/en7581.dtsi`，428 行 |
| 生产 FDT | `83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08` / 24,293 B；来源 `$S/board53_wave3a/build/dtb-k146-br2.dtb`（同为 83ba0217） |
| 源↔FDT 核验 | 对生产 FDT `dtc -I dtb -O dts` 反编译后，`xpon-mac`、`pcs-pon`、`en7572`、`gdm2/pon1` 节点与 DTS 逐项一致（§3.2） |
| #149 是否重建 DTB | **否**。`$B149/arch/.../en7581-xg-040g-md-fp.dtb` 不存在；生产 FDT 是 k146/br2 era 构建。任何 PON DT 改动都必须重建 DTB + 重打 FIT（新 FDT hash） |

### 3.2 PON 相关节点清单（DTS 行号 / 生产 FDT 反编译）

| 节点 | 关键属性 | DTS 行 | 生产 FDT |
|---|---|---|---|
| `eth: ethernet@1fb50000` | `compatible="rb,eth-en7581-fp"`；reg `fe 0x1fb50000+0x2600`、`qdma0 0x1fb54000+0x2000`、`qdma1 0x1fb56000+0x2000`；10 个中断；`memory-region=<&qdma0_buf>,<&qdma1_buf>`；`switch=<&switch>`；`airoha,npu=<&npu>` | 1333-1380 | 在 |
| `gdm2: ethernet@2` | `compatible="airoha,eth-mac"`；`reg=<2>`；`pcs-handle=<&pon_pcs>`；`status="okay"`；**`default-name="pon1"`、`ros-name="pon1"`**；`airoha,pon-data-path`；`local-mac-address=[02 dd 57 d4 b6 f7]` | 1408-1422 | 在；phandle `0x26` |
| `xpon_mac: ethernet@1fb64000` | `compatible="airoha,an7581-xpon-mac"`；reg `gpon 0x1fb64000+0x3e8`、`xgpon 0x1fb65000+0xff8`、`epon 0x1fb66000+0x1000`、`pon-phy 0x1faf0000+0x2000`；**中断 GIC_SPI 42/43（mac/phy）**；`pcs-handle=<&pon_pcs>`；`airoha,scu=<&scuclk>`；`pinctrl-0=<&pon_pins>`；`optical-front-end=<&en7572>`；`nvmem-cells=<&pon_serial>`；**`data-path=<&gdm2>`**；`status="okay"` | 632-659 | 在 |
| `pon_pcs: pcs@1fa08000` | `compatible="airoha,an7581-pcs-pon"`；8 段 reg（`pcs_mac/hsgmii_an/hsgmii_pcs/multi_sgmii/usxgmii/hsgmii_rate_adp/pcs_ana/pcs_pma`）；`resets=XPON_MAC_RST(52), XPON_PHY_RST(0)`；`airoha,scu`；`#pcs-cells=<0>`；`status="okay"` | 661-681 | 在；phandle `0x22` |
| `en7572: optical-front-end@50` | i2c0（`i2c0@1fbf8000`，`status="okay"`）下 addr `0x50`；`compatible="airoha,en7572"`；`tx-disable-gpios=<&en7581_pinctrl 38 GPIO_ACTIVE_HIGH>`；`nvmem-cells=<&pon_calibration>` | i2c0 960-976；en7572 965-975 | 在；phandle `0x24` |
| `i2c1@1fbf8100` | `status="disabled"`（本板不用） | 978-991 | 在（disabled） |
| nvmem `pon-serial` | UBI 卷 `ri`，`fixed-layout`，`reg=<0x1a 0xc>`（VEND+8 hex VSSN） | 1068 | 在 |
| nvmem `pon-calibration` | UBI 卷 `bosa`，`reg=<0x2 0x200>`（BOB 512B） | 1052 | 在 |
| PON LED 触发器 | GPIO18 `pon0-registration`、GPIO19 `pon0-los`、GPIO20 `pon0-online` | 479-494 | 在 |
| PON pinmux | `pon_pins`：`function="pon"`、`groups="pon_tx_disable_gpio"` | 891-895 | 在 |

**DT 结论：节点、地址、中断、复位、pcs/data-path/光前端 phandle、nvmem、LED、pinmux 均已在源与生产 FDT 中齐备。** 与 PONWRT 参考 DTS（`$A/target/linux/airoha/dts/an758x-nokia_xg-040g-common.dtsi:57-64` 的 `&gdm2 { airoha,pon-data-path; ... }`、`an7581-nokia_xg-040g-md-common.dtsi:151-163` 的 `&i2c0 { en7572 ... }`）一致。

### 3.3 UBI/nvmem 的现实约束（重要）

- Boot #55 dmesg：`ubi0 error: scan_peb: bad image sequence number … in PEB 741 … ubi_attach_mtd_dev: failed to attach mtd3, error -22`（`$S/board55_w5b/10_g1/dmesg_boot.txt:136-148`）。
- 历史 m18 PON 真机日志同一失败（`/home/free/real/m18e_boot.log:1771-1783`）。即 **UBI 卷 bosa/ri 在当前/历史 RAM-only 启动下都未挂上，PON serial 与 calibration 的 nvmem 单元不可用**。
- 驱动对此有容错：
  - `airoha-xpon-identity.c:56-113`：`pon-serial` 取不到时仅告警，`serial_configured=false`，可由 `ponctl identity set` 或模块参数覆盖；
  - `airoha-en7572.c`：m18 日志显示 `PON calibration NVMEM is unavailable (-2); using erased stock-compatible BOB`（`m18e_boot.log:1884-1888`）。
- **影响**：不阻断 probe / 状态显示；但"读板载校准/序列号"不可用，验收时 identity 必须用参数显式配置并在状态中显示为 configured。

---

## 4. `pon1` 今天到底是什么

### 4.1 Boot #55 归档证据（生产 #149 + boot54 FIT）

- dmesg：
  - `[2.837720] en7581_fp 1fb50000.ethernet: eth5 ready: GDM2 PON netdev MAC 02:dd:57:d4:b6:f7, carrier off, no QDMA1/data path`（`dmesg_boot.txt:199`）
  - `[7.612833] portinfo: loading (flags=0x1 extra=0x0 ifname='eth5' pon_scan=0)`；`[7.619943] portinfo: hooked eth5 flags=0x1 magic=0xafaf4554`（`:212-213`）
  - `portinfo: get_drvinfo #1..#3 dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1`（`:232-234`）
  - `en7581_fp ... eth5: Caught tx_queue_len zero misconfig`（`:240`）
  - **无任何 `airoha-xpon` 行**（`grep -c airoha-xpon` = 0）→ PON MAC 驱动当前未加载。
- RouterOS CLI（Boot #55，`$S/board55_w5b/10_g1/cli_eth.txt:42-48`、`cli_interfaces.txt:9`）：
  - `5 name="pon1" default-name="pon1" mtu=1500 l2mtu=1600`，MAC `02:DD:57:D4:B6:F7`
  - `sfp-shutdown-temperature=95C loid="" vendor-id="QCOM" serial-number="57D4B6F7" equipment-id="" registration-id="57D4B6F7" sw-version="v7.99" hw-version="v1.1" omcc-version=v1.1-ext`
- Boot #53 同字段一致（`$S/board53_wave3a/10_g1_boot53/cli_eth.txt:47-48`）。

### 4.2 "WP8-lite"实际交付 vs 真实 PON MAC bring-up

`en7581_dp_create_pon()`（`$R/en7581_fp_work_lag/en7581_dp.c:958-1050`）交付的是一个**内核 netdev `eth5`**：

- 由 DT `gdm2` 节点（`gdm->present && gdm->pon`）创建，MAC 取自 DT（F7），`dev->dev.of_node = gdm->np`，名字固定 `"eth5"`；
- `netif_carrier_off()` 永久 carrier off；`ndo_open/stop` 空；`ndo_start_xmit` 只记 drop（`:879-892`，"no PON data path yet"）；
- 无 QDMA1、无 GDM2 转发/数据路径、无 PON PCS、无 PON 控制器 API（`:850-853` 注释原文）；
- 仅用于 `portinfo` 以 `ifname="eth5"` + ethtool `get_drvinfo` 魔数 `0xafaf4554` 让官方 `net` 创建 `PON@pon1` 对象（`$R/.../wp3-modules/src/portinfo-build/portinfo-board/portinfo_eth5.c:8-9` 固定 `eth5`）。

**真实 PON MAC bring-up 还缺**（对照 `$AF/airoha-xpon` 的 probe/工作路径）：

1. `airoha-xpon` 平台驱动绑定 `xpon_mac`（0x1fb64000），映射 gpon/xgpon/epon/pon-phy，申请 GIC 42/43；
2. 通过 `data-path` phandle 找到 GDM2 netdev，并调用 `airoha_eth_pon_configure()`（**当前必失败，见 §5.2**）；
3. 通过 `pcs-handle` 调 `fwnode_pcs_get()` 拿到 PON PCS，必要时 `airoha_pcs_pon_config_rx/retrain_rx/stop_rx`；
4. 通过 `optical-front-end` 拿到 en7572 前端（I2C0/MD32、LOS、TX_DISABLE、DDMI）；
5. 注册 OMCI/OAM 净荷 netdev（`omci%d`/`oam%d`）、sysfs identity 属性、`xpon` generic netlink、debugfs 状态树、LED 触发器；
6. QDMA1 收发环 + GDM2 服务流（GEM/T-CONT/otag/PLOAM）与 PON 控制帧；
7. 打开 line netdev 时回调控制器 `start()`，关闭时 `stop()`。

---

## 5. 框架交互模型（与 `en7581_fp`/`switch.ko`/`packet_hook` 的关系）

### 5.1 硬件所有权现状

- `en7581_fp` 是当前 eth 控制器（`rb,eth-en7581-fp`）的唯一驱动（`$R/en7581_fp_work_lag/en7581_fp.h:72`；`en7581_main.c:759-763`）。
- 它注册 switch 后端：`register_switch_type(&en7581_switch_type)`（`en7581_main.c:785`），并在 probe 中 `switch_init_of()`（`:510`）→ 创建 `eth0`（GDM1 CPU 口）、`eth1`（GDM4 2.5G）、`eth2..eth4`（GSW 口）→ 最后调用 `en7581_dp_create_pon()`（`:572-577`）。
- QDMA 范围**明确只做 QDMA0（LAN）**：
  - `en7581_qdma.h:21-24`："Phase 1 owns QDMA0 only. QDMA1 is the PON block and belongs to WP8; `en7581_qdma_init()` deliberately leaves it un-programmed."
  - `en7581_hw.c:15-18`："QDMA1/GDM2 (PON) are out of scope for phase 1; `en7581_fe_init` still programs the shared FE registers exactly as upstream does."
- 共享 FE 已为 GDM2 做了部分上游同源编程（属于"半成品底座"）：
  - `en7581_fe_pse_ports_init()` 为 `EN7581_PSE_PORT_GDM2` 预留 OQ 0..5、清零 6..31（`en7581_hw.c:199-223`）；
  - `REG_GDM_MISC_CFG` 的 GDM2 RDM ack wait/chn valid、`CDM_FWD_CFG(2)` 的 OAM qsel=15（`en7581_hw.c:383-391`）；
  - 文件头注释明确 GDM helpers "consumed by WP5, and by WP8 for GDM2"（`en7581_hw.c:473`）。
- 接收侧：QDMA0 RX 对 GDM2 源端口（0x02..0x04）**直接丢弃**：`EN7581_RX_DROP_UNKNOWN_SPORT`（`en7581_txrx.c:441-449`）。
- 中断：`en7581_qdma_init_irq_banks()` 以 `irq_index = 4*qdma_id + bank` 申请（`en7581_qdma.c:339-359`）。QDMA0 占 DT 中断索引 0..3（GIC 37/55/56/57）；**QDMA1 的 4..7（GIC 38/58/59/60）当前无人申请**。XPON MAC 自己的 GIC 42/43 也无人申请。→ 若 PON 数据面单独成模块，需要解决"同一 eth 平台设备上的 4..7 号 IRQ 如何被第二个驱动拿到"的资源模型（DT 新节点/导出 helper/并入 en7581_fp）。

### 5.2 `airoha-xpon` ↔ `airoha_eth` 的 API 契约（核心冲突）

`airoha_eth` 导出的 7 个 PON API（`Module.symvers:6128-6134`）：

```
airoha_eth_pon_xmit_control
airoha_eth_pon_replace_flows
airoha_eth_pon_configure
airoha_eth_pon_configure_epon
airoha_eth_pon_get_datapath_stats
airoha_eth_pon_register_controller
airoha_eth_pon_unregister_controller
```

`airoha-xpon` 的依赖点：
- probe 取 `data-path` phandle → `of_find_net_device_by_node()` → **立即 `airoha_eth_pon_configure(pon_netdev, 0, 0, false)`**；失败即 probe 失败（`$AF/airoha-xpon/src/airoha-xpon-main.c:544-576`）；
- 启动时 `airoha_eth_pon_register_controller(pon_netdev, ops, xpon)`（`:728`）；
- PLOAM/OMCI/OAM/诊断分别调用 `replace_flows/configure/xmit_control/get_datapath_stats`（`airoha-xpon-ploam.c:355,482`、`-omci.c:117`、`-oam.c:67`、`-diagnostics.c:549`）。

而 `airoha_eth` 的每个 API 都做同一硬检查：

```c
if (!netdev || netdev->netdev_ops != &airoha_netdev_ops) return -EINVAL;
dev = netdev_priv(netdev);
if (!test_bit(AIROHA_DEV_F_PON, &dev->flags)) return -EOPNOTSUPP;
```

（`$K/drivers/net/ethernet/airoha/airoha_eth.c:4168`、`:4226-4230`、`:4331-4336`；`airoha_netdev_ops` 是本驱动私有 ops。）

**本板 GDM2 的 netdev 由 `en7581_fp` 用 `en7581_dp_pon_netdev_ops` 创建（`en7581_dp.c:1006`），`netdev_priv` 是 `en7581_gdm_priv` 而非 `airoha_gdm_dev`。** 因此：

1. `of_find_net_device_by_node(gdm2)` 很可能**能找到** `eth5`（`en7581_dp.c:1029` 在 register 前设置了 `dev->dev.of_node = gdm->np`）——源码推导，板级待证；
2. 但紧接着的 `airoha_eth_pon_configure()` 返回 `-EINVAL`，`xpon` probe 以 `"data-path does not reference a valid PON GDM2"` 失败。**即使 `of_find_net_device_by_node()` 未命中（例如 of_node 时序不符），probe 也只是 `-EPROBE_DEFER` 无限重试；两种分支都不会成功。**

**这就是"WP8-lite 空壳"与"真实 PON MAC 驱动"之间不可绕过的接缝。** 三条可选路线（设计波裁定）：

- **A. 换回 `airoha_eth` 绑定**（PON 隔离镜像）：DTS 用 `airoha,en7581-eth`（PONWRT 原始形态），由内建 `airoha_eth` 创建 GDM2（历史 m18 命名为 `pon0`），`airoha-xpon` 原样可用。代价：该镜像没有 `en7581_fp`/`switch.ko` 数据面（LAN/交换回退到上游 DSA/PPE 路径），只适合 PON 验收镜像。
- **B. 在 `en7581_fp` 内实现 WP8 完整 PON 数据面**：QDMA1 环、GDM2 转发、PON 控制帧、统计；同时对外提供一组与 `airoha_eth_pon_*` 等价（或适配 `xpon`）的 API。代价：改动冻结框架 `en7581_fp`，需按 S-3/R-03 走证据+豁免+可回退补丁；`xpon` 需最小适配（netdev_ops/priv 契约）。
- **C. 新独立 `en7581_pon` 模块**：只拿 QDMA1 + xpon_mac + PON PCS，FE 共用寄存器沿用 `en7581_fp` 已做的 GDM2 初始化；需解决 IRQ 4..7 与 FE 寄存器访问的共享模型，并提供 `xpon` 所需 API。介于 A/B 之间。

### 5.3 `switch.ko` / `packet_hook` 需要 PON 注册吗？

- 不需要"switch 端口"注册：PON 是 GDM2 直连 QDMA1 的独立 netdev，不是 MT7531 GSW 的端口；`register_switch_type()` 的端口模型只覆盖 GSW。PON netdev 只需作为普通 netdev 被 `net`/`bridge2` 使用。
- `packet_hook` 的 `register_fast_path()` 是 L3 快速路径 handler 注册（`$R/packet_hook/{fasttrack,fasttrack6,bond}.c`），不是端口注册；PON 若要走 fwdfast，需要额外的 `ndo_fast_path_xmit` 实现（`en7581_fp` 目前只给自己的 GDM1/GDM4 设置）。
- `portinfo` 只做两件事：按名字 `eth5` 找到 netdev、复制 `ethtool_ops` 并在 `get_drvinfo` 写魔数。它**不关心**驱动是谁（MERGE_DESIGN §1 决策 2 已证 driver-agnostic）。因此 PON 数据面换实现时，只要 netdev 名字和 ethtool 形状保持不变，RouterOS `pon1` 对象不受影响。

### 5.4 `air_en8811h` 先例

- `$R/air_en8811h` 是内建内核 API 的 out-of-tree PHY 驱动，按 `=m` 交付，进 `ros.insmod` base 段第 12 位（`promotion_bootargs_20261207.txt`），随 `en7581_fp` 的 GDM4 phylink 使用。
- 它证明了**新增模块的构建/打包/装载路径**（对 #149 树构建、双根放置、base list 装载、按需重载），可作为 PON 三模块的打包模板。
- 但 PON MAC 比 PHY 多一层依赖：它需要 `airoha_eth` 的 vmlinux 导出 PON API + 前端 core 的模块导出符号（`KBUILD_EXTRA_SYMBOLS`）。构建面比 `air_en8811h` 复杂一档。

---

## 6. 用户态 / 运行时面

### 6.1 生产 initrd 结构（#149 promo，boot54）

- 产物：`ramdisk` = `9573d4e1205ff418c3d6f02ee185ba3f9afcd99af1b1680c8eb67a4405e72768` / 99,732,056 B / 1,307 成员（`$S/bridge2_netfilter/promotion_prep_20261207.md`；本审计实测 FIT 成员同尺寸/同 hash）。
- 双根/扁平层约定（`$S/bridge2_netfilter/promotion_packaging_20261207.md` §2）：
  - `/ros/<name>.ko`：compat `ros.insmod` 的启动列表；
  - `/ros/lib/modules/6.18.60/<官方相对路径>`：chroot 内官方 `net`/`libumsg` 按需 insmod；
  - `/lib/modules/6.18.60/<官方相对路径>`：initramfs 根视图；
  - 两个扁平层 `/ros/lib/modules/6.18.60/*.ko`、`/lib/modules/6.18.60/*.ko`：compat kmodloader/`request_module`；
  - `modules.dep.system`：`<模块名>: <依赖…>`；`modules.dep`：相对路径依赖。
- 启动列表预算：`cmdline_val()` 每参数 255 B 硬限、246 B 实测安全线。当前 `ros.insmod` 216 B（15 模块），`ros.insmodlate` 80 B（7 模块），`ros.insmoddelay=1`（Boot #55 实际 bootargs）。
- 当前 initrd 内 **PON 相关件已在**（cpio 列表 + 实测 hash）：
  - `lib/modules/6.18.60/airoha-pon-frontend-core.ko` `6eb6a90c…6974` / 59,328 B；
  - `lib/modules/6.18.60/airoha-en7572.ko` `20ccfe5a…e017` / 147,136 B（depends `airoha-pon-frontend-core`）；
  - `lib/modules/6.18.60/airoha-xpon.ko` `9eec6090…c1998` / 887,496 B（depends `airoha-pon-frontend-core`）；
  - `/ros/lib/modules/6.18.60/` 同名三件；`/ros/bndl/pon/nova/bin/omcimain`；`/ros/bndl/pon/lib/modules/6.18.60/drivers/trex/*.ko`（11 件 trex shim）；`/ros/etc/omci`；
  - `usr/sbin/ponctl` `367719d8…a2b8` / 395,675 B；`usr/sbin/airoha-pond` 与 `usr/bin/pondctl` **同一字节** `e6f90f81…1a93` / 592,307 B；`usr/sbin/ethtool`、`sbin/tc`；
  - `etc/config/pon` = `eacde149…d818`，**与 `$AU/airoha-ponctl/files/pon.config` 逐字节相同**；
  - `lib/firmware/airoha/en7572/A60993.elf.dm|.pm`。
- 三件模块的 vermagic 均为 `6.18.60 SMP mod_unload aarch64`——**与 #149 字符串相同**；但 `MODVERSIONS=off`，这反而危险（见 §8-K1）。

### 6.2 已携带的 PONWRT 用户态及其来源

| 产物 | initrd hash | PONWRT 构建树同 hash | 版本 |
|---|---|---|---|
| `ponctl` | `367719d8c54e147246d9455feb5488ad9e204051decaa0890528989756eaa2b8` | `$A/build_dir/.../airoha-ponctl-0.2.0/.../ponctl` 同 hash | airoha-ponctl 0.2.0 |
| `airoha-pond`/`pondctl` | `e6f90f81bae92a2546ff450547959b20d7ef8e2a94b4f2880d12e93bc2bc1a93` | `$A/build_dir/.../airoha-pon-daemons-0.3.0/.../airoha-pond` 同 hash | airoha-pon-daemons 0.3.0 |
| `/etc/config/pon` | `eacde1497f48d347c5a4bafe0747676408e935b9c970335114f9b33e0842d818` | 与 feed `pon.config` 同 hash | 默认配置（device 仍为 `pon0`） |

二进制为 ARM64 musl PIE，`NEEDED=libc.so,libgcc_s.so.1`；initrd 内 `lib/ld-musl-aarch64.so.1`、`lib/libc.so`、`lib/libgcc_s.so.1` 齐备——**动态链接可运行**。

### 6.3 启动集成缺口

- initrd **没有** `/etc/init.d/*`（只有根 `init`）、没有 `/etc/rc.d`、没有 procd、没有 uci、没有 `/bin/sh`（dbgsh 走 `/option/bin/busybox sh -i`）。
  → PONWRT 的 `pon.init`/`airoha-pond.init` 是 procd 脚本，**在当前 compat init 下不可用**。
- `airoha-pond` 的控制 socket 硬编码 `/var/run/airoha-pond.<line>.sock`（`$AU/airoha-pon-daemons/src/src/agent.rs:29-30`）；initrd **没有 `/var`**（顶层只有 `tmp/`）。必须先 `mkdir -p /var/run`。
- `airoha-pond` 用 AF_PACKET 打开 `omci0`/`oam0`，接口需先 up（`transport.rs:95-107,145-148`）；PONWRT init 脚本里的 `ip link set ... up`（`airoha-pond.init`）需要由我们的 launcher 替代（initrd 有 `option/bin/ip`）。
- compat init 提供通用后台执行口：`ros.bg=<prog,...>`（`/home/free/xg-ros/tools/compat_init.c:3406-3444`），以及 `ros.dbgsh=2222` 的 root shell（`:1277-1292`；Boot #55 bootargs 带 `ros.dbgsh=2222`；台账早期已证 TCP 2222 可达）。
  → 可在**不改官方文件**的前提下：增加一个自有 launcher（或 `ros.bg` 程序）创建 `/var/run`、应用 `/etc/config/pon`、拉起 `airoha-pond`；验收命令经 dbgsh 执行。
- 启动列表预算：PON 三件加入 base 段需约 63 B（`/airoha-pon-frontend-core.ko`+`/airoha-en7572.ko`+`/airoha-xpon.ko`），`216+63=279 B > 255` **超限**；加入 `ros.insmodlate` 为 `80+63=143 B < 246`，可行。加载顺序必须是 frontend-core → en7572 → xpon；xpon 可 `-EPROBE_DEFER` 等 `eth5`。
- `ros/lib/modules/6.18.60/modules.dep.system` 当前**不含**三件 PON 模块（实测内容仅 27 件基线模块 + slhc），需按格式追加。

### 6.4 参数面与状态面（验收定义）

**参数面（PONWRT userspace）：**

- `/etc/config/pon`（UCI 风格，feed 默认）：
  - `config xpon`：`device`、`mode`（`xgpon/xgspon/epon-10g-1g/epon-10g-10g`）、`serial_number`（16 hex 或 `VEND`+8 hex）、`registration_id`；
  - `config omci`：`device=omci0`、`omcc_version`、`disable_enhanced_security`、`vendor_id`、`equipment_id`、`hardware_version`、`software_version`、`operator_id`、`loid`、`loid_password`、`alloc_id_timeout`；
  - `config oam`：`device=oam0`、`operator`（`ctc`/ieee）、`ctc_oui`、`ctc_versions`、`vendor_id`、`model`、`equipment_id`、`hardware_version`、`software_version`、`firmware_version`、`chipset_id`、`loid`、`loid_password`、`ge_ports`。
- 命令行：
  - `ponctl --device <if> mode set <mode>` → generic netlink `xpon` `SET_LINE`（`AIROHA_XPON_GENL_NAME "xpon"`，`airoha-xpon-netlink.h:5`）；
  - `ponctl --device <if> identity set --serial <16hex> --registration-id <...>` → 写 `/sys/class/net/<if>/xpon/{serial_number,registration_id}`（`$AU/airoha-ponctl/src/src/main.rs:12,203-206`；驱动属性 `airoha-xpon-control.c:81,139`）。
- 备选：PONWRT `target/linux/airoha/base-files/usr/sbin/ros-pon`（自带 `/etc/config/pon` 解析，`show/list/status/set/apply`），当前**未打进生产 initrd**；如启用需同时注意 R7（其 usage 文本含 `/interface pon ...` 自定义控制台措辞，**不得**真的恢复该菜单；只能作为 Linux 侧 CLI）。

**状态面：**

- `ponctl --device <if> status [--json]`：generic netlink `GET_STATUS`，输出 5 组：
  - `line`：`configured_mode/active_mode/mode_pending/lifecycle/last_start_error/optical_signal/rx_active/phy_ready/xgtc_sync/pcs_sync/pcs_profile_valid/pcs_profile`；
  - `frontend`：`error/calibration/tx_gate_enabled/temperature_c/voltage_v/tx_bias_ma/tx_power_dbm/rx_power_dbm`；
  - `registration`：`onu_state/onu_id*/mpcp_state/llid*/upstream_tx_armed/serial_configured/registration_id_configured`；
  - `datapath`：`data_path_configured/service_ready`；
  - `counters`：PLOAM/XGEM/注册/discovery/错误/恢复计数。
  （字段表：`$AU/airoha-ponctl/src/src/netlink.rs:340-418`。）
- `pondctl status|datapath|events --line line0`：连 `/var/run/airoha-pond.line0.sock`，读 airoha-pond 的 OMCI/OAM 运行态（`agent.rs:91-140`）。
- 驱动 debugfs：`/sys/kernel/debug/airoha-xpon/{line,frontend,pcs,mac,crypto,registration,datapath}`（`airoha-xpon-diagnostics.c:696-711`）。
- 无 OLT 时的**诚实状态**：`optical_signal=false`、`rx_active=false`、`xgtc_sync` 非 O5、`rx_power_dbm=-40`、计数器为 0/不增长；**不得伪造 online**。

### 6.5 命名三重态（必须显式裁定）

| 视角 | 名字 | 证据 |
|---|---|---|
| 内核 netdev | **`eth5`** | `en7581_dp.c:1032`、`en7581_dp.h:37`；`airoha_eth.c:4663`（若走路线 A，历史名曾为 `pon0`，见 §7.1） |
| RouterOS 显示 | **`pon1`** | DT `default-name/ros-name`；Boot #55 CLI |
| PONWRT 用户态配置 | **`pon0`** | `/etc/config/pon` `option device 'pon0'` |

当前若直接运行 `ponctl --device pon0` 会 `if_nametoindex` 失败。必须三选一：改 `/etc/config/pon` 的 device 为实际内核名；或给 netdev 加 altname；或另建与 `portinfo`/`net` 兼容的命名方案。**这是用户态验收的第一处必改项。**

---

## 7. 先例（Prior Art）——这是本战役最大的去风险项

### 7.1 PON 项目 m18 真机：完整 PON 内核栈**曾在真板绑定**

`/home/free/real/m18e_boot.log`（m18 系列至少 14 份日志同样出现）：

```
compat: insmod /lib/modules/6.18.60/airoha-xpon.ko
airoha-xpon 1fb64000.ethernet: PON LED triggers registered: pon0-registration, pon0-los, pon0-online
airoha-xpon 1fb64000.ethernet: OMCI raw-PDU interface omci0 registered; carrier remains off until O5
airoha-xpon 1fb64000.ethernet: OAM raw-PDU interface oam0 registered; carrier remains off until an LLID is active
airoha-xpon 1fb64000.ethernet: PON resources bound to pon0; mode=xgpon, MAC irq=45, PHY irq=46
```

- 启动参数（`m18e_boot.log:1670`）：`ros.insmod=/air_en8811h.ko,/lib/modules/6.18.60/airoha-pon-frontend-core.ko,/lib/modules/6.18.60/airoha-en7572.ko`、`ros.insmodlate=/lib/modules/6.18.60/airoha-xpon.ko`、`ros.insmoddelay=45`。
- 当时内核是 **Project A 的 6.18.60 树**（`airoha_eth` 绑定 eth 控制器、GDM2 netdev 名为 `pon0`），**不是**当前 `en7581_fp` 形态。
- 同一日志显示 UBI attach 仍失败（`m18e_boot.log:1771-1783`），en7572 用 erased fallback（`:1884-1893`），MD32 启动、`los=0x01`、`TX_DISABLE asserted`（`:1893`）——**无光/无校准并不阻止 PON 栈绑定与状态显示**。
- 结论：**PON MAC + PON PCS + en7572 + omci0/oam0 在真板上的可行性已被证明**；当时缺的不是内核，而是用户态进程与数据面联调。

### 7.2 m22/m23a：官方 RouterOS 7.26 PON 对象

- `doc/20261128-064915-pon-status-handover/HANDOVER.md` §5：真机 `/rest/interface/ethernet/pon` 返回 `pon1`，`vendor-id QCOM`、`serial-number 57D4B6F7`、`registration-id 57D4B6F7`、`sw-version v7.99`、`hw-version v1.1`、`omcc-version v1.1-ext`；`monitor once` = `waiting-for-link-up`；`write-sect 0/0`。
- 同文 §3 P4：`portinfo.ko`（ifname=eth5）命中 `eth5`，官方 `net` 创建 `PON@pon1`；`/interface ethernet pon print detail`、`monitor`、REST、WebFig 均正常。
- 这解释了**当前 Boot #53/#55 为什么仍有 PON 字段**：官方 7.26 的 PON 对象由 `portinfo` 魔数 + `hasPackage("pon")` 触发，`/bndl/pon` 与 trex shim 仍在 initrd；**与 `airoha-xpon` 是否加载无关**。

### 7.3 PONWRT 用户态：**从未在真机运行过**

- 对 `/home/free/real/` 全部日志检索 `airoha-pond|pondctl|ponctl|ros-pon`：**无运行记录**（只命中含二进制的 initrd 备份文件名）。
- 2026-11-24 HANDOVER 明确："`airoha-pond`/`ponctl` 只是被放进 initramfs，**compat 启动链没有启动它们**"。
- 因此：内核 PON 栈有真机先例；**PONWRT 用户态的"参数配置 + 状态显示"是真机首次**——这正是本波验收的核心新增风险。

### 7.4 用户态先例的边界

- PONWRT 原生镜像（`/home/free/xg-040g-md/binaries/ponwrt-...initramfs-recovery.itb`）曾在 **QEMU virt** 启动（2026-11-17 REPORT），但 QEMU 无 AN7581 PON 硬件，`airoha-xpon` 不可能 probe，因此**不能作为"用户态可用"的先例**。
- m23a 的 PON 用户态只有 RouterOS 的 `PON@pon1` 菜单；PONWRT 的 pond/ponctl 未参与。

### 7.5 去风险结论

1. 硬件/SerDes/MAC/前端/中断/时钟/reset 层面的未知已大幅缩小（m18 真机证明）。
2. 剩余未知集中在：**(i) 当前 fast-path 架构如何给 PON 提供数据面 API；(ii) 旧模块对 #149 ABI 的重建；(iii) PONWRT 用户态的启动/接口/命名适配。**
3. 无 OLT 不影响"参数配置 + 状态显示（LOS/no-sync）"的验收；只影响注册/O5/OMCI 数据面。

---

## 8. 差距清单（按用户验收维度）

### (a) 内核差距

| ID | 等级 | 差距 | 证据/说明 |
|---|---|---|---|
| K1 | **阻断** | initrd 内 `airoha-xpon/en7572/frontend-core` 三件是 **ABI 变更前**（Project A 树）构建；#149 在 `struct net_device` 中插入 `l2mtu/mplsmtu`（`$K/include/linux/netdevice.h:2129-2137` 位于 `mtu` 之后，后续字段整体位移），并在 `net_device_ops` 的 `ndo_start_xmit` 后插入 `ndo_fast_path_xmit/ndo_xmit_commit/ndo_change_l2mtu`（`:1424-1429`，后续函数指针整体位移）。`MODVERSIONS=off` + vermagic 字符串相同 → **insmod 会成功但字段/回调错位，属静默内存破坏风险**。必须对 #149 **重编译**，禁止加载现有三件。 | `$K/.config:743-745`；`MERGE_DESIGN.md` §0.5 亦已记录"Project A 的 PON MAC/front-end 模块在 wave 1 不可加载，须重建" |
| K2 | **阻断** | `airoha-xpon` 只接受 `airoha_eth` 自建 PON netdev（`netdev_ops == &airoha_netdev_ops` 且 `priv=airoha_gdm_dev`）；本板 GDM2 netdev 由 `en7581_fp` 创建，probe 必然失败（命中 netdev→`-EINVAL`；未命中→`-EPROBE_DEFER` 循环）。 | §5.2；`$K/drivers/net/ethernet/airoha/airoha_eth.c:4168,4226-4230,4331-4336`；`$AF/airoha-xpon/src/airoha-xpon-main.c:544-576`；`$R/en7581_fp_work_lag/en7581_dp.c:1006` |
| K3 | 高 | QDMA1/GDM2 数据面未实现：QDMA1 未初始化、QDMA0 RX 丢 GDM2 源端口、TX 空壳。 | `$R/.../en7581_qdma.h:21-24`；`en7581_hw.c:15-18`；`en7581_txrx.c:441-449`；`en7581_dp.c:850-892` |
| K4 | 中 | 三件 PON 模块不在 `modules.dep.system`，也不在 `ros.insmod/ros.insmodlate`；当前启动不加载。 | `$S/board55_w5b/00_preflight/fit_members` 实测 `modules.dep.system`；Boot55 bootargs |
| K5 | 中 | UBI attach 失败（`-22`）→ `pon-serial`/`calibration` nvmem 不可用；identity 需参数覆盖，校准用 erased fallback。 | Boot55 `dmesg_boot.txt:136-148`；m18 同；`airoha-xpon-identity.c:56-113` |
| K6 | 低 | QDMA1 的 IRQ 4..7（GIC 38/58/59/60）无所有权模型；若 PON 数据面独立成模块，需 DT/导出/并入 `en7581_fp` 三选一。 | `en7581_qdma.c:339-359`；DT eth 节点 10 中断 |
| K7 | 低 | PON PCS 在 #149 的 probe 无日志（驱动仅 `dev_dbg`/config 时 `dev_info`），当前不能从 dmesg 证明其已注册；源码/配置判断应已 probe。 | `pcs-airoha-common.c:1485-1622,1709`；Boot55 dmesg 无 pcs 行 → **待证**（可由 debugfs/`/sys/bus/platform/drivers` 板上确认） |

### (b) DT 差距

| ID | 等级 | 差距 | 说明 |
|---|---|---|---|
| D1 | 信息 | **PON 节点齐全**：`xpon_mac`、`pon_pcs`、`gdm2/pon1`、`en7572`、`pon_serial/pon_calibration`、`pon_pins`、LED triggers 均在源与生产 FDT。 | §3.2；生产 FDT 反编译核验 |
| D2 | 中 | 生产 DTB 是 k146/br2 era（83ba0217），#149 未重建；任何 PON DT 修改（QDMA1 节点、命名、IRQ 归属）都要重建 DTB + FIT，并重新冻结 FDT hash。 | `$B149` 无 DTB 产物；`$S/board53_wave3a/build/dtb-k146-br2.dtb` |
| D3 | 低 | DT 未表达 PON 数据面驱动所需的资源边界：没有 QDMA1 子节点/phandle、没有 `pon0` 命名别名；`i2c1` disabled（本板不用，无动作）。 | DTS 962-991、1333-1380 |

### (c) 框架差距

| ID | 等级 | 差距 | 说明 |
|---|---|---|---|
| F1 | **阻断** | PON netdev 的控制器 API 归属冲突（同 K2）：要么 `airoha_eth` 绑定，要么 `en7581_fp` 实现等价 API 并适配 `xpon`。 | §5.2 |
| F2 | 高 | 若走生产集成：需在 `en7581_fp`（或其伴生模块）实现 WP8 完整 PON 数据面（QDMA1 环、GDM2 fwd、PON 控制帧、flow/PPE tag、统计）。共享 FE 的 GDM2 PSE/MAC 初始化已具备（§5.1），但只是底座。 | `en7581_hw.c:199-223,383-391,473` |
| F3 | 信息 | `switch.ko`/`packet_hook` **不需要** PON 端口注册；PON 作为普通 netdev 即可被 `net`/`bridge2` 使用。`portinfo` 只依赖 netdev 名字 + ethtool 形状。 | §5.3 |
| F4 | 中 | `en7581_dp_pon_open/stop` 为空，没有调用 PON 控制器 `start/stop`；即使 API 打通，line open 也不会启动 PON 状态机。 | `en7581_dp.c:863-877`；`airoha_eth.c:2428-2431,2469-2472`（`pon_link_ops->start/stop` 调用点） |

### (d) 用户态差距

| ID | 等级 | 差距 | 说明/证据 |
|---|---|---|---|
| U1 | 高 | 无启动集成：initrd 无 procd/uci/init.d，PONWRT `pon.init`/`airoha-pond.init` 不可用；需自有 launcher 或 compat init 新 hook。 | §6.3；`$AU/.../files/pon.init`、`airoha-pond.init` |
| U2 | 高 | `/var/run` 不存在；`airoha-pond` socket 固定 `/var/run/airoha-pond.<line>.sock`。 | initrd 顶层实测；`agent.rs:29-30` |
| U3 | 高 | 设备名不一致：配置 `pon0` vs 内核 `eth5` vs RouterOS `pon1`。 | §6.5 |
| U4 | 中 | `modules.dep.system`/双根/扁平层未包含三件 PON 模块；启动列表需改（`ros.insmodlate` 方案，143 B）。 | §6.3；`promotion_packaging` §2-3 |
| U5 | 中 | 控制 netdev `omci0`/`oam0` 需 launcher 显式 up；`airoha-pond` 以 AF_PACKET 打开，ENETDOWN 会失败。 | `transport.rs:95-107,145-148` |
| U6 | 中 | 参数应用顺序：先 `mode set`/identity，再 line up，再 omci/oam up，最后 pond；无 procd 时需脚本/程序保证。 | `pon.init` START=18、`airoha-pond.init` START=19 的语义 |
| U7 | 低 | 生产 initrd 无 `/usr/sbin/ros-pon`（PONWRT `target/base-files` 有源码），若采用需新增；注意 R7：不得把其 `/interface pon` 措辞实现成自定义 RouterOS 菜单。 | `$A/target/linux/airoha/base-files/usr/sbin/ros-pon`；R7 |
| U8 | 低 | 运行时验收通道：`ros.dbgsh=2222` root shell 已具备/历史已证可达；Boot #55 当次 2222 连通性未留证（**待证**）。 | `compat_init.c:1277-1292`；台账 Boot #6/#7 行 |

### (e) 验证差距

| ID | 等级 | 差距 | 说明 |
|---|---|---|---|
| V1 | 信息 | **QEMU 只能验证**：initrd 打包/双根/扁平层、musl 动态链接、三件模块的 ELF/依赖、启动无回归、用户态在无硬件时的干净报错（`generic netlink family xpon was not found`）。**不能验证** EN7581 MMIO/PCS/前端/中断。 | 平台语义以真机为准（S-5 例外） |
| V2 | 信息 | **真机可验证**：模块 probe、PON PCS/前端、`xpon` netlink family、`omci0/oam0`、`ponctl mode/identity set`、`ponctl status`（LOS/no-sync）、debugfs、`/etc/config/pon` 生效。 | 需上板；须按 R-06 全流程 |
| V3 | 信息 | **OLT 依赖（实验室不具备）**：PLOAM 注册、O5、OMCI MIB、GEM 数据面、真实光功率。状态应诚实显示无光/未注册，不伪造 online。 | 与 PON 项目 HANDOVER 一致 |
| V4 | 待证 | 当前生产镜像的官方 `PON@pon1` 字段已证（Boot #53/#55）；`/interface ethernet pon monitor` 的 `waiting-for-link-up` 在 **Boot #55 归档中未捕获**（P4 历史已证）。 | 补一条只读 monitor 即可闭环 |

---

## 9. 推荐集成骨架（供设计波裁定）

### 9.1 路线选择

**建议：A 先验收、B 再集成（两阶段，RAM-only，互不替代）。**

- **阶段 A（PON 隔离验收镜像，最短路径）**
  - 目的：先满足用户验收"PONWRT 用户态参数配置 + 状态显示"，把硬件/驱动风险与 fast-path 架构风险解耦。
  - 形态：独立 FIT（不替换生产 boot54）；DTS 采用 PONWRT 原始 `airoha,en7581-eth` 绑定（或等价 overlay），由内建 `airoha_eth` 创建 GDM2（名字沿用/改为 PONWRT 期望的 `pon0`）；加载**对 #149 重编译**的 frontend-core/en7572/xpon；compat init 拉起 PONWRT 用户态。
  - 依据：m18 真机已证同形态内核栈（§7.1）；PONWRT 用户态与 `/etc/config/pon` 已在场（§6.2）。
  - 风险/代价：该镜像的 LAN/交换不走 `en7581_fp`/`switch.ko`（或需另做兼容），只用于 PON 验收；生产数据面不受影响。
- **阶段 B（生产集成）**
  - 目的：在保持 `en7581_fp`+`switch.ko`+`packet_hook` 冻结框架的前提下，把 PON 数据面并入生产镜像。
  - 形态（三选一，设计波按 S-3 裁定）：
    - B1：在 `en7581_fp` 内实现 WP8 完整 PON（QDMA1/GDM2/控制帧/统计），并导出一组 `xpon` 适配 API；`xpon` 最小改动承认该 netdev/priv（或加一层 shim 模块）。
    - B2：新建 `en7581_pon` 伴生模块，只拿 QDMA1+xpon_mac+PCS+前端，FE 共享初始化沿用 `en7581_fp`；解决 IRQ 4..7 共享/导出。
    - B3：重新评估让 `airoha_eth` 绑定 eth 控制器并把 GDM1/GDM4 的 RouterOS fastpath 钩子迁入（成本最高，且触碰冻结层，最后选）。
  - 必须产出：PON 控制器 API 契约文档、`xpon` 差异补丁/豁免记录、可回退 patch、板上双形态回归（PON 开启/关闭）。

### 9.2 initrd 打包骨架（阶段 A/B 通用）

1. 在 `$K149`/`$B149` 上重编译三件（out-of-tree，`KBUILD_EXTRA_SYMBOLS` 指向 frontend-core 的 `Module.symvers`；内核侧用 #149 的 `Module.symvers b2d2f7c8…`），产出新 hash；**禁止复用 initrd 内旧件**。
2. 放置（双根 + 扁平）：
   - `/ros/airoha-pon-frontend-core.ko`、`/ros/airoha-en7572.ko`、`/ros/airoha-xpon.ko`；
   - `/ros/lib/modules/6.18.60/{airoha-pon-frontend-core,airoha-en7572,airoha-xpon}.ko` 与 `/lib/modules/6.18.60/...`；
   - 两个扁平层同样三件；
   - `modules.dep.system` 追加：`airoha-pon-frontend-core:`、`airoha-en7572: airoha-pon-frontend-core`、`airoha-xpon: airoha-pon-frontend-core`。
3. 启动列表：追加到 `ros.insmodlate`（顺序 frontend-core,en7572,xpon）；预算 `80+63=143 B < 246 B`；保持 `ros.insmoddelay=1`（xpon 可 defer 等 `eth5`）。
4. 固件：`/lib/firmware/airoha/en7572/A60993.elf.dm|.pm` 已在；保留。
5. 用户态：
   - 保留 `/usr/sbin/ponctl`、`/usr/sbin/airoha-pond`、`/usr/bin/pondctl`、`/etc/config/pon`；
   - 新增自有 launcher（静态 ARM64 或 `/option/bin/busybox sh` 脚本）：
     `mkdir -p /var/run` → 解析/应用 `/etc/config/pon`（或调用 `ponctl`）→ `ip link set <line> up` → `ip link set omci0 up`（EPON 则 oam0）→ 启动 `airoha-pond --line line0`；
   - 设备名先做**单一映射**（建议：把 `/etc/config/pon` 的 `device` 改成实际内核名，或在 launcher 里建 altname；避免三名字混用）。
6. 容量：三件约 1.09 MB + launcher，远低于 135 MB 目标与 147.3 MiB 失败线；无容量风险。

### 9.3 验收矩阵（建议）

| 层 | 用例 | 期望 | 环境 |
|---|---|---|---|
| 打包 | 双根/扁平/dep 文件/insmod 预算 | 全部存在、143 B、0 Oops | QEMU |
| 链接 | `ponctl --help`、`pondctl` 无驱动时 | 正常执行；netlink 失败报 `family xpon not found`，不崩 | QEMU |
| 驱动 | 三件加载、probe | xpon 绑定 `1fb64000.ethernet`；`omci0/oam0` 注册；LED triggers | 真机 |
| 配置 | `ponctl mode set xgpon`；`identity set --serial … --registration-id …` | 返回成功；sysfs 回读一致；`serial_configured=true` | 真机 |
| 状态 | `ponctl status` | 5 组字段齐全；`optical_signal=false`、`rx_power_dbm=-40`、无注册；不伪造 online | 真机（无 OLT） |
| 状态 | `pondctl status --line line0`（若启 pond） | 守护进程在线；OMCI/OAM 状态 no-link；socket 路径正确 | 真机 |
| 负向 | 非法 mode/长度错误 serial | CLI 报错、不落盘/不生效 | QEMU/真机 |
| 回归 | 生产 boot54 镜像 | 无 PON 模块时行为与 Boot #55 一致（28/28） | QEMU/真机 |
| 待 OLT | 注册/O5/OMCI/GEM | 不在本轮验收；到时按 RE-SPEC §3.9 序列 | 未来 |

---

## 10. 待证清单（明确未闭环）

1. `of_find_net_device_by_node(gdm2)` 在真机上是否确实找到 `eth5`（源码推导为是；板级未跑）。
2. PON PCS 在 #149 是否已 probe（无 dmesg 行；需 `/sys/bus/platform/drivers/...` 或 debugfs 板上确认）。
3. 重编译后的 `airoha-xpon` 是否能原样通过 #149 头文件（A→#149 仅 net_device/net_device_ops ABI 差异；API 面预计不变）。
4. 阶段 A 的 DTS 变体（`airoha,en7581-eth`）与现有 GDM4/switch/MDIO 布局是否兼容、能否稳定启动（m18 先例支持，但当前 DTS 已为 fast-path 改形）。
5. 当前 Boot #55 的 `/interface ethernet pon monitor` 状态显示（字段已证，monitor 未捕获）。
6. Boot #55 当次 dbgsh TCP 2222 可达性（历史台账已证；当次未留证）。
7. UBI attach `-22` 的根因与是否可通过只读方式修复（当前不影响 PON probe，但影响板载 identity/校准）。
8. PON 数据面阶段 B 的最终 API 归属（B1/B2/B3）——需设计波结合并发参考仓盘点结果裁定。
9. 两个参考仓的确切版本/与 `$A/feeds` 的字节关系（并发 agent 盘点中）。

---

## 11. 速查（路径 / 哈希）

**内核/构建**
- `$K`：`/home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev`（#149 源码/配置；`Image.gz 1d9d8c86…`/DTB `5945c2a1…` 为旧产物）
- `$K149`：`/home/free/xg-040g-md/fwdfast_rea/work/kernel149/linux-6.18.60-149-src`
- `$B149/arch/arm64/boot/Image.gz` = `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`
- 生产 FIT `boot54` = `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4`
- 生产 FDT = `83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08`
- 生产 initrd = `9573d4e1205ff418c3d6f02ee185ba3f9afcd99af1b1680c8eb67a4405e72768`
- 板级 DTS = `7dca67131553cbe85d762f0d691eb5067465b84efd91f326c950d059bddeda3b`

**PON 资产**
- PON MAC 源：`$A/feeds/pon_drivers/airoha-xpon/src/`
- 光前端源：`$A/feeds/pon_drivers/airoha-pon-frontends/src/`
- 用户态源：`$A/feeds/pon_userspace/{airoha-ponctl,airoha-pon-daemons,airoha-pon-debug}`
- compat 用 `ros-pon`：`$A/target/linux/airoha/base-files/usr/sbin/ros-pon`
- initrd 内：`airoha-xpon.ko 9eec6090…`、`airoha-en7572.ko 20ccfe5a…`、`airoha-pon-frontend-core.ko 6eb6a90c…`、`ponctl 367719d8…`、`airoha-pond/pondctl e6f90f81…`、`/etc/config/pon eacde149…`

**框架**
- `$R/en7581_fp_work_lag/{en7581_dp.c,en7581_qdma.[ch],en7581_hw.c,en7581_txrx.c,en7581_dts.c,en7581_main.c}`
- `$R/packet_hook/`、`$R/switch_work_c6/`
- `$K/drivers/net/ethernet/airoha/{airoha_eth.c,airoha_eth.h}`
- `$K/drivers/net/pcs/airoha/pcs-airoha-common.c`

**证据**
- Boot #55：`$S/board55_w5b/10_g1/{dmesg_boot.txt,cli_eth.txt,cli_interfaces.txt}`
- Boot #53：`$S/board53_wave3a/10_g1_boot53/cli_eth.txt`
- m18 真机 PON：`/home/free/real/m18e_boot.log:115-119,1670,1771-1783,1884-1893`
- PON 历史交接：`E:\project\ipq_router\XG-040G-MD\doc\20261128-064915-pon-status-handover\HANDOVER.md`
- 官方 7.26 PON 方案：`E:\project\ipq_router\XG-040G-MD\doc\20261124-152506-pon-official-726-plan\HANDOVER.md`
- PON R1–R10：`E:\project\ipq_router\XG-040G-MD\doc\20261123-180646\HARD-RULES.md`
- 合并设计：`$R/realdevice_merge/MERGE_DESIGN.md`
- 晋级打包：`$S/bridge2_netfilter/promotion_packaging_20261207.md`、`promotion_prep_20261207.md`

---

（完）
