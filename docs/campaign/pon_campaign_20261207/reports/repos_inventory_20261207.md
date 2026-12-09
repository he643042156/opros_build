# Wave 7-A：PON 参考仓库盘点与集成事实

- 日期：2026-12-07
- 波次：Wave 7-A（RESEARCH ONLY；无上板、无 QEMU、无项目仓库 git 操作）
- 服务器：`ssh -F C:/Users/hwb/.ssh/config ax3lab`
- 工作根：`/home/free/xg-040g-md/fwdfast_rea`
- 参考仓库克隆目录：`/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/repos/`
- 交付目录：`/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/`
- 哈希清单：同目录 `SHA256SUMS.pon_inventory`
- **判定：REPOS-MAPPED**（两仓库已完整盘点；无信息获取阻塞。集成侧存在一项已定位的硬依赖：当前真机数据面 `en7581_fp.ko` 的 WP8-lite `eth5` 占位 netdev 不能被 `airoha-xpon.ko` 直接绑定，见 §5、§7-Q7；属设计波次决策，不是本波阻塞。）

## 0. 结论摘要

| 项 | 结论 |
|---|---|
| 两仓库克隆 commit | userspace `a903fcc80f4b89f9b9e59a02d3ba1fc5550819a5`（2026-11-16 19:55:12 +0800）；drivers `47ad31349807099cf84c8ca9fb1a3f10120ef9ee`（2026-11-16 19:48:24 +0800） |
| 仓库性质 | 两者都是 OpenWrt feed 包仓库，不是独立 SDK；drivers 提供 `airoha-xpon` + `airoha-pon-frontends` 两个 KernelPackage；userspace 提供 `airoha-ponctl`、`airoha-pon-daemons`、`airoha-pon-debug`、`luci-app-pon`、`luci-app-iptv` |
| 内核目标 | 仓库自身不写死内核版本；其上游集成工程 ponwrt 的 `target/linux/generic/kernel-6.18 = 6.18.60`，本地 ponwrt 构建树与历史构建日志均针对 **6.18.60**；与我们的 #149 基线完全同版 |
| 用户态-内核 ABI | 4 条：① Generic Netlink family `xpon` v1（GET_LINE/SET_LINE/GET_STATUS）；② PON netdev 下的 `xpon/` sysfs 属性；③ `omci%d`/`oam%d` 裸 PDU 控制 netdev（ARPHRD_NONE）+ AF_PACKET；④ debugfs。无 ioctl、无字符设备、无自定义 netlink 数据面 |
| 参数面 | `/etc/config/pon`（UCI 文本，守护进程自带解析器）；`ponctl mode set` / `identity set`；LuCI PON 页面。可配置：线路模式、SN、Registration-ID、OMCC 版本、增强安全开关、Alloc-ID 超时、OMCI/EPON 各自身份字段、LOID/密码、CTC OUI/版本、GE 口数 |
| 状态面 | `ponctl status [--json]`：line/frontend/registration/datapath/counters 五组；`pondctl status|datapath|events`：OMCI/OAM 协议态与事件；LuCI 状态页聚合两者。含 LOS（optical_signal）、XGTC/PCS 同步、ONU O1/O2-3/O4/O5/O7、MPCP/LLID、TX/RX 光功率、温度、电压、偏置、校准、计数器 |
| 固件 | EN7572 需要 `A60993.elf.pm`（14808 B，sha256 `7a8926b4…`）与 `A60993.elf.dm`（60 B，sha256 `47fbdeda…`），安装路径 `/lib/firmware/airoha/en7572/`；我们项目 2026-12-03 的 QEMU 根中已有同哈希副本 |
| 与 ponwrt@f6977f2 关系 | submodule 是 **OpenWrt 发行版骨架**，以 `feeds.conf.default` 外链这两个仓库，**不内嵌**其源码；本地 ponwrt 构建树的 feed checkout 与本波克隆 **同 commit 且 `diff -r` 为空**。即：两仓库就是该快照实际使用的源 |
| 内核侧现状 | 我们的 `kernel149/linux-6.18.60-149-src` 已包含 ponwrt 的 PON 内核补丁（922 数据/控制路径、925 PPE 元数据、608 PON PCS），且 `include/linux/airoha-eth.h`、`include/linux/pcs/pcs-airoha.h` 与补丁新增文件 **sha256 完全一致**；`Module.symvers` 已导出全部 `airoha_eth_pon_*`/`airoha_pcs_pon_*`；板级 DTS 已含 `xpon_mac`/`pon_pcs`/`en7572`/`gdm2` 节点 |
| 源基推荐 | kmod 与用户态直接用两仓库对应 commit；内核侧沿用我们现有 6.18.60 树（不需要再移植 922/925/608）；DTS 沿用现有 `en7581-xg-040g-md-fp.dts`，但须解决 §5.3 的 netdev 命名/绑定适配 |
| 最大集成风险 | 当前 `en7581_fp.ko` 故意让 `airoha_eth` 不绑定 `ethernet@1fb50000`，其 WP8-lite `eth5` 只是占位（无 QDMA/GDM2 数据面，xmit 全部丢弃）。`airoha-xpon.ko` 的 probe 会调用 `airoha_eth_pon_configure()` 并校验 `netdev_ops == &airoha_netdev_ops`，因此在占位 `eth5` 上必然失败。PON 上线与状态显示的前置条件是：由设计波次决定在 `en7581_fp` 内实现 PON provider 胶水（WP8），或调整 `airoha-xpon` 的绑定方式 |

---

## 1. 取证快照

### 1.1 克隆与 commit

```text
/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/repos/openwrt-pon-userspace
  HEAD a903fcc80f4b89f9b9e59a02d3ba1fc5550819a5  2026-11-16 19:55:12 +0800
  oam: report the active ONU serial
  70 files (excluding .git)

/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/repos/openwrt-pon-drivers
  HEAD 47ad31349807099cf84c8ca9fb1a3f10120ef9ee  2026-11-16 19:48:24 +0800
  airoha-xpon: simplify EPON TX recovery diagnostics
  41 files (excluding .git)
```

两仓库均为 `main` 单分支，工作区干净，无子模块。克隆后未做任何修改。

### 1.2 本地参照物

| 参照物 | 路径 | commit / 说明 |
|---|---|---|
| ponwrt submodule | `/home/free/xg-040g-md/fwdfast_rea/git/opros_dev/ponwrt` | `f6977f2947eb355b106470354feae3d14868fbdd`，tag `snapshot-20261116`，2026-11-16 20:20:54 +0800；97 MB 完整 OpenWrt 树 |
| ponwrt 构建树 | `/home/free/xg-040g-md/src/ponwrt` | 同 commit `f6977f2`；`feeds/pon_drivers` HEAD `47ad313…`、`feeds/pon_userspace` HEAD `a903fcc…`；工作区有本项目的 fwdfast/ROS 本地改动（config-6.18、image/an7581.mk、modules.mk），与本波源基判断无关 |
| 我们的内核 | `/home/free/xg-040g-md/fwdfast_rea/work/kernel149/linux-6.18.60-149-src` | Linux 6.18.60；构建树 `build149`，`Image.gz` sha256 `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` |
| 板级 DTS | 同上 `arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts` | 1684 行；已含 PON 节点，见 §5 |
| 历史 PON 产物 | `staging/wp12/switch/wp12p3_qemu/work/root` | 2026-12-03 构建并放入 QEMU 根：`airoha-xpon.ko`、frontends 三个 ko、`ponctl`、`airoha-pond`、EN7572 固件；**无加载/运行证据**（待证） |

### 1.3 哈希与引用约定

- 全部仓库文件与关键外部文件的 sha256 见 `SHA256SUMS.pon_inventory`（152 行，含两仓库 git commit 行）。
- 本报告中的源码引用均相对于对应仓库根；仓库根前缀：
  - `USR/` = `/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/repos/openwrt-pon-userspace/`
  - `DRV/` = `/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/repos/openwrt-pon-drivers/`
  - `PW/` = `/home/free/xg-040g-md/fwdfast_rea/git/opros_dev/ponwrt/`
  - `K149/` = `/home/free/xg-040g-md/fwdfast_rea/work/kernel149/linux-6.18.60-149-src/`
- 行为结论均来自实际克隆源码；二进制仅用于产物存在性/链接属性佐证，且不以裸 objdump 下行为结论。

---

## 2. openwrt-pon-userspace 清单（commit a903fcc）

### 2.1 包构成

| 包 | 版本 | 内容 | 入口 |
|---|---|---|---|
| `airoha-ponctl` | 0.2.0 | Rust CLI，模式/身份/状态/data-path 查询与设置 | `/usr/sbin/ponctl` |
| `airoha-pon-daemons` | 0.3.0 | Rust 守护进程 `airoha-pond`，OMCI 与 OAM 协议引擎；安装时硬链接为 `/usr/bin/pondctl` | `airoha-pond --line NAME`；`pondctl status|datapath|events --line NAME` |
| `airoha-pon-debug` | 0.1.0 | shell 采集/诊断包（tcpdump、debugfs、sysfs、协议状态打包） | `/usr/libexec/airoha-pon-debug`、`/etc/init.d/airoha-pon-debug` |
| `luci-app-pon` | 0.1.0 | LuCI 配置/状态/诊断/硬件身份页面 | Web UI |
| `luci-app-iptv` | 0.1.0 | IPTV 桥接辅助（非 PON 核心，依赖 `airoha-pond`/`ponctl` 仅为菜单共存） | Web UI + `/etc/init.d/iptv` |

依据：`USR/README.md:1-12`；`USR/airoha-ponctl/Makefile:5-49`；`USR/airoha-pon-daemons/Makefile:5-45`；`USR/airoha-pon-debug/Makefile`；`USR/luci-app-pon/Makefile:5-14`。

