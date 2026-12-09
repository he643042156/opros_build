# W10-C — 官方 7.26 PON CLI 路径对齐：官方记录 + 官方提供者 + 自有 pon 包合同实现

- 日期：2026-12-08（CST）；范围：**服务端 REA + 实现 + 自有 QEMU + Boot #62 FIT/runbook；未上板、未 git**
- 交付根：`$S/pon_campaign/official_pon_cli_20261207.md`，`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`
- 实现源码/构建产物：`$S/pon_campaign/w10c_impl/{src,build,fit,evidence}`
- 依据：用户 2026-12-08 裁定（W10-C 任务书）：
  - “the CLI path must match the OFFICIAL 7.26 PON CLI — whatever the official package defines, we mirror. WinBox PON tab already works (Boot #60/61).”
  - “analyze the official /bndl/pon package carried by the official image, reuse its console data AS-IS (official records are natively valid for the 7.26beta7 parser — this dissolves the injection-grammar problem), and implement OUR provider to the OFFICIAL provider contract (REA-derived), bridging to our kernel PON state (genl xpon + sysfs + pond).”
- 上下文：W10-B `parser_rea_20261207.md`（`c30fce75…`）判定克隆记录不建行；W7-C `menu_machinery_20261207.md`（`00d46172…`）；Boot #59/#61 板级证据；内核 #149 `5402b2ba…`、DTB `cd34284b…` 不变。

---

## 0. 判定

**OFFICIAL-CLI-READY**（服务端 + QEMU；板级复核项见 §8 待证）。

- 官方 CLI 路径按官方定义原样出现并由**官方 net 提供者**渲染出行：`/interface ethernet pon`（11 个动作，无 add/remove）；`print` 官方列 `NAME, VENDOR-ID, SERIAL-NUMBER, REGISTRATION-ID, SW-VERSION, HW-VERSION, OMCC-VERSION`；`print detail/value-list/terse` 官方字段完整；`set` 官方校验；`monitor` 输出 `name/status/onu-state`。QEMU 实测行渲染成功（W10-A/B 的空表问题消失）。
- 官方数据零修改：官方主 console DB `1073741824.mem`（`77810ccc…`）内已含官方 PON 菜单/字段；Boot #62 initrd **删除**了 W10-A/B 自制的 `1342177280.mem`；官方 loader/mproxy/libumsg/主 DB 哈希不变。
- 官方提供者合同（REA）：PON 菜单 marker `0xffff0014` → program `0x14` = **net**（libumsg PRinf 条目 45）。官方 net 在 port-info（GDRVINFO 厂商 magic `0xafaf4554`、caps=1、type 0）且 `nv::hasPackage("pon")` 时创建 PON 对象并渲染官方 CLI 行；我们的 `portinfo.ko` 仅复刻官方厂商 ABI。
- 自有 provider 实现官方合同：
  1) `/nova/bin/pon-provider`（program `0x6c`，WinBox 既有面）新增官方字段 `0x1388/0x1389/0x138a/0x13ec–0x13f5` 与官方 set 映射（REA net `FUN_0003f3e8`/`FUN_0004052c`/`FUN_000e7470`）；修复 Boot #61 启动顺序缺陷：延迟/按请求获取，QEMU mock 实测 `PON objects present after 85s (timer); state acquire`。
  2) `/pckg/pon/nova/bin/omcimain`（官方 pon 包唯一用户态程序合同）由 `omcimain_pon` 实现：TCP 127.0.0.1:3097 文本 Proc 协议（`> ` 提示；`misc check_ready`→`is_omci_ready=`；`mib attr set/get`；`mib me`；`info omcimsg_count`），桥接 xpon sysfs/debugfs 与 airoha-pond 在线状态；诚实 no-OLT（`is_omci_ready=0`）。QEMU 实测 net 在 mock ready=1 后下发完整 11 条 `mib attr set` 配置向量，桥文件/内核身份写入正确。
- **重要事实更正（官方 pon 包本体）**：官方 rootfs **不携带** `/bndl/pon`；官方 NPK、`all_packages` 与运行 VM 均无 `pon` 包/`omcimain`（`REPORT-PON-CLI-7.25.2.md` `912dec6b…` §1.2/§12.5）。本工程 initrd 中的 `ros/bndl/pon` 是 PON 项目自建 bundle（omcimain stub `14565e55…` + 自有 trex compat 模块），**不是官方数据**。因此“官方记录 AS-IS”落在**官方主 DB 的官方 PON 记录**上（本已随官方 rootfs 进入 initrd、从未修改）；“官方 pon 包合同”落在官方 net 期望的 omcimain Proc 合同上（REA 推导）。已登记豁免 `PON-R7-SUPERSEDE-20261208`（§7）。

