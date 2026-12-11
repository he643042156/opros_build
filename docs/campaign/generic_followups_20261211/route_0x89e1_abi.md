# route 0x89e1 私有 ioctl 全量 ABI 裁定（XG040G-ROUTE-89E1-REA）

- 文档 ID：`XG040G-ROUTE-89E1-ABI-20261211`
- 日期：2026-12-11（CST）
- 角色：REA 子代理（只读；未上板、未改代码、未提交）
- 规则：R-01（官方二进制为准）、R-07（REA first）、R-10（诚实负结果）、S-13（负结果方法学边界）
- 判定：**CONTRACT-COVERED**（0x89e1 本体）；同时发现 1 个**新缺口候选** `XG040G-MFC-VENDOR-ABI`（route 同 fd 的 MRT_ADD_MFC/DEL_MFC setsockopt 厂商紧凑结构，非 0x89e1）

## 0. 一句话结论

`route FUN_00100288@0x100288` 的 `ioctl(fd, 0x89e1, buf)` 是 **Linux 标准 IP 组播路由 ioctl**：IPv4 为 `SIOCGETSGCNT`，IPv6 为 `SIOCGETSGCNT_IN6`（数值同为 `SIOCPROTOPRIVATE+1 = 0x89E1`），用于读取 (S,G) MFC 缓存的包/字节计数。fd 是 `AF_INET/AF_INET6 + SOCK_RAW + IPPROTO_IGMP/IPPROTO_ICMPV6` 的 **MRT socket**（先 `MRT_INIT(200)`），不是 MPLS socket，也不是网卡 `SIOCDEVPRIVATE`。官方内核由内建 `ipmr/ip6mr` 的 **compat ioctl** 路径应答；我方 6.18.60 #151 内核 `CONFIG_IP_MROUTE=y / CONFIG_IPV6_MROUTE=y` 且 compat ABI 结构尺寸完全一致 → 覆盖。

## 1. 证据对象与身份

| 对象 | 路径 | SHA-256 |
|---|---|---|
| 官方 route（ARM32） | `work/rootfs/nova/bin/route` | `ee7cc3add653daeb8e36ab93442f93bf8b1dac44db030e2e88dd292ca1a101b6` |
| 官方 7.26 内核 Image（ELF 包装） | `work/kernel726/Image726.elf` | `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86` |
| 官方 7.26 内核 Image（裸） | `work/kernel726/Image726` | `fc16f87b40589c153c4b47282efcf4a5b8f11b8c1ade1f693be7a6b6ae8a4afa` |
| 我方内核源码树 | `work/kernel149/linux-6.18.60-151-src` | #151，`CONFIG_COMPAT=y` |
| 我方 build151 配置 | `work/kernel149/build151/.config` | `CONFIG_IP_MROUTE=y`、`CONFIG_IPV6_MROUTE=y` |

REA（本波新跑，服务器 REA 6.10.1 / Ghidra 12.2）：

| 函数 | 地址 | Evidence ID |
|---|---|---|
| route.fun_00100288（0x89e1 调用点） | `0x100288` | `ev_2455535b0cf16650bb6fd52a7a43c4cf2ba0d14470a91494847c4bcd02df42fc` |
| route.fun_000e9444（MRT socket 创建） | `0xe9444` | `ev_04d8a05b4dec85a2d4bb81e6a4de856baf0e4d6c1ed0bdd38f60ead76d6fa2eb` |
| route.fun_000fd894（MFC add 消费者） | `0xfd894` | `ev_dd7e29b975f3be7bbeb7669f3874ccdf973a42c67156fcec727d0704aa0bc80f` |
| route.fun_000fd604（MFC del 消费者） | `0xfd604` | `ev_7b08b8e1677b1762dcd47e5e3cea05bd40b7c27ef040cf7e1726c5ab12203adb` |

官方内核侧证据（本波新跑，当前官方 `Image726.elf` sha `2c79f464…`）：

