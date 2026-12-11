# C2 空闲 SUnreclaim 漂移表征（Boot #82，内核 #151，RAM-only）

- 日期：2026-12-11（CST，服务器本地时区 UTC+8）
- 板卡：XG-040G-MD（Airoha EN7581），管理 IP 192.168.50.136，Boot #82（内核 #151，RAM-only，FIT 0016cab3）
- 观测窗口：2026-12-11 09:27:00 – 10:37:00 CST，共 70.0 min（15 样本 × 300 s）
- 性质：只读观测（PON R5）。通道为 dbgsh 串口调试 shell（TCP 2222）；每次采样单独 `flock` 板锁，采样间隙不持锁（R-06 单飞）；未写板、未改配置、未重启。

## 0. 结论（TL;DR）

**判定：`still-leaking-steady`（当前阶段稳态泄漏）。**

- 70 min 内 SUnreclaim 116,876 → 166,484 kB，**+49,608 kB**；最小二乘斜率 **11.796 kB/s**（首末点 11.811 kB/s；约 41.5 MiB/h）。
- 14 个区间的速率 11.41–12.15 kB/s；前半均值 11.78、后半均值 11.84 kB/s；速率对区间序号趋势 +0.005 kB/s/区间（14 个区间合计约 +0.07 kB/s）→ **无减速、无平台化迹象**。
- MemAvailable 125,880 → 74,532 kB（−51,348 kB，−12.318 kB/s）。同期 SReclaimable 仅 +28 kB、Cached/Shmem 恒定 138,212 kB、VmallocUsed/Percpu 零变化 → MemAvailable 的损失几乎全部由**不可回收 slab 增长**解释（MemAvailable ≈ MemFree + SReclaimable − 约 5.8 MB 保留；Shmem 即 Cached，无 swap 可回收）。
- 与 conntrack 计数（17–19，首末均为 18）无相关（水平 r=0.03，增量 r=−0.23）；与 RX/TX（恒定后台流量 1.59/10.75 kB/s）无有意义相关。模块数恒定 65，无 crash/OOM（dmesg 字面 grep 的 1 为启动命令行误报，见 §6）。
- 历史对比：9 h 长周期均值仅 1.40 kB/s，而 (b) 09:01 → 窗口起点为 11.79 kB/s；Boot #79（traffic_gen 从未加载）9.47 kB/s；Boot #75 高水位（SUnreclaim≈249 MB）10.47 kB/s。**长时间尺度上漂移是分阶段（phasic）的；当前 70 min 处于线性稳定的活跃相，11.8 kB/s 位于历史残差带的高端。**
- **观测期间两条既有内存软门均已被动触发**：MemAvailable < 96 MiB 约 10:05，SUnreclaim 增量 > 32 MiB 约 10:13。观测结束后 10:41 复核：SUnreclaim 171,296 kB、MemAvailable 63,212 kB。
- **建议：立即启动 slab 根因波，不应继续仅被动观察。** 当前速率下约 12:00 CST 前后 MemAvailable 将逼近 Boot #75 的低水位（≈6.5 MB），存在 OOM 风险；而根因定位受内核配置限制（`/proc/slabinfo`、`/sys/kernel/slab` 不可用），应先做 QEMU 带统计核的单变量差分（S-5 QEMU-first），再上板。

## 1. 背景与先验数据点

| 数据点 | 时间/条件 | SUnreclaim | MemAvailable | 说明 |
|---|---|---|---|---|
| (a) Boot #82 会话结束 | 约 2026-12-11 00:05，uptime≈0.2 h | 45,664 kB | 211,224 kB | 干净基线 |
| (b) 当日上午 | 09:01，uptime 9:01 h，load 0.00 | 89,972 kB | 154,968 kB | 9 h 长周期均值 1.40 kB/s（按约 31,680 s 计） |
| (c) 开机短窗 | Boots #79/#81 开机后 | — | — | 短窗漂移约 9.5–15 kB/s |
| 历史先例 | Boot #79（traffic_gen 未加载） | 41,164→42,016 kB / 90 s | — | 9.47 kB/s 残差漂移 |
| 历史先例 | Boot #75 FINALACC idle60 | 248,316→248,944 kB / 60 s | 7,112→6,512 kB | 10.47 kB/s，高水位仍线性 |

