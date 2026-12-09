# W10-B：7.26beta7 console parser 注入根因（REA）与 CLI 面修正 / Boot #61

- 日期：2026-12-08
- 范围：服务端 REA + 实现 + QEMU；**未上板、未 git**
- 基线：Boot #60 组件（kernel #149 `5402b2ba…`、DTB `cd34284b…`、initrd `4c02788a…`）
- 交付：`$S/pon_campaign/evidence_boot61/`（全部 sha256 见该目录 `SHA256SUMS`）

## 0. 判定

- **PARSER-CLOSED（注入/派发/崩溃/官方平权）**：W10-A 的三个硬故障——官方语法被破坏
  （`syntax error`）、子菜单渲染 `contact MikroTik support (2)`、`set` 触发 console crash——
  已在 7.26beta7 上按官方二进制行为逐项根因并修正。QEMU 实测：`.mem` 子菜单
  `/interface ethernet pon w10sub` 可被名字解析、出现在 Tab 补全、官方
  `/interface ethernet pon`/`/interface ethernet`/switch/ip/system/tool/bridge 树零回归，
  0 crash。
- **CLI 属性“行渲染”仍 BLOCKED（已根因到机理层）**：`print`/`print detail` 无行、
  `get <n>` 报 `no such item`。provider 侧 getall/getobj/getcount/stopgetall 已全部按
  7.26beta7 官方语义实现（`print count-only` 返回 1 即证），但 console 的 item 列表
  不为克隆的“接口页类”菜单从包内 provider 回复建项。详见 §6。
- **D1 / D2 已修并在 QEMU 验证**（§7、§8）。
- **Boot #61 FIT 已生成**（§9），可 RAM-only 上板复核；CLI 面按“实验性”装载，
  报告中明确其行渲染限制。

## 1. 方法与工具（R-01/R-07）

所有未知行为均以官方二进制 REA 为准：
- parser：`$R/work/rootfs/nova/bin/parser`（sha `7d5843e0…`）
- libumsg.so `e8182610…`；libubox.so；main DB `1073741824.mem`（`77810ccc…`）
- REA CLI：`rea decompile|function|procedure-references|xrefs|search`，Ghidra 12.2 +
  JDK25 + node 26；离线函数索引缺失时用 REA 反汇编/反编译地址视图，objdump 仅作标注交叉核对。
- 运行时：自有 QEMU 实例（cortex-a53 2G/2C，kernel #149，`ros.dbgsh=2222`，
  hostfwd 29984/29992）。

## 2. 7.26beta7 parser 装载与菜单派发（REA 轨迹，地址为 Ghidra VA）

| 环节 | 地址 | 结论 |
|---|---|---|
| `main` | 0x21e30 | parser 入口 |
| 包目录枚举 | 0x21e74 / 0x21e94 | `getAllDirs("/nova/lib/console")` |
| 打开/读 trailer | 0x22038 / 0x220a4 / 0x220ec | open/fstat/pread 24B M3 trailer |
| M3 校验 / mmap | 0x22104 / 0x221ac | base=文件名十进制，VA=file+base |
| vtable 合成 | 0x221f4–0x226d4 | 由 tag 表 0xc8fa8 与跳转表 0xc50c 合成 |
| root 校验/注册 | 0x2275c / 0x22780 / 0x1cd54 / 0x1cdc8 | 逐镜像按 base 升序并入 |
| 注册表/配对 | 0x9b624 / 0x9b228 | 同名记录成组 |
| 合并目录树 | 0x9ebac | 同名记录子树并集、按名排序、重复成组、递归 |
| 子向量解析 | 0x75128 | 记录 +0xc 名字比较；可见性经类 vtable+0x4c=0x88568 |
| 记录派发 | 0x21dc4 | rec+0x70 目标数组；byte[+6]&0x20 走 payload 槽虚派发 |
| payload 字段 walker | 0x20ab0 | 从 rec+byte[+4] 起 |
| 错误路径 | 0x238b0 / 0x23e04；错误表 0xc97d8 | 0xfe00xx 低 16 位=code |
| error 2 语义 | libumsg `nv::isError` 0x45d6c、`Handler::sendBrkpath` 0x46608 | code 2 = 未注册程序/无法派发 |

