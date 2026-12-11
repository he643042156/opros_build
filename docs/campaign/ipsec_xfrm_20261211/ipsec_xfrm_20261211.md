# IPsec xfrm 官方属性 ABI 修复（XG-040G-MD / RouterOS 7.26beta7 用户态 + 6.18.60 内核）

- 日期：2026-12-11
- 波次目录：`work/pon_campaign/ipsec_xfrm_20261211/`（服务器 ax3lab）
- 内核目标：**#154**（= NETFIX-MECH #153 配置 + 本波补丁 0016）
- 判定：**PASS**（QEMU 正/负对照 + transport 回归；无板卡操作、无 commit）
- 上游：`docs/campaign/generic_groups_b1_20261211/generic_groups_b1_20261211.md`（sha256 `90e59529…`）§IPsec / 候选 `XG040G-IPSEC-XFRM-ATTR`

---

## 0. 结论摘要（含 S-10 勘误）

1. **104 B leftover 的真实来源不是 SA 消息，也不是回程失效原因。** 诊断内核抓包证明：它是官方
   32 位 `ipsec` 守护进程在每次策略变更后发送的 **GETPOLICY（type 0x15）探测消息**——
   `nlmsg_len=184`（16 + 完整 `struct xfrm_userpolicy_info` 168 B），mainline/官方 5.6.3 均以
   `sizeof(struct xfrm_userpolicy_id)=64` 为 hdrlen 解析，尾部 104 B 被当作属性；首 4 字节为 0
   （`nla_len=0`）→ `nla_ok()` 失败 → 打印 “104 bytes leftover”。官方 GPL 5.6.3-mtk 树的
   `lib/nlattr.c` 与 mainline 逐字节相同（diff rc=0），即**官方内核对同一探测消息同样会打印该告警**；
   它是良性探测（handler 只读前 64 B 的 sel/index/dir），不阻塞 SA/策略安装。
2. **回程失效的真实根因是官方 uapi 的 vendor 打包布局与 mainline 的漂移。** 官方 5.6.3-mtk
   GPL 树把 `xfrm_address_t` 标为 `__attribute__((packed))`，并给 `xfrm_usersa_info`/
   `xfrm_userpolicy_info` 加 `aligned(8)`；32 位守护进程实测报文里 **`XFRMA_TMPL` 的 `saddr`
   位于偏移 26（mainline 为 28）**。6.18 按 mainline 读取 → 策略模板 saddr 损坏（实测：
   官方写 `192.168.99.2` 于 +26，6.18 在 +28 读到 `99.2.0.0`）→ 出方向 `xfrm_state_find`
   找不到 SA、入方向 `xfrm_state_ok()` 模板 saddr 不匹配 → ESP 解密计数增长但包被丢弃；
   回程 SA 无字节、双向 ping 全丢。官方内核用同一 packed 头编译，故无此问题。
3. **次生漂移：`XFRMA_ENCAP`。** 官方 packed 布局载荷 22 B（`nla_len=26`，`encap_oa@6`），
   mainline 24 B（`oa@8`）；6.18 的 `xfrm_encap_tmpl` 最小长度 24 会**拒绝官方 NAT-T SA 安装**
   （QEMU 直连未触发 ENCAP 属性；真机 NAT-T 必须支持）。本波已双接受。
4. **修复**（补丁 `0016-xfrm-official-attr-abi.patch`，仅 `net/xfrm/xfrm_user.c`）：
   compat(32 位) 发送者的 `XFRMA_TMPL` 就地规范化 saddr 26→28（64 B/条，长度不变）；
   `XFRMA_ENCAP` 双布局接受并在消费侧转换；compat 发送者的 GETPOLICY/DELPOLICY 在
   `nlmsg_len ≥ 184` 时以 168 为 hdrlen 解析，消除 104 B 告警（查找语义不变）。
