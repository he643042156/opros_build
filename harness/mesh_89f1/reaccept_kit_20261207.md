# mesh 0x89f1 复验套件报告（Wave 2-B）

- 日期：2026-12-07
- 波次：Wave 2-B（**构建 + QEMU 预验证 + runbook**；本波不上板、不追加台账、无 git）
- 交付目录：`$S/mesh_89f1/`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 目标：为后续波次在真机把 `WP12S11R10-MESH-SEQNUM`（第 1464 行，E）按行为等价翻 PASS 提供可执行套件
- 依据：`$S/mesh_89f1/recon_20261207.md`（sha256 `a3427b129c6abf9b17abfd8ae08811952dc29ce856ecceeb6dfa8f368cb95969`）

---

## 0. 判定

**KIT-READY（QEMU-PASS 16/16）**

- `m89f1` 32/64 位静态工具已构建；kretprobe 模块、QEMU 合成 switch 端口 harness、tracefs 后备脚本均已构建/收录。
- QEMU 预验证在冻结 `switch.ko`（sha256 `678f0e0d…`）的真实端口处理器上**实测复现了 EINVAL 等价**：
  - 内联形态（daemon 同形）`value=0/1` → `rc=-1, errno=22`；
  - 指针形态 → `rc=0, out={switch_index,0}`，端口与主设备一致；
  - kprobe 实测 `cmd=0x89f1` 到达且返回 `-22`/`0`；
  - 无 oops/WARN/panic。
- 后端代码改动：**0 行**（recon 结论：frozen switch.ko 已逐指令实现官方语义；本套件只做复验）。
- 仍需真机确认的项（板级独占）：`switch1` 的实际 `switch_index` 数值、官方 daemon 在真机上的 0x89f1 调用是否可观测、真实 lan2 端口/数据面基线。详见 §6。

---

## 1. 交付物清单（服务器路径 + sha256）

| 类别 | 路径（`$S/mesh_89f1/…`） | sha256 | 大小 |
|---|---|---|---:|---|
| 工具源码 | `tool/m89f1.c` | `31bbb8cf0ff36b07b8562aae8cbbcee667c06aa17ff2beab4852def1a4235f29` | 3,125 |
| **工具（主用）** | `tool/m89f1`（ELF32 ARM 静态） | `235107b1314aef11a83c39fb54f0a2e942b34bb5eea03d98b8f1e7e28b018bd3` | 4,215,796 |
| 工具（native） | `tool/m89f1.aarch64`（ELF64 静态） | `a52e35cec08fbb1373b7850a103f10d5489519e6630da73796db1c41c865a2fe` | 284,464 |
| 探针源码 | `kprobe/m89f1_probe.c` | `8082dd64d880b29dc0c91325565355fc099520d3ff4c84ad70d79bf38cc0af48` | — |
| 探针 Makefile | `kprobe/Makefile` | `6250e9a9f2e0a9742c47c172796094bdb22a6d365abeebfe564ce24d96543128` | — |
| **探针模块** | `kprobe/m89f1_probe.ko` | `b982b92d235488dc9af143ece2fed465ff20f0dc612500dd5ca8bf6de2e9b741` | 59,624 |
| harness 源码 | `qemu_harness/m89f1_qemu.c` | `32ced59f170320e7dec3d6249dc9d363a8d9523955547871ae359f5682494041` | — |
| harness Makefile | `qemu_harness/Makefile` | `9b7dd0d88d381f5d3ce92c875d90231bf153184695b73c3cdc9ff0dfda2dc35e` | — |
| **harness 模块（仅 QEMU）** | `qemu_harness/m89f1_qemu.ko` | `373b9c82d5d53fb4fdca8bba6ae216d7388da8b58980e5a408768ee04ba8afda` | 59,136 |
| tracefs 后备 | `tools/kprobe_tracefs_m89f1.sh` | `78a36a675c10009e2bc762f03a51edf1e759f2280b64bbbaa3c7c63b61095cf9` | 2,027 |
| initrd 追加器 | `qemu/mkinitrd_append.py` | `7ae42299506217b64b0d4ddbc861ec310b96dfdcb9a7af8ec3c6c63ab7f60756` | — |
| 标记 shell 客户端 | `qemu/m89_dbgsh.py` | `9ca3f1cd9987d44d3a396bb09f52e326bb62712012fea75abe19b88f9a2f0006` | — |
| QEMU 启动器 | `qemu/run_m89f1_qemu.sh` | `61917087287e8841e0c6c5722a8646e0f0a88be670ac609d87c839ebc2cbc691` | — |
| QEMU 编排 | `qemu/qemu_m89f1_test.sh` | `4df4d5a539104ba59b79b20f8c66628a39f980a410f12e9001290c9021398b7f` | — |
| 结果判定 | `qemu/check_m89f1_results.py` | `61c156be111e40ff6d8db3ac8228730cad94e5e5ae1e7e1072b8956b90f1688f` | — |
| **QEMU initrd** | `qemu/initrd-bootq-m89f1-k147.cpio` | `9d0f3dceed7e3808d2b2b136ac804c1a772aff9678fec9892cbd0e86803ec001` | 114,372,584 |
| **上板 Runbook** | `runbook_board_20261207.md` | 见 `SHA256SUMS` | — |
| 本报告 | `reaccept_kit_20261207.md` | 见 `SHA256SUMS` | — |