| 函数 | 地址 | Evidence ID | 关键拷贝 |
|---|---|---|---|
| `ipmr` ioctl（compat 语义） | `0x6d1f7c` | `ev_b54e6f25e7f98d0f782cf28cf24dc235379d5cbd792ee1b3171f0b89012b49bd` | 0x89e1 分支 `copy_from_user(…,0x14)` / `copy_to_user(…,0x14)` |
| `ip6mr` ioctl（compat 语义） | `0x725090` | `ev_e32a001f0a30eb015bdb2285121d82babf975ab47cf6504c001a8224a2f239ba` | 0x89e1 分支 `copy_from_user(…,0x44)` / `copy_to_user(…,0x44)`；地址字段 +0x08/+0x24，计数 +0x38/+0x3C/+0x40 |

另：既有服务器端 REA 全量语料 `work/kernel726/pseudo_core`（provider Ghidra 12.2，analysis_profile `79602b89…`，选中范围 `0x5f0000–0x740000`）。该语料的 `target_sha256=7d6c4071…` 是一份旧的 `Image726.elf` ELF 包装（符号表版本不同）；本波对 **同一地址区间** 做了文本字节一致性核对：

```
0x6d1f7c (0x170B) ELF==Image: True
0x725090 (0x184B) ELF==Image: True
0x6d16b4 (0x2c0B) ELF==Image: True
0x724830 (0x2c0B) ELF==Image: True
```

即这些函数代码与当前官方 `Image726`（`fc16f87b…`）字节一致，ELF 包装 sha 差异不影响函数内容。证据文件已复制到 `evidence/rea/kernel726_corpus/`。

## 2. 调用点与 fd 来源（route 侧）

### 2.1 FUN_00100288@0x100288

```
iVar14 = *(int *)(iVar11 + 0x10);          // 持有 fd 的对象
pIVar13 = iVar11 + 0x24;                    // src（origin）
pIVar12 = iVar11 + 0x14;                    // grp（mcastgroup）
if (*(char *)(iVar14 + 0x48) == 1) {        // IPv4 分支
    local_64[0..2] = 0;
    local_6c = *(u32 *)(iVar11 + 0x24);     // src.s_addr
    local_68 = *(u32 *)(iVar11 + 0x14);     // grp.s_addr
    iVar2 = ioctl(*(int *)(iVar14 + 0x80), 0x89e1, &local_6c);
} else {                                    // IPv6 分支
    memset(&local_6c, 0, 0x44);
    copy 16B (iVar11+0x24) -> local_64;     // 写入 buf+0x08（sockaddr_in6.sin6_addr）
    copy 16B (iVar11+0x14) -> local_48;     // 写入 buf+0x24（sockaddr_in6.sin6_addr）
    iVar2 = ioctl(*(int *)(iVar14 + 0x80), 0x89e1, &local_6c);
}
失败串：" mfc cache report failed for <src> <grp>"
```

- `src` 在对象 `+0x24`，`grp` 在 `+0x14`；这与同二进制 MFC add/del 的 `setsockopt` 结构顺序（origin 在前、mcastgrp 在后）一致。
- **注意**：审计报告把错误串描述为 `<group> <source>`；按 `struct sioc_sg_req`/`mfcctl` 字段顺序，实际为 **src 在前、grp 在后**。

### 2.2 fd 创建：FUN_000e9444

```
if (family_flag == 1) { iVar7 = 2;  iVar9 = 2;    }   // AF_INET,  IPPROTO_IGMP
else                  { iVar7 = 10; iVar9 = 0x3a; }   // AF_INET6, IPPROTO_ICMPV6(58)
fd = socket(iVar7, 3 /*SOCK_RAW*/, iVar9);
piVar16[0x20] = fd;                                   // 对象 +0x80
setsockopt(fd, level, 0xd1 /*MRT_TABLE/MRT6_TABLE*/, &table, 4);
setsockopt(fd, level, 200 /*MRT_INIT/MRT6_INIT*/,   &one,   4);
setsockopt(fd, level, 0xd0 /*MRT_PIM/MRT6_PIM*/,     &one,   4);
setsockopt(fd, level, 0xcf /*MRT_ASSERT/MRT6_ASSERT*/, &one, 4);
```

`level = 0`（IPv4，IPPROTO_IP）或 `0x29`（IPv6，IPPROTO_IPV6）。这证明 fd 是 **MRT socket**，`0x89e1` 走 socket ioctl 的 `ipmr/ip6mr` 分派，与网卡/MPLS 模块无关。

## 3. 0x89e1 常量语义