5. **QEMU 验证**（内核 #154，正/负对照）：修复后隧道双向 ping **0% 丢包**、**双向 SA 均
   SEEN-TRAFFIC（336 B/6 包，两端一致）**、内核 **0 条 leftover**；transport 策略回归
   216 B/6 包、0% 丢包。负对照（#152 源码 + 诊断 #900）：100% 丢包、单向计数、
   3×104 B leftover。

---

## 1. 证据链

### 1.1 官方内核源码（GPL 5.6.3-mtk，权威依据）

服务器 `/home/free/ros-work/linux-5.6.3-mtk` 为 MikroTik GPL 内核树（与上游 5.6.3 同基线）：

- `include/uapi/linux/xfrm.h` 差异（`evidence/vendor_563mtk_uapi_xfrm.diff`）：
  - `xfrm_address_t` → `__attribute__((packed))`；
  - `struct xfrm_usersa_info`、`struct xfrm_userpolicy_info` → `__attribute__((aligned(8)))`。
- `net/xfrm/xfrm_user.c` 差异（`evidence/vendor_563mtk_xfrm_user.diff`）：唯一功能改动是把
  `if (in_compat_syscall()) return -EOPNOTSUPP;` 用 `#if 0` 关闭，注释 “our exchange structures
  are fixed and compatible”（因为结构体已被 aligned(8) 固定为 32/64 位同尺寸）。
- `lib/nlattr.c`：与上游**无差异**（`diff -q` rc=0）→ 官方内核同样会产生 “leftover” 告警。
- 其它 vendor xfrm 改动（`xfrm_input.c` 用 `check` 代替 `async && recheck`、`xfrm_policy.c`
  `fp_xfrm_changed` 快路径、ARM 非对齐访问）与本缺陷无关，已核对。

### 1.2 官方 32 位 `ipsec` 守护进程（REA 反编译）

二进制：`/home/free/rosroot-726b7/bndl/security/nova/bin/ipsec`（ELF32 ARM EABI5，
sha256 `57814230bd5e9e48eccc14ab8e69eac45776469c331a35cb5974c9f13e81bde8`）。
REA（Ghidra 12.2）`decompile-all` 完成：2993 函数（2481 written / 512 external），
伪代码 `rea/ipsec_pseudo/`，索引 `rea/ipsec_pseudo/decompile-index.json`。

关键函数（副本在 `evidence/`）：

| 函数 | 作用 | 关键事实 |
|---|---|---|
| `FUN_00071e58` | NEWPOLICY/UPDPOLICY 构造 | 基长 `0xb8`=184=16+168；可选 IF_ID 属性 `0x1f0008`；模板属性 `0x50044`（type 5，len 68，payload 64，vendor 布局） |
| `FUN_000709cc` | NEWSA/UPDSA 构造 | 基长 `0xf0`=240=16+224；auth `0x14`(ALG_AUTH_TRUNC)、crypt `0x2`、AEAD `0x12`、encap `0x1a`(26=4+22，oa@6)、IF_ID `0x1f` |
| `FUN_0006a564` | 策略探测 | 发送 GETPOLICY（type 0x15, len 0xb8+attr），载荷为完整 `xfrm_userpolicy_info`，三方向各一次 |
| `FUN_00061260` | GETSA 回复解析 | 属性起点 = 报文 +0xf0（16+224）；ENCAP 读 sport/dport @ payload+2/+4；ALG 布局 mainline 一致 |
| `FUN_00071a74` | SA add 包装 | 向 `FUN_000709cc` 传 NAT-T encap type=2 与端口（param_7 时） |
| `FUN_00071844` | ALLOCSPI（getspi） | `nv::Netlink::send`，nlmsg_len=0xf8=248=16+232 |

结论：守护进程严格使用**官方 5.6.3-mtk uapi 布局**（packed + aligned(8)），不是 mainline 布局。

### 1.3 QEMU 实测报文（诊断内核 #900 = #152 源码 + 诊断打印）

诊断补丁：`patches/diag_nlattr.patch`（lib/nlattr.c：`rem>0` 时打印 comm/stream_len/rem 与
属性流 hex）、`patches/diag_xfrm_user.patch`（xfrm_user.c：comm=ipsec 时打印 type/len/min/
attrlen 与整段 payload hex）。构建 #900 `Image.gz a259122d…`。