关键先验事实（仅作对照，不属本报告归因）：Boot #77-P02 已证明 traffic_gen 的 skb_bin 机制会造成 +136 MB 级**阶跃**；而 Boot #79 在 traffic_gen 从未加载时仍存在 ~9.5 kB/s 残差漂移（台账 `XG040G-BOOT77-P02`、`XG040G-FINALACC-MEMLEAK`）。

## 2. 方法

- 采样命令（`board_cmd.txt`）单次 dbgsh 一次性采集：`/proc/meminfo` 关键行（MemTotal/MemFree/MemAvailable/Buffers/Cached/Slab/SReclaimable/SUnreclaim/KernelStack/PageTables/VmallocUsed/Percpu/Shmem/Dirty/Writeback）、`/proc/uptime`、`/proc/net/nf_conntrack` 行数、`/proc/net/nf_conntrack_expect` 行数、`/proc/modules` 行数、`dmesg | grep -c -E "Oops|BUG|panic"`、剔除启动命令行后的同一 grep（CRASH2）、`/proc/net/dev` 全接口 RX/TX 合计（awk 求和）、`/proc/net/sockstat`、`ps | wc -l`、`/proc/loadavg`、逐接口 `/proc/net/dev` 快照。
- 采样器（`sampler.py`）每 300 s 触发一次；每次探针：非阻塞 `flock` 重试（间隔 10 s，上限 240 s）→ 执行 dbgsh（超时 30 s）→ 立即释放锁 → 追加 `samples.tsv` 一行与 `raw_samples.log` 原始块。睡眠在锁外完成。
- 结果：15/15 样本全部 `end_ok=True`，0 次重试、0 次异常；采样耗时约 0.1 s/次。
- 文件：`samples.tsv`（主数据）、`raw_samples.log`（全量探针输出）、`analysis.json`（机器可读统计）、`sampler.py`/`board_cmd.txt`/`analyze.py`（可复现脚本）、`run_meta.txt`。

## 3. 结果

### 3.1 主时间序列

| timestamp (CST) | uptime_s | SUnreclaim_kB | MemAvailable_kB | Slab_kB | conntrack | RX_total_B | TX_total_B |
|---|---|---|---|---|---|---|---|
| 09:27:00 | 34744.17 | 116876 | 125880 | 121656 | 18 | 17094759 | 61093566 |
| 09:32:00 | 35044.17 | 120472 | 122728 | 125252 | 18 | 17569154 | 64321897 |
| 09:37:00 | 35344.17 | 123964 | 118880 | 128744 | 19 | 18042362 | 67548706 |
| 09:42:00 | 35644.17 | 127536 | 115524 | 132316 | 18 | 18521923 | 70768581 |
| 09:47:00 | 35944.17 | 131116 | 110992 | 135892 | 17 | 19001454 | 73996684 |
| 09:52:00 | 36244.17 | 134540 | 107876 | 139316 | 18 | 19476516 | 77214915 |
| 09:57:00 | 36544.17 | 138164 | 104212 | 142940 | 18 | 19957187 | 80442514 |
| 10:02:00 | 36844.17 | 141624 | 100764 | 146400 | 18 | 20432882 | 83670377 |
| 10:07:00 | 37144.18 | 145120 | 96512 | 149896 | 18 | 20902910 | 86898042 |
| 10:12:00 | 37444.18 | 148624 | 93308 | 153400 | 19 | 21379304 | 90125024 |
| 10:17:00 | 37744.17 | 152160 | 89084 | 156936 | 18 | 21850637 | 93352213 |
| 10:22:00 | 38044.17 | 155748 | 86056 | 160524 | 17 | 22330739 | 96571798 |
| 10:27:00 | 38344.17 | 159392 | 81952 | 164168 | 19 | 22816683 | 99808447 |
| 10:32:00 | 38644.17 | 163036 | 77692 | 167812 | 18 | 23296615 | 103030968 |
| 10:37:00 | 38944.17 | 166484 | 74532 | 171292 | 18 | 23774014 | 106260557 |

### 3.2 斜率与分项

