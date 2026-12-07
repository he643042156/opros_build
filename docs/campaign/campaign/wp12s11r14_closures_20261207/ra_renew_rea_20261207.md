# RA-renew PARTIAL 闭环 — `/certificate/scep-server/ra/renew` REA 根因报告

- 日期：2026-12-07
- 任务：闭合台账行 `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW`（当前 `PARTIAL`）的根因，
  按 S-10 规则“未知行为先 REA 确认，不得靠猜”。
- 约束（本波全程遵守）：只读研究；未上板、未上电/继电器/串口/TFTP/锁；未启用 QEMU；
  未修改官方 rootfs/二进制；未写台账；未做 git 操作；无凭据落盘；未派子 agent。
- 方法：服务器侧 REA（Ghidra 12.2，profile digest `67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5`）。
  所有二进制结论附 REA 函数地址 + 语料路径；`objdump/readelf` 未用作主证据。

---

## 1. 结论速览

**根因：`ra/renew` 的“参数索引空间”与“执行查找空间”分属两个不同的 store，id 永不匹配。**

完整因果链（每一跳均有 REA 证据，见 §3–§5）：

1. `renew` 命令记录（VA `0x4008b830`）的子参数 `numbers` 记录（VA `0x4003624c`）的
   `+0x10` 指向 **`ra` 菜单记录 VA `0x40021bf8`**；菜单 `+0x70` 的 handler 标记
   `0xffff0b13` 把条目来源指定为 **cerm handler `0x0b` = `/nova/store/cert/scep_ra`**。
2. parser 用该 handler 的“取全部条目”（cmdGetAll）构建本地条目表；条目 id
   （消息字段 `0xfe0001`）= AMap 条目对象 id，由 **scep_ra store 的分配器
   `[0x10000000, 0x20000000]`** 分配。`numbers=0` 在该表中解析成功，得到该 RA 条目的
   scep_ra id（处于 `0x1000000x` 区间）。
3. parser 把该 id 作为字段 `0xfe0001` 连同命令记录 `+0x28` 的 handler 标记
   `0xffff0713`（→ cerm program `0x13`、handler `0x07`）发送给 cerm；命令类型
   `+0x2c=1` 以字段 `0xff0007` 发出。
4. cerm handler `0x07`（对象 `DAT_000df1c4`，vtable `0xb13c4`）的 `+0x60`
   = `FUN_0002bf3c`（renew 执行器）。它按 `0xfe0001` 的 id 在 **`DAT_000df10c`**
   （主 “cerm” 证书 store，分配器 `[1, 0xfffffff6]`、独立 AMap 树）中查找；
   该树里没有、也不可能按构造存在 scep_ra 条目 → 返回错误字段 **`0xfe0004`**。
5. parser 的 `FUN_00082020` 在命令回复为错误时调用 `FUN_000238b0`；后者把错误码低 16 位
   `4` 与错误串表（基址 `0xc97d8`）第 4 项 `"no such item"` 格式化为
   `"%s (%d)"` → 控制台显示 **`no such item (4)`**。

因此：

- `numbers=99` 的 `no such item`（无 `(4)`）是 **parser 本地**在发送命令前失败（索引越界后
  名称回退也失败），不携带远程错误码；`numbers=0` 的 `(4)` 是 **cerm 远程错误 0xfe0004**。
- `(4)` **不是** 之前 REA 判定的“`FUN_00023874` 硬编码 message kind 4”，而是错误字段 id
  `0xfe0004` 的低 16 位；旧结论在本报告 §5 更正（`numbers=99` 负向对照即判据）。
- 同一 handler `0x07` 的 `scep-renew` 命令（其 `numbers` 目标为 `/certificate` 菜单 →
  主证书 store）在 Boot #42 **成功**；`requests grant`（命令标记与 numbers 目标同为
  handler `0x05`）在 Boot #42 **成功**。二者与 `ra renew` 的唯一结构差异就是
  “numbers 目标 store 是否等于执行器查找的 store”。
- 官方同型判定：**会同样失败**，且不依赖是否有 live SCEP client/CA 事务。Boot #42 已在
  “RA 状态 idle、CA 指纹齐备、本地 SCEP CA 流程完整”的条件下复现同一 `(4)`。
- **裁定：不是 (a)/(b)/(c) 中任一项；这是官方 7.26beta7 的用户态接线缺陷（vendor defect），
  我方行为 = 官方同型（official parity）。** 按处置文档 §3.6 既定的
  “若官方同型复现则按 official-parity 升 PASS(R)” 规则，建议正式登记
  `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` = **PASS(R)**（§8 给出登记文本）。
  `(a)` 被“无 CLI/SCEP 前置可改变 id 空间”否定；`(b)` 被 Boot #42 的完整 live CA 流程否定；
  `(c)` 被“官方二进制/数据同源且代码确定性”否定。