QEMU 证据：`$S/mesh_89f1/transcripts/`（`qemu_result.json`、`qemu_result.txt`、`qemu_tool_outputs.txt`、`qemu_dmesg_m89f1.txt`、`qemu_console.log`、`qemu_insmod.txt`、`qemu_symbols.txt`、`qemu_harness_load.txt`、`qemu_crash_scan.txt`）。

---

## 2. 构建记录与内核身份

### 2.1 工具链

| 产物 | 工具链 | 命令要点 |
|---|---|---|
| `m89f1`（32 位） | `/opt/gcc-arm-8.2-2018.08-x86_64-arm-linux-gnueabihf/bin/arm-linux-gnueabihf-gcc` | `-O2 -static -Wall -Wextra`；`file` 为 ELF32 ARM EABI5 静态 |
| `m89f1.aarch64` | `$T/bin/aarch64-openwrt-linux-musl-gcc`（OpenWrt GCC 14.4.0 musl） | `-O2 -static -Wall -Wextra`；ELF64 aarch64 静态 |
| `m89f1_probe.ko` | 同上，`ARCH=arm64`，`make -C $K M=… modules` | 绝对路径；vermagic `6.18.60 SMP mod_unload aarch64` |
| `m89f1_qemu.ko` | 同上；`KBUILD_EXTRA_SYMBOLS=$R/switch_work_c6/Module.symvers` | 导入 `alloc_switchdev`/`switch_init_add_overhead`/`switch_ioctl` |

### 2.2 内核身份（构建前后不变）

| 项 | sha256 |
|---|---|
| `$K/arch/arm64/boot/Image.gz`（#147） | `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` |
| `$K/Module.symvers`（基线） | `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` |
| `$K/System.map` | `1e99dc1cca91ec4af6937c58974658c887a4116867d94e4394c6cec2de279d56` |
| `$K/.config` | `3751ad06a53c52f20f7953f4f01ff6eab583a14e091d52a9a4b6ff4e4e5a76d1` |

- 构建前已把 `Module.symvers` 备份到 `$S/mesh_89f1/Module.symvers.bak_k147`；两个模块构建完成后 `$K/Module.symvers` 仍为基线哈希，`cmp` 与备份一致，无需回滚。
- 未重建内核；未修改内核源码。
- `CONFIG_MODULE_STRIPPED=y`：modpost 的 “missing MODULE_DESCRIPTION” 告警是该配置下的预期现象（`MODULE_INFO_STRIP` 会剥离 author/description），不影响模块功能。
- 构建发现：本内核 `CONFIG_KRETPROBE_ON_RETHOOK=y`，`struct kretprobe_instance` 无 `rp` 反向指针；初版探针用 `container_of(ri->rp, …)` 编译失败。已改为**每个探针独立的 entry 包装函数**（`m89_entry_port`/`m89_entry_master`），兼容 rethook 形态。
- 探针 import 仅 `register_kretprobe`/`unregister_kretprobe`（`EXPORT_SYMBOL_GPL`）、`strscpy`、`_printk` 等；`depends:` 为空。