**官方先例**：官方 bundle 只复制**顶层菜单名**（/interface、/ip、/system、/user、/tool）
并新增子项；嵌套菜单不重复。同名记录被合并为组时，组内 primary（主 DB 成员）主导派发，
重复成员上的 marker 不改路；仅“唯一名子记录”保官方语法。

## 3. 三个硬故障的根因与修正

### 3.1 官方 `pon print` → syntax error（W10-A）
- 根因：复制的 pon 链把官方命令子记录（print/get/export/set）重复放进同名 men 记录，
  合并组内命令名冲突，官方 grammar 被破坏。
- 修正：重复 pon 记录只保留唯一子菜单 `w10sub`；w10sub 自己的子向量才克隆官方
  PON print/get/export + 克隆 set。P10 包实测官方 `/interface ethernet pon print`
  语法有效（空表，与 QEMU 无 pon 对象一致）。

### 3.2 子菜单渲染 → `contact MikroTik support (2)`
- 根因链：
  1) 克隆记录过短（0x78/0x8C），payload 落在追加名字字节上，`FUN_00021dc4` 取到
     非法槽 → SIGSEGV，fault PC 0x21e10、fault addr `0x73303177`("w10s")；
  2) 修长度后仍 error 2 = 派发到未注册程序（marker 0xffff006c 无 provider）；
  3) 生产 `trace.so` PRinf/HDinf 补丁（程序 0x6c）与 provider 未同时在场亦 error 2。
- 修正：克隆 ≥0x8C 且带官方 payload word；marker 0xffff006c；loader 以
  `LD_PRELOAD=/trace.so` 启动 pon-provider（LooperC2 + Handler，注册 handler 0）；
  `LooperAddHandler(looper,0,handler)`。

### 3.3 `set` → console crash / min-length 校验
- 根因：dummy descriptor `+8=0x180` 开启 min-length 模式而 `+4` payload offset 被清零；
  meta 指针未用 `BASE+offset`，且类指针被错误重映射到包内 vtable 区。
- 修正：dummy descriptor `+8=0`；meta=`BASE+offset`；官方类 VA（如 0x40203200、
  0x4020064c）保留不重映射；属性 descriptor flags 0x200。实测 set 消息可达 provider，
  无 crash。

## 4. 7.26beta7 消息/命令 ID 实测（与 7.23.8 漂移）

用官方 libumsg 构造 45 个 id 的消息并 `dump2`，得到 7.26beta7 映射（关键项）：

| id | 名称/语义 |
|---|---|
| 0xfe0001 | STD_ID |
| 0xfe0002 | STD_OBJS（message_array） |
| 0xfe0003 | STD_GETALLID（分页起始 id） |
| 0xfe0004 | CMD_GETALL |
| 0xfe0002 | CMD_GETOBJ（在 SYS_CMD 中） |
| 0xfe0003 | CMD_SETOBJ |
| 0xfe0005 | CMD_ADDOBJ（Handler vtable +0x48） |
| 0xfe000d | CMD_GET（Handler vtable +0x24） |
| 0xfe0015 | CMD_GETCOUNT（Handler +0x58） |
| 0xfe0018 | CMD_STOPGETALL（Handler +0x44） |
| 0xfe0019 | STD_OBJ_COUNT |
| 0xfe000c | STD_FILTER |
| 0xfe0010 / 0xfe0009 | STD_NAME / STD_DESCR |
| 0xfe0013 | STD_DEAD |
| 0xfe001d / 0xfe0026 / 0xfe0028 | std::29 / std::38 / std::40（嵌套 payload 槽） |
| 0xff0003 / 0xff0006 / 0xff0007 | SYS_TYPE / SYS_REQID / SYS_CMD |
| 0xff001e | SYS_BUNDLEID（对象类型/程序 bundle） |

**7.23.8 skill 配方**用 `对象 id 从 0、0xfe0019=0(last id)、0xff0003/0xff0006=count`；
7.26beta7 中 `0xff0003/0xff0006` 已变为 SYS_TYPE/SYS_REQID（由 `setType/SetRequestID`
写入），`0xfe0019` 为 OBJ_COUNT。本波 provider 按 7.26beta7 语义实现并保留官方
`reply_prepare`（reqid/type/FROM→TO）。

