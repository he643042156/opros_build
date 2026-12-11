# XG040G-TRAFFICGEN-SETPORT-FIX — 官方 SET_PORT ABI 修正、官方 devtmpfs 节点机制与 C3 grow-bounce QEMU 闭环

- 日期：2026-12-11（CST）
- 波次：TRAFFICGEN-SETPORT（S-7 五步：①REA→②实现→③构建→④QEMU→⑤S-1 文书；未 commit）
- 项目：XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60 **#153**
  （`Image.gz` sha256 `c898f2708ffc36f0dbc771f2bbb960f26c48ba77b712b3fa48f087ba4c5f3821`）
- 环境：ax3lab QEMU virt（S-5 全栈；官方 CLI 驱动）；无板上操作；无 git commit/push
- 规则：R-01（REA-first/官方二进制为准）、R-03/S-1（证据+豁免+可回退）、R-07（服务器端 REA）、
  R-08（Windows 镜像）、R-09（不推送）、S-5（QEMU 先验）、S-7（五步流水线）
- 上游遗留：ROSCOMPAT-4631 移交的 `XG040G-TRAFFICGEN-SETPORT-ABI` 与本报告建议台账条目
  `XG040G-TRAFFICGEN-SETPORT-FIX`
- 后续：本修搭乘 **PLANNED-BOOT87**

--------------------------------------------------------------------------------

## 0. 判定面板

| 项 | 判定 | 证据 |
|---|---|---|
| 官方 SET_PORT 请求布局 REA | **PASS** | `traffic_gen_ioctl@0x101430` fresh REA（evidence `ev_3e25e328…`）：mode@+0 / ifindex@+4 / slot@+8 / frame_len@+0x10，全部 `ldr w`；见 §1 |
| 官方 grow/-EINVAL 语义 REA | **PASS** | l2mtu@+0x22c / mtu@+0x228；grow 仅 mtu 路径；`DAT_001034a8` 记录；仍超限 `w19=0xffffffea`（-EINVAL）；见 §1.2 |
| 移植 SET_PORT 偏移修正 | **PASS** | patch 01；`traffic_gen.c` `0411ca09…`→`1af57860…`；正/反向 round-trip 逐字节；见 §3 |
| 官方 /dev/traffic_gen 机制 | **PASS** | 官方 rootfs `/dev` 0 条目、全用户态 0 个 `devtmpfs` 字符串、模块仅 `misc_register`（minor 0xff，name `traffic_gen`）；结论=内核 devtmpfs 自动节点；见 §2 |
| 我方启动供给实现 | **PASS** | patch 02：生产 init 源 `compat_init_d1.c`（`bda77ac2…`，逐字节重建 `a1ec8a3a…`）+ 在 `/ros/dev` 挂 devtmpfs；新 init `74b95768…`；见 §2.4/§3 |
| 新 traffic_gen.ko（#153） | **PASS** | `dba618c3279ea46973a0193a3941f813f8283f1a2e440578f197835e69046290`（217,704 B）；未定义/定义符号集与旧件完全一致；`Module.symvers` 前后 0-diff |
| QEMU 正例：grow 触发 | **PASS** | 官方 CLI `start` → `bigger dummy mtu 9000` → `skb_bin: max frame length 9408`；mtu 9200 → 9600；见 §4.2 |
| QEMU 正例：BOUNCE | **PASS** | `skb_bin_update_max_len: close sktest0` → `sktest0: STOP` → `open sktest0` → per-CPU `bin_max_len` 更新；见 §4.2 |
| QEMU 负例：旧模块 | **PASS** | 旧 `ec08979b…` 同 CLI：13 次 tg ioctl、**0 次** `skb_bin_request`、无 grow/bounce；+4=2/+8=0/+0x10=9408 运行期 dump；见 §4.3 |
| 节点第二修复正/负例 | **PASS** | 新 init 下 `/ros/dev/traffic_gen`（10:264）自动出现；负例实例 `packet-template add neg1` rc=0 **未手工 mknod**；见 §4.4 |
| 65920/崩溃 | **PASS** | dmesg `65920` 计数 0；真实 crash 0（唯一匹配为内核命令行 `panic=0`） |
| en7581_fp VLAN/stats “aboard” 干扰 | **PASS** | initrd 内 `e5256515…`；QEMU 未自动装载；手工补 deps（phy_helper/switch）后 `en7581_fp: loaded` 仍 0 次 skb_bin 请求、无 netdev、无干扰；见 §4.5 |