---

## 2. 证据基线（官方文件哈希与语料）

| 对象 | sha256 | 说明 |
|---|---|---|
| `work/rootfs/nova/bin/parser` | `7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd` | 官方 7.26beta7 parser |
| `work/rootfs/nova/bin/cerm` | `841e691a439316063d422c421300baebc1cd797bef0fca8521f478db14a429e4` | 官方 7.26beta7 cerm（证书/SCEP 守护进程） |
| `work/rootfs/nova/lib/console/1073741824.mem` | `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` | 官方 console `.mem`（Boot #53/#54 板级同件） |
| `work/rootfs/lib/libumsg.so` | `e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394` | `nv::Handler` 分发实现 |
| `work/rootfs/lib/libubox.so` | `f4900bf4db878885b842395332f2d0cb094125bb7bd4332045452bf62c59ef3a` | `AMap` 实现 |

语料路径约定：
- parser：`work/pseudocode_user/nova__bin__parser/functions/functions/<addr>.c`
- cerm：`work/pseudocode_user/nova__bin__cerm/functions/functions/<addr>.c`
- libumsg：`work/pseudocode_user/lib__libumsg.so/functions/<addr>.c`
- libubox：无既有语料，使用 REA CLI `decompile`（导出符号地址）直接取得；
  相关导出：`_ZN4AMap9cmdGetAllERKN2nv7messageEjj` @ `0x9b9c`、`_ZN4AMap3addEP6Objectb` @ `0x9898`、
  `_ZN4AMapC2E11string_viewjj` @ `0x91d0`、`_ZN4AMap9cmdAddObjERKN2nv7messageE` @ `0x85c8`、
  `_ZN4AMap9cmdGetObjERKN2nv7messageEj` @ `0x8148`。
- `.mem` 记录：文件即加载地址 `0x40000000` 的内存镜像（VA = 文件偏移 + `0x40000000`），
  数据读取按记录体字段，不作为“二进制分析”主证据。

---

## 3. 调用链 A：`numbers` 的索引空间（parser 解析侧）

### 3.1 `.mem` 记录链（官方数据）

| 记录 | VA | 关键字段 |
|---|---|---|
| `/certificate/scep-server/ra/renew` | `0x4008b830` | name=`renew`；class `0x40200850`（tag 34，命令类）；flags `0x200`；`+0x10`=子向量 `0x4011992c`、len 4 → 唯一子记录 `0x4003624c`；`+0x28 = 0xffff0713`（handler 7/program 0x13）；`+0x2c=1`；`+0x30=1`；`+0x34=5`；`+0x3c=0x002b0003`；`+0x54=0x1770` |
| `numbers`（renew 与 ra/disable 共享） | `0x4003624c` | name=`numbers`；class `0x40202648`（tag 90）；flags `0xa14`；`+0x10 = 0x40021bf8`（→ `ra` 菜单）；`+0x14`→`"List of item numbers"`；`+0x34 = 0x00fe0001`；`+0x7c = 0x0b` |
| `ra` 菜单 | `0x40021bf8` | name=`ra`；class `0x40200cec`（tag 45，菜单类）；`+0x20 = 0x40036134`（`item-name` 描述记录，class `0x40200f40` tag 50）；`+0x24 = 1`；**`+0x70 = 0xffff0b13`**（handler 0x0b/program 0x13） |
| `scep-renew`（对照） | `0x40073a60` | 子 `numbers` `0x4002c7d8`，其 `+0x10 = 0x4001f860`（→ `/certificate` 菜单）；命令 `+0x28 = 0xffff0713`、`+0x2c=1`、`+0x54=0x1770` |
| `requests/grant`（对照） | `0x4008bd04` | 子 `numbers` `0x40036510`，其 `+0x10 = 0x40021c80`（→ `requests` 菜单）；命令 `+0x28 = 0xffff0513`（handler 0x05） |
| `/certificate` 菜单（对照） | `0x4001f860` | `+0x70 = 0xffff0113`（handler 0x01） |

标记格式 `0xffff<handler><program>` 的判读在本文件中由三组独立匹配交叉证明：
`0xffff0413`↔cerm handler 4（scep_server store）、`0xffff0513`↔cerm handler 5
（scep_ca_transactions store）、`0xffff0b13`↔cerm handler 0x0b（scep_ra store）。
program 字节 `0x13`=cerm 由“cerm 为唯一证书/SCEP 实现二进制 + 全部 SCEP 标记均以此字节结尾”
推得（直接 program 号表映射仍列待证，低风险）。

### 3.2 parser 解析链

1. `FUN_00024d04`（`0x24d04`，tag 90 的 vtable `+0x8c`）逐值解析参数字符串；
   对每个值调用 `FUN_000287c8(&out, *(int *)(argobj + 0x10), &value, ctx)`。
   即 `FUN_000287c8` 收到的 `param_2` = **数字参记录 `+0x10` 指向的目标菜单记录**（本命令为 `ra` 菜单）。