## 5. provider 当前实现（`provider_w10a.c` sha `0d42d9ee…`）

- 命令：
  - `0xfe0004` GETALL：STD_OBJS 单对象（id 0、SYS_BUNDLEID=0x6c、顶层 schema 字段
    0x13f0/0x13ed/0x13f2/0x10006、状态 0x208–0x23d，嵌套 0x0a + 实验性
    0xfe0026/0xfe0028/0xfe001d 同 payload），尾 `0xfe0019=1`（OBJ_COUNT）；
  - `0xfe0002` GETOBJ：回显 STD_ID + 0xfe0028/0xfe0026/0xfe001d payload；
  - `0xfe0015` GETCOUNT：`0xfe0019=1`（与 `Handler::cmdGetCount` 一致）；
  - `0xfe0018` STOPGETALL：空 ack（与 `Handler::cmdStopGetAll` 一致）；
  - `0xfe0003`/`0xfe0005`：空 ack 后应用配置（先 ack 再驱动，避免 300ms 超时）。
- set/getall 字段映射与 WinBox 共用同一 UCI 存储；非法值拒绝并记录。
- D2 修正：`snprintf(phy,sizeof(phy),"%s",sig)`（原 Boot #60 源码缺陷为 `"%%s"`，
  输出字面量 `%s`）。当前源码与二进制均已为正确形式。

## 6. CLI 行渲染 BLOCKED：REA 机理与已排除项

console item 机的关键函数（parser）：
- `FUN_00054d38`：逐 item 发 `CMD_GETOBJ(0xfe0002)`，读回复 `0xfe0028`；
- `FUN_00054be4`：从 message 的 `0xfe0028` 取对象 payload，经 `FUN_0005c7c8`
  （`STD_DEAD 0xfe0013`、类标志、preset 过滤）后建 item；
- `FUN_000550e8`：单对象 `CMD_GET(0xfe000d)` 执行器；
- `FUN_0002dc90`：按命令 message 的 `0xfe0001/0xfe0026` 显式 refs 走 GETALL+GETOBJ；
- `FUN_000596c4`：follow/notify 路径，读 `0xfe001d` 并合并；
- `libubox AMap::cmdGetAll 0x9b9c`、`cmdGetObj 0x8148`、`cmdGetCount`（vtable +0x58）；
  `libumsg Handler::handleCmd 0x38230`、`AMapMirror::onGetObjs 0x49558`。

已按官方 7.26beta7 语义逐项试过（每项一次 QEMU 启动）：
对象 id 0/1；`0xfe0019` = 0/1/-1；payload 挂 0x0a/0xfe0026/0xfe0028/0xfe001d
（单挂与全挂）；GETCOUNT 回复 1；GETOBJ/STOPGETALL 处理器。
结果恒为：`print count-only` = 1（GETCOUNT 生效）、`print`/`print detail` 无行、
`get 0` = `no such item`。

结论（待证但机理证据充分）：
1. 我们克隆的是官方 PON **接口页类**菜单记录（class 0x40200cec、flags 0x20208288、
   schema 0x400317f8/0xa0），官方该页的对象来自 **net**（官方 PON 记录 +0x70=
   `0xffff0014`），console 的 item 机不从“包内 provider 的 GETALL 回复”为接口页
   建项；包内 provider 的字段可被 WinBox/mproxy 镜像（Boot #60 已证），但不进
   console item 表。
2. ros-add-cli 7.23.8 验证过的**列表对象模板（advanced-tools `/tool/netwatch`）**
   才能让 provider 对象成为 console item；该模板形态是 `/interface` 级新菜单，
   与用户“不新增顶层菜单/挂在 pon1 接口页”的裁定冲突。
3. 因此在现有约束内，行渲染只能靠：(a) 用户放开一个 `/interface` 级列表菜单；
   (b) 官方主 DB 追加 descriptor（S-8 主 DB 编辑豁免）；(c) 改 net 行为（红线）。
   建议下波由用户/主 agent 在三者中裁定一項。

## 7. D1：Boot 流程 debugfs 只读挂载（已修）

