# build/ — 集成与打包工具（多仓布局）

本目录只放 **工具与记录**，不放官方 RouterOS 内容、`.mem` 二进制、FIT/initrd 成品
或模块源码。模块产物来自 `../opros_fwdfast/modules/` 与 `../opros_dev/modules/`。

## 1. `fit/` — FIT/ITB 组装

| 文件 | 说明 |
|---|---|
| `xg-md-fwdfast-p0-wp12s11r12-boot51.its` | **当前生产 ITS**（Boot #51；装载基址 `0x87000000`，六区内存映射注释） |
| `xg-md-fwdfast-p0-wp12s11r10-boot50.its` | Boot #50 ITS（历史；`0x86000000` 被 LMB 拒绝的对照） |
| `xg-md-fwdfast-p0.its`、`xg-md-fwdfast-p0-mem.its.template` | 早期/`-mem` 变体（历史参考） |
| `gen_its.py` | 由 `--kernel/--fdt/--ramdisk` 生成 ITS（默认 Boot #51 地址） |
| `fit_layout_check.py` / `fit_layout_check_boot51.py` | 六区布局/重叠/裕量检查（Boot #51 含已证明区间包含判定） |
| `fit_member_proof.py`、`verify_initrd.py` | FIT/initrd 成员逐字节证明 |
| `validate_boot51_qemu.py`、`run_boot50_*.sh` | QEMU 验证脚本 |
| `bootshim.S` | loader-shim（QEMU 8.2 不解析 FIT 时的内存映射 boot） |
| `k1_merge_gate_boot50.py` | Boot #50 合并门禁脚本 |
| `ITB-LISTING.txt` | FIT 成员清单快照 |
| `pon_powerboot_fp.py` | PON 电源/启动辅助（外部 `PON_BOOT`） |

组装：

```bash
cd build/fit
./gen_its.py --kernel "$K/arch/arm64/boot/Image.gz" \
             --fdt dtb-k146-br2.dtb \
             --ramdisk initrd-boot51-k147-ovpnfix-trim563.cpio \
             -o boot51.its
mkimage -f boot51.its xg-md-fwdfast-p0-boot51.itb
```

**ITS 装载基址规则（强制）**：U-Boot `tftpboot`/`bootm` 只能用 **`0x87000000`**；
`0x86000000` 在 Boot #50 被 U-Boot LMB 拒绝（`trying to overwrite reserved memory`）。
内存映射：kernel `0x82000000`、fdt `0x8FC00000`、ramdisk `0x90000000`。每次改动 ITS 后
必须跑 `fit_layout_check_boot51.py`（6 区不重叠、512 MiB 内、FIT 源区在 Boot #50
已证明区间内）。

> FIT 内的 ramdisk 通常含官方 RouterOS 用户态；**本仓库不提供该 ramdisk**。

## 2. `initrd/` — cpio 成员替换与校验

| 文件 | 说明 |
|---|---|
| `b18_patch_initrd.py` | 按成员名替换 payload，逐字节保留其他成员（newc cpio） |
| `b18_verify_initrd.py` | 独立校验：成员表、哈希、差异归因 |
| `b18_layout_check.py` | 归档布局/成员顺序检查 |
| `mkinitrd2.py` | 单成员替换的早期实现（交叉复核） |
| `mkinitrd_trim_ovpn.py` | 生产裁剪：移除 `*/lib/modules/5.6.3` + 替换 `/init`，其余 raw-identical |
| `verify_initrd_boot51.py` | Boot #51 独立成员证明（保留成员不变 / 移除集合精确） |
| `TRIM_563_CONVENTION.md` | **强制约定**：生产 initrd 必须排除 5.6.3 参考模块树 |
| `OPS-*.txt`、`ROS_INSMOD_RESOLUTION.txt` | 操作记录与 `ros.insmod` 解析规则 |

用法（成员路径按多仓布局）：

```bash
python3 b18_patch_initrd.py <base.cpio> <out.cpio> \
    /packet_hook.ko=../../opros_fwdfast/modules/packet_hook/packet_hook.ko \
    /phy_helper.ko=../../opros_fwdfast/modules/phy_helper/phy_helper.ko \
    /switch.ko=../../opros_fwdfast/modules/switch_work_c6/switch.ko \
    /bridge2.ko=../../opros_fwdfast/modules/bridge2/bridge2.ko \
    /en7581_fp.ko=../../opros_dev/modules/en7581_fp/en7581_fp.ko \
    /bonding.ko=<patched kernel>/drivers/net/bonding/bonding.ko
python3 verify_initrd_boot51.py <base.cpio> <out.cpio> proof.json
```

- 基线 initrd 必须由用户自己的官方 RouterOS 7.26beta7 rootfs 转制；
- **5.6.3 裁剪约定（2026-12-06 起强制）**：移除 400 个 `*/lib/modules/5.6.3` 成员
  （11,111,437 B 载荷）；官方 loader 只解析 `/lib/modules/6.18.60/…`；
- 官方 loader 进程 chroot 到 `/ros`，mesh/ovpn/macsec 等模块需同时放
  `/lib/modules/6.18.60/…` 与 `/ros/lib/modules/6.18.60/…` 两处路径；
- Boot #51 生产 initrd `b6c836f2…`/109,750,828 B/1,178 成员。

## 3. `memtool/` — console `.mem` 结构工具（Lever B）

| 文件 | 说明 |
|---|---|
| `memtool.py` | `.mem` 容器解析/往返工具（parse→rewrite 逐字节相同） |
| `wp12t_console_mem_structure.md` | `.mem` 容器格式、菜单挂载判据 |
| `06_mount_edit_draft.md` | 菜单挂载数据编辑草案 |
| `wp12w_music_handler_gate_and_mem_mount.md` | MUSIC handler 无条件注册与 Lever B 挂载 |

**不包含** 官方 `console/*.mem` 二进制。核心结论：`.mem` 是加载地址上的内存镜像
（VA = file offset + base）；菜单可达性由“父向量同名记录顺序 + 容器位 + 程序标记”
决定。

## 4. `portinfo/` — 端口信息工具

`portinfo.c`、`portinfo_eth5.c` 与构建脚本；默认路径改为必填环境变量
（`KDIR`/`TOOLCHAIN`），不依赖实验服务器绝对路径。

## 5. `compat/` — RouterOS 用户态兼容

`compat_init.c`、`compat_init_ovpn_node.patch`、`COMPAT_BUILD.txt`：`/init` 兼容层
（含 `/ros/dev/ovpn` 字符设备 10:251 修复，Boot #51 ovpn add 根因处置）。