---

## 3. QEMU 预验证

### 3.1 环境与隔离

- 自有实例：host 端口 `10460–10463`、dbgsh `15462`；套接字 `/tmp/m89f1-console.sock`、`/tmp/m89f1-monitor.sock`、`/tmp/m89f1-serial.in`；pid/日志在 `$S/mesh_89f1/qemu/`。
- 未 kill/修改任何他人 QEMU：AX3（PID ~1382）、SW-13（198xx）、ovpn（189xx）均在运行且未触碰；本实例结束由自身 pidfile 停止。
- 内核 #147 + 官方 RouterOS 7.26beta7 用户态 + Boot #51 交付模块集（`switch.ko` = `678f0e0d…`/549,336 B，`en7581_fp.ko` = `9b87d899…`，`packet_hook`/`phy_helper` 同 Boot #51）。

### 3.2 initrd 基座选择（重要发现）

| 基座 | sha256 | 结果 |
|---|---|---|
| Boot #51 生产 initrd（`mom_impl/.../initrd-boot51-k147-ovpnfix-trim563.cpio`） | `b6c836f2…` | 官方用户态到登录提示后约 20 s 自行收尾退出，dbgsh 窗口过短，**不适合 QEMU 预验证** |
| Boot #52 控制基座（`board34_wp12c52/build/initrd-boot52-k147-ovpnfix-r13.cpio`） | `a1e80016…` | 同样不稳定 |
| **SW-13 `.mem` 回退基座**（`sw13_20261207/initrd-boot52-k147-sw13-revert.cpio`） | `8c908c32…` | **QEMU 实证稳定**（SW-13 的 `dbgsh_reverted.txt` 证明 dbgsh 可用）；含交付 `switch.ko` `678f0e0d…`（`ros/switch.ko`） |

最终套件 initrd = 上述 SW-13 回退基座 + **仅追加** 5 个 kit 成员（`ros/m89f1`、`ros/m89f1.aarch64`、`ros/m89f1_probe.ko`、`ros/m89f1_qemu.ko`、`ros/kprobe_tracefs_m89f1.sh`）。已校验基座前缀逐字节不变（`base_prefix_ok=True`）。最终 sha256 `9d0f3dce…`。

> 基座差异仅为官方 `.mem` 控制台数据库（项目已授权的纯数据改动，见 `official-mem-data-edits-allowed`）；未改任何官方二进制/模块。上板 runbook 不依赖该 QEMU 基座，仍用 Boot #51 生产模块集。

### 3.3 方法

1. 启动 QEMU（内核 #147，官方用户态，完整 Boot #51 `ros.insmod` 列表）；
2. 通过 guest dbgsh 加载 `m89f1_probe.ko`（kretprobe）与 `m89f1_qemu.ko`（QEMU 专用）；
3. harness 用冻结导出路径构造真实端口：
   - `alloc_switchdev(7, sizeof(struct switch_mac), 1)` → master `switch7`，`switch_index=7`；
   - `switch_init_add_overhead(mac, port_map={2,0xffffffff}, mac_addr, 0)` → frozen `switch_port_create()` 创建 `eth1`；
   - master 安装与 `en7581_main.c` 同形的 `ndo_siocdevprivate → switch_ioctl()`；
4. 用 32 位（compat）与 64 位（native）静态工具各跑 inline 0/1、ptr 端口、ptr 主设备、非 switch 负面对照；
5. 抓取 `dmesg | grep M89F1` 与 crash 扫描。