### 2.2 构建系统

- 两个 Rust 包均为 OpenWrt 包，使用 `$(TOPDIR)/rules.mk` + `$(INCLUDE_DIR)/package.mk` + `feeds/packages/lang/rust/rust-package.mk`，最终以 `RustBinPackage` 构建（`USR/airoha-ponctl/Makefile:14-15,49`；`USR/airoha-pon-daemons/Makefile:15-16,45`）。
- 构建依赖：`PKG_BUILD_DEPENDS:=rust/host`；目标依赖 `$(RUST_ARCH_DEPENDS)`。OpenWrt/ImmortalWrt 的 Rust 交叉工具链目标为 `aarch64-unknown-linux-musl`。
- 守护进程外部 crate 只有 `aes 0.8.4`、`cmac 0.7.2`（`USR/airoha-pon-daemons/src/Cargo.toml:10-12`），其传递依赖均为纯 Rust（`Cargo.lock` 见 `USR/airoha-pon-daemons/src/Cargo.lock`）；`ponctl` 无 crate 依赖（`USR/airoha-ponctl/src/Cargo.lock`）。离线构建需 vendor crates 或复用现有 cargo registry 缓存。
- 本机已有构建产物为 **动态 PIE + musl**：`interpreter /lib/ld-musl-aarch64.so.1`，`NEEDED libgcc_s.so.1, libc.so`（对 `/home/free/xg-040g-md/src/ponwrt/build_dir/.../ponctl` 与 `.../airoha-pond` 的 `readelf` 结果）。运行环境必须提供 musl 动态加载器与 libgcc_s；若要脱离 OpenWrt 根，建议改为 `+crt-static` 的静态 musl 构建（设计波次决定）。
- 与 OpenWrt 的耦合仅是“打包 + init 脚本”；两个二进制本身不链接 libuci/libubox/procd。

### 2.3 运行时依赖与 OpenWrt 环境要求

| 依赖 | 用途 | 是否必需 |
|---|---|---|
| `/etc/config/pon` | 线路/OMCI/OAM 配置；守护进程用内置 UCI 子集解析器读取（`USR/airoha-pon-daemons/src/src/config.rs:32-112`） | 必需（路径写死 `agent.rs:120`） |
| procd + `/etc/rc.common` | 仅 init 脚本用于实例守护/重启（`USR/airoha-pon-daemons/files/airoha-pond.init:7-9,41-47`） | OpenWrt 下必需；裸环境可用任意 supervisor 替代 |
| UCI 命令 | init 脚本 `config_load/config_get/config_foreach`；守护进程不调用 libuci | OpenWrt 下必需；裸环境可手写配置或自带解析 |
| `ip` 命令 | init 脚本 `ip link set omci0/oam0 up`（`airoha-pond.init:39`） | 必需（busybox ip 或 iproute2） |
| `/dev/urandom` | OMCI 增强安全随机数（`USR/airoha-pon-daemons/src/src/omci/security.rs:28-30`） | 必需 |
| AF_PACKET + CAP_NET_RAW | OMCI/OAM 裸 PDU 收发（`USR/airoha-pon-daemons/src/src/transport.rs:9-16,92-143`） | 必需（root） |
| Generic Netlink + CAP_NET_ADMIN | `ponctl mode set`；family 命令带 `GENL_ADMIN_PERM`（`DRV/airoha-xpon/src/airoha-xpon-netlink.c:163-166`） | 设置模式时必需（root） |
| `/var/run/airoha-pond.<line>.sock` | `pondctl` 控制 socket，权限 0600（`USR/airoha-pon-daemons/src/src/agent.rs:29-31`；`control.rs:14-35`） | 守护进程运行时必需 |
| tcpdump | `airoha-pon-debug` 抓包（可选诊断） | 可选 |
| LuCI/rpcd/jshn/jsonfilter/mtd/ubi-utils/nand-utils | 仅 LuCI 页面与板级数据写入（`USR/luci-app-pon/Makefile:7-8`；`USR/luci-app-pon/root/usr/libexec/airoha-pon-data`） | 可选 |

结论：**协议守护进程与 `ponctl` 可脱离 OpenWrt 独立运行**；OpenWrt 依赖集中在 `procd` init、`ip` 命令和 LuCI。我们的 RouterOS 兼容根需要自备启动器与 musl 运行时（§7-Q9）。

### 2.4 与内核的通信方式（用户态视角）

1. **Generic Netlink**：`ponctl` 直接 `socket(AF_NETLINK, SOCK_RAW, NETLINK_GENERIC)`，解析 family `xpon`，发送 `GET_LINE/SET_LINE/GET_STATUS`（`USR/airoha-ponctl/src/src/netlink.rs:7-27,151-336`）。无 libnl 依赖，手写 netlink 报文。
2. **sysfs**：PON netdev 下的 `xpon/` 属性目录，由驱动在 netdev 上创建 `sysfs_create_link(..., "xpon")`（`DRV/airoha-xpon/src/airoha-xpon-main.c:519-542`）。`ponctl` 以 `/sys/class/net/*/xpon/serial_number` 是否存在发现 PON 设备（`main.rs:35-55`）。
3. **AF_PACKET 裸 PDU**：OMCI 守护进程绑定 `omci0`，OAM 守护进程绑定 `oam0`，`ETH_P_ALL` + `PACKET_IGNORE_OUTGOING`，收发无以太网头的完整协议 PDU（`transport.rs:92-210`；`omci/mod.rs:124-223`；`oam/mod.rs:59-158`）。
4. **Unix socket**：`/var/run/airoha-pond.<line>.sock` 提供 `STATUS 1`、`DATAPATH 1`、`EVENTS 1 <seq>` 文本协议（`omci/control.rs:192-230`；`oam/control.rs:136-166`）。
5. 无 ioctl、无字符设备、无 `/proc` 自定义接口；`/proc` 仅出现在 debug 采集脚本的通用信息中。

### 2.5 参数面（可配置 PON 参数全集）

配置文件 `USR/airoha-ponctl/files/pon.config`（安装为 `/etc/config/pon`，0600）：

| section | 选项 | 取值/约束 | 作用 |
|---|---|---|---|
| `xpon` | `device` | netdev 名（默认 `pon0`） | 目标 PON 接口 |
| | `mode` | `''`(驱动默认), `xgpon`, `xgspon`, `epon-10g-1g`, `epon-10g-10g`；CLI 另接受 `gpon`,`epon-1g` | 线路模式（`ponctl mode set` → genl SET_LINE） |
| | `serial_number` | 16 hex，或 `VEND`+8 hex，或 `default` | ONU SN，写入 sysfs `serial_number` |
| | `registration_id` | `text:...` 或 72 hex，或 `default` | XG-PON Registration-ID，写入 sysfs `registration_id` |
| `omci` | `line`, `device` | 关联 xpon section；控制 netdev（默认 `omci0`） | 守护进程实例绑定 |
| | `omcc_version` | `0xb0`/`0x86` | OMCC 版本兼容性 |
| | `disable_enhanced_security` | `0`/`1` | 关闭 Class 332 增强安全 |
| | `alloc_id_timeout` | 秒；`0`=不限 | OMCI 数据通道等待 PLOAM Alloc-ID 的超时 |
| | `vendor_id`(4), `equipment_id`(20), `hardware_version`(14), `software_version`(14), `operator_id`(4) | ASCII | ONU-G/ONU2-G 身份 |
| | `loid`(24), `loid_password`(12) | ASCII | CTC LOID 认证 |
| `oam` | `line`, `device` | 关联 xpon section；控制 netdev（默认 `oam0`） | EPON 守护进程实例绑定 |
| | `operator` | `ieee`/`ctc` | 纯 802.3ah 或 CTC 扩展 |
| | `ctc_oui` | 6 hex | CTC OUI |
| | `ctc_versions` | 十六进制列表（如 `21 30`） | CTC 版本协商顺序 |
| | `vendor_id`(4), `model`(4), `equipment_id`(16), `hardware_version`(8), `software_version`(16), `firmware_version`(127), `chipset_id`(16 hex), `ge_ports`(1..64) | ASCII/数值 | EPON 身份与能力 |
| | `loid`(24), `loid_password`(12) | ASCII | CTC LOID 认证 |

依据：`USR/airoha-ponctl/files/pon.config:1-41`；`USR/airoha-pon-daemons/README.md` 配置小节；`USR/airoha-pon-daemons/src/src/omci/config.rs:5-113`；`oam/config.rs:8-125`；LuCI 字段 `USR/luci-app-pon/htdocs/luci-static/resources/view/pon/config.js:129-287`。

补充：
- `ponctl identity set` 支持 `--serial`（16 hex 或 VEND+8hex 或 `default`）与 `--registration-id`（`text:`/`hex:`/裸 72hex/`default`）（`USR/airoha-ponctl/src/src/main.rs:107-209`）。
- 板级身份（`pon_sn`/`pon_mac`/`lan_base_mac` 等）由独立的 `pon-board-identity` 与 `/etc/board.json` 管理（`USR/IDENTITY.md`；`luci-app-pon/root/usr/libexec/pon-board-identity`），不属于 `/etc/config/pon`，但会影响 SN/MAC 来源。
- 未暴露 PLOAM Password 配置项（XG-PON 注册口令）；是否影响目标 OLT 见 §7-Q10。

### 2.6 状态面（可显示 PON 状态全集）

#### A. `ponctl status`（内核 genl 快照，`netlink.rs:347-418` 定义字段顺序）