2. `FUN_000287c8`（`0x287c8`，语料同名）：
   - 从值对象取字符串（`vtable+0x1c`）；为空 → 本地 `"no such item"`（`FUN_0001d308`）经
     `FUN_00023874` 成消息。
   - 若为十进制（`(char)param_2[9] != 0`，即菜单记录 `+0x24` 低字节非 0；`ra` 菜单为 1）：
     解析为位置索引 `uVar10`；随后
     `puVar2 = FUN_000adb20(param_2); FUN_000adb58(puVar2, param_2);` 取得**以目标菜单为 key**
     的本地条目缓存（每 fiber，`fb::Fiber::current+0x30+0x48` 或全局 `DAT_000d52a0`）。
   - 若缓存需要刷新，调用 `(**(code **)(*menu + 0x6c))(menu, &cache)`。tag 45 的
     `+0x6c` = **`FUN_00025b48`**（该函数仅由运行时填充的 vtable 引用，`decompile-all` 未收录；
     用 `REA_GHIDRA_SEED_FILE` 以 `0x25b48<TAB>function` 播种后由 REA 反编译，
     语料证据：其入口有来自 `0xc6320`（tag 45 方法表第 27 项）的 DATA 引用，
     且 `0x25b48` 指令 `ldrb r3,[r0,#0x7]` 与 tag45 类方法吻合）。
   - 索引命中：`uVar10 < count` 且 `FUN_00020510(entry) != 0xffffffff` → 取该条目的
     `0xfe0001` u32 为 item id；否则进入远程回退（名称匹配 `FUN_0006ef14` + 菜单
     `vtable+0x58` + `0xfe0009` 名称比较），全部失败 → 本地 `"no such item"`。
3. `FUN_00025b48`（tag45 `+0x6c`，菜单条目刷新/枚举）：
   - `(**(code **)(*menu + 0x54))(menu, req)` = **`FUN_00021dc4`**（tag45 `+0x54`，
     REA 读出表项 `0xc6308 = 0x21dc4`）；`FUN_00021dc4` 调 `FUN_00021d00(&arr, menu + 0x70)`
     把菜单 handler 标记拆成 u32 数组，并作为字段 `0xff0001` 放入请求（数组路由）。
   - `FUN_00021d00`：逐字节读取 `menu+0x70`，跳过 `0xff` 字节，其余按值入数组；
     `ra` 菜单 `0xffff0b13` → 数组 `[0x13, 0x0b]`（program 0x13=cerm，handler 0x0b）；
     `renew` 命令记录 `0xffff0713` → `[0x13, 0x07]`。
   - 请求经 `FUN_0005aef8`/`FUN_0005af34`/`FUN_0005a554` 客户端发送并取回回复；
     每条回复按 `0xfe0001`（u32 id）构造本地条目，追加到缓存（`FUN_000adc28`）。
4. **cerm 侧对应 store**：`FUN_000286f0`（`0x286f0`）注册
   `handler 0x0b` = `AMap("/nova/store/cert/scep_ra", len 0x18, alloc 0x10000000..0x20000000)`，
   vtable `0xb21ac`；同时 `handler 0x07` = `DAT_000df1c4`（vtable `0xb13c4`，裸 Handler，无 store）；
   `handler 0x04` = scep_server store、`handler 0x05` = scep_ca_transactions store。
   handler 7 的注册用汇编交叉核对：`0x28f94 ldr r2,[r7]`（字面量 `0xdf1c4`）、
   `0x28f9c mov r1,#0x7`、`0x28fa0 bl addHandler`。
5. **菜单标记 → handler 路由**：libumsg `nv::Handler::handle`（`0x485cc`）从
   `0xff0007` 取命令类型，类型非内建时调用 `vtable+0x60`；内建类型映射见
   `nv::Handler::handleCmd`（`0x48230`）：`0xfe0004`→`vtable+0x40`（cmdGetAll）、
   `0xfe0005`→`+0x48`（cmdAddObj）、`0xfe0006/7`→`+0x4c/+0x50/+0x54` 等。
   cerm handler 0x0b vtable `0xb21ac`：`+0x40 = AMap::cmdGetAll`、`+0x48 = AMap::cmdAddObj`、
   `+0x60 = FUN_0002d64c`。

### 3.3 索引空间判定

`renew numbers=<n>` 的 `n` **不是** `/certificate` 打印列表的位置索引，**不是** requests store，
**不是** 已签发证书子列表；它是：