---

## 1. 官方输入盘点（定位、哈希、开包结论）

### 1.1 官方 rootfs（`work/rootfs`，7.26beta7 arm64）

| 项 | 值 |
|---|---|
| 官方主 console DB | `nova/lib/console/1073741824.mem` sha256 `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2`（2,162,712 B） |
| 官方 loader / mproxy / libumsg / parser | `50089c18…` / `e4cf19cd…` / `e8182610…` / `7d5843e0…` |
| 官方 net | `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`（1,846,012 B，ARM32 EABI5） |
| `bndl/` 内容 | `advanced-tools dhcp hotspot ipv6 ppp security wifi`——**无 `pon`** |

- 官方主 DB 含 `pon`、`ploam-password`、`olt-max-mtu`、`omcc-version` 等字符串，证明官方 PON CLI 数据在**主 DB**，不在独立包。
- 交叉证据：`/home/free/xg-040g-md/pon/REPORT-PON-CLI-7.25.2.md` sha256 `912dec6b23df5f76d1cc9da60374eb10b1380f80e60afae7bacbde07d7173cd3` §1.2/§12.5：主 NPK、公开 `all_packages-arm64-7.25.2.zip`、运行 VM 的 `/pckg` 均无 `pon`/`omcimain`。
- 本工程 initrd 的 `ros/bndl/pon/nova/bin/omcimain` sha `14565e55cec4bba38a9605f7626317f1315b3777b982f224288443a5d0ebfaae`（由 `/home/free/xg-040g-md/pon/compat/omcimain/omcimain_stub.c` 构建的 ARM32 stub）与自建 trex compat 模块（6.18.60 vermagic）——PON 项目自建，**非官方**；本波替换为我们自己的合同实现，官方文件未动。

### 1.2 官方 PON 菜单记录（官方主 DB，未修改）

| 项 | 值 |
|---|---|
| 菜单记录 | `/root/interface/ethernet/pon`，VA `0x400210d8`（file `0x210d8`），class `0x40200cec`，flags `0x20208288` |
| 父菜单 | `ethernet`（记录 +0x18 = `0x40021040`） |
| 子命令向量 | `0x40031628`，11 项：`disable edit enable export find get monitor print recursive-print reset set` |
| schema | VA `0x400317f8`，长度 `0xa0`（20 个 `{descriptor,type}` 对） |
| 程序标记 | `+0x70 = 0xffff0014`（handler 0，program `0x14`） |
| monitor 子记录 | VA `0x400817ac`；参数 `numbers/proplist/interval/once/...` |

### 1.3 官方 provider 身份（REA）

- libumsg PRinf 表（Ghidra VA `0x963dc`，stride `0x1c`，137 项；W10-A 运行时基址 `0x863dc`）：条目 45 = `"net"`（name ptr `0x8ae7c`，len 3），**program id `0x14`**；与 PON 菜单 marker `0xffff0014` 完全对应。
- 结论：官方 `/interface ethernet pon` 的对象与行由**官方 net** 提供；替换 net 是红线，不可行。可实现的官方合同 = **net 期望的 pon 包用户态（omcimain）合同** + net 的 PON 字段/getall/set 合同（供自有 WinBox provider 对齐）。

---

## 2. REA 合同（7.26beta7 官方二进制，地址为 Ghidra VA）

工具：服务器 REA 6.10.1 + Ghidra 12.2（JAVA_HOME=`tools/jdk25`，`GHIDRA_INSTALL_DIR=tools/ghidra_tmp/ghidra_12.2_PUBLIC`，`rea/bin/rea`）；语料 `work/pseudocode_user/` 先行；net 以 `decompile-all` 地址窗（`0x3f000-0x42000`、`0xe0000-0xe9a00`）导出，产物 `/tmp/w10c/pseudo_net_a|b`（本地镜像 `w10c_rea/net_a_funcs|net_b_funcs`）。

### 2.1 PON 对象创建（net `FUN_00041dd0`，LAB_00043494）

