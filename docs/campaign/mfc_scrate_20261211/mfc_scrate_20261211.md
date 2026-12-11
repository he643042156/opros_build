# XG-040G-MD 收口波：MFC 厂商 ABI 双接受 + sch_rate 选项修复（2026-12-11）

- 文档 ID：`XG040G-MFC-SCRATE-20261211`
- 日期：2026-12-11（CST）
- 角色：收口子代理（REA + 内核树 compat 修订 + QEMU；**未上板、未改官方二进制、未提交**）
- 上游：`generic_followups_20261211.md`（sha256 `3b32f62a628c7d361e5a49f15a383ea58cc65c55a7d14a05460a7596eddab259`）
- 规则：R-01（官方二进制为准）、R-07/S-10（REA first，未知不得靠猜）、R-10（诚实负结果）、S-13（负结果方法学回溯）、S-2（中文）

---

## 0. 结论（先给判定）

| 项 | 判定 | 一句话 |
|---|---|---|
| **XG040G-MFC-ABI-FIX** | **PASS** | 我方 6.18.60 内核（#152）现同时接受官方 RouterOS 紧凑 MFC 结构（v4 `0x20+4n`、v6 `0x40+4n`）与 mainline `struct mfcctl`/`struct mf6cctl`；QEMU 正例 10 组 `add→0x89e1 查询→del`（v4 4 组、v6 6 组）`unexpected=0`；#151 负控制非碰撞长度全 `-EINVAL`，v4 `0x3C` 与 v6 三个 ≥92 长度被长度检查放行但语义误解析（共 4 例）。 |
| **XG040G-N12-SCRATE-FIX** | **PASS** | `work/wp11/sch_rate/sch_rate.c` 一行条件修复后按 #151 重建：新 `.ko` sha256 `a7e787f4…`；QEMU wash 全生命周期 PASS，4 字节 raw TCA_OPTIONS → `rate=10000`，50×1000B 突发 **4116 ms SHAPED**；未修复对照仍 `rate=0` 全黑洞。 |
| 官方 5.6.3 GPL 源判定 | **RouterOS 后续私有补丁** | 服务器可得的 RouterOS-patched 5.6.3 GPL 树仍是 mainline ABI（`mfcc_ttls[]`/`mf6cc_ifset`，v4 要求 `optlen==60`、v6 `>=92`，全文无 `olist`）；紧凑 olist ABI 不在该 GPL drop 中，是官方 7.26beta7 内核的**未发布厂商补丁**，不是 mainline-5.6.3 基线行为。 |

---

## 1. XG040G-MFC-VENDOR-ABI

### 1.1 官方内核 ABI 推导（REA）

对象：官方 `work/kernel726/Image726.elf`，sha256 `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86`；REA 6.10.1 / Ghidra 12.2，analysis profile `79602b89…`。函数地址与 Evidence ID：