### 3.4 结果（QEMU-PASS 16/16）

| # | 检查 | 期望 | 实测 | 判定 |
|---|---|---|---|---|
| 1 | inline `eth1` 0（abi32） | rc=-1 errno=22 ifreq_size=32 | `-1, 22, 32` | PASS |
| 2 | inline `eth1` 1（abi32） | rc=-1 errno=22 | `-1, 22, 32` | PASS |
| 3 | ptr `eth1`（abi32） | rc=0 out0=7 out1=0 | `0,0,7,0,32` | PASS |
| 4 | ptr `switch7`（abi32） | rc=0 out0=7 out1=0 | `0,0,7,0,32` | PASS |
| 5–8 | 同上 4 项，abi64 | ifreq_size=40 | 全部符合 | PASS |
| 9 | inline `lo` 0（无 ndo_siocdevprivate） | rc=-1 errno=95 | `-1, 95` | PASS |
| 10 | ptr `lo` | rc=-1 errno=95 | `-1, 95` | PASS |
| 11 | kprobe port enter cmd=0x89f1 | 出现 | 出现 | PASS |
| 12 | kprobe port ret -EINVAL | rc=-22 | 出现 | PASS |
| 13 | kprobe port ret 成功 | rc=0 | 出现 | PASS |
| 14 | kprobe master enter cmd=0x89f1 | 出现 | 出现 | PASS |
| 15 | kprobe master ret 成功 | rc=0 | 出现 | PASS |
| 16 | dmesg crash 扫描 | 空 | 空 | PASS |

结果文件：`$S/mesh_89f1/transcripts/qemu_result.json`（`"verdict": "QEMU-PASS"`，`"failed": []`，`"warnings": []`）。

关键原始行：

```
M89F1TOOL mode=inline ifname=eth1 value=0 rc=-1 errno=22 abi=32 ifreq_size=32
M89F1TOOL mode=inline ifname=eth1 value=1 rc=-1 errno=22 abi=32 ifreq_size=32
M89F1TOOL mode=ptr ifname=eth1 rc=0 errno=0 out0=7 out1=0 abi=32 ifreq_size=32
M89F1TOOL mode=ptr ifname=switch7 rc=0 errno=0 out0=7 out1=0 abi=32 ifreq_size=32
...
M89F1 enter tag=port dev=eth1 cmd=0x89f1 ifr=0xffffffc080d23d10 arg2=0x0
M89F1 ret   tag=port dev=eth1 cmd=0x89f1 rc=-22 (0xffffffea)
M89F1 enter tag=port dev=eth1 cmd=0x89f1 ifr=0xffffffc080db3d10 arg2=0x1
M89F1 ret   tag=port dev=eth1 cmd=0x89f1 rc=-22 (0xffffffea)
M89F1 enter tag=port dev=eth1 cmd=0x89f1 ifr=0xffffffc080d23d10 arg2=0xffb01208
M89F1 ret   tag=port dev=eth1 cmd=0x89f1 rc=0 (0x0)
M89F1 enter tag=master dev=switch7 cmd=0x89f1 ifr=0xffffffc080db3d10 arg2=0x89f1
M89F1 ret   tag=master dev=switch7 cmd=0x89f1 rc=0 (0x0)
```

### 3.5 关键结论

- **冻结端口处理器被真实实例化并走真实 ndo_siocdevprivate 路径**：`switch_init_add_overhead()` → `switch_port_create()` → `register_netdevice()`，`eth1` 的 `netdev_ops` 由 frozen 代码安装，不是测试桩。
- **EINVAL 等价在 QEMU 成立**：compat 内联 0（ifr_data=NULL）与内联 1（指针 0x1）都被 `copy_from_user` 拒绝；与 recon §3/§5 的官方语义一致。
- **指针形态回写值 = `switch_index`**：harness 传 7，端口与主设备均回写 `out0=7, out1=0`，证明取值来源与集合路径正确。
- **kprobe 符号解析可用**：`/proc/kallsyms` 显示 `t switch_port_siocdevprivate [switch]`（模块局部符号）与 `T switch_ioctl [switch]`；`register_kretprobe` 以纯 `symbol_name` 注册成功，无需 `CONFIG_KALLSYMS_ALL`、无需硬编码地址。
- **无崩溃**：控制台与 dmesg 扫描 `Oops|BUG:|Kernel panic|Unable to handle` 为 0。

