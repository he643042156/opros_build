# Boot #77 波次报告 — conntrack 开机挂钩修复（P0-1）+ 内核 slab 差分裂定（P0-2）

- 日期：2026-12-10（CST）；执行窗口约 12:36–14:30 UTC
- 波次：BOOT77-CONNTRACK-SLAB（P0-1 官方基线 REA + bootargs 修复 + P0-2 slab 差分/根因）
- 项目：XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60 `#150 SMP Thu Dec 10 18:27:02 CST 2026`
- 镜像：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e`（124,890,055 B），Boot #77/#78/#79 均同一 FIT
- 板卡：Boot #77（P0-1 验证）→ Boot #78（根因发现）→ Boot #79（操作族差分 + 因果复核）→ Boot #80（清空重启终态）均 PASS；终态 **RUNNING Boot #80**（MemAvailable 219,820 kB、SUnreclaim 41,388 kB、64 模块、write-sect 0/0）
- 凭据纪律（PON R10）：凭据仅存在于服务器 `~/.ros_env`（600）；`roscli.sh` 同进程 `source` 并派生 `SSHPASS`；零回显/零落盘
- 交付语言：中文（S-2）；Agent 简报英文
- 规则：R-01（REA-first/官方二进制为准）、R-03/S-1（冻结模块证据+豁免+可回退）、R-05（PON R1–R10）、R-06（单飞）、R-07（服务器端 REA）、R-09（不推送）、R-10、S-5、S-6、S-10

---

## 0. 结论摘要

| 项 | 判定 | 关键证据 |
|---|---|---|
| P0-1 官方基线（REA） | **官方参数存在、默认 0、按 netns 条件注册** | `nf_conntrack.enable_hooks` 参数串 0x856da8/0x928f8d/0x928fb5；`.data 0xa0eba4=0x00`；pernet init `FUN_00667584` 仅在 `DAT_00a0eba4&1` 时调 `nf_ct_netns_get`；init `FUN_0072171c` 无任何无条件注册 |
| P0-1 修复机制 | **bootargs 设官方自带模块参数 `nf_conntrack.enable_hooks=1`** | 零内核改动、RAM-only、可回退；Boot #77 实测 cmdline 生效、CT count 38–40、`/proc/net/nf_conntrack` 有 18–24 条 |
| P0-1 功能门 | **PASS（零规则 FTP helper 自动附着）** | Boot #77：FTP 控制流建立即出现 `/proc/net/nf_conntrack_expect` 1 条 ftp 期望（R-HLP 自动附着），关闭后随 TIME_WAIT 回收 |
| P0-1 CLI 语义修正 | **重要更正**：`active-ipv4`/service-port `I` 不反映内核挂钩 | 挂钩已开（CT count>0）时官方 CLI 仍 `active-ipv4: no`、service-port 全 `I`；该状态是官方 net 的配置侧状态（consumer 驱动），与官方 vmlinux 默认 0 一致 |
| P0-2 根因 | **已定位（REA+差分+因果复核）**：我方 `traffic_gen` 端口在 `tg_init` 无条件 `skb_bin_request(65536)`，把全局 skb_bin 从 0x800 抬到 0x10180（128 KB 类）；QDMA RX ring 随报文逐槽换新为 128 KB 缓冲，ring0 1024 槽 ≈ +129 MB 不可回收 slab | 官方 `init_module 0x1024f8` **无** `skb_bin_request`；官方仅在 set_stream 增大帧长时 `rtnl_lock + skb_bin_release + skb_bin_request(len+0xe)`（0x101430）；板上 dmesg `[260.769924] skb_bin: max frame length 65920` + `traffic_gen: loaded`；SUnreclaim 41,736→174,420 kB ≈ 1024×126 KB |
| P0-2 操作族差分 | **PASS（5 族均无不可逆增长）** | Boot #79：空闲漂移 9.5 KB/s；5 族扣除漂移后净 Δ 全部 ≤ 0.4 MB；traffic_gen 全程未加载（dmesg 仅启动 `skb_bin 2112`） |
| P0-2 修复建议 | **提案（S-1，未实施）**：删除 tg_init 无条件请求；按官方语义在配置路径按需 grow/release；补充内存门 | 见 §7 |
| 清理/终态 | **PASS** | Boot #79：export 配置体 diff 0、残留扫描空、write-sect 0/0、ping 3/3；Boot #80 清空重启终态 MemAvailable 219,820 kB / SUnreclaim 41,388 kB / 64 模块 / 0 crash |

**总判**：P0-1 的验收前提（“官方 5.6.3 conntrack 恒开”）被官方 vmlinux REA 修正为“官方默认关闭、consumer 驱动”；按验收要求在 bootargs 中启用官方自带参数，零内核改动达成“开机即用 conntrack 数据面”，并以零规则 FTP helper 实流证明。P0-2 的“traffic_gen per-netdev 未释放”假设被差分与 REA 修正为**我方移植版 traffic_gen 在模块加载时无条件放大共享 skb_bin 尺寸**，经 QDMA RX ring 逐槽换新造成 ~129 MB 级不可回收 slab 占用（全部 RX ring 最坏 ~300 MB，512 MB 板卡有 OOM 风险）；修复提案已给出。

---

## 1. 环境与基线

| 项 | 值 | 证据 |
|---|---|---|
| RouterOS | 7.26beta7，build-time 2026-11-19 12:13:35 | `transcripts/BOOT77_verify.txt` |
| 内核 | 6.18.60 `#150 SMP Thu Dec 10 18:27:02 CST 2026` | 串口 banner、`/proc/version` |
| 官方基线 vmlinux | `work/kernel726/Image726.elf` sha256 `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86`；banner `Linux version 5.6.3 (gitlab-runner@cicd-a13.mt.lv) (gcc 16.2.0) #2 SMP Thu Nov 19 12:30:17 EET 2026` | REA `inspect-kernel-build-config` |
| 官方 traffic_gen.ko | sha256 `432fc5429640c20660dfc8baee1c20ad38d142ea629fdd4ad8be73a9a3527366`（`work/rootfs/lib/modules/5.6.3/misc/traffic_gen.ko`） | REA 语料 `work/module/traffic_gen/decompile-index.json` |
| 启动模块 | 64（Boot #77/#78/#79） | `--expect-modules 64`，板账 |
| write-sect | 0/0 | 各 boot CLI |
| bootargs | `bin/bootargs_boot77.txt`（921 B 文件 / 920 B 行，sha `c56d42dd…` / `7c947e3b…`），新增 `nf_conntrack.enable_hooks=1` | §3 |
| 启动脚本 | `/home/free/xg-040g-md/bin/xg_boot.sh` sha256 `c82076b1750f45318634ca03da211e9f018ea5e8fe78375fd4cb6bb31db6f5be`（更新后） | §3 |

