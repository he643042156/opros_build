# packet_hook RX skb 泄漏修复正式落地（S-1）— 官方引用配平、全 tap 扫描、构建与 QEMU 回归

- 日期：2026-12-11（CST，UTC+8）
- 波次：PKTHOOK-RX-CONSUME（S-7 ①REA→②实现→③构建→④QEMU→⑤S-1 文书；提交留给主 agent）
- 项目：XG-040G-MD（Airoha EN7581），内核 6.18.60 `#151`，官方 RouterOS 7.26beta7 用户态
- 关联：`slab_rootcause_20261211`（C2-RC 根因，sha256 `25b9cbd1…`；台账 XG040G-SLABDRIFT-001/002）、`skbbin_grow_bounce_20261211`（C3 增量，patch 03）
- 规则：R-01（REA-first/官方二进制为准）、R-03/S-1（冻结模块证据+豁免+可回退）、R-08（Windows 镜像）、R-09（不推送）、S-5（QEMU 先验）、S-7（五步流水线）、S-13（诚实边界）
- 板卡：本波**无上板步骤**；Boot #83 由主 agent 统一调度（台账 board_step=PLANNED-BOOT83-PENDING）
- 交付语言：中文

---

## 0. 结论摘要

| 项 | 判定 | 关键证据 |
|---|---|---|
| Fresh REA 复核官方 `packet_hook_rx @0x101488` | **PASS**：tap 后对 `skb+0xdc`（users）原子减 1，`old<2` 时 `refcount_warn_saturate(r,4)`，即 `refcount_dec(&skb->users)` | ev_9231b328…（0x101488）、ev_3fe7c237…（0x101568）、ev_58ac9e9f…（0x1014d4）、ev_fe22e071…（refcount_warn_saturate） |
| 历史 R-03 豁免 #1 是否造成本次缺失 | **否**：该豁免删除的是 `custom_packet_hook_rx()`（bridge2 seam）中无配对 `skb_get` 的 consume；`packet_hook_rx()` 自恢复起从未含 consume，wp12s10 加入 tap 时也未补 | 逐版本 main.c 哈希 64e09bdb/32a368c6/cbdfa41a/23aa51b2；主改说明见 §3 |
| 同模式扫描 | **只有 ph_packet_type 缺失**；PTP 两 tap 全出口 `kfree_skb` 已平衡；bridge2 custom 路径净零；官方/我方均无 ETH_P_IPV6 注册 | 官方 ptype 清单：init_module 1 个（ETH_P_IP），ptp_hook_inc 2 个（ETH_P_IP/ETH_P_1588） |
| 修复 | **完成**：`fp_packet_hook_udp_tap(skb); consume_skb(skb);`，最小 diff | main.c `23aa51b2…` → `f5a0171f…`；patch `04_packet_hook_rx_consume_balance.patch` sha256 `45a2bd93…` |
| 构建（#151） | **PASS**：`packet_hook.ko` sha256 `f804fb03…`，1,411,896 B，vermagic `6.18.60 SMP mod_unload aarch64`；Module.symvers 0-diff；65 exports 不变；C3 增长符号在位 | §6 |
| QEMU (a) 修复后内存 | **PASS**：#151 全栈 ~652 MB、467,810 RX skb，SUnreclaim 16,084→16,184 kB（+100 kB 噪声）；#150-diag 87.1 MB/63,069 RX，两 skbuff 缓存 **0 增长** | §7.1 |
| QEMU (b) 功能 | **PASS**：IPv4/IPv6 iperf 前/后向；MNDP/RoMON/DHCP tap 计数精确 6/6/12；bridge2 STP listening 30/30/60、forwarding ping 5/5；skb_bin grow 套件全 PASS | §7.2 |
| QEMU (c) 负对照 | **PASS**：C3-only `7574042e` 在 #151 上 142 MB/102,043 RX → SUnreclaim **+97,632 kB ≈ 960 B/RX skb**；#150-diag 未修版两缓存各 +12.6k 对象 | §7.3 |
| QEMU (d) 无二次释放 | **PASS**：历史 WP10 场景（bridge 端口 listening 时 IPv4 帧走 `custom_packet_hook_rx`）120 包全部转发到 netlink，无 BUG/Oops；主路径 468k skb、grow 套件均无崩溃 | §7.4 |
| 回退 | **PASS**：patch 正反向 `23aa51b2→f5a0171f→23aa51b2` 字节一致 | §5 |
| R-08 镜像 | **完成**：Windows `fwdfast_kmod\packet_hook\main.c` = `f5a0171f…`，`skb_bin.c` 保持 C3 `001dce89…` | §9 |