- 条件：`iface+0x154` port-info 存在且首 dword == 0（type 0）、`iface+0x110` PonTrex 槽为空、`nv::hasPackage("pon",3)` 为真。
- 创建：`malloc(0xc0)`；vtable `0x1a717c`；名称 `sprintf("PON@%s ", iface->name+4)`；默认 `vendor="MKTK"`、sw `"v7.99"`、hw `"v1.0"/"v1.1"`、OMCC `0x80/0xb1`、serial `"QCOM"`；可执行 `/pckg/pon/nova/bin/omcimain`；端口 `0xc19`（3097）；cwd `/proc/trex/`；参数 `omciibc_devname=PON@<iface>`、`trex_cpuid=<cpu>`；对象存入 `iface+0x110`。
- port-info 来源：`ETHTOOL_GDRVINFO.reserved2[0]=0xafaf4554`、`reserved2[4]=caps`、`reserved2[8]=extra`；caps 位 0/6/0xB 走 type-0 分支（我们的 `portinfo.ko` 即此 ABI 的自有 shim）。

### 2.2 官方字段合同（net `FUN_0003f3e8` getall；`FUN_0004052c` set；`FUN_000e7470` monitor）

- getall 顶层插入 `0x1388` exists(bool) + `0x13ec..0x13f4` 字符串 + `0x13f5` OMCC(u32)，随后调用 PonTrex vtable+`0x08`（monitor）插入 `0x1389` status(string)、`0x138a` olt-max-mtu(u32)。

| id | 名称 | 类型 | 说明 |
|---|---|---|---|
| 0x10006 | name | string | 接口名 |
| 0x1388 (5000) | pon | bool | PON 对象存在（WinBox tab 门控） |
| 0x1389 (5001) | status | string | net 12 状态机状态字符串 |
| 0x138a (5002) | olt-max-mtu | u32 | OLT 上报 `Max_frame_size` 最大值 |
| 0x13ec (5100) | ploam-password | string(10) | PLOAM 密码 |
| 0x13ed (5101) | loid | string(≤24) | LOID |
| 0x13ee (5102) | loid-password | string(≤12) | LOID 密码 |
| 0x13ef (5103) | vendor-id | string(4) | 厂商 ID |
| 0x13f0 (5104) | serial-number | string(8) | 序列号 |
| 0x13f1 (5105) | equipment-id | string(≤20) | 设备 ID |
| 0x13f2 (5106) | registration-id | string(≤36) | 注册 ID |
| 0x13f3 (5107) | sw-version | string(≤14) | 软件版本 |
| 0x13f4 (5108) | hw-version | string(≤14) | 硬件版本 |
| 0x13f5 (5109) | omcc-version | enum | OMCC 版本（128-134/176-181） |
| 0xfe000a | disabled | bool | enable/disable |

- set（`FUN_0004052c`）：逐字段 `has<id>` + 校验后写回 PonTrex 字符串槽；状态 ≥2 且有变化时调用 vtable+`0x5c` 重新配置（QEMU 实测触发 `/proc/trex` 写入 `trex: WRITE gpon/mac <replug`）。
- monitor（`FUN_000e7470`）：`status = table[0x1b5cf8 + state*4]`（12 态，越界 `"unknown"`）；`olt-max-mtu = PonTrex+0x74`。

### 2.3 官方 pon 包用户态合同（net `FUN_000e352c` Proc 引擎 + `FUN_000e9228` OMCI 配置）

- 传输：TCP `127.0.0.1:3097`（`param+0x2a`）；`setsockopt(SO_SNDTIMEO,2s)`；客户端先发 `">"` 等提示（2000 ms），再逐条写命令（`\n`），等 `"> "`（200 ms）读回复；每次查询可新建连接。
- 命令/回复：
  - `misc check_ready` → 回复须含 `is_omci_ready=<0|1>`（`FUN_000e7a60` 解析键值）；
  - `mib attr set <me> <blk> <attr> <value>`（net 一次下发 11 条：`7 0 1 <sw>`、`7 1 1 <sw-digits>`、`256 0 1 0x<vendorhex>`、`256 0 2 <hw>`、`256 0 3 <vendor>,0x<serialhex>`、`257 0 1 <equipment>`、`257 0 2 <omcc>`、`256 0 10 <loid>`、`256 0 11 <loidpwd>`、`11 0 5 0`、`146 0 5 0,0,0`）；
  - `mib attr get <me> <blk> <attr>` → 值（`FUN_000e7d20/FUN_000e7d7c` 解析十进制/`0x`十六进制）；
  - `mib me 11 65535 8` → 含 `Max_frame_size` 行（olt-max-mtu 来源）；
  - `info omcimsg_count` → 计数行（`0x%x(%u)`，`FUN_000e7b10`）。

