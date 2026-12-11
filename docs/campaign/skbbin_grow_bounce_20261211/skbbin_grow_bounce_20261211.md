# packet_hook skb_bin 增长路径保真修复（S-1）— REA 顺序、QEMU 矩阵与 C3 残余闭环

- 日期：2026-12-11（CST）
- 波次：SKBBIN-GROW-BOUNCE（S-7 ①REA→②实现→③构建→④QEMU→⑤S-1 文书；⑤提交留给主 agent）
- 项目：XG-040G-MD（Airoha EN7581），内核 6.18.60 `#151` 树
- 关联：TGKOM-FIX（XG040G-TGKOM-REA / XG040G-TGKOM-FIX，Boot #81）遗留的 C3 残余项
- 规则：R-01（REA-first/官方二进制为准）、R-03/S-1（冻结模块证据+豁免+可回退）、R-07（服务器端 REA，objdump 仅作标注交叉核对）、R-08（Windows 镜像）、R-09（不推送）、S-5（QEMU 先验）、S-7（五步流水线）
- 交付语言：中文（S-2）
- 板卡：Home 波次无上板步骤；Boot #82 由主 agent 统一调度，本模块搭乘后续协调 Boot

---

## 0. 结论摘要

| 项 | 判定 | 关键证据 |
|---|---|---|
| 官方增长路径顺序（REA） | **已确认** | `skb_bin_update_max_len` 0x107d00：resize++ → 探测新类/不增则提前返回 → printk → **关闭其它已注册设备** → 写全局 max_len/mask → 每 CPU queue_work_on+flush_work（purge/重建）→ local_bh_disable → 释放 pending 缓冲 + local_bh_enable → **重新打开被关闭设备** → resize--；见 §2 指令级地址与 fresh evidence id |
| 实现 | **完成** | `packet_hook/skb_bin.c`：新增 resize 守卫/owner、重入 request/release 处理、按名解析 net_device 后 close/open、per-CPU work purge+类更新；+187/−13 行；导出符号零变化 |
| 构建 | **PASS** | `#151` symvers `d2af9a22…` 构建前后 0-diff；packet_hook.ko sha256 `7574042e…`，1,411,904 B，vermagic `6.18.60 SMP mod_unload aarch64` |
| QEMU (a) 两设备增长→对方 bounce | **PASS** | 9408/16448 两次增长各 close→STOP→open；open 回调读到 per-CPU 类 9024/16064（2 CPU） |
| QEMU (b) release+request 不增长→不 bounce | **PASS** | SET_PORT 9025 @ mtu 9010：release-first 后 request(9024) 早退，无 close/open；/proc/skbtest cycle 亦不 bounce，running=1 |
| QEMU (c) traffic_gen 大帧路径 | **PASS** | insmod 无 65920；按需增长 9408→16448；ALL_CTL 3 s = 600×9500 B；GET_COUNTERS/GET_STATS 一致 |
| QEMU (d) 负对照（Boot #81 packet_hook fd41b219） | **PASS** | 同样两次增长但 CLOSE=0/OPEN=0/STOP=0，per-CPU 类保持 0 → bounce 确由本波增量产生 |
| S-1 回退 | **PASS** | `03_packet_hook_skb_bin_grow_bounce.patch`；`git apply -R` 往返 8f79a8c6→001dce89→8f79a8c6 字节一致 |
| 冻结豁免 | **已登记** | `skbbin_grow_bounce_20261211_exemptions.yaml` 条目 `PH-SKB-BIN-GROW-BOUNCE`（承接并关闭 TGKOM-FIX `PH-SKB-BIN-RELEASE` 的残余第 3 条；tolerant-not-BUG_ON 偏差保留在案） |
| R-08 镜像 | **完成** | Windows `fwdfast_kmod\packet_hook\` 已用 post-wave 源覆盖（无构建产物） |
| 台账 | **已追加** | `git/opros_build/docs/campaign/ledger/results.jsonl` 行 `XG040G-TGKOM-GROW` |

**总判**：TGKOM-FIX 明确遗留的“增长时 close/open 其它注册设备 + per-CPU purge/重建”已按官方二进制顺序实现并通过 QEMU 全矩阵；release/duplicate/unknown 的既有宽容行为原样保留；未改导出符号、配置或其它模块。

---

## 1. 残余项回顾（TGKOM-FIX）

`trafficgen_skbbin_fix_20261210.md` §3.2 偏差第 3 条：

> 增长时 close/open 其它设备 + per-CPU purge/重建未复刻（本移植无池，列为残余）

REA 契约 `REA_SKB_BIN_CONTRACT.md` 已概括该语义，但语料在 `skb_bin_update_max_len` 尾部把打开阶段折叠成 `FUN_00108710`/`FUN_00107f90`，未给出可直接落码的顺序。本波按 S-7 ①先做 fresh REA 复核，再实现。

---

## 2. REA 复核（服务器端 fresh pass，R-07）

- 目标：`work/rootfs/lib/modules/5.6.3/drivers/net/packet_hook.ko`（官方 7.26beta7 arm64 5.6.3），sha256 `84ec3b4b4437d97240d80beba73a12ac8793f9b2063f0ae41960963b6ff83111`
- 工具：服务器端 REA 6.10.1 + Ghidra 12.2 + JDK25 + node 26（ax3lab 预置 profile）；`rea function … --json --snapshot`
- 本波 fresh evidence：

| 地址/函数 | evidence id |
|---|---|
| 0x107d00 `skb_bin_update_max_len` | `ev_e4f88b5f702ed1015304b0be3d726b84e1fcd932cfdca1f9781ab540a82b176a` |
| 0x108710 `FUN_00108710`（增长尾部包装/尾调用） | `ev_c6619b0ee9e8506b3bb0c9cb71b097af1fefdde67c36d1166b9421457afe3404` |
| 0x107f90 `FUN_00107f90`（pending 释放 + open 循环延续） | `ev_17bc57d5a25f40063f8d5f3163cf6fae54e29603c9458ab112a4f1ab8d1e03a4` |
| 0x107ef4（REA 判定归属 0x107d00 非连续体） | `ev_cb026720f26eb7b80efda2de963706fece41562f8c893fddf1b403625accd285` |
| 0x1082a0 `skb_bin_update_max_len_cpu` | `ev_a02e846e8c7eb9539a8a59167741bb944fb6ea0ad86fd7073ff9b52861c60961` |
| 0x1081f0 `skb_bin_purge_cpu` | `ev_9d160ae078243d2680a130c17381b45c53889bcb74433ced40716481ea17b453` |

语料副本：`rea/packet_hook_0x107d00.fresh.corpus.c`、`packet_hook_0x1082a0.fresh.corpus.c`、`packet_hook_0x1081f0.fresh.corpus.c`、`packet_hook_0x107d00.fresh.asm.txt`、`f0x108710.json`、`f0x107f90.json`。

### 2.1 指令级顺序（REA assembly；地址均为官方 .ko 虚拟地址）

| 步 | 动作 | 指令证据 |
|---|---|---|
| 1 | resize 守卫 `DAT_0011c7b8++`（进入即加，早退也减） | 0x107d2c–0x107d34 `ldr/add/str [x25]`；0x107da4–0x107dac 早退路径 `sub/str` |
| 2 | 探测新类；**新帧容量不大于当前类 → 提前返回**（不 close/不重建/不 open） | 0x107d98 `ldr w1,[x25,#0x208]`；0x107d9c `cmp w1,w27`；0x107da0 `b.cc 0x107dcc`（严格小于才增长）；0x107da4 resize--；0x107dc8 `ret` |
| 3 | 打印 `%u->%u` | 0x107dcc `ldr x0,0x107fd8` + printk |
| 4 | **先关闭所有其它已注册设备**（跳过 requester param_1） | 0x107dd0 表尾 `x19+0x200`；0x107de0 循环取槽；0x107de4 `cmp x26,#0` / 0x107de8 `ccmp x22,x26,#4,ne`（跳过 requester x22）；0x107df0–0x107df8 printk `"close %s"`；**0x107e00 `bl dev_close`**；0x107e04–0x107e0c 游标步进/`b.ne` |
| 5 | 写全局 max_len；2 的幂校验；写 mask | **0x107e10 `str w27,[x25,#0x208]`**（max_len）；0x107e18–0x107eb8 校验（非 2 的幂 printk+`brk 0x800`）；0x107e24 `str x20,[x25,#0x210]`（mask=ksize−1） |
| 6 | 每在线 CPU：INIT_WORK + queue_work_on | 0x107e28–0x107e3c 循环；0x107f98–0x107fc4 工作体（`INIT_WORK` 字段、0x107fc0 `bl queue_work_on`）；0x107fc4 `b 0x107e3c` |
| 7 | 每在线 CPU：flush_work（**purge/重建至此完成**） | 0x107e44 `cpumask_next`；<br>0x107e58–0x107e88；**0x107e84 `bl flush_work`**；0x107e88 `b` |
| 8 | local_bh_disable | 0x107ebc–0x107ec8（`sp_el0+0x10 += 0x200`） |
| 9 | 尾调用 `FUN_00108710(0, sp_el0, 1, &state+0x218)` → `FUN_00107f90`：<br>a) 自旋锁 + 释放 pending free 列表（count @state+0x21c，数组 @state+0x220）<br>b) local_bh_enable<br>c) **重新打开第 4 步关闭的设备**（printk `"open %s"` + dev_open，跳过 requester）<br>d) resize-- 并返回 | 0x107f80–0x107f8c `b 0x108710`；<br>0x107ef4–0x107f38（锁 0x11c9d0=state+0x218、kfree 循环、解锁）；<br>0x107f44 `bl __local_bh_enable_ip`；<br>**0x107f48–0x107f78 open 循环，0x107f6c `bl dev_open`**；0x107f7c `b 0x107da4`（resize--/ret） |