**总判**：SET_PORT 官方 ABI 修正 + 官方 devtmpfs 节点机制均落地并通过 QEMU 全栈正/负矩阵；
C3 grow-bounce 的 QEMU 侧链条闭合，剩余仅 Boot #87 板上确认。

--------------------------------------------------------------------------------

## 1. REA 契约（官方 traffic_gen.ko `432fc542…`，服务器端 REA 6.10.1 + Ghidra 12.2）

对象：`/home/free/xg-040g-md/fwdfast_rea/work/rootfs/lib/modules/5.6.3/misc/traffic_gen.ko`
（sha256 `432fc5429640c20660dfc8baee1c20ad38d142ea629fdd4ad8be73a9a3527366`）。

fresh 证据：`rea function <ko> 0x101430 --json --snapshot` →
evidence_id `ev_3e25e328111471a411b10e63af2c6ea9fbf026345e29735213dbd3d42280a851`
（伪代码 588 行、汇编 723 行；另 `0x1024f8` evidence `ev_ed389bb6…`）。

### 1.1 SET_PORT 请求前缀（指令级）

| 偏移 | 类型 | 字段 | 官方指令 |
|---|---|---|---|
| +0x00 | u32 | mode（0=删除该 slot；非 0=设置） | `0x1016e0 ldr w1,[x23,#0x0]`；`0x1016f4 cbz w1 → 0x101ac8` |
| +0x04 | u32 | ifindex（dev_state 查链键） | `0x1016b0 ldr w1,[x23,#0x4]`；`0x1016b4 bl FUN_0010080c` |
| +0x08 | u32 | slot（必须 < 0x32） | `0x1016c0 ldr w21,[x23,#0x8]`；`0x1016c4 cmp w21,#0x31` |
| +0x10 | u32 | frame_len（尺寸判定） | `0x101724 ldr w2,[x23,#0x10]` |

- 请求整体：`FUN_001006e8(__src,arg,0x3d0)`（`0x101694/0x101698`，`copy_from_user`）。
- 拒绝规则：slot ≥ 0x32 或 ifindex 查不到 dev_state → `0x1016cc mov w19,#0xffffffea`
  （**-EINVAL**，经 `0x1016d8` 返回）；`mode!=0` 且 slot 已有效
  （`0x1016fc ldr w0,[x0,#0x58]` 读取已存配置首字=上次 mode）→ `already valid`（0x103e7a）
  与 -EINVAL。
- `mode==0` 分支（`0x101ac8`）：清 slot 有效字（`0x101ad4 str wzr,[x21,#0x58]`）并清理
  packet builder（`0x101b20 bl 0x102e40`），**不做尺寸检查/不 grow**。

### 1.2 MTU/l2mtu grow 与 -EINVAL（官方顺序）