- SUnreclaim：+49,608 kB / 4,200 s，LSQ **11.796 kB/s**，首末点 11.811 kB/s。
- 14 个区间速率：min 11.41、max 12.15、mean 11.81、median 11.91 kB/s；前半 11.78 / 后半 11.84 kB/s；趋势 +0.005 kB/s/区间（不显著）。
- Slab：121,656 → 171,292 kB（+49,636 kB，11.798 kB/s），增量与 SUnreclaim 同步（SReclaimable 仅 +28 kB）。
- MemAvailable：−51,348 kB（−12.318 kB/s）；MemFree：126,848 → 75,488 kB（−51,360 kB）；两者下降同步。
- 零变化/微小变化项：Cached=Shmem 恒为 138,212 kB；VmallocUsed 16,636 kB、Percpu 1,072 kB 不变；KernelStack +16 kB；PageTables +48 kB。
- 内存账目自洽：MemAvailable 损失（−51.3 MB）≈ SUnreclaim 增长（+49.6 MB），其余 1.7 MB 可由 SReclaimable/PageTables/KernelStack 及保留水位波动解释。

### 3.3 与 conntrack / 网络活动的相关性

- conntrack 行数 17–19（首末均 18，conntrack_expect 恒 0）；与 SUnreclaim 水平相关 r=0.026，与区间增量相关 r=−0.231 → **无相关**。
- RX 总量 +6,679,255 B（1.59 kB/s），TX 总量 +45,166,991 B（10.75 kB/s）；每区间流量几乎恒定（RX 470–486 kB/300 s，TX 3.22–3.24 MB/300 s）。RX 增量与 SUnreclaim 增量的 r=0.63 仅为约 ±1.7% 的微小流量波动与 4 kB 量化增量之间的偶然协方差，**不构成驱动证据**；TX 相关 r=0.19。
- 负载 0.00–0.10，进程数 194–198，sockstat 恒定（sockets used 139、TCP inuse 3、alloc 12），模块数恒定 65。综上：**窗口内漂移与 conntrack 数量、流量体积均无可用相关**，表现为一个与采样节奏无关的恒定速率过程。

### 3.4 历史对比与长时间尺度非平稳性

| 区间/条件 | 速率 |
|---|---|
| (a) 00:05 → (b) 09:01（约 8.8 h） | 1.40 kB/s（长周期均值） |
| (b) 09:01 → 窗口起点 09:27（2,282 s） | 11.79 kB/s |
| Boot #79 干净基线（traffic_gen 未加载） | 9.47 kB/s |
| Boot #75 FINALACC 高水位（SUnreclaim≈249 MB） | 10.47 kB/s |
| **本窗口 09:27–10:37（70 min）** | **11.80 kB/s（11.796 LSQ）** |

- 若 11.8 kB/s 自开机持续存在，9 h 后将增长约 418 MB，超出板卡内存——因此**小时尺度上漂移必然分阶段**，1.4 kB/s 是长周期平均而非瞬时速率。
- 在本窗口内，速率对 slab 水位（117→166 MB）与时间均无减速依赖；与 Boot #75（≈249 MB 时仍 ~10.5 kB/s）共同表明：**在当前量级下没有出现“接近平台”的自限迹象**。
- 5 min 粒度下未见阶跃，增长为平滑线性（每区间约 3.4–3.6 MB）；这与已知的 traffic_gen skb_bin “+136 MB 阶跃”机制形态不同（后者仍作为背景机制保留，非本报告归因）。

### 3.5 内存软门与观测后快照

既有内测内存门（`XG040G-BOOT77-P02`）：SUnreclaim 增量 > 32 MiB 或 MemAvailable < 96 MiB 即停止板测。本次为只读观测，未做处置，但两条软门在窗口内均被动触发：

- MemAvailable < 96 MiB（98,304 kB）：10:02 为 100,764、10:07 为 96,512 → 约 **10:05** 越过。
- SUnreclaim 增量 > 32 MiB（阈值 149,644 kB）：10:12 为 148,624、10:17 为 152,160 → 约 **10:13** 越过。
- 窗口末：SUnreclaim 增量 +48.4 MiB、MemAvailable 74,532 kB（72.8 MiB）。
- 观测后续快照（uptime 39,205.38 s，约 10:41）：SUnreclaim **171,296 kB**、MemAvailable **63,212 kB**、MemFree 64,012 kB、Slab 176,416 kB、SReclaimable 5,120 kB、Cached 138,216 kB；模块 65（列表中含 traffic_gen）；精化 crash 计数 0、OOM 关键字 0；dmesg 尾部为 `roscompat: flash unknown ioctl 0x4631`（非崩溃）。