---

## 3. 官方 CLI 路径文档（项目知识）

### 3.1 菜单树

```
/interface/ethernet/pon                (Directory; 11 actions, no add/remove)
  disable / edit / enable / export / find / get / monitor / print /
  recursive-print / reset / set
/interface/ethernet/pon/monitor        (Command; interactive or once)
```

- 对象生命周期：由 net 依据 port-info（SFP/PON 能力）动态创建；无 add/remove；`enable/disable` 控制 PonTrex 状态（set 字段 `0xfe000a`）。
- 对象显示名：CLI 行 NAME = 接口名（QEMU 实测 `sfp1`；板上 eth5 的 DT `ros-name=pon1`，预期 `pon1`）；内部 PonTrex 名为 `PON@<iface> `。

### 3.2 属性面（官方 schema，7.26beta7）

- 配置（可 set）：`ploam-password`, `loid`, `loid-password`, `vendor-id`, `serial-number`, `equipment-id`, `registration-id`, `sw-version`, `hw-version`, `omcc-version`（+ 通用 `name`）。
- 状态（monitor / WinBox PON tab）：`status`（12 状态机：disabled / waiting-for-link-up / starting-onu / restarting-onu / sync-with-olt / configuring-onu / pairing-with-olt / online / driver-load-failed / lost-sync-with-olt / onu-omci-dead / onu-unreachable）、`olt-max-mtu`（OLT 上报）、monitor 屏另显示 `onu-state`。
- 表格列：`NAME, VENDOR-ID, SERIAL-NUMBER, REGISTRATION-ID, SW-VERSION, HW-VERSION, OMCC-VERSION`（QEMU 实测输出）。
- `get <numbers> value-name=<field>`：本镜像官方基线对 `/interface ethernet get 0 value-name=name` 与 `/interface ethernet pon get 0 value-name=name` 均**不打印**（官方行为，见 §5.2）；验收以 `print detail/value-list/terse` 与 `monitor` 为准。
- 校验样例：`set 0 vendor-id=TOOLONG` → `value of vendor-id should not be longer than 4`（官方 parser 提示）。

### 3.3 WinBox / WebFig

- 官方 `roteros.jg.gz` 自带 PON tab（门控字段 `b1388`=5000；字段 s1389/u138a/s13ec–s13f5）。WinBox 4 的 Ethernet 对话框不调用 iface getall（2026-11-24 研究），官方 tab 的显示依赖客户端路径；本波保留 Boot #60/61 已验证的自有 `Interfaces → PON` 页（legacy 字段 id，provider 0x6c），官方资产不替换、不修改。

---

## 4. 实现

### 4.1 自有 nova provider（program 0x6c）更新

源码 `$S/pon_campaign/w10c_impl/src/provider_w10c.c` sha256 `a3d07b6eb62f37afab6b95220bee9e8239fb3a951fea6b61b3a616c44f442983`（在 W10-B `provider_w10a.c` 基础上最小修改）：

1. 官方字段合同副本：getall 顶层与 nested 0x0a 同时插入 `0x1388`(bool 1)、`0x1389`(status，官方词汇映射：内核 `wait-optical-signal/无同步`→`waiting-for-link-up`，`service_ready=yes`→`online`)、`0x138a`(u32 0，无 OLT 诚实不报)、`0x13ec..0x13f4`（配置字符串）、`0x13f5`（OMCC u32，`omcc_code()` 解析）。
2. 官方 set 映射：新增 `official_map[]` 与 `flat_find_u32()`；`0x13ec..0x13f4` 走与 legacy id 相同校验；`0x13f5` 接受 u32。
3. 启动顺序修复（Boot #61 fold-in）：`pon_objects_present()`（debugfs line / sysfs xpon / QEMU mock `/ram/pon-mock/line`）；`pon_acquire()` 在对象出现后执行一次状态获取并记录 `PON objects present after Ns (why); state acquire`；`pon_refresh()` 在每次命令入口与 5 s `SIGALRM` 定时器调用；`g_elapsed` 由定时器累加。启动时对象缺失仅记录 `PON objects absent at start; acquire deferred`，不再做空的一次性 self-test。
4. 保留 D2 修复 `snprintf(phy, sizeof(phy), "%s", sig)`；保留 WinBox legacy 字段与 AMap publish。
5. 二进制：`pon-provider-w10c` sha256 `3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e`（ARM32 EABI5 EXEC，NEEDED libumsg/libuc++/libc，INTERP `/lib/libc.so`；构建配方沿用 7.23.8/w10a：`arm-linux-gnueabihf-gcc -marm -march=armv7-a -mfloat-abi=soft -O2 -no-pie -nostdlib -Wl,--dynamic-linker=/lib/libc.so -L<7.26 rootfs>/lib -lumsg -luc++ -lc` + `start.S` sha `1ebcc3a8…`）。