> **目标菜单（`ra`，VA `0x40021bf8`）所绑定 provider store 的条目列表中的位置索引；
> 该 provider 是 cerm handler `0x0b` = `/nova/store/cert/scep_ra`。条目 id 取该 store
> 条目的 AMap id（对象 `+0xbc`，`AMap::cmdGetAll` 以 `0xfe0001` 回送），
> 由 scep_ra map 的分配器区间 `[0x10000000, 0x20000000]` 分配。**

`requests/grant` 之所以能用位置索引成功，是因为它的 `numbers` 目标菜单 `requests`
（`0x40021c80`，mark `0xffff0513`）与 `grant` 命令自身的执行 handler（`0xffff0513`）是
**同一个 handler 0x05 / 同一个 scep_ca_transactions store**；`ra renew` 则不是（见 §4）。

---

## 4. 调用链 B：命令执行时 renew 的实际查找空间（cerm 侧）

### 4.1 命令发送

- parser `FUN_00082020`（tag 34 `+0x54`；命令类 vtable 表项 `0xc5e7c = 0x82020`，REA 读表）：
  对 `renew` 记录 `+0x31 == 0`（`+0x30=1`，字节 `+0x31=0x00`）走 `+0x28` 标记路径：
  `FUN_00021d00(&arr, rec+0x28)` → `0xff0001 = [0x13,0x07]`（同 §3.2 的拆分逻辑）。
- `FUN_0009da88`（`0x9da88`）在消息中插入 `0xff0007 = *(u32*)(rec+0x2c) = 1`
  （指令级核对：`0x9da94` 取字段常量、`r2` 保持调用方 `param_3`=`rec+0x2c`），
  并以 `rec+0x54 = 0x1770`（60 s 超时）发送。
- 结论：`ra renew` 被路由到 **cerm program 0x13 / handler 0x07，类型 1**；
  `scep-renew` 同样（mark `0xffff0713`、type 1）。

### 4.2 handler 0x07 的 renew 执行器

- handler 0x07 对象 `DAT_000df1c4`，vtable `0xb13c4`（REA 读表）：
  `+0x60 = 0x2bf3c`（另 `+0x40=cmdGetAll`、`+0x48=cmdAddObj` 等通用方法）。
- `FUN_0002bf3c`（`0x2bf3c`）在 `param_4 == 1` 时：
  1. `uVar3 = get<u32>(msg, 0xfe0001, 0xffffffff)` —— 取 numbers 解析出的 id；
  2. `FUN_00025278(&it, DAT_000df10c, uVar3)` —— 在 **主 “cerm” 证书 store
     `DAT_000df10c`** 中按 id 查找（`FUN_0001c78c` 是纯 per-map 树查找：以
     `map+0xac` 为树、`map+0xbc` 为 id 字节偏移，比较 `node_key <= id`）；
  3. 未命中（迭代器 == `DAT_000df10c+0xbc` 哨兵）→ `nv::errorMsg(out, 0xfe0004, 0, 0)`；
  4. 命中后还要求条目字段 `+0xc4 == 4`（状态）、`+4 > 0x13`、`+0x9c & 0x20`
     决定“renew 还是启动新登记”（`FUN_0002681c`），否则 `0xfe0006`。
- `DAT_000df10c` 的身份：`FUN_000286f0` 中
  `AMap::AMap(pAVar10, "cerm", 4, 1, 0xfffffff6)`，vtable `0xb16fc`；
  `AMap::AMap` 的分配器参数 `[1, 0xfffffff6]`、store 名 `"cerm"`。
  `/certificate` 菜单（mark `0xffff0113`→handler 0x01）即此主证书 store 的入口；
  `FUN_00032d44`（scep_ra map `+0xec`）也在此 store 中按 id 查 `template` 证书，
  证明主 store 的条目是证书/模板对象（RA 打印中的 `template=*2` 即主 store 内部 id 2）。

### 4.3 两套 id 空间的构造性隔离

- `AMap::cmdGetAll`（libubox `0x9b9c`）：回复字段 `0xfe0001 = *(node->value + 4)`，
  即条目 id；对 scep_ra store，该 id 由 scep_ra map 的分配器 `[0x10000000,0x20000000]` 分配。
- `AMap::add`（libubox `0x9898`）：若条目 id 为 `-1`，从**该 map 的分配器**
  （map+0xe0）分配新 id，然后**只插入该 map 的树**（`this+0xa8`）。
- `AMap::cmdAddObj`（libubox `0x85c8`）：`id = (*(map)+0xd0)(map)`
  （成员调整 thunk `add r0,r0,#0xe0` → `nv::Allocator::allocate`，使用被寻址 map 的分配器）；
  对象由 `(*(map)+0xa4)(map)` 工厂创建；随后仅 `insert_unique(map+0xa8)`。
