# C2-RC 空闲 SUnreclaim 漂移根因定位（Boot #82 / QEMU 全栈复现 + 一行修复验证）

- 日期：2026-12-11（CST，UTC+8）
- 板卡：XG-040G-MD（Airoha EN7581），Boot #82（内核 #151，RAM-only）
- 波次：C2-RC（slab 根因）；性质：QEMU 诊断波（板卡仅 1 次只读采样，无重启、无写板、无配置变更）
- 关联：`slab_drift_20261211.md`（XG040G-SLABDRIFT-001，70 分钟表征）、`XG040G-BOOT77-P02`（traffic_gen skb_bin 已修）
- 规则：S-5 QEMU-first、S-10/S-13（先证据后结论、负结论标注方法与覆盖）、R-01（官方二进制为准）
- **结论：QEMU 全栈已复现该泄漏；根因是 packet_hook 的 ETH_P_IP packet_type 处理函数 `packet_hook_rx()` 未消费 `deliver_skb()` 授予的 skb 引用，导致每个 IPv4 接收 skb 泄漏一对 skb 头（`skbuff_head_cache` 256 B + `skbuff_small_head` 704 B = 960 B）。一行 `consume_skb(skb)` 修复在 QEMU 中使同一 107 MB TCP 传输的 slab 增量从 +75.9 MB 归零。**

---

## 0. TL;DR

| 项 | 判定 |
|---|---|
| QEMU 全栈复现（内核 #150/#150-diag + 60+ 模块 + 官方用户态） | **复现（REPRODUCED）** |
| 泄漏缓存 | `skbuff_small_head`（objsz 704 B）与 `skbuff_head_cache`（objsz 256 B），每次泄漏各 +1 对象 |
| 泄漏粒度 | **每个进入 IPv4 协议栈的接收 skb 一个**（960 B/skb）；与发送字节数无关 |
| 根因 | `packet_hook_rx()`（ph_packet_type.func）不消费 `deliver_skb()` 给的引用 → `ip_rcv_core()` 的 `skb_share_check()` 视 skb 为 shared → `skb_clone()` 后 `consume_skb()` 只释放调用者引用，原 skb 以 users=1 悬空泄漏 |
| 板卡速率解释 | 管理口 eth4 RX 13.7 pkt/s × ~860 B/pkt ≈ 11.8 kB/s，与 70 分钟实测量级一致；9 h 均值 1.4 kB/s = 夜间管理活动低（分相性由此解释，非平台特有） |
| 修复验证（仅 QEMU） | 修复模块（sha `d0ab6a6b…`）下 107 MB TCP（+77,327 RX 包）SUnreclaim +72 kB（噪声）；70 MB TCP（+50,618 RX 包）SUnreclaim +64 kB；skbuff 两缓存 0 增长 |
| 官方二进制对照 | 官方 `packet_hook_rx` 0x101488 在 tap 后对 skb+0xdc（users）执行 refcount 递减（REA 语料 0x101488/0x101568 + 反汇编交叉核对）；5.6.3 `deliver_skb()` 无条件 `refcount_inc` → 处理函数必须释放该引用 |
| 板卡侧 | 本波未重启、未注入流量；仅 1 次只读采样（uptime 39,663 s，SUnreclaim 177,456 kB，MemAvailable 56,528 kB，与持续泄漏一致） |

---

## 1. 背景（既有事实，不重推）

`slab_drift_20261211.md`（sha256 `3966b2a3…`）在 Boot #82 上测得 70 min 内 SUnreclaim 116,876 → 166,484 kB（+49,608 kB，LSQ 11.796 kB/s），MemAvailable 1:1 下降，conntrack 恒定 17–19，负载 0.00，模块 65；同期 eth4（lan4，管理口）RX +57,620 包 / 6.30 MB，TX +98,385 包 / 44.89 MB。9 h 均值 1.40 kB/s 与当时 11.8 kB/s 的分相现象此前未获解释；`/proc/slabinfo`、`/sys/kernel/slab` 在板卡内核不可用，无法 per-cache 归因。