| 函数 | 地址 | Evidence ID | 关键行为 |
|---|---|---|---|
| `ip_mroute_setsockopt` | `0x6d16b4` | `ev_302b22e7688cf7d7f0e8caf4c14c9ff25e86f444136d7a567ef3d72f07cac6ac` | `case 0xcc/0xcd`：`optlen > 0x1F`，`copy_from_user` **0x20 B**；非 proxy `parent=-1`，proxy `parent=u16@0x08`；add 调用 `FUN_006d0838(..., optval+0x20)`，del 调用 `FUN_006d13d8` |
| `ipmr_mfc_add`（厂商） | `0x6d0838` | `ev_5dfc1bca115c70048438bc66cf03e818cdd60edc716faaf5b7bb60193be92aa9` | 键 `(origin@0x00, mcastgrp@0x04)`；入口 parent `u16@0x08`；olist count `u32@0x1C`；olist 用户指针 `optval+0x20`；组播组校验 `grp!=0 && (grp&0xf0)!=0xe0 → -EINVAL` |
| olist 解析 | `0x6d29c8` | `ev_a10033b5999542ad63738f1287bee24f88bb25f2314ba3d16820eb29a0ebe5c2` | 先释放旧 oif 表；`kmalloc(count*4)` 后一次 `copy_from_user`；每条目为 **u32 vif 索引**（不是位图）；逐条 `FUN_006d299c` 查 vif；结果存为 vif 指针数组（count@entry+0x40，数组@entry+0x48） |
| vif 查找 | `0x6d299c` | `ev_6b61b280dabddcfc5a7ed0a3a9e7a1cf9d06ad6bbc3f0858a357f65350cff6d5` | 遍历 mrt+0x70 vif 链表，比较 `vif->vifi`；找不到返回 NULL（无范围错误、无报错） |
| cache 查找 | `0x6d2c88` | `ev_37830ab6ace62c10b5347e0042c473eab55b357e83270dcbab8cf243f9d3c123` | `(origin,grp)` 哈希查找后按 `parent` 过滤（`-1` = 任意） |
| `ipmr_mfc_delete`（厂商） | `0x6d13d8` | `ev_6021ce283671cd75530f9e67958a612b001a069fb8f0692394c5478d6f4bd2e1` | 仅以 `(origin@0, grp@4)` 查/删；Ghidra 反编译为 2 参调用（无显式 parent 形参） |
| `ip6_mroute_setsockopt` | `0x724830` | `ev_b9a62d810d91862034dc259c7ddb8e3e64a0652d9fba028115ae562ef0c0bbdf` | `case 0xcc/0xcd`：`optlen >= 0x40`，copy **0x40 B**；非 proxy `parent=-1`，proxy `parent=u16@0x38`；add 调用 `FUN_00723c64(..., optval+0x40)`，del 调用 `FUN_007241c4` |
| `ip6mr_mfc_add`（厂商） | `0x723c64` | `ev_882590ac469fd15a7ad03fcf26a1345b727255cb57d941bd784b46a3f8b3428d`（fresh） | 键 `{grp@0x24, origin@0x08}`（16+16 B）；parent `u16@0x38`；count `u32@0x3C`；olist 用户指针 `optval+0x40`；组播组校验 `!ipv6_addr_any(grp) && !ipv6_addr_is_multicast(grp) → -EINVAL`；共用 `FUN_006d29c8` olist 解析 |
| `ip6mr_mfc_delete`（厂商） | `0x7241c4` | `ev_e6604c908eb6af3bde1b83dd18b4f923f9e0093002236ded65032847d5e120ea`（fresh） | 键 `{grp,origin}` 查/删；调用点 `ip6_mroute_setsockopt` 将 parent 作为第三实参传入（Ghidra 形参表因函数体未用而省略） |
| route 侧生产者 | `0xfd894` / `0xfd604` / `0xe9444` | `ev_dd7e29b9…` / `ev_7b08b8e1…` / `ev_04d8a05b…` | 见下表布局；fd 为 `AF_INET/AF_INET6 + SOCK_RAW + IPPROTO_IGMP/IPPROTO_ICMPV6` 的 MRT socket |

#### v4 紧凑结构（0x20 B 头 + u32 olist[]）

| 偏移 | 字段 | 说明 |
|---:|---|---|
| 0x00 | `__be32 origin` | S |
| 0x04 | `__be32 mcastgrp` | G |
| 0x08 | `__u16 parent` | 上游 vif（入口） |
| 0x0A..0x1B | 保留 | route 显式清零 0x0C..0x1B；0x0A..0x0B 可能为 malloc 残留 |
| 0x1C | `__u32 count` | olist 条目数（u32 个数） |
| 0x20 | `__u32 olist[count]` | **vif 索引数组**，非位图 |

route：add 长度 `(count+8)*4`；del 固定 `0x20`（只填 origin/grp）。官方接受条件 `optlen > 0x1F`。

#### v6 紧凑结构（0x40 B 头 + u32 olist[]）

| 偏移 | 字段 | 说明 |
|---:|---|---|
| 0x00 | `struct sockaddr_in6 origin` | `sin6_addr` 在 +0x08（route 只写 16 B 地址） |
| 0x1C | `struct sockaddr_in6 mcastgrp` | `sin6_addr` 在 +0x24 |
| 0x38 | `__u16 parent` | 上游 mif |
| 0x3A | `__u16 reserved` | route 未写 |
| 0x3C | `__u32 count` | olist 条目数 |
| 0x40 | `__u32 olist[count]` | **vif 索引数组** |

route：add 长度 `0x40 + 4*N`（N = 接口表元素数，含 parent），`count = N - (parent 是否在表内)`，因此 `optlen >= 0x40 + 4*count`；del 固定 `0x40`。官方接受条件 `optlen >= 0x40`。

#### 语义

