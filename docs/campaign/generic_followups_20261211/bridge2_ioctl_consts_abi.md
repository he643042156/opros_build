# official bridge2 未解析 ioctl 常量 ABI 裁定（XG040G-BRIDGE2-IOCTL-CONSTS）

- 文档 ID：`XG040G-BRIDGE2-IOCTL-ABI-20261211`
- 日期：2026-12-11（CST）
- 角色：REA 子代理（只读；未上板、未改代码、未提交）
- 规则：R-01/R-07/R-10/S-13
- 判定：**CONTRACT-COVERED**（无新缺口）

## 0. 一句话结论

审计把 bridge2 的 ioctl 面记成“2 个站点、0 个数值常量、运行期分派未穷尽”。本次用 S-13 种子化 REA：以 `FUN_0004a780`（真实 ioctl 包装器）为种子取 incoming 引用，再反编译全部调用者，**5 个请求站点全部解析为立即数**：`0x89a0/0x89a1/0x89a2/0x89a3`（标准 bridge 设备/端口 ioctl）与 `0x89f0`（`SIOCDEVPRIVATE`，载荷首字 0x0e/0x67 两个厂商子命令）。我们没有发现未覆盖的内核契约；上述常量在我们已恢复的 bridge2 内核模块中均有实现（文件:行见 §4）。

## 1. 证据对象与身份

| 对象 | 路径 | SHA-256 |
|---|---|---|
| 官方 bridge2（ARM32） | `work/rootfs/nova/bin/bridge2` | `38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0` |

REA（本波新跑，服务器 REA 6.10.1 / Ghidra 12.2）：

| 操作 | 地址 | Evidence ID |
|---|---|---|
| procedure-references incoming `0x4a780` | — | `ev_ab04408da93d65ba9b6c75e673223633b335fe8e7e84d42c2ce6dbf4df22d5e1` |
| decompile `FUN_0002b3c4` | `0x2b3c4` | `ev_14944f466ca1f41e9c4db661f536d95097a9870144dd85e773de0593dfab261f` |
| decompile `FUN_0002b860` | `0x2b860` | `ev_d4fdd596d6cf23210ec61f4bca1e08e881638ebbf08591422b7ba93eff521d9e` |
| decompile `FUN_0002bdb4` | `0x2bdb4` | `ev_f4dfe42469918deed8e0117d62bf12e673a964748c0c9fcd3294cf9225eebdec` |
| decompile `FUN_0004a7a0` | `0x4a7a0` | `ev_376977d4a98172fa15c75bb79f759f7d4fd109a66f013f43a8ef74e9311cfc46` |

## 2. 真实 ioctl 路径

审计看到的两个“ioctl 站点”：

- `FUN_0004a780@0x4a780`（body 含 `0x1686c–0x16877` 与 `0x4a780–0x4a79f` 两段）：真正的包装器
  ```
  fd = nv::kernelSocket();          // AF_INET/SOCK_DGRAM 内核 ioctl 控制 socket
  ioctl(fd, param_2 /*request*/, param_1 /*arg*/);
  ```
- `0x5c190`：`<EXTERNAL>::ioctl` 的 PLT thunk（Ghidra 对 bad-instruction 的终点建模），不是独立请求站点。

因此 request 常量在 **FUN_0004a780 的调用者** 中，而审计的脚本级抽取没有跟随该包装器。

## 3. incoming 引用与常量解析（派发穷尽性）

REA `procedure-references --direction incoming 0x4a780` 返回 **6 条**：

| 源地址 | 源函数 | 类型 | indirect | data | 说明 |
|---|---|---|---|---|---|
| `0x2b40c` | `FUN_0002b3c4` | UNCONDITIONAL_CALL | false | false | `0x89a1` |
| `0x2b8bc` | `FUN_0002b860` | UNCONDITIONAL_CALL | false | false | `0x89a3` |
| `0x2bb68` | `FUN_0002b860` | UNCONDITIONAL_CALL | false | false | `0x89a2` |
| `0x2bdec` | `FUN_0002bdb4` | UNCONDITIONAL_CALL | false | false | `0x89a0` |
| `0x4a79c` | `FUN_0004a780` | UNCONDITIONAL_JUMP | false | false | 自身第二 body 段内的跳转 |
| `0x4a7dc` | `FUN_0004a7a0` | UNCONDITIONAL_CALL | false | false | `0x89f0` 包装 |