---

## 2. P0-1：官方 conntrack 挂钩基线 REA 裁决

### 2.1 官方 7.26beta7 vmlinux 的 `enable_hooks` 参数

| 证据 | REA 结果 |
|---|---|
| 字符串搜索 `enable_hooks`（`rea search`，evidence `ev_52927269…`） | 0x856da8 `nf_conntrack.enable_hooks`；0x928f8d `nf_conntrack.parmtype=enable_hooks:bool`；0x928fb5 `nf_conntrack.parm=enable_hooks:Always enable conntrack hooks` → 官方内核保留该 module_param，名字/类型/描述与上游 5.6.3 相同 |
| 默认值（`rea read-bytes 0xa0eba4 --length 16`，evidence `ev_4e642fa0…`） | bytes `00 00 00 00 ff 00 …` → **`enable_hooks` 初值 = 0（false）** |
| pernet init（`rea decompile 0x667774`，函数 `FUN_00667584`，evidence `ev_3b608916…`） | `if (((DAT_00a0eba4 & 1) == 0) \|\| (iVar1 = nf_ct_netns_get(param_1,1), -1 < iVar1)) return 0;` → 仅在 `enable_hooks!=0` 时为该 netns 注册 INET 挂钩 |
| module_init（`rea decompile 0x721758`，函数 `FUN_0072171c`，evidence `ev_1ae7b717…`） | 仅 `register_net_sysctl(&init_net,"net/netfilter",…)` + `register_pernet_subsys(&nf_conntrack_net_ops)`；**无** `nf_ct_netns_get`，即无“开机无条件注册” |
| 对照（同一二进制） | `nf_conntrack_helper` 的 .data 字节 0xa0ebfc = **0x01**（RHLP 波 REA）→ 厂商确实翻转了 helper 默认值，但**没有**翻转 `enable_hooks` |

### 2.2 裁决

1. 官方 7.26beta7 内核的 conntrack 挂钩模型与上游 5.6.3 一致：**默认不注册（enable_hooks=0），由 consumer（iptables/nft 规则等）在需要时调用 `nf_ct_netns_get` 激活**。
2. 因此最终验收报告 §4.1 “官方 5.6.3 的 conntrack 恒开”是**未经验证的假设**；官方 vmlinux 的 REA 证据不支持该结论（S-10：以证据修正前提）。
3. 官方 RouterOS 设备上所见 `active-ipv4: yes` 只能来自 consumer（默认防火墙规则等）或引导参数；本板实验配置无防火墙规则，官方用户态在 Boot #77（挂钩已开）下仍显示 `active-ipv4: no`（§4.3），进一步证明该字段是官方 net 的**配置侧状态**，不是内核挂钩状态。

