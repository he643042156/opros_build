# Wave 7-N：官方 extra-nic NPK（7.26beta8 arm64）解析 —— NIC 如何进入 RouterOS 统一管理

- 日期：2026-12-07
- 范围：只读静态分析；未上板、未运行 QEMU、未做 git 操作、未加载任何官方 .ko。
- 协调者指令：深度分析仅限 **r8125.ko**；其余 25 个驱动仅做文件级清单（名称/哈希/vermagic），不做逐驱动 REA。本报告已按此收窄，并在 §2/§3 注明。
- 判定：**NIC-PATTERN-MAPPED**（机制已用 REA 证据闭环；遗留 待证 项见 §7.2，均不阻塞结论）。

---

## 0. 结论速览（先给答案）

1. **这个 NPK 是纯驱动/固件“system”包**：只有 26 个 `.ko` + 9 个 firmware + 1 个 `modules.dep.extra-nic`，**没有任何用户态程序、console `.mem`、bundle、安装脚本或菜单数据**（§2）。
2. **r8125 在内核侧就是一个标准 PCI 以太网驱动**：`alloc_etherdev_mqs()` → 标准 `netdev_ops`/`ethtool_ops` → `register_netdev()`；驱动**不设置 `dev->name`**，内核名就是 `eth%d`。唯二的 RouterOS 私有依赖是 `is_ampere_routerboard()`（内建符号）与 `copy_rb_mac_address()`（`flash.ko` 导出），用途只是 **MAC 地址来源**，不是注册/命名/管理 ABI（§3）。
3. **统一管理完全由基座 `/nova/bin/net` 的通用 netdev adoption 完成**：
   - 发现：对每个 netdev 发 `SIOCETHTOOL(0x8946)` + `ETHTOOL_GDRVINFO(cmd=3)`；成功即认定该 netdev 是受管以太口（`net` 函数 `FUN_00041dd0`、`FUN_0004a314`，§4.1/§4.2）。
   - 命名 `default-name` 的优先级：**板型驱动表 → DT `/sys/class/net/<if>/of_node/ros-name` → 能力位前缀（sfp 等）→ `ether` 计数器（`%s%u`）**；并用 **`driver + " " + bus_info`** 作为硬件身份键，把 `default-name` 存入 “if tables”，后续启动复用（日志 `iftables default-name:`）。
   - 能力/菜单：console 的 `/interface ethernet` 菜单与 `default-name`、auto-negotiation、speed/duplex、flow-control 等属性在**基座 console `.mem` 里已经存在**；驱动通过 ethtool 提供能力值。包内不需要 `.mem`。
4. **端口能力扩展（SFP/PON 等）是 ethtool `GDRVINFO` 的厂商扩展**：官方平台驱动（`alder_eth`、`switch`、`mtk_eth`、`al`、`hk_eth`、`mvpp2` 等）在 `ethtool_drvinfo.reserved2[0]` 写 magic **`0xafaf4554`**，caps 写 `reserved2[4]`，extra 写 `reserved2[8]`；`net` 据此创建 port-info 对象，并在 `nv::hasPackage("pon")` 时创建 `PON@<name>`。**r8125 不写这个 magic**，所以它是“普通 ethernet”，没有 SFP/PON 专有能力。我们的 `portinfo.ko` 就是复刻这一官方厂商 ABI 的 shim（§4.1/§4.3）。
5. **包安装/加载胶水**：NPK 以 “system” 类型覆盖到 `/lib/modules/5.6.3` 与 `/lib/firmware`；`modules.dep.<包名>` 被 `/nova/bin/moduler`（`modprobed`）在 `/lib/modules/<release>` 下发现并解析依赖图，配合 `insmod` 与 `NETLINK_KOBJECT_UEVENT/MODALIAS=` 热插拔路径加载（§4.4）。
6. **官方对扩展 NIC 与内置口用的是同一套 adoption 机制**：差别只在 `default-name` 的来源（内置口有 DT `ros-name`，扩展 NIC 无 DT 则回退 `etherN`）以及是否写厂商 drvinfo magic；**不存在针对 extra-nic 包的专用用户态胶水**（§4.5）。
7. **对 PON 驱动的含义**：我们现有 `en7581_fp` 的 PON netdev 已经按同一模式实现（标准 netdev+ethtool、DT `ros-name=pon1`、`bus_info="gdm2"`、`portinfo.ko` 补 magic）；需要保持的是“管理层=标准 netdev/ethtool、数据面=packet_hook/switch.ko 自成一轴”，两者正交（§6）。

---

## 1. 输入、哈希与解包

### 1.1 权威哈希（原始 NPK 未修改）

| 对象 | 值 |
|---|---|
| Windows 输入 | `C:\Users\hwb\Downloads\extra-nic-7.26beta8-arm64.npk` |
| NPK SHA-256（权威） | `cbee3090560b7c84fb3340d6fc95dd4eef8bb1a25bdcbd236fd7b4ab96ba7d32` |
| 大小 | 3,063,953 B |
| 服务器副本 | `/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/npk/extra-nic-7.26beta8-arm64.npk`（scp 后重算 SHA-256 一致） |
| squashfs 载荷 | `extra-nic.squashfs`，SHA-256 `2b5ac3579dee28b3ca82112ad08343fce3f2f67a5023a27c706fe98d552b84c2`，3,059,857 B |

处理纪律：原始 NPK 只读；先复制到服务器全新空目录 `work/pon_campaign/npk/`，再在独立子目录 `extract_root/` 解包；解包树内**没有**运行任何解释器/构建工具，所有分析工具只把解包路径当参数传入；解包结果 0 symlink / 0 device / 0 fifo（unsquashfs 日志）。

### 1.2 NPK 容器与 squashfs 布局（验证了项目既有事实）