1. **olist 是显式出接口列表**，不是 mainline 的 `mfcc_ttls[]` TTL 阈值位图，也不是 `mf6cc_ifset` 位图。每条目是一个 u32 vif 索引，厂商内核为每条目查找 `vif_device` 并存指针；找不到的 vif 存 NULL（等价于“不出包”）。
2. **无逐 vif 阈值**：紧凑 ABI 不携带 TTL 阈值，官方数据面必然使用固定规则。本次映射采用 mainline mrouted 的规范值 1（`ttl > 1` 才转发；`ipmr_update_thresholds` 对 `ttls[v]==1` 存 1，对 0 保持 255=不转发）。
3. **add 为替换语义**：厂商 `FUN_006d29c8` 先 `kfree` 旧 oif 表再装新表；`count=0` 清空出接口列表。mainline 的 `ipmr_update_thresholds`/`ip6mr_update_thresholds` 也是整表重算，映射等价。
4. **parent 二义分离**：setsockopt 的 `parent` 实参只用于 cache 查找（非 proxy = `-1` 任意；proxy = 头内 parent）；条目自身的 `mfc_parent` 始终取头内 `u16@0x08`（v4）/`u16@0x38`（v6）。与 mainline 语义一致。
5. **删除**：v4 官方删除仅按 `(S,G)`；v6 官方调用点携带 parent（非 proxy `-1`）。我方据此实现：v4/v6 非 proxy `parent=-1`，proxy 用头内 parent。
6. **组播组校验**：v4 `grp!=0 && !0xe0/4` → `-EINVAL`；v6 `!any && !multicast` → `-EINVAL`。映射到 mainline `ipmr_mfc_add`/`ip6mr_mfc_add` 后由同一规则执行。
7. **错误码**：长度不足 `-EINVAL`；头部/olist 拷贝失败 `-EFAULT`；olist 临时分配失败 `-ENOMEM`；与官方 `FUN_006d29c8` 的 `-14/-12` 行为一致。

### 1.2 官方 5.6.3 GPL 源对照（RouterOS 是否 mainline？）

服务器上唯一可得的 5.6.3 源树为 RouterOS GPL drop 解包 + `linux-5.6.3.patch`（RouterOS 通用补丁，patch 头日期 2022-01-04）：

| 对象 | 路径 | sha256 |
|---|---|---|
| 源 tar | `/home/free/ros-work/linux-5.6.3.tar.xz` | `1d13689abbcab59250a8231a5871747be25a1d2fe431cf263395de35780c50aa` |
| RouterOS patch | `/home/free/ros-work/linux-5.6.3.patch` | `fb56d0732153188fcd72e13224037ae92293c0cbb1741787eea432cabe55ef18` |
| `ipmr.c` | `/home/free/ros-work/linux-5.6.3/net/ipv4/ipmr.c` | `518dc5f0b23a77dbfcf9cac9595528ddd49a006078555d1d58490cbcf5eae470` |
| `ip6mr.c` | `/home/free/ros-work/linux-5.6.3/net/ipv6/ip6mr.c` | `44d198e57cdb965f8a7ccb6dd6f8ef7a5be5ed5586d44eabaa64bce2f4d79c21` |
| `mroute.h` | `.../include/uapi/linux/mroute.h` | `eb5fb0dcecc59d7910897c0f39957db0b0067e4d6e6c6345611c7545d58ca3a8` |
| `mroute6.h` | `.../include/uapi/linux/mroute6.h` | `0a4b6627677e2b0dcdddbdf1d5f2bf75aa970097b73a8aa6b44af6208f3966bb` |

事实：

- 该树 `net/ipv4/ipmr.c:1465-1490` 仍是 `if (optlen != sizeof(mfc)) return -EINVAL;`，`struct mfcctl`（`mroute.h:80-89`）使用 `mfcc_ttls[MAXVIFS]`，**没有 olist**；
- `net/ipv6/ip6mr.c:1690-1712` 是 `optlen < sizeof(mfc)` + `mf6cc_ifset` 位图，**没有 olist**；
- 全文 `grep -c olist`：`ipmr.c=0`、`ip6mr.c=0`；
- 该树确实含 RouterOS 补丁（如 `ipmr_cache_find_parent()`、`reg_vif`、`IGMPMSG_WRVIFWHOLE`），说明它是“RouterOS 改过的 5.6.3”，但**紧凑 olist ABI 仍不在其中**。

**判定**：紧凑 olist ABI 是官方 7.26beta7 内核（vermagic 5.6.3）在可得 GPL drop 之后新增的 RouterOS 私有补丁，**不是 mainline-5.6.3 行为**；我方移植到 6.18 mainline ipmr/ip6mr 时自然丢失。该结论仅覆盖“服务器可得的 5.6.3 GPL 源”；7.26beta7 对应的精确 GPL 源不在档（S-13）。官方二进制仍是唯一权威（R-01），本实现严格按其反编译语义。