```
0x101710 ldr x24,[port_state,#0x38]      ; dev = dev_state->dev
0x101720 ldr w0,[x24,#0x22c]             ; dev->l2mtu
0x101724 ldr w2,[x23,#0x10]              ; frame_len
0x101728 cbz w0 -> 0x101748              ; l2mtu==0 才走 mtu/grow 路径
0x10172c add w0,w0,#0xe                  ; l2mtu+0xe
0x101734 b.cs 存储                       ; l2mtu+0xe >= frame_len 直接存储（不 grow）
0x101748 bl FUN_001003a0                 ; per_cpu_skb_bin.max_len + 0x40
0x10174c sub w0,w0,#0x40                 ; 当前 skb_bin 容量
0x101750 ldr w1,[x24,#0x228]             ; dev->mtu
0x101754/58 bin_len < frame_len ?        ; 或
0x10175c/64 mtu+0xe < frame_len ?        ; 任一成立 -> 进入 grow 尝试
0x101768-0x101774 DAT_001034a8 < dev->mtu ? ; 仅当记录的 dummy mtu 小于当前 mtu
0x101778 rtnl_lock; 0x101784 若记录非0则 skb_bin_release("trafficgen")
0x10178c/0x101794 记录 dev->mtu; 0x101798 printk("bigger dummy mtu %u")
0x10179c-0x1017a8 skb_bin_request("trafficgen", mtu+0xe); 0x1017ac rtnl_unlock
0x1017b0-0x1017d0 复核：仍超 bin_len 或 mtu+0xe -> "too big packet for %s" + -EINVAL
0x1017d4-0x1017e4 通过 -> memcpy(配置, 0x3d0) 入 slot
```

- skb_bin 请求名：官方 rodata `"trafficgen"`（`0x103280`，`0x1017a0` 引用）；
  misc 设备名仍是 `"traffic_gen"`（§2）。
- 结论：**grow 由设备 MTU 驱动**；l2mtu 非 0 时只做 `l2mtu+0xe` 检查、不 grow；
  帧仍超 `mtu+0xe` 时 -EINVAL。这与 ROSCOMPAT 波从用户态 memdump 得到的推导一致，
  本波以指令级证据补齐。

### 1.3 其余 ioctl ABI 复核（未改动，仅确认）

`0xc0107804 / 0x400c7801 / 0xfd407803` 的官方参数布局与移植一致（SET_GLOBAL 0x0c：
+0 间隔、+4 键、+8 ifindex；GET_STATS 0x3d40；CPU_CTL 0x10）。本波未发现额外偏差。

--------------------------------------------------------------------------------

## 2. 官方 `/dev/traffic_gen` 机制与启动供给

### 2.1 官方机制（证据链）

1. **官方 rootfs 出厂 `/dev` 为空**：`work/rootfs/dev` 目录 0 个条目（`ls -A | wc -l` = 0）。
2. **官方用户态从不挂 devtmpfs**：对 `work/rootfs` 全量文件 `grep -rla devtmpfs` → **0 命中**。
3. **模块自身只注册 misc 设备**：`init_module@0x1024f8`（evidence `ev_ed389bb6…`）=
   `register_netdevice_notifier` + `misc_register(&0x103b18)`；REA `read-bytes` 证实
   `minor=0xff`（MISC_DYNAMIC_MINOR）、`name` 指针 `0x10425c`、`fops=0x103b68`，
   字符串 `0x10425c = "traffic_gen"`（evidence `ev_efbe812c…` / `ev_18558adb…`）。
4. **没有任何官方用户态程序创建该节点**：rootfs 中引用 `traffic_gen` 的仅
   `nova/bin/{trafficgen,detnet,btest,log}` 与模块/`modules.dep.system`；它们全部是
   “load `traffic_gen.ko` 后 open `/dev/traffic_gen`”。唯一含 `mknod` 的 detnet 其 sysfs
   目标只有 `/sys/class/tty/hvc1/dev`，与 traffic_gen 无关。
5. **官方内核 Image**（`2c79f464…`）含 devtmpfs 驱动与 `devtmpfs: initialized/mounted`
   代码；其内嵌 initramfs cpio 仅含 `dev/`、`dev/console`、`root`。

结论：官方设备上 `/dev/traffic_gen` 是**内核 devtmpfs 对 `misc_register` 的自动节点**
（动态 minor 0xff 由内核分配），不存在脚本/mknod 清单。官方内核启动时把 devtmpfs
置于用户态根 `/dev`；官方 trafficgen 守护进程（`FUN_000247e4`：loadMany →
open `/dev/traffic_gen`）因此总能打开。

### 2.2 我方差异