- 文件偏移 `0x1000` 处为 SquashFS 4.0 魔数 `hsqs`，与项目既有 NPK 事实一致（7.26beta7 主包同样如此）。
- `unsquashfs -s`：SquashFS 4.0，xz 压缩，ARM filter，block 512K，73 inodes，36 个文件；解包工具为服务器既有 `unsquashfs 4.6.1`。
- NPK 头字段（与 beta7 主包结构一致）：
  - `0x04`：整包长度（小端）；
  - 包名 `extra-nic`；
  - `0x28` 4 字节版本域：beta8 为 `08 62 1a 07`，beta7 主包为 `07 62 1a 07`；按 LE 解为 `0x071a6207/0x071a6208`，结构即 major=7、minor=26(0x1a)、`0x62='b'`(beta)、build=7/8 —— **本包确为 7.26beta8**；
  - 构建时间戳：extra-nic `0x6b0968e5` = 2026-11-27 11:26:29 UTC（beta7 主包 `0x6afee7ef` = 2026-11-19 12:13:35 UTC）；
  - 架构 `arm64`；类型字符串 `system`；描述 “Provides support for Intel, Chelsio, Mellanox, Broadcom, Realtek and other NICs.”；包 SHA-1 `16f921fce48dbcebb86fddc79b2dd2cc198b4c2a`。
  - `0x38` 处 beta7 主包为 `03`、extra-nic 为 `02`；该字段语义未解码（待证，不影响本任务）。
- 所有 26 个 `.ko` 的 `vermagic` 均为 **`5.6.3 SMP mod_unload aarch64`**，与 beta7 主包模块（如 `packet_hook.ko`、`flash.ko`）完全一致 —— 官方 7.26beta8 仍然运行 5.6.3 内核；这与我们 PONWRT 的 6.18.60 内核不同，**本包 .ko 不可加载，仅研究模式**。

---

## 2. 包清单（文件级）

### 2.1 内核模块（26 个，均 arm64 ELF relocatable、not stripped、vermagic 5.6.3 SMP mod_unload aarch64）

| # | 相对路径（`extract_root/lib/modules/5.6.3/…`） | 大小 | SHA-256 |
|---|---|---|---|
| 1 | `drivers/net/ethernet/chelsio/cxgb4.ko` | 755568 | `a365e91c3327974b80ac122e160ef945f7f728876db7359fa5f649539686526c` |
| 2 | `drivers/net/ethernet/mellanox/mlxfw.ko` | 22872 | `631d92a3b35aa03f152162f9caabe22adbe9228e127ee1e9c3acabc326b0eb68` |
| 3 | `drivers/net/ethernet/realtek/r8125.ko` | 269240 | `807ea0347b5ff4fce26e5a46c5faab9d4768e5fcef04929d673854fa130163fd` |
| 4 | `drivers/net/i40e.ko` | 504360 | `b1e4c49c8226efec13b2a412405429b6cc14c93dc3988816df7bcaa444f037c0` |
| 5 | `drivers/net/iavf.ko` | 199424 | `6e4bd4c3ed3051b7d56900881ca1f97b67d99fa835b6dc3072041fb09e8d7772` |
| 6 | `drivers/net/ice.ko` | 1125808 | `385ae5ffb92011781c743623cccc2b8b4e792e756a3afa92323e82d7ce49fedc` |
| 7 | `drivers/net/igb.ko` | 233400 | `7335cbc3ffd22a9523e39f239a6aae3acfd4cdaaa0a621f12c25f7f30cf171ec` |
| 8 | `drivers/net/igc.ko` | 113240 | `6c48eb1ede7c54c8b3c8c6d5c99d8262d8854ac5c4ede89c3a37a3e02251835c` |
| 9 | `drivers/net/intel_auxiliary.ko` | 9152 | `ee33ec3e401e911564834ef4c2a34c83e5c9170f29ea510dc215dd11d45f6716` |
| 10 | `drivers/net/ixgbe.ko` | 349776 | `1132bfce5f739ec9b2f91cde7d993aefc3ad1f772b14a1d2bbc923462c33cc68` |
| 11 | `drivers/net/ixgbevf.ko` | 66584 | `a809a37b59b6c2b775690a58b0469576c4c227b91c6ea7e38f5e43d2f75d9a8f` |
| 12 | `drivers/net/mlx5_core.ko` | 583272 | `f6e1b34cc9b87cb4fdfbc002fd63391e30ff345ce5b1937696f43b485e4d5991` |
| 13 | `kernel/drivers/net/ethernet/amazon/ena/ena.ko` | 98112 | `ac8bac011b6e82d0af41371739fd9b78bf90350a2bf65b3db701bebf0ca9ccdc` |
| 14 | `kernel/drivers/net/ethernet/aquantia/atlantic/atlantic.ko` | 147792 | `1269d3e9aaadc2802507512c87b62f1581b4cd25ad560885c848728c5f01935a` |
| 15 | `kernel/drivers/net/ethernet/broadcom/b44.ko` | 39128 | `78f41598f8d518df0351021c7608dd2f9aa94b2855a8cf6e6e71c4f7c87ffcd6` |
| 16 | `kernel/drivers/net/ethernet/broadcom/bnx2.ko` | 92424 | `e0f0620a72ce17093f47d8e458ecba973da25e7ac33016ceb55388edfe70ebc9` |
| 17 | `kernel/drivers/net/ethernet/broadcom/bnx2x/bnx2x.ko` | 948312 | `4d3d0e5049b23792c3f37836c601997b412f3402a17c5ae03e05b070f8de5cef` |
| 18 | `kernel/drivers/net/ethernet/broadcom/tg3.ko` | 161896 | `ae1affd0203c67d4bab2b82311811ab602d128a0919b607ff45a913d165f0b29` |
| 19 | `kernel/drivers/net/ethernet/chelsio/cxgb3/cxgb3.ko` | 169064 | `15cd7b4c9cdb752f3bc5d0accefcd7f2dfc52d7cb5fd6b56232fd6b2cd3c382d` |
| 20 | `kernel/drivers/net/ethernet/intel/e1000e/e1000e.ko` | 220864 | `9925a4cd237babedbe1b3ac44ca437c32d3bd84a5d34e2819378e22879bc7fc3` |
| 21 | `kernel/drivers/net/ethernet/intel/igbvf/igbvf.ko` | 48704 | `e75e7a0daaabc2cd2df1b2cf30b8efa8ec5d4a56db1b03cd4181c9c11704a799` |
| 22 | `kernel/drivers/net/ethernet/mellanox/mlx4/mlx4_core.ko` | 333272 | `f8d859f310c7356519d60d77ca4599222314d6e4fed21b75047f86fdaefb483a` |
| 23 | `kernel/drivers/net/ethernet/mellanox/mlx4/mlx4_en.ko` | 152176 | `197a1e1e70b1d438b682467e2ec328b6fa79fd08914ce532398ec2a4f2c6caf8` |
| 24 | `kernel/drivers/net/ethernet/mellanox/mlx5/core/mlx5_core.ko` | 511928 | `ce9bab6124ea103d4e50d595a9eec42d909c8308f6f9ccca31908decdf766c3e` |
| 25 | `kernel/drivers/net/mdio.ko` | 6208 | `b3d09e75dd11fda0c202a0d0aa3c54fcf33f6ab9aee20e0ab3f0ac5d30fb83fe` |
| 26 | `kernel/drivers/ssb/ssb.ko` | 54448 | `d79a603b9b588e376e858743648b5af9958a6f4586be96338450d6f39a2ab37b` |