| 常量 | 定义 | 值 | 出处 |
|---|---|---|---|
| `SIOCPROTOPRIVATE` | 协议私有 ioctl 基址 | `0x89E0` | `include/uapi/linux/sockios.h` |
| `SIOCGETSGCNT` | IPv4 (S,G) 计数 | `0x89E1` | `include/uapi/linux/mroute.h:35` |
| `SIOCGETSGCNT_IN6` | IPv6 (S,G) 计数 | `0x89E1` | `include/uapi/linux/mroute6.h:38` |

两者数值相同，按 socket 族分派；route 的 `*(char*)(iVar14+0x48)==1` 分支即 IPv4/IPv6 选择。

## 4. 请求/响应 ABI（32 位用户态）

route 是 ARM32（ILP32），官方内核是 arm64（LP64），因此走 **compat ioctl** 路径。

### 4.1 IPv4：`struct sioc_sg_req`，0x14 字节

| 偏移 | 字段 | 方向 |
|---:|---|---|
| 0x00 | `struct in_addr src` | 入 |
| 0x04 | `struct in_addr grp` | 入 |
| 0x08 | `unsigned long pktcnt`（32 位） | 出 |
| 0x0C | `unsigned long bytecnt` | 出 |
| 0x10 | `unsigned long wrong_if` | 出 |

- route 输入只填 src/grp（8 B）；输出读 +0x08/+0x0C/+0x10。
- 官方内核 handler 一次拷贝 0x14 入、0x14 出。
- 我方 `struct compat_sioc_sg_req`（`net/ipv4/ipmr.c:1717`）字段与尺寸完全一致。

### 4.2 IPv6：`struct sioc_sg_req6`（32 位 ABI），0x44 字节

| 偏移 | 字段 | 方向 |
|---:|---|---|
| 0x00 | `struct sockaddr_in6 src`（`sin6_addr` 在 +0x08） | 入 |
| 0x1C | `struct sockaddr_in6 grp`（`sin6_addr` 在 +0x24） | 入 |
| 0x38 | `unsigned long pktcnt`（32 位） | 出 |
| 0x3C | `unsigned long bytecnt` | 出 |
| 0x40 | `unsigned long wrong_if` | 出 |

- route `memset 0x44`；把 src 的 16B in6_addr 写到 +0x08，把 grp 的 16B in6_addr 写到 +0x24；计数从 +0x38/+0x3C/+0x40 读回。与 `sockaddr_in6` 布局逐字节吻合。
- 官方内核 handler 一次拷贝 0x44 入、0x44 出（`FUN_00725090`，见 §5）。
- 我方 `struct compat_sioc_sg_req6`（`net/ipv6/ip6mr.c:1953`）字段与尺寸完全一致。
- 注意：native LP64 `struct sioc_sg_req6` 因 `unsigned long=8` 而为 0x50；32 位 compat 才是 0x44。官方内核 handler 拷贝 0x44 说明它正是 compat 入口。

## 5. 内核应答路径

### 5.1 官方 7.26 内核（Image726 / 5.6.3 基线）

| 函数 | 地址 | 行为 |
|---|---|---|
| `ipmr` compat/ioctl | `0x6d1f7c` | `cmd==0x89e0` 走 VIF；`cmd==0x89e1`：`copy_from_user(…,0x14)`，用 `(src,grp)` 查 MFC，写回 pkt/byte/wrong_if，`copy_to_user(…,0x14)` |
| `ip6mr` compat/ioctl | `0x725090` | `cmd==0x89e1`：`copy_from_user(…,0x44)`，从 buf+0x08/+0x24 取两地址查 MFC，计数写 +0x38/+0x3C/+0x40，`copy_to_user(…,0x44)` |

（`0x6d1f7c` 中 `FUN_006cde28(&local_28,param_3,0x14)`、`FUN_006cdf54(param_3,puVar4,0x14)`；`0x725090` 中 `FUN_00722034(&uStack_44,param_3,0x44)`、`FUN_007220b8(param_3,puVar4,0x44)`。完整伪代码见 `evidence/rea/kernel726_corpus/`；0x89e1/0x89f0 相关函数已用当前 `Image726.elf`（`2c79f464…`）fresh REA 重跑，见 `evidence/rea/kernel726_0x*_decompile.json`。）