compat 启动链把官方 rootfs chroot 到 `/ros`，rootfs 镜像里的 `/dev` 是普通空目录；
compat_init 只在 init 命名空间把 devtmpfs 挂到 `/dev`，再静态镜像少量固定节点到
`/ros/dev`。动态模块（traffic_gen，misc 10:264）节点只在 `/dev` 出现，chroot 的
`/ros/dev` 缺失 → 官方 trafficgen `open` 失败并 `exit(1)`，CLI add/start 60s 超时
（ROSCOMPAT 波已在 QEMU 复现，运行期 `mknod` 是当时的临时绕过）。

### 2.3 选择的官方机制实现

在 compat_init 中把 **devtmpfs 挂到 chroot 的 `/ros/dev`**（与官方“用户态根 /dev 即
devtmpfs”同构；devtmpfs 为单例，动态节点自动可见），位置在 `/ros` 挂载之后、
`load_roscompat()` 与节点创建之前：

```c
if (mount("devtmpfs", "/ros/dev", "devtmpfs", 0, NULL) != 0) { ...非致命... }
else msg("compat: devtmpfs mounted at /ros/dev\n");
```

这是官方机制的等价实现，**不引入** `/proc/misc` 轮询或逐设备 mknod 清单；
失败时保留既有 mirror 兜底。

### 2.4 源与构建身份

- 生产 init 的权威源是 Boot #61 波归档的 `compat_init_d1.c`
  （sha256 `bda77ac2dfa48508d5adc5f63e7095cc7ebd1775f8d16b30833851308f96e552`）：
  用 `aarch64-linux-gnu-gcc 13.3.0 -static -O2 -Wall -I/home/free/ros-fwd/tools` +
  `roscli.c`（`8750bb9c…`）**逐字节重建出生产 init `a1ec8a3a…`（847,184 B）**。
  （`opros_build/build/compat/compat_init.c` 为更早的 99d90545 版本，非生产 init 源。）
- 本波新 init：`74b957681aa71eaa700ec4d71ba5735a15782fd7ed7db4d441db7b9321080dab`
  （847,160 B）；源码 `src_new_init.c` `35ced4cb…`；补丁 02 往返一致。

--------------------------------------------------------------------------------

## 3. 实现与补丁（S-1）

### 3.1 patch 01 — traffic_gen SET_PORT 官方 ABI

文件：`patches/01_traffic_gen_setport_official_abi.patch`（274 行；
sha256 `5fff69a1b7060b244eca5e61f5f2877e78bef5d6920808eb760cc1275975e14e`；
路径 `a/modules/traffic_gen/{traffic_gen.c,NOTES.md}`，`patch -p1`/`git apply -p1`）。

要点（最小 diff）：

1. 结构前缀按官方偏移：新增 `mode@+0 / slot@+8`，`ifindex@+4 / frame_len@+0x10`；
   `tg_port_cfg_from_user()` 先 `memset(cfg)`，删除原先按 +0/+4 的非官方 L2 解码。
2. SET_PORT：`slot >= TG_STREAM_SLOTS(50)` → -EINVAL；`mode==0` 清 slot（不尺寸检查）；
   slot 已有效 → `already valid` + -EINVAL；之后才 `tg_bin_prepare()` 与存储。
3. `tg_bin_prepare()` 按官方顺序重排：`dev->l2mtu` 非 0 短路（仅 `l2mtu+0xe` 检查、
   不 grow）；`l2mtu==0` 时“超 bin 容量或 mtu+0xe” → 若 `dev->mtu > tg_bin_len`
   则 RTNL 下 release-first + 记录 mtu + `skb_bin_request("trafficgen", mtu+0xe)`；
   复核仍超限 → `too big packet for %s` + -EINVAL。
4. skb_bin 请求/释放名改为官方 `"trafficgen"`（`TG_BIN_NAME`）；misc 名仍 `traffic_gen`。
5. 无 dev_state 时的“按帧长自增长”安全扩展保留并标注。

回退往返：`0411ca09…` → `1af57860…` → `0411ca09…` 逐字节一致。
已应用到 `work/fwdfast_kmod/traffic_gen/` 与 `git/opros_fwdfast/modules/traffic_gen/`
（工作树 uncommitted，三处同哈希）。`NOTES.md` 追加 §“SET_PORT ABI 修正”。