- 6 条全部是直接 call/jump，`indirect=false`、`data=false`、`computed=false`；没有函数指针槽引用该包装器。
- 用户请求面 = 4 个直接调用 + 1 个 `0x89f0` 包装；加上包装器自身入口，全部覆盖。
- S-13 边界：Ghidra ReferenceManager 对“未解析目标的 computed flow”不产生记录；但不存在指向 `0x4a780` 的数据引用，且两个 ioctl 入口函数（`FUN_0004a780`、`0x5c190` thunk）都已计入，因此本二进制内派发已穷尽。

### 3.1 请求常量表

| 站点 | 常量 | 符号 | 内核语义 |
|---|---|---|---|
| `FUN_0002bdb4` | `0x89a0` | `SIOCBRADDBR` | 创建 bridge 设备 |
| `FUN_0002b3c4` | `0x89a1` | `SIOCBRDELBR` | 删除 bridge 设备 |
| `FUN_0002b860`（param_3!=0） | `0x89a2` | `SIOCBRADDIF` | 把接口加入 bridge |
| `FUN_0002b860`（param_3==0） | `0x89a3` | `SIOCBRDELIF` | 把接口移出 bridge |
| `FUN_0004a7a0`（经 `0x4a7dc`） | `0x89f0` | `SIOCDEVPRIVATE` | 对 ifr_name 指定的 bridge netdev 调 `ndo_siocdevprivate` |

### 3.2 `0x89f0` 载荷

`FUN_0004a780(arg, request)` 的 arg 是 32 位 `struct ifreq` 形态：前 16 B `ifr_name`，随后 4 B `ifr_data` 指针。`FUN_0004a7a0(name, cmd, a1, a2, a3)` 把 `args[4] = {cmd, a1, a2, a3}` 放在栈上，`ifr_data` 指向它。调用者：

| 调用者 | args[0] | args[1] | args[2] | args[3] | 语义 |
|---|---:|---|---|---|---|
| `FUN_0002bdb4` | `0x0e` (14) | `flags` | `ifindex` | 0 | `BRCTL_SET_BRIDGE_STP_STATE`（RouterOS 重载，见 §4.3） |
| `FUN_0002b860` | `0x67` (103) | `ifindex` | `horizon` | （未用） | `ABRCTL_SET_PORTHORIZON` |

`0x0e=14=BRCTL_SET_BRIDGE_STP_STATE`、`0x67=103=ABRCTL_SET_PORTHORIZON`；前者是 mainline 编号，后者是 RouterOS `ctl.h` 的 ABRCTL 编号（100 起）。

## 4. 内核契约覆盖

### 4.0 官方 bridge2.ko（内核模块）确认

官方 `work/rootfs/lib/modules/5.6.3/net/bridge/bridge2.ko`（sha256 `e492c37e…`，未 strip）经 REA：

| 函数 | 地址 | Evidence ID | 发现的命令 |
|---|---|---|---|
| `br_ioctl_deviceless_stub` | `0x10e780` | `ev_c865f9ddc2179dc8a95ac9a3fb5649b6ca3b2ae2cd54264d3b2ec28aa7e013a0` | `cmd-0x89a0 ∈ {0,1}` → 只接受 `SIOCBRADDBR(0x89a0)`/`SIOCBRDELBR(0x89a1)`；另处理 0x8940–0x8942 |
| `br_dev_ioctl` | `0x10eb40` | `ev_882d0831c0550dc7516b1f49819991bbf0df2ed922e11cf8c223ce1d7524e835` | `0x89a2/SIOCBRADDIF`→`br_add_if`、`0x89a3/SIOCBRDELIF`→`br_del_if`、`0x89f0`→`FUN_0010cf68` |
| 私有 dispatcher `FUN_0010cf68` | `0x10cf68` | `ev_f03af4d8a289da450a8e96c3d2be1f9c59f24c28dd2a14a03d900634a47ea0f6` | `switch(args[0])`：`case 0xe` 为 STP 重载（`br_stp_set_enabled(…, args[1]&3)`、多播/VLAN filtering/proto 位）；`case 0x67` 存在 |
| 0x67 子处理器链 | `0x10e008`→`0x10ed08` | `ev_73c0f96d09a037ff70a24d789409850583bf8b1c8a90cc2d73332b033eb0d7b4` / `ev_84b0502ec7552dd33561e7c8513cecc7cf6dbbce2f928afe83b9764dbcf6a064` | 0x67 进入端口设置公共路径（Ghidra 对该小函数输出为原子/内联形态，语义以厂商 GPL `ctl.h:53` 编号与 route 调用参数为准） |