| 组 | 字段 | 含义 |
|---|---|---|
| line | configured_mode, active_mode, mode_pending, lifecycle, last_start_error, optical_signal, rx_active, phy_ready, xgtc_sync, pcs_sync, pcs_profile_valid, pcs_profile | 配置/激活模式、生命周期（stopped/wait-optical-signal/pma-configured/wait-line-sync/protocol-activating/operational/error）、LOS 反相（optical_signal）、PHY ready、XGTC 同步（hunt/pre-sync/in-sync/re-sync）、PCS 同步与 profile |
| frontend | error, calibration, tx_gate_enabled, temperature_8472, voltage_8472, tx_bias_8472, tx_power_8472, rx_power_8472 | 光前端遥测；`ponctl` 换算为 °C、V、mA、dBm（`USR/airoha-ponctl/src/src/status.rs:86-114`） |
| registration | onu_state, onu_id_valid, onu_id, mpcp_state, llid_valid, llid, upstream_tx_armed, serial_configured, registration_id_configured | XG-PON O1/O2-3/O4/O5/O7 与 ONU-ID；EPON MPCP/LLID；上行突发是否已武装；身份是否生效 |
| datapath | data_path_configured, service_ready | GEM/T-CONT（或 LLID）数据通道是否已配置；业务就绪 |
| counters | rx_start_count, xgtc_rx, upstream_bursts_tx, ploamd_rx, ploamu_tx, xgem_rx, xgem_tx, discovery_gates, register_requests, register_messages, register_acks, register_nacks, mpcp_timeouts, mac_errors, sync_losses, recoveries, full_reinitializations | XG-PON MIB 与 EPON MPCP/恢复计数 |

- `ponctl status --json` 输出带 `schema_version:1` 的稳定 JSON（`status.rs:53-67`）。
- 光功率换算：`tx/rx_power_dbm = 10*log10(raw) - 40`，raw=0 时为 -40 dBm（`status.rs:101-113`）。
- **没有独立的 LOS/LOF 布尔字段**：LOS 由 `line.optical_signal` 反相表达，LOF 由 `counters.sync_losses` 表达（XG-PON 取 `phy_lof_count`）。
- **没有 SLA/DBA/T-CONT 带宽/授权状态**：仅 `data_path_configured` 与计数器；DBA 细节未暴露（§7-Q12）。
- **没有直接在状态里显示 SN 字符串**：只有 `serial_configured` 布尔；SN 字符串通过 sysfs `active_serial_number` 或 `ponctl identity` 显示。

#### B. `pondctl`（协议守护进程状态）

- OMCI（`USR/airoha-pon-daemons/src/src/omci/control.rs:232-355`）：`channel_available`、`loid_configured`、`authentication_status/meaning`（not-authenticated/accepted/loid-not-found/password-mismatch/loid-conflict 等）、OLT vendor/equipment/version、rx/tx/parse 计数、T-CONT/GEM/GEM-IWTP/VLAN 规则计数、`vlan_ids`、`multicast_vlan_ids`、`igmp_upstream_vlan_ids`、`igmp_upstream_tag_controls`、`enhanced_security`、`broadcast_key_indexes`、`data_path_candidate_count`、`data_path_all_vlans`、`backend_state`（waiting-for-gem/waiting-for-alloc-id/alloc-id-timeout/applied/apply-failed/clear-failed/ambiguous-gem-mapping）、`active_alloc_id`、`active_gem_id`、`backend_error`、`event_sequence`、`last_transaction`。
- OMCI datapath（`omci/control.rs:376-460`）：候选 `alloc_id/gem_id/vlan_id/pbit_mask/multicast`；实体表（Class 47/84/130/171/266/268/280/281/309/310）及属性/表行十六进制。
- OAM（`USR/airoha-pon-daemons/src/src/oam/control.rs:167-241`）：`channel_available`、`operator`、`ieee_discovery_completed`、`loid_configured`、rx/tx/parse、information/event/organization 计数、`last_code`、`ctc_discovery_state`、`ctc_version`、`authentication_status/failure`、`ctc_get_requests/set_requests/unsupported_requests`、`vlan_object`、`vlan_mode`、`vlan_ids`。
- 事件流：JSONL，`sequence/timestamp_ms/kind/message`，容量 256（`omci/control.rs:15-17,169-182`；`oam/control.rs:13-14`）。

#### C. LuCI 状态页

聚合 A+B，展示：当前/配置模式、生命周期、光信号、RX/TX 光功率、温度、PHY ready、XGTC 同步、ONU 状态/ID、数据通道/业务就绪、上行突发、校准状态、前端 TX gate、全部计数器；EPON 侧展示 PCS 同步、MPCP 状态、LLID0、数据通道、上行突发与 EPON 计数器；OMCI 侧展示通道/LOID 认证/OLT 身份/数据通道/VLAN/IGMP/广播密钥/消息计数；OAM 侧展示 IEEE/CTC 发现、版本、认证、VLAN。依据 `USR/luci-app-pon/htdocs/luci-static/resources/view/pon/status.js:309-452`。

### 2.7 OMCI 引擎能力

- 线格式：Baseline 44/48 字节（带 MIC）；Extended 10 字节头，PDU 总长最大 1980 字节；device ID 0x0a/0x0b（`USR/airoha-pon-daemons/src/src/omci/protocol.rs:10-18,103-135`）。
- 动作：Create/Delete/Set/Get/Get-All-Alarms/Get-All-Alarms-Next/MIB Upload/MIB Upload Next/MIB Reset/Synchronize Time/Get Next/Get Current Data/Set Table/Attribute Value Change（`protocol.rs:28-41`）。
- MIB：`schema.rs` 定义 **43 个** 受管实体类（class id: 2,5,6,7,11,24,45,47,52,79,84,89,130,131,133,171,247,256,257,262,263,264,266,267,268,272,273,274,277,278,280,281,287,296,309,310,311,312,329,332,334,351,0xfffa；`schema.rs:11-53`），覆盖 ONU-G/ONU2-G/ANI-G/UNI-G/T-CONT/GEM/桥/VLAN/802.1p/组播/PM/增强安全/CTC LOID 认证等。
- 增强安全：Class 332，AES-CMAC-128 固定 PSK、MSK 派生、随机数来自 `/dev/urandom`；MSK 通过 sysfs `omci_msk` 装入内核（`USR/airoha-pon-daemons/src/src/omci/security.rs:11-90`；`omci/mod.rs:175-185`；`omci/backend.rs:265-274`）。
- 数据通道后端：把 MIB 快照转换为 `alloc:gem:vlan:pbit:multicast` 列表，写入 sysfs `data_path`；写 `service_ready`；读 `active_serial_number` 覆盖身份（`omci/backend.rs:47-312`）。
- CTC LOID 认证：Class 0xfffa，属性 4 的 Set 触发，结果码映射 not-authenticated/accepted/loid-not-found/password-mismatch/loid-conflict（`omci/mod.rs:34-44,150-163`）。

### 2.8 OAM 引擎能力（IEEE 802.3ah + CTC）

- 帧：Slow Protocols 组播 `01:80:c2:00:00:02`、EtherType 0x8809、subtype 0x03；Information(0x00)/Event Notification(0x01)/Variable Request(0x02)/Loopback Control(0x04)/Organization Specific(0xfe)；最小 60 字节（`USR/airoha-pon-daemons/src/src/oam/frame.rs:7-19`）。
- IEEE 发现：Local/Remote/Organization Specific TLV 交换（`oam/ieee.rs:6-10`）。
- CTC：OUI 校验、版本协商、Authentication(0x05)/Get(0x01)/Set(0x03)、LOID/密码、扩展属性 VLAN（Leaf 0x0021）、VLAN 模式 0..4（`oam/ctc.rs:10-20,37,115-165,188-240,499-539`）。
- 业务就绪：CTC 认证 accepted 时写 sysfs `service_ready=1`；EPON SN 优先取 `active_serial_number`，否则 VEND+MAC 后 4 字节（`oam/mod.rs:35-39,140-147,161-183`；`oam/config.rs:114-125`）。

---

## 3. openwrt-pon-drivers 清单（commit 47ad313）

### 3.1 包构成

| KernelPackage | 模块 | 依赖 | 固件 |
|---|---|---|---|
| `kmod-airoha-pon-frontend` | `airoha-pon-frontend-core.ko` | TARGET an7581/an7583 | 无 |
| `kmod-airoha-en7572` | `airoha-en7572.ko` | +kmod-airoha-pon-frontend | `/lib/firmware/airoha/en7572/A60993.elf.pm|.dm` |
| `kmod-airoha-paged-bosa` | `airoha-paged-bosa.ko`（gn28l95 + ux3363） | 仅 TARGET an7581 | 无（板级 NVMEM） |
| `kmod-airoha-xpon` | `airoha-xpon.ko` | +kmod-airoha-pon-frontend | 无 |

依据：`DRV/airoha-pon-frontends/Makefile:13-63`；`DRV/airoha-xpon/Makefile:14-34`；`DRV/airoha-pon-frontends/src/Makefile:5-10`；`DRV/airoha-xpon/src/Makefile:4-10`。

构建方式：OpenWrt `KernelPackage`；`airoha-xpon` 通过 `AIROHA_PON_FRONTEND_INCLUDE` 与 `KBUILD_EXTRA_SYMBOLS` 引用 frontend 的导出符号（`DRV/airoha-xpon/Makefile:27-32`）。仓库内**没有 Kconfig 文件**（`KCONFIG:=` 为空）；模块对内核配置的隐式要求见 §6.1。

### 3.2 驱动架构

**`airoha-xpon.ko`**（平台驱动，compatible `airoha,an7581-xpon-mac` / `airoha,an7583-xpon-mac`，`DRV/airoha-xpon/src/airoha-xpon-main.c:756-765`）：