work 函数 0x1082a0 顺序：`FUN_00107cc0`（IRQ save）→ **`skb_bin_purge_cpu` 0x1081f0**（`skb_queue_purge` + 数组逐项 kfree、count 清零）→ **`per_cpu_skb_bin+0x2034 = DAT_0011c9c0`（全局 max_len）** → IRQ restore。

### 2.2 结论

官方顺序是明确的 **close → set class → per-CPU rebuild(flush 完成后才继续) → pending-free flush → open**，**不是** close-then-open-then-rebuild。open 循环在 flush_work 之后执行，因此 ndo_open 中新分配的 RX 缓冲必然使用新类；这正是该 bounce 的功能意义（en7581 QDMA 逐槽缓冲在新类上重建）。

一处实现细节：官方在 rebuild 与 open 之间还会清空自己的全局 pending free 列表（0x107ef4 块，state+0x218 自旋锁）。本移植 `skb_bin_free_buffer()` 是直接 `kfree()`，不存在该延迟释放列表，故该步在移植中为等价空操作（报告 §7 偏差）。

---

## 3. 实现（packet_hook/skb_bin.c，+187/−13）

基准：`work/fwdfast_kmod/packet_hook/skb_bin.c` sha256 `8f79a8c62f738ea2a98baee7a30391daaaacae87d34149c3a6cbe24404da7a8a`（TGKOM-FIX 后、Boot #81 模块同源）。
修订后：sha256 `001dce89282a6f2b1b7148cead10e8817d36541d073593f190138c695319cf9e`（318→492 行）。