### 1.3 我方 6.18.60 差异（修订前）

| 路径 | 修订前 | 结果 |
|---|---|---|
| `net/ipv4/ipmr.c` MRT_ADD/DEL_MFC | `optlen != sizeof(struct mfcctl)`（60） | route 的 `0x20+4n` 被 `-EINVAL`；n=7（0x3C）长度偶然相等但 `ttls` 语义错位 |
| `net/ipv6/ip6mr.c` MRT6_ADD/DEL_MFC | `optlen < sizeof(struct mf6cctl)`（92） | route 的 `0x40+4n`（n<7）`-EINVAL`；`0x5C`（92）通过长度但 `if_set` 位图误解析 |

### 1.4 实现（内核树 compat 修订，可回退）

补丁：`work/mfc_scrate_20261211/kernel/0012-roscompat-mfc-vendor-abi.patch`，sha256 `75420435a6a4fed8205ca22a61981c75b21c108b9946afc1f3bb04af67939764`（389 行）。修订文件：

- `net/ipv4/ipmr.c`：`orig bec29ba8…` → `564adb4d…`
- `net/ipv6/ip6mr.c`：`orig adf00bad…` → `0afcea37…`

设计要点：

1. **长度分派**
   - v4：`optlen == sizeof(struct mfcctl)` 且内容判定非紧凑 → mainline；`optlen >= 0x20` → 紧凑；否则 `-EINVAL`。
   - v6：`optlen >= sizeof(struct mf6cctl)` 且内容判定非紧凑 → mainline；`optlen >= 0x40` → 紧凑；否则 `-EINVAL`。
2. **60/92 字节唯一碰撞的内容判定**（两 ABI 唯一可能同长的情形）：
   - v4（60 = 0x20 + 7×4）：`count==7`、`0x0C..0x1B` 全零（mainline 此处是 `ttls[2..17]`）、7 个 olist 条目均 `< MAXVIFS` 且不全零 → 紧凑；否则 mainline。route 的 olist 是互异 vif 索引，7 项不可能全零；全零正是 mainline `ttls[18]=7` 且其余为空时的形状。
   - v6（92 = 0x40 + 7×4，route 也可能以 N=7、count=6 到达 92）：`1 <= count <= min((optlen-0x40)/4, MAXMIFS)`、所有条目 `< MAXMIFS` 且不全零 → 紧凑；否则 mainline。mainline 的 `ifs_bits[1..7]` 对合法调用恒为零，故其尾部若全零则判 mainline。
3. **映射**：v4 置 `mfc.mfcc_ttls[v]=1`；v6 `IF_SET(v,&mfc.mf6cc_ifset)`；`v >= MAXVIFS/MAXMIFS` 的条目忽略（等价官方 vif 查找返回 NULL 的“无出接口”效果）。条目 `parent` 取头内字段；查找 `parent` 非 proxy=`-1`、proxy=头内字段。
4. **拷贝/分配**：与官方 olist 解析一致，`kmalloc_array(count,4)` + `copy_from_sockptr_offset(optval,0x20/0x40,count*4)`；失败返回 `-ENOMEM/-EFAULT`。v4 的 `count*4` 与官方一样不受 `optlen` 限制（route 合法帧恒为 `0x20+4count` 或 `0x40+4N`）。
5. **mainline 路径原样保留**：原 `copy_from_sockptr + ipmr_mfc_add/delete` 分支不变，仅加长度/内容分派。
6. **回退**：`patch -R -p1 < 0012-...patch` 即恢复原文件；原始副本在 `evidence/kernel/ipmr.c.orig`/`ip6mr.c.orig`。

### 1.5 构建（kernel #152）

- 构建树：`work/kernel149/linux-6.18.60-151-src` + `O=work/kernel149/build151`，工具链 `aarch64-openwrt-linux-musl-gcc 14.4.0`。
- 结果：`Image.gz` sha256 **`c6f9ccf71ade765cbedec982f59c21faec9722d2916fa8cbf63bcf3d0e970f1f`**，17,092,634 B；`UTS_VERSION="#152 SMP Fri Dec 11 13:23:41 CST 2026"`；`build_kernel152.rc=0`；无编译警告（ipmr.o/ip6mr.o 单独先编先过）。
- 配置未变（`CONFIG_IP_MROUTE=y`、`CONFIG_IPV6_MROUTE=y`、`CONFIG_COMPAT=y`）；`Module.symvers` 前后同为 `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530`（**未变**，既有 64 个 OOT 模块的符号 CRC 不受影响）。
- 回退镜像：`Image.gz.pre_mfc` = 原 #151 `f2bfb395…`（17,089,046 B）。
- 说明：内核构建号由 `scripts/build-version` 自增，本次为 **#152**；release 仍为 `6.18.60`，模块 vermagic（`6.18.60 SMP mod_unload aarch64`）不变。