**总判**：根因修复按官方二进制语义落地，C3 增长修复保留；QEMU 四类回归全部通过；未发现第二个同模式 tap；板卡确认留待 Boot #83。

---

## 1. 背景与根因（既有事实，不重推）

`slab_rootcause_20261211.md` 已证明：我方 `packet_hook_rx()` 作为 `ETH_P_IP` packet_type 处理函数，在 `deliver_skb()` 为处理函数 `refcount_inc(&skb->users)` 之后直接返回，未消费该引用。随后 `ip_rcv_core()` 的 `skb_share_check()` 看到 users=2，`skb_clone()` 后只释放调用者引用，原 skb 以 users=1 悬空，每 IPv4 RX skb 泄漏 `skbuff_head_cache` 256 B + `skbuff_small_head` 704 B = 960 B。研究波在 QEMU 以一行 `consume_skb(skb)` 验证归零（probe 模块 `d0ab6a6b…`，仅 scratch）。本波把该修复正式落到 canonical 源，并按 R-01 重新取证、扫描全部 tap、构建并以正式模块跑回归。

---

## 2. Fresh REA 复核（R-01：重新推导，不复制旧结论）

- 目标：官方 `packet_hook.ko`（RouterOS 7.26beta7 arm64 5.6.3），sha256 `84ec3b4b4437d97240d80beba73a12ac8793f9b2063f0ae41960963b6ff83111`。
- 工具：服务器端 REA 6.10.1 + Ghidra 12.2（`/home/free/xg-040g-md/fwdfast_rea/rea/bin/rea`，预置 profile）；每个函数 fresh decompile，JSON 语料存 `rea/`。

### 2.1 官方 `packet_hook_rx @0x101488` 指令序列

```
0x101488: stp x30, x19, [sp, #-0x10]!
0x10148c: mov x19, x0                     ; skb
0x101490: bl  0x00101148                  ; custom_packet_hook_rx (skb_get -> tap -> put，净零)
0x101494: add x0, x19, #0xdc              ; &skb->users
0x101498: b   0x001014c8
0x1014c8: add x5, x19, #0xdc
0x1014cc: mov w2, #0x1
0x1014d0: b   0x00101568
0x101568: prfm PSTL1STRM,[x5]
0x10156c: ldxr w1, [x5]                   ; old = users
0x101570: sub  w3, w1, w2                 ; old - 1
0x101574: stlxr w4, w3, [x5]
0x101578: cbnz w4, 0x10156c
0x10157c: b   0x001014d4
0x1014d4: b   0x001014ac
0x1014ac: cmp w1, #0x1                    ; old <= 1 ?
0x1014b0: b.gt 0x001014bc
0x1014b4: mov w1, #0x4                    ; REFCOUNT_DEC_LEAK
0x1014b8: bl  0x001291d0                  ; refcount_warn_saturate
0x1014bc: mov w0, #0x0
0x1014c0: ldp x30, x19, [sp], #0x10
0x1014c4: ret
```

**语义**：官方在 tap 之后执行 `refcount_dec(&skb->users)`（5.6.3 `refcount_dec()`：原子减 1；旧值 ≤ 1 时以 `REFCOUNT_DEC_LEAK` 告警，因为普通 dec 不认为自己是最后一个引用者——核心仍持原始引用）。这与 `consume_skb()` 在本路径的行为等价：users 在核心持引用时恒 >1，不会提前 free；我方 tap 是拷贝实现，不取额外引用，因此恰好丢弃 `deliver_skb()` 授予的一份。

### 2.2 vendor 5.6.3 `deliver_skb()` 契约

`net/core/dev.c:2161-2169`：

```c
static inline int deliver_skb(...) {
    ...
    refcount_inc(&skb->users);
    return pt_prev->func(skb, skb->dev, pt_prev, orig_dev);
}
```

`deliver_ptype_list_skb()`（2171-2187）对非最后一个匹配 ptype 逐项 `deliver_skb()`；最后一个 ptype 由核心以原始引用直接调用（dev.c 5158-5162/5185-5188）。因此每个 ptype 处理函数必须消费自己拿到的引用。

### 2.3 证据 id（fresh，2026-12-11 本波）

