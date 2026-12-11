# NETFIX 厂商私有面恢复报告（XT-CUSTOM / GENL-WGLOG / PRIV-894D）

- 文档 ID：`XG040G-NETFIX-VENDOR-20261211`
- 日期：2026-12-11（CST）
- 角色：NETFIX 战役 vendor-REA 批次（S-7 五步：REA→源码→构建→QEMU→入库；**未上板、未 commit**）
- 服务器根：`R=/home/free/xg-040g-md/fwdfast_rea`
- 波次目录：`C=$R/work/pon_campaign/netfix_vendor_20261211`
- 规则：R-01（官方 7.26beta7 二进制行为为权威）、R-07/S-10（REA first）、R-10（诚实负结果）、S-13（负结果方法学回溯）、S-5（QEMU 预验证）、S-15（全部种子 REA 缺口都要修，R-02 仅优先级）
- 内核基线：**#152**（`build151`，release `6.18.60`，`Module.symvers` sha256 `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530`）
- 工具链：`/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl`（GCC 14.4.0）；REA 6.10.1 + Ghidra 12.2（服务器端）

---

## 0. 判定总表

| 缺口 | 判定 | 一句话 |
|---|---|---|
| `XG040G-NET-XT-CUSTOM` | **PASS（模块级）** | `xt_ein(EINAT)`、`ipt_psd`、`ulog/ipt_ulog/ebt_ulog`、`snif/ipt_snif/ebt_snif` 全部源码恢复/移植并构建；QEMU 加载、注册、psd 真实扫描匹配、ULOG netlink 消息、SNIF 线上格式全部 PASS；**EINAT 数据面 target 未做 conntrack 级端到端**（诚实 deferred）。 |
| `XG040G-NET-GENL-WGLOG` | **PASS** | 官方 provider 确定为厂商 `wireguard.ko` 内的 `logger.c`（GPL 7.25.1 patch 原文）；按官方位置在 6.18 wireguard 中恢复 `wglog` genl 族（family id 26 / 组名 `wglog` / group id 9），QEMU 创建/删除 WG 接口收到 `Interface created/deleted` 多播事件。 |
| `XG040G-NET-PRIV-894D` | **PASS（内核兼容面）** | 官方 5.6.3 `dev_ifsioc` 语义 = `netif_device_present → ndo_change_l2mtu(ifr_mtu) → IFF_UP 则 NETDEV_CHANGEL2MTU`；因 6.18 `struct net_device_ops` 无空洞（0x2a8 全满），采用**ABI 零风险 registry 兼容层**（见 §4）；QEMU 原生与 **32 位 compat** ioctl 均命中 handler+notifier，卸载 handler 后 EOPNOTSUPP，不存在设备 ENODEV。 |
| 种子 S-13 负项复核 | **PASS** | 未发现“官方其实不注册 wglog”之类反证；相反，官方 7.26 `wireguard.ko` 命中 `wglog` 2 次，GPL patch 给出完整 family 源码，属真实缺口。 |

**合计**：3/3 项闭环（其中 EINAT 数据面与每设备 l2mtu 回落为诚实 deferred）；新增 `.ko` 11 个、内核补丁 2 个、QEMU 测试模块 2 个、测试程序 5 个。

---

## 1. 方法、合规与证据等级

1. **REA-first**：所有官方二进制结论来自服务器端 REA 6.10.1 + Ghidra 12.2（`inspect-kernel-module`、`decompile-all`、`read-bytes`、`decompile`、`xrefs`、`search`）。裸 `readelf/objdump` 仅在 REA 之后用于交叉核对（文中标注 cross-check）。
2. **伪代码语料**：官方 7.26beta7 模块的全量 `decompile-all` 语料位于 `$R/work/module/{xt_ein,ipt_psd,ipt_ulog,ipt_snif,ebt_ulog,ebt_snif,ulog,snif}`（REA profile `79602b89…`）；本波直接读取该语料，并对关键模块补充 `read-bytes`/符号/结构布局核对。
3. **GPL 源裁定（S-7 ①）**：官方 GPL 7.25.1 源码包（Windows 存档 `gpl-7.25.1-src/mikrotik-gpl-7.25.1/2025-03-19/`，服务器同源树 `/home/free/ros-work/linux-5.6.3-mtk` + `linux-5.6.3.patch`）：
   - **有源**：`ipt_psd/`、`ulog/`（`ulog.c`、`ipt_ulog.c`、`ebt_ulog.c`、`ulog.h`）；`wglog` 在 `drivers/net/wireguard/logger.c`（patch 新增）。
   - **无源（必须 REA 恢复）**：`xt_ein.ko`、`snif.ko`、`ipt_snif.ko`、`ebt_snif.ko`——GPL 包与 patch 全文 0 命中。