新增/修改要点：

1. **resize 守卫** `skb_bin_resize`（对应官方 `DAT_0011c7b8`）+ `skb_bin_resize_owner`（本移植用互斥锁串行化，需记录持锁者以区分递归调用）。
2. **`skb_bin_grow_locked()`**：严格按 §2.1 顺序：
   - 置守卫并打印新类（打印在 close 之前，与官方 `%u->%u` 位置一致）；
   - 遍历 32 槽，跳过 requester 与空槽；`dev_get_by_name(&init_net, name)` 解析后 `dev_close()`，保留引用；
   - 写 `skb_bin_max_len` 与 `skb_bin_state.max_len`（mask 固定 0x7ff，见偏差）；
   - 每在线 CPU `INIT_WORK` + `queue_work_on`，随后逐 CPU `flush_work`；
   - 按关闭顺序 `dev_open(dev, NULL)` 并 `dev_put()`；
   - 清守卫。
3. **per-CPU 重建 worker** `skb_bin_update_max_len_cpu`：`local_irq_save` → `skb_bin_purge_pcpu()`（清 `per_cpu_skb_bin.count/free[]`）→ `per_cpu_skb_bin.max_len = skb_bin_state.max_len` → `local_irq_restore`。与官方 0x1082a0/0x1081f0 语义一致；本移植的 per-CPU 池仅 ABI 消费者（alder_eth 参考）会填，EN7581 消费 `skb_bin_alloc_buffer()`，但类字段仍按官方更新。
4. **重入路径**（关键，避免死锁并复刻官方守卫语义）：
   - `skb_bin_request()` 在取互斥锁前检查“当前任务是否 resize owner”：是则按官方“resize 中同尺寸静默返回”处理；不同尺寸仅记录并更新槽（官方 BUG_ON，本移植保留宽容策略）。
   - `skb_bin_release()` 在 resize 中直接返回（官方 0x108140 首行语义）。这保证 dev_close 触发的 ndo_stop→release **不会清掉正在被重开的槽**，dev_open 触发的 ndo_open→request 同尺寸静默返回。
   - 非 owner 的并发调用者在互斥锁上等待，grow 完成后按正常路径处理。