### 3.2 patch 02 — 启动供给（官方 devtmpfs 机制）

文件：`patches/02_compat_init_devtmpfs_chroot.patch`
（sha256 `06e75c4e68b9ea45e47bdd7557c260d1738b50efc4b594bb7d11475da967521c`；
路径 `a/compat/compat_init_d1.c`；`patch -p1`）。插入 §2.3 的 20 行。
回退往返一致（`bda77ac2…`→`35ced4cb…`→`bda77ac2…` 源文本）。

--------------------------------------------------------------------------------

## 4. 构建（内核 #153）

- KSRC=`work/kernel149/linux-6.18.60-151-src`；KOBJ=`work/kernel149/build152`
  （#153；`Image.gz c898f270…`）；工具链 OpenWrt gcc 14.4.0（toolchain-15f71509c9）。
- `KBUILD_EXTRA_SYMBOLS` = C3 packet_hook（`f804fb03…`）构建目录的 `Module.symvers`；
  `CONFIG_MODVERSIONS=n`。
- **Module.symvers 纪律**：构建前备份 `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530`，
  单模块 modpost 后无条件恢复，前后 sha 相同。
- **ABI**：`nm -u`（未定义）与 `nm -g --defined-only`（定义）集合 old/new **逐项相同**；
  `depends: packet_hook`；vermagic `6.18.60 SMP mod_unload aarch64`。
- 新模块：`build/modsrc/traffic_gen/traffic_gen.ko`，217,704 B，
  sha256 `dba618c3279ea46973a0193a3941f813f8283f1a2e440578f197835e69046290`
  （旧件 `ec08979b245008796ba1c11eec23aee228de978ccc383ea0135038f284723f88`，222,656 B）。

--------------------------------------------------------------------------------

## 5. QEMU 全栈验证（S-5）

### 5.1 环境

- kernel #153 `c898f270…`；DTB `7c1859f6…`；bootargs 同 ROSCOMPAT 全栈
  （`ros.flashdisk=1`、`ros.insmod=/lib/modules/6.18.60/packet_hook.ko`）。
- 底座 initrd = ROSCOMPAT `initrd-4631.cpio`（`a7aa8ee0…`，已含
  packet_hook `f804fb03…`、roscompat `80ed13a7…`、en7581_fp `e5256515…`），替换
  `/init` 与 `ros/lib/modules/6.18.60/misc/traffic_gen.ko`，并加入 C3 测试设备模块
  `skbbin_bounce_test.ko`（`b3c64c4f…`，ndo_open 注册 1500；仅 QEMU 验证件）：
  - 正例 initrd `d131d2dc250761e1a56a92d6af70bcb08129ca56828db99ecbd89a4277308e40`
  - 负例 initrd `ef6e2cfc1d5232da4d6874c521c4e0ab9aa5119a34f185ad7c7a4d7fadbdc61e`
- 持久 flashdisk（device-mode `traffic-gen: yes`、start-count 46）：
  `flashdisk_after_pos.img` sha256 `01067153…`。
- 端口：正例 22671/22672，负例 22681/22682；两实例均已停止，端口已释放。

### 5.2 正例矩阵（官方 CLI；`evidence/qemu/cli_pos2_transcript.txt`）

CASE A：`ether1 mtu=9000`，`stream evs1 packet-size=9408`，`/tool traffic-generator start`：

```
[19.107] traffic_gen_set_stream: bigger dummy mtu 9000
[19.109] skb_bin: max frame length 9408
[19.110] skb_bin_update_max_len: close sktest0
[19.112] sktest0: STOP
[19.120] skb_bin_update_max_len: open sktest0
[19.120] sktest0: PCPU-open cpu0/1 bin_max_len=9024
[19.121] traffic_gen_set_stream: too big packet for eth0     <- 官方 -EINVAL 规则（9408 > 9000+0xe）
```

