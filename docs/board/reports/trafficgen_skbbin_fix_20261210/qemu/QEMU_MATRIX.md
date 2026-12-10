# QEMU matrix — traffic_gen / packet_hook skb_bin fix (S-5)

- Host: ax3lab, QEMU 8.2.2 aarch64 virt, kernel = build150 Image.gz (sha256 d1c0de6a...), DTB virt-qemu-2g2c.dtb
- Own instance only: sockets /tmp/tgskb_*; no AX3 QEMU touched; instances exited and sockets removed.
- Driver: tg_test.c (static aarch64), drives SET_GLOBAL/SET_PORT/ALL_CTL/GET_COUNTERS/GET_STATS and SIOCSIFMTU.

| # | 用例 | 期望 | 实测 | 判定 |
|---|---|---|---|---|
| (i) | insmod <new packet_hook>; insmod <new traffic_gen> | 全局 skb_bin 类不变；无 65920 日志 | dmesg 仅 `traffic_gen: loaded (2 CPUs)`；PRE_TEST_65920_COUNT=0 | PASS |
| (ii) | SET_PORT frame 4000 @ eth0 mtu 9000 | 官方 set-stream grow：`bigger dummy mtu 9000` + request(9014) | `skb_bin: max frame length 9408`（round_up(9014+0x180,64)） | PASS |
| (ii-b) | mtu 16000；SET_PORT frame 9500（> 当前帧容量 9024） | release-first 再 request；无 duplicate 告警 | `bigger dummy mtu 16000` + `max frame length 16448`；无 `(update)` 日志 → release 已清项 | PASS |
| (iii) | ALL_CTL start 3 s → 停止 → 计数 | 生成路径仍工作 | GET_COUNTERS PKTS=600 BYTES=5700000（600×9500）；GET_STATS 完全一致 | PASS |
| (iv) | 负对照：旧 packet_hook 2d6febbb + 旧 traffic_gen f40c0447 | insmod 即 65920 bump | `skb_bin: max frame length 65920`（count=1） | PASS（复现根因） |

- 崩溃扫描：`dmesg | grep -E "Oops|BUG:|Kernel panic|Call trace"` 唯一命中是内核命令行里的 `panic=-1`（假阳性）；真实 0。
- 证据：console.log（新模块）、console_old.log（负对照）、initrd-tg.cpio / initrd-tg-old.cpio、tg_test.c、SHA256SUMS.qemu。
- 说明：QEMU 用 `host_mtu=16000` 使 virtio-net 允许 9000/16000 MTU；板卡 en7581 的 MTU 场景另以 Boot #81 `/export` 触发加载验证（不触发 grow 路径）。SET_PORT 驱动使用本移植已恢复的 ioctl ABI（idx==ifindex 槽位），非官方 userspace 调用路径，仅用于本模块数据面回归。