- scep_ra 的对象工厂 `FUN_0002d274`（`0x2d274`，vtable `0xb21ac +0xa4`）：
  `malloc(600)`，类 vtable `0xb28a4`，`puVar1[0x2f] = 0xffffffff`（对象 `+0xbc` = id 初值 -1），
  返回内嵌 AMap 结点 `puVar1+0x2e`（对象 `+0xb8`）。该工厂只被 scep_ra map 的
  `+0xa4` 槽引用（`0x2d274.c` 与析构 `0x2d56c.c` 之外无类引用）。
- 因此：RA 条目（如 `c53ra`）活在 scep_ra map 树中，id ∈ `[0x10000000,0x20000000)`；
  `DAT_000df10c` 的树只收主证书/模板对象，**不存在把 scep_ra 结点加入
  `DAT_000df10c` 的代码路径**（cerm 语料中引用 `DAT_000df10c` 的
  `AMap::add` 调用点仅 `0x1d20c/0x20560/0x25d68` 等证书导入/签发路径，均非 RA 类）。
- 结论：`ra renew numbers=0` 解析出的 scep_ra id 在 `FUN_0002bf3c` 的主证书树中
  **按构造不可能命中** → 必然 `0xfe0004`。

### 4.4 同源对照（为何其它命令成功）

| 命令 | numbers 目标菜单（store/handler） | 命令执行 handler | 结果 |
|---|---|---|---|
| `requests/grant` | `requests`（scep_ca_transactions / handler 0x05） | `0xffff0513` = handler 0x05 | **同 store → Pass（Boot #42）** |
| `certificate scep-renew` | `/certificate`（主证书 store / handler 0x01） | `0xffff0713` = handler 0x07（renew 执行器查主 store） | **同 store → Pass（Boot #42）** |
| `scep-server ra renew` | `ra`（scep_ra / handler 0x0b） | `0xffff0713` = handler 0x07（renew 执行器查主 store） | **跨 store → `no such item (4)`（Boot #42/#54）** |
| `scep-server ra disable`（同 numbers 记录） | `ra`（scep_ra / handler 0x0b） | disable 为 store/菜单级操作（记录 `+0x28` 非 `0xffff` 标记，走目标菜单 handler 路径） | 预期同 store（未在板级单测，待证） |

这张表是根因判定的最关键反向验证：同一个 handler 0x07 执行器在“numbers 来自主证书 store”
时成功（scep-renew），在“numbers 来自 scep_ra store”时失败（ra renew）。

---

## 5. `no such item (4)` 的呈现链（并更正旧 REA 结论）

1. cerm 的错误消息字段 id 为 `0xfe0004`（`FUN_0002bf3c` 未命中分支；
   同族还有 `0xfe0006` 等）。
2. parser `FUN_00082020` 在命令回复为错误时调用
   `FUN_000238b0(param_1, reply, ctx)`（`0x82020.c` 第 220 行；该 dispatcher 即
   tag34 `+0x54` = `0x82020`）。
3. `FUN_000238b0`（`0x238b0`）：
   `nv::isError()` 取出错误码 → 若高 16 位为 `0xfe00`，取 `param4 = code & 0xffff`；
   `if (0xd < param4) param4 = 0xe;`
   `snprintf(buf, 0x1000, "%s (%d)", table[param4], param4);`
   表基址 `0xc97d8`，REA/文件数据核实：
   - index 4 = `"no such item"`（字符串 VA `0xc1255`）
   - index 5 = `"missing values"`、6 = `"action failed"`、7 = `"item already exists"`、
     9 = `"not enough permissions"`、12 = `"system is busy"`、14 = `"error"`（default）
   故 `0xfe0004` → **`no such item (4)`**。
   `FUN_00023e04`（`0x23e04`）用同一表与同一格式，为同类错误消息的另一入口。
4. `numbers=99` 的 `no such item`（无 `(4)`）来自 `FUN_000287c8` 的本地文本
   （`FUN_0001d308(&msg,"no such item")` + `FUN_00023874`）；本地消息的 `+0x1c`
   kind=4 只是消息类别，**不会**被 `%s (%d)` 渲染为后缀。这正是区分两类失败的行为判据。

**对旧结论的更正（S-10 部分闭环）**：处置文档 §3.3 第 2 条“`(4)` 是 `FUN_00023874`
硬编码 message kind 4”不成立（若成立，`numbers=99` 也应显示 `(4)`，但实测为纯
`no such item`）。正确归属：`(4)` = 远程错误字段 `0xfe0004` 的低 16 位，由
`FUN_000238b0/0x23e04` 的错误串表渲染。旧 REA 的“失败在 parser item 解析层”也因此
只对 `numbers=99` 成立；`numbers=0` 实际已通过 parser 解析并进入 cerm 执行。

---

## 6. store/state 需求枚举与可达性

`FUN_0002bf3c` 命中成功所需条件（按代码顺序）：