### 4.2 官方 pon 包用户态合同实现（omcimain_pon）

源码 `$S/pon_campaign/w10c_impl/src/omcimain_pon.c` sha256 `67f62c906be1ef027e65194848d010409b2ecc3ac8cd74dfe2c5292ff9339759`；二进制 `omcimain-pon` sha256 `e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815`（ARM32 EABI5 静态）。

- Proc 服务器：TCP 127.0.0.1:3097，`> ` 提示，逐行命令；日志 `/ram/omcimain.log`（每命令），`/dev/kmsg` 限流（前 30 条/每 200 条，修复 W10-A stub 每 450 ms 刷串口的缺陷）。
- `misc check_ready`：`is_omci_ready=1` 当且仅当 `/sys/class/net/eth5/xpon` 存在且 `/var/run/airoha-pond.line0.sock` 在 `/proc/net/unix` 中出现；QEMU/调试可用 `/ram/pon-mock/omci_ready` 强制、`/ram/pon-mock/absent` 强制 0。诚实 no-OLT：默认 0。
- `mib attr set/get`：解析并保存 vendor/serial/sw/hw/equipment/loid/loid_password/OMCC；get 按官方解析期望返回（`vendor+serial`、hex、`0x..`）；`bridge_apply()` 写 `/sys/class/net/eth5/xpon/serial_number`（板上）或 `/ram/pon-mock/serial_number`（QEMU），并镜像 `/ram/omci-bridge.conf`（`active_serial=<vendorhex><serial>`）。
- `info omcimsg_count` → `omcimsg_count=0`（无 OLT）；`mib me ...` → `ok`（无 `Max_frame_size` 行）；其它 → `ok`。

### 4.3 initrd / Boot #62 组成

在 Boot #61 initrd `884100a9…`（104,616,940 B，1331 成员）上最小外科改动：

- **删除** `ros/nova/lib/console/1342177280.mem`（自制 w10sub 注入记录；官方 CLI 已由官方记录/net 提供，按用户裁定移除）。
- **替换** `ros/nova/bin/pon-provider` → `3e4d075f…`。
- **替换** `ros/bndl/pon/nova/bin/omcimain` → `e53e2624…`。
- 保留：`/init`=`a1ec8a3a…`（D1）、`trace.so`=`7a384562…`、WinBox JG（`roteros-49b6827495d96165.jg.gz`=`fd362f85…`、`roteros.info`=`c2106323…`）、`pon-launch`=`bae20198…`、主 DB=`77810ccc…`、官方 loader/mproxy/libumsg、板级 `portinfo.ko`（eth5 变体，未动）。
- 生产 initrd：`initrd-boot62.cpio` sha256 `2fa8a2768bf56c17df04022b0aa4746de22359c6a80ca96137b1326c53ddbef5`（104,540,316 B，1330 成员；替换 2、删除 1，其余成员 raw 逐字节不变）。
- 生产 initrd 成员核验（cpio 提取）：主 DB `77810ccc…`、loader `50089c18…`、mproxy `e4cf19cd…`、libumsg `e8182610…`、`/init` `a1ec8a3a…`、板级 `portinfo.ko` `ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f`（eth5 变体，未动）、provider `3e4d075f…`、omcimain `e53e2624…`；`1342177280.mem` 计数 **0**。
- QEMU 验证用 initrd（额外替换通用 portinfo `6281e27c…`，hook 所有 eth*，仅为在 virtio 上触发官方 PON 对象）：`/tmp/w10c/initrd-c4.cpio` sha256 `16adcc3c5143fee77ac5d236b95c9597a9d8e9a0e9990df55e35b7f934a1ae48`。