kprobe：`skb_bin_request len=0x2336`（=9014=mtu+0xe）与 sktest0 重开 `len=0x5dc`（1500）。
CASE B：`packet-size=9000`（≤ mtu+0xe）：dmesg **无新行**、无 grow/reject（配置被接受）。
CASE C：`mtu=9200 / packet-size=9200`：`bigger dummy mtu 9200` →
`skb_bin: max frame length 9600` → 再次 close/open sktest0（per-CPU `bin_max_len=9216`），
`skb_bin_request len=0x23fe`（=9214）。第一次正例实例的独立 kprobe
（`evidence/qemu/trace_pos_kprobe.txt`）还记录了完整官方序列
`0xc0107804 → 0x400c7801(SET_GLOBAL) → 0x43d07802(SET_PORT) → skb_bin_request(mtu+0xe)
→ …` 以及 stop 时的 `mode=0 SET_PORT`（slot 清除）。

- `dmesg | grep -c 65920` = **0**；真实 crash = 0；`hrtimer: interrupt took 65296 ns` 仅一次
  （短时高 pps 计时抖动，非缺陷）。

### 5.3 负例（旧 traffic_gen.ko `ec08979b…`，同一 CLI）

`evidence/qemu/{dmesg_neg.txt,trace_neg_kprobe.txt,memdump_neg_setport.txt,neg_summary.txt}`：

- 官方 CLI start 同样发出 `0xc0107804 / 0x400c7801 / 0x43d07802`（13 次 tg ioctl），
  但旧模块 `tg_ioctl+0x0/0x1658` **0 次 `skb_bin_request`**、dmesg 无
  `bigger dummy mtu`/`max frame length`/close/open，start rc=0（复现“无 grow”）。
- 运行期 `/proc/763/mem @SET_PORT arg` dump（官方布局）：
  `+0=0（stop 路径 mode=0） +4=2（ifindex） +8=0（slot） +0x10=0x24c0=9408(frame_len)`；
  旧模块按 +0/+4 读 → frame_len=2（=ifindex），`tg_bin_prepare` 早退。
  （start 路径 mode=1 的同类 dump 见 ROSCOMPAT 波 `evidence/flash/repro_setport_memdump.txt`。）

### 5.4 设备节点（第二修复的正/负实例）

- 新 init 启动日志：`compat: devtmpfs mounted at /ros/dev`；`mount` 显示
  `devtmpfs on /ros/dev`；`/ros/dev/traffic_gen` 与 `/dev/traffic_gen` 均为 `10:264`，
  **无任何 mknod/轮询**（`evidence/qemu/devnodes_pos.txt` / `devnodes_neg.txt`）。
- 负例实例实测：`/tool traffic-generator packet-template add name=neg1` **rc=0**，
  随后 daemon 自然加载 `traffic_gen.ko` 并出现 `/ros/dev/traffic_gen`；
  对比 ROSCOMPAT 波节点缺失时 add 60s 超时/rc=124。

### 5.5 en7581_fp VLAN/stats “aboard” 与干扰

- `en7581_fp.ko`（`e52565158c7a22b8…`）在 initrd 内；QEMU 自动启动未装载它。
- 手工按依赖顺序 `phy_helper.ko`（`2a6bd7a0…`）→ `switch.ko`（`77a8ab7a…`）→
  `en7581_fp.ko` 全部 rc=0（`en7581_fp: loaded (switch_type id 51)`）；
  无 netdev 产生、0 次 skb_bin 请求、对 grow/bounce 无影响（随后再 start 无新 dmesg 行）。
- 结论：QEMU 下 en7581_fp 不参与（无 EN7581 平台/端口），对 C3 证据零干扰。

--------------------------------------------------------------------------------

## 6. 偏差与遗留（如实登记）

1. **0x3d0 的 L2/头部模板映射未在本波重解**：官方 builder 使用 `cfg+0x28` 头长、
   `cfg+0x2c` 42B 头模板、`cfg+0x3a0/+0x3b0` ethertype（`traffic_gen_packet_builder_build
   0x102e68`）；本移植 `tg_build()` 仍自组 L2 头。与本波 grow/bounce 判定无关，
   单列“builder 偏移审计”后续项（不影响 SET_PORT ABI 与 C3 门）。