| 地址/函数 | evidence id |
|---|---|
| 0x101488 `packet_hook_rx` | `ev_9231b3280f16b7e350fa222713209abdbf09c42aa78d0040ffd1c8dba1209bb3` |
| 0x101568 `FUN_00101568`（原子减） | `ev_3fe7c2379f67da46064ccb905ac899fa3590fd3e98e054bcaf7f72e260eba206` |
| 0x1014d4 `FUN_001014d4`（old<2 告警尾） | `ev_58ac9e9fca52a5e706e711e23e37d9e50280c54e987b1c21a71d8d8ff9f66cdc` |
| 0x1291d0 `refcount_warn_saturate` | `ev_fe22e071ee259673200a81b7a4b2c4cce7e1d91a1b5731b9b64174f6987f2a56` |
| 0x101148 `custom_packet_hook_rx` | `ev_83132e43abf9a53ab59b0d3bf5d455fc377b9cc8d11dac1f2372ba2e65c3f3cc` |
| 0x101550 `skb_get` inc | `ev_5bae2aa8b80b567ea062b0ad46845d9ed869a50655152406a1f0ac0928b5d175` |
| 0x101480 / 0x10117c tap 分派/主体 | `ev_59a34966…` / `ev_4ca9d041…` |
| 0x122700 `init_module`（唯一 ETH_P_IP ptype） | `ev_d4be92300078f6aa6e38414ed6eab09b2137b8b3339071abc68d8b4d2760dd28` |
| 0x114e28 `ptp_hook_ptype_rx` | `ev_441fd33dae825361d3f351834c6c2a0937c9adf98674e4801eb7ff31e8dd2fac` |
| 0x114d80 `ptp_hook_inc`（2 个 ptype） | `ev_9ed88a6c69e1af69eb38e9d82f08d9c44b4f469393eb8a44631d5a7a2e580fcd` |
| 0x1232a0 `ptp_hook_init` | `ev_597db3fc790d976475aa07b26dfe2203741c67a15864c0bea559c38daec1fa54` |
| 0x1290a8 `dev_add_pack` / 0x1291b0 `kfree_skb` | `ev_4a8de70e…` / `ev_686eef1b…` |

语料：`rea/f0x101488.json` 等 14 个 JSON；文字摘录 `evidence/rea_*.txt`、`evidence/rea_evidence_ids.tsv`、`evidence/vendor56_deliver_skb_contract.txt`、`evidence/official_ptype_inventory.txt`。

---

## 3. 历史豁免溯源（R-03 #1，诚实记录）

R-03 历史先例 #1 的原文是“packet_hook 的 skb 引用配平（删除 unmatched consume_skb）”，出自 `NOTES_WP7_REALDEV.md` §WP10.1（BR-03 bridge RX double free）：

- 当时删除的是 `packet_hook/main.c: custom_packet_hook_rx()` 中的 `consume_skb(skb)`。官方 `custom_packet_hook_rx` 先 `skb_get`（0x101550）再工作、结束时释放；我方旧重建没有配对 `skb_get` 却 consume，偷走了 bridge2 调用方的引用，导致 `br_handle_frame` 随后 `kfree_skb_reason()` 二次释放（SLUB `BUG_ON(object == fp)`）。删除后 module sha 变为 `5f0a4793…`，WP10b 板上验证通过。
- 该函数不是 packet_type 处理函数；本泄漏位于 `packet_hook_rx()`（ptype func）。逐版本核对：
  - handoff `20261127_083453` main.c `64e09bdb…`：`packet_hook_rx()` 是空 ETH_P_ALL observer，无 consume；
  - handoff `20261128_0642` `32a368c6…`、`20261130_0214` `cbdfa41a…`：同样为空；
  - `main.c.wp12s10.orig` `cbdfa41a…`：同样为空；
  - wp12s10 补丁（2026-12-04）加入 `fp_packet_hook_udp_tap(skb)` 并把 `.type` 从 `ETH_P_ALL` 改成 `ETH_P_IP`，仍未加 consume。
- 结论：本泄漏是“恢复期从未恢复该配平”，**不是** WP10 早期编辑误删。补充事实：`ETH_P_ALL` 的 `dev_add_pack()` 在 6.18 会被 `ptype_head()` 拒绝（该 pti 从未生效，启动日志中的 dev_add_pack WARNING 即此），因此泄漏是在 wp12s10 把 ptype 改为 `ETH_P_IP` 并加入 tap 之后才出现的。早期豁免措辞宽泛，易被误读为“packet_hook 引用已配平”，故在豁免条目 `historical_exemption` 中显式记录。