## 4. 判定

**`still-leaking-steady`（当前阶段稳态泄漏），不是 decelerating/plateauing，也不是 effectively-stopped。**

依据：(1) 70 min 内斜率 11.8 kB/s，区间速率离散度很小（σ 约 0.24 kB/s），前后半均值几乎相同；(2) 速率不随水位（117–166 MB）或时间衰减；(3) MemAvailable 损失与 SUnreclaim 增长 1:1，无回收侧抵消；(4) conntrack/流量/负载均无相关，排除“采样活动或网络事件驱动”的简单解释（采样自身扰动经 conntrack 恒定验证为可忽略）。

边界：该判定严格限定于**当前 70 min 活跃相**。9 h 均值 1.4 kB/s 表明小时尺度存在低速率/静默阶段，故不能据此线性外推数小时；但当前相未显示任何自限趋势。

## 5. 建议

1. **启动 slab 根因波（NOW）**，不应继续仅被动观察：当前活跃相每 70 min 消耗 48.4 MiB 不可回收内存；若速率不变，约 12:00 CST 前后 MemAvailable 将逼近 Boot #75 的低水位（≈6.5 MB，见 `XG040G-FINALACC-MEMLEAK`），OOM 风险实质存在（Boot #75 曾在 6.5 MB 幸存，但已处边缘）。
2. 根因波的技术前提：当前内核配置下 `/proc/slabinfo` 与 `/sys/kernel/slab/*/objects` 均不可用，**无法做 per-cache 归因**。应先按 S-5（QEMU-first）构建带 slab 统计的核（如 CONFIG_SLUB_DEBUG/DEBUG_FS 或 slabinfo 支持），在 QEMU 做单变量差分（干净基线、traffic_gen 装载/卸载、各守护子集），再上板复核。
3. 所有后续板测保持既有内存门（MemAvailable < 96 MiB 或 SUnreclaim 增量 > 32 MiB 即停）；任何 traffic_gen 相关装载按 `XG040G-BOOT77-P02` 的 +129 MB/ring 预留。
4. 建议战役层面尽快评估一次 RAM-only 重启（本观测按只读授权未重启、未做任何处置；板卡保持 RUNNING Boot #82）。

## 6. 限制与诚实边界

- **无 per-cache 归因**：`/proc/slabinfo` 与 `/sys/kernel/slab` 在内核配置中不可用（已知限制，已在台账 `diag_absent` 记录）；本报告不做根因归因。
- 探针自身为每 5 min 一次 TCP 2222 会话，conntrack 恒定 17–19、sockstat 恒定，未观察到探针节奏在序列中引入台阶。
- 板卡为共享实验环境：观测期间台账新增的并发条目（TGKOM-GROW、IGMP-QUSER1-REA、ETHSTATS-S11）cleanup 均为“未上板/未改配置”，与窗口内恒定的后台 TX ~10.8 kB/s 无对应关系；后台流量来源未追查（超出只读表征范围）。
- `dmesg | grep -c -E "Oops|BUG|panic"` 恒为 1：匹配的是启动命令行中的 `panic=0 panic_on_warn=0`，属误报；剔除 `Kernel command line` 后 15/15 样本均为 0。OOM/alloc-failure 关键字亦为 0。
- 外推（约 12:00 CST 接近低水位）是在“速率恒定”假设下的量级估计，不是预测；速率的分相特性使其不确定。
- 板卡 guest `date` 为假时间（Nov 18），不使用；全部时间戳取自服务器 CST 与 `/proc/uptime`（uptime 连续、无跳变）。

## 7. 附录：文件与校验

本目录文件：`slab_drift_20261211.md`（本报告）、`samples.tsv`、`raw_samples.log`、`sampler_run.log`、`run_meta.txt`、`analysis.json`、`sampler.py`、`board_cmd.txt`、`analyze.py`、`DONE`、`SHA256SUMS`。

SHA256 见 `SHA256SUMS`。