- 资源：`xgpon`、`epon`、`pon-phy` 三个 MMIO 窗口（**DTS 的 `gpon` 窗口未被驱动映射**，`main.c:621-636`）；IRQ `mac`、`phy`（`main.c:693-700`）。
- 拥有 XGTC/PLOAM/T-CONT/GEM、BEN（突发使能）、AES/PLOAM 密钥、ONU 状态机；EPON 侧拥有 MPCP/LLID 状态机（`private.h:59-136,257-311`；`xgpon.c`；`epon.c`；`ploam.c`；`crypto.c`）。
- 光学前端通过 provider 注册表按 `optical-front-end` phandle 获取（`main.c:650-657`；`frontend-core.c:67-108`）。
- PCS 通过 `fwnode_pcs_get(dev_fwnode(dev),0)` 获取（`main.c:644-647`），使用 `airoha_pcs_pon_*` API 配置/训练/停止 RX 与读取 PMA 状态（`xgpon.c`/`epon.c`/`diagnostics.c:411-479`）。
- 数据面：PON GDM2 netdev 由 `airoha_eth` 创建；xpon 通过 `data-path` phandle 找到它，调用 `airoha_eth_pon_configure()` 建立 T-CONT/GEM 映射（`main.c:544-578`）；通过 `airoha_eth_pon_register_controller()` 注册 `airoha_pon_link_ops`（`main.c:728-734`）。
- 创建控制 netdev `omci%d`/`oam%d`（`main.c:681-690`；`omci.c:148-180`；`oam.c:97-128`）。
- 创建 sysfs 属性、debugfs、LED trigger、genl family（见 §3.5）。
- 探测失败时的关键错误：`data-path does not reference a valid PON GDM2`（`main.c:570-575`）；`failed to bind the PON controller to the GDM2 netdev`（`main.c:728-733`）。

**`airoha-pon-frontend-core.ko`**：provider 注册表 + 操作分派；要求 `prepare/unprepare/get_link_config/set_tx_enable` 四个回调非空（`DRV/airoha-pon-frontends/src/airoha-pon-frontend-core.c:28-54`）；导出 `airoha_pon_frontend_*` 全部 GPL 符号。

**`airoha-en7572.ko`**（I2C，compatible `airoha,en7572`）：MD32 固件加载器 + BOB 校准 + SFF-8472 遥测；详见 §3.6。

**`airoha-paged-bosa.ko`**（I2C，compatible `semtech,gn28l95`/`uxfastic,ux3363`/`fiberhome,hg5x-bosa`/`airoha,paged-bosa`）：分页 BOSA，`APONCAL` 校准容器，I2C 地址固定 0x51（`paged-bosa-main.c:319-326,338-350`）。

### 3.3 DT 要求（从源码 of_parse/nvmem/gpio 调用反推）

`xpon_mac` 节点（`DRV/airoha-xpon/src/airoha-xpon-main.c:621-657`；`mode.c:110-158`；`identity.c:35-133`）：

| 属性 | 必需 | 说明 |
|---|---|---|
| `compatible` | 是 | `airoha,an7581-xpon-mac` 或 `airoha,an7583-xpon-mac` |
| `reg` / `reg-names` | 是 | 驱动映射 `xgpon`、`epon`、`pon-phy`；`gpon` 可存在但不用 |
| `interrupts` / `interrupt-names` | 是 | `mac`、`phy` |
| `pcs-handle` | 是 | `fwnode_pcs_get`；指向 `airoha,an7581-pcs-pon` |
| `airoha,scu` | 是 | syscon regmap |
| `optical-front-end` | 是 | phandle 到 EN7572/BOSA provider |
| `data-path` | 是 | phandle 到 GDM2 netdev 节点 |
| `nvmem-cells`/`nvmem-cell-names = "pon-serial"` | 否 | 默认 SN 来源；缺省时 SN 可用模块参数/sysfs |
| `pinctrl-0` | 否 | 板级 PON pinmux |
| `airoha,default-line-mode` | 否 | 缺省 `xgpon`；可被 bootargs `xpon.mode=` 覆盖 |

`en7572` 节点（`DRV/airoha-pon-frontends/src/airoha-en7572.c:19-32,391,1251-1274,1374-1377`）：

| 属性 | 必需 | 说明 |
|---|---|---|
| `compatible` | 是 | `airoha,en7572` |
| `reg` | 是 | 必须为 0x50（MD32 编程窗口）；驱动再占用 0x51 运行窗口 |
| `tx-disable-gpios` | 否 | 板级 TX_DISABLE；缺省则不控制外部光闸 |
| `nvmem-cells`/`nvmem-cell-names = "calibration"` | 否 | 512 字节 BOB；缺省/无效时用全 0xff 擦除表并告警 |

`paged-bosa` 节点（`DRV/airoha-pon-frontends/src/airoha-paged-bosa-main.c:319-350`）：`reg` 必须 0x51；`tx-disable-gpios` 必需（非 optional）；`calibration` NVMEM 必需（`APONCAL\0` + 0x80 头 + CRC32 校验，`paged-bosa-main.c:13-16,111-163`）。

`GDM2`（由 `airoha_eth` 消费，非 xpon 直接解析）：`compatible = "airoha,eth-mac"`、`reg = <2>`、`airoha,pon-data-path`、`pcs-handle`、`status = "okay"`；`airoha_eth` 校验该属性只允许 GDM2（`K149/drivers/net/ethernet/airoha/airoha_eth.c:4652-4665`）。

`pon_pcs`：`compatible = "airoha,an7581-pcs-pon"`，8 个 reg 窗口、`resets`（`mac`,`phy`）、`airoha,scu`、`#pcs-cells`（`K149/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts:661-700`；补丁 608 新增 `include/linux/pcs/pcs-airoha.h`）。

### 3.4 netdev 创建模型

- **数据 netdev 不由 xpon 创建**：由 `airoha_eth` 的 GDM2 实例创建。PONWRT 原版把它命名为 `pon%d`（`PW/target/linux/airoha/patches-6.18/922-net-airoha-add-AN7581-PON-data-and-control-paths.patch` 中 `strscpy(netdev->name,"pon%d",...)`）；我们的 `K149` 树改为固定 `eth5`（`K149/drivers/net/ethernet/airoha/airoha_eth.c:4659-4663`）。
- **控制 netdev 由 xpon 创建**：`omci%d`（`omci.c:156-179`）与 `oam%d`（`oam.c:105-127`），均为 `ARPHRD_NONE`、`IFF_POINTOPOINT|IFF_NOARP`、`tx_queue_len=32`，MTU 1980/1500，`ndo_get_iflink` 指向 PON netdev，`needs_free_netdev=true`。
- PON GDM2 在 `airoha_eth` 中**跳过 phylink 建立**（`airoha_eth.c:4668-4669`），由 xpon 在 O5 且 GEM 映射有效后调用 `netif_carrier_on` + `netif_tx_wake_all_queues`（`main.c:29-43`）。
- sysfs 链接：`/sys/class/net/<pon>/xpon` → xpon 平台设备；xpon 设备下 `frontend` → 光学前端设备（`main.c:510-542`）。

### 3.5 用户态 ABI（精确）

#### A. Generic Netlink

- family：`"xpon"`，version `1`，`netnsok=true`，module 自持有（`DRV/airoha-xpon/src/airoha-xpon-netlink.c:169-178`）。
- 命令（`netlink.h:17-22`）：`AIROHA_XPON_CMD_GET_LINE=1`、`SET_LINE=2`、`GET_STATUS=3`；`SET_LINE` 带 `GENL_ADMIN_PERM`（`netlink.c:163-166`）。
- 顶层属性（`netlink.h:24-37`）：`IFINDEX=1 (u32)`、`MODE=2 (u8, 1..6)`、`ACTIVE_MODE=3 (u8)`、`LINE=4`、`FRONTEND=5`、`REGISTRATION=6`、`DATAPATH=7`、`COUNTERS=8`。
- `GET_LINE` 请求 `IFINDEX`；回复 `IFINDEX(u32)`、`MODE(u8)`、可选 `ACTIVE_MODE(u8)`（`netlink.c:57-76`）。`SET_LINE` 请求 `IFINDEX`+`MODE`（`netlink.c:79-109`）。
- 模式枚举（`netlink.h:8-15`）：`GPON=1, XGPON=2, XGSPON=3, EPON_1G=4, EPON_10G_1G=5, EPON_10G_10G=6`。
- 状态组字段编号（顺序即 ABI，用户态按 `field_id-1` 查表，`USR/airoha-ponctl/src/src/netlink.rs:410-419,467-475`）：

| 组 (attr) | 字段编号 1..N |
|---|---|
| line (4) | 1 configured_mode(str), 2 active_mode(str), 3 mode_pending(u8), 4 lifecycle(str), 5 last_start_error(s32), 6 optical_signal(u8), 7 rx_active(u8), 8 phy_ready(u8), 9 xgtc_sync(str), 10 pcs_sync(u8), 11 pcs_profile_valid(u8), 12 pcs_profile(str) |
| frontend (5) | 1 error(s32), 2 calibration(str), 3 tx_gate_enabled(u8), 4 temperature_8472(s32), 5 voltage_8472(u32), 6 tx_bias_8472(u32), 7 tx_power_8472(u32), 8 rx_power_8472(u32) |
| registration (6) | 1 onu_state(str), 2 onu_id_valid(u8), 3 onu_id(u32), 4 mpcp_state(str), 5 llid_valid(u8), 6 llid(u32), 7 upstream_tx_armed(u8), 8 serial_configured(u8), 9 registration_id_configured(u8) |
| datapath (7) | 1 data_path_configured(u8), 2 service_ready(u8) |
| counters (8) | 1 rx_start_count(u32), 2 xgtc_rx(u64), 3 upstream_bursts_tx(u64), 4 ploamd_rx(u64), 5 ploamu_tx(u64), 6 xgem_rx(u64), 7 xgem_tx(u64), 8 discovery_gates(u32), 9 register_requests(u32), 10 register_messages(u32), 11 register_acks(u32), 12 register_nacks(u32), 13 mpcp_timeouts(u32), 14 mac_errors(u32), 15 sync_losses(u32), 16 recoveries(u32), 17 full_reinitializations(u32) |