5. release/duplicate/unknown 的既有 TGKOM-FIX 行为、增长数学（`round_up(len+0x180,64)`）、日志格式（`skb_bin: max frame length %u`）均未改动。

调用上下文：`dev_close()/dev_open()` 需要 RTNL；本树全部 request 站点（en7581 `ndo_open`/`ndo_stop`/`ndo_change_l2mtu` 与 traffic_gen SET_PORT 的 `rtnl_lock()` 区）均持有 RTNL，故实现与官方一致，不在 skb_bin 内部重复加锁。

---

## 4. 构建（#151）

- 工具链：`openwrt-ppe-nss … gcc-14.4.0 musl`；内核源 `work/kernel149/linux-6.18.60-151-src` + `O=work/kernel149/build151`。
- 构建卫生：构建前备份 `build151/Module.symvers`（sha256 `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530`）；单模块 modpost 后 **0-diff，未发生改写**（已做 cmp 校验；若改写会立即恢复）。
- 模块在独立 scratch 目录 `buildmod/packet_hook/` 构建，不污染共享模块目录与其它模块。

| 项 | 值 |
|---|---|
| packet_hook.ko sha256 | `7574042e850f71d0c458bf5188157dc824f5011ac6e6055e18c4e6b3bf557f2e` |
| 大小 | 1,411,904 B |
| vermagic | `6.18.60 SMP mod_unload aarch64` |
| license | GPL |
| 导出符号 | 与 #151 基线 `9f697dab…` **完全相同（65 个 `__ksymtab_*`）** |
| 源文件 | `skb_bin.c` `001dce89…`；其余模块源未改 |

说明：同源 pristine 对照在相同构建目录下产出 1,393,080 B（与 #151 基线 .ko 1,389,320 B 的差为 DWARF 编译路径长度），本波新增约 22.6 KB 全部来自新函数/调试信息；无新增 section 或导出。

---

## 5. QEMU 矩阵（S-5；自有实例，已退出）

- 内核：`build151/arch/arm64/boot/Image.gz` sha256 `f2bfb3954bd9143f6417cc95068a4f6119e0d91b3dbaa6fb2a98cd2fd41c3063`（17,089,046 B）
- DTB：`/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb`（sha256 `7c1859f6…`）；QEMU 8.2.2 aarch64 virt，`-cpu cortex-a53 -m 2048 -smp 2`，`host_mtu=16000`
- 测试件：`skbbin_bounce_test.ko`（dummy netdev `sktest0`，ndo_open 中 `skb_bin_request(name,1500)` 并打印每 CPU `per_cpu_skb_bin.max_len`；ndo_stop 打印 STOP 并 release；/proc/skbtest 写 `cycle` 触发 release+request 同尺寸）；`skbtest_drv`（SET_GLOBAL/SET_PORT/ALL_CTL/GET_COUNTERS/GET_STATS）
- initrd：new `13e513c6…`、old `3407574c…`；日志 `console_new.log` / `console_old.log`