负对照 transcript：`qemu/diag_run2.txt`（`evidence/qemu/diagA-console.log` / `diagB-console.log`）。
场景与 groups-b1 相同：A `192.168.99.1`、B `192.168.99.2`，IKE2 PSK，ICMP tunnel 策略双向。

**(a) 104 B leftover 的确切报文**（每次策略变更 3 条，IN/OUT/FWD 探测）：

```
XFRMDIAG type=0x15 len=184 min=64 attrlen=104 seq=17 pid=890
  payload[0:64]: c0 a8 63 02 ... c0 a8 63 01 ... 02 00 20 20 01 ...
netlink: 104 bytes leftover after parsing attributes in process `ipsec'.
NLATTRDIAG comm=ipsec stream_len=104 maxtype=41 rem=104 validate=0x0
NLATTRDIAG: 00000000: 00 00 00 00 ...      <- 首 4 B = nla_len 0
```
即：完整 `xfrm_userpolicy_info` 固定段（168 B）中，内核从 +64 起当作属性；首字为 0 →
`nla_len=0` → 解析立即停止；`rem=104`。**与官方行为一致**（官方 `lib/nlattr.c` 无差异）。

**(b) SA 安装报文（无 leftover）**：

```
XFRMDIAG type=0x1a len=980 min=224 attrlen=740 seq=20 pid=890   (UPDSA)
XFRMDIAG type=0x10 len=980 min=224 attrlen=740 seq=21 pid=890   (NEWSA)
attr 0: type=23 len=540  (XFRMA_REPLAY_ESN_VAL, bmp_len=4, 定长 540)
attr 1: type=20 len=96   (XFRMA_ALG_AUTH_TRUNC, "hmac(sha1)")
attr 2: type=2  len=104  (XFRMA_ALG_CRYPT, "cbc(aes)")
```
（属性编号与 mainline 5.6.3 枚举一致；ENCAP 在无 NAT-T 时不出现。）

**(c) 策略模板布局实测**（NEWPOLICY len=252，attrs=68=一个 XFRMA_TMPL）：

| 模板样例（64 B payload） | 官方(vendor) 解释 | 6.18(mainline) 解释 |
|---|---|---|
| `... 02 00 c0 a8 63 02 ...` @+24 | family=AF_INET, **saddr@26 = 192.168.99.2** | saddr@28 = `a8 63 02 00` → **99.2.0.0（损坏）** |
| `... 02 00 00 00 00 00 ...` @+24 | saddr@26 = 0.0.0.0（通配） | saddr@28 = 0.0.0.0（相同） |

这解释了负对照只发生“单向可用”：模板 saddr=0 的方向 SA 查找成功（有 168 B/3 包计数），
非零方向模板被读坏 → 解密后 `xfrm_state_ok()` 失败（策略校验丢包）/出方向找不到 SA。

**(d) 负对照终态**（`qemu/baseline_152.txt`、`qemu/diag_run2.txt`）：

- 双向 ping 100% loss；
- `.1→.2` SA `spi=0x93511626` 两端 `SEEN-TRAFFIC` 168 B/3 包；反向 `spi=0x93472E58` 无字节；
- 内核 3×104 B leftover（GETPOLICY 探测）。

---

## 2. 语义裁定（对照官方二进制）

1. **结构固定域**：`xfrm_usersa_info`=224 B、`xfrm_userpolicy_info`=168 B、`xfrm_userspi_info`
   =232 B、`xfrm_userpolicy_id`=64 B —— 官方守护进程实测 `16+{224,168,232,64}` 与 mainline
   一致（aligned(8) 已消除 32 位尾部 padding 差异），故固定头无需转换。
2. **仅含 `xfrm_address_t` 且其后成员对齐敏感的子结构存在漂移**：
   - `xfrm_user_tmpl`：size 64 不变，仅 `saddr` 26→28；
   - `xfrm_encap_tmpl`：size 22→24，`encap_oa` 6→8。
   官方内核以 packed 布局收发；我方按 mainline 头编译。
3. **双接受规则（R-01 对齐官方）**：
   - 32 位（compat）发送者 → vendor packed 布局（本产品唯一用户态为官方 32 位守护进程）；
   - 64 位（native）发送者 → mainline 布局（保持原生工具兼容）。
4. **GETPOLICY 探测**：官方内核同样告警，但 handler 语义（dir/index 取前 64 B）不变；我方
   通过“完整固定段解析”消除告警，属语义保持的超集改进（IF_ID 属性在该类消息中从“被误当
   尾部”变为“被解析”，与本产品守护进程的发送意图一致）。

---

## 3. 修复（补丁 0016）

文件：`patches/0016-xfrm-official-attr-abi.patch`（sha256
`33d8003543eec25e1966c77bc797271f41edf5f73d48496e65054352640270c8`，5176 B），
仅改 `net/xfrm/xfrm_user.c`；`patch -p1 --dry-run --batch --forward` 对 #152 源码树
**rc=0**；`patch -p1 -R` 可逐字节回退。

1. **XFRMA_TMPL vendor 规范化**（compat 发送者）：`xfrm_ros_tmpl_fixup()` 对每条 64 B 模板
   `memcpy(tmp, t+26,16); memset(t+26,0,2); memcpy(t+28,tmp,16)`（经局部缓冲，无重叠 UB），
   属性/记录长度不变；在 `nlmsg_parse_deprecated` 成功后、dispatch 前调用，覆盖
   NEWPOLICY/UPDPOLICY/ACQUIRE 等所有携带模板的消息。
2. **XFRMA_ENCAP 双布局**：`xfrma_policy[XFRMA_ENCAP]` 改为
   `NLA_POLICY_VALIDATE_FN(NLA_BINARY, xfrm_encap_attr_validate, 0)`（接受 payload 22 或 24，
   其余 -EINVAL）；`xfrm_encap_alloc()` 在 NEWSA/UPDSA 的 `xfrm_state_construct()` 与 MIGRATE
   的 `xfrm_add_acquire()` 消费点把 22 B packed 转为 24 B 内核结构（oa 6→8）。
3. **GETPOLICY/DELPOLICY 完整固定段解析**（compat 发送者，`nlmsg_len ≥ 184`）：
   hdrlen 由 64 改为 168 后调用 `nlmsg_parse_deprecated`；handler 仍从 payload 前 64 B 读取
   sel/index/dir（行为与官方一致），尾部不再被误解析，104 B 告警消失；IF_ID 属性（如发送）
   正常进入 `attrs[]`。

---

## 4. 内核构建（#154）

| 项 | 值 |
|---|---|
| 源码 | `work/kernel149/linux-6.18.60-154-ipsec-fix-src`（= #152 源码树 + 0016；NETFIX-MECH 未改内核源码） |
| 配置 | `config/xg-040g-md-realdev-k153.config`（NETFIX #153，sha256 `8f29086d060c9d344bd19fc7f9e16294963c2e05920036fd2570cdb86c1a9150`）；构建后 `.config` 与 #153 逐字节相同（`cmp` 0 差异） |
| 工具链 | `aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0`（`/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin`，与 #152/#153 同） |
| 构建目录 | `work/kernel149/build_ipsec154c`，`KBUILD_BUILD_VERSION=154`，`-j12 Image.gz` |
| banner | `#154 SMP Fri Dec 11 17:34:23 CST 2026` |
| Image.gz | `d3c4a55c7213b64a6157df14c3c6455c596ee7098700ea7599344069fbc101df` / 17,094,604 B |
| Image | `b16d90893117ec667ee3de7b45ceee6cd05d832ccd8e901eadcf7914fe1d587f` |
| vmlinux | `9627be282fac7c7852698caa65ebee13af37694926bc2c78802f2c6c79383257` |
| System.map | `34e7801a58ff6f6b55395be0591f3dc1a49f8ddfea21e78d373d7334c2969c46` |
| 构建日志 | `build_ipsec154c/build_fix154c.log`（rc=0，无编译错误；`net/xfrm/xfrm_user.o` 已重编） |

