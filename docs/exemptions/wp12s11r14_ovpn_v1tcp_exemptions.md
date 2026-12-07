# ovpn TCP 两条豁免条目 — APPLIED 记录（Wave 2-C）

- 文档 ID：`OVPN-W2C-EXEMPTIONS-20261207`
- 日期：2026-12-07（`ax3lab` 本地时间 CST）
- 状态：**两条均为 APPLIED（已应用并验证）**；上一波 `OVPN-V1TCP-QEMU-20261207` 文档中的“未应用提案”至此关闭。
- 边界：零上板、零继电器/串口/TFTP/板锁；官方 rootfs/NPK/`/nova/*` 零修改；未做 git 操作。源码修改仅限 `$R/ovpn` 两个文件，且逐条有厂商 REA 证据与独立可回滚补丁。
- 路径别名：
  - `$D = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/ovpn_v1tcp`
  - `$R = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod`
  - `$K = /home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev`
  - `$P = /home/free/xg-040g-md/fwdfast_rea/work/pseudocode/bndl__ppp__lib__modules__5.6.3__misc__ovpn/functions`

## 0. 复核基线（官方二进制身份）

| 项 | 值 |
|---|---|
| 官方模块 | `$K` 无关；官方 rootfs `bndl/ppp/lib/modules/5.6.3/misc/ovpn.ko` |
| sha256 | `e5d94acc00eec860a66e099e9286069362a35178750976b7778ba70ab8ffa2d2`（46,800 B） |
| REA 提供者 | Ghidra 12.2；analysis_profile `79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8` |
| 本轮重跑 | 2026-12-07，REA CLI 6.10.1（`tools/node` v26.13.1 + `tools/jdk25` + `tools/ghidra_tmp/ghidra_12.2_PUBLIC`）；证据落盘 `$D/rea_verify/` |

---

## 1. EX-OVPN-TCP-RX-DRAIN-01（TCP 数据帧入队后从不 drain/投递）

- **状态：APPLIED（2026-12-07）**
- **对象**：`$R/ovpn/ovpn_socket.c` → `ovpn_read_stream()`
- **厂商 REA 证据（本轮复核）**
  - 函数：`0x102e80` `ovpn_socket_read`，body 范围 `0x102e80-0x103437`。
  - fresh REA evidence_id：`ev_b1f8229a5a1353d0c3e5181981d4c6bd3502bc69cbec7d154e465917be1b5125`。
  - 语料：`$P/0x102e80.c`（sha256 `192c069b06a94a0c57b077c0a2940779d877368a8c3de0123255831e97fd7428`）；本波重跑落盘 `$D/rea_verify/0x102e80.c` / `0x102e80.json`。
  - 行为映射：
    1. `*(short *)(sock + 4) != 1`（非 `SOCK_STREAM`）走 **UDP 分支**；其 drain 循环 `LAB_00102f30`（`ovpn_skb_ring_pop` + `FUN_001014e0`）只在 UDP 分支。
    2. **TCP 分支**是状态机：`socket+0x80`=state、`+0x88`=当前写指针、`+0x90`=剩余字节、`+0x94`=3 B 头缓冲、`+0xa0`=rx_skb；`state==1` 时直接调用 `FUN_001016ec`（`0x1016ec`，单包解密）→ `FUN_001014e0`（`0x1014e0`，投递；其尾部 `0x101628` 调用 `netif_rx_ni`），即**读状态机内同步解密并投递**，不依赖延迟 rx 队列。
    3. 辅助证据：`$P/0x1016ec.c` sha256 `124d873393cc54ca1c6bd8982f97f7757c616d53ea2004e318b7f273f480acc9`；`$P/0x1014e0.c` sha256 `f8137a75a297cca70f7401405ecd395df6bbec54613cfae7bc124d036cb391b8`。
  - 恢复实现差异：数据帧经 `ovpn_queue_rx()` 入 rx_ring + decrypt workqueue，而 `ovpn_socket_drain_rx()` 只在 while 循环正常结束后调用；实际循环总以 `kernel_recvmsg()==-EAGAIN` 的 `return n` 早退，drain 永不执行 → RX 恒 0。
- **应用补丁**：`$D/patches_applied/ex-ovpn-tcp-rx-drain-01.patch`，sha256 `0023f176f57430fefe7d9405ddef9ded7e1961c5137603e98c7cac51852503ea`。
  - 实现：新增 `int rc = 1;`，把 `ovpn_read_stream()` 内全部早退（NOT-ACTIVE、`n<0`、`n==0`、`flen==0`、V2 短包、控制/数据 skb 分配失败、各 `kernel_recvmsg` 读失败、无 cryptos）统一为 `rc=…; goto out;`，`out:` 先 `ovpn_socket_drain_rx(s)` 再 `return rc`。返回值与原各路径逐一保持一致。
  - **未触碰** `n < 3` 半包头分支（见 §3 待证）。
- **源码 before/after**
  - before：`ba3c8624de0bf038b9f351520add6c540114eab72828a3931bbdeebaaffd37f1`（24,661 B）
  - after ：`72181154f8367a02854684e9d66d5a0946a3ed88de2ae710ca7b12211f2b4a54`（25,044 B）
- **验证（QEMU，#147 + Boot #52 initrd + 新 ovpn.ko `c7f06dab…`）**
  - 行 c（V2/CBC/TCP）kprobe：`rd=19 q=21 dw=19 d1=21 dl=21`（修复前 `dl=0`）；RouterOS↔peer 双向 ping 5/5；隧道 HTTP 200（marker）；0 EBADMSG；RX 1322 B/22 包。
  - 行 e（V1/CBC/TCP）：opcode 6 双向 27/16 帧；双向 ping 5/5；HTTP 200；0 EBADMSG。
  - UDP 回归（a/b/V2C/V2G）全 PASS，证明只影响 TCP 早退路径。