4. **构建卫生**：全部单模块构建前后备份/恢复 `build151/Module.symvers`（sha 前后均为 `d2af9a22…`，0-diff）。
5. **QEMU 隔离**：自有实例（socket `/…/qemu/serial_main.sock`，端口 22841/22842/22843/22844），未触碰其他战役 QEMU；冒烟后已 stop 并删除 socket。QEMU 内核为 #152 源码 + 本波 894d 补丁的私有构建（见 §4.4）。
6. **未上板、未 commit、未改官方二进制**。

---

## 2. `XG040G-NET-XT-CUSTOM`

### 2.1 xt_ein（EINAT，endpoint-independent NAT）

**官方身份（REA）**：`rootfs/lib/modules/5.6.3/net/netfilter/xt_ein.ko`，sha256 `0dba84ac846074e5115408dddbc50c5cc5c7bdc6bf636716b8e4e9afd3b87f57`。

**注册 ABI（REA `read-bytes` 0x102698 + 符号交叉核对）**：

| 字段 | 值 |
|---|---|
| name / revision / family | `EINAT` / 0 / `NFPROTO_IPV4`(2) |
| targetsize | **20 (0x14)** |
| hooks | **0x11** = `1<<NF_INET_PRE_ROUTING | 1<<NF_INET_POST_ROUTING` |
| target / checkentry / destroy | `0x100838` / `0x1004a0` / `0x100458` |
| usersize / compatsize | 0 / 0 |

**用户态 20 字节 target 数据（由 target/checkentry 反推，源码 `src/xt_ein/xt_ein.h`）**：`type` 必须=1；`flags` bit0=显式地址区间、bit1=显式端口区间、bit2=仅随机端口；`addr_min/addr_max`（`__be32`）；`port_min/port_max`（`__be16`）。

**内核行为契约（REA 全函数恢复）**：
- `init_module`：`alloc_ordered_workqueue("xt_ein", WQ_MEM_RECLAIM)`（官方常量 0xe000a = UNBOUND|MEM_RECLAIM|ORDERED|LEGACY）、`xt_register_targets(EINAT,1)`。
- `ein_check_entry`：`targinfo->type != 1 → -EINVAL`；`nf_ct_netns_get(net, family)`；模块级计数首次 1→`ein_init_nl_sock()`。官方 destroy **只减计数/关 socket，不调用 `nf_ct_netns_put`**（按二进制镜像，不修正）。
- `ein_target`：POST_ROUTING=SNAT / PRE_ROUTING=DNAT，其余 hook 返回 `XT_CONTINUE(-1)`；非 UDP：SNAT 返回 0（DROP）、DNAT 返回 -1；读取 `ct->tuplehash[ORIG/REPLY]`（REA 偏移与 5.6.3 `nf_conn` 布局逐项一致：src IP@0x20、src port@0x30、dst IP@0x34、dst port@0x44、reply src port@0x68、reply dst port@0x7c、status@0x80、ct_net@0x90、mark@0xb0）。
- 两张 256 桶哈希表：`by_addr` 键 (src IP, src port host)，hash `ein_hash_ap()`（官方 FUN_001005a0 逐位转写）再 `*0x61C88647>>24`；`by_port` 键 nat_port，`nat_port*0x61C88647>>24`。连接对象含 tuple 链表（每条 40B `nf_conntrack_tuple`）与计数；`ein_confirm_conn` 用 `nf_conntrack_find_get(nf_ct_net(ct), &nf_ct_zone_dflt, tuple)` 清理已死 conntrack，最后一个 tuple 死亡即释放映射。
- SNAT 端口选择：显式区间或 0x400..0xffff；bit2=仅随机；否则先试原端口；探测循环与官方 LAB_00100a40 逐行对应。成功后 `ct->status |= 0x200000`（官方私有位），新映射使用 `ct->tuplehash[REPLY].tuple.dst.u.all` 作为 nat_port。
- DNAT：`__ip_dev_find(nf_ct_net(ct), orig dst IP, true)` 取 ifindex（失败回退 `state->in->ifindex`），按 (ifindex, orig dst port) 查 `by_port`；命中且存活则 `nf_nat_setup_info(MANIP_DST)` 重写为 `entry->addr:entry->nat_port`，成功置 `ct->status |= 0x100000`。
- ctnetlink 监听：`sock_create(AF_NETLINK, SOCK_RAW, NETLINK_NETFILTER)`；`bind(nl_pid=0, nl_groups=0xc)`；`sk_data_ready` 解析 `(nlmsg_type & 0xf)==2`、`nfgen_family==AF_INET` 的 DELETE 事件，嵌套属性类型：外层 1/2 = orig/reply，内层 1=IP/2=PROTO，IP 内 1=src/2=dst，PROTO 内 1=proto/2=sport/3=dport（按官方二进制实现的编号，不按上游 ctnetlink 枚举 6 修正）；UDP 事件暂存后 `queue_delayed_work_on(WORK_CPU_UNBOUND,…,10)` 由 `ein_cleanup_expired_conns` 从映射中摘除对应 orig tuple。