**依赖与编号说明（诚实项）**：NETFIX-MECH 波已于 17:02 产出 #153（`Image.gz c898f270…`，
配置并集 5 个 `=m`，源码零改动）。因此本波修复顺延为 **#154**，构建在 #153 配置之上；
若后续还有波次要合并新配置，应以 #154 为基继续（补丁 0016 与配置变更正交）。

**Module.symvers/模块 ABI**：本波仅构建 `Image.gz`（不产出模块）；补丁不改任何导出符号、
不改 built-in 结构布局，故既有 65 个 OOT 模块的 CRC 集不受影响（#153 的 symvers
`d2af9a22…` 仍为基线）。如需严格产线证据，可在协调构建时追加 `modules` 目标复核 symvers。

---

## 5. QEMU 验证（S-5 预验）

环境：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 1536 -smp 2`，DTB `7c1859f6…`，
官方用户态 initrd boot74-gapfix `3f422bfb…`。脚本：`qemu/run_fix_qemu.sh`、
`qemu/ipsec_fix_test.py`（正/回归）、`qemu/run_diag_qemu.sh`、`qemu/ipsec_two_instance_diag.py`
（负对照）。实例：A `39284`/ether2 `192.168.99.1`（MAC …:58），B `39384`/ether2
`192.168.99.2`（MAC …:68），socket 链路 UDP 49401↔49402。

### 5.1 正例（内核 #154，`qemu/fix_run.txt`，sha256 `b568991c…`）

| 检查 | 结果 |
|---|---|
| IKE2 PSK | A responder / B initiator，`state=established`，`ph2-total=1` |
| 隧道 ping A→B | `sent=3 received=3 packet-loss=0%` |
| 隧道 ping B→A | `sent=3 received=3 packet-loss=0%` |
| SA `0x189B8A22`（.1→.2） | 两端 `SE`，`current-bytes=336 current-packets=6` |
| SA `0x39B04E62`（.2→.1） | 两端 `SE`，`current-bytes=336 current-packets=6` |
| 内核 leftover | **0 条**（fixA/fixB console `grep -c leftover` = 0） |
| transport 回归（tunnel=no） | 双向 ping 0% 丢包；SA `0x4B4E3CF6`/`0xE396F9` 两端 `SE` 216 B/6 包；`ph2-state=established` |

### 5.2 负对照（#152 源码 + 诊断 #900，`qemu/diag_run2.txt`，sha256 `dca523f8…`）

| 检查 | 结果 |
|---|---|
| 双向 ping | 100% loss |
| SA .1→.2 | 两端 SEEN-TRAFFIC 168 B/3 包（单向可用） |
| 反向 SA | 0 字节（从未使用） |
| 内核 leftover | 3×104 B（GETPOLICY 探测；每次策略变更一组） |

### 5.3 判读

- 正例满足任务验收的全部条件：**双向 ESP 计数、回程 SA 被使用、隧道 ping 0% 丢包、
  无 netlink leftover**；transport 策略回归证明普通传输模式 SA 仍可建立并承载流量。
- 负对照在同一 initrd/拓扑/场景下复现 groups-b1 的单向+丢包+告警，且诊断抓包把
  “104 B = GETPOLICY 固定段尾部”钉死，排除了“SA 消息属性未解析”的旧假设。

---

## 6. 交付物与哈希

- 报告：本文件。
- 修复补丁：`patches/0016-xfrm-official-attr-abi.patch`（sha256 `33d80035…`）；
  已落 `git/opros_dev/kernel/patches/0016-xfrm-official-attr-abi.patch`，
  `git/opros_dev/kernel/PATCHES.md` §9 已追加（flock）；`git/opros_dev/kernel/config/xg-040g-md-realdev-k153.config` 复用。
- 诊断补丁（仅负对照，不交付生产）：`patches/diag_nlattr.patch`、`patches/diag_xfrm_user.patch`。
- 内核构建：见 §4（`build_ipsec154c/`）。
- QEMU：`qemu/`（scripts + transcripts）、`evidence/qemu/`（fixA/fixB 与 diagA/diagB console logs）。
- REA：`rea/ipsec_pseudo/`（全部 2481 个伪代码）、`rea/ipsec_decompile_all.log`、
  `evidence/0x71e58.c` 等关键函数副本、`evidence/vendor_563mtk_*.diff`。
- R-08 镜像：服务器 `work/fwdfast_kmod/kernel/xfrm_official_abi_20261211/` ↔ Windows
  `E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod\kernel\xfrm_official_abi_20261211\`
  （3 文件 sha256 逐字节一致：patch `33d80035…`、`xfrm_user.c` `ebd7888e…`、README `7edfb07f…`）。
- `SHA256SUMS`：本目录（全部交付件）。
- 台账行：`XG040G-IPSEC-XFRM-FIX`（CAMPAIGN ledger，flock 追加）。

**声明**：0 板卡操作、0 commit/push；生产内核模块集未重建；QEMU 结论以本目录 transcript 为准。

---

## 7. 遗留与后续

1. **真机 NAT-T 复核**：ENCAP 双布局已在代码层修复，但 QEMU 直连未产生 ENCAP 属性；上板
   窗口需在 NAT-T（ESP-in-UDP 4500）路径复测 SA 安装与双向流量（groups-b1 §4.2 配方）。
2. **内核→用户方向（parity 观察项）**：官方内核向 32 位守护进程输出 packed 布局的
   `XFRMA_TMPL`（saddr@26）与 22 B `XFRMA_ENCAP`；我方 dump/reply 仍为 mainline 布局。
   QEMU 中未观察到对数据面/策略激活的影响（守护进程的 GETSA 解析与策略模板读取对本场景
   不敏感），但属“与官方字节布局不完全对齐”的遗留项；如后续板级出现策略显示/协商异常，
   应补一个 compat 输出转换（参考 xfrm_compat.c 的 alloc_compat 思路，但按 vendor packed 语义）。
3. **官方 vmlinux REA 结果（诚实记录）**：`Image726.elf`（12 MB）经 Ghidra 长时限
   （REA_GHIDRA_STARTUP_TIMEOUT_MS=1500000，checkpoint 模式）完成导入并保存分析快照
   （`rea/ghidra_ckpt/…/program-5523ad31….gzf`，sha256 `ba89bd06…`）；但该 ELF 的
   `.symtab` 仅含 4096 个导出符号，`xfrm_user_rcv_msg`/`xfrm_add_policy` 等 static 处理函数
   不在 Ghidra 程序清单中（`procedure_not_found`，见 `rea/Image726_rcvmsg.json`）；REA 清单
   检索仅能列出 58 个导出的 xfrm 核心函数（`rea/Image726_xfrm_search2.json`，evidence
   `ev_705bbc…`）。因此官方 xfrm_user 语义以 **GPL 5.6.3-mtk vendor 源树**（uapi/xfrm_user/
   nlattr 逐文件 diff，与上游同基线）为权威依据，并与守护进程实测报文互证；若需函数级
   伪代码，需按 REA 建议以 `REA_GHIDRA_SEED_FILE` 注入已知入口地址另行分析。
4. **若与 NETFIX-MECH 的 #153 后续配置再次并集**：以 #154 源码 + 0016 为基，配置按新并集
   重生成；补丁 0016 与配置正交，无需改写。

---

## 8. 台账行（CAMPAIGN ledger）

- 文件：`git/opros_build/docs/campaign/ledger/results.jsonl`（append-only，flock）
- 行 ID：`XG040G-IPSEC-XFRM-FIX`
- status：`PASS`
- note：见 `ledger_row.json`（含报告/补丁/内核/证据哈希与路径）。

（完）