---

## 4. 同模式扫描（critical）

### 4.1 官方 tap 清单（fresh REA）

| 注册点 | ptype | 处理函数 | 引用行为 |
|---|---|---|---|
| `init_module @0x122700`（仅 1 次 `dev_add_pack`） | DAT_0011a888.type = 8 = `ETH_P_IP` | `packet_hook_rx @0x101488` | tap 后 `refcount_dec(&skb->users)`（本次缺失项） |
| `ptp_hook_inc @0x114d80`（refcnt==1 时 2 次注册） | 0x1201b8 `ETH_P_IP`；0x1201f8 `ETH_P_1588(0x88f7)` | `ptp_hook_ptype_rx @0x114e28` | 所有出口 `kfree_skb(skb)`（REA 汇编 5 处引用），消费自己那份 |
| 无 | — | — | 官方**没有** `ETH_P_IPV6(0x86dd)` 注册 |

### 4.2 我方源码逐路径审计

| 路径 | 我方实现 | 官方对照 | 判定 |
|---|---|---|---|
| `main.c ph_packet_type`（ETH_P_IP）→ `packet_hook_rx()` | tap 后 `return 0`，无消费 | 0x101488 tap 后 refcount_dec | **缺失 → 本波修复**（唯一实例） |
| `ptp.c ptp_ptype_ip` / `ptp_ptype_1588` → `ptp_hook_ptype_rx()` | clone 后 `kfree_skb(skb)`；drop 标签 `kfree_skb(skb)` | 0x114e28 所有出口 kfree_skb | 已平衡，无需修改 |
| `custom_packet_hook_rx()`（bridge2 调用，非 ptype） | 拷贝实现 `skb_to_fp_buf()`，不取不还，调用方释放 | 0x101148 skb_get → tap → put，净零 | 净引用等价；WP10 豁免保持，**不在本函数加 consume** |
| `fp_packet_hook_udp_tap()`（MNDP 5678 / RoMON 20561 / DHCP 67/68） | `skb_header_pointer()` 只读；`packet_hook_send_raw()` 分配新 skb 广播 | 0x10117c tap 内部 | 不改变原 skb 引用 |
| IPv6 RX | 无 ETH_P_IPV6 ptype；IPv6 skb 不进入 `packet_hook_rx` | 官方同样无 | 结构上一致；QEMU IPv6 流量 SUnreclaim 平坦 |
| `proto_agr`（同族其它模块，仅核对） | 两个 ptype 处理函数均 `kfree_skb(skb)` 后 return 0 | — | 已平衡，本波未改动 |

**扫描结论**：只有 `ph_packet_type` 一个实例命中“缺失消费”模式；没有发现第二个需要修复的 tap。IPv6 不存在 parity 缺口（官方本就不 tap IPv6）。

---

## 5. 实现与可回退补丁

canonical 源（两处同哈希，均含 C3 patch 03 的 `skb_bin.c 001dce89…`）：

- `git/opros_fwdfast/modules/packet_hook/main.c`
- `work/fwdfast_kmod/packet_hook/main.c`

最小 diff（+10/−1，其中代码仅一行）：

```c
 	fp_packet_hook_udp_tap(skb);
+	consume_skb(skb);	/* 消费 deliver_skb() 授予本 ptype 处理函数的引用 */
 	return 0;
```

注释同时写明：官方 0x101488 以 `refcount_dec(&skb->users)` 配平；我方拷贝 tap 不取额外引用；不要在 `custom_packet_hook_rx()` 里消费（bridge2 调用方持有并释放自己的引用）。

| 项 | 值 |
|---|---|
| 补丁 | `patches/04_packet_hook_rx_consume_balance.patch`（21 行） |
| 补丁 sha256 | `45a2bd93df89daef02d69305bb78b1d56203a713c9826341c8c6e2c2d2b529b0` |
| 前缀 | `a/modules/packet_hook/main.c`（仓库根 `git apply -p1`） |
| 正向 | `23aa51b2…` → `f5a0171f…`，`FWD_MATCH` |
| 反向 | `git apply -R` → `23aa51b2…`，`REV_MATCH`（字节一致） |

---

## 6. 构建（#151）