**6.18 适配**：`prandom_u32()` 已移除→`get_random_u32()`；`kmem_cache_alloc(kmalloc_caches[…])`→`kmalloc/kzalloc` 同尺寸；NULL conntrack 保护（官方会解引用，未跟踪包不在预期路径）；`nf_conntrack_find_get` 引用用 `nf_ct_put()` 平衡。

**源码/产物**：`src/xt_ein/{xt_ein.c,xt_ein.h,Makefile}`；`kos/xt_ein.ko` sha256 `c671944669fc1b47389df1e9997a9e85c6d5c75b5dfca67c9699bec3fc351149`（vermagic `6.18.60 SMP mod_unload aarch64`）。

**QEMU**：`NETFIX_TEST PASS REG EINAT targetsize=20`、`EINAT size 20`、`EINAT checkentry ret=0`（含 `nf_ct_netns_get` 与 ctnetlink 监听 bind）——`final_smoke2.txt`。**诚实 deferred**：EINAT 的 SNAT/DNAT 数据面需要真实 conntrack（`nf_conntrack_alloc/init` + 已确认 ct），本波未构造，留板级/QEMU 深度用例；console `.mem` 确认 `endpoint-independent-nat` 可见，属功能级特性。

### 2.2 ipt_psd

- 官方：`net/ipv4/netfilter/ipt_psd.ko` sha256 `e96d7e482d319212bc71bd65aa41f31b589f967c525a688117920a5b1701761f`；REA `read-bytes` 注册项：`psd` rev0 family 2，matchsize **12**，无 checkentry 之外特殊项——与 GPL 源 `ipt_psd.h: struct ipt_psd_info {u32 weight_threshold, delay_threshold; u16 lo_ports_weight, hi_ports_weight;}` 完全一致。
- 源码：`src/ipt_psd/`（GPL 7.25.1 移植；`bool match(const skb*, par)`、6.18 checkentry 空 OOM 保护、fini 释放 state 的偏差已在文件头注明）。
- 产物：`kos/ipt_psd.ko` sha256 `aae5eb4581a19c3d81d9a6f1c8f263d43460ac27f94fc59009cf2038a6e57697`。
- QEMU：注册 size12 PASS；构造同一源 IP、目标端口 22→23 的两个 TCP SYN，`psd` 第二次返回 true（扫描判定）PASS；checkentry 初始化 state PASS（`final_smoke2.txt`）。
- console `.mem` 出现独立 `psd` 字符串（可达），CLI 级规则端到端留板级。

### 2.3 ulog 家族（misc/ulog + ipt_ulog + ebt_ulog）

- 官方：`misc/ulog.ko` sha256 `92038d672229e877bbfcd3662fe428752b6a0ea82eb485e02d358952e2df765f`；`ipt_ulog.ko` sha256 `b44645c849caa4aa8ed0e26805cdf78916a45df8e7c8fffb7c840ea6887d14e0`；`ebt_ulog.ko` sha256 `0cbe83dfa12430f3ea3ee16b93c3e5c39583706c041dd91741c85f79d3d324d1`。
- **7.26 ABI 相对 GPL 7.25.1 的扩展（REA 反汇编 + read-bytes 证据）**：
  - `struct ulog_info` = **64B**（GPL 仅 48B）：`nl_group@0`、`copy_range@4`、`qthreshold@8`、`prefix[32]@0x0c`、**vendor u32@0x2c**、**vendor char[16]@0x30**。后两者被原样复制到消息 data+0x94 / data+0x98（语义未由二进制确立，按 offset 命名 `ext_u32/ext_str`）。
  - `struct ulog_packet_msg` 头 = **0xa8B**（GPL 版无 mark/flags/zone/vendor 字段）：`0x00 indev,0x04 outdev,0x08 ingress_prio,0x0a egress_prio,0x0c prefix[32],0x2c type,0x2d mac[6],0x34 inphysdev,0x38 outphysdev,0x3c skb->mark,0x40 flags,0x44 ct,0x48/0x58/0x68/0x78 四个 ct 地址,0x88..0x8e 四个 ct 端口,0x90 (u32)(u16)ct->mark,0x94 ext_u32,0x98 ext_str[16],0xa8 payload`。
  - `flags`：无 ct 时 `ctinfo==IP_CT_UNTRACKED ? 0x100 : 1`；有 ct 时 `1<<(ctinfo%3+1) | (IPS_SRC_NAT?0x40:0) | (IPS_DST_NAT?0x80:0)`。
  - 官方 target 对空/越界 `nl_group` 打印 `"ULOG: invalid nl_group"` 并丢弃；`netlink_kernel_create(&init_net, NETLINK_NFLOG, groups=32)`；每包广播 group `nl_group 位号+1`；定时 flush `HZ/10`。