本波开始时（约 10:47 CST）一次只读 dbgsh 采样：uptime 39,662.98 s，**SUnreclaim 177,456 kB，MemAvailable 56,528 kB**（相对 09:27 起点 +60,580 kB / 4,918 s = 12.3 kB/s），确认板卡仍处活跃泄漏相。此后未再接触板卡。

---

## 2. 方法

### 2.1 QEMU 全栈实例（W-INTEG 配方沿用）

- 内核：`work/kernel149/build150/arch/arm64/boot/Image.gz`（sha256 `d1c0de6a…`，`#150`，6.18.60）。
- DTB：`/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb`（sha256 `7c1859f6…`）。
- initrd：`gapfix_integ_20261210_work/initrd/initrd-boot74-gapfix-test.cpio`（sha256 `503d75f4…`），含官方 RouterOS 用户态（`rdinit=/init`、`ros.elf=/nova/bin/loader`、`ros.bg=…`）与 60+ 模块加载列表；QEMU 参数、bootargs 与 W-INTEG 完全一致（`-M virt -cpu cortex-a53 -m 2048 -smp 2`，独立端口）。
- 实例：
  - **A（基线，unfixed）**：内核 #150；dbgsh 127.0.0.1:37192；10:52–11:12 采样 120 s/点。
  - **B（诊断，unfixed）**：新建诊断内核 `build150slabdiag`（#150 config + `CONFIG_SLUB_DEBUG=y` + `CONFIG_DEBUG_KMEMLEAK=y`，仅 QEMU 用，**绝不上板**）；`/proc/slabinfo` 与 debugfs kmemleak 可用；dbgsh 37292；采样 120 s/点 + 测试前后全量 slabinfo 快照。
  - **C（修复验证）**：同一诊断内核 + 重打包 initrd（仅替换真实文件 `ros/lib/modules/6.18.60/drivers/net/packet_hook.ko` 为一行修复模块）；dbgsh 37492。

### 2.2 流量差分（在 QEMU 内，可控且不影响板卡）

- 工具：guest 自带 `/usr/bin/iperf3`；host 端 127.0.0.1:5298/5299 自建 server（slirp 下 guest→10.0.2.2 可达 host 环回）。
- 用例：TCP 前向（guest→host，guest RX 纯 ACK 小包）、TCP 反向 `-R`（host→guest，guest RX 数据大包+GSO/GRO）、UDP 前向 1000 pps、TCP 限速 `-b 100K`（~100 pps，便于抓栈）。
- 观测：`/proc/meminfo`、`/proc/net/dev` 每接口包/字节、`/proc/slabinfo` 全量、debugfs kmemleak、ftrace kprobe（`kprobe_profile` 计数 + `stacktrace` trigger）。

### 2.3 官方二进制 REA（R-01）

- 目标：官方 RouterOS 7.26beta7 arm64 5.6.3 `packet_hook.ko`（sha256 `84ec3b4b…`），服务器端既有 REA/Ghidra 语料 + 反汇编交叉核对。
- 读取函数：0x101488 `packet_hook_rx`、0x101568/0x1014d4（引用计数递减/慢路径）、0x101148 `custom_packet_hook_rx`。
- 对照：vendor 5.6.3 `net/core/dev.c` 的 `deliver_skb()`/`deliver_ptype_list_skb()`（GPL 源码 `ros-work/linux-5.6.3`）。

---

## 3. 结果

### 3.1 基线 QEMU（unfixed #150）：空闲不显、流量即爆

| 时间 | uptime s | SUnreclaim kB | Slab kB | 说明 |
|---|---|---|---|---|
| 10:53:50 | 61.9 | 15,964 | 18,992 | 空载 |
| 11:05:50 | 781.9 | 16,068 | 19,108 | 空载 12 min，仅 +104 kB（~0.14 kB/s） |
| 11:07:50 | 901.9 | **140,788** | **143,828** | 期间执行 **5 s TCP（183 MB，`iperf Done`）**，+124.7 MB |
| 11:09:50 | 1,021.9 | 140,820 | 143,860 | 测试后恢复平静（+0.03 kB/s） |
| 11:11:50 | 1,141.9 | 140,924 | 143,964 | 同期 UDP 1000 pps 测试中，仅 +104 kB |