字符串均为 NUL 结尾；u64 使用 `nla_put_u64_64bit`（`DRV/airoha-xpon/src/airoha-xpon-diagnostics.c:265-335`）。

#### B. sysfs（`/sys/class/net/<pon>/xpon/`）

| 属性 | 权限 | 读写语法 | 依据 |
|---|---|---|---|
| `serial_number` | 0600 | 读：`none\n` 或 16 hex + `\n`；写：`default` / `none` / 16 hex | `DRV/airoha-xpon/src/airoha-xpon-control.c:21-82` |
| `active_serial_number` | 0400 | 读：`none\n` 或 16 hex + `\n` | `control.c:142-160` |
| `registration_id` | 0600 | 读：`default-zero\n` 或 72 hex；写：`default` / `none` / 72 hex | `control.c:84-140` |
| `omci_msk` | 0200 | 写：32 hex（仅 XG-PON O5 且非 EPON） | `control.c:162-198` |
| `data_path` | 0644 | 读：`configured=%d count=%u pending=%u` + 每条 ` path=%u:%u:%u:%02x:%u`；写：`clear`、`replace A:G:V:PB:MC ...`、或 `alloc gem`（两字段旧格式） | `control.c:200-295` |
| `service_ready` | 0644 | 读 `0/1`；写 `0/1`；置 1 需链路/注册/O5+data_path（或 EPON registered） | `control.c:297-336` |

`data_path` 写约束：最多 32 条；`alloc_id<=0x3fff`（组播必须 0xffff）、`gem_id<=0xffff`、`vlan_id<=4094` 或 `0xffff`(ANY)、`pbit_mask` 1..0xff；多播标志 0/1（`control.c:245-293`；`private.h:230-255`）。

#### C. 控制 netdev

| 属性 | omci0 | oam0 |
|---|---|---|
| 名称 | `omci%d`（NET_NAME_ENUM） | `oam%d` |
| type | `ARPHRD_NONE`（65534） | `ARPHRD_NONE` |
| flags | `IFF_POINTOPOINT|IFF_NOARP` | 同 |
| MTU | 1980（min 10, max 1980） | 1500（min 1, max 1500） |
| tx_queue_len | 32 | 32 |
| iflink | 指向 PON netdev | 同 |
| 发送 | `airoha_eth_pon_xmit_control(... AIROHA_PON_CTRL_OMCI)`；OMCI 头 10 字节，Baseline 44/48 去 MIC，Extended 按字节 8-9 长度裁剪 | `... AIROHA_PON_CTRL_EPON_OAM)`；完整 OAMPDU |
| 接收 | 仅 `info->id == OMCC ID` 且 READY 才投递 | 仅 LLID/channel 匹配且 READY 才投递 |

依据：`DRV/airoha-xpon/src/airoha-xpon-omci.c:15-251`；`airoha-xpon-oam.c:14-194`。

#### D. debugfs

目录 `/sys/kernel/debug/airoha-xpon-<pon-netdev>/`（`DRV/airoha-xpon/src/airoha-xpon-diagnostics.c:690-713`）：`line`、`frontend`、`pcs`、`mac`、`crypto`、`registration`、`datapath`（0400 只读）；`recover_tx`（0200 只写，`1`=重武装突发路径，`2`=重载前端固件）。

#### E. 模块参数

`serial_number`（16 hex）、`registration_id`（72 hex），权限 0400（`DRV/airoha-xpon/src/airoha-xpon-identity.c:11-19`）。

#### F. 内核内部 provider ABI（xpon ↔ airoha_eth / PCS / frontend）

- `struct airoha_pon_ctrl_rx_info { u16 id; u8 channel; bool oam; bool no_mic; }`
- `struct airoha_pon_ctrl_tx_info { enum type; u16 id; u8 channel; u8 key_index; }`
- `struct airoha_pon_flow_config { u16 gem_id; u16 vlan_id; u8 tcont; u8 pbit_mask; }`
- `struct airoha_pon_link_ops { start, stop, match_control, rx_control, wake_control_tx }`
- `struct airoha_pon_datapath_stats`（16 个 u64 + 32 通道 TX/RX + 4 个 last msg）
- 导出函数：`airoha_eth_pon_xmit_control`、`airoha_eth_pon_replace_flows`、`airoha_eth_pon_configure`、`airoha_eth_pon_configure_epon`、`airoha_eth_pon_get_datapath_stats`、`airoha_eth_pon_register_controller`、`airoha_eth_pon_unregister_controller`（`PW/.../922-*.patch` 新增 `include/linux/airoha-eth.h:1-105`；`K149/include/linux/airoha-eth.h` 同哈希）。
- QDMA 描述符标签：GEM[15:0]、T-CONT[20:16]、P-BIT[28:21]、EPON bit30、VALID bit31（`PW/.../922-*.patch` 的 `airoha_eth.h` 宏）。
- PCS provider：`airoha_pcs_pon_config_rx/retrain_rx/stop_rx/get_rx_status`，`enum airoha_pcs_pon_mode`（6 模式），`struct airoha_pcs_pon_rx_status`（`PW/.../608-*.patch` 新增 `include/linux/pcs/pcs-airoha.h:1-87`；`K149` 同哈希）。

### 3.6 固件与校准

| 文件 | 大小 | sha256 | 安装路径 |
|---|---|---|---|
| `A60993.elf.pm` | 14808 B | `7a8926b4637f8b7220cf69f11c87f9d9f149cad756dafec9b0fa409cfb342d89` | `/lib/firmware/airoha/en7572/A60993.elf.pm` |
| `A60993.elf.dm` | 60 B | `47fbdedacca6a861d02375dbec7d8cbd247e65d5260217b9ac286d9d5421713a` | `/lib/firmware/airoha/en7572/A60993.elf.dm` |

- EN7572 MD32：PM 16 KiB、DM 4 KiB、BOB 512 B（`DRV/airoha-pon-frontends/src/airoha-en7572.c:21-27`）；固件用 `request_firmware` 加载并零填充到窗口（`en7572.c:336-374`）。
- BOB：`devm_nvmem_cell_get(dev,"calibration")`，要求恰好 512 字节；缺失/无效时用全 0xff 擦除表（`en7572.c:376-445`）。
- 板级校准：`PW/target/linux/airoha/dts/an758x-nokia_xg-040g-ubi-parts.dtsi:28-41` 定义 UBI 卷 `bosa` 的 `calibration@2`（offset 2，长 0x200）；stock 分区版在 `an758x-nokia_xg-040g-stock-parts.dtsi:70-85`（mtd `bosa` @0x51c0000，长 0x40000）。
- 我们项目 2026-12-03 的 QEMU 根 `wp12p3_qemu/work/root/lib/firmware/airoha/en7572/` 已有与仓库**完全相同哈希**的两个文件，说明固件资产已在项目内流转。
- paged-bosa：`APONCAL\0` 容器 + 0x80 头 + CRC32；GN28L95/UX3363 支持 XGPON + EPON_10G_1G（`paged-bosa-gn28l95.c:101-111`；`ux3363.c:122-132`）。

### 3.7 目标内核版本

- 两仓库自身没有内核版本声明，是 out-of-tree kernel module 源码，依赖内核提供 `include/linux/airoha-eth.h`、`include/linux/pcs/pcs-airoha.h` 与对应导出符号。
- 其唯一已知集成工程 ponwrt：`target/linux/generic/kernel-6.18 = 6.18.60`；`patches-6.18`；本地 ponwrt 构建树内核也是 6.18.60；2026-12-01/12-03 的历史构建日志显示 `linux-6.18.60-realdev` 上 `airoha-xpon.ko` 与 frontends 全部编译成功（仅 `MODULE_DESCRIPTION` 警告）。
- 结论：**目标内核 = 6.18.60**，与我们的 #149 基线同版；真实漂移风险很低（§6）。

---

## 4. 与 ponwrt@f6977f2 的交叉比对与源基推荐

### 4.1 ponwrt submodule 不是源码载体

- `ponwrt` 是完整 OpenWrt/ImmortalWrt 树（97 MB，`git ls-tree` 11,078 个跟踪文件），`feeds.conf.default:6-7` 明确外链：
  ```text
  src-git pon_drivers https://github.com/pbs05/openwrt-pon-drivers.git
  src-git pon_userspace https://github.com/pbs05/openwrt-pon-userspace.git
  ```
- 在 ponwrt 树内按文件名搜索 `airoha-xpon*`/`airoha-pon*`/`ponctl*`/`A60993*`，**零命中**；即 submodule 不内嵌两仓库源码。
- 其价值在于：OpenWrt 构建系统、`patches-6.18` 内核补丁、板级 DTS、image 定义、config。

### 4.2 本地构建树证明两仓库就是该快照的源

| 证据 | 结果 |
|---|---|
| `/home/free/xg-040g-md/src/ponwrt/feeds/pon_drivers` HEAD | `47ad31349807099cf84c8ca9fb1a3f10120ef9ee`（与本波克隆同） |
| `/home/free/xg-040g-md/src/ponwrt/feeds/pon_userspace` HEAD | `a903fcc80f4b89f9b9e59a02d3ba1fc5550819a5`（同） |
| `diff -r -x .git feeds/pon_drivers 克隆/openwrt-pon-drivers` | 无差异（RC=0） |
| `diff -r -x .git feeds/pon_userspace 克隆/openwrt-pon-userspace` | 无差异（RC=0） |
| `build_dir/.../linux-airoha_an7581/airoha-xpon/*.c` vs 克隆 `src/*.c` | 仅构建元数据文件差异；C 源码一致 |
| `build_dir/.../airoha-pon-daemons-0.3.0/src` vs 克隆 `src/src` | 无差异（RC=0） |
| `build_dir/.../airoha-ponctl-0.2.0/src` vs 克隆 `src/src` | 无差异（RC=0） |