> 说明：表中仅列 `.ko`；完整 36 文件哈希（含 firmware 与 `modules.dep.extra-nic`）见 §2.2/§2.3。所有 `.ko` 的 vermagic/license/name 由 `modinfo` 读取（文件级元数据）；r8125 另用 REA `inspect-kernel-module` 核对；`file` 显示均 not stripped。按协调者指令，除 r8125 外**未做反编译/行为分析**。

### 2.2 firmware（9 个）

| 路径（`extract_root/lib/firmware/…`） | 大小 | SHA-256 |
|---|---|---|
| `bnx2/bnx2-mips-09-6.2.1b.fw` | 103904 | `88a0da6d4b22bc3011e9e08e35f1746e44a0fff910f33f371477983b3a115b47` |
| `bnx2/bnx2-rv2p-09-6.0.17.fw` | 6104 | `af6d824a6cb017e6b642844b0345f1ae01a6190587bcca6a8f4018f513effb74` |
| `bnx2/bnx2-rv2p-09ax-6.0.17.fw` | 6616 | `755180090f86fdb761de10d28e5fc8e9f4cb7a06e26746881d72b4581dcee6d7` |
| `bnx2x/bnx2x-e1-7.13.15.0.fw` | 170168 | `c9fc401b9f4f53db6eb7909e09bb7fbe71785970166d39d988240de57614740b` |
| `bnx2x/bnx2x-e1h-7.13.15.0.fw` | 178608 | `332af30b2d88d5439cc7488a761f42e64838d3e6ae020b45df2e3c2667752da5` |
| `bnx2x/bnx2x-e2-7.13.15.0.fw` | 323360 | `bdb61b17d3f9ef5b1d6ecd03bdd05bad80151eda4f40c2272c1abcdc384d3181` |
| `cxgb4/t7-config.txt` | 24180 | `5eb74036b0bbcddc4712317c4c0203fe61e3796b2abe6cd572d0d1ef8d639b27` |
| `cxgb4/t7fw.bin` | 1082368 | `4ea6453bddd7ad9d4a5822481a8e634ccc1bb651565860050675920b21411921` |
| `intel/ice/ddp/ice.pkg` | 733736 | `a25a027ef8bf15cb8262eeda5d49b3124225902a224ae9fa22f7cc00b237944a` |

### 2.3 `modules.dep.extra-nic`（162 B，SHA-256 `a6fd6cf414f25909f6936a80752092e8c04ff686384c9639b15674ad56801dcb`）

```
ice:	intel_auxiliary
mlx4_en:	mlx4_core
r8125:	flash
cxgb4:	packet_hook
iavf:	intel_auxiliary
bnx2x:	mdio zlib_inflate
cxgb3:	mdio
i40e:	intel_auxiliary
b44:	ssb
```

要点（文件级证据，不做 REA）：
- 格式是 RouterOS 自定义的 **`模块名: 依赖…`**，不是标准 depmod 输出（标准输出列全部模块且用路径）；只列“有依赖”的模块。
- **`r8125: flash`**：r8125 依赖主包 `misc/flash.ko`，原因已由 r8125 REA 定位为 `copy_rb_mac_address()`（§3.3）。
- **`cxgb4: packet_hook`**：另一个 NIC 驱动依赖官方 fast-path 框架；按指令未分析其二进制。
- `bnx2x/cxgb3/b44/ice/iavf/i40e/mlx4_en` 的依赖是常规内核模块。

### 2.4 包内不存在的东西（重要）

- 无 `/nova/**`（无 `net`/`moduler`/库）、无 `bndl/**`、无任何 `*.mem` console 数据库、无安装/热插拔脚本、无 `modules.alias`、无签名尾部。
- 与 beta7 主 rootfs 相比：主 rootfs 有 `/nova/bin/{net,moduler,installer,...}`、`/nova/lib/console/1073741824.mem`、`/lib/modules/5.6.3/modules.dep.system`；本包只“补充”驱动与固件。
- 这直接说明：**接口的认领、命名、菜单、能力展示全部由基座系统完成，扩展包不携带任何用户态适配代码。**

### 2.5 打包小瑕疵（beta8 包内观察）

- 存在**两份 `mlx5_core.ko`**：`drivers/net/mlx5_core.ko`（583,272 B，`f6e1b34c…`）与 `kernel/drivers/net/ethernet/mellanox/mlx5/core/mlx5_core.ko`（511,928 B，`ce9bab61…`），大小/哈希不同；同名模块不能同时加载，属于打包冗余/路径不规范，不影响本任务。
- `mlxfw.ko` 放在 `drivers/net/ethernet/mellanox/` 而非 `kernel/.../mlxfw/`，与主 rootfs 目录规范不完全一致（手工拷贝痕迹）。

---

## 3. r8125.ko 深度 REA（本波唯一深析驱动）

REA 环境：`JAVA_HOME=tools/jdk25`、`GHIDRA_INSTALL_DIR=tools/ghidra_tmp/ghidra_12.2_PUBLIC`、REA 6.10.1 + Ghidra 12.2；命令 `rea decompile-all <r8125.ko> --output …/rea_corpus/r8125 --provider ghidra`。语料路径：
`/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/npk/rea_corpus/r8125/`（374 个函数 .c + `decompile-index.json`，target SHA-256 `807ea034…`）。
注意：`.ko` 是 relocatable，Ghidra 各 section 有独立装载基址，**下文地址均为 REA/Ghidra 地址**；与 ELF 符号 st_value 的换算在个别处用 nm 交叉核对并标注。

### 3.1 构建与身份

- modinfo：`version=9.016.01`、`license=GPL`、`vermagic=5.6.3 SMP mod_unload aarch64`；PCI alias：
  `pci:v000010ECd00003000…`、`…8162…`、`…8125…`（Realtek RTL8125 2.5G）。