- 源码：`src/ulog/{ulog.c,ipt_ulog.c,ebt_ulog.c,ulog.h,Makefile}`（GPL 移植；6.18：`del_timer→timer_delete`、`from_timer→container_of`、`nf_bridge_get_physinif/physoutdev`、`skb->ingress_priority` 已移除故置 0、去除官方已修的 GPL `qlen` 死检查；`static_assert` 锁定 64/0xa8 与各字段偏移）。
- 产物：`kos/ulog.ko` `2149438f91dd95aeef974211eefbb2ccc2462f73c11187c0a526b8d1cc027252`、`kos/ipt_ulog.ko` `8163adc2edc6a31da6e1083a084d03043584624b75805cf128f3a15d220fa3d0`、`kos/ebt_ulog.ko` `f8dbb79a56c3e399e407a9aa69fbd7cf74e2463701d59b22f4f34f6c3f1dbf69`。
- QEMU（干净官方 initrd，无 roscompat）：三模块 insmod rc=0；`NETFIX_TEST PASS REG ULOG targetsize=64 / ULOG size 64`；用户态 `NETLINK_NFLOG` 组 1 监听收到 `type=111 len=228 payload_len=212`、`prefix=NETFIX type_byte=1`、`flags=0x1` → `ULOG_LISTEN PASS`（`final_smoke2.txt`）。
- **集成风险（诚实）**：roscompat 镜像内 `roscompat.ko` 注册了 `NETLINK_NFLOG` stub（dmesg：`roscompat: NETLINK_NFLOG stub registered`，且 43 引用不可 rmmod），导致 `ulog.ko` 在 roscompat 镜像上静默失败（`-ENOMEM`）。最终集成必须二选一：官方 ulog 家族替换 stub，或保留 stub 并豁免 ulog；本波不改 roscompat（跨战役冻结面）。
- console `.mem` 无 `ulog` 字面量（内核级 gate）；官方 net 的 action=log 走 ULOG 目标由 net target 表证实。

### 2.4 snif 家族（misc/snif + ipt_snif + ebt_snif）

- 官方：`misc/snif.ko` `f573fa085604073fe73866cdca131841d3aaf49d29a4f27c2cb50b1356430d9a`；`ipt_snif.ko` `b5242d74f0c1448f1d9733ff1cd494ecaef33c1e198b97006060cd0f01d0d7f0`；`ebt_snif.ko` `538cdc0f56329517a5a792def4c79a5898cb51ef3d07bbe927c66f1544068893`。
- **无 GPL 源**，全部按 REA 恢复：
  - 注册：`ipt_snif` 两个 `SNIF` target（family 2/10，size16，rev0，checkentry/destroy 分别 `snif_add/snif_remove`，target 返回 `XT_CONTINUE`）；`ebt_snif` 一个 `SNIF` target（family 7，size16，返回 `EBT_CONTINUE`）。
  - target 数据 16B：`mode@0`（0=原始帧模式，非 0=时间戳模式）、`addr@4`（`__be32`）、`port@8`（host 序 u32）、`ident@0xc`。
  - `snif_target`：先做自环避免（目标地址=任一 collector addr 且 UDP dport=collector port → 不再抓）；每 collector 用 `ip_route_output_ports` 取源地址；构造 IPv4/UDP（TTL 0xff，源/目的端口均为 collector port）经 `dst_output` 发出。
    - mode0 载荷：5 字节 `01 00 00 01 01` + 14 字节以太头 + L2/L3；无 L2 时合成零 MAC 头并以 `skb->protocol` 作 ethertype；VLAN 时按官方分支重建 `eth12 + vlan_proto + vlan_tci` 后复制 `network_header-2` 起 `(tail-network)+2` 字节。
    - mode1 载荷：`cpu_to_be32(ident)` + 4B NTP 秒（epoch 1900）+ 4B NTP 小数 + 原始 L3。
  - `snif_add/remove`：collector 去重 + 引用计数 + RCU 释放；`snif_destructor` 为 4 字节 no-op ret（官方符号大小证据），`skb->destructor` 用作环路标记。
- 源码：`src/snif/{snif.c,snif.h,ipt_snif.c,ebt_snif.c,Makefile}`（**偏差**：官方为每个 collector 缓存 dst；本移植每包路由、不缓存，线上字节不变，见文件头）。
- 产物：`kos/snif.ko` `0181d46ab063d22fef9d0290d34c29b29e42a0c387258b6b4fbc7fe5761817a6`、`kos/ipt_snif.ko` `2ab4948b48dd5ab81ff8375fc55c6692a976aa016bba05addb0573e3cc9e78d5`、`kos/ebt_snif.ko` `a93127a246fb0ed10a2d741ac6fedda0d716bad0f5aa41191108615f8c469bf1`。
- QEMU：三模块 rc=0；`SNIF targetsize=16`、checkentry=0；目标 127.0.0.1:5555 的 UDP 接收端收到 `len=63 bytes=01 00 00 01 01` → `SNIF_RECV PASS`（`final_smoke2.txt`）。
- console `.mem` 出现 `sniff-target`/`sniff-target-port` 字段（可达），CLI 全链留板级。

---

## 3. `XG040G-NET-GENL-WGLOG`

### 3.1 provider 裁定（S-13）