> 精度说明：本波 QEMU 实测的是 **kprobe 模块路径**（`m89f1_probe.ko`）。`kprobe_tracefs_m89f1.sh` 的 `module:symbol` 语法沿用既有 ppp 战役证据，**本波未在 QEMU 实际执行**，仅作为板级模块加载失败时的后备（待证）。探针 `rmmod` 的计数输出同样未在 QEMU 实测；模块 exit 仅调用 `unregister_kretprobe`，板级 runbook 含该步。

---

## 4. 上板 Runbook

完整中文 runbook：`$S/mesh_89f1/runbook_board_20261207.md`。要点：

1. RAM-only 传输 4 个物料到 `/tmp`，逐项核对 sha256（§1 表）；
2. 只读检查 #147 / `switch` 模块 / `/proc/kallsyms` 两符号；
3. `insmod /tmp/m89f1_probe.ko`，期望 `M89F1 probe ready port=1 master=1`；失败走 tracefs 后备；
4. 建 mesh：`/interface mesh add name=m89f1a`、`port add interface=lan2`，记录 `switch=switchX`；
5. 执行：
   - `m89f1 inline lan2 0/1` → **rc=-1 errno=22**；
   - `m89f1 ptr lan2`、`m89f1 ptr switchX` → **rc=0, out0=X, out1=0**；
   - 非 switch 网口对照 → 95；
6. kprobe 期望：`cmd=0x89f1` 的 port enter/ret（inline 为 -22，ptr 为 0），master enter/ret（0）；daemon 触发条目若未出现，按 recon 口径记“未观测”，不判 E；
7. 数据面按 Boot #51 基线参考（DHCP/ICMP、stats/FDB、0x9aaa）；
8. 证据归档到 `$S/mesh_89f1/accept_<boot>/`，台账 append 由后续波次执行（本波不追加）。

---

## 5. 台账追加草稿（**未追加**）

目标行 id 不变（`WP12S11R10-MESH-SEQNUM`），append-only，latest-by-id 生效；旧行 1464/1472 不动。草稿全文见 runbook §10；核心字段：

```json
{"id": "WP12S11R10-MESH-SEQNUM", "path": "interface/mesh (0x89f1)", "action": "Boot #53 mesh 0x89f1 行为等价复验（REA 前提修正后）", "applicability": "Y", "status": "PASS", "note": "官方 0x89f1 语义=switch_index 只读 getter（端口 switch_port_ioctl_private、主设备 switch_ioctl；REA ev_02104010…/ev_917778b5…），不是 mesh local-seqnum setter；官方 daemon 的内联 seqnum 参数在 compat ifreq +0x10 被 get_user_ifreq 解释为 ifr_data 指针，官方与我方均 -EINVAL(22) 且被 daemon perror 容忍；核内无 seqnum 状态、无 TX 副作用（0x9aaa seq 来自 mesh.ko FDB seq_tx）。后端 delta=0，frozen switch.ko 已逐指令一致。板级：m89f1 inline lan2 0/1 => rc=-1 errno=22；ptr lan2/switchX => rc=0 out={switch_index,0}（两路径一致，out0=X）；kprobe 观测 cmd=0x89f1 到达且 ret=-22/0；数据面同 Boot #51。原 WP12S11R12-MESH note 中“0x89f1 后端未实现”表述以此行为等价结论更正。", "failures": [], "ops": 0, "time": "<board-wave-time>", "campaign": "726", "batch": "WP12S11R10", "evidence_dir": "$S/mesh_89f1/accept_<boot>"}
```

台账当前状态（只读核对）：第 1464 行仍为 `status: E`，第 1472 行仍为 `status: PASS`；本波未写入。