2. **TX 计数未观测**：`fp_rps_enable: fp is not supported on eth0`，本 QEMU 实例 eth0
   （virtio）不在快路径；stats `TX-PACKET=0`。本波验收口径是 grow+bounce（C3 门），
   不涉及速率/帧内容。
3. **官方 CLI 不传递 SET_PORT -EINVAL 到 start rc**：CASE A start rc=0 同时 dmesg 有
   `too big packet for eth0`；与官方 daemon 行为一致，如实记录。
4. **l2mtu 未来内核注意**：内核 #153 的 net_device 已有 `l2mtu` 字段（netdevice.h 自
   2026-11-26），但 `SIOCSIFL2MTU` 处理（dev_ioctl.c/netdev_change_l2mtu）是 17:45 的
   后 #153 改动（kallsyms 无 `netdev_change_l2mtu`），故 RouterOS 的 `l2mtu=65535`
   仅存于用户态库，内核 eth0 `l2mtu=0`，官方 mtu-grow 路径可达。
   若 Boot #87 内核并入 l2mtu ioctl/驱动 handler，traffic_gen 将按官方语义改走
   l2mtu 短路分支（不 grow）——这是官方行为，需同时依赖驱动自身的 skb_bin 增长路径。
5. **QEMU 验证用的 `skbbin_bounce_test.ko` 仅为“另一已注册设备”替身**（板上由
   en7581 GDM netdev 的真实 ndo_open 注册扮演该角色）；生产 initrd/FIT 不应携带。
6. **测试设备不存在时的自增长安全扩展**保留（官方无 dev_state 时跳过检查）。
7. **Boot #87 init 基线**：patch 02 基于生产 init `a1ec8a3a…` 的权威源
   `compat_init_d1.c`；若 Boot #87 的启动供给已换用更新 init 源，需把同一 20 行
   devtmpfs 挂载块重放到该源（语义不变），并复核新 init 哈希。

--------------------------------------------------------------------------------

## 7. 交付物与哈希

| 交付 | 路径（波次目录内） | sha256 |
|---|---|---|
| 报告 | `trafficgen_setport_20261211.md` | 见 `SHA256SUMS` |
| patch 01（模块） | `patches/01_traffic_gen_setport_official_abi.patch` | `5fff69a1b7060b244eca5e61f5f2877e78bef5d6920808eb760cc1275975e14e` |
| patch 02（启动供给） | `patches/02_compat_init_devtmpfs_chroot.patch` | `06e75c4e68b9ea45e47bdd7557c260d1738b50efc4b594bb7d11475da967521c` |
| 冻结豁免（S-1） | `trafficgen_setport_20261211_exemptions.yaml`（条目 `TG-SETPORT-ABI-FIX` / `BOOT-DEVMODE-DEVTMPFS`） | `91e3eb7a64b3cb59a53ada3c2f62486409bf102c50fdf1152f5a4ef9948cdf9c` |
| 新源码 | `src_new_traffic_gen.c` | `1af57860ee5200e585e197fed04623c97f0d6858ad8b5d8bdd38be72ce2251c7` |
| 原源码 | `src_orig/traffic_gen.c.orig` | `0411ca09780b0d22d5246bd30bebc94c413c891c83d5601657a3fba3286cf2fb` |
| 新 init 源 | `src_new_init.c` | `35ced4cbe2a6c75fc0fd76ed4253903225d601ac33a18d24642e918f89217012` |
| 原 init 源 | `src_orig/compat_init_d1.c.orig` | `bda77ac2dfa48508d5adc5f63e7095cc7ebd1775f8d16b30833851308f96e552` |
| 新 traffic_gen.ko | `build/modsrc/traffic_gen/traffic_gen.ko` | `dba618c3279ea46973a0193a3941f813f8283f1a2e440578f197835e69046290` |
| 旧 traffic_gen.ko（负例） | `build/traffic_gen_old.ko` | `ec08979b245008796ba1c11eec23aee228de978ccc383ea0135038f284723f88` |
| 新 init | `build/init-new` | `74b957681aa71eaa700ec4d71ba5735a15782fd7ed7db4d441db7b9321080dab` |
| 正例 initrd | `qemu/initrd-setport.cpio` | `d131d2dc250761e1a56a92d6af70bcb08129ca56828db99ecbd89a4277308e40` |
| 负例 initrd | `qemu/initrd-setport-neg.cpio` | `ef6e2cfc1d5232da4d6874c521c4e0ab9aa5119a34f185ad7c7a4d7fadbdc61e` |
| 内核 #153 | `qemu/Image.gz-153` | `c898f2708ffc36f0dbc771f2bbb960f26c48ba77b712b3fa48f087ba4c5f3821` |
| DTB | `qemu/virt-qemu-2g2c.dtb` | `7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14` |
| 持久 flashdisk（pos 后） | `qemu/flashdisk_after_pos.img` | `010671533169197293162696c0d0d2e3ae5c387cc6a40be85246274b6df27a53` |
| 官方 traffic_gen.ko | `rootfs/lib/modules/5.6.3/misc/traffic_gen.ko` | `432fc5429640c20660dfc8baee1c20ad38d142ea629fdd4ad8be73a9a3527366` |
| Module.symvers（前=后） | `build152/Module.symvers` | `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530` |