---

## 5. QEMU 验证（自有实例）

实例：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`；kernel #149 `5402b2ba…`；virt DTB `7c1859f6…`；initrd c4 `16adcc3c…`；bootargs 与 Boot #61 生产行一致（dbgsh=2222、insmod/insmodlate/insmodpon、insmodpondelay=45）；hostfwd 18984/18992/18983/18980；socket `/tmp/w10c/c5-*`（AX3 常驻 QEMU 未触碰）。

### 5.1 启动健康

| 项 | 结果 |
|---|---|
| 内核 | `Linux 6.18.60 #149 SMP`（PASS） |
| D1 | 串口 `compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`；`/init`=`a1ec8a3a…`（PASS） |
| D2 | 源码/二进制保留 `snprintf(phy,sizeof(phy),"%s",sig)`；W10-B 0x223=yes 证据沿用（PASS） |
| 官方哈希 | 主 DB `77810ccc…`、loader `50089c18…`、mproxy `e4cf19cd…`、libumsg `e8182610…`（PASS） |
| 自制注入 | `1342177280.mem` 不在 `/ros/nova/lib/console`（PASS） |
| 崩溃 | 串口 `Console has crashed`=0；dmesg Oops/BUG/Call trace/segfault=0（唯一 grep 命中是 cmdline 的 `panic=0`） |
| provider | pid 常驻；日志 `PON objects absent at start; acquire deferred` → 对象出现后 `PON objects present after 85s (timer); state acquire`（PASS，顺序缺陷闭环） |
| 模块 | QEMU 37（环境额外载入；板上 26 由 runbook 复核） |

### 5.2 官方 CLI（抓取自串口交互 console `admin/1`）

- `/interface ethernet pon print`（PASS）：
  `Columns: NAME, VENDOR-ID, SERIAL-NUMBER, REGISTRATION-ID, SW-VERSION, HW-VERSION, OMCC-VERSION`
  `0 sfp1 QCOM 0012347B 0012347B v7.99 v1.1 v1.1-ext`
- `/interface ethernet pon print detail`（PASS）：`0 name="sfp1" loid="..." vendor-id="..." serial-number="..." equipment-id="" registration-id="..." sw-version="v7.99" hw-version="v1.1" omcc-version=v1.1-ext`
- `/interface ethernet pon print value-list` / `print terse` / `count-only=1`（PASS）。
- `/interface ethernet pon set 0 loid=labloid loid-password=labpass12 vendor-id=MKTK serial-number=12345678 registration-id=labreg01` → 无错误；随后 `print detail/value-list` 读回 `loid="labloid" vendor-id="MKTK" serial-number="12345678" registration-id="labreg01"`（PASS）；set 触发官方 net 重配置（`trex: WRITE gpon/mac len=13 <replug`，官方 trex compat 模块日志）。
- `set 0 vendor-id=TOOLONG` → `value of vendor-id should not be longer than 4`（官方校验 PASS，未落盘）。
- `monitor 0 once`（PASS）：`name: sfp1 / status: restarting-onu / onu-state: UNKNOWN`（官方 12 状态词汇；诚实 no-OLT，非 online）。
- `get 0 value-name=...`：官方基线对 `/interface ethernet get 0 value-name=name` 同样为空——**官方行为**，非本实现缺陷；验收以 print detail/value-list/terse/monitor 为准。
- 无 `Console has crashed`，0 回归；官方 `/interface ethernet print detail` 同时显示 PON 字段（0x1388/0x13ec-0x13f5）。

### 5.3 官方 pon 包合同（omcimain）

- 冷启动：net 每 ~450 ms 连接 3097 发 `misc check_ready`；`is_omci_ready=0`（无 eth5/pond）→ net 保持诚实非 online 状态（QEMU 显示 `restarting-onu`）。
- 强制 `/ram/pon-mock/omci_ready=1` 后：net 下发完整配置向量（实测）：
  `mib attr set 7 0 1 v7.99`、`7 1 1 v0.00`、`256 0 1 0x4d4b544b`、`256 0 2 v1.1`、`256 0 3 MKTK,0x12345678`、`257 0 1 NULLSTR`、`257 0 2 177`、`256 0 10 labloid`、`256 0 11 labpass12`、`11 0 5 0`、`146 0 5 0,0,0`，并读回 `mib attr get 7 0 1/256 0 2/256 0 3/257 0 2/2 0 1`。