结论：官方设备由**内核内建通用 ipmr/ip6mr** 应答，不经 mpls_router/mpls_fp 等模块，也不是平台专用驱动。审计中 "MPLS mfc cache" 的怀疑应更正为 **IP 组播 MFC**。

### 5.2 我方 6.18.60 #151

| 路径 | 文件:行 | 说明 |
|---|---|---|
| IPv4 native | `net/ipv4/ipmr.c:1596`（`ipmr_sk_ioctl`），`:1665`（`ipmr_ioctl`），`SIOCGETSGCNT` 在 `:1606`/`:1697` | `sock_ioctl_inout` / 直接字段访问 |
| IPv4 compat | `net/ipv4/ipmr.c:1717`（`compat_sioc_sg_req`），`:1733`（`ipmr_compat_ioctl`），`SIOCGETSGCNT` 在 `:1768` | 32 位用户态实际走这里 |
| IPv6 native | `net/ipv6/ip6mr.c:1901`（`ip6mr_ioctl`），`SIOCGETSGCNT_IN6` 在 `:1932` | LP64 结构 0x50 |
| IPv6 compat | `net/ipv6/ip6mr.c:1953`（`compat_sioc_sg_req6`），`:1969`（`ip6mr_compat_ioctl`），`SIOCGETSGCNT_IN6` 在 `:2004` | 32 位用户态实际走这里，0x44 |
| UAPI | `include/uapi/linux/mroute.h:35,92`；`include/uapi/linux/mroute6.h:38,99` | 常量与结构 |
| 配置 | `build151/.config`：`CONFIG_IP_MROUTE=y`、`CONFIG_IPV6_MROUTE=y`、`CONFIG_COMPAT=y` | 内建启用 |

因此 route 的 0x89e1 请求在我方内核上有完整应答路径，且请求/响应结构字节级一致 → **CONTRACT-COVERED**。

## 6. 新缺口候选：route 同 fd 的 MFC add/del 厂商紧凑 ABI（非 0x89e1）

0x89e1 只读缓存；route 还通过同一 fd 的 `setsockopt` 编程 MFC 表。这一 ABI 与 mainline 不同，我方未覆盖。

### 6.1 消费者（route）

| 函数 | 操作 | 调用 |
|---|---|---|
| `FUN_000fd894` | MFC add | IPv4：`setsockopt(fd, 0 /*IPPROTO_IP*/, 0xcc /*MRT_ADD_MFC*/, buf, (n+8)*4)`；IPv6：`setsockopt(fd, 0x29 /*IPPROTO_IPV6*/, 0xcc /*MRT6_ADD_MFC*/, buf, 0x40+…)` |
| `FUN_000fd604` | MFC del | IPv4：`setsockopt(fd, 0, 0xcd /*MRT_DEL_MFC*/, buf, 0x20)`；IPv6：`setsockopt(fd, 0x29, 0xcd /*MRT6_DEL_MFC*/, buf, 0x40)` |

IPv4 结构（add；del 只用前 8 B）：

| 偏移 | 内容 |
|---:|---|
| 0x00 | `u32 origin`（= route 对象 +0x24，src） |
| 0x04 | `u32 mcastgrp`（= +0x14，grp） |
| 0x08 | `u16 parent`（上游 vif） |
| 0x0A..0x1B | 预留/零（16+2 B） |
| 0x1C | `u32 olist_count` |
| 0x20 | `u32 olist[]`（出接口 vif 列表） |

IPv6 结构（0x40 字节头 + 可选 olist）：

| 偏移 | 内容 |
|---:|---|
| 0x00 | `sockaddr_in6 origin`（in6_addr 在 +0x08） |
| 0x1C | `sockaddr_in6 mcastgrp`（in6_addr 在 +0x24） |
| 0x38 | `u16 parent` |
| 0x3C | `u32 olist_count` |
| 0x40 | `u32 olist[]` |

### 6.2 官方内核（Image726 语料）