- 官方 7.26beta7 `rootfs/lib/modules/5.6.3/kernel/drivers/net/wireguard/wireguard.ko`（sha256 `af5c95365cf81498f1c556efd539c9c5a5b1a3c9867918f4231efb85fb9a9620`）内 `wglog` 字符串命中 2 次；上游 6.18 `wireguard.ko` 0 次。
- 官方 GPL 7.25.1 源码包内 `linux-5.6.3.patch` 第 228606–228700 行即 `drivers/net/wireguard/logger.c` 全文，第 736728–736751 行为 `include/uapi/linux/wireguard.h` 的 WGLOG 块；调用点：`device.c`(2)、`peer.c`(2)、`socket.c`(2)、`timers.c`(4)、`main.c` init/exit。**官方就是把它编译进厂商 wireguard.ko，而不是独立模块**。
- 结论：真实缺口；不存在“官方未注册 wglog”的反证。

### 3.2 实现（按官方位置嵌入 wireguard）

- 补丁 `kernel/0015-ros-wglog-vendor-genl.patch`（sha256 `a0d283d7d023f24cfea3458f9cf304c5c7c368af43354d3e976c0587b3a6c7f8`，380 行）：
  - 新增 `drivers/net/wireguard/logger.c`（官方实现逐行：genl family `"wglog"` v1、maxattr=5、一个 `"wglog"` 多播组、无 ops；`wg_log()` 加锁→vsnprintf(512)→`genlmsg_new(NLMSG_GOODSIZE,GFP_ATOMIC)`→属性 `LEVEL/MESSAGE/DEV_IFNAME/DEV_IFINDEX/PEER_PUBLIC_KEY`→`genlmsg_multicast(group 0)`；保留官方 genlmsg_put 失败泄漏路径）、`logger.h`、`wglog_uapi.h`（uapi 未打补丁时的 OOT 兼容定义）。
  - `Makefile += logger.o`；`main.c` init 调 `wg_logger_init()`、exit 调 `wg_logger_uninit()`；`device.c` 2 处、`peer.c` 2 处、`socket.c` 2 处、`timers.c` 4 处插入官方同文案 `wg_log(...)`。
  - 同时在补丁中把 WGLOG 块加入 `include/uapi/linux/wireguard.h`（官方 ABI 位置），`wglog_uapi.h` 用 `#ifndef WGLOG_GENL_NAME` 守卫避免重复定义。
- 产物：`kos/wireguard.ko` sha256 `7d3009acc9392ce0c56ed33f49e382864bc29a557849f288611bb56c6dd5f69f`（OOT 构建，vermagic `6.18.60 SMP mod_unload aarch64`，depends `udp_tunnel,ip6_udp_tunnel,libchacha20poly1305,libcurve25519`）。**内核树补丁为交付形态；本 .ko 为 OOT 预验证件，未来协调内核按补丁 in-tree 重编。**

### 3.3 QEMU 证据（`wglog_session3.txt`）

```
WGLOG_TEST attr type=0x2 len=10   (CTRL_ATTR_FAMILY_NAME="wglog")
WGLOG_TEST attr type=0x1 len=6    (family id=26)
WGLOG_TEST attr type=0x7 len=28   (MCAST_GROUPS)
WGLOG_TEST group name='wglog' id=9
WGLOG_TEST PASS family+multicast group
WGLOG_TEST wgnt0 ifindex=6
WGLOG_TEST event message='Interface created' -> PASS
WGLOG_TEST event message='Interface deleted' -> PASS
```
依赖模块（`libchacha20poly1305/libcurve25519/udp_tunnel/ip6_udp_tunnel`，取自 #152 构建）先行加载；`wireguard: WireGuard 1.0.0 loaded`。

---

## 4. `XG040G-NET-PRIV-894D`

### 4.1 语义裁定（官方 5.6.3，双证据）

- **GPL 补丁原文**（`/home/free/ros-work/linux-5.6.3.patch`）：`include/uapi/linux/sockios.h:736663` 定义 `#define SIOCSIFL2MTU 0x894D /* set net_device l2mtu */`；`net/core/dev_ioctl.c:744819`：
  ```c
  case SIOCSIFL2MTU:	/* Set the L2MTU of a device */
      if (!netif_device_present(dev)) return -ENODEV;
      if (!ops->ndo_change_l2mtu) return -EOPNOTSUPP;
      err = ops->ndo_change_l2mtu(dev, ifr->ifr_mtu);
      if (err) return err;
      if (dev->flags & IFF_UP)
          call_netdevice_notifiers(NETDEV_CHANGEL2MTU, dev);
      return 0;
  ```
  同补丁 `743682` 为 VLAN 的 NETDEV_CHANGEL2MTU 处理；`net/socket.c:753550` 把 `SIOCSIFL2MTU` 加入 compat ifreq 转换组。