- 桥接结果（`/ram/omci-bridge.conf`）：`vendor_id=MKTK serial_number=12345678 sw_version=v0.00 hw_version=v1.1 equipment_id=NULLSTR loid=labloid loid_password=labpass12 omcc_version=0xb1 active_serial=4d4b544b12345678`；QEMU mock `/ram/pon-mock/serial_number=4d4b544b12345678`（PASS；板上写 `/sys/class/net/eth5/xpon/serial_number`）。

### 5.4 SW-13 / TAB-15 / S1

- SW-13：48 探针（40 switch 子菜单 + `definitelynotamenu` + S1 七菜单）全部执行；与 W10-B 基线 `sw13_b61.json` 决胜 token（`bad command name`/`syntax error`/`no such item`/`contact MikroTik support`/崩溃）**0 差异**；`Console has crashed`=0；S1 七菜单 = 6 空表 + `reset-counters → no such item`（与基线同形）。
- TAB-15：15/15 前缀全部返回补全；`/interface ethernet pon` 补全 = `disable edit enable export find monitor print reset set`（官方 11 动作的可见补全集；**无 `w10sub`**，自制注入已移除）；`/interface ethernet ` 补全含 `pon`；switch/interface/ip/system/tool/bridge 等树与基线同形（`c5_tab15.json`）。

---

## 6. Boot #62 FIT 与 runbook（中文）

### 6.1 镜像

| 项 | 值 |
|---|---|
| 描述 | `xg-md-boot62-w10c-officialcli` |
| FIT | `xg-md-boot62-w10c.itb` sha256 `791c2ed5134af0b1eae3c010424b41d63eafffe89d9966d37fb263d1f42eea17` / 121,654,431 B |
| kernel | #149 `5402b2ba…`（17,088,104 B；FIT 成员提取核验） |
| DTB | `cd34284b…`（24,213 B；leds-fix-nvmem，未改） |
| initrd | `2fa8a276…`（104,540,316 B；= Boot #61 initrd − `1342177280.mem` + provider `3e4d075f…` + omcimain `e53e2624…`） |
| 布局 | fit_end `0x8e404c9f`（距 FDT `0x8fc00000` 余 25,146,209 B）；ramdisk_end `0x963b289c`（距 0xA0000000 余 163,895,140 B）；`fit_layout_boot62.json` `a92c4f83…` |

### 6.2 启动（R-06；RAM-only）

1) 单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only。
2) U-Boot 瞬态 bootargs：沿用 Boot #61 已证 959 B 行（`ae88032f…`/行 `d6a2c608…`：生产 22 模块 + `ros.bg=…,/usr/sbin/pon-launch` + `ros.insmodpon=…` + `ros.insmodpondelay=45`），**不 saveenv、不写 flash**。
3) `tftpboot 0x87000000 xg-md-boot62-w10c.itb` → 断言 `Bytes transferred = 121654431` → `bootm 0x87000000`。
4) 串口核对：`#149` banner；`compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`；`PON resources bound to eth5`；zai ~57 s 后 provider 日志 `PON objects present after ~Ns (timer); state acquire`；0 Oops/BUG。
5) CLI（**PENDING-CREDENTIALS**）：`/interface ethernet print detail`（pon1 行 + PON 字段）；`/interface ethernet pon print`（官方 7 列 + `0 pon1 …`）；`print detail/value-list/terse`；`set 0 loid=… vendor-id=MKTK serial-number=… registration-id=…` 后读回；非法值拒绝；`monitor 0 once`（官方 status/onu-state；无 OLT 时非 online）。
6) 合同/桥接：`/ram/omcimain.log`（check_ready/mib attr）、`/ram/omci-bridge.conf`（配置项）；无 OLT 时 `is_omci_ready=0`（诚实）。
7) WinBox：Interfaces → PON（Line/OMCI/OAM/Status 四 tab；USER-VISIBLE 待用户实点）；官方 `/interface ethernet print detail` 中 PON 字段与 WinBox 同源。
8) SW-13（48 探针 0 差异）/ TAB-15 / S1 七菜单复跑。
9) `write-sect-since-reboot=0`/`write-sect-total=0`：**PENDING-CREDENTIALS**；RAM-only 成立。
10) 回滚：断电 ≥32 s → TFTP 启动 Boot #61 FIT `2af4b821…`（或其基线）。**板卡保持 RUNNING。**