| 函数 | 地址 | 行为 |
|---|---|---|
| `ip_mroute_setsockopt` | `0x6d16b4`（fresh REA：`ev_302b22e7688cf7d7f0e8caf4c14c9ff25e86f444136d7a567ef3d72f07cac6ac`） | `case 0xcc/0xcd`：要求 `optlen > 0x1f`（≥0x20），`copy_from_user(…,0x20)`；`parent = *(u16*)(buf+0x08)`（proxy 分支）；`count = buf[7]`（+0x1C）；olist 指针 `param_3+0x20` 交给 `FUN_006d0838`；delete 走 `FUN_006d13d8` |
| `FUN_006d0838`（`ipmr_mfc_add`） | `0x6d0838`（fresh REA：`ev_5dfc1bca115c70048438bc66cf03e818cdd60edc716faaf5b7bb60193be92aa9`） | 读 `param_3[7]` 为 count，`*(u16*)(param_3+2)` 为 parent，olist 交给 `FUN_006d29c8` |
| `FUN_006d29c8`（olist 解析） | `0x6d29c8`（fresh REA：`ev_a10033b5999542ad63738f1287bee24f88bb25f2314ba3d16820eb29a0ebe5c2`） | `count*4` 字节 `copy_from_user`，每条目为 **u32** vif，查 `FUN_006d299c` |
| `ip6_mroute_setsockopt` | `0x724830`（fresh REA：`ev_b9a62d810d91862034dc259c7ddb8e3e64a0652d9fba028115ae562ef0c0bbdf`） | `case 0xcc/0xcd`：要求 `optlen >= 0x40`，`copy_from_user(…,0x40)`，olist 指针 `param_3+0x40` |

即官方内核为 **MikroTik 厂商补丁版 ipmr/ip6mr**：紧凑头 + u32 olist；mainline 的 `mfcctl`/`mf6cctl` 是位图 `ttls`/`if_set`，没有 olist。

### 6.3 我方内核（mainline ABI，不兼容）

| 路径 | 文件:行 | 检查 | 结果 |
|---|---|---|---|
| IPv4 | `net/ipv4/ipmr.c:1488-1498` | `optlen != sizeof(struct mfcctl)`（60 B） | route 发 0x20+4n → `-EINVAL`（n=7 时长度偶然相等，但语义仍错：count/olist 落在 `ttls[]` 内） |
| IPv6 | `net/ipv6/ip6mr.c:1736-1745` | `optlen < sizeof(struct mf6cctl)`（92 B） | route 发 0x40+4n，n<7 → `-EINVAL`；n≥7 虽过长度检查，但 0x3C 的 count 被当成 `if_set` 位图，olist 整体错位 |

→ **新缺口候选 `XG040G-MFC-VENDOR-ABI`**（PIM/IP 组播 MFC 数据面）：route 的 MRT_ADD_MFC/DEL_MFC 在我方 mainline ipmr/ip6mr 上会被拒绝或误解析。0x89e1 读取路径不受影响（前提是 MFC 已由其它途径建立；官方用户态建立路径即本条）。

S-13 方法边界：本条结论来自官方内核语料与 route 伪代码的静态对照，**未**在 QEMU 中实际执行 route 的 MFC add；运行时验证（QEMU 内 route 或一个小程序复刻该 setsockopt）应作为该缺口的闭环步骤。未覆盖：官方 ipmr 的 netlink MFC API（RTM_NEWROUTE family RTNL_FAMILY_IPMR）未在本条比对；本缺口只针对 legacy setsockopt 路径。

## 7. 判定与台账

- 0x89e1：**CONTRACT-COVERED**。覆盖文件：`net/ipv4/ipmr.c`（compat `:1717/:1733/:1768`，native `:1596/:1665/:1697`）、`net/ipv6/ip6mr.c`（compat `:1953/:1969/:2004`，native `:1901/:1932`）、UAPI `mroute.h:35/92`、`mroute6.h:38/99`；配置 `CONFIG_IP_MROUTE=y`、`CONFIG_IPV6_MROUTE=y`、`CONFIG_COMPAT=y`。
- 新缺口候选：`XG040G-MFC-VENDOR-ABI`（OPEN/N）——route MFC add/del 厂商紧凑 ABI 未被 mainline ipmr/ip6mr 覆盖；证据：route `FUN_000fd894`/`FUN_000fd604`/`FUN_000e9444`，官方内核 `FUN_006d16b4`/`FUN_006d0838`/`FUN_006d29c8`/`FUN_00724830`，我方 `ipmr.c:1488-1498`/`ip6mr.c:1736-1745`。
