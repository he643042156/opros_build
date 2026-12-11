#!/usr/bin/env python3
"""Append the SET_PORT ABI section to traffic_gen NOTES.md (LF preserved)."""
import sys

src, dst = sys.argv[1], sys.argv[2]
data = open(src, "rb").read()
add = """
## SET_PORT ABI 修正（2026-12-11，S-1 豁免）

**根因**：移植 SET_PORT 按 `ifindex@+0x00 / frame_len@+0x04` 解析 0x3d0
请求；官方 `traffic_gen_ioctl 0x101430` 的指令级布局是
`mode@+0x00 / ifindex@+0x04 / slot@+0x08 / frame_len@+0x10`（0x1016e0 /
0x1016b0 / 0x1016c0 / 0x101724）。官方 CLI 的 packet-size 请求被移植读成
`frame_len=2`（=ifindex），`tg_bin_prepare` 早退 → skb_bin 永不增长 →
C3 grow-bounce 无法经官方 CLI 触发。

**官方语义（REA 0x101430）**：

- slot >= 0x32、端口不存在（`FUN_0010080c` 按 +4 ifindex 查 dev_state 链）
  → `-EINVAL`（0x1016c4/0x1016cc，w19=0xffffffea）；
- `mode==0`：清除该 slot 的流配置（0x1016f4 → 0x101ac8），不做尺寸检查；
- `mode!=0` 且 slot 已有效（config+0x58 != 0）→ `already valid`，
  `-EINVAL`（0x1016fc）；
- 设备 `dev->l2mtu`（+0x22c）非 0：仅当 `l2mtu + 0xe < frame_len` 拒绝，
  **不增长**（0x101720/0x10172c）；
- `l2mtu == 0`：仅当 `frame_len` 超过当前 skb_bin 容量或 `dev->mtu + 0xe`
  时进入增长；若 `DAT_001034a8`（已记录 dummy mtu）< `dev->mtu`：
  `rtnl_lock; release("trafficgen"); DAT=tg_bin_len=dev->mtu;
  printk("bigger dummy mtu %u"); skb_bin_request("trafficgen", mtu+0xe);
  rtnl_unlock`；随后仍超限 → `too big packet for %s`，`-EINVAL`
  （0x101768–0x1017d0）；
- skb_bin 请求名是官方 rodata 字符串 `"trafficgen"`（0x103280，0x1017a0），
  misc 设备名仍为 `traffic_gen`。

**本移植**：结构前缀按官方偏移解析；新增 mode/slot 语义、l2mtu 短路分支与
already-valid 拒绝；`tg_bin_prepare` 按官方顺序重排（mtu 驱动增长、仍超限
-EINVAL）；skb_bin 请求/释放改用 `TG_BIN_NAME="trafficgen"`。无 dev_state
时的“按帧长自增长”安全扩展保留并标注。

**遗留偏差**：0x3d0 的 L2/头部模板字段映射（官方 `cfg+0x28` 头长、
`cfg+0x2c` 42B 头模板、`cfg+0x3a0/+0x3b0` ethertype）未在本波重解，
`tg_build()` 的 L2 头仍由本移植自组；与本波 grow/bounce 判定无关，
单列后续 builder 偏移审计。
"""
open(dst, "wb").write(data + add.encode())
print("notes written", len(data + add.encode()))