- **官方 7.26 vmlinux REA**（`kernel726/pseudo_core/functions/0x62c2d0.c`，dev_ifsioc）：`netif_device_present` 检查 → `netdev_ops[+0x80]` 非空 → `ndo_change_l2mtu(dev, *(u32*)(ifr+0x10))` → 成功且 `dev->flags & IFF_UP` → `call_netdevice_notifiers(0x23)`；0x23 经 vendor 枚举核对 = `NETDEV_CHANGEL2MTU`。5.6.3 `struct net_device_ops` 布局核对 `ndo_change_l2mtu@+0x80` 成立。
- net 两个调用点（种子 REA `E14_priv_894d.md`）：`FUN_00041dd0`（接口初始化，取 netdev 字段 +0x40 写入 ifr_mtu）与 `FUN_000410f0`（set mtu/l2mtu，取 +0xf4）；均经 `nv::ifreqIoctl` 原样下发，32 位 ARM compat。

### 4.2 6.18 实现位置与设计裁决

- 官方在 **内核补丁**（`net/core/dev_ioctl.c` + `net/socket.c` + `sockios.h` + `net_device_ops`）中实现，不是模块。
- 6.18 `struct net_device_ops` 实测 **size 0x2a8，最后一个成员 `ndo_hwtstamp_set@0x2a0`，全结构 8B 槽无空洞**（本波用 #152 预处理器+offsetof 模块实测 85 个成员）。若按官方位置追加 `ndo_change_l2mtu`：
  - 读取新版核心对旧 OOT 模块（wireguard/switch 等自带 `net_device_ops` 的模块）会越界读其表尾，可能取到非零垃圾函数指针并调用——**ABI 不可接受**。
- 裁决：**ABI 零风险 registry 兼容层**（任务允许的 roscompat-layer 形态）：
  - 新增 `include/linux/netdev_l2mtu.h`：`struct netdev_l2mtu_handler { dev, cb, list }`、私有 notifier `NETDEV_CHANGEL2MTU=0x10023UL`（6.18 已有 0x23 归属其他 cmd，不冲突）、`netdev_l2mtu_handler_register/unregister`、`netdev_change_l2mtu`。
  - `net/core/dev_ioctl.c`：实现 registry（自旋锁+链表，cb 在锁外调用）并在 `dev_ifsioc` 加 `case SIOCSIFL2MTU`，语义与官方逐行一致（present/无 handler→EOPNOTSUPP/IFF_UP→notifier）；`dev_ioctl` 的特权 rtnl 组加入该 cmd。
  - `net/socket.c` compat 转换组加入 `SIOCSIFL2MTU`；`include/uapi/linux/sockios.h` 加官方定义。
  - 补丁：`kernel/0016-roscompat-siocsifl2mtu.patch`（sha256 `227bc25efedf8df251fdb9a0a76749e7d5f2eb413b68caab2524c4359b9bb67e`）。
- 设备侧：官方 GPL 5.6.3 树内**没有任何驱动赋值 `ndo_change_l2mtu`**（全树 grep 0 命中；只有 dev_ioctl 与头文件），即官方对“未实现该回调的设备”同样返回 `-EOPNOTSUPP`。本波不为 switch/en7581 擅自添加每设备 handler（且关闭的厂商 switch 驱动是否有该 ops 未在官方 `.data` 逐槽确认，属遗留）；net 的初始化调用失败被其容忍，行为与官方无回调设备一致。若后续证实官方 switch 驱动实现了该回调，再按同一 registry 为 switch/en7581 注册（跟进项）。

### 4.3 QEMU 证据（`smoke_transcript5.txt`）

```
L2MTU_TEST REGISTER dev=lo/eth0/gre0/gretap0/erspan0
L2MTU_IOCTL lo ret=0 errno=0 (OK)          <- 原生 64 位
L2MTU_IOCTL missing ret=-1 errno=19 (EXPECTED-ENODEV)
L2MTU_IOCTL lo ret=0 errno=0 (OK)          <- 32 位 ARM compat（l2mtu_ioctl32）
L2MTU_TEST CALL dev=lo mtu=1400
L2MTU_TEST NOTIFY dev=lo cmd=0x10023
...
rmmod l2mtu_test 后：
L2MTU_IOCTL lo ret=-1 errno=95 (Operation not supported)   <- 无 handler = 官方 EOPNOTSUPP
```
测试模块 `src/test_l2mtu/l2mtu_test.c`（`kos/l2mtu_test.ko` sha256 `fc9a7229…`），测试程序 `src/testprogs/l2mtu_ioctl.c` 与 arm-linux-gnueabihf 静态 32 位版。

### 4.4 测试内核构建

- 私有 O= 目录 `build/k894d`（从 #152 `build151` 复制，配置逐字节相同 `ebc22197…`），源码树临时打 0016 补丁后 `make Image.gz -j12`，构建 rc=0，随后立即恢复源码（3 文件 sha `sha256sum -c` OK，新头文件已移除；恢复文件已 touch 强制后续重编）。
- `Image.gz` sha256 **`e94b5a2b2229a722af4f2dbc803c145e6d355a09de33b095f80031066ea7851b`**（UTS `#153 SMP Fri Dec 11 17:44:47 CST 2026`）。由于只构建了 `Image.gz`，Kbuild 未重写 `build/k894d/Module.symvers`，`l2mtu_test` 用 `KBUILD_EXTRA_SYMBOLS` 手写导出表（CRC 0x0，CONFIG_MODVERSIONS=n）通过 modpost；未来协调内核 `make` 会正常生成符号表。`build151/Module.symvers` 未受影响（仍 `d2af9a22…`）。