- 源：`compat_init.c`（W10-A init 源，`init-phaseb` sha `343dc269…`，同源重建逐字节一致）。
- 补丁（`evidence_boot61/compat_init_d1.c`，patch `d1patch.py`）：
  在 `mount_or_die("/sys","/ros/sys","sysfs",MS_BIND)` 之后
  `mount("debugfs","/ros/sys/kernel/debug","debugfs",MS_RDONLY,NULL)`，失败仅记录不致命。
- 产物：`init-d1` sha `a1ec8a3a…`（847,184 B），已替换 Boot #61 initrd `/init`。
- QEMU（diag29，以同一 `/init` 启动）：
  - 串口 `compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`；
  - 客机 `/proc/mounts`: `debugfs /ros/sys/kernel/debug debugfs ro`；
  - provider 单例 `pid 730` 正常。
- 说明：QEMU 无 EN7581/xpon 硬件，`/sys/kernel/debug/airoha-xpon-eth5/*` 不会出现；
  D1 的“挂载机制”在 QEMU 验证，真值读取在板上生效。为验证 provider 取值/渲染
  代码路径，QEMU 另用**诊断 provider 变体**（路径前缀替换为 `/nova/pon-mock/`，
  生产源码不变）加明确标注的 mock 文件（`evidence_boot61/mock-*`，值取自 Boot #60
  板级真实样本：xgpon/wait-optical-signal/-40.00/40.25/3.3341/O1 等）。

## 8. D2：phy_ready 不再输出字面量 `%s`（已验证）

- 触发场景：frontend 无 `phy_ready`，pcs `signal_detected=1`。
- 溯源说明：本波拿到的源码快照及两份备份（`.pre-w10b`/`.pre-ifindex`）该分支均已是
  `"%s"`，Boot #60 发行二进制（`471b29e4…`）对应的“`"%%s"`”源修订未被保留；本报告以
  Boot #61 provider 的**行为**为准验证（`0x223=yes`，无 `%s`）。
- mock 验证：provider 启动 self-test JSON `phy_ready:"1"`；getall 回复对象
  顶层 `0x223`（Status phy_ready）实测 **`yes`**（`json_bool` 1→yes），
  非 `%s`；同时 0x220 lifecycle=wait-optical-signal、0x221 optical=no、
  0x222 rx=-40、0x225 onu_state=O1，Status 行 0x20D temp=40.25、
  0x20E volt=3.3341 等均如实。
- 证据：`evidence_boot61/pon-rep-populated.bin`（sha `09f52576…`）。

## 9. Boot #61 FIT

- 描述：`xg-md-boot61-w10b-d1d2`
- 构成（在 Boot #60 基线上最小外科改动）：
  - kernel：`Image.gz-k149` `5402b2ba…`（17,088,104 B，与 Boot #60 同）
  - DTB：`leds-fix-nvmem.dtb` `cd34284b…`（24,213 B，与 Boot #60 同）
  - initrd：`initrd-boot61.cpio` `884100a9…`（104,616,940 B）
    = Boot #60 initrd `4c02788a…` + `/init`→`init-d1` + `pon-provider`→`f7f550ab…`
    + 新增 `nova/lib/console/1342177280.mem` `82453a9a…`
  - FIT：`xg-md-boot61-w10b.itb` `2af4b821…`（121,731,047 B）
- QEMU 启动同内容 initrd 复核：`Linux 6.18.60 #149`、D1 挂载消息、provider pid 745
  启动并 publish、`.mem` 在位、无 Oops/panic/WARN。
- **上板 runbook（RAM-only，未执行）**：
  1) `tftpboot 0x87000000 xg-md-boot61-w10b.itb`（sha `2af4b821…`，121,731,047 B）；
  2) `bootm 0x87000000`；沿用 Boot #60 的 relay/瞬态 bootargs 流程（不改 env/flash）；
  3) 串口核对：`#149` banner、`compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`、
     `PON resources bound to eth5`、pon-provider publish、0 Oops/BUG；
  4) CLI：`/interface ethernet pon print`（官方平权、语法有效）；`/interface ethernet pon w10sub print count-only`（应为 1）；
     `/interface ethernet pon w10sub print` 当前预期**无行**（§6，实验性面）；
  5) WinBox Interfaces→PON 四 tab 状态值（D1 后冷启动即应有真值；phy_ready 不应是 `%s`）；
  6) 回滚：不写 flash，断电即回 Boot #60。