- REA：`rea/f0x101430.json`（`87d12bb8…`，evidence `ev_3e25e328…`）、
  `f0x101430.pseudocode.c`（`8653ed2e…`）、`f0x101430.asm.txt`（`beb04167…`）、
  `f0x1024f8.json`（`4388f5cc…`，evidence `ev_ed389bb6…`）、
  `miscdev_0x103b18.json`（`fb45b863…`）、`miscname_0x10425c.json`（`e6c8ce11…`）。
- QEMU 证据：`evidence/qemu/`（正例矩阵 transcript、dmesg_pos/pos2/neg、kprobe trace、
  memdump、devnodes、modules、CLI 输出、console 日志、SHA256SUMS.pos/pos2/neg）。
- R-08 镜像：`E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod\traffic_gen\`
  （源 + NOTES + 新 ko + patch 01/02 + SHA256SUMS）。
- 台账：CAMPAIGN `docs/campaign/ledger/results.jsonl` 以 flock 追加
  `XG040G-TRAFFICGEN-SETPORT-FIX`（行副本 `ledger_row.json`；行数 1570→1571，
  前 sha `1b1798fa…`，后 sha `ce8ddc5b…`；记录 `ledger_append.json`）。
- 状态：**PLANNED-BOOT87**（本修随 Boot #87 上板复核）。

--------------------------------------------------------------------------------

## 8. 关键 REA 证据索引

| 对象 | 地址/函数 | evidence_id |
|---|---|---|
| 官方 traffic_gen.ko | sha `432fc542…` | — |
| SET_PORT/grow/拒绝 | `traffic_gen_ioctl 0x101430` | `ev_3e25e328111471a411b10e63af2c6ea9fbf026345e29735213dbd3d42280a851` |
| 模块注册 misc | `init_module 0x1024f8` | `ev_ed389bb637c554980e47bf170507adbf121a569f9723b3a40110e0961ecc2882` |
| miscdevice 结构 | `0x103b18`（minor 0xff/name ptr 0x10425c/fops 0x103b68） | `ev_efbe812c919b4c7671a08ae90e49c521e7284d4c0dbed47ee3ad4b96d539aeda` |
| misc 名串 | `0x10425c = "traffic_gen"` | `ev_18558addeb973841faea1e1b828b30f9c3932caef6224c33bf4e5c7da0334e58` |
| 官方内核 Image | `Image726.elf` sha `2c79f464…`（devtmpfs 代码、最小 initramfs） | `work/kernel726/kcfg726.json`（config absent）+ strings |

--------------------------------------------------------------------------------

（本波未 commit；Boot #87 由主 agent 统一调度。）