- 关键：泄漏只在 **RX 侧**发生。UDP 前向 120 s 发送 17.17 MB（~590 pps）/ 70k skb，SUnreclaim 仅 +104 kB；TCP 前向 183 MB 则 +124.7 MB。TCP 前向的 RX 是 59.5k 个纯 ACK 小包（avg 54 B），UDP 前向几乎无 RX。
- 修复前诊断实例（#150-diag）TCP 前向 82.2 MB / 5 s：SUnreclaim 25,320→101,192 kB（+75.87 MB），eth0 RX +59,471 包（TX +59,468 包），**泄漏 ≈ 1,276 B/RX 包**。
- TCP 反向 142 MB（host→guest）：RX +103,520 包（1500 B 级），skbuff 两缓存仅 +7,797/+8,144 对象、总计 +10.09 MB ≈ 7.9k 个 skb —— 与 GRO 合并后的 skb 数（约 8k）一致，即**按“进入 IP 栈的 skb”计，而不是按硬件包数**。

### 3.2 per-cache 归因（诊断内核 /proc/slabinfo 前后差分）

修复前（82.2 MB TCP 前向，59,471 RX 包）：

| cache | objsz | Δnum_objs | Δactive | Δslab B |
|---|---|---|---|---|
| `skbuff_small_head` | 704 | **+59,455** | +59,455 | +42,352,640 |
| `kmemleak_object` | 168 | +118,008 | +119,044 | +20,140,032（kmemleak 元数据，诊断内核特有） |
| `skbuff_head_cache` | 256 | **+59,472** | +59,472 | +15,224,832 |
| 其它 | — | ≤±30 | — | ≤32 kB |

- 两个 skb 缓存都恰好按 RX skb 数增长：**每个被泄漏的 skb = `skbuff_head_cache` 1 对象（256 B）+ `skbuff_small_head` 1 对象（704 B）= 960 B**。
- `kmemleak_object` +118,008 ≈ 2×59k 仅为 kmemleak 跟踪这两类分配产生的簿记（板卡无 kmemleak，不存在这一项）；诊断实例的 SUnreclaim 增量 75.87 MB ≈ 42.35+15.22+20.14 MB。
- 修复后同样差分（70 MB TCP，+50,618 RX 包）：`skbuff_small_head` **0 变化**（253→253），`skbuff_head_cache` 144→160（+16，噪声），SUnreclaim 25,492→25,556 kB（**+64 kB**，3 s 内 50k 包若泄漏应 +48 MB）。

### 3.3 调用栈证据（ftrace kprobe，unfixed 诊断实例，限速 TCP 100 pps）

`__skb_clone` kprobe + stacktrace，RX 路径样本：

```
__skb_clone
ip_rcv_core
ip_list_rcv
__netif_receive_skb_list_core
netif_receive_skb_list_internal
napi_complete_done
...
```

- `__skb_clone` 由 `ip_rcv_core()` 内联的 `skb_share_check()` 触发（源级：`net/ipv4/ip_input.c` 的 `skb_share_check(skb, GFP_ATOMIC)`；编译产物确含 `bl skb_clone`）——说明进入 `ip_rcv_core` 时 **skb->users != 1**。
- 同一低速率测试（3 s，eth0 RX +186 包，其中 IPv4 ~109）：
  - `packet_hook_rx`（ph_packet_type，ETH_P_IP）命中 **109** 次；
  - `rx_handler_do` / `tx_handler_do` 命中 **0**（packet_hook 的 raw hook 链在 QEMU 流量下未启用，排除该链路）；
  - `__netif_receive_skb_list_core` 命中 32（列表批处理路径）。
- 即：每个 IPv4 RX 包都会调用我们的 `packet_hook_rx`，而处理函数返回后 skb 处于 users=2，`ip_rcv_core` 只能 clone 后 `consume_skb` 调用者引用，原 skb 以 users=1 泄漏（head 与 data 均不释放）。