---

## 5. 构建与产物清单

### 5.1 新增 .ko（全部 vermagic `6.18.60 SMP mod_unload aarch64`，对 #152 构建）

| .ko | sha256 | 说明 |
|---|---|---|
| `xt_ein.ko` | `c671944669fc1b47389df1e9997a9e85c6d5c75b5dfca67c9699bec3fc351149` | EINAT target |
| `ipt_psd.ko` | `aae5eb4581a19c3d81d9a6f1c8f263d43460ac27f94fc59009cf2038a6e57697` | psd match |
| `ulog.ko` | `2149438f91dd95aeef974211eefbb2ccc2462f73c11187c0a526b8d1cc027252` | ULOG core |
| `ipt_ulog.ko` | `8163adc2edc6a31da6e1083a084d03043584624b75805cf128f3a15d220fa3d0` | ULOG target/match (v4/v6) |
| `ebt_ulog.ko` | `f8dbb79a56c3e399e407a9aa69fbd7cf74e2463701d59b22f4f34f6c3f1dbf69` | ULOG target/match (bridge) |
| `snif.ko` | `0181d46ab063d22fef9d0290d34c29b29e42a0c387258b6b4fbc7fe5761817a6` | SNIF core |
| `ipt_snif.ko` | `2ab4948b48dd5ab81ff8375fc55c6692a976aa016bba05addb0573e3cc9e78d5` | SNIF target (v4/v6) |
| `ebt_snif.ko` | `a93127a246fb0ed10a2d741ac6fedda0d716bad0f5aa41191108615f8c469bf1` | SNIF target (bridge) |
| `wireguard.ko` | `7d3009acc9392ce0c56ed33f49e382864bc29a557849f288611bb56c6dd5f69f` | 含 wglog provider |
| `netfix_test.ko` | `9d7f6f72eb7aaa9ddb196d4dcee05f3a6c261297d4593d3945368cdb0926d94d` | QEMU 冒烟（不随镜像交付） |
| `l2mtu_test.ko` | `fc9a72299453dc3b598b1537f9e9a574872471d02f1c2fbd728bef7477ac4aee` | 894d 探针（不随镜像交付） |

### 5.2 补丁

| 补丁 | sha256 | 内容 |
|---|---|---|
| `kernel/0015-ros-wglog-vendor-genl.patch` | `a0d283d7d023f24cfea3458f9cf304c5c7c368af43354d3e976c0587b3a6c7f8` | wireguard/logger.c/h + 12 个调用点 + uapi WGLOG |
| `kernel/0016-roscompat-siocsifl2mtu.patch` | `227bc25efedf8df251fdb9a0a76749e7d5f2eb413b68caab2524c4359b9bb67e` | SIOCSIFL2MTU uapi + dev_ifsioc cas + compat + registry |

> 编号说明：0012 为 MFC（并行波），0013/0014 已被并行波占用，故本波使用 0015/0016；两补丁均含 `patch -p1` 自检通过。

### 5.3 源码目录

```
src/xt_ein/{xt_ein.c,xt_ein.h,Makefile}
src/ipt_psd/{ipt_psd.c,ipt_psd.h,Makefile}
src/ulog/{ulog.c,ulog.h,ipt_ulog.c,ebt_ulog.c,Makefile}
src/snif/{snif.c,snif.h,ipt_snif.c,ebt_snif.c,Makefile}
src/wglog/{logger.c,logger.h,wglog_uapi.h,prepare_wglog.py,wireguard/}（由 6.18 源+补丁生成）
src/kernel894d/{prepare_l2mtu_patch.py,patch_old/,patch_new/}
src/test/{netfix_test.c,Makefile}
src/test_l2mtu/{l2mtu_test.c,Makefile}
src/testprogs/{ulog_listen.c,snif_recv.c,l2mtu_ioctl.c,wglog_test.c,bin/}
tools/build_one.sh
```

### 5.4 QEMU 证据

| 文件 | sha256 | 覆盖 |
|---|---|---|
| `qemu/final_smoke2.txt` | `d562d9c0f28120a65d6da657ac72ae51e7ae02eeeffaa95d909f71e7d30476e6` | psd/ULOG/SNIF/EINAT 注册+功能；ULOG_LISTEN PASS；SNIF_RECV PASS；NETFIX 12/12 |
| `qemu/smoke_transcript5.txt` | `12326a582faac0b181a4855cf79fea39e145f7ef086ae7c04db7e387f93d0f9c` | 0x894d 原生+32 位 compat、handler/notifier、ENODEV/EOPNOTSUPP；psd/snif/ein 首轮 |
| `qemu/wglog_session3.txt` | `37d4e074f4b6067f0c62793aaee3da066bdb64414ea42ad081791805b4979a5d` | wglog family/组/创建删除事件 |
| `qemu/smoke_wp12.txt` | `8374656d4ea2d5dbb1d3386198d913d7f430dc86b028dc7ad592b93e7fd748af` | 干净 initrd 首轮（ULOG 家族加载） |
| `qemu/Image.gz-153l2mtu` | `e94b5a2b2229a722af4f2dbc803c145e6d355a09de33b095f80031066ea7851b` | #152 源码+894d 补丁测试内核 |
| `qemu/initrd-netfix2.cpio` | `3e24687d506725831d2344d11c5eafa8b5554070c71c371d9284116829632935` | 干净官方 initrd + `ros/nf_*`（最终冒烟） |