---

## 7. 豁免记录

新增 `$S/pon_campaign/w10c_exemptions_20261208.yaml` sha256 `89d04c96df62f44f74321c2943f617075b1a2ee7f500f581e5d650172a556f57`（YAML 解析通过）：

- `PON-R7-SUPERSEDE-20261208`（status APPROVED）：逐字引用用户 2026-12-08 裁定（“CLI path must match the OFFICIAL 7.26 PON CLI … implement OUR provider to the OFFICIAL provider contract (REA-derived), bridging to our kernel PON state (genl xpon + sysfs + pond)”）；取代 PON-R7-SUPERSEDE-20261207 与 W10-A/B 的自制注入路线；影响面=官方记录/net 提供者为唯一权威、自有 provider 仅做官方合同与 WinBox；回滚=移除 omcimain 桥/provider/trace.so/JG。

---

## 8. 待证

1. **板级官方 CLI 行**：QEMU 以通用 portinfo 触发官方 net 的 PON 对象（sfp1）；板上 portinfo eth5 变体 + hasPackage 应创建 `pon1` 对象并渲染官方行——需 Boot #62 以 RouterOS CLI 凭据复核（PENDING-CREDENTIALS）。预期行首 NAME=`pon1`（DT ros-name），内部 PonTrex `PON@pon1 `。
2. **板级状态词汇**：无 OLT 且 eth5 carrier down 时，net 应保持 `waiting-for-link-up`；若 carrier up 但无 OLT，可能显示 `restarting-onu/configuring-onu`（QEMU 观测为 `restarting-onu`）。需板上确认非 online。
3. **is_omci_ready 真值**：板上依赖 `/sys/class/net/eth5/xpon` 与 `/var/run/airoha-pond.line0.sock` 同时成立；Boot #62 需在 launcher 启动 pond 后检查 `/ram/omcimain.log`。
4. **官方 WinBox PON tab**：官方 `.jg` 的 tab 门控字段 5000 是否被 WinBox 4 对话框消费未证（2026-11-24 研究）；自有 WinBox 页保持已验证路径。
5. **官方 pon 包本体缺失**：官方 `/bndl/pon` 不存在（§1）；如后续获得官方包，需以其 console 数据/自动程序做差异复核（当前以官方主 DB + REA 合同为准）。
6. **Boot #62 板级时间**：provider 对象出现时间取决于 `ros.insmodpondelay=45`（Boot #61 为 ~57 s）；延迟获取已按 5 s 定时器验证（mock 85 s），板上日志应记录实际 Ns。
7. **`get` 空输出**：官方基线同样为空（§3.2/§5.2），不列缺陷；如用户要求 get 可用，需另立 REA 任务。

---

## 9. 证据哈希索引

| 对象 | sha256 |
|---|---|
| `official_pon_cli_20261207.md`（本文件） | 自哈希见 `$S/pon_campaign/w10c_impl/SHA256SUMS`（文件自身无法内嵌） |
| `w10c_exemptions_20261208.yaml` | `89d04c96df62f44f74321c2943f617075b1a2ee7f500f581e5d650172a556f57` |
| `provider_w10c.c` / `omcimain_pon.c` / `start.S` | `a3d07b6e…` / `67f62c90…` / `1ebcc3a8…` |
| `pon-provider-w10c` / `omcimain-pon` | `3e4d075f…` / `e53e2624…` |
| 生产 initrd / FIT | `2fa8a276…` / `791c2ed5…` |
| QEMU 测试 initrd（通用 portinfo） | `16adcc3c…`（`portinfo.ko` 通用 `6281e27c…`） |
| 官方主 DB / net / parser / loader / mproxy / libumsg | `77810ccc…` / `fc7ab1e5…` / `7d5843e0…` / `50089c18…` / `e4cf19cd…` / `e8182610…` |
| W10-B 报告 / 菜单机制 / PON CLI 研究 | `c30fce75…` / `00d46172…` / `912dec6b…` |
| QEMU 证据 | `c5_cli.json`/`c5_sw13.json`/`c5_tab15.json`/`c5_drive.txt`/`c5-console.log`（`$S/pon_campaign/w10c_impl/evidence/`） |

（完）