### 3.4 官方二进制对照（REA，5.6.3）

- 官方 `packet_hook_rx` @0x101488（REA 语料 + 反汇编）：`bl custom_packet_hook_rx` 后，对 `skb+0xdc`（users）执行原子递减（`ldadd … #-1`，慢路径 `refcount_warn_saturate`），随后返回；即**官方处理函数会释放 `deliver_skb()` 授予的引用**。
- vendor 5.6.3 `deliver_skb()`（GPL 源码）：
  ```c
  static inline int deliver_skb(...) { ...; refcount_inc(&skb->users); return pt_prev->func(...); }
  ```
  `deliver_ptype_list_skb()` 对“非最后一个”匹配 ptype 逐项 `deliver_skb()`，最后一个作为 `pt_prev` 由核心以原始引用调用。因此 **ptype 处理函数必须消费自己拿到的引用**。
- 我方 `packet_hook_rx()`（`work/fwdfast_kmod/packet_hook/main.c`）实现为：
  ```c
  fp_packet_hook_udp_tap(skb);
  return 0;          /* 未 consume_skb(skb)，未做任何引用平衡 */
  ```
  这是本移植相对官方语义的缺失。官方 tap 路径在 0x101148 还会对相关 UDP 包做 refcount inc/put（保护 tap 期间 skb），我方重建以拷贝实现、无需该 get/put；但**消费 `deliver_skb` 引用**这一步在官方是存在的，我方漏掉了。

### 3.5 修复验证（QEMU-only，一行补丁）

- 补丁（`evidence/fix_packet_hook_rx.consume_skb.patch`）：
  ```c
  fp_packet_hook_udp_tap(skb);
  consume_skb(skb);   /* 消费 deliver_skb() 给本 ptype 处理函数的引用 */
  return 0;
  ```
- 测试模块 / initrd：`fixtest/packet_hook/packet_hook.ko` sha256 `d0ab6a6b…`（vermagic `6.18.60 SMP mod_unload aarch64`）；重打包 initrd sha256 `3e9b984d…`（仅替换上述真实文件；5 个 packet_hook 路径中其余 4 个均为符号链接）。
- 结果（对比表）：

| 运行 | 传输 | RX 包增量 | SUnreclaim 增量 | skbuff_small_head | skbuff_head_cache |
|---|---|---|---|---|---|
| unfixed（诊断内核） | TCP 82.2 MB / 5 s | +59,471 | **+75.87 MB** | +59,455 | +59,472 |
| unfixed（基线 #150） | TCP 183 MB / 5 s | 未记包数 | **+124.7 MB** | 未采样（无 slabinfo） | — |
| **fixed（诊断内核）** | TCP 107 MB / 5 s | +77,327 | **+72 kB** | **0** | −48 |
| **fixed（诊断内核）** | TCP 70 MB / 3 s | +50,618 | **+64 kB** | **0** | +16（噪声） |

- 功能未回归：修复后 TCP 传输速率正常（177–196 Mbit/s），`iperf Done` 无重传错误；官方用户态与模块加载正常（64 模块，packet_hook 被 en7581_fp/xt_misc/switch 引用）。

---

## 4. 机理链（逐引用核算）

1. `dev_add_pack(&ph_packet_type)`（ETH_P_IP）把 packet_hook 的 ptype 插到 `ptype_base[IP]` 链首；`ip_packet_type`（`ip_rcv`）为链尾。
2. `__netif_receive_skb_core()` → `deliver_ptype_list_skb()`：对链首的 ph_packet_type 调 `deliver_skb()`，其中 `refcount_inc(&skb->users)`（1→2）后调用 `packet_hook_rx()`；链尾 `ip_packet_type` 被留给核心以原始引用调用。
3. 我方 `packet_hook_rx()` 返回，未 `consume_skb` → users 保持 2；核心随后调用 `ip_rcv()`（同一个 skb）。
4. `ip_rcv_core()` 的 `skb_share_check()` 见 users=2（shared）→ `skb_clone()` 复制一个 skb 给协议栈继续处理，同时对原 skb `consume_skb()`（2→1）。
5. clone 被 TCP 处理并最终释放；**原 skb（head+data，960 B）以 users=1 永久悬空**——每个 IPv4 RX skb 泄漏一份。
6. 官方实现（0x101488）在 tap 后对 users 做递减（2→1），`ip_rcv_core` 看到 users=1 不再 clone；引用链闭合。因此官方无此泄漏，我方移植有。