---

## 6. 待证与分工

| # | 待证项 | 本波状态 | 责任波次/方式 |
|---:|---|---|---|
| 1 | QEMU 能否实例化 frozen switch 端口 | **已闭环**：harness 用导出路径创建真实端口 `eth1`，ops 由 frozen 代码安装 | — |
| 2 | kprobe 符号在无 `KALLSYMS_ALL` 下是否可用 | **已闭环**：模块局部符号在 kallsyms，纯 symbol_name 注册成功 | — |
| 3 | daemon 端口类型字 0x23 的枚举含义 | 未变（recon 待证） | 后续 REA（不影响本行验收） |
| 4 | `switch1` 的实际 `switch_index`（0/1） | **板级独占** | 上板 `m89f1 ptr switchX` 与 CLI `switch=switchX` 对照；runbook §6 |
| 5 | 官方 daemon 在真机上是否真的执行 0x89f1 调用 | **板级独占**（机制已由工具调用 + kprobe 证明） | 上板 kprobe 观测；未观测不判失败 |
| 6 | 纯以太网 mesh 下 daemon 的触发路径 | **板级独占** | 同 #5 |
| 7 | 非 RouterOS 调用者在 compat +0x14..+0x17 留非零值 | 已文档化；frozen 行为不改 | 如需硬化另开 S-1 |
| 8 | tracefs 后备脚本在板上的实际可用性 | 本波未实测（模块路径已验证） | 板级仅在模块加载失败时执行，结果记入证据 |
| 9 | 探针 `rmmod` 计数输出 | 本波未实测（exit 仅注销 kretprobe） | 板级 §7 收尾步骤 |

---

## 7. 合规自检

| 项 | 结论 |
|---|---|
| 板卡/继电器/串口/TFTP/board-lock 操作 | **0**；板卡保持断电 |
| 官方文件修改 | **0**；官方 rootfs 只读；官方 initrd 仅作只读基座，改动仅为**追加** kit 成员 |
| 冻结模块/源码修改 | **0**；`switch.ko` `678f0e0d…`、`en7581_fp.ko` `9b87d899…`、`mesh.ko` `f12cb6d7…` 哈希不变 |
| 内核重建/内核树修改 | **0**；`Image.gz`/`Module.symvers`/`System.map`/`.config` 哈希前后一致；symvers 备份 `cmp` 一致 |
| 台账写入 | **0**；1464/1472 只读未动 |
| git 操作 | **0** |
| 凭据落盘 | **0**；所有脚本不含口令 |
| 他人 QEMU | 未 kill/未修改；本实例由自身 pidfile 停止 |

---

## 8. 证据索引

| 内容 | 路径 |
|---|---|
| QEMU 结果 JSON（16/16 PASS） | `$S/mesh_89f1/transcripts/qemu_result.json` |
| 工具输出原文 | `$S/mesh_89f1/transcripts/qemu_tool_outputs.txt` |
| kprobe dmesg 原文 | `$S/mesh_89f1/transcripts/qemu_dmesg_m89f1.txt` |
| 模块加载/符号解析 | `$S/mesh_89f1/transcripts/qemu_insmod.txt`、`qemu_symbols.txt`、`qemu_probe_load.txt`、`qemu_harness_load.txt` |
| 启动身份 | `$S/mesh_89f1/transcripts/qemu_start.txt`、`qemu_boot_wait.txt`、`qemu_guest_sysinfo.txt` |
| 串口/控制台 | `$S/mesh_89f1/transcripts/qemu_console.log` |
| crash 扫描 | `$S/mesh_89f1/transcripts/qemu_crash_scan.txt`（空） |
| 构建日志 | `$S/mesh_89f1/build/build_kprobe*.log`、`build_harness.log`、`build_initrd_*.log`、`kernel_identity_before.txt`、`kit_sha256.txt` |
| Runbook | `$S/mesh_89f1/runbook_board_20261207.md` |

---

（完）