结论：**两仓库不是“提取子集/分叉”，而是该 ponwrt 快照实际消费的 feed 源；克隆到的 commit 就是快照构建所用 commit。**

### 4.3 内核侧：我们已具备 PON 补丁

| 检查 | 结果 |
|---|---|
| `K149/include/linux/airoha-eth.h` vs 从补丁 922 提取的新文件 | sha256 均为 `eea74c19669ce97df361de2edec3defab92de138e9e74c7d5a95b386b377fc4f`，`diff` 相同 |
| `K149/include/linux/pcs/pcs-airoha.h` vs 从补丁 608 提取的新文件 | sha256 均为 `10195a7891a22c9f3df714331d19bc236021127f3cb0fea62aa753deec7fb260`，`diff` 相同 |
| `K149/drivers/net/ethernet/airoha/airoha_eth.c` | 含 `airoha_eth_pon_commit_config` 等补丁 922/925 标记与全部导出函数 |
| `build149/Module.symvers` | 已导出 `airoha_eth_pon_xmit_control/replace_flows/configure/configure_epon/get_datapath_stats/register_controller/unregister_controller` 与 `airoha_pcs_pon_config_rx/retrain_rx/stop_rx/get_rx_status`（均 EXPORT_SYMBOL_GPL） |
| `K149/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts` | 已含 `xpon_mac`（okay）、`pon_pcs`、`en7572@0x50`、`gdm2` + `airoha,pon-data-path`、`bosa` 校准、`pon_serial` |
| `K149/.config`（build149） | `NET_AIROHA=y`、`PCS_AIROHA=y`、`PCS_AIROHA_AN7581=y`、`I2C_MT7621=y`、`NVMEM_LAYOUTS=y`、`MTD_UBI_NVMEM=y`、`CRYPTO_AES/ECB/SKCIPHER=y`、`DEBUG_FS=y`、`LEDS_TRIGGER_NETDEV=y`、`MODULES=y`、`MODVERSIONS` 关闭 |

### 4.4 源基推荐（带哈希证据）

1. **kmod 源基**：`openwrt-pon-drivers @ 47ad31349807099cf84c8ca9fb1a3f10120ef9ee`。它与本地 ponwrt 构建树的 feed HEAD 和 `build_dir` 源码逐字节一致，且已在该构建树中成功编译到 6.18.60。
2. **用户态源基**：`openwrt-pon-userspace @ a903fcc80f4b89f9b9e59a02d3ba1fc5550819a5`。同上，feed HEAD 与 `build_dir` 源码一致。
3. **内核侧**：不采用 ponwrt submodule 的补丁文件再打一遍；直接沿用我们 `K149` 现有树（补丁 922/925/608 已等价并入，头文件哈希逐字节一致）。这样避免重复打补丁和与 fastpath 补丁冲突。
4. **DTS**：沿用 `K149/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts`；它与 ponwrt 板级 DTS 同源，但已做 fastpath 绑定改造（`rb,eth-en7581-fp`、`rb,switch-mt7531ae`）。
5. **不建议**把 ponwrt submodule 当作源码基：它不含这两仓库代码，且其内核树是上游 6.18.60 加补丁，而我们的树已含同内容并多了 fastpath 改造。
6. **参考物**：`/home/free/xg-040g-md/src/ponwrt` 的构建产物可作对照（`airoha-xpon.ko` 等），但该树有本地未提交改动，不作为权威源。

---

## 5. 与自有数据面框架的交互

### 5.1 数据路径拓扑（源码事实）

- PON MAC 是独立平台设备：`ethernet@1fb64000`，窗口 `gpon=0x1fb64000`、`xgpon=0x1fb65000`、`epon=0x1fb66000`、`pon-phy=0x1faf0000`；IRQ 42（mac）、43（phy）（`K149/.../en7581-xg-040g-md-fp.dts:632-660`；`DRV/.../main.c:621-700`）。
- PON 数据面走 **GDM2 + QDMA**，不是 MT7531 交换机的 GDM 端口：`GDM2` 是 `airoha_eth` 的一个 MAC 实例，带 `airoha,pon-data-path`；PON 数据帧经 QDMA ring 收发（`PW/.../922-*.patch`；`K149/drivers/net/ethernet/airoha/airoha_eth.c:884-1240,2880-3110,4128-4379,4652-4665`）。
- MT7531 交换机的 CPU 口仍是 GDM1（`eth0`），LAN 口是 switch port 2/3/4；PON 与交换机是两条并行的数据通道，PON 不经过 `switch.ko`（`K149/.../en7581-xg-040g-md-fp.dts:1398-1425`；`MERGE_DESIGN.md` §3）。
- QDMA 描述符携带 PON 选择元数据：GEM Port-ID、T-CONT/LLID、P-bit，以及 OAM/OMCI 控制标志（`PW/.../922-*.patch` 的 `QDMA_ETH_TXMSG_*` 与 `QDMA_ETH_RXMSG_*` 宏）。
- 控制帧（OMCI/OAM）由 QDMA 按 OAM 标志或活动 OMCC ID 分流到 `omci0`/`oam0` netdev（`airoha_eth.c:884-1020`）；数据帧走 `pon` netdev 的正常 `napi_gro_receive` 路径（`airoha_eth.c:1114-1136`）。

### 5.2 当前真机框架的实际状态（关键）

- 我们的 DTS 把 `ethernet@1fb50000` 的 compatible 改为 **只有** `"rb,eth-en7581-fp"`（`K149/.../en7581-xg-040g-md-fp.dts:1333-1338`），文件头注释明确“让 in-tree `airoha_eth` 永不绑定”（同文件 17-19 行）。
- `en7581_fp.ko` 接管 FE/QDMA/GDM1/GDM4/交换机；其 WP8-lite 只创建一个 **占位 `eth5`**（GDM2），没有 QDMA1、没有 GDM2 MAC/转发编程、没有 PON PCS，`ndo_start_xmit` 直接丢包（`/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_c5/en7581_dp.c:847-1053`）。
- `eth5` 占位的 `netdev_ops` 是 `en7581_dp_pon_netdev_ops`，私有结构是 `en7581_gdm_priv`，不是 `airoha_gdm_dev`；`dev->dev.of_node` 指向 GDM2 节点（`en7581_dp.c:1004-1039`）。
- `airoha-xpon.ko` 的 probe：
  1. `of_find_net_device_by_node(data-path)` 能找到 `eth5`；
  2. 但 `airoha_eth_pon_configure(eth5, 0, 0, false)` 在 `airoha_eth` 内检查 `netdev->netdev_ops != &airoha_netdev_ops` → `-EINVAL`，probe 报 `data-path does not reference a valid PON GDM2` 并失败（`DRV/.../main.c:544-578`；`K149/.../airoha_eth.c:4215-4268`）；
  3. 即使跳过 2，`airoha_eth_pon_register_controller(eth5, ...)` 也要求 `netdev_priv(eth5)` 是 `airoha_gdm_dev` 且带 `AIROHA_DEV_F_PON`（`K149/.../airoha_eth.c:4324-4354`），占位 netdev 不满足。
- 因此：**在当前真机启动配置下，xpon 无法 probe，进而不会创建 omci0/oam0，也不会提供 genl/sysfs 状态。** 这是本波发现的最高优先级集成事实，设计波次必须先裁定归属。

### 5.3 两条可选集成路线（设计波次决策，不在本波实施）

**路线 A：在 `en7581_fp` 内实现 WP8 完整 PON 数据面（推荐优先评估）**
- 在 `en7581_dp.c` 的 GDM2 路径上补齐 QDMA1/GDM2 初始化、TX/RX 描述符标签、控制帧分流、统计。
- 由 `en7581_fp` 导出一套 PON provider API（可仿照 `airoha_eth_pon_*` 的语义，但符号名独立，避免与内建 `airoha_eth` 冲突），或在 `en7581_fp` 内直接实现 `airoha_pon_link_ops` 的宿主。
- 修改 `airoha-xpon` 的 probe/数据面调用，改为通过该 provider 注册/获取，而不是硬编码 `airoha_eth_*` 与 `airoha_netdev_ops` 指针校验。
- 优点：保留 `switch.ko`/`packet_hook.ko`/`en7581_fp.ko` 的既有数据面与 RouterOS 兼容性；PON netdev 仍是 `eth5`，portinfo/官方 RouterOS 的 `PON@pon1` 命名契约不变。
- 代价：`en7581_fp` 需要新增 PON 数据面代码；`airoha-xpon` 需要一层适配（非冻结模块，可改）。

**路线 B：让 `airoha_eth` 重新绑定 `ethernet@1fb50000`，由它提供 PON 数据面**
- 需要放弃/重构 `en7581_fp` 对 FE/QDMA 的独占，和现有 `switch.ko`/`packet_hook.ko` 的 fastpath 架构冲突很大；除非把 fastpath 整体迁到 `airoha_eth`，否则不推荐。

**路线 C：仅控制面/状态面先行（阶段性验收）**
- 在 `en7581_fp` 内加一个最小 PON provider 桩，使 `airoha-xpon` probe 成功并控制 PON MAC/PCS/光前端，从而 `ponctl status`/参数配置可用；数据帧仍由占位丢包，OMCI/OAM 控制帧也因无 QDMA 通路而无法与 OLT 交互。
- 可满足“参数配置 + 状态显示”的字面验收，但不满足“PON 物理接口 up + 业务”的完整目标；仅建议作为中间里程碑，且需明确声明数据面未通。