1. `0xfe0001` 的 id 在 `DAT_000df10c`（主 “cerm” 证书 store，AMap，id 分配器
   `[1, 0xfffffff6]`）的树中存在（`FUN_0001c78c` 纯 per-map 查找；未命中即 `0xfe0004`）。
2. 该条目 `+0xc4 == 4`（状态；与 `ra print` 的 `status="idle"` 等字符串的数值映射
   未在 REA 中逐值确认，列待证）。
3. 该条目 `+4 > 0x13`（对证书类对象为真；`+4` 为对象类型/类别字段）且
   `+0x9c & 0x20` 决定“支持 renew”还是“启动新登记”（`FUN_0002681c(item, 4/5, 0)`）。
4. 不满足 2/3 时返回 `0xfe0006`（客户端忙等，字符串表见 `DAT_000b24d8/0xb24e0`）。

对 `ra renew` 而言，条件 1 **不可达**：numbers 索引空间是 scep_ra store（id ≥ `0x10000000`），
而条件 1 查的是主证书树；两棵树没有把同一 RA 对象按同一 id 同时登记的路径。
**因此不存在任何“官方 CLI/SCEP 组合”能填充该查找所需条目**；RA 完成 CA capabilities、
取得证书、状态 idle（Boot #42）都不改变 id 空间。

理论旁路（待证，不构成 (a)）：`numbers` 支持 RouterOS 内部 id 语法 `*<hex>`；
`FUN_000287c8` 对首字符 `*` 的分支直接 `strtoul(...,16)` 并以该原始 id 作为 item
发送，可绕过菜单条目表。若以主证书 store 中某证书的 `*<hex>` id 调用
`ra renew numbers=*<hex>`，执行器会找到该证书并走 renew/新登记逻辑——但那操作的是
证书条目，不是 `ra` 菜单条目，语义与 RA 配置项续期不等价；是否可接受、是否真的成功，
须下一波板级/QEMU 实测（列待证第 1 项）。

---

## 7. 官方同型判定

**问题：官方在等价环境下是否也失败？答案：是，且确定性成立；与本波 lab 的 HTTP 端是否为
SCEP CA 无关，也与是否存在 live SCEP client 事务无关。**

依据：

1. **同源确定性**：本故障完全发生在官方用户态 parser/cerm 的纯内存 id 映射逻辑中
   （handler 路由、AMap 树、错误码渲染），不经过内核/网卡/后端；上述所有函数均来自官方
   7.26beta7 二进制（哈希见 §2），`.mem` 为官方 `77810ccc`（Boot #53/#54 板级同件）。
   等价环境下的官方设备执行同一指令序列、同一数据，必然产生同一 `0xfe0004`。
2. **板级对照（Boot #42，同一官方二进制）**：
   - `scep-renew b42scep`（numbers→`/certificate` 主 store，handler 7 执行）→ **PASS**；
   - `scep-server requests grant 0`（numbers 与命令同为 handler 0x05 store）→ **PASS**；
   - `ra renew 0`（numbers→`ra` scep_ra store，handler 7 执行）→ **`no such item (4)`**；
     此时 RA `b42ra` 为 `status="idle"`、`req-fingerprint`/`ca-fingerprint` 齐备，
     本地 SCEP CA 流程已完整走通（Boot #42 的 SCEP client 取得 idle 证书）。
3. **Boot #54 对照**：官方 `.mem`、同一会话 `ra print detail` 后立即
   `renew numbers=0` → 仍 `no such item (4)`；post-state RA 不变、requests 为空；
   `numbers=99` → 纯 `no such item`。这同时否证了旧的“item 表新鲜度/缺 print”假设。
4. **结构隔离**：`AMap::add`/`cmdAddObj`/对象工厂证据表明 RA 条目只属 scep_ra 树，
   `FUN_0002bf3c` 只查主证书树；没有任何 CLI/SCEP 交互改变这一映射。

因此，任务假设中的 (b)（“需要 live SCEP client/CA 事务，lab 无法提供”）**被 Boot #42
的完整 live CA 流程实测否定**。正确表述是：**官方同型失败（vendor defect）；
我方 PARTIAL 即为 official parity**。

---

## 8. 裁定与正式登记文本

### 8.1 对 (a)/(b)/(c) 的逐项判定

- **(a) FIXABLE-PREP — 不成立**：没有任何**有文档的官方 CLI/SCEP 步骤**能改变
  `numbers` 的索引空间。唯一理论旁路是内部 id 语法 `*<hex>` 指向主 store 的证书；
  它绕过菜单条目、操作对象不同，且未实测（待证第 1 项），不能登记为“可准备”。
- **(b) ENVIRONMENT-RESTRICTED — 不成立**：Boot #42 已有完整本地 SCEP CA 流程
  （CA capabilities、request、grant、client cert idle）且 RA idle/指纹齐备，仍失败 `(4)`；
  缺的不是 lab 基础设施，而是执行器查找的 store 与参数绑定的 store 不同。