基础镜像：官方 wp12c initrd `/home/free/xg-ros/build/initrd-fp-p0-wp12c.cpio`（108,553,248 B）；roscompat 镜像 `/…/roscompat4631_20261211/qemu/initrd-4631.cpio`（0x894d 冒烟用）。QEMU bootargs 与 roscompat4631 模板相同（`ros.elf=/nova/bin/loader … ros.dbgsh=2222`），自有端口 22841–22844。

---

## 6. 诚实负结果 / 局限 / 跟进

1. **EINAT 数据面**：仅验证注册与 checkentry（含 ctnetlink 监听 bind）；SNAT/DNAT target 需要真实 conntrack，未做端到端。`endpoint-independent-nat` 在 console `.mem` 可见，属功能级缺口。
2. **ULOG × roscompat**：roscompat 的 `NETLINK_NFLOG` stub 阻止官方 `ulog.ko` 在该镜像加载；干净官方 initrd 全 PASS。最终镜像需裁决“替换 stub”或“豁免 ulog”。
3. **net 侧新 REA 超时**：本波对 net 的 `rea xrefs/decompile`（0xacc48、EINAT/ULOG/SNIF 字符串）在服务端高负载下触发 Ghidra 330s startup `provider_timeout`（证据 JSON 保留在 `rea/`），故 net 侧语义引用 **WP12C/种子 REA 既有语料**（`work/pseudocode_user/nova__bin__net` 补丁发射器、E14 双站点）与官方内核 REA；未用裸工具替代结论。
4. **l2mtu 每设备回调**：官方 GPL 树内无驱动实现 `ndo_change_l2mtu`，本波 registry 无驱动注册者；对无 handler 设备返回 EOPNOTSUPP = 官方行为。官方关闭源 switch 驱动是否实现该 ops 未逐槽确认（`.data` ops 表 +0x80 待 REA），属跟进。
5. **wglog**：交付为内核补丁 + OOT `wireguard.ko`；正式 in-tree 集成在未来协调内核构建中完成（会在 `wireguard: WireGuard 1.0.0 loaded` 前注册 `wglog`）。
6. **QEMU 背景作业限制**：dbgsh shell 对跨命令的后台监听进程会回收，导致首轮监听超时；同一条复合命令内启动+触发后全部 PASS（`final_smoke2.txt`），非模块缺陷。
7. **Module.symvers**：私有测试内核只构建 `Image.gz`，`Module.symvers` 未含新导出；`l2mtu_test` 以 `KBUILD_EXTRA_SYMBOLS` 过 modpost。未来 `make` 全量会正常生成。
8. 未上板、未 commit；`.ko` 与补丁待未来协调 boot（PLANNED）上板复核。

---

## 7. 台账与镜像

- 台账行（append-only，`flock` 写 `/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/ledger/results.jsonl`）：`XG040G-NETFIX-VENDOR`（批次汇总，含三类 verdict）及 `XG040G-NETFIX-VENDOR-{XT-CUSTOM,WGLOG,PRIV-894D}` 明细行。
- R-08：本波源码/补丁/报告/证据镜像至 Windows `E:\project\ipq_router\XG-040G-MD\fwdfast\netfix_vendor_20261211`，按 manifest 逐文件 sha256 核对（构建产物按 R-08 规则排除）。
- 本目录 `SHA256SUMS` 覆盖报告、补丁、规范源码（不含 `build/` 临时树与 QEMU 原始镜像）。

---

## 8. 结论

- 厂商私有 XT 家族（EINAT/psd/ulog/snif）已按官方 7.26beta7 ABI 完整恢复并构建；QEMU 覆盖注册、匹配/目标调用、netlink 消息与线上格式；EINAT 数据面为唯一诚实 deferred。
- `wglog` 的官方 provider 在厂商 wireguard 内，已按官方源码位置恢复并 QEMU 证明 family/组/事件全链。
- `0x894d` 官方语义（dev_ifsioc + ndo + NETDEV_CHANGEL2MTU）已按 GPL 源与官方 7.26 二进制双证据确定；因 6.18 `net_device_ops` 无空洞，以 ABI 零风险 registry 兼容层实现，QEMU 原生与 32 位 compat 双 PASS。
- 所有负项与跨战役冲突均已显式登记，无猜测性结论。