厂商 GPL 源码 `gpl/bridge2/ctl.h:53` 明确 `#define ABRCTL_SET_PORTHORIZON 103 // port in arg0, horizon in arg1`，`gpl/bridge2/br_ioctl.c:286` 为对应实现；与我方 recovered 源一致。

### 4.1 我方 recovered bridge2

官方用户态这些请求对应的内核实现，在我方 `work/fwdfast_kmod/bridge2`（GPL vendor 源移植）中均有：

### 4.2 标准 bridge ioctl

| 请求 | 我方实现 |
|---|---|
| `SIOCBRADDBR` / `SIOCBRDELBR` | `br_ioctl.c:830/831`（`br_ioctl_stub`）→ `br_add_bridge`/`br_del_bridge` |
| `SIOCBRADDIF` / `SIOCBRDELIF` | `br_ioctl.c:807/852/867`（`br_ioctl_stub`）→ `add_del_if` |
| 注册 | `br.c:465` `brioctl_set(br_ioctl_stub);` |

### 4.3 `SIOCDEVPRIVATE`（0x89f0）

| 组件 | 我方实现 |
|---|---|
| netdev 入口 | `br_device.c:520` `.ndo_siocdevprivate = br_dev_siocdevprivate` |
| 参数解析 | `br_ioctl.c:155` `br_dev_siocdevprivate()`（从 ifr_data 读 4 个 `unsigned long`） |
| `BRCTL_SET_BRIDGE_STP_STATE` 重载 | `br_ioctl.c:290`：bits1:0 STP 模式；bit2 `allow_fast_forward`；bit3 IGMP snooping；bit4 VLAN filtering（此时 args[2]=VLAN proto）；bit5 DHCP snooping；bit6 option-82 |
| `ABRCTL_SET_PORTHORIZON`（103） | `br_ioctl.c:412`：按 `args[1]` ifindex 找端口，`p->horizon = args[2]`，并 `br_update_fast_forward` |
| 编号定义 | `ctl.h:74-92`（ABRCTL 100..118；`ABRCTL_SET_PORTHORIZON 103` 在 `ctl.h:77`） |

与 route 侧 `FUN_0002bdb4` 的 flags 打包（bVar1..bVar6 位移）逐位对应；即官方 bridge2 用户态对 STP 命令的“重载位图”语义已在我方 bridge2 中实现。

## 5. 判定

- **CONTRACT-COVERED**：5 个请求站点全部解析；0x89a0–0x89a3 由标准 br_ioctl_stub 覆盖；0x89f0 的两个子命令（0x0e/0x67）由 `br_dev_siocdevprivate` 的 STP 重载与 ABRCTL_SET_PORTHORIZON 分支覆盖。
- **无新缺口**；审计中“2 个 ioctl 常量=0/未解析”是方法边界（未跟随 `FUN_0004a780` 包装器），不是内核契约缺失。官方 `bridge2.ko` 入口级 REA 与我方 GPL 源实现一致。
- 残余（诚实）：本波已对官方 `bridge2.ko` 的 4 个入口/派发函数做 REA 比对（`br_ioctl_deviceless_stub`、`br_dev_ioctl`、`FUN_0010cf68`、0x67 子链），确认命令面与 STP 重载位语义；未做**全模块逐函数二进制差分**（350 KB、约 2 千函数），该深度差分不在本项 0.25 人日预算内，属可选加强项。
- S-13 方法边界：见 §3；另 Ghidra 12.2 的 `ghidra-9996`/`ghidra-10154` 缺陷在 REA Evidence limitations 中记录，但本次涉及的函数是直接调用/立即数，不依赖 jump-table 恢复。