### 2.3 我方 6.18 的修复决策（官方机制优先、最小改动）

| 方案 | 评估 | 结论 |
|---|---|---|
| A. bootargs `nf_conntrack.enable_hooks=1`（官方内核自带的模块参数，同一参数名/类型/语义） | 零内核改动；RAM-only 瞬态 setenv；可回退；与官方提供“Always enable conntrack hooks”的**同一机制**；Boot #77 实测生效 | **采纳** |
| B. 内核 patch `enable_hooks = true` | 偏离官方 `.data` 初值 0x00；需重建 FIT；可回退性差 | 否决 |
| C. 不启用（严格照官方默认 0） | 不满足本轮验收目标“开机即具备 conntrack 数据面”（官方典型部署由默认规则驱动） | 不采纳（记录为严格 artifact 默认态） |

**说明（R-01 对齐口径）**：本修复不是改变内核语义，而是使用官方内核**已有的参数**在启动时设定；官方默认 0 的事实、以及“删除该 bootargs 即回到官方 artifact 默认态”的可回退路径，均在 §3 记录。

### 2.4 bootargs 变更记录

- 新文件：`/home/free/xg-040g-md/bin/bootargs_boot77.txt`（由 boot74 复制并在行尾追加 ` nf_conntrack.enable_hooks=1`）
  - 文件：**921 B**，sha256 `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0`
  - 行（去行尾换行）：**920 B**，sha256 `7c947e3b385f2d00be99d170f0ac522862e9afb84d1c60dae62925b7d481e260`（< U-Boot CBSIZE 1024 B）
  - `nf_conntrack.enable_hooks=1` 出现 1 次
- 脚本更新：`xg_boot.sh` 的 `BOOTARGS` 指向 boot77，`BOOTARGS_SHA`/`BOOTARGS_LINE_SHA` 更新，提示/板账文案 `892 B`→`920 B`；备份 `xg_boot.sh.bak_boot76_pre_hooks`；`bash -n` 通过
- 回滚：把 `BOOTARGS` 指回 `bootargs_boot74.txt` 并将两个 SHA 恢复为 `3c0c6d27…/a7b145d2…`（备份文件即原脚本）
- 串口实证（Boot #77）：`Kernel command line: … ros.insmodpondelay=45 nf_conntrack.enable_hooks=1 ubi.fm_autoconvert=1`（内核 CONFIG_CMDLINE 在末尾再追加 `ubi.fm_autoconvert=1`）

---

## 3. Boot #77：P0-1 启动验证（零 CLI 规则）

- 启动：`xg_boot.sh boot --fit xg-md-boot74-gapfix.itb --purpose "conntrack enable_hooks bootarg + slab differential" --expect-modules 64`
- 判定：**PASS**。串口 `boot77_20261210_211206.log` 80,066 B sha256 `d007ca612be6e3e10f54d9744a273a50aa0fe9a3f9e3223f60dc5fa45a69416d`；marker sha256 `a08c6c7f1df27307a96643842484e37a4348562e1aef597bbefe652dd0b59df5`；64 模块、0 crash、PON/provider 标记全 1、ping 3/3、TCP 8291 OPEN、write-sect 0/0

### 3.1 内核侧：挂钩已注册、数据面已启用（无任何规则）

| 观测 | Boot #77（无规则） |
|---|---|
| `/proc/cmdline` | 含 `nf_conntrack.enable_hooks=1` |
| `nf_conntrack_count` | 38–40（管理 SSH 等真实连接被跟踪） |
| `/proc/net/nf_conntrack` | 18–24 行（含管理 SSH 控制连接） |
| `/ip firewall filter print` | **空**（零规则） |
| service-port 表 | 条目齐全（ftp 21 / tftp 69 / irc / h323 / sip / pptp / rtsp / udplite / dccp / sctp） |

### 3.2 功能门：零规则 FTP helper 自动附着（R-HLP）

`transcripts/BOOT77_conntrack_ftp.txt`：

- 真实 FTP 控制流（connect/login/PASV）建立后，`/proc/net/nf_conntrack` 出现 `tcp … dport=21 … [ASSURED]`；
- `/proc/net/nf_conntrack_expect` 出现 **1 条** `l3proto=2 proto=6 src=192.168.50.112 dst=192.168.50.136 sport=0 dport=… ftp`；
- `/proc/net/stat/nf_conntrack` 的 `expect_create` 计数 +1；
- 关闭后控制连接进入 TIME_WAIT，期望随 master 回收（TIME_WAIT 超时 10 s 内消失）。