### 5.4 netdev 命名与用户态配置的硬编码差异

| 项 | PONWRT 原版 | 我们的树 | 影响 |
|---|---|---|---|
| 数据 netdev 名 | `pon%d`（`922` 补丁） | `eth5`（`airoha_eth.c:4659-4663`；`en7581_fp` WP8-lite 也是 `eth5`） | `/etc/config/pon` 的 `device` 必须改为 `eth5`；`ponctl --device eth5` |
| sysfs 发现 | 按 `xpon/serial_number` 存在性发现，名称无关 | 同 | 无影响 |
| LED trigger | `<netdev>-registration/-los/-online`（`leds.c:78-87`） | DTS 默认 trigger 写死 `pon0-registration`/`pon0-los`/`pon0-online`（`K149/.../en7581-xg-040g-md-fp.dts:479,487,494`） | **当前不匹配，LED 不会亮**；需把 DTS 改为 `eth5-*`，或让驱动 trigger 名与 DTS 解耦 |
| debugfs | `airoha-xpon-<netdev>` | `airoha-xpon-eth5` | 文档/脚本需用 `eth5` |
| 官方 RouterOS 命名 | `pon1`（portinfo + eth5 + GDM2 `default-name`/`ros-name`） | 同（`DTS:1409-1420`） | 保持 `eth5` 是 RouterOS 兼容契约；不要在 WP8 中改名为 `pon0` |

### 5.5 与 `packet_hook`/`switch`/`en7581_fp` 的关系

- PON 数据帧一旦有真实 netdev（`eth5`），会进入标准 `netif_receive_skb`/`ndo_start_xmit` 路径；`packet_hook.ko` 是 netdev 级 hook，理论上可覆盖 `eth5`，但**是否把 `eth5` 纳入 handler/优先级表需要设计波次验证**（待证；本波未读 packet_hook 的 netdev 白名单逻辑到行级）。
- PON 控制帧走 `omci0`/`oam0`，由 AF_PACKET 直接消费；不应进入 fastpath 的数据 handler。
- `switch.ko` 只负责 MT7531 LAN 口；PON 不经交换机，二者通过内核路由/桥接在 IP/桥层汇合。
- `en7581_fp` 的 PPE 流表补丁（925）已在我们树内；若 PON 数据面由 `en7581_fp` 实现，需把 PON GEM/T-CONT 元数据写入 FOE，否则硬件卸载路径会把上行帧送到 GDM2 但没有有效 bearer（`PW/.../925-*.patch` 的动机）。这与 `packet_hook` 的 fastpath 行为需要联合验证。

---

## 6. 6.18.60 漂移风险清单

### 6.1 已验证：模块所需内核 API 在 K149 全部存在

逐项 grep 验证（`K149/include`、`K149/net`、`K149/drivers/net/pcs`）：`fwnode_pcs_get`、`netif_tx_wake_all_queues`、`netif_tx_disable`、`devm_nvmem_cell_get`、`nvmem_cell_read`、`of_find_net_device_by_node`、`genl_small_ops`、`genl_register_family`、`crypto_alloc_sync_skcipher`、`crypto_sync_skcipher`、`skb_mark_for_recycle`、`pskb_trim`、`hex2bin`、`sysfs_emit_at`、`led_trigger_register_simple`、`of_property_read_string`、`next_arg`、`devm_platform_ioremap_resource_byname`、`platform_get_irq_byname`、`devm_request_threaded_irq`、`linux/unaligned.h`、`NLA_POLICY_RANGE`、`nla_put_u64_64bit`、`netif_receive_skb`、`skb_header_pointer`、`devm_i2c_new_dummy_device`、`i2c_transfer`、`i2c_master_send`、`request_firmware`、`devm_gpiod_get_optional`。全部 PRESENT。

### 6.2 真实风险（按优先级）

| ID | 风险 | 影响 | 处置 |
|---|---|---|---|
| D1 | **GDM2 归属冲突**：`airoha_eth` 未绑定，`en7581_fp` 的 `eth5` 占位不满足 `airoha_eth_pon_*` 的前置校验 | xpon probe 失败；无 genl/sysfs/控制 netdev | 设计波次按 §5.3 选路线 |
| D2 | netdev 名 `eth5` vs 用户态默认 `pon0`，DTS LED trigger 写死 `pon0-*` | 配置找不到设备；LED 不亮 | 配置改 `eth5`；DTS/LED 代码统一 |
| D3 | 控制面数据通路：`omci0/oam0` 的 TX 依赖 `airoha_eth_pon_xmit_control` 与真实 QDMA | 无 QDMA 时 OMCI/OAM 不能与 OLT 通信，注册后业务不通 | 与 D1 同批实现 PON QDMA 通路 |
| D4 | reset/clock 归属：`en7581_fp` 从 eth 节点取得并 assert/deassert 包含 `EN7581_XFP_MAC_RST` 的 reset 组；`pon_pcs` 另有 `EN7581_XPON_MAC_RST/XPON_PHY_RST` | 可能把 PON MAC/PCS 复位掉或时序冲突 | 上板前核对 reset ID 语义与释放顺序（Q6） |
| D5 | `CONFIG_MODVERSIONS` 关闭、`CONFIG_MODULE_SIG` 关闭 | 模块必须与生产内核精确同配置构建；换内核需重编 | 固定用 build149 的 `.config`/`Module.symvers` 构建 |
| D6 | PCS/eth 头文件是 ponwrt 补丁新增，不是 mainline 6.18 | 换上游 6.18.60 原树会缺头/缺符号 | 只用我们的 K149 树；若升级内核需同步 922/925/608 |
| D7 | Rust 依赖需 crates.io（aes/cmac） | 离线构建可能失败 | vendor 或复用现有 cargo 缓存 |
| D8 | 用户态产物是动态 musl PIE | RouterOS 根若缺 `/lib/ld-musl-aarch64.so.1`/`libgcc_s.so.1` 则无法运行 | 静态 musl 构建或补齐运行库 |
| D9 | 固件/校准依赖板级数据（`bosa` 卷、RI offset 0x1a） | 校准缺失时 EN7572 用擦除表，光指标可能不达标；SN 缺失则无法注册 | 上板读取确认（Q3/Q4） |

### 6.3 结论

针对 **6.18.60**，未发现源码级 API 漂移；历史构建日志已在同版内核上成功编译全部四个模块。剩余风险均为“我们的树与 PONWRT 的集成差异”，不是内核版本漂移。

---

## 7. OPEN QUESTIONS（设计波次/硬件待证）

| ID | 问题 | 为何重要 | 建议验证方式 |
|---|---|---|---|
| Q1 | 目标 OLT 的 PON 模式是 XG-PON 还是 XGS-PON？ | README 标注 XGS-PON `❓untested`；模式选错无法注册 | 现场确认 OLT 类型；`ponctl mode set` 实测 |
| Q2 | XG-040G-MD 实际 BOSA 是 EN7572 还是 GN28L95/UX3363？ | DTS 写 EN7572@0x50；若实际是 paged-bosa，驱动/I2C 地址/校准格式全不同 | 上板 i2c 探测 0x50/0x51；读 chip ID |
| Q3 | `bosa` 校准卷是否存在且为有效 512 字节 BOB？ | 无效时 EN7572 用擦除表，TX/RX 光指标可能不达标 | 读 UBI 卷/MTD 分区并校验 |
| Q4 | RI offset 0x1a 的 PON SN 是否为 `VEND`+8hex？ | SN 错误则 OLT 拒绝注册 | 读 `ri` 卷 |
| Q5 | GPIO38 TX_DISABLE 的极性/归属是否与 `en7581_fp`/pinctrl 冲突？ | 可能误关光或无法开光 | 上板量测 + pinctrl 状态 |
| Q6 | `EN7581_XFP_MAC_RST` 与 `EN7581_XPON_MAC_RST` 的关系；谁负责释放？ | 复位冲突会导致 PON MAC 不工作 | 查 SoC RM/上板读复位状态 |
| Q7 | PON 数据面（QDMA1/GDM2/控制帧）由谁实现：`en7581_fp` WP8 还是 `airoha_eth`？ | 决定整个集成架构与工作量 | 设计评审；建议 `en7581_fp` WP8 + xpon 适配层 |
| Q8 | PON netdev 最终名：保持 `eth5` 还是改 `pon0`？ | 影响 RouterOS portinfo 契约、用户态配置、LED、debugfs | 设计决策；建议保持 `eth5` |
| Q9 | 生产根如何运行用户态：musl 动态还是静态？如何替代 procd/UCI？ | 决定打包与启动方式 | 构建静态 musl；写轻量启动脚本 |
| Q10 | 目标 OLT 是否需要 PLOAM Password / 特定 OMCC 版本 / 增强安全？ | 现有配置面没有 PLOAM Password 字段 | 现场抓包/OLT 配置确认 |
| Q11 | OMCI MIB 覆盖是否满足目标 OLT 的业务下发（VEIP/PPTP、VLAN、组播、PM）？ | 影响数据业务与状态完整性 | 联调抓 OMCI 事务 |
| Q12 | 验收“状态显示”是否要求 SLA/DBA/T-CONT 授权细节？ | 当前状态面不暴露 DBA；需澄清验收边界 | 与用户确认 |
| Q13 | GPON/EPON 1G 是否在范围内？ | README 标 GPON ❌、EPON 1G ❌，但 `mode.c` 把 `epon-1g` 的 `mac_supported` 置真（源码与文档矛盾） | 设计波次裁定；默认只做 XG-PON/10G-EPON |
| Q14 | `packet_hook` 是否把 `eth5` 纳入 fastpath handler/优先级表？ | 决定 PON 数据帧能否走硬件/软件 fastpath | 读 packet_hook netdev 注册逻辑并 QEMU 验证 |
| Q15 | PPE 卸载（补丁 925）是否要覆盖 PON 流？ | 影响吞吐与“官方数据面”一致性 | 与 fastpath 联调 |
| Q16 | `A60993.elf.*` 的再分发/许可与来源？ | 固件随 GPL 仓库分发，需确认可用于产品 | 查固件来源与许可；必要时从板级分区提取 |