### 1.6 QEMU 验证

环境：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 1024 -smp 1`；最小 initramfs（单静态 aarch64 `mfctest` + `/dev/console`）；`-append "console=ttyAMA0,115200 ignore_loglevel rdinit=/init -- <mode>"`。测试程序按 route 反编译形态复刻：

- v4：`socket(AF_INET, SOCK_RAW, IPPROTO_IGMP)` → `MRT_INIT` → `MRT_ADD_VIF(lo)` → 紧凑 add `0x24`（n=1）、`0x3C`（n=7 碰撞，0x0A/0x0B 置非零残留）、`0x20`（n=0）→ `0x89e1` 查询 → `0x20` 删除；
- v6：`socket(AF_INET6, SOCK_RAW, IPPROTO_ICMPV6)` → `MRT6_INIT` → `MRT6_ADD_MIF(lo)` → 紧凑 add `0x44`（n=1）、`0x5C`（n=7 碰撞）、`0x40`（n=0）、`0x5C`（n=6/N=7，route 常见形态）、`0x60`（n=8/N=8）→ `0x89e1` 查询 → `0x40` 删除；
- 每组同时跑 mainline `struct mfcctl`（60 B）/`struct mf6cctl`（92 B）add/query/del，证明双接受未回归。

#### 正例（#152 + 补丁）

| 用例 | 结果 |
|---|---|
| v4 vendor n=1（0x24）add / query / del | `rc=0/0/0`，查询 `pkt=0 byte=0 wrong_if=0`，删除后查询 `-EADDRNOTAVAIL`（ipmr_ioctl 无表项路径） |
| v4 vendor n=7（0x3C 碰撞）add/query/del | `rc=0/0/0` |
| v4 vendor n=0（0x20）add/query/del | `rc=0/0/0` |
| v4 mainline 60 B add/query/del | `rc=0/0/0` |
| v6 vendor n=1（0x44）add/query/del | `rc=0/0/0`，删除后查询 `-EADDRNOTAVAIL`（ip6mr_ioctl 无表项路径） |
| v6 vendor n=7（0x5C 碰撞）add/query/del | `rc=0/0/0` |
| v6 vendor n=0（0x40）add/query/del | `rc=0/0/0` |
| v6 vendor n=6/N=7（0x5C，route 常见形态：parent 在接口表内）add/query/del | `rc=0/0/0` |
| v6 vendor n=8/N=8（0x60=96 B，>mainline 长度）add/query/del | `rc=0/0/0` |
| v6 mainline 92 B add/query/del | `rc=0/0/0` |
| 汇总 | 10 组全部 EXPECTED；`MFC-TEST-DONE unexpected=0`；`qemu_rc=0`；`panic_marker=0` |

日志：`evidence/qemu/mfc_qemu_console_pos152b.log`（sha256 `c5512130…`）。

#### 负控制（原 #151，未打补丁）

| 用例 | 结果 |
|---|---|
| v4 vendor n=1（0x24）、n=0（0x20） | `-1 EINVAL`（**拒绝**，符合缺口判定） |
| v4 vendor n=7（0x3C） | **`rc=0` 误接受**（长度等于 `sizeof(mfcctl)`，`ttls` 语义错位；查询返回 0 但表项语义错误） |
| v6 vendor n=1（0x44）、n=0（0x40） | `-1 EINVAL` |
| v6 vendor n=7（0x5C）、n=6/N=7（0x5C）、n=8/N=8（0x60） | **`rc=0` 误接受**（mainline v6 检查是 `optlen >= 92`，三个 ≥92 的紧凑长度全部被长度检查放行，`if_set` 误解析） |
| v4/v6 mainline | `rc=0/0/0`（旧内核标准 ABI 正常） |
| 汇总 | 非碰撞长度全 `-EINVAL`；4 例“长度通过但语义错位”（v4 1 + v6 3）；`panic_marker=0` |

日志：`evidence/qemu/mfc_qemu_console_neg_pre151b.log`（sha256 `d2d59e20…`）。

**判定**：`XG040G-MFC-ABI-FIX` **PASS**（QEMU 正/负闭环）。

---

## 2. XG040G-N12-SCRATE-FIX（sch_rate 一行修复）

### 2.1 修复

- 源：`work/wp11/sch_rate/sch_rate.c`（`sch_rate.c.orig` sha256 `9aa2af18…`）。
- 改动（两处同条件）：
  `nla_len(opt) >= sizeof(u32) + NLA_HDRLEN` → `nla_len(opt) >= sizeof(u32)`。
- 修复后 sha256 `03b763607b092b111f3c5c502c37fd131751cf056929e8895977254b36c0587f`；diff：`sch_rate_rate_init_fix.patch`（sha256 `c4e65bdd…`）。
- 依据：官方 `sch_rate.ko rate_init@0x100790` 汇编 `ldrh/sub #4/cmp #3/b.hi`，即 payload>=4 解析；官方 `nova/bin/net` `FUN_000943f0` 以 `mov r3,#4` 发送 4 B raw TCA_OPTIONS（followups 证据 `ev_90434bd5…` / `ev_f9574db1…`）。