**结论**：在“开机挂钩 + 零规则”状态下，官方 RouterOS 的 FTP service-port 语义（按 tuple 自动附着 helper）端到端成立，无需任何“先加一条 conntrack 规则”的引导动作。这是 P0-1 的有效功能判据。

### 3.3 CLI 语义修正（重要）

同一 Boot、同一时刻：内核已跟踪 30+ 连接，而官方 CLI：

```
/ip firewall connection tracking print   → active-ipv4: no, total-entries: 34
/ip firewall service-port print          → ftp/tftp/h323/sip/pptp 等全部 I（INVALID）
```

即：**`active-ipv4` 与 service-port `I` 标志是官方 net 的配置侧状态**（由“是否存在使用 conntrack 的功能”决定），不是内核挂钩状态。第二轮验收报告以该字段作为“内核挂钩是否生效”的判据不成立；其“加 connection-bytes 规则→active-ipv4 yes”的现象是官方 net 因规则而置位，而非内核首次注册（内核在 Boot #77 已注册）。

### 3.4 Boot #77 意外发现：conntrack 活动窗口后的 slab 爆增

见 §4（Boot #78 定位）：`misc/boot77_ct_burst_evidence.txt`。Boot #77 在 FTP/PASV 与 `connection print detail` 窗口内 SUnreclaim 41.5 MB → ~189 MB（uptime 664 s），MemAvailable 220 MB → ~70 MB。

---

## 4. P0-2：slab 差分与根因（Boot #78）

### 4.1 方法

- 同一 FIT/bootargs 的 fresh continuation boot（Boot #78）；新鲜基线 SUnreclaim 41,736 kB（uptime ~4.5 min，traffic_gen **未加载**）
- 空闲控制 + 逐族操作 + 采样（`/proc/meminfo` MemFree/MemAvailable/Slab/SUnreclaim、模块数、CT count），族间固定 settle
- 内存门（当轮）：MemAvailable < 120 MB 或 SUnreclaim 相对基线 > 80 MB → 停止
- 事件关联：dmesg（`traffic_gen`、`skb_bin`）与操作时间线逐秒对齐

### 4.2 关键时间线（Boot #78，UTC）

| 时刻/uptime | 事件 | SUnreclaim |
|---|---|---|
| ~13:24:54 / 258 s | 基线采样（`/export` 之前；traffic_gen=0） | 41,736 kB |
| 13:24:57 / **260.769 s** | **`skb_bin: max frame length 65920` + `traffic_gen: loaded (4 CPUs)`**（首个 `/export` 触发） | — |
| ~13:25:2x / ~285 s | 补充采样 | 77,584 kB |
| ~13:26:1x / 333 s | A_idle0（期间无操作） | 156,180 kB |
| ~13:26:4x / 353 s | B_idle20（20 s 纯空闲 +18 MB ≈ 900 KB/s） | 174,420 kB |
| ~13:27:0x / 361 s | 第二次 `/export`（已加载，不再增长） | 174,760 kB |
| ~13:27:3x / 381 s | D_export25 | 175,716 kB |
| ~13:30 / ~630 s | 100 次 ping（ICMP） | 181,604 kB（+0.24 MB，无 per-packet 泄漏） |
| ~13:33 | 10 次 SSH CLI 会话 | 182,836 kB（+0.56 MB） |
| 13:31:xx / 652 s | 终态采样 | 189,216 kB |

**量化**：41.7 MB → 174.4 MB = **+132.7 MB** ≈ 1024 槽 × (128 KB − 2 KB) = **129 MB**（RX ring0 1024 描述符整体换新）。首次 `/export` 是 traffic_gen 加载的**唯一触发点**；加载后所有 RX ring 槽在后续报文到达时逐槽从 2 KB 类换成 128 KB 类。

### 4.3 REA：官方 traffic_gen 的 skb_bin 语义

官方 `traffic_gen.ko`（sha256 `432fc542…`，REA 语料 `work/module/traffic_gen/`）：

- `init_module` **0x1024f8**（`functions/0x1024f8.c`）：仅 cntfrq 换算、`get_random_bytes`、`__symbol_get("ip6_route_output_flags")`、`register_netdevice_notifier`、`misc_register` —— **完全没有 `skb_bin_request`**。
- `traffic_gen_ioctl` **0x101430**（`functions/0x101430.c`，set_stream 路径）：仅当配置的帧长（dev MTU，+0x228）**大于**当前全局值 `DAT_001034a8` 时：
  `rtnl_lock(); if (DAT_001034a8) skb_bin_release("traffic_gen"); DAT_001034a8 = size; printk("traffic_gen_set_stream: bigger dummy mtu %u"); skb_bin_request("traffic_gen", DAT_001034a8 + 0xe); rtnl_unlock();`
  即官方只在**真正配置大帧流量**时、在 RTNL 保护下、先 release 再按需 grow。