- **(c) DIVERGENCE — 不成立**：我方 parser/cerm/.mem/libs 均为官方同件（§2 哈希），
  故障逻辑纯官方用户态；官方等价环境会同样失败，故不是我方栈/后端偏离。

### 8.2 正式登记文本（推荐：PASS(R) official-parity）

> `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW`：**PASS(R) — official-parity / vendor-side
> command binding defect**。证据：REA 根因见 `$S/acceptance_726/ra_renew_rea_20261207.md`
> （sha256 见归档记录）。要点：官方 `.mem 77810ccc` 中 `ra/renew` 记录 `0x4008b830`
> 的 `numbers` 子记录 `0x4003624c` 绑定 `ra` 菜单 `0x40021bf8`（mark `0xffff0b13`
> → cerm handler `0x0b` = `/nova/store/cert/scep_ra`，id 区间 `0x10000000..0x20000000`），
> 而同一记录 `+0x28 = 0xffff0713` 把命令执行派发到 cerm handler `0x07`；其 renew 执行器
> `cerm FUN_0002bf3c@0x2bf3c` 在 `DAT_000df10c`（主证书 store，id 区间 `1..0xfffffff6`）
> 按 `0xfe0001` 查找，未命中即返回错误 `0xfe0004`；parser `FUN_000238b0@0x238b0` 按错误串表
> （基址 `0xc97d8`，index 4=`"no such item"`）渲染为 `no such item (4)`。
> 对照：同一 handler 0x07 的 `scep-renew`（numbers→主证书 store）在 Boot #42 PASS；
> `requests grant`（命令与 numbers 同为 handler 0x05）PASS；`ra renew` 在 Boot #42
> （RA idle + 完整本地 SCEP CA 流程）与 Boot #54（官方 `.mem`、紧邻 `ra print`）均失败 `(4)`；
> `numbers=99` 为 parser 本地纯 `no such item`（无 `(4)`）。结论：官方等价环境同样失败，
> 我方行为与官方一致，按处置文档 §3.6 official-parity 规则升 PASS(R)；
> `(4)` 为错误码 `0xfe0004` 低 16 位，**不是** `FUN_00023874` 硬编码 message kind
> （旧 REA 结论已更正）。

### 8.3 备选登记文本（若项目要求保留 E 等待 vendor 修复）

> `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW`：**E — official-side defect, vendor fix
> required**。复现与根因同上；因官方同型失败且 `ra/renew` 的 numbers store 与执行器
> store 结构性不一致，任何 lab 侧准备均不能成功；建议向 vendor 反馈
> “ra/renew mark `0xffff0713`（handler 7，查主证书 store）与其 numbers 绑定
> `ra` menu（handler `0x0b`，scep_ra store）不匹配”，待新版官方二进制移除该缺陷后
> 复测。旁路 `numbers=*<hex>` 属未证工作区，不作为验收依据。

### 8.4 台账操作建议（本波不执行）

- 推荐：下一波由主 agent 以 §8.2 文本将行 `PARTIAL` → `PASS(R)`（并保留本报告 sha）。
- 若采用 §8.3：行 `PARTIAL` → `E`，note 必须写明“vendor defect / official parity 已证，
  非 lab 环境缺失”。
- 两种路径都应在 note 中写入 `(4)` 的更正归属（`0xfe0004` 错误码，而非 message kind）。

---

## 9. 待证清单

1. `numbers=*<hex>`（内部 id 语法）直指主证书 store 条目时，`ra renew` 是否真的走通
   renew/新登记路径、以及其语义是否可被接受（需下一波板级/QEMU；本波禁止执行）。
2. RA 条目 `+0xc4` 数值状态与 `ra print` 显示字符串（`idle` /
   `requesting-ca-capabilities-failed` 等）的逐值映射；不影响根因，但影响 §6 条件 2 的表述。
3. program 字节 `0x13 = cerm` 的直接 program 号表映射（现由“唯一 SCEP 实现 + 三组
   handler/store 交叉匹配”推得；低风险）。
4. `numbers=99` 的本地失败具体分支（`FUN_0006ef14` 返回失败 vs 远程名称列表未命中后
   落到同一 `LAB_00028898`）；两者均产生纯 `no such item`，不影响根因。
5. 更新版官方 RouterOS 是否修正 `ra/renew` 的 mark/numbers 绑定（本 lab 仅有 7.26beta7）。
6. `ra disable numbers=<RA>`（与 renew 共享同一 numbers 记录、但命令走目标菜单 handler）
   的板级行为，可作为同 store 路径的补充对照（未在本波执行）。

---

## 10. 附录：关键函数 / 表项索引