### 2.2 重建（#151）

- 构建目录：`work/mfc_scrate_20261211/sch_rate/build_fixed`；`make -C linux-6.18.60-151-src O=build151 M=... ARCH=arm64 CROSS_COMPILE=... modules`，`build_rc=0`（仅有 `missing MODULE_DESCRIPTION()` 常规告警）。
- 新模块：`sch_rate_fixed_151.ko` sha256 **`a7e787f4fc059c0b74c5fff8df14ddd1035bb604ad76c28ba091576a35a8a814`**，vermagic `6.18.60 SMP mod_unload aarch64`。
- `Module.symvers` 构建后已按单模块 modpost 规则从备份恢复（`d2af9a22…`）。

### 2.3 QEMU wash（kernel #151，Image.gz `f2bfb395…`）

用例：official 5.6.3 负控制 → fixed `a7e787f4` 全 wash → unpatched `0d34a12c` 对照。

| 检查 | 结果 |
|---|---|
| official 5.6.3 insmod | `ret=-1 errno=8 ENOEXEC`（`struct module` 尺寸检查干净拒绝；无 crash） |
| fixed insmod/注册 | `ret=0`；`sch_rate: registered, ret=0`；refcnt=0 |
| qdisc add（4 B raw `TCA_OPTIONS`，kind=rate） | `=> 0`；dump `kind=rate handle=00010000 parent=ffffffff` |
| class dump | `handle=00010000 parent=ffffffff info=00000000` |
| change | `-22 EINVAL`（源码设计，与官方一致） |
| **50×1000B 突发** | **recv=50，total_ms=4116**，50 ms 11 包 / 1 s 20 包 / 2 s 29 包，bstats `bytes=52100 packets=50 qlen=0` → **SHAPED** |
| del / after-del | `0`；回 `noqueue` |
| rmmod | `ok (attempt 1)` |
| 对照（未修复 `0d34a12c`） | `rate=0`，同一突发 `recv=0 / 12000 ms` → `BLACKHOLE` |
| 崩溃标记 | `panic_marker=0`，`done_marker=1`，`qemu_rc=0` |

日志：`evidence/qemu/n12fix_qemu_console.log`（sha256 `e5b963ea…`）。

**判定**：`XG040G-N12-SCRATE-FIX` **PASS**。

---

## 3. 台账（append-only，未提交）

追加到 `git/opros_build/docs/campaign/ledger/results.jsonl`：

| ID | status | 摘要 |
|---|---|---|
| `XG040G-MFC-ABI-FIX` | PASS | 官方紧凑 MFC ABI 全字段/olist/校验语义 REA；6.18.60 #152 双接受补丁；QEMU 正例 10 组（v4 4 + v6 6）`add→0x89e1→del` 全部 EXPECTED，`unexpected=0`；#151 负控制非碰撞 `-EINVAL`、4 例长度碰撞/≥92 长度误接受；Module.symvers 不变 |
| `XG040G-N12-SCRATE-FIX` | PASS | `work/wp11/sch_rate/sch_rate.c` 一行修复；重建 `a7e787f4…`；#151 QEMU wash 全生命周期 PASS，4B raw options → rate=10000，50 包 4116 ms SHAPED；未修复对照黑洞 |