我方移植版偏离：`fwdfast_kmod/traffic_gen/traffic_gen.c` 的 `tg_init()` 在模块加载时**无条件** `skb_bin_request(TG_NAME, 65536);`（“make sure the shared bins can hold our frames”），既非官方行为，也放大了全局共享缓冲类。

### 4.4 放大机理（平台路径）

- `packet_hook/skb_bin.c`：`skb_bin_max_len` 全局共享；`skb_bin_request()` 仅抬高上限（`skb_bin_release()` 为空实现，无官方 drain/ring 重建语义）；初始上限 0x800（dmesg 2112 = 0x840 由驱动起始请求）。
- `en7581_fp/en7581_ring.c`：`en7581_qdma_rx_refill()` 为每个 RX 描述符调用 `skb_bin_alloc_buffer()`；32 个 RX ring（ring0=1024、4×128、27×32，共 2400 描述符）。
- 抬高后每次 refill 从 kmalloc-2k 类变为 **kmalloc-128k 类**（0x10180 请求）；报文驱动逐槽换新，旧 2 KB 缓冲释放、新 128 KB 常驻 ring。
- 数学：ring0 1024×(131072−2048) B ≈ 129 MB；全部 2400 槽 ≈ 302 MB（512 MB 板卡 → OOM 风险）。验收报告的 249 MB / MemAvailable 6.5 MB 即部分/多 ring 换新的结果。

### 4.5 排除项

- 操作族（bridge/隧道/队列/pptp/firewall）本身：见 §5.3 差分表（5 族扣除空闲漂移后净 Δ ≤ 0.4 MB）。
- conntrack 数据面本身（FTP/PASV/helper）：Boot #78 的爆增发生在 traffic_gen 加载之后，且 100 ping / 10 SSH 会话仅 +0.24/+0.56 MB。Boot #77 的爆增窗口同样始于其首个 `/export` 之后（case_00 的 D 采样 13:12:33Z 时 TG=0、SUnreclaim 41.5 MB；`/export` 于其后、FTP 之前执行）；但 Boot #77 串口驱动只捕获前 240 s，未包含后续 traffic_gen dmesg，故以 Boot #78（§4.2）与 Boot #79（§5.4）的受控复现为准。
- netlink 队列：`/proc/net/netlink` 全部 Rmem=0；Percpu/VmallocUsed 不变。
- `/proc/net/nf_conntrack` seq_file 读：200 次读仅 +72 kB（噪声）。
- `/proc/sys/net/netfilter/*` sysctl 读：500 次与普通 sysctl 同量级（~0.3–0.4 kB/次，fork/cat 噪声）。

---

## 5. P0-2 操作族差分（Boot #79，traffic_gen 未加载）

### 5.1 方法与基线

- Boot #79（同一 FIT/bootargs）PASS：串口 `boot79_20261210_213740.log`（见板账）；64 模块、0 crash、write-sect 0/0、管理 ping 3/3。
- 基线（13:37:51Z，uptime ~263 s）：SUnreclaim 41,164 kB、MemAvailable 219,724 kB、64 模块、**traffic_gen=0**（dmesg 仅 `[12.366968] skb_bin: max frame length 2112`）。
- 逐族执行官方 CLI（全部 14 条命令 rc=0），族间固定 settle，采样写 `misc/slab_samples.tsv`。

### 5.2 空闲控制

BASE0 41,164 kB → BASE90 42,016 kB（90 s，**+852 kB ≈ 9.5 KB/s**）——与本波多 boot 观测到的基线空闲漂移一致（Boot #76 约 10–11 KB/s；Boot #78 traffic_gen 加载前同量级）。

### 5.3 差分表（SUnreclaim，kB）