- 来源判断：上游 Realtek r8125 9.016.01 + MikroTik 少量平台补丁（见 §3.3）；不是 MikroTik 自研 MAC 驱动。

### 3.2 模块初始化与 probe（标准 PCI 模型）

- `init_module` @ Ghidra `0x124c58`（`rea_corpus/r8125/functions/0x124c58.c`）：
  ```c
  DAT_00122e18 = proc_mkdir("r8125", _proc_mkdir);
  __pci_register_driver(&DAT_00122c38, &__this_module, "r8125");
  ```
  仅注册 PCI driver + `/proc/r8125` 调试目录，没有 netlink/chardev/notifier/框架注册。
- `rtl8125_init_one` @ Ghidra `0x10f358`（`functions/0x10f358.c`，1090 行）关键流程：
  1. `alloc_etherdev_mqs(0x4d100, 0x10)`（第 67 行）——标准以太网 netdev，16 队列；
  2. 设置 netdev 私有区、`pci_enable_device`、MMIO remap、DMA mask、MSI/MSI-X、队列、工作队列；
  3. 读取 EEPROM/寄存器 MAC（见 §3.3）；
  4. `register_netdev(lVar18)`（第 1047 行）；
  5. 成功后 `netif_carrier_off()`、`sysfs_create_group(..., "rtl_adv")`、打印驱动 banner；
  6. **全程没有写 `dev->name`**（对全部 374 个函数语料检索 `dev->name` 0 命中；init/remove 中亦无 `strscpy(name…)`），因此内核接口名就是内核分配的 `eth%d`。
- `rtl8125_remove_one` @ `0x10e1d0`：`unregister_netdev()` + 标准释放流程；无 RouterOS 反注册。
- 结论：**PCI probe → 标准 netdev → register_netdev**，与 upstream 驱动一致。

### 3.3 RouterOS 私有 glue 只有“MAC 地址来源”

`rtl8125_init_one` 的 MAC 读取段（`0x10f358.c` 第 991-1015 行）：

```c
iVar12 = is_ampere_routerboard();
if (iVar12 != 0) {
  copy_rb_mac_address(&local_6, 0);
}
...
if (invalid) { 从寄存器备份取 MAC }
if (invalid) { get_random_bytes(); 本地管理位置 1 }
```

- `is_ampere_routerboard`：在 beta7 rootfs 的 268 个 `.ko` 中**没有任何模块导出该符号**（nm 全树扫描，交叉核对），说明它是 **RouterOS 内核内建符号**（Ampere 平台/CCR 板判断）。语义为“当前板是 Ampere RouterBOARD”，用于决定是否用 RouterBOARD 基 MAC。
- `copy_rb_mac_address`：**由主包 `misc/flash.ko` 导出**（`nm -g` 交叉核对：`flash.ko:0x81c T copy_rb_mac_address`；`flash-uefi.ko` 亦有）。REA 反编译 `flash.ko`（`rea_corpus/flash_beta7/functions/0x100cd4.c`，函数 `copy_rb_mac_address` @ Ghidra `0x100cd4`）确认其实现是**把 `flash.ko` 内的 RouterBOARD 基 MAC 全局量 6 字节拷给调用者**：
  ```c
  void copy_rb_mac_address(undefined4 *param_1) {
    uVar1 = *(undefined2 *)(DAT_001073b8 + 1);
    *param_1 = *DAT_001073b8;
    *(undefined2 *)(param_1 + 1) = uVar1;
    FUN_00100930();
  }
  ```
- 因此 `r8125 -> flash` 的模块依赖就是这一处 MAC 来源；**与接口注册、命名、菜单、能力上报无关**。
- 交叉核对：`nm -u r8125.ko` 共 131 个未定义符号，其中非上游 RouterOS 私有符号**只有** `copy_rb_mac_address` 与 `is_ampere_routerboard` 两个（其余为 5.6.3 内核常规 API，另见 `sized_strscpy` 等 MikroTik 内核 backport）。**没有** `packet_hook`、`portinfo`、notifier、netlink、naming hook 调用。

### 3.4 netdev_ops / ethtool_ops（标准表，REA read-bytes 逐项解码）

`init_one` 在 netdev 偏移 `+0x1f0/+0x1f8` 分别写入 `&DAT_00119150`、`&DAT_00119380`（`0x10f358.c` 第 899-900 行）。用 REA `read-bytes` 读取 Ghidra 地址 `0x119150`（480 B）与 `0x119380`（480 B）（`rea_logs/r8125_read_119150.json`、`r8125_read_119380.json`），按指针逐项映射到符号：

**netdev_ops @ `0x119150`（节选）**

| 偏移 | 函数 |
|---|---|
| +0x10 | `rtl8125_open` |
| +0x18 | `rtl8125_close` |
| +0x20 | `rtl8125_start_xmit` |
| +0x50 | `rtl8125_set_rx_mode` |
| +0x58 | `rtl8125_set_mac_address` |
| +0x68 | `rtl8125_do_ioctl` |
| +0x78 | `rtl8125_change_mtu` |
| +0x90 | `rtl8125_tx_timeout` |
| +0xb0 | `rtl8125_get_stats` |
| +0x150/+0x158 | `rtl8125_fix_features` / `rtl8125_set_features` |

**ethtool_ops @ `0x119380`（节选）**

| 偏移 | 函数 |
|---|---|
| +0x08 | `rtl8125_get_drvinfo` |
| +0x48 | `_kc_ethtool_op_get_link` |
| +0x50/+0x58 | `rtl_get_eeprom_len` / `rtl_get_eeprom` |
| +0x88/+0x90 | `rtl8125_get_pauseparam` / `rtl8125_set_pauseparam` |
| +0xa0 | `rtl8125_get_strings` |
| +0xb0/+0xd8 | `rtl8125_get_ethtool_stats` / `rtl8125_get_sset_count` |
| +0x130 | `rtl8125_get_channels` |
| +0x170/+0x178 | `rtl_ethtool_get_eee` / `rtl_ethtool_set_eee` |
| +0x1a0/+0x1a8 | `rtl8125_get_settings` / `rtl8125_set_settings` |

这些都是标准以太网/ethtool 回调，`net` 正是通过它们获取驱动名、链路、速率、双工、EEE、统计等能力。

### 3.5 `get_drvinfo`：不写厂商 magic（关键否定证据）