- **回滚**
  1. `cd $R/ovpn && patch -R -p1 < $D/patches_applied/ex-ovpn-tcp-rx-drain-01.patch`（源回到 `ba3c8624…`；`patches_applied/pre/ovpn_socket.c` 亦为逐字节副本）；
  2. 或直接恢复旧模块 `ea47284c…`（`$D/build/ovpn.ko.prefix.ea47284c`）；
  3. 若重建：先备份 `$K/Module.symvers`，构建后立即恢复并复核 `b2d2f7c8…`/565,219 B。

---

## 2. EX-OVPN-TCP-GCM-AAD-02（GCM/TCP 发送把 2 B 长度前缀算入 AEAD AAD）

- **状态：APPLIED（2026-12-07）**
- **对象**：`$R/ovpn/ovpn_crypto.c` → `ovpn_xmit_prep_gcm()`
- **厂商 REA 证据（本轮复核）**
  - 函数：`0x102998` `xmit_prep_gcm`，body 范围 `0x102998-0x102b8b`。
  - fresh REA evidence_id：`ev_5b9db686e475ca7dd393ed24e7410dce7ac57a7516ad1febe4ee6eab9188cde3`。
  - 语料：`$P/0x102998.c`（sha256 `f9be9585adf4a5ef71f6d4fc702fbaa64a3e4afb4dd5a42a4a1d414d309be796`）；本波重跑落盘 `$D/rea_verify/0x102998.c` / `0x102998.json`。
  - 行为映射：
    1. `uVar12 = hop`（V2=4，V1=1）；`uVar1 = hop + 2` 仅当 `*(short *)(sock+4) == 1`（`SOCK_STREAM`），即 TCP 2 B 长度前缀；UDP 时 `uVar1 = hop`。
    2. V2 分支：`uVar10` 初值 = `prefix`；`if ((*(uint *)(s+0x50) & 2) != 0) uVar10 = uVar10 - uVar12;` → **`lVar11 = skb->data + (prefix - hop) = skb->data + tcp`**，即 AAD 起点跳过 TCP 长度前缀。
    3. SG0 长度 `uVar5 = iVar8 + 4`（V2=iVar8(4)+4=8；V1=iVar8(0)+4=4）；布局断言 `prefix + 4 + authsize + plain == skb->len`。
  - 恢复实现差异：V2 分支 `aad = pkt; aadlen = 8;` 把 `[2 B len][V2 头 4][pid 前 2]` 作为 AAD，且 tag/密文位置整体比厂商早 2 B；OpenVPN 2.4.7 服务端剥离长度前缀后 AEAD 校验必败（修复前 peer 报 13 次 `AEAD Decrypt error: cipher final failed`）。
- **应用补丁**：`$D/patches_applied/ex-ovpn-tcp-gcm-aad-02.patch`，sha256 `b442301ef58a26d3f66e8a0a5efd0afd1bafd79eecb3b599c106f7a5a570469c`。
  - 实现：V2 分支改为 `aad = pkt + tcp; aadlen = 8;`（UDP 时 `tcp=0`，等价 `pkt`，无行为变化；V1 分支不变）。
- **源码 before/after**
  - before：`289ea7fb91419d62b3f02534ac44afa48c72acb04391aaeb99e0aace45dfaa73`（23,720 B）
  - after ：`881c1f84bb8e1655fef27f6b71ebbed3d5a7e0ca3ce7aa0fb331a328671d9b3f`（23,972 B）
- **验证（QEMU）**
  - 行 d（V2/GCM/TCP）：peer `AEAD Decrypt error` **0 次**（修复前 13 次）、`bad packet ID` 0、`Decrypt error` 0；RouterOS↔peer 双向 ping 5/5；HTTP 200；opcode 9 双向 28/19 帧；RX 657 B/10 包。
  - 回归行 V2/GCM/UDP（v2g）：PASS（opcode 9 双向 26/19；0 AEAD），证明 `tcp=0` 时该改动不改变 UDP 线格式。
- **回滚**
  1. `cd $R/ovpn && patch -R -p1 < $D/patches_applied/ex-ovpn-tcp-gcm-aad-02.patch`（源回到 `289ea7fb…`）；
  2. 或恢复旧模块 `ea47284c…`；重建须遵守 symvers 纪律。

---

## 3. 未关闭的待证项（未修复，按任务书不得扩改）

- `EX-OVPN-TCP-PARTIAL-HDR`（上一波 §5.3，**仅待证，无豁免编号/未应用**）：恢复实现 `if (n < 3) continue;` 对 TCP 半包头/短读的处理与厂商 `+0x80/+0x88/+0x90/+0x94` 状态机不一致；本轮 QEMU 未触发（peer 侧每帧分段清晰，`n<3` 路径无命中）。板级 TCP 分段不保证边界，保留风险，待后续以状态化解析器或 `MSG_WAITALL` 语义专项处理。

## 4. 签核

| 条目 | 证据 | 补丁 | 源码 before → after | QEMU | 状态 |
|---|---|---|---|---|---|
| EX-OVPN-TCP-RX-DRAIN-01 | REA 0x102e80（ev_b1f8229a…） | 0023f176… | ba3c8624… → 72181154… | 行 c/e PASS，kprobe dl=21 | **APPLIED** |
| EX-OVPN-TCP-GCM-AAD-02 | REA 0x102998（ev_5b9db686…） | b442301e… | 289ea7fb… → 881c1f84… | 行 d PASS，0 AEAD | **APPLIED** |