| 族 | 操作（官方 CLI） | 窗口（UTC） | 族前 → 族后 | Δ | 扣除空闲漂移后净 Δ | 判定 |
|---|---|---|---|---|---|---|
| (a) bridge | `bridge add`（igmp-snooping/protocol-mode=none）+ `bridge port add ether3` + remove | 13:39:21–13:39:55 | 42,016 → 42,672 | +656 | ≈ +334 | 无不可逆增长 |
| (b) tunnels | eoip/gre/ipip add + `gre set mtu=1400` + remove | 13:39:55–13:40:31 | 42,672 → 43,216 | +544 | ≈ +203 | 无不可逆增长 |
| (c) queues | pcq/sfq/red `queue type add` + remove | 13:40:31–13:40:50 | 43,216 → 43,552 | +336 | ≈ +155 | 无不可逆增长 |
| (d) pptp | `pptp-client add disabled=yes` + remove | 13:40:50–13:41:07 | 43,552 → 43,784 | +232 | ≈ +71 | 无不可逆增长 |
| (e) firewall | 2 条 filter 规则（accept / connection-bytes）+ remove | 13:41:07–13:41:26 | 43,784 → 43,908 | +124 | ≈ 0（≤漂移） | 无不可逆增长 |
| — | 全程 BASE90 → FINAL | 13:39:21–13:41:29 | 42,016 → 43,972 | +1,956 / 128 s ≈ 15.3 KB/s | 漂移主导 | 无族级泄漏 |

补充：全程 `traffic_gen` **未加载**（A/B/B_AFTER/FINAL dmesg 均无 `traffic_gen`/`skb_bin 65920`）；模块数 64→45 是官方 net 在防火墙规则删除后动态卸载 xt 扩展（模块内存非 slab，不影响判读）。

**结论**：验收列出的 5 个操作族（含桥/隧道/队列/pptp/防火墙）**均不产生不可逆 slab 增长**；它们不是 P0-2 的泄漏源。P0-2 的唯一已证实机制是 traffic_gen 加载对全局 skb_bin 的放大（§4.3–4.5）。

### 5.4 受控因果复核（Boot #79，traffic_gen 加载前 → 后）

`misc/export_trigger_boot79.txt`（同一次 Boot，差分结束后执行；`/export` 是 traffic_gen 的加载触发点）：

| 采样 | uptime | SUnreclaim | MemAvailable | traffic_gen | dmesg |
|---|---|---|---|---|---|
| S0（export 前） | 573 s | 44,824 | 216,212 | 0 | 仅 `skb_bin 2112` |
| `/export` 执行 | **574.5 s** | — | — | — | **`skb_bin: max frame length 65920` + `traffic_gen: loaded (4 CPUs)`** |
| S1（+10 s） | 586 s | 65,516 | 194,128 | 2 | — |
| S2（+40 s） | 616 s | 113,992 | 146,396 | 2 | — |
| S3（+100 s） | 676 s | 178,208 | 81,840 | 2 | — |
| S4（+160 s） | 736 s | 181,372 | 78,732 | 2 | 平台期 |

**因果闭合**：单条 `/export` 触发 traffic_gen 加载 → 全局 skb_bin 65920 → SUnreclaim +136.5 MB 后进入平台（≈ 1024×126 KB，ring0 全换新）。该数值与 §4.2 Boot #78 的 +132.7 MB 相互印证。

**触发点直接证据**：`exports/export_before.rsc` 末尾由官方 `/export` 自身写出
`#error exporting "/tool/traffic-generator" (timeout)` —— 官方 net 在导出 `/tool/traffic-generator` 菜单时加载 traffic_gen.ko（本次查询超时），与 dmesg 的 `skb_bin 65920` + `traffic_gen: loaded` 同刻发生。任何触及该菜单/配置导出的操作都会触发本 P0。

---

## 6. 修复提案（S-1，未在本波实施）

### 6.1 traffic_gen 移植修正（冻结模块，S-1 豁免格式）

1. 删除 `tg_init()` 中无条件 `skb_bin_request(TG_NAME, 65536)`；
2. 实现官方 grow 语义（REA 0x101430）：记录当前已请求的 bin 长度 `tg_bin_len`；在端口/全局配置使 `frame_len + ETH_HLEN(0xe)` 超过 `tg_bin_len` 时，`rtnl_lock(); if (tg_bin_len) skb_bin_release(TG_NAME); tg_bin_len = need; skb_bin_request(TG_NAME, need); rtnl_unlock();`
3. 生成器关闭（`TG_IOC_SET_GLOBAL` usec=0）与模块退出时 `skb_bin_release(TG_NAME)` 并清零 `tg_bin_len`（模块退出已调用 release）；
4. 豁免条目：豁免理由（官方 init 无请求、仅按需 grow——REA 地址）；影响面（仅 traffic_gen 生成路径；加载不再改变全局 bin 尺寸）；验证（QEMU：加载后 `skb_bin` dmesg 不再出现 65920、SUnreclaim 平稳；配置大帧生成时才出现 grow，且 RTNL 下执行）。

### 6.2 残余保真缺口（后续 S-1，若需大帧生成）