台账追加结果：`results.jsonl` 1551 → 1553 行，`sha256_before=60339259…` → `sha256_after=adf8e87c…`（`evidence/ledger_append.txt`）；两行按 id 幂等追加，未重排既有行。

---

## 4. S-13 诚实限制

1. **未运行官方 `route` 二进制**：QEMU 内未搭建 32 位 RouterOS 运行库/CLI 环境；测试器 `mfctest` 复刻 route `FUN_000fd894`/`FUN_000fd604` 的 syscall 序列、level/optname、结构偏移与长度，字段值由测试给定。结构/长度/语义与反编译一致，但“官方 route 进程实际发帧”仍未执行。
2. **compat ioctl 未在 QEMU 复跑**：QEMU 用户态为 64 位，`0x89e1` 走 native `sioc_sg_req`（LP64）路径；官方 route 为 ARM32，走 compat `0x14/0x44` 路径。后者由 followups 波静态判定 CONTRACT-COVERED（`ev_b54e6f25…`/`ev_e32a001f…`），本次未再运行时覆盖。MFC setsockopt 结构为定宽 u32 字段，32/64 位同构，故接受性结论对 route 有效。
3. **60/92 字节碰撞启发式**：已按“官方 route 帧不可能全零 olist / mainline 合法帧 `ttls[2..17]`、`if_set[1..7]` 为零”设计；构造性 mainline 帧（如 v4 `ttls[0..17]` 全零、`ttls[18]=7` 且 `ttls[22..29]` 稀疏小值；v6 `ifs_bits[0]=7` 且 `ifs_bits[1..7]` 含小值）理论上可误判为紧凑。已记录，route 生产路径不产生此类帧。
4. **TTL 阈值映射**：紧凑 ABI 无逐 vif 阈值，映射为 1（规范 mrouted “TTL>1 转发”）；官方紧凑数据面固定 TTL 条件的实际反编译未在本波单独取证，属语义映射而非逐字节复刻。
5. **REA 重试**：`0x723c64`/`0x7241c4` 首次 fresh decompile 在 330 s 导入期限内 `provider_timeout`（内核全量构建并发负载）；以 900 s 期限重试均成功：`0x723c64` → `ev_882590ac…`（13:28:41）、`0x7241c4` → `ev_e6604c90…`（13:32:47），fresh 伪代码与 `pseudo_core` 同地址语料一致，且与 `0x724830` fresh 证据交叉核对。首次 timeout 的 JSON 作为诚实负结果保留在 `rea/`。
6. **GPL 源边界**：仅服务器可得的 RouterOS 5.6.3 GPL drop 在档；“7.26beta7 精确 GPL 源不在档”是负结果，不代表该 ABI 无源或 mainline 无此行为。
7. **无板级操作、未改官方二进制、未提交**；内核树补丁为 build-time compat 修订，回退见 §1.4。
8. **内核 #152 为全量重编**：`auto.conf` 时间戳触发大量对象重编，配置与 `Module.symvers` 均未变；板级波需以 `Image.gz c6f9ccf7…` 为准并复核启动项。

---

## 5. 证据与哈希

目录：`.../staging/wp12/pon_campaign/mfc_scrate_20261211/`

| 对象 | SHA-256 |
|---|---|
| 官方 Image726.elf | `2c79f464b5857123443de79d5f8914e713441ae3d14deb6a0ffef4dc978baa86` |
| 官方 route | `ee7cc3add653daeb8e36ab93442f93bf8b1dac44db030e2e88dd292ca1a101b6` |
| kernel #151（回退） Image.gz | `f2bfb3954bd9143f6417cc95068a4f6119e0d91b3dbaa6fb2a98cd2fd41c3063` |
| kernel #152 + mfccompat Image.gz | `c6f9ccf71ade765cbedec982f59c21faec9722d2916fa8cbf63bcf3d0e970f1f` |
| Module.symvers（前后一致） | `d2af9a22e33ced2d2ba1e5b3e7fd20851feff35819e6df5268ed16b4cd196530` |
| MFC 补丁 `0012-…patch` | `75420435a6a4fed8205ca22a61981c75b21c108b9946afc1f3bb04af67939764` |
| ipmr.c orig / patched | `bec29ba8…` / `564adb4d…` |
| ip6mr.c orig / patched | `adf00bad…` / `0afcea37…` |
| mfctest.c / mfctest | `0c0067fef4048a8b243ce9d17a5d3f5030a82b7ef3cad92295fd604589965862` / `8b539abf461116257aef3573ce52ff798f71d7384941c294d89d2de197904851` |
| mfc.cpio | `be66f2dd342a79819c004db03915f7897f190f5286e50ce9866d06d72277a2a4` |
| MFC 正例日志 / 负例日志 | `c5512130f8d1628aafcde2262ce620e2a30e42e85aaefc9e7f4159dbd6e02ebf` / `d2d59e20d80eb7a10869bc63250fac4b1931e41bb4624d7549174a155902ad71` |
| sch_rate fixed .ko | `a7e787f4fc059c0b74c5fff8df14ddd1035bb604ad76c28ba091576a35a8a814` |
| sch_rate.c orig / fixed | `9aa2af18…` / `03b76360…` |
| sch_rate 修复 patch | `c4e65bdd…` |
| N12 wash 日志 | `e5b963ea…` |