- 工具链：`openwrt-ppe-nss … gcc-14.4.0 musl`；内核源 `work/kernel149/linux-6.18.60-151-src` + `O=work/kernel149/build151`。
- 构建卫生：构建前备份 `build151/Module.symvers`（sha256 `d2af9a22…`）；单模块 modpost 后 `cmp` **0-diff**，未发生改写。
- 模块在独立 scratch 目录 `build/buildmod/packet_hook/` 构建，不污染共享模块目录。

| 项 | 值 |
|---|---|
| `packet_hook.ko` sha256 | `f804fb0350bb7b29771e68f61c6709d47a4cc7a0a5a45712823bf15d523bc456` |
| 大小 | 1,411,896 B |
| vermagic | `6.18.60 SMP mod_unload aarch64` |
| license | GPL |
| 导出符号 | 65 个 `__ksymtab_*`，与 #151 基线一致 |
| 源文件 | `main.c f5a0171f…`；`skb_bin.c 001dce89…`（C3 未动） |
| C3 符号在位 | `skb_bin_grow_locked`、`skb_bin_resize`、`skb_bin_resize_owner`、`skb_bin_update_max_len_cpu`、`skb_bin_max_len_work` |
| RX 反汇编交叉核对 | `packet_hook_rx`：`bl fp_packet_hook_udp_tap` → `bl consume_skb` → `ret`（`evidence/our_build_rx_disasm.txt`） |

**交付件**：`deliver/packet_hook.ko`（与构建产物同 sha）供 Boot #83 FIT 装配取用。

---

## 7. QEMU 回归（S-5；自有实例，已全部退出并清理）

### 7.1 (a) 内存回归

**a1：正式 #151 模块 + Boot #82 全栈 initrd（官方用户态，61 模块）**，内核 `build151/Image.gz` sha256 `f2bfb395…`：

| 用例 | 传输 | eth0 RX 包增量 | SUnreclaim 前→后 |
|---|---|---|---|
| TCP4 前向 | 162 MB | +116,994 | 16,084 → 16,216 kB（+132 kB） |
| TCP4 反向 | 162 MB | +114,419 | 16,216 → 16,220 kB（+4 kB） |
| TCP6 前向 | 158 MB | +115,535 | 16,220 → 16,184 kB（−36 kB） |
| TCP6 反向 | 170 MB | +120,862 | 16,184 → 16,184 kB（0） |
| **合计** | **652 MB** | **+467,810** | **净 +100 kB（噪声级）** |

若未修，467,810 × 960 B ≈ 449 MB；实测平坦。

**a2：#150-diag（SLUB_DEBUG+KMEMLEAK，QEMU-only）per-cache A/B**，同一内核、同一流量、fixed 与 unfixed 仅差 patch 04：

| 运行 | 传输 / RX 包 | `skbuff_small_head` | `skbuff_head_cache` | SUnreclaim |
|---|---|---|---|---|
| fixed（`2a163fff…`） | 87.1 MB / 63,069 | 138/253 → 138/253（**0**） | 163/240 → 144/144（**0 增长**） | 25,368 → 25,432 kB（+64 kB） |
| unfixed（`3a6b3059…`） | 17.1 MB / 12,378 | 69 → **12,673**（+12,604） | 80 → **12,738**（+12,658） | 22,580 → 42,588 kB（+20,008 kB） |

fixed 在 63k RX skb 下两缓存对象数完全不长；unfixed 的增长量与 RX skb 数一一对应（另有 kmemleak 簿记开销放大 SUnreclaim）。

### 7.2 (b) 功能回归（正式 #151 模块）