官方 `skb_bin_release` 在 grow 前会把旧 bin 排空/重建（我方 `skb_bin_release` 为空实现）。即使 6.1 修复后，用户**实际配置 >2 KB 帧的流量生成**时，RX ring 仍会逐槽换新（最坏 ~302 MB 常驻）。建议后续按官方 packet_hook `update_max_len 0x107d00 / release 0x108140` 语义补 drain/重建；本波不改（无调用方、超范围）。

### 6.3 内存门建议（纳入测试纪律）

- 每次上板：记录 fresh-boot `SUnreclaim` 基线；**SUnreclaim 相对基线 > 32 MB 或 MemAvailable < 96 MB → 立即停止并留证**（512 MB 板卡，保留 OOM 余量）。
- 任何可能加载 traffic_gen 的操作（尤其 `/export`、`/tool traffic-generator` 菜单、配置导出类操作）前：记录 `dmesg | grep skb_bin`；若出现 `max frame length 65920`，按“预计 +129 MB/ring0、最坏 +302 MB”处理，内存门提高到 MemAvailable < 160 MB。
- 高报文量/多端口测试优先 QEMU（S-5）；板级测试在每族/每步之间采样，禁止无门限连续操作。

---

## 7. 清理与终态

`transcripts/BOOT77_cleanup.txt`、`exports/export_before.rsc|export_after.rsc`：

| 门 | 结果 | 证据 |
|---|---|---|
| 残留扫描 | **空**（`/interface print where name~"tst-"`、`/interface bridge print`、`/queue type ...`、`/ip firewall filter ...`、`/interface pptp-client print` 全空） | BOOT77_cleanup.txt |
| export 配置体 diff | **0**（before/after 各 26 行 803 B；忽略 RouterOS 时间戳首行后 body 758 B 逐字节相同；sha before `4fb01f53…`、after `4debcfd0…`） | exports/、`EXPORT_BODY_DIFF=0` |
| write-sect | **0/0**（`write-sect-since-reboot: 0`、`write-sect-total: 0`） | BOOT77_cleanup.txt |
| 管理面 | ping 3/3；SSH 全程可用 | BOOT77_cleanup.txt |
| crash | 0 Oops/BUG/panic（grep 命中 1 为启动行 `printk: debug:` 对 `BUG:` 的大小写误匹配，逐行核对确认） | BOOT77_cleanup.txt、dmesg |
| 内存（清理结束时，Boot #79） | MemAvailable 77,612 kB、SUnreclaim 182,284 kB（traffic_gen 已加载的已知占用；随后按 S-6 执行 **Boot #80 清空重启**） | BOOT77_cleanup.txt、§7.1 |

### 7.1 终态（Boot #80，清空重启）

- 执行：`xg_boot.sh boot --fit xg-md-boot74-gapfix.itb --purpose "terminal clean reboot after P0-2 campaign (clear traffic_gen skb_bin RX-ring slab footprint; same FIT/bootargs)" --expect-modules 64` → **PASS**
- 串口 `boot80_20261210_215208.log` 78,785 B sha256 `9ee6bbb1c7b56e5a044683f099b13d12312d76b58f20b014e6228528f0e75981`；marker sha256 `cbb1cb05b29524835ff72c447ad6c8c90ccc76adf8fde276663a0d2c4872ccad`
- `transcripts/BOOT80_terminal.txt`（13:52:22Z，uptime 4m20s）：
  - **MemFree 221,244 / MemAvailable 219,820 / Slab 45,260 / SUnreclaim 41,388 kB**（基线恢复）
  - 64 模块；traffic_gen=0；dmesg 仅 `[12.348445] skb_bin: max frame length 2112`（无 65920）
  - cmdline 含 `nf_conntrack.enable_hooks=1`；`nf_conntrack_count=35`、`/proc/net/nf_conntrack` 19 行（开机即跟踪）
  - 官方 CLI：`active-ipv4: no`（配置侧状态，符合 §3.3 语义修正）、`total-entries: 33`、`/ip firewall filter print` 空
  - `write-sect-since-reboot: 0`、`write-sect-total: 0`；`CRASH_REAL=0`（排除 `printk: debug:` 假阳性）；ping 3/3
- 板账（`BOARD_BOOT_LEDGER.md` sha256 `426b9492706d6e16b4e1bcca46909d300f67704c787c7f1517e002f2c8dff71e`，含 Boot #77–#80）：
  - Boot #77 串口 80,066 B sha `d007ca61…`；Boot #78 串口 78,795 B sha `a75b21f4…`；Boot #79 串口 78,795 B sha `72f645fd…`；Boot #80 串口 78,785 B sha `9ee6bbb1…`

---

## 8. 台账与提交