| 地址/对象 | 位置 | 结论 |
|---|---|---|
| `0x287c8` FUN_000287c8 | parser 语料 `0x287c8.c` | 单 item 解析：十进制索引→菜单本地表；失败→本地 `no such item` |
| `0x24d04` FUN_00024d04 | parser 语料 `0x24d04.c` | 参数多值解析，调用 287c8；id 收集到 `0xfe0001` |
| `0xadb20/0xadb58` | parser 语料 | 以目标菜单为 key 的每 fiber 条目缓存 |
| `0x25b48` FUN_00025b48 | 播种 REA 反编译（tag45 `+0x6c`） | 菜单条目枚举：`+0x54` 建请求（mark `0xff0001`），回复条目追加 |
| `0x21dc4` FUN_00021dc4 | parser 语料 `0x21dc4.c`；表项 `0xc6308` | 读 `menu+0x70` 构造 `0xff0001` 路由数组 |
| `0x21d00` FUN_00021d00 | parser 语料 `0x21d00.c` | 标记字节拆分：`0xffff0b13`→[0x13,0x0b]、`0xffff0713`→[0x13,0x07] |
| `0x82020` FUN_00082020 | parser 语料 `0x82020.c`；tag34 表项 `0xc5e7c` | 命令派发：`rec+0x28` 路由、`rec+0x2c` 类型、`rec+0x54` 超时；错误回复走 238b0 |
| `0x9da88` FUN_0009da88 | parser 语料 `0x9da88.c` | 插入 `0xff0007=rec+0x2c`（=1）；同步等待 60 s |
| `0x238b0/0x23e04` | parser 语料 | 错误码→文本：`"%s (%d)"`，表基址 `0xc97d8`，index4=`no such item` |
| parser 字符串 `0xc1255` | REA search strings | `no such item`（唯一字符串） |
| cerm `0x286f0` | cerm 语料 `0x286f0.c`；汇编 `0x28f94/0x28f9c` | 注册 handler 0x0b(scep_ra store)、0x07(DAT_000df1c4)、0x04、0x05；`DAT_000df10c`=主 cerm store |
| cerm `0xb13c4` +0x60 | REA read vtable | handler 7 renew 执行器 `FUN_0002bf3c` |
| cerm `0x2bf3c` FUN_0002bf3c | cerm 语料 `0x2bf3c.c` | 取 `0xfe0001`，查 `DAT_000df10c`；未命中→`0xfe0004`；命中→状态检查/新登记 |
| cerm `0x1c78c` FUN_0001c78c | cerm 语料 `0x1c78c.c` | per-map 树查找（map+0xac 树、map+0xbc id 偏移） |
| cerm `0xb21ac` +0x40/+0x48/+0x60 | REA read vtable | cmdGetAll / cmdAddObj / `FUN_0002d64c`（store 自身 renew） |
| cerm `0x2d274` FUN_0002d274 | cerm 语料 `0x2d274.c` | scep_ra 对象工厂：类 `0xb28a4`，`+0xbc` id 初值 -1，仅 scep_ra map 引用 |
| cerm `0xb16fc`、`0xb21ac` 分配器 | `FUN_000286f0` 构造参数 | 主 store `[1,0xfffffff6]`；scep_ra `[0x10000000,0x20000000]` |
| libumsg `0x485cc` / `0x48230` | libumsg 语料 | Handler 消息分发：0xff0007 类型；`0xfe0004`→cmdGetAll；default→vtable+0x60 |
| libubox `0x9b9c/0x9898/0x85c8/0x91d0/0x8148` | REA decompile（导出符号） | cmdGetAll 回送条目 id；add/cmdAddObj 只用本 map 分配器与树；AMap 构造器分配器区间；cmdGetObj id 语义 |
| libumsg `0x4c230` | libumsg 语料 | `nv::Allocator` 构造器：start/end id 区间 |

（完）

## 附录 A（2026-12-07）台账登记落实

- 已按 §8.2 推荐文本将台账行 `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` 由 `PARTIAL` 正式重分类为 `PASS`（note 标注 PASS(R) official-parity；append-only，latest-by-id 以新行为准）。
- 台账 `/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl`：行数 1492 → **1493**；新行 time=2026-12-07 13:26:56；追加后整文件 sha256 = `330830a77f58d4cc45eaa5ed2a9f96b968c5be3b34df564e5c463ec09f9b8deb`。
- 追加前 1492 行 sha256 = 追加后前 1492 行 sha256 = `912f26fc54472a8d1f35fff89d91ff2a2491dbac3539e75dd5a3095569cfac37`（既有行逐字节未变）。
- 新台账行引用本报告 REA 轮正文 sha256 `676ca0884afb98688b18eaa5ebea0acf4063a84983da8f5859590ba1fdb4136e`（本附录追加前文件哈希）；正文 399 行未改动，本附录追加后文件哈希变化不影响该引用口径。