`rtl8125_get_drvinfo` @ Ghidra `0x102a70`（`functions/0x102a70.c`）：
```c
sized_strscpy(param_2 + 4,  "r8125",   0x20);   // driver
sized_strscpy(param_2 + 0x24,"9.016.01",0x20);  // version
sized_strscpy(param_2 + 100, bus_info,  0x20);  // bus_info（pci_name）
*(u32 *)(param_2 + 0xc0) = 0x400;               // regdump_len
*(u32 *)(param_2 + 0xbc) = eedump_len;
// 可选 fw_version @ +0x44
```
- `struct ethtool_drvinfo` 的 `reserved2` 位于 `+0xa4..+0xaf`；该函数对此区间**一次写入都没有**。
- 对比官方平台驱动（REA beta7 语料）：`alder_eth` 0x1040d8、`switch` 0x101420、`mtk_eth` 0x100648、`al` 0x1013c0、`hk_eth` 0x101cd8、`mvpp2` 0x100dd8、`prestera_dx_mac` 0x101aa8 等均在 `+0xa4` 写 `0xafaf4554`（部分写 8 字节即 caps=0）。
- 因此：**r8125 被 `net` 当作“无特殊端口的普通以太网口”**，不会创建 SFP/PON port-info 对象。

### 3.6 私有 ioctl 只是 Realtek 调试工具，不是 RouterOS 管理 ABI

`rtl8125_do_ioctl` @ Ghidra `0x104f60`（`functions/0x104f60.c`）：
- `0x89f1`（`SIOCDEVPRIVATE` 工具号）→ `rtl8125_tool_ioctl`，`capable(CAP_NET_ADMIN)` 校验，属于 Realtek 私有寄存器读写工具；
- `0x8947/0x8948/0x8949` = 标准 `SIOCGMIIPHY/SIOCGMIIREG/SIOCSMIIREG`。
- 没有 RouterOS 专用 ioctl/netlink/chardev。`net` 的管理只走标准 `SIOCETHTOOL`。

### 3.7 小结（r8125 提供的“管理面契约”）

一个受管扩展 NIC 在内核侧需要且只需要：
1. 标准 Ethernet netdev（`ARPHRD_ETHER`，`alloc_etherdev*` + `register_netdev`）；
2. 可用的 `ethtool_ops`，至少 `get_drvinfo`（driver/version/bus_info）与 `get_link`；
3. 稳定的 MAC 地址（本驱动用 EEPROM，特定 Ampere 板用 RouterBOARD flash 基 MAC）；
4. 链路状态/载波事件（`netif_carrier_on/off`）。
**不需要**任何 RouterOS 专用注册调用、命名调用或菜单数据。

---

## 4. RouterOS 统一管理机制（本任务核心）

基座用户态分析语料：`work/pseudocode_user/nova__bin__net/`（REA decompile-all，Ghidra 12.2，target SHA-256 与 `work/rootfs/nova/bin/net` 一致：`fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`）。7.26beta7 与 beta8 的 `net` 未能直接对比（本包不含用户态），见 §5。

### 4.1 (a) 内核侧：`net` 认领 netdev 的入口 ABI

`FUN_00041dd0`（`functions/0x41dd0.c`，范围 `0x41dd0-0x42d8b`，非连续）是接口更新/认领函数：

1. **发 `ETHTOOL_GDRVINFO`**：
   ```c
   memset(buf,0,0xc0); cmd=3;
   FUN_0002b154(ifindex_obj, &cmd);
   ```
   `FUN_0002b154`（`functions/0x2b154.c`）实际调用 `nv::ifreqDataIoctl(ifname, &cmd, 0x8946)` —— `0x8946=SIOCETHTOOL`，`cmd=3=ETHTOOL_GDRVINFO`。
2. **读取厂商扩展字段**（仅当 magic 匹配）：
   ```c
   if (local_48 == -0x5050baac) {        // 0xafaf4554（drvinfo+0xa4）
       iface+0xc4 = local_44;            // caps    = drvinfo+0xa8 = reserved2[4]
       iface+0xf8 = local_40;            // extra   = drvinfo+0xac = reserved2[8]
   }
   ```
   （栈偏移核对：`local_48/44/40` 相对 ioctl 缓冲起点正好是 `0xa4/0xa8/0xac`，与既有项目结论 `reserved2[0]/[4]/[8]` 一致。）
3. **按能力位创建 port-info 对象**：caps `&1`、`&0x40`、`&0x800` 分别走 `FUN_00047c44/FUN_00047fbc` 在 `iface+0x154` 建立 **type-0** 的 port-info 对象（单 lane cage 的三个变体）；caps `&0x21400` 走拆分端口（type 1/2，QSFP split）分支；另有驱动名特判（`"admtek"`、`"rb616"`、`"switch"`、`"atl1c"`）设置内部 flags。
4. **PON 对象**：`LAB_00043494` 处，当 `iface+0x154` 的 port-info 对象存在、且 `nv::hasPackage("pon")`（字符串 `"pon"` @ REA 地址 `0x18940b`，长度 3）为真时：
   ```c
   s(name, "PON@%s ", ifname);
   // 模块信息字符串 "MKTK"(0x1891d6)、"v7.99"、"v1.0"，对象类型 PonTrex(0x189271)
   ```
   即创建 console 里的 `PON@pon1` 对象。
5. 该函数还调用 `netif_carrier`/ethtool/统计等（略），并在后续把接口对象挂到 net 的接口表。

**关键结论**：官方 NIC（r8125）只要 `get_drvinfo` 成功，就会走完认领；magic 只决定“有没有特殊端口/PON 能力对象”，不是认领的前置条件。

### 4.2 (b) 用户态：`default-name` 的生成与持久化（`FUN_0004a314`）

`FUN_0004a314`（`functions/0x4a314.c`，范围 `0x4a314-0x4a7f7`，非连续）是接口 `default-name` 计算函数，逻辑（按伪代码顺序）：