---

## 5. 与板卡数据的对账（解释全部既有观测）

- **速率**：板卡管理口 eth4 RX 13.72 pkt/s（57,620 包 / 4,200 s）；每 IPv4 RX skb 泄漏 960 B ⇒ 上限 13.2 kB/s。实测 11.80 kB/s（861 B/包，含少量非 IPv4/ARP/IGMP 与 GRO 合并），量级与斜率吻合（~90%）。
- **分相性**：9 h 均值 1.4 kB/s = 夜间管理流量低（≈1.5 IPv4 pps）；09:01 后实验波次活跃、SSH/dbgsh/WinBox 管理流量上升 → 11.8 kB/s；Boot #79（无 traffic_gen）9.47 kB/s、Boot #75 10.47 kB/s 均处于管理流量活跃相。**phase 行为由 RX 管理流量驱动，不需要“平台特有周期分配器”假设。**
- **conntrack 无关**：泄漏发生在 ptype 分发处，早于/独立于 conntrack 状态；conntrack 恒 17–19 与 r≈0.03 一致。
- **traffic_gen 无罪**：其 skb_bin 大泄漏是另一机制且已修；Boot #79 不装 traffic_gen 仍泄漏，因为 packet_hook 的 ptype 对每个 IPv4 RX 包都生效。
- **MemAvailable 1:1 下降**：skbuff_head_cache 与 skbuff_small_head 均为 `SLAB_ACCOUNT`? 实测为不可回收 slab（SUnreclaim），与板卡账目一致（SReclaimable 几乎不变）。
- **为何此前 QEMU 未复现**：QEMU 全栈空载时 IPv4 RX 仅 ~1 pps 以下（MNDP/RA 多为 IPv6），120 s 仅增数十 kB，淹没在 4 kB 粒度噪声中；一注入 TCP（RX ACK 洪流）即线性爆发。诊断波的空载 QEMU 序列同样只显示 ~0.1 kB/s 级残差。

---

## 6. 修复建议与后续

1. **正式修复（建议下一波执行，冻结模块按 S-1 流程）**：在 `packet_hook/main.c: packet_hook_rx()` 的 tap 之后消费 ptype 引用（`consume_skb(skb)`，或与官方等价的 refcount 递减/释放路径）。本波仅为 QEMU 验证补丁（fixtest，未改 canonical 源）。
2. **S-1 证据链**：本报告给出官方 0x101488 引用递减 + vendor 5.6.3 `deliver_skb` 无条件 inc 的证据；正式落地时应附 REA fresh evidence、豁免条目与可回退 patch，并跑 QEMU 回归矩阵：TCP 前/后向、MNDP/RoMON/DHCP tap（UDP 5678/20561/67/68）、IPv6、bridge2/PPPoE 路径，确认无二次释放/无 tap 丢失。
3. **板卡确认（可选，不必再建诊断核）**：RAM-only 起一次带修复 packet_hook 的 Boot（沿用既有内存门：MemAvailable < 96 MiB 或 SUnreclaim 增量 > 32 MiB 即停），复跑 70 min 空闲序列；预期 SUnreclaim 斜率降至 <0.5 kB/s（管理流量下的正常波动）。注意当前板卡仍 RUNNING Boot #82，MemAvailable 已 ~55 MB，任何上板波次应先评估重启窗口。
4. **建议顺带复核**：官方 `custom_packet_hook_rx`（0x101148）在 tap 期间的 get/put 与我方拷贝实现等价性；本波未发现该路径导致泄漏（QEMU 中 raw hook 链未启用，rx_handler_do 0 命中），但正式修复波可在 REA 契约中一并记录。