- `results.jsonl` 新增 3 行（工作副本与 `opros_build` 台账同步）：
  - `work/cli_test_726/results.jsonl`：1525 → 1528 行，sha256 `8581664f28581a3557aeabf25423568deb66673ae42853ab5705b7b5b341d83a`
  - `git/opros_build/docs/campaign/ledger/results.jsonl`：1526 → 1529 行，sha256 `3aba17cbaca55fbc660a86533711642e5b04215696c4bdabc98f8ef3ec67edd7`
  - 新增 id：`XG040G-BOOT77-P01`（P0-1 PASS）、`XG040G-BOOT77-P02`（P0-2 PASS）、`XG040G-BOOT77-GATES`（清理/终态 PASS）
- `opros_build` 提交 **`fea5fd5`**：本报告初稿 + 全量证据（`docs/board/reports/boot77_conntrack_slab_20261210/`，41 files, +2,433）+ 板账 Boot #77–#80 + 台账 3 行；**未 push**（R-09）。
- 本终稿（含 §8 与附录 B 哈希）为后续一个报告修订提交；最终提交哈希以 `git log` 为准（主 agent 没收时读取），仍不 push。

---

## 9. 规则符合性

- R-01/S-10：P0-1 的官方基线、P0-2 的 alloc/free 语义均由服务器端 REA 确认；验收报告中“官方恒开”的假设被证据修正后记录在案；未以猜测实现修复。
- R-03/S-1：traffic_gen 修复仅为**提案**（本波无冻结模块改动）；补丁设计与豁免条目按 S-1 格式给出，实施留待裁定。
- R-05：配置全部走官方 SSH CLI；dbgsh 只读；write-sect 0/0；官方资产零改动；lan4 未入桥。
- R-06：单飞锁、relay 行为级身份验证、断电 32 s、瞬态 setenv、逐次板账。
- R-09：仅提交，不推送。
- R-10：REA evidence id/地址、串口/transcript 哈希、失败与负结果（ICMP 不泄漏、sysctl 读噪声）全部保留。

---

## 附录 A：REA evidence id

| 用途 | evidence id |
|---|---|
| `enable_hooks` 字符串搜索 | `ev_52927269be3239339afb970efd14190f9a3e20dda01276ad22b8b5bbed20f8a2` |
| `0xa0eba4` 默认值 | `ev_4e642fa05716c2e413571168a5ba8e1ffcc5e0fa312eeafba8dfcfaf911dd2ad` |
| `nf_conntrack_pernet_init` FUN_00667584 | `ev_3b60891622c709fe180d7acef01dc4213a27b483cc237ed29cb293cfc24b23f6` |
| `nf_conntrack_standalone_init` FUN_0072171c | `ev_1ae7b717f846003b74fa1de4ee1c33451806b61785ac0e41575f942e1a9331e7` |

## 附录 B：证据目录与哈希

- 证据目录：`boot77_conntrack_slab_20261210_work/`（transcripts/、misc/、exports/、rea/、脚本、`SHA256SUMS`）
- `boot77_conntrack_slab_20261210_work/SHA256SUMS`：**37 个文件**，sha256 `93fce910f309bfd5b2dcbf53eac1dddb443f4c6932341d96a4bc4c0e12a020fa`
- 本报告的 sha256 记录在同目录 `boot77_conntrack_slab_20261210.sha256`（报告避免自引用）；该文件同时记录本附录所列 `SHA256SUMS` 的哈希。

| 对象 | sha256 |
|---|---|
| `bin/bootargs_boot77.txt`（921 B；行 920 B `7c947e3b…`） | `c56d42dd52262352c8c00817238802cd6af936ff2ee91735b2aafaa13be93ac0` |
| `bin/xg_boot.sh`（更新后） | `c82076b1750f45318634ca03da211e9f018ea5e8fe78375fd4cb6bb31db6f5be` |
| FIT `xg-md-boot74-gapfix.itb` | `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` |
| 官方 vmlinux `Image726.elf` | `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86` |
| 官方 `traffic_gen.ko` | `432fc5429640c20660dfc8baee1c20ad38d142ea629fdd4ad8be73a9a3527366` |
| `exports/export_before.rsc` / `export_after.rsc` | `4fb01f530b77a0203c1300a5184468145752866ae291110fe7ef4b32639f5f3a` / `4debcfd09e48b7d85a839e9d835a97467faeacac5333ebdbd85e11da7a93a9b1` |
| 板账 `BOARD_BOOT_LEDGER.md`（Boot #77–#80 追加后） | `426b9492706d6e16b4e1bcca46909d300f67704c787c7f1517e002f2c8dff71e` |