1. **先做 `SIOCETHTOOL/GDRVINFO`**；失败则返回空名（非以太/无 ethtool 的口不按此路径命名）。
2. 构造硬件身份键：`FUN_0001ffd8` 把 **`drvinfo.driver`（buffer+0x04）+ `" "`（分隔符字符串 @ REA `0x189908`）+ `drvinfo.bus_info`（buffer+0x64）** 拼成 key（`functions/0x1ffd8.c`、`functions/0x463c4.c` 插入/`0x1fd50.c` 赋值；map 位于接口表对象的 `+0x24/+0x28`）。
3. **先查 “if tables”**（`param_2+0x28` 红黑树）。若命中：`FUN_0003de48` 解析保存的名字（按 `dd-/qsfp28-/qsfp56-/qsfpplus/ether-pcie/sfp-sfpplus/sfpplus/sfp28-/sfp56-/sfp/ether/combo/pwr-line/nband` 前缀同步各计数器），打印 `iftables default-name: <name>`，返回保存值。
4. 未命中时依次：
   - **板型驱动表**：`FUN_0002bee0` 按板名/env 板名返回一张表（条目匹配 driver/version，给出前缀或固定索引）；命中则 `"%s%u"`（格式串 @ REA `0x18868c`）生成名字；
   - **DT 名称**：读取 `/sys/class/net/<ifname>/of_node/ros-name`（路径串 @ REA `0x18979c`、`0x1897ac`），非空则采用，并打印 `dt default-name: <name>`（串 @ `0x1897be`）；
   - **能力位前缀**：caps bit1→`sfp`、bit0x40→`sfp-sfpplus`/`sfpplus`、bit0x800→`sfp28-`、bit0x10000→`sfp56-`、bit0x100→`combo`、bit0x200→`pwr-line`、bit0x2000→`nband`、bit0x4000→`ether-pcie`；各前缀有独立计数器（`iface+0x40..+0x60`）；
   - **默认回退**：无 magic 的普通口 → 前缀 `"ether"`，计数器 `iface+0x40` 自增，`"%s%u"` → **`ether1/ether2/...`**（字面 `ether%d` 另在 `0x41dd0.c` 第 564/685 行用于 PoE/端口号解析，REA 搜索确认字符串地址 `0x189192`）。
5. 新算出的名字写回 if-tables（key 为 driver+bus_info），以后复用。

**注意**：该函数只返回 RouterOS 的 `default-name` 字符串，**不调用 `SIOCSIFNAME`，不重命名内核 netdev**。这解释了项目既有观察（`work/.../wp12d_bridge_switch_rea.md`）：内核 `eth0` 可以对应 RouterOS 名 `ether2`、`eth5` 对应 `pon1`。console 显示的 `name` 是 RouterOS 对象名，`default-name` 是只读原始名。

**对 r8125**：`driver="r8125"`、`bus_info=<PCI BDF>`；无 DT 节点、无 magic；若板型表不特判，则首启分配 `etherN` 并记住 `("r8125 <BDF>" → etherN)`；后续稳定复用。即使被用户重命名，`default-name` 仍保留。

### 4.3 菜单/能力：基座 console 已具备，包内无数据

- 基座 `work/rootfs/nova/lib/console/1073741824.mem`（SHA-256 `77810ccc…`）中已有：
  `Ethernet interfaces`、`default-name`、`@ether1`、`auto-negotiation`、`advertise`、`speed/duplex`（10M/100M/1G/2.5G/10G…）、`flow-control` 等字符串。
- 本 extra-nic 包**不含任何 `.mem`/bndl**；因此扩展 NIC 不需要新增 console 数据，通用 `/interface ethernet` 菜单直接适用。
- 具体口的能力值由驱动 ethtool 回调提供：`get_drvinfo`（认领）、`get_link`/`get_link_ksettings`（链路/速率/双工/自协商）、`get_eee`、`get_pauseparam`、`get_ethtool_stats` 等（r8125 全部具备，§3.4）。
- 特殊口型（SFP/SFP+/QSFP/PON）不是由菜单文件决定，而是由 §4.1 的厂商 `GDRVINFO` magic+caps 决定；官方平台驱动都写这个 magic（§3.5 反例对照），r8125 不写 → 普通 ethernet。

### 4.4 包安装与模块加载胶水

- NPK 头类型为 `system`，内容就是根文件系统增量（`/lib/modules/5.6.3/...` + `/lib/firmware/...`）；安装即覆盖到根，无脚本。
- 模块装载器：`/nova/bin/moduler`（`modprobed` 符号链接；SHA-256 `6ac8bac6…`）。REA 反编译主函数 `FUN_0001dbfc`（`rea_logs/moduler_dec_1dda8.json`）显示：
  1. 取 `uname().release`，拼 `/lib/modules/<release>` 并枚举目录；
  2. 对每个目录调用 `FUN_000273ec`（`rea_logs/moduler_dec_27570.json` 所在函数）递归查找文件名含 **`modules.dep.`** 的文件（字符串 @ `0x36780`，REA `xrefs` 定位到 `0x27570`）；
  3. 打开该 dep 文件，按 `:` 分割 `模块: 依赖…`，对依赖逐个补 `.ko` 建依赖图/顺序（`fgets/strchr/strtok` 流程）；
  4. 二进制中存在 `_Z6insmodPKcS0_`（C++ `insmod(path,args)`）、`NETLINK_KOBJECT_UEVENT`、`MODALIAS=` 字符串，说明另有 **内核 uevent/MODALIAS 热插拔加载**路径；`runUsbProbe`、若干 `*.ko` 名字表明部分模块被特判早载。
- 基座同目录有 `modules.dep.system`（166 行，SHA-256 `6cdc72e0…`），格式与 `modules.dep.extra-nic` 相同；其中可见官方数据面框架依赖，例如：
  `mvpp2: switch packet_hook flash phy_helper`、`hk_eth: switch packet_hook flash phy_helper`、`mtk_eth: switch packet_hook phy_helper`、`vmxnet3: packet_hook` —— 说明**官方 NIC 驱动可以同时是“标准 netdev”并依赖 packet_hook/switch/phy_helper 框架**。
- 待证：对于 dep 文件中未列出的“无依赖模块”（r8125 即如此），`modprobed` 的确切加载策略（全目录 `.ko` 扫描 vs 纯 uevent modalias）未在反编译中完全展开；但 `modules.dep.extra-nic` 参与加载图、以及 uevent/MODALIAS+insmod 的存在，是确定证据。

### 4.5 与基座内置口 adoption 的对比

- **同一机制**：内置口与扩展 NIC 都由 `/nova/bin/net` 通过 netdev + `SIOCETHTOOL/GDRVINFO` 认领；命名逻辑同一个 `FUN_0004a314`；能力/菜单同一个基座 console。
- **差异只在名字来源与能力扩展**：
  - 内置口通常有 DT 节点，`net` 读到 `/sys/class/net/<if>/of_node/ros-name`（如 `lan2`、`pon1`），走 `dt default-name:` 分支；
  - 扩展 NIC 无 DT，走板型表/能力前缀/`etherN` 回退；
  - 内置平台驱动普遍写 `0xafaf4554` magic 以暴露 SFP/PON/拆分端口；r8125 不写，仅是普通 ethernet。