| # | 用例 | 期望 | 实测 | 判定 |
|---|---|---|---|---|
| (a1) | sktest0 已注册；SET_PORT 4000 @ mtu 9000 | 增长到 9408；关闭/重开 sktest0；open 时 per-CPU 已为新类 | dmesg 顺序：`max frame length 9408` → `close sktest0` → `sktest0: STOP` → `open sktest0` → `OPEN running=1` → `PCPU-open cpu0/1 bin_max_len=9024` | PASS |
| (b) | SET_PORT 9025 @ mtu 9010（release+request 9024，不增长） | 早退路径：无 close/open；帧仍超限按官方 -EINVAL | `bigger dummy mtu 9010` + `too big packet for eth0`；`SET_PORT_B_RC=-1 errno=22`；该区间 **无** close/open/STOP 行 | PASS |
| (b2) | `echo cycle > /proc/skbtest`（release+request 1500，不增长） | 不 bounce，设备保持 up | `sktest0: CYCLE release+request 1500 running=1`；per-CPU 仍 16064；无 close/open | PASS |
| (a2) | SET_PORT 9500 @ mtu 16000 | 增长到 16448；再次 bounce；open 时 per-CPU=16064 | `max frame length 16448` → close → STOP → open → `PCPU-open cpu0/1 bin_max_len=16064` | PASS |
| (c) | insmod 与流测试 | insmod 无 65920；按需增长；600×9500 B | `PRE_65920=0`；`COUNT_GROW_9408=1`、`COUNT_GROW_16448=1`；`COUNTERS_RC=0 NCPU=2 PKTS=600 BYTES=5700000`；`STATS_RC=0 ST_PKTS=600 ST_BYTES=5700000` | PASS |
| (a) 计数 | 两次增长两次 bounce | CLOSE=2/OPEN=2/STOP=2；OPENLINES=3（初始+2 次重开） | `COUNT_CLOSE=2`、`COUNT_OPEN=2`、`COUNT_STOP=2`、`COUNT_OPENLINES=3`、`COUNT_CYCLE=1`、`COUNT_PCPU_9024=2`、`COUNT_PCPU_16064=4` | PASS |
| (d) 负对照 | Boot #81 packet_hook `fd41b219…` + 同一 traffic_gen/测试件 | 同样两次增长，但无 bounce、per-CPU 不更新 | 9408/16448 各 1 次；`COUNT_CLOSE=0`、`COUNT_OPEN=0`、`COUNT_STOP=0`、`COUNT_OPENLINES=1`、`COUNT_PCPU_9024=0`、`COUNT_PCPU_16064=0`；cycle 仍 running=1 | PASS |

- 崩溃扫描：两份日志 `grep -E "Call trace|BUG:|Oops|panic"` 唯一命中均为内核命令行 `panic=-1`（假阳性），真实崩溃 0。
- 关键证明：open 回调（由 dev_open 在 flush_work 之后同步调用）读到的 `per_cpu_skb_bin.max_len` 已是新类（9024/16064），与官方“rebuild 完成后再 open”的顺序一致；负对照中该值保持 0，证明 bounce 与 per-CPU 重建确由本波实现产生。

证据：`qemu/console_new.log`（sha256 `0b5f80c8…`）、`qemu/console_old.log`（`cab00e5a…`）、`initrd-grow-new.cpio`、`initrd-grow-old.cpio`、`rootfs_new/`、`rootfs_old/`、`skbtest_drv.c`、`run_skbgrow_qemu.sh`、`SHA256SUMS`。

---

## 6. S-1 文书

### 6.1 补丁与回退

| 文件 | 规模 | sha256 |
|---|---|---|
| `patches/03_packet_hook_skb_bin_grow_bounce.patch` | +187/−13，278 行 | `34838f6216b8b4b97bbc026bb4264be8b2ab797e188e8f2f1e16d402493fc33a` |

补丁路径前缀为 `a/modules/packet_hook/skb_bin.c`（与 `opros_fwdfast` 仓库布局一致）。应用方式：仓库根 `git apply -p1`；或 `work/fwdfast_kmod/` 下 `git apply -p2`。

回退往返（`git apply` 与 `git apply -R`，字节校验）：

| 原始 sha256 | 应用后 sha256 | 反向还原 sha256 | 结论 |
|---|---|---|---|
| `8f79a8c62f738ea2a98baee7a30391daaaacae87d34149c3a6cbe24404da7a8a` | `001dce89282a6f2b1b7148cead10e8817d36541d073593f190138c695319cf9e` | `8f79a8c62f738ea2a98baee7a30391daaaacae87d34149c3a6cbe24404da7a8a` | 往返一致 |

补丁已应用到 `git/opros_fwdfast/modules/packet_hook/skb_bin.c`（工作树修改，**未提交**）与 `work/fwdfast_kmod/packet_hook/skb_bin.c`，两者与构建所用 scratch 源三者哈希一致（`001dce89…`）。