REA Evidence ID（本波 + 引用 followups）：

| 函数 | Evidence ID |
|---|---|
| `ip_mroute_setsockopt` 0x6d16b4 | `ev_302b22e7688cf7d7f0e8caf4c14c9ff25e86f444136d7a567ef3d72f07cac6ac` |
| `ipmr_mfc_add` 0x6d0838 | `ev_5dfc1bca115c70048438bc66cf03e818cdd60edc716faaf5b7bb60193be92aa9` |
| olist 解析 0x6d29c8 | `ev_a10033b5999542ad63738f1287bee24f88bb25f2314ba3d16820eb29a0ebe5c2` |
| vif 查找 0x6d299c（fresh） | `ev_6b61b280dabddcfc5a7ed0a3a9e7a1cf9d06ad6bbc3f0858a357f65350cff6d5` |
| cache 查找 0x6d2c88（fresh） | `ev_37830ab6ace62c10b5347e0042c473eab55b357e83270dcbab8cf243f9d3c123` |
| `ipmr_mfc_delete` 0x6d13d8（fresh） | `ev_6021ce283671cd75530f9e67958a612b001a069fb8f0692394c5478d6f4bd2e1` |
| `ip6_mroute_setsockopt` 0x724830 | `ev_b9a62d810d91862034dc259c7ddb8e3e64a0652d9fba028115ae562ef0c0bbdf` |
| `ip6mr_mfc_add` 0x723c64（fresh retry） | `ev_882590ac469fd15a7ad03fcf26a1345b727255cb57d941bd784b46a3f8b3428d` |
| `ip6mr_mfc_delete` 0x7241c4（fresh retry） | `ev_e6604c908eb6af3bde1b83dd18b4f923f9e0093002236ded65032847d5e120ea` |
| route mfcAdd 0xfd894 | `ev_dd7e29b975f3be7bbeb7669f3874ccdf973a42c67156fcec727d0704aa0bc80f` |
| route mfcDel 0xfd604 | `ev_7b08b8e1677b1762dcd47e5e3cea05bd40b7c27ef040cf7e1726c5ab12203adb` |
| route MRT socket 0xe9444 | `ev_04d8a05b4dec85a2d4bb81e6a4de856baf0e4d6c1ed0bdd38f60ead76d6fa2eb` |

---

## 附录 A：REA 重试状态

- `0x723c64` retry（900 s 期限）：**成功**，`kernel726_0x723c64_decompile_retry.json`，Evidence `ev_882590ac469fd15a7ad03fcf26a1345b727255cb57d941bd784b46a3f8b3428d`；伪代码与 `pseudo_core/functions/0x723c64.c` 一致。
- `0x7241c4` retry（900 s 期限）：**成功**，`kernel726_0x7241c4_decompile_retry.json`，Evidence `ev_e6604c908eb6af3bde1b83dd18b4f923f9e0093002236ded65032847d5e120ea`；伪代码与 `pseudo_core/functions/0x7241c4.c` 一致。
- 首次批量（330 s 期限）在构建负载下 `provider_timeout`，`kernel726_0x723c64_decompile.json` 内为 `{"error":"Analysis failed","code":"provider_timeout"}`（`0x7241c4` 首跑被中止，未落 JSON），按诚实负结果保留。

## 附录 B：QEMU 复现命令

```
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 1024 -smp 1 \
  -kernel <Image.gz> -initrd <mfc.cpio> \
  -append "console=ttyAMA0,115200 ignore_loglevel rdinit=/init -- positive" \
  -display none -serial file:<log> -monitor none -no-reboot
```

内核：`#152` = `Image.gz c6f9ccf7…`；负控制：`#151` = `Image.gz.pre_mfc f2bfb395…`。