- **IPv4/IPv6 iperf**：见 §7.1 a1，四向全部 `iperf Done`，0 重传；TCP4 268–271 Mbit/s、TCP6 261–283 Mbit/s。
- **packet_hook UDP taps**（NETLINK 27，static `ph_listener`）：6 轮 × {MNDP 5678, RoMON 20561, DHCP 67, DHCP 68} = 24 包；结果 `G1=6`（dport 20561）、`G2=6`（5678）、`G3=12`（67/68），与发送完全一致。
- **bridge2 forward**：`br0` + `eth0`，STP off forwarding 下 `ping 10.0.2.2` 5/5，0% loss。
- **PPPoE**：未在本波 QEMU 执行。项目现有 PPPoE rig（`ppp_lifecycle/rig*`）绑定 #141 realdev 内核与专用 initrd，且 Boot #82 全栈 rootfs 无 pppd；本波不为此重建旧内核。曾尝试给 #151 全栈实例增加 QEMU hub 双网卡以复用 rig 拓扑，但官方用户态在启动后出现 bridge2/portman/dhcpclient 等服务 TRYTERM/DEAD（热插拔网卡扰动），dbgsh/SSH CLI 随之不可用，遂回退该尝试。语义上 PPPoE 会话帧（0x8864）不经过 ETH_P_IP ptype，PPP 解封装后的 IPv4 skb 走同一 `packet_hook_rx`，本修复统一适用；留待 Boot #83/后续板上 PPPoE 用例复核（见 §10）。
- **skb_bin grow-bounce 套件**（复用 grow 波 harness，替换为新模块）：`PH/TESTMOD/TG insmod rc=0`；`COUNT_GROW_9408=1`、`COUNT_GROW_16448=1`、`COUNT_CLOSE=2`、`COUNT_OPEN=2`、`COUNT_STOP=2`、`COUNT_OPENLINES=3`、`COUNT_CYCLE=1`、`COUNT_PCPU_9024=2`、`COUNT_PCPU_16064=4`、`COUNT_65920=0`；无崩溃（`CRASH_LINES=1` 唯一命中为内核命令行 `panic=-1` 假阳性）。C3 行为与 grow 波基线完全一致。

### 7.3 (c) 负对照

- **#151 正式内核 + 上一版 C3-only 模块 `7574042e…`**：TCP4 前向 142 MB，eth0 RX +101,998 包，SUnreclaim 14,688 → 112,320 kB（**+97,632 kB**，≈957 B/RX 包 ≈ 960 B）；TCP4 反向 148 MB 再 +7,716 kB（GRO 后数据 skb 约 8k 个）。复现研究波量级。
- **#150-diag unfixed**：见 §7.1 a2，两 skb 缓存各 +12.6k 对象。

### 7.4 (d) 无二次释放 / 历史 R-03 场景

- **bridge2 非转发分支**：`br0` STP on，`eth0` 加入后处于 LISTENING，期间发送 120 个 IPv4 UDP 包（MNDP/RoMON/DHCP）。这些帧由 `br_handle_frame` 默认分支交给 `custom_packet_hook_rx()`（历史 WP10 双释放路径）；`ph_listener` 收到 `G1=30`、`G2=30`、`G3=60`，与发送数完全一致；随后 `kfree_skb_reason()` 正常返回，无 BUG/Oops。证明本波未把 consume 加回 `custom_packet_hook_rx()`，历史豁免保持。
- **主路径**：468k IPv4/IPv6 RX skb、grow 套件 600 帧、bridge ping，`dmesg` 崩溃扫描均为 0（仅内核命令行假阳性）。
- **结论**：未引入二次释放；TX 与未匹配路径的引用核算未改变。

清理：4 个 QEMU 实例（fixed/c3only/diag-fixed/diag-unfixed）与 grow 实例均退出；2 个自建 iperf3 server 已 kill；socket/pid 文件已删；未触碰其它波次 QEMU 与既有 5201 iperf3。

---

## 8. S-1 文书

### 8.1 冻结豁免

- 文件：`pkthook_consume_20261211_exemptions.yaml`（sha256 `5939c2961ff63925500d3e37caee15598d899ac6609c7a1388ee5b1b002c1ce7`）
- 条目：`PH-RX-CONSUME-BALANCE`
  - 理由：官方 0x101488/0x101568/0x1014d4 指令级引用递减；vendor deliver_skb 无条件 inc；我方缺失。
  - 影响面：仅 `packet_hook/main.c: packet_hook_rx()`，一行 consume + 注释；导出符号/ABI/其它模块不变。
  - 历史：显式记录 R-03 #1 是 `custom_packet_hook_rx`（WP10 BR-03）而非本路径，且逐版本证明本路径从未有 consume。
  - 扫描：附官方 ptype 清单与逐路径结论；明确 PTP/custom/IPv6/proto_agr 无需修改。
  - 验证：本报告 §6/§7；回退 patch 04。
  - 偏差：`consume_skb` vs 官方 `refcount_dec`（users>1 时等价，标准表达）；custom 净零语义；无板上验证（Boot #83）。

### 8.2 台账

追加行 `XG040G-PKTHOOK-RX-CONSUME` 到 `git/opros_build/docs/campaign/ledger/results.jsonl`；`status=QEMU-PASS`，`board_step=PLANNED-BOOT83-PENDING`。