---

## 8. 验收对照与判定

### 8.1 用户验收目标的映射

| 验收项 | 对应实现 | 前置条件 | 状态 |
|---|---|---|---|
| “ponwrt 用户态参数配置可用” | `/etc/config/pon` + `ponctl mode set`/`identity set` + 守护进程读取配置 | xpon probe 成功；sysfs `xpon/` 存在；genl `xpon` family 注册；`/etc/config/pon` 的 `device` 指向实际 netdev（`eth5`） | 源码路径完整；受 D1 阻塞 |
| “PON 状态信息显示可用” | `ponctl status [--json]` + `pondctl status/datapath/events` + LuCI 状态页 | 同上；OMCI/OAM 守护进程能绑定 `omci0`/`oam0` | 源码路径完整；受 D1 阻塞 |
| “PON 物理接口 up” | xpon 驱动控制 PON MAC/PCS/光前端，状态机到 O5/registered；carrier on | 光路/OLT/校准/SN 正常；数据面可选（状态不依赖数据帧） | 待上板 |
| “业务数据面”（隐含） | GDM2/QDMA + GEM/T-CONT 映射 + OMCI/OAM 控制帧 | WP8 数据面 + provider 适配 | 需设计波次实现 |

### 8.2 明确判定

**REPOS-MAPPED**。

- 两仓库已克隆并记录 commit；所有关键文件已读并给出 file:line 级事实；ABI 数字、参数面、状态面、固件哈希、内核 API 与源基推荐均已完成。
- 未发现需要 REA 反编译的二进制行为（两仓库均为源码；固件 blob 的行为仅作为加载对象，不依赖其内部逻辑）。
- 无阻塞信息缺口。唯一硬集成依赖是 D1（PON provider 归属），它属于设计波次的产品/架构决策，本波已把它定位到具体函数与失败点（`main.c:570`、`airoha_eth.c:4215-4268,4324-4354`、`en7581_dp.c:970-1048`）。
- 所有无法从源码或现有本地证据确定的事项均列入 §7 并标注待证。

---

## 附录 A：关键文件 sha256（节选；完整清单见 `SHA256SUMS.pon_inventory`）

| 文件 | sha256 |
|---|---|
| `DRV/airoha-xpon/src/airoha-xpon-netlink.h` | `eadcbcfef36c57ff802fa7ee087ab653bf36de3dc1a2f99cea20edce3c6455a1` |
| `DRV/airoha-xpon/src/airoha-xpon-netlink.c` | `5dbda817f694c37e9835589aafa2d46979b2e60aacc1e59b7add2f9bec3dcc40` |
| `DRV/airoha-xpon/src/airoha-xpon-private.h` | `450ba91025cc5f1e72f13d5cba222584859a18124a5c4f76c35bc5132f927861` |
| `DRV/airoha-xpon/src/airoha-xpon-main.c` | `f6ccc4b9937235eb74cf6d8962162efcbb1bb493b4b9f64c9315d638bfe1595e` |
| `DRV/airoha-xpon/src/airoha-xpon-control.c` | `54b8d8dbc7081000f2a82533da4ec23ccea1c8cb57919701a1c1c12132691c76` |
| `DRV/airoha-xpon/src/airoha-xpon-diagnostics.c` | `f03a1ad3812a8433ba5ad6b11392361fff838f4ce0786dcdb64c5eeb4f306f17` |
| `DRV/airoha-xpon/src/airoha-xpon-omci.c` | `0097fc44ad367eb86af11013a70a7b7e0944ff659ae2b99e0bee8edba51a09c7` |
| `DRV/airoha-xpon/src/airoha-xpon-oam.c` | `672d1378ee57d74f9e444dcec4c970e88fb5361f4d967ce0b1ad88037b5194d7` |
| `DRV/airoha-xpon/src/airoha-xpon-leds.c` | `6e1d380da390dc5a56ee4f1119afbba86558c0b8ab73478102a8fe5fed5b9542` |
| `DRV/airoha-pon-frontends/src/airoha-pon-frontend.h` | `17e97534af097ee1526ab5939e8296bc584dea639aa10c8832844f40463f12a2` |
| `DRV/airoha-pon-frontends/src/airoha-pon-frontend-core.c` | `34ed2c2ef45f3c580899a5faa55d50c89353b505df9a130cacc0e75eedb84b74` |
| `DRV/airoha-pon-frontends/src/airoha-en7572.c` | `8e1bbd6884889c158b32d05c61dec25c69815597ff9a9b843371374dc602e30a` |
| `DRV/airoha-pon-frontends/src/airoha-paged-bosa-main.c` | `ca3a401f8d69f281cff86b7107ffcbb9be97046c84169a7a8e940665968653fc` |
| `DRV/airoha-pon-frontends/firmware/A60993.elf.pm` | `7a8926b4637f8b7220cf69f11c87f9d9f149cad756dafec9b0fa409cfb342d89` |
| `DRV/airoha-pon-frontends/firmware/A60993.elf.dm` | `47fbdedacca6a861d02375dbec7d8cbd247e65d5260217b9ac286d9d5421713a` |
| `USR/airoha-ponctl/src/src/main.rs` | `86b65c37dee47f6414b5a4294e56818017e3dd1cbecd9c449d7ec64b139c77d7` |
| `USR/airoha-ponctl/src/src/netlink.rs` | `c08d477465a781897ea93d5d65b83e687889010935c7c5a147f2d09266f39cda` |
| `USR/airoha-ponctl/src/src/status.rs` | `f4c9c64cb8183ecd5706631df5d169c6ae75a8b16b0a5872d48692e49bddd882` |
| `USR/airoha-pon-daemons/src/src/agent.rs` | `b801a656be0ff2947c07d7668bd7423380cc6ac62ac502625961d3c1199bb537` |
| `USR/airoha-pon-daemons/src/src/config.rs` | `977c26fb6366730622eb0447a885f5610dbcd45a790b398ed848ce90b4ad0cba` |
| `USR/airoha-pon-daemons/src/src/transport.rs` | `da75a1389fc41506970364d1daa2971614ed87711c4038b6a51b9a4219dda56a` |
| `USR/airoha-pon-daemons/src/src/omci/mod.rs` | `ee95296858377f0407d6d14120270b05ca2a86d4025d3786ce20b8205b78c046` |
| `USR/airoha-pon-daemons/src/src/omci/backend.rs` | `4e2e6c92902006a851d98acb43f8e73e73ceb0325982065e0780aab6f26f2d9e` |
| `USR/airoha-pon-daemons/src/src/omci/control.rs` | `16ede0f9d8aa2d7090c9032e2a10db1d8c7ba482a0f088a32d302e0f68f3fae0` |
| `USR/airoha-pon-daemons/src/src/omci/config.rs` | `76e5ba745db25748ba1e5de5943fde8a8c2894e0f5bcc7ec88c81e17d8bde1b1` |
| `USR/airoha-pon-daemons/src/src/omci/schema.rs` | `c70fc47db65a54a6f4cc33398dc6f722de30f786380a2094c576ff60b46ebe3a` |
| `USR/airoha-pon-daemons/src/src/oam/config.rs` | `9da6c9b16be6021a641dfb3e3a376264c8aea5871dc522ade8ba570d8d56ed90` |
| `USR/airoha-pon-daemons/src/src/oam/control.rs` | `6d10a6ec21ddb734f0a3ac543d3bcc7c2c849bbf7d8fb226ff9b393861ae95f5` |
| `USR/airoha-pon-daemons/src/src/oam/mod.rs` | `9e5a818e311537458f52e1a8be7c6e409a5979e55799cdd7e4d267301ca00a27` |
| `USR/airoha-ponctl/files/pon.config` | `eacde1497f48d347c5a4bafe0747676408e935b9c970335114f9b33e0842d818` |
| `USR/airoha-ponctl/files/pon.init` | `137708c9a0c44c61cfd0aa1d4f1297a9971b0b0f06a938535bd2547255acecd8` |
| `USR/airoha-pon-daemons/files/airoha-pond.init` | `a4b3676b8f66ba46e563dbe637f24c7b6231829d409736702a3b753c011c0989` |
| `K149/include/linux/airoha-eth.h` | `eea74c19669ce97df361de2edec3defab92de138e9e74c7d5a95b386b377fc4f` |
| `K149/include/linux/pcs/pcs-airoha.h` | `10195a7891a22c9f3df714331d19bc236021127f3cb0fea62aa753deec7fb260` |
| `K149/arch/arm64/boot/dts/airoha/en7581-xg-040g-md-fp.dts` | 见 `SHA256SUMS.pon_inventory` |
| `K149/../build149/arch/arm64/boot/Image.gz` | `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` |

## 附录 B：建议的设计波次输入优先级

1. **先裁定 Q7/D1**：PON provider 归属与 WP8 数据面范围。没有它，xpon 无法 probe，任何用户态验收都无法开始。
2. **再统一 Q8/D2**：`eth5` 命名、`/etc/config/pon`、LED trigger、debugfs 文档。
3. **随后是 Q2/Q3/Q4/Q5/Q6**：上板前把光前端型号、校准、SN、GPIO、复位这些硬件前提确认掉。
4. **最后是 Q1/Q10/Q11/Q12**：按目标 OLT 与验收边界收敛协议参数与状态展示范围。
5. Q14/Q15（fastpath/PPE 与 PON 的联合）放在数据面打通后做性能与一致性验证。