### 6.2 冻结豁免条目

文件：`skbbin_grow_bounce_20261211_exemptions.yaml`，条目 `PH-SKB-BIN-GROW-BOUNCE`：

- 理由：官方 0x107d00/0x1082a0/0x1081f0 增长路径顺序；引用 fresh evidence id 与函数地址；
- 影响面：仅 `packet_hook/skb_bin.c` 内部注册表/增长路径；导出符号、`skb_bin_state` ABI、增长数学、日志不变；
- 验证：本报告 QEMU (a)(b)(c)(d) + 构建哈希；
- 回退：patch 03；
- 偏差：TGKOM-FIX 的 tolerant-not-BUG_ON（重复 request/未知 release）**保留在案**；新增并记录：name-only 请求（traffic_gen）无 net_device 可 bounce 故跳过、mask 固定 0x7ff、无全局 pending-free 列表（官方该步在本移植为空操作）、per-CPU `sk_buff` 队列清理无对应物（本移植该结构仅 free[]/count）。

寄存器更新：本条目显式“承接并关闭”`PH-SKB-BIN-RELEASE` 偏差第 3 条（增长 bounce 残余）；原条目其余偏差继续有效。

---

## 7. 残余与偏差（如实登记）

1. **name-only 注册**：`traffic_gen` 以字符串注册（无 net_device），增长时无法 `dev_close/open`；官方遇此会把它当 net_device 解引用（厂商隐患），本移植按名字解析失败即跳过。保留 TGKOM-FIX 的声明式偏差。
2. **mask 固定 0x7ff**：官方 mask=ksize−1；本移植为兼容多类存活缓冲（尤其 traffic_gen 的不可 bounce 缓冲）继续固定最小粒度。增长 bounce 后旧类缓冲应已随 ndo_stop 释放，但固定 mask 对所有情形都安全。
3. **pending free 列表**：官方在 rebuild 与 open 之间清空自己的延迟释放列表（state+0x218 锁）；本移植 `skb_bin_free_buffer()` 直接 `kfree()`，无该列表，等价空操作。
4. **per-CPU `sk_buff` 队列**：官方 `skb_bin_purge_cpu` 先 `skb_queue_purge` 再清缓冲数组；本移植 `skb_bin_pcpu` 只有 `free[]/count/max_len`（无队列生产者），故只执行缓冲数组清理与类更新。
5. **RTNL 前提**：`dev_close()/dev_open()` 需要 RTNL；本树全部 request 站点已持有。若未来新增非 RTNL 调用点，必须在调用前加 RTNL，否则仅触发内核 ASSERT（lockdep），不会自动加锁。
6. **上板验证**：本波无上板步骤。板上 en7581 的 `ndo_open` 在 bounce 中会重新 `skb_bin_request(dev->name, l2mtu+headroom)`（同尺寸→静默）并重建 QDMA 环，属后续协调 Boot 的观察点。

---

## 8. 产物清单

| 路径（相对本波目录） | sha256 |
|---|---|
| `skbbin_grow_bounce_20261211.md` | 见 `.sha256` |
| `skbbin_grow_bounce_20261211_exemptions.yaml` | 见 `SHA256SUMS` |
| `patches/03_packet_hook_skb_bin_grow_bounce.patch` | `34838f62…` |
| `buildmod/packet_hook/packet_hook.ko` | `7574042e…` |
| `build/build_packet_hook.log`、`build_packet_hook_pristine.log`、`build_testmod.log` | `SHA256SUMS` |
| `build/Module.symvers.build151.pre` | `d2af9a22…` |
| `qemu/console_new.log`、`console_old.log`、`initrd-grow-*.cpio`、`skbtest_drv` | `SHA256SUMS` |
| `testmod/skbbin_bounce_test.c`、`skbbin_bounce_test.ko` | `SHA256SUMS` |
| `rea/f0x107d00.json`、`f0x107f90.json`、`f0x108710.json`、`f0x1082a0.json`、`f0x1081f0.json`、`*.fresh.corpus.c`、`*.fresh.asm.txt` | `SHA256SUMS` |
| `src_orig/skb_bin.c.orig`（`8f79a8c6…`） | `SHA256SUMS` |