---

## 9. 交付件与 R-08 镜像

| 项 | 路径 / sha256 |
|---|---|
| 正式模块（Boot #83 取用） | `/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/pkthook_consume_20261211/deliver/packet_hook.ko` |
| 模块 sha256 | `f804fb0350bb7b29771e68f61c6709d47a4cc7a0a5a45712823bf15d523bc456`（1,411,896 B，vermagic `6.18.60 SMP mod_unload aarch64`） |
| 可回退 patch | `patches/04_packet_hook_rx_consume_balance.patch`（`45a2bd93…`） |
| 豁免 | `pkthook_consume_20261211_exemptions.yaml`（`5939c296…`） |
| REA 语料 | `rea/f0x101488.json` 等 14 个；文字摘录 `evidence/rea_*.txt` |
| QEMU 日志 | `qemu/fixed-mem2.log`、`qemu/c3only-mem.log`、`qemu/diag-fixed-mem.log`、`qemu/diag-unfixed-mem.log`、`qemu/tap-listener.log`、`qemu/console-fixed.log`、`qemu/console-grow-consume.log` 等 |
| R-08 Windows 源镜像 | `E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod\packet_hook\main.c` = `f5a0171f…`；`skb_bin.c` = `001dce89…`（源 only，无构建产物） |
| 源树（canonical） | `git/opros_fwdfast/modules/packet_hook/main.c` 与 `work/fwdfast_kmod/packet_hook/main.c` 同为 `f5a0171f…`（工作树修改，未提交） |

---

## 10. 偏差与限制（S-13 诚实边界）

1. **consume_skb vs refcount_dec**：官方 0x1014c8/0x101568 是 `refcount_dec(&skb->users)`；我方用 `consume_skb(skb)`。在本路径 users 恒 >1（核心持原始引用），两者行为等价；consume_skb 是内核对 ptype 消费引用的标准表达。未选择直接 `refcount_dec` 是为了保持内核 API 语义与可读性。
2. **PPPoE 未在本波 QEMU 覆盖**：现有 rig 绑定 #141 realdev 内核/专用 initrd，Boot #82 全栈 rootfs 无 pppd；不为此重建旧内核。尝试把 rig 的双 hub 网卡拓扑移植到 #151 全栈实例时，官方用户态服务在启动后约 2 分钟内被终止（bridge2/portman/dhcpclient 等 TRYTERM→DEAD），dbgsh/SSH CLI 失效，说明该 rig 不能直接平移到 #151；回退后其余回归不受影响。修复位于 ETH_P_IP ptype 层，对 PPP 解封装后的 IPv4 同样生效；Boot #83 可安排板上 PPPoE 会话用例（该场景不依赖本次未覆盖的 QEMU 平移）。
3. **IPv6 tap parity 是结构性结论**：官方与我方均无 ETH_P_IPV6 注册；QEMU 无法为 guest 建立 IPv6 UDP hostfwd（QEMU 8.2 不接受 IPv6 guest 地址的 hostfwd），故未做“IPv6 MNDP 不应进 G2”的注入式验证；以 REA 清单 + 源码 + IPv6 iperf 内存平坦三条证据支撑。
4. **诊断内核**：per-cache 证据来自 #150-diag（SLUB_DEBUG+KMEMLEAK，仅 QEMU），其 kmemleak 元数据放大 SUnreclaim 增量；正式 #151 模块的 SUnreclaim 测量为 652 MB/468k RX 平坦。诊断内核与诊断模块绝不上板。
5. **未上板**：Boot #83 由主 agent 调度；板上预期 SUnreclaim 斜率从 ~11.8 kB/s（管理口 RX 驱动）降至 <0.5 kB/s，需以实板验收。
6. **QEMU 负对照的二进制**：`7574042e` 为 Boot #81/#82 时代逐步构建的 C3-only 模块（同 #151、同源 skb_bin.c），与正式模块仅差 patch 04；这使负对照只归因于 consume 一行。

---

## 11. 附录：本波文件清单

文件 sha256 见 `SHA256SUMS`。主要目录：`rea/`（REA JSON）、`evidence/`（文字证据）、`patches/`（patch 04 与 pre 源）、`build/`（构建日志、diag A/B 模块）、`qemu/`（运行脚本、initrd、日志、listener）、`deliver/`（正式模块）。