- **没有针对 extra-nic 包的用户态专用胶水**：包内没有代码；唯一“包特定”的是内核模块依赖行与 MAC 来源（flash）。

---

## 5. beta7 / beta8 版本偏差说明

1. 版本已从 NPK 头确认：本包 build=8（`0x071a6208`），beta7 主包 build=7（`0x071a6207`）；构建时间 2026-11-27 vs 2026-11-19。
2. **内核 ABI 未变**：所有 extra-nic `.ko` vermagic 与 beta7 主包模块相同（`5.6.3 SMP mod_unload aarch64`）；包目录结构、`modules.dep.<pkg>` 约定、`system` 类型与 beta7 主包一致。
3. 本包**不含 beta8 用户态**，因此无法直接 diff beta8 的 `net`/`moduler`/console；§4 的用户态证据来自我们的 7.26beta7 基座（与任务给定的“7.26beta7 用户态”一致）。对 beta8 用户态是否改动 adoption 逻辑，标记 **待证**；但扩展包的内核侧契约（标准 netdev+ethtool）与用户态实现无关，模式结论不受影响。
4. 对 PONWRT：官方 5.6.3 `.ko` 与我们 6.18.60 内核 **vermagic/API 双重不兼容**，本包只做模式参考，禁止直接加载（本波也未加载）。

---

## 6. 对 PON 驱动的含义（设计波 checklist）

### 6.1 必须实现/保持的“官方认领”契约

| # | 要求 | 官方证据（r8125） | 我们现状（PONWRT） | 动作 |
|---|---|---|---|---|
| 1 | 标准 Ethernet netdev，RTNL 下 `register_netdevice/register_netdev` | `rtl8125_init_one` @0x10f358：`alloc_etherdev_mqs`+`register_netdev`，无自定义注册 | `en7581_dp_create_pon()` 已用 `alloc_etherdev_mqs`+`register_netdevice` | 保持 |
| 2 | `ethtool_ops` 至少 `get_drvinfo`（driver/version/bus_info）与 `get_link` | ethtool_ops @0x119380；`get_drvinfo` @0x102a70 | `en7581_dp_gdm_get_drvinfo`：driver=`en7581_fp`、version=`0.1`、`bus_info="gdm2"`；PON 表含 `get_drvinfo` | 保持；数据面落地后补 `get_link_ksettings`/链路回调 |
| 3 | `bus_info` 稳定且唯一（if-tables 身份键 = driver+空格+bus_info） | r8125 用 PCI BDF | `gdm2` 稳定唯一（GDM id） | 保持；若未来多 PON 口，用 GDM/PCS 编号区分 |
| 4 | 稳定 MAC（身份/序列号） | EEPROM；Ampere 板用 `flash.ko` 的 `copy_rb_mac_address` | DT `local-mac-address 02:dd:57:d4:b6:f7` → PON serial `57D4B6F7` | 保持 DT 来源 |
| 5 | 命名：DT `ros-name/default-name` 通过 `dev->dev.of_node` 暴露 | `net` 读 `/sys/class/net/<if>/of_node/ros-name`（FUN_0004a314） | DTS gdm2 `ros-name="pon1"`，`dev->dev.of_node=gdm->np` | 保持；不要改字面 `eth5`（portinfo 按名匹配） |
| 6 | PON 专用对象：`GDRVINFO` magic `0xafaf4554` + caps + `hasPackage("pon")` | net FUN_00041dd0；官方平台驱动写 +0xa4；`PON@%s` 创建分支 | `portinfo.ko`（我们自有 shim）填 magic/caps=0x1；`PON@pon1` 已见 | 保持；该 shim 复刻官方 ABI，不改官方文件 |
| 7 | 不新增 console `.mem`/bundle | extra-nic 包 0 个 `.mem`；基座 `.mem` 已有 ethernet 菜单 | 无新增菜单文件 | 保持 |
| 8 | 不需要私有 chardev/netlink/notifier 供 `net` 管理 | r8125 仅标准 netdev+ethtool；私有 ioctl 仅 Realtek 工具 | 无 | 保持 |
| 9 | 数据面框架与管理面正交 | `modules.dep.system` 中 `mvpp2/hk_eth/mtk_eth: switch packet_hook phy_helper`，这些驱动仍是标准 netdev | `en7581_main.c` `register_switch_type()`+platform driver；xmit 走 packet_hook | 保持“管理看 netdev/ethtool，转发看 packet_hook/switch”分层 |
| 10 | 内核/API 版本 | 官方 5.6.3 私有符号（`is_ampere_routerboard`、`copy_rb_mac_address`、`sized_strscpy`） | 6.18.60：用上游等价 API | 禁止加载官方 `.ko`；只移植语义 |

### 6.2 平台相关（与这些标准 NIC 不同之处）

- **探测模型**：r8125 是 PCI driver（`__pci_register_driver` + `pci_enable_device` + MSI/MSI-X + DMA）；EN7581 PON 是 platform/DT（`platform_driver` + `of_match` + GDM2/QDMA/PCS 寄存器），不能照搬 PCI 代码。
- **MAC/身份**：r8125 走 EEPROM/RouterBOARD flash；我们走 DT `local-mac-address`（PON serial 由此派生）。
- **能力 magic**：官方平台驱动在内核里直接写 `reserved2`；我们为了不改官方二进制，用 `portinfo.ko` 在 ethtool 表上做 per-device hook（复制 ops 表、替换 `get_drvinfo`），这是实现手段差异，不是 ABI 差异。
- **链路/载波**：r8125 有真实 PHY 链路；WP8-lite 的 PON carrier 保持 off（等待真实 PON 数据面/PCS），`net` 状态为 `waiting-for-link-up`，这是诚实状态，不能伪造。

### 6.3 若未来以“扩展包”形式交付 PON（仅模式参考）

- 文件布局应为：`lib/modules/<ver>/.../<pon>.ko` + `lib/modules/<ver>/modules.dep.<pkg>`（有依赖才写行）+ 需要的 `lib/firmware/...`；**不需要** `/nova`、`.mem`、脚本。
- 依赖行可声明 `pon_drv: packet_hook switch flash`（按实际符号依赖）；加载顺序由 modprobed 的依赖图保证。
- 命名仍靠 DT `ros-name` 或 `default-name`；PON 对象靠 ethtool magic+`hasPackage("pon")`；包名必须为 `pon` 才触发 `PON@` 分支（`nv::hasPackage("pon")`，证据 §4.1）。