---

## 7. 限制与诚实边界（S-13）

- **复现环境**：QEMU `virt` + virtio-net；EN7581 的 QDMA/GSW/PON 数据面未参与。本泄漏发生在通用 IP 栈 ptype 层，与驱动无关；但**未**在 qemu 中验证 IPv6/PPPoE/bridge/硬件转发路径的残余（本波覆盖：IPv4 TCP 前向/反向、IPv4 UDP 前向、限速/高速两档）。
- **唯一性**：一行修复使 QEMU 中 skbuff 增量归零（0/50k 包），可判定该泄漏源已被消除；不排除板卡上还存在其他更小机制的残差（板卡 11.8 kB/s 与 960 B×13.7 pps 的 ~10% 差异未逐包解释）。
- **官方语义**：REA 语料的目标 sha 与板载 5.6.3 一致；0x101488 尾部递减与 0x101568/0x1014d4 的 free-on-zero 细节以反汇编交叉核对，但 Ghidra 对原子/refcount 内联的建模存在限制（语料 limitations 在案）；正式修复需 fresh REA 复核。
- **kmemleak 负结果**：kmemleak 仅报 34 个对象（多为 virtio 探测期 NAPI 缓存），未列出 59k 泄漏 skb——因为泄漏 skb 仍被引用/保守扫描漏报（**不能**据此否定泄漏；slabinfo 与 kprobe 是主证据）。此为本波方法边界。
- **板卡**：本波仅 1 次只读采样（10:47 前后），未重启、未注入、未改配置；未做板卡 per-cache 归因（内核无 slabinfo）。结论的板卡侧确认留给后续 RAM-only Boot。
- **QEMU 诊断内核**（SLUB_DEBUG+KMEMLEAK）仅用于诊断，已明确标注，绝不上板；其 kmemleak_object 元数据放大了 SUnreclaim 增量，已在归因中扣除（真实泄漏 = 两 skb 缓存之和 57.6 MB；其余 20.1 MB 为诊断开销）。

---

## 8. 附录：文件与校验

- 主文件：`slab_rootcause_20261211.md`（本报告）、`samples_qemu.tsv`、`raw_qemu.log`、`samples_diag.tsv`、`raw_diag.log`、`slabinfo/`（诊断实例 120 s 全量快照）、`slabpre_tcp.txt`/`slabpost_tcp.txt`（unfixed 前后全量 slabinfo）、`fix_slabpre.txt`/`fix_slabpost.txt`（fixed 前后全量）、`fix_test_out.txt`。
- 证据：`evidence/slab_cache_deltas.txt`、`evidence/evidence_clone_stacks.txt`（ip_rcv_core 调用栈）、`evidence/rea_official/`（0x101488/0x101568/0x1014d4/0x101148 反编译语料）、`evidence/vendor56_deliver_skb.txt`、`evidence/kernel618_*.txt`、`evidence/our_packet_hook_rx.txt`、`evidence/board_single_readonly_sample.txt`、三实例 console 日志。
- 修复件（QEMU-only）：`evidence/fix_packet_hook_rx.consume_skb.patch`、`fixtest/`（补丁源与构建产物）、`initrd-boot74-gapfix-fix.cpio`、`evidence/fix_artifacts.sha256`、`evidence/fix_module_build.txt`。
- 脚本：`sampler_qemu.py`、`sampler_diag.py`、`build_diag_kernel.sh`、`run_qemu_slabdiag.sh`、`run_qemu_slabfix.sh`、`build_fix_test.sh`、`replace_newc_entry.py`、`inspect_newc.py`、`summarize_diffs.py`、`gdbg.py`。
- SHA256 见 `SHA256SUMS`。
- 清理：本波创建的 3 个 QEMU 实例、2 个采样器、2 个 iperf3 server 均已停止并删除临时目录；未触碰其它波次的 QEMU（PID 905549）与既有 iperf3（5201）；板卡保持 Boot #82 RUNNING，未重启。