- 备注：`xg-md-boot60-w10a.itb` 的板卡报告 sha 在协调消息中记为 `1bd637f0…`，
  服务器实际报告 sha 为 `62bdd882…`；本报告按服务器文件为准记录差异。
- 备注：provider 构建存在 GCC 生成的随机 `.o` 文件符号（仅符号表 6 字节，代码段相同），
  故同一源码多次构建 sha 略异；本 FIT 固定使用 `f7f550ab…`。

## 10. QEMU 验证汇总（Boot #61 同内容组件，diag29 登录镜像）

- SW-13：48 探针（40 switch 子菜单 + `definitelynotamenu` + S1 七菜单）全部执行，
  与 W10-A 基线 `w10a2_matrix.json` 对比：42/42 非空输出逐字匹配、6 个基线空项
  同样为空、**0 差异、0 crash**（`evidence_boot61/sw13_b61.json`）。
- TAB 15：15 个前缀补全全部返回；`/interface ethernet pon ` 补全含官方项 + `w10sub`，
  `/interface ethernet`、`/interface`、`/ip`、`/system`、`/tool`、`/interface bridge`
  等补全树与官方一致（`evidence_boot61/tab15_b61.json`）。
- 官方 CLI：`/interface ethernet pon print` 语法有效空表（与无 pon 对象的 QEMU 基线同）；
  `/interface ethernet print` 正常显示 ether1 行。
- 扩展面：`w10sub print count-only`=1；`print`/`print detail` 无行；`get <n>` `no such item`；
  0 crash。
- 启动健康：kernel #149、D1 挂载、provider publish、无 panic。

## 11. 产物 sha256（`evidence_boot61/SHA256SUMS`）

- `xg-md-boot61-w10b.itb` `2af4b821eddb2cf78cc2bebafa19006adda5046615cb4c53844a8fc772ee502c`
- `initrd-boot61.cpio` `884100a994b49b81c6a39e00e257ad210825d62669211eb2a24a729521f45d60`
- `init-d1` `a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09`
- `compat_init_d1.c` `bda77ac2dfa48508d5adc5f63e7095cc7ebd1775f8d16b30833851308f96e552`
- `pon-provider-w10b` `f7f550abf2ccac7e5328f216a878867970d7424d4e5883e9b482cbdb3ff97ae9`
- `provider_w10a.c` `0d42d9ee5c7876c1aeec533c830e714019bbd39cfc859354201b3dee69764a74`
- `1342177280.mem` `82453a9ac4d1bc1cb19c0f6e0bff72ce0b20bfd725bc44f18ec46369898911aa`
- `sw13_b61.json` `d3750031e76fefe7e41fd56d960d481acbc1ef355c6024a43ce514e4045e0dc6`
- `tab15_b61.json` `edfe9767c190c8d70e419aa9464d5866eb0db851fe9033ea983934e2996d1f85`
- `pon-rep-populated.bin` `09f52576c9c906180dca1387a50d136ef4893194859a92bca29eea5262dbdd06`
- 非本波改动（沿用 Boot #60 基线）：kernel `5402b2ba…`、DTB `cd34284b…`、
  Boot #60 initrd `4c02788a…`、trace.so `7a384562…`、主 DB `77810ccc…`。

## 12. 待证 / 下一步

1. **CLI 行渲染（P0）**：§6 的三个候选路径需用户/主 agent 裁定；
   在此之前 Boot #61 中的 `w10sub` 面为实验性（可解析、可 count，不可逐行显示/选取）。
2. **板级 D1 真值**：QEMU 无 xpon 硬件，D1 仅验证挂载机制；板上需复核
   provider getall/self-test 在冷启动即读到 `/sys/kernel/debug/airoha-xpon-eth5/*` 真值。
3. **WinBox 页面与新版 getall 回复的兼容**：Boot #61 provider 回复增加了
   0xfe0026/0xfe0028/0xfe001d 嵌套副本与 OBJ_COUNT=1；按 AMap 语义应被忽略，
   但需在板上 WinBox 实点确认四 tab 与编辑/Apply。
4. **构建可复现**：provider 的 GCC 随机文件符号导致同源构建 sha 略异（代码段相同）；
   如需逐字节复现，后续可加 strip 或固定工具链策略。