---

## 7. 证据索引与待证

### 7.1 主要证据路径

| 主题 | 路径 / 地址 |
|---|---|
| r8125 语料 | `work/pon_campaign/npk/rea_corpus/r8125/functions/{0x124c58,0x10f358,0x102a70,0x104f60}.c` |
| r8125 ops 表 read-bytes | `work/pon_campaign/npk/rea_logs/r8125_read_119150.json`、`r8125_read_119380.json` |
| flash.ko 语料 | `work/pon_campaign/npk/rea_corpus/flash_beta7/functions/0x100cd4.c`（`copy_rb_mac_address`） |
| net adoption | `work/pseudocode_user/nova__bin__net/functions/0x41dd0.c`、`0x2b154.c` |
| net 命名 | `work/pseudocode_user/nova__bin__net/functions/0x4a314.c`、`0x2bee0.c`、`0x3de48.c`、`0x463c4.c`、`0x1fd50.c`、`0x1ffd8.c` |
| net 方法表 liveness | `rea_logs/net_sb2_14a30400.json`、`net_sb2_d01d0400.json`：`0x41dd0`@`.rodata 0x1a75cc`、`0x4a314`@`.rodata 0x1a771c`（REA search-bytes） |
| net 字符串（REA 搜索/偏移） | `ether%d @0x189192`；`%s%u @0x18868c`；`iftables default-name: @0x189784`；`/sys/class/net/ @0x18979c`；`/of_node/ros-name @0x1897ac`；`dt default-name: @0x1897be`；`"pon" @0x18940b`；`PON@%s @0x1891ce`；`MKTK @0x1891d6`；`PonTrex @0x189271`；分隔符 `" "@0x189908` |
| moduler | `work/pon_campaign/npk/rea_logs/moduler_dec_1dda8.json`（FUN_0001dbfc）、`moduler_dec_27570.json`（FUN_000273ec）、`moduler_xrefs_dep.json`（`modules.dep.` @0x36780） |
| 基座 console | `work/rootfs/nova/lib/console/1073741824.mem`（`Ethernet interfaces/default-name/auto-negotiation/...`） |
| 官方平台驱动 magic | `work/pseudocode/lib__modules__5.6.3__drivers__net__alder_eth/functions/0x1040d8.c` 等（+0xa4=0xafaf4554） |
| 我们 portinfo 机制说明 | `work/kernel149/modsrc/portinfo/portinfo.c`（magic/caps/PON 对象语义） |
| 我们 PON netdev | `git/opros_dev/modules/en7581_fp/en7581_dp.c`（`en7581_dp_create_pon`、`en7581_dp_gdm_get_drvinfo` bus_info=`gdm2`） |
| 我们 switch/packet_hook 注册 | `git/opros_dev/modules/en7581_fp/en7581_main.c`（`register_switch_type`+`platform_driver_register`） |
| 我们 DT | `git/opros_dev/kernel/dts/en7581-xg-040g-md-fp.dts`（`ros-name="pon1"`、`ros.insmod=...portinfo.ko`） |
| 基座哈希 | net `fc7ab1e5…`；moduler `6ac8bac6…`；console.mem `77810ccc…`；flash.ko `e90751c7…`；modules.dep.system `6cdc72e0…` |

### 7.2 待证（不阻塞结论）

1. **if-tables 的落盘持久化方式**：已证明内存表以 `driver+bus_info` 为键复用名字；是否写入 `/nova/store` 配置库、跨重启如何恢复，未展开。
2. **beta8 用户态 diff**：本包无用户态；`net` 分析基于 beta7 基座。beta8 `net/moduler/console` 是否变化未知。
3. **板型驱动表 `FUN_0002bee0` 的具体条目**：未逐条解码；`r8125` 是否在某些板型上被特判前缀/索引未证（通用回退 `etherN` 已证）。
4. **dep 文件中未列模块的加载策略**：`modprobed` 对无依赖模块（r8125）是目录全扫还是纯 uevent modalias，未完全展开；`MODALIAS=`/`insmod`/`modules.dep.` 字符串与解析流程已证。
5. **`FUN_00041dd0` 的调用点**：REA search-bytes 已在 `.rodata` 找到 `0x41dd0` @ `0x1a75cc`、`0x4a314` @ `0x1a771c`，两者都位于接口方法表内，liveness 已证；`net` 内部事件路径到该函数的具体调用边未逐条展开（不影响行为语义）。
6. **`is_ampere_routerboard` 语义**：符号为内核内建、无 vmlinux 可反编译；按名称与调用上下文推断为 Ampere RouterBOARD 判断，仅影响 MAC 来源。
7. **sysfs `ros-name` 读取的分隔符 `'@'`**：反编译显示 `istream::get(...,'@')`；实际 sysfs 属性读取的终止语义未单独验证（不影响“读取 of_node/ros-name”结论）。
8. **cxgb4 的 `packet_hook` 集成**：按协调者指令未 REA，仅记录依赖行。

---

## 8. 判定

**NIC-PATTERN-MAPPED**。

理由：
- 包级、内核级、用户态级、装载级四层证据均已闭环：extra-nic 是纯 `.ko`+firmware 的 system 包；r8125 是标准 PCI netdev+ethtool 驱动（唯二私有符号仅用于 MAC）；`/nova/bin/net` 用 `SIOCETHTOOL/GDRVINFO` 通用认领并生成/持久化 `default-name`；console 菜单在基座；`modules.dep.<pkg>` + `modprobed` 完成加载。
- 官方确实把扩展 NIC 当作**标准 netdev** 纳入统一管理，**没有包专用的用户态胶水**；特殊口型/PON 才使用 ethtool `reserved2` 厂商扩展（r8125 不用，故为普通 ethernet）。
- 我们的 PON 驱动现有实现与该模式对齐（标准 netdev、DT `ros-name=pon1`、稳定 `bus_info`、portinfo magic），剩余工作是数据面/PCS 与链路回调，而非管理面。

阻塞项：无。待证项见 §7.2，均属细化/版本差异，不影响“按官方扩展 NIC 模式实现 PON”的设计结论。
