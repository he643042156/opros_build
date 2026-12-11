# XG-040G-MD 设备健康族（Health Family）研究报告

- 文档 ID：`XG040G-HEALTH-FAMILY`
- 日期：2026-12-11
- 角色：设备健康族（用户优先级 3）研究与设计子代理
- 平台：Nokia XG-040G-MD（Airoha EN7581）+ 官方 RouterOS 7.26beta7 arm64 用户态
- 边界：**未上板、未重启、未改官方二进制、未改 `en7581_fp` 源码、未 commit**。按任务书允许的唯一实现例外：独立新模块 `ledgroup.ko`（S-9 模式，源码落 `fwdfast_kmod/ledgroup/`）已完成 REA→源码→QEMU 三步，未上板、未入库。
- 规则遵循：R-02（只做官方消费 + 硬件具备的交集）、S-5（QEMU 先验）、S-7（五步流水线，本波只到第 3 步）、S-9（独立平台模块）、S-13（负结论三件套）、R-10（未决项如实保留）、R-07（REA-first；`dumpimage`/`fdtdump`/`cpio -it` 仅作打包级检查）。

---

## 0. 结论摘要

| 面 | 官方是否消费 | EN7581/本板是否具备 | 判定 | 说明 |
|---|---|---|---|---|
| `/system health` 温度（thermal） | 是（`nova/bin/sys2`） | 是（PONWRT DTS + `AIROHA_THERMAL=y`） | **GO（已满足）** | `cpu-thermal` zone 已在 Boot #82 DTB 中；sys2 识别 `cpu-thermal`/`soc-thermal`，按毫摄氏度读取。运行时 `/system health` 显示待 Boot #83 复核。 |
| 健康菜单电压/电流/风扇/功率 | 是（sys2 有条件显示） | **否**（无 ADC/PMIC/hwmon/fan 节点） | **NO-GO（硬件不具备）** | 菜单项不会出现；不是内核契约缺口。 |
| 硬件看门狗 | 是（`nova/bin/watchdog`，默认使能） | 是（`AIROHA_WATCHDOG=y`，DTB 节点在位） | **GO（已满足，行为待用户裁定）** | 官方守护进程启动即 open `/dev/watchdog` 并每 400 ms 喂狗；真机 soft watchdog `-EBUSY` 反证真实 WDT 已注册。RAM-only 开发启动是否保留该保护为**用户设计决策 D1**。 |
| LED 类设备（6 个 GPIO LED） | 官方 `nova/bin/led` 消费 `/sys/class/leds` | DTS 已声明；**`leds-gpio.ko` 未进 Boot #82 initrd** | **GAP（部署缺口）** | 当前无 LED classdev；需把 `leds-gpio.ko` 加入 initrd/加载表（属启动打包，非本模块代码）。 |
| 官方 LED 菜单/分组 | 是（`nova/bin/led` 无条件加载 `ledgroup.ko`） | 官方模块 `ledgroup.ko` 缺失；LED class 内核 API 具备 | **GO（本波已实现 `ledgroup.ko`）** | 恢复模块 QEMU PASS（30/30 断言，0 failures）；同时官方 LED 菜单还受 DTS 命名与 `system.x3` 板级配置约束（决策 D2/D3）。 |
| PoE | 官方有（他板） | 本板无 PoE 硬件/节点，feature `!poe` | **N/A** | 记录为不适用。 |
| SFP/PHY/交换芯片温度 | 官方有（他板） | 本板无 SFP I2C/独立交换芯片温度源 | **NO-GO（硬件不具备）** | 仅 PON/CPU 温度可用。 |
| 其他健康邻近消费者 | `mode` 打开 `/dev/watchdog`；`logmaker` 读 `/sys/class/hwmon` | 字符设备已具备；hwmon 无传感器 | 无需动作 | 均为官方既有行为，无新增内核契约。 |

交付物：独立模块 `ledgroup.ko`（sha256 `2b5f404e79ad1f4a02e710802d4c1bc87fea0f618fa9fff17ed5d0ad669a3223`），源码、构建日志、QEMU 证据见 §5 与 `evidence/module/`。

---

## 1. 方法与证据口径

### 1.1 官方产物

| 项 | 路径 | sha256 |
|---|---|---|
| 官方根文件系统 | `/home/free/xg-040g-md/fwdfast_rea/work/rootfs`（NPK 解包，7.26beta7 arm64） | — |
| `nova/bin/sys2` | 同上 | `9886fe6da4c0a6c43abdbadff29251f7ca91421f12c4a42921c74b9ad50a5038` |
| `nova/bin/watchdog` | 同上 | `df034b9dc3f7a8682028b4f2499b5f5e57d005144ece1bd8f693c87808de125c` |
| `nova/bin/led` | 同上 | `f51eeeb8ab5c7bdf8de084475f126510764dae5c93c81ecc2021e674d9f632e7` |
| `nova/bin/mode` | 同上 | `df1dde5f210e3c195bd2dcabe9d8436f5a98d2c34ff7a08ec71e302d6a533ad5` |
| `nova/bin/logmaker` | 同上 | `e3a389d5a4a41e98946c572f7b1298eec97063344e304100e0e9ce10a24d5a2d` |
| 官方 `ledgroup.ko` | `lib/modules/5.6.3/misc/ledgroup.ko` | `e96623f5dfa91bf65682df7c8d728770057829b81f077b92e518c50bf3ce3f03` |
| 官方 LED 板级配置 | `nova/etc/leds/system.x3` | `e403c97ac1a86915eb31610406e362803394547b8ebb5fad5e3850a2bd958e86` |
| 官方 nova 框架库 | `lib/libumsg.so` | `e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394` |
| 官方 console 数据库 | `nova/lib/console/1073741824.mem` | `77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2` |
| Boot #82 启动镜像 | `/srv/tftp/xg-md/xg-md-boot82-f1f2.itb` | `0016cab31cd348f2e88d8333177e195c5b4906f9acdbc8d8d324cf3905d2968b` |
| Boot #82 DTB（FIT fdt 成员） | `/tmp/b82fit/board.dtb` | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` |

### 1.2 REA 语料与工具

- 服务器端 REA 6.10.1 + Ghidra 12.2（`/home/free/xg-040g-md/fwdfast_rea/rea/bin/rea`，JDK 25，Ghidra 12.2 PUBLIC）。
- 用户态全量语料：`.../userspace_contract_gap_audit_20261210_work/pseudocode/<binary>/functions/*.c`（122/122 ELF 同 sha 覆盖，见 12-10 审计报告）。
- 本波直接引用的 REA 函数：
  - sys2：`FUN_00022a38@0x22a38`（健康提供者工厂）、`FUN_0002b8ac@0x2b8ac`（hwmon/thermal 扫描）、`FUN_0002b77c@0x2b77c`（温度聚合）、`FUN_000273c0@0x273c0`（健康项表）、`FUN_000261bc/26280/26d74/2a9fc/2b460/26e20`（hwmon 读取器）。
  - watchdog：`FUN_000156bc@0x156bc`（main/默认值）、`FUN_00013fcc@0x13fcc`（启用/禁用）、`FUN_00013f78@0x13f78`（喂狗定时器）、`FUN_00014cac@0x14cac`（配置处理）、`FUN_00013c50@0x13c50`（autosupout 定时）。
  - led：`FUN_0001e4bc@0x1e4bc`（main/加载 ledgroup.ko/配置）、`FUN_0001d820@0x1d820`（LED class 枚举过滤）、`FUN_0001c238@0x1c238`（写 trigger）、`FUN_00016c94@0x16c94`（读 group0/trigger）、`FUN_00017b78@0x17b78`（all-leds 开关）、`FUN_00015b84/15c4c/15548`（后缀/前缀/长度辅助）。
  - mode：`FUN_00020444@0x20444`（启动期 `/dev/watchdog` 探针）。
- 官方 `ledgroup.ko`（arm64 5.6.3）独立 REA：`init_module@0x101450`、`ledgroup_set@0x100304`，元数据 `inspect-kernel-module`（vermagic `5.6.3 SMP mod_unload aarch64`、`intree=Y`、无依赖、4208 B）。
- 字节级证据：`rea read-bytes`（watchdog 魔数 `S`/`V`、sys2 GDSS vtable）。
- 打包级检查（标注）：`dumpimage -l/-p`、`fdtdump`、`cpio -it`，仅用于确认 FIT/DTB/initrd 成员，不作为二进制行为结论。

### 1.3 覆盖限制

1. Ghidra 12.2 已知缺陷 `ghidra-9996`/`ghidra-10154` 仍记录在全部 REA 记录的 limitations 中；本波未依赖可疑的 jump-table 形状推断。
2. `sys2` 的 health vtable 槽 `+0x2c`（0x26550）在 Ghidra 函数索引中未成函数（`inspect-native-instruction` 可解码为 `ldrd r2,r3,[r0,#0x98]`，但无 procedure），本波**不据此槽下结论**；`cpu-temperature` 槽 `+0x44`（`FUN_0002b77c`）已完整解析。
3. 真机 `/sys/class/thermal`、`/sys/class/hwmon` 运行态内容未直接采集（本波无上板授权），热能力结论基于 PONWRT DTS + Boot #82 DTB + 内核配置 + 驱动源码的静态闭环，运行时显示列入 Boot #83 复核。
4. watchdog 喂狗周期常量 400 的时间单位按 nova 框架毫秒语义推导（§2.2.3），未做独立的秒表级运行态测量。

---

## 2. 官方用户态消费者（REA 证据）

### 2.1 健康菜单：`nova/bin/sys2`

#### 2.1.1 可达性与提供者选择

- sys2 为 live 服务（Boot #82 串口 `Start: ... sys2 ...`）。
- 官方特性列表在 Boot #82 上明确含 `health health-settings`（无 `!` 前缀），即健康菜单特性在该镜像中启用（`evidence/consumers/` 见 §8，日志行号 820）。
- 健康提供者工厂 `FUN_00022a38@0x22a38`：
  - 先按板级能力位 `FUN_000297bc()` 判断：`&0x408000` → 尝试 `insmod misc/ts.ko`、open `/dev/ts`（1100Dx4/RB2011G 电压/电流设备）；`&0x10000` → `/dev/poe`/`poe_v4.ko`（PoE）。本板 feature `!poe`，且无 `/dev/ts` 路径。
  - 随后无条件 `insmod` 候选风扇/hwmon 模块：`misc/stm8_fan.ko`、`misc/fan_i2c.ko`、`misc/simple_fan.ko`、`kernel/drivers/hwmon/lm75.ko`（特定 CCR 板另有 `xgene-hwmon.ko`）。
  - 板名不等于 `"gdss"`（字符串 `DAT_0004a541="gdss"`，REA 读字节确认）时实例化 **VoltageGDSS** 类（vtable `PTR_FUN_00050aa4`），打印 `VoltageGDSS::VoltageGDSS`；若 `/dev/switchtec0` 存在则额外接 PCIe switch 温度。
  - 本板板名 `xg-040g-md`，走 VoltageGDSS 回退；该回退的通用扫描器对 hwmon/thermal 做发现（见下）。
- 健康数据持久化路径字符串：`/nova/store/health`。

#### 2.1.2 通用扫描器 `FUN_0002b8ac@0x2b8ac`

| 行为 | 证据（伪代码位置） |
|---|---|
| `scandir("/sys/class/hwmon/", alphasort)`，对每个 `hwmonN` 调 `FUN_0002a9fc` | `FUN_0002b8ac` 开头与循环 |
| `scandir("/sys/class/thermal/", alphasort)`，解析 `thermal_zoneN` | 函数后半 |
| 读取 `thermal_zoneN/temp` 与 `thermal_zoneN/type` | `sprintf` 两路径 |
| 仅接受 type 等于 `"cpu-thermal"` 或 `"soc-thermal"`（`strncmp(...,0xb)`），其余 zone 忽略 | `strncmp(type,"cpu-thermal",11)==0 || strncmp(type,"soc-thermal",11)==0` |
| 接受的 zone 加入 `param_1+0xc0` 列表（`FUN_00029c18`） | 条件分支末尾 |
| 读 `/sys/class/gpio/psu{1,2}-state/value` 判定 PSU 数量（他板电源） | 扫描循环之后 |
| 自调度：`(DAT_00059bd8/10 + 1) * 100` 毫秒后重跑（`nv::ThinRunner::addTimer`） | 函数末尾 |

#### 2.1.3 温度聚合 `FUN_0002b77c@0x2b77c`

- 遍历 hwmon 列表，读 `/sys/class/hwmon/hwmon%d/temp%d_input`；
- 遍历 thermal zone 列表，读 `/sys/class/thermal/thermal_zone%d/temp`；
- 两者均按**毫摄氏度**除以 1000 转摄氏度，取最大值；
- 无任何传感器时返回哨兵 `-0x112`（-274）；
- health 项 `cpu-temperature` 的显示条件正是该方法返回值 `> -0x111`（即 > -273），因此**只要存在任一可读的 thermal zone 或 hwmon 温度，`cpu-temperature` 就会出现**。

#### 2.1.4 健康项表 `FUN_000273c0@0x273c0`

| 菜单项 | vtable 槽 | GDSS 实现（vtable 字节解码） | 数据来源 |
|---|---:|---|---|
| `temperature` | `+0x2c` | `0x00026550`（未成函数，S-13 未决） | 通用温度 |
| `voltage` | `+0x24` | `0x000266f8`（未成函数，S-13 未决；接口语义按 sys2 hwmon `in*_input`） | 本板无 |
| `current` | `+0x40` | `0x00019270`（未成函数；与 battery/power-consumption 复用同一目标，疑为缺省桩，S-13 未决） | 本板无 |
| `battery` | `+0x28` | `0x00019270`（同上，未决） | 本板无 |
| `poe-out-limit-power` | `+0x3c` | `0x00026d74`（`power0_max`） | 本板无 PoE |
| `power-consumption` | `+0x34` | `0x00019270`（同上，未决） | 本板无 |
| `poe-out-consumption` | `+0x38` | `0x00026b90`（未成函数，S-13 未决） | 本板无 PoE |
| `cpu-temperature` | `+0x44` | **`FUN_0002b77c`** | hwmon `tempN_input` + thermal zone `temp` |
| `sfp-temperature` | `+0x50` | `0x00024694`（未成函数，S-13 未决） | 本板无 SFP 温度 |
| `switch-temperature` | `+0x48` | `0x000261bc` | 无独立交换芯片温度 |
| `phy-temperature` | `+0x4c` | `0x00026280` | 无独立 PHY 温度源 |
| `pcie-switch-temperature` | `+0x54` | `0x00026c30` | 无 switchtec |

GDSS vtable 位于 `0x50aa4`（160 B，REA `read-bytes` 证据 `evidence/consumers/sys2_gdss_vtable.json`）。vtable 前若干槽为 C++ 类基础方法，表中仅列健康相关槽。表中标注“未成函数”的槽：Ghidra 未在该地址建立 procedure（`inspect-native-instruction` 可解码为有效指令，但与 index 不匹配）；vtable 字节解码与“槽位→调用”关系成立，具体实现行为未恢复，按 S-13 不作行为结论。

#### 2.1.5 hwmon 其它接口（条件出现）

| sysfs 路径 | REA 证据 | 用途 |
|---|---|---|
| `/sys/class/hwmon/hwmon%d/temp%d_input` | `FUN_000261bc/26280/2b77c` | 温度 |
| `/sys/class/hwmon/hwmon%d/in%d_input`、`in%d_min`、`in%d_max`、`in%d_label` | `FUN_0002b460`（label）、`FUN_00026e20`（`%s%d_label`） | 电压/电流及标签 |
| `/sys/class/hwmon/hwmon%d/power0_max`、`power0_cap` | `FUN_00026d74` | 功率上限 |
| `/sys/class/hwmon/hwmon%d/pwm%d`、`pwm%d_enable` | `FUN_00029060` | 风扇 PWM |
| `/sys/class/hwmon/hwmon%d/detect`、`external_temp`、`log_event` | `FUN_00029134/291f8/29330/2943c` | 风扇控制器诊断 |
| `/sys/class/hwmon/hwmon%d/name`、`upgrade` | `FUN_0002a9fc` | 仅识别 `stm-fan`/`fan_i2c_br` 控制器并做固件升级（本板无） |

**结论（温度）**：官方健康菜单通过标准 hwmon/thermal class 读取，不需要任何私有 ioctl；`cpu-thermal` zone 即可满足 `cpu-temperature` 项。

### 2.2 看门狗：`nova/bin/watchdog`

#### 2.2.1 主结构与默认值 `FUN_000156bc@0x156bc`

- 分配 0x108 B 状态对象，持久化路径 `/nova/store/watchdog`；
- `*(u32 *)(this + 0xb4) = 400`：硬件喂狗周期（nova 定时器单位毫秒，见 2.2.3）；
- `this+0xd8 = 30000`、`this+0xdc = 0x3c`：ping 看门狗相关默认；
- 注册信号处理与 Looper 定时；`nv::ThinRunner::addTimer(...,1,...)` 进入事件循环。

#### 2.2.2 启用/禁用 `FUN_00013fcc@0x13fcc`

```
启用（param_2 != 0）：
  writeFile("/proc/sys/kernel/softlockup_panic", ...)
  writeFile("/proc/sys/kernel/hung_task_panic", ...)
  fd = open("/dev/watchdog", O_WRONLY)          // 1 == O_WRONLY
  if (fd == -1) { print("failed to enable watchdog timer"); return 0; }   // 优雅失败
  state[1] = 1
  addTimer(runner, *param_1 /* = 400 */, FUN_00013f78)
  write(fd, &DAT_00016328, 1)                    // REA 读字节：0x16328 = 'S' (0x53)
禁用：
  removeTimer(...)
  write(fd, &LAB_0001632a, 1)                    // 0x1632a = 'V' (0x56)，magic close
  fsync(fd); close(fd)
```

#### 2.2.3 喂狗 `FUN_00013f78@0x13f78`

- 每次回调先 `addTimer(runner, *(u32 *)ctx /* = 400 */, FUN_00013f78)` 重新武装；
- `write(fd, &DAT_000168d4, 1)`（REA 内存读为 `00 00 00 00`；写值本身不参与 watchdog 语义，除 magic `'V'` 外任意字节均为 keepalive）；
- `fsync(fd)`。
- **无 WDIOC_* ioctl**：喂狗完全依赖 1 字节 write + fsync。
- **时间单位证据**：同一 nova 框架的 `ThinRunner::addTimer` 在 sys2 中以 `(10ms 计数/10)*100` 的方式换算后调用（`FUN_0002b8ac` 末尾），即 addTimer 参数为**毫秒**；同二进制内 `FUN_00013c50` 的 60000（60 s）亦与毫秒语义一致。因此标称喂狗周期 = **400 ms**。硬件 WDT 超时 24 s（见 §3.3），400 ms 与 4 s 两种可能解释都远小于超时，不影响 GO 判定；精确计时未做运行态秒表测量（R-10）。

#### 2.2.4 配置处理 `FUN_00014cac@0x14cac`

- 以配置报文 `param_4+8` 的字节作为启用位调用 `FUN_00013fcc(param_2+0x2d, enable)`；
- 启用成功与失败均回送 message；失败时仅记录 `failed to enable watchdog timer`，**不退出进程、不终止服务**；
- 无 `/dev/watchdog` 时：不注册喂狗定时器，软件 ping 看门狗逻辑仍可运行（依赖 `/rw/NOPING_REBOOT`、`/rw/REBOOT_TRACE`、`/nova/bin/logmaker`、autosupout 等，本波未展开）。

#### 2.2.5 行为证据（QEMU 官方用户态）

现有 QEMU 官方用户态日志（`.../bridge2_fidelity/wp12s11r7_evidence/qemu/prod_boot_console.log`）：

- 7.319 s：`roscompat: watchdog pet #1` → `watchdog armed (10 s)` → `watchdog disarmed (magic close)`：这是 `mode` 启动期探针（`FUN_00020444`：open `/dev/watchdog`、write、`ioctl 0x5201`、write、fsync、close），与 `mode` 伪代码逐项吻合。
- 12.882 s：`roscompat: watchdog armed (10 s)`，紧接着 `static(watchdog pid=657) ... entering RUNNING`：**官方 watchdog 守护进程启动即打开并使能 `/dev/watchdog`**，之后无 magic close。
- 该日志在 600 次喂狗（400 ms × 600 = 240 s）前结束，故只见到 `pet #1`；这与 400 ms 喂狗不矛盾。

#### 2.2.6 真机 WDT 存在的反证

- 真机 Boot #82 日志：`roscompat: soft watchdog not registered (-16)`。
- `roscompat_watchdog.c` 的软看门狗固定注册 misc minor 130（`/dev/watchdog`）；`misc_register` 返回 `-EBUSY` 的唯一合理解释是**真实 watchdog 驱动已占用 10:130**（源码注释原文：“A real watchdog driver may own 10:130 already.”）。
- 本内核仅内置 `WATCHDOG_CORE` + `AIROHA_WATCHDOG`（无 softdog 等），故占用者即 EN7581 硬件 WDT。
- 结论：真机 `/dev/watchdog` 是真实的 Airoha WDT；官方守护进程默认使其进入 24 s 超时保护。

### 2.3 LED：`nova/bin/led`

#### 2.3.1 启动与 `ledgroup.ko`

- `FUN_0001e4bc@0x1e4bc`（main）在初始化阶段：
  - `string("ledgroup.ko")` → `nv::mod::loadMany(...,2)`（无条件加载，返回值未用于中止流程）；
  - `AHolder("/nova/store/led/settings")`、`/nova/store/led_triggers`、`/nova/etc/leds/system.x3`；
  - 若解析出的板级 LED 配置列表为空，打印 `no led config found`，流程继续；
  - 读 `/sys/class/leds/group0/trigger`（`FUN_00016c94`）作为触发器全集缓存。
- 官方模块 `ledgroup.ko`（`lib/modules/5.6.3/misc/ledgroup.ko`）REA：
  - `init_module@0x101450`：4 组 × 8 槽；每组注册 1 个 LED classdev `group%u`（max_brightness=255，`brightness_set=ledgroup_set`）和 8 个 trigger `group%u.%u`；组对象步长 0x428，trigger 步长 0x50；
  - `ledgroup_set@0x100304`：统计该组 8 个 trigger 中“已挂 LED”（`led_cdevs` 非空）的个数 N；按槽序对每个已挂槽计算阈值 `i*255/N`，当请求亮度 ≥ 阈值+1 时 `led_trigger_event(slot, 255)`，否则 0——即把组亮度映射为沿槽序的条形图；
  - 模块无依赖、`intree=Y`、GPL。

#### 2.3.2 LED class 枚举过滤 `FUN_0001d820@0x1d820`

- `opendir("/sys/class/leds/")`，逐个 `readdir`；
- 名称必须**包含子串 `"led"`**（`__str_find(name,len,"led",0,3) != -1`）；
- 且必须**不**以 `all-leds`、`sfp-`、`:green`、`:blue` 结尾（`FUN_00015b84` 为后缀比较，返回 false 表示不匹配）；
- 且必须**不**以 `system-`、`group` 开头（`FUN_00015c4c` 为前缀比较）；
- 且名称不含 `usb`、`power`；
- 满足者加入内部树，并读其 `/sys/class/leds/<name>/trigger`。

#### 2.3.3 sysfs/trigger 契约

| 路径/字符串 | 证据 | 用途 |
|---|---|---|
| `/sys/class/leds/` | `FUN_0001d820` | 枚举 LED classdev |
| `/sys/class/leds/<name>/trigger` | `FUN_0001c238`（`%s%s/trigger`） | 设置触发器；失败打印 `trigger: ... for led: ... is not ready`，100 ms 后重试 |
| `/sys/class/leds/<name>/brightness` | `%s%s/brightness` | 写亮度 |
| `/sys/class/leds/group0/trigger` | `FUN_00016c94` | 读分组触发器全集 |
| `/sys/class/leds/<name>/max_brightness` | 字符串 | 亮度上限 |
| `/sys/firmware/devicetree/base/leds/[d53-]hard-config` | `FUN_00016668` | 检测 DT 硬配置（非致命） |
| trigger 名：`ros-color`、`ros-iface`、`ros-name`、`ros-trigger`、`status` | `FUN_0001c94/17040/183b4` 等 | RouterOS 自定义触发语义 |
| `all-leds`、`all-sfp-leds` | `FUN_00017b78` | 整组开关（调用 `FUN_00017040` 写 brightness） |

#### 2.3.4 板级配置 `system.x3` 与命名契约

- `nova/etc/leds/system.x3` 是二进制板级 LED 配置（含 `ether1`/`link-act-led`/`user-led` 等大量 MikroTik 板条目）；本波以 `grep -a` 检索 **无 `xg-040g`、无 `rb5009`** 条目（方法/覆盖面见 §7）。
- 因此官方 `led` 在本板上会走 `no led config found` 分支，不会为任何 LED 建立菜单项或默认触发配置；这是**配置数据缺口**，不是内核契约缺口。
- 同时，本板 DTS 的 6 个 LED 使用 `function`/`color` 属性（无 `label`），Linux 6.18 `led_compose_name()` 组合出的 class 名为 `green:power`、`green:wan`、`red:wan`、`green:wan-online`、`green:usb-2`、`green:usb-1`（`led-class.c:527-592`）；
- 这些名字**均不含 `"led"`**，即使 `leds-gpio.ko` 已加载，官方 `led` 的枚举过滤也会把它们全部跳过。

### 2.4 其它健康邻近消费者

| 消费者 | 接口 | REA 证据 | 判定 |
|---|---|---|---|
| `nova/bin/mode` | `/dev/watchdog` open → write → `ioctl 0x5201` → write → fsync → close | `FUN_00020444@0x20444` | 启动期 WDT 探针/清理；无需新增契约 |
| `nova/bin/logmaker` | `/sys/class/hwmon` | 字符串 @0x13708 | 生成 autosupout 时读取传感器；无硬件时自然为空 |
| `bndl/wifi/ww2`、`diskd`、`lcdstat` | `/sys/class/leds/...` 特定名字 | 12-10 审计 sys_paths.tsv | 本板无 WiFi/磁盘/LCD，不适用 |
| PoE | `/dev/poe*`、`poe_v4.ko` | `FUN_00022a38` | 本板 feature `!poe`，N/A |

---

## 3. EN7581 能力（PONWRT DTS 权威 + 驱动）

> 依协调指令：硬件能力以服务器 PONWRT 设备树为准；`kernel149` 的 fp DTS 与 Boot #82 DTB 用于确认“实际启动镜像里这些节点确实存在”。

### 3.1 PONWRT DTS 继承链与节点

继承链：

- `an7581-nokia_xg-040g-md-ubi.dts:3` → `an7581-nokia_xg-040g-md-common.dtsi`
- `an7581-nokia_xg-040g-md-common.dtsi:7` → `an7581.dtsi`
- `an7581-nokia_xg-040g-md-ubi.dts:7-9`：`model = "Nokia XG-040G-MD (UBI)"`，`compatible = "nokia,xg-040g-md-ubi", "airoha,an7581", "airoha,en7581"`

| 能力 | PONWRT DTS 节点（file:line） | 属性要点 |
|---|---|---|
| CPU 温度传感器 | `an7581.dtsi:649-655` `thermal: thermal-sensor@1efbd000` | `compatible="airoha,en7581-thermal"`、reg 0x1efbd000/0xd5c、IRQ 23、`airoha,chip-scu=<&chip_scu>`、`#thermal-sensor-cells=<0>` |
| 热区 | `an7581.dtsi:305-331` `thermal-zones/cpu-thermal` | `thermal-sensors=<&thermal 0>`；trip hot 95 °C / critical 120 °C；cooling-maps 绑定 CPU cooling device |
| 看门狗 | `an7581.dtsi:392-397` `watchdog@1fbf0100` | `compatible="airoha,en7581-wdt"`、reg 0x38 字节、`clocks=<&scuclk EN7523_CLK_BUS>`、`clock-names="bus"` |
| GPIO LED | `an7581-nokia_xg-040g-md-common.dtsi:26-75` `leds/compatible="gpio-leds"` | 6 个 LED：GPIO17/18/19/20/34/35，active-low；`color`/`function`；`linux,default-trigger` 分别为 `pon0-registration`（PONWRT 源）/`pon0-los`/`pon0-online`/`usbport`×2 |
| 复位键 | `an7581-nokia_xg-040g-md-common.dtsi:15-24` | GPIO0，KEY_RESTART |
| PWM | `an7581.dtsi:675-678` | `compatible="airoha,en7581-pwm"`；**无 PWM consumer 节点** |
| 风扇 / ADC / 电压 / PMIC / hwmon 芯片 | **无**（三份 PONWRT DTS 对 `fan|adc|ina2|pmic|voltage|hwmon` 检索 0 命中） | 本板无风扇、无电压/电流监测器件 |
| PoE | 无节点；官方 feature `!poe` | 不适用 |
| SFP 温度/I2C | 无 SFP/温度相关节点 | 不适用 |

### 3.2 实际 Boot #82 DTB 核验

Boot #82 FIT 的 fdt 成员（`/tmp/b82fit/board.dtb`）逐项确认：

- `thermal-zones/cpu-thermal` 存在（`thermal-sensors=<0x1a 0>`；trips 95 °C/120 °C）；
- `thermal-sensor@1efbd000`：`compatible="airoha,en7581-thermal"`、reg 0x1efbd000/0xd5c、IRQ 23、chip-scu phandle；
- `watchdog@1fbf0100`：`compatible="airoha,en7581-wdt"`、reg 0x38、bus clock；
- `leds/compatible="gpio-leds"`：6 个 led-0..led-5，GPIO17/18/19/20/34/35；**实际启动 DTB 的 default-trigger 为 `eth5-registration`/`eth5-los`/`eth5-online`**（与 PONWRT 源 DTS 的 `pon0-*` 命名不同，属 Boot 镜像对 PON netdev 名 `eth5` 的适配）；
- `pwm` 节点存在。

证据文件：`evidence/en7581/boot82_dtb_health_nodes.txt`、`evidence/en7581/boot82_board_dtb.sha256`。

### 3.3 驱动与配置

| 能力 | 驱动（PONWRT linux-6.18.60 树） | 关键行 | 内核配置（build151） |
|---|---|---|---|
| 温度 | `drivers/thermal/airoha_thermal.c` | compatible 表 `:818`；probe `:738`；`devm_thermal_of_zone_register` `:774`；`en7581_thermal_get_temp` `:372`；SCU/TADC 寄存器 `:29` 起 | `CONFIG_AIROHA_THERMAL=y`、`THERMAL=y`、`THERMAL_OF=y`、`CPU_THERMAL=y`；`CONFIG_THERMAL_HWMON` 未设（无 hwmon 镜像，但 thermal class 已足够） |
| 看门狗 | `drivers/watchdog/airoha_wdt.c` | `WDT_HEARTBEAT 24` `:43`；start `:54`（写 LOAD = timeout×freq）；stop `:68`；ping `:80`（写 RELOAD）；`max_timeout=2^32/freq` `:160`（注释：bus 300 MHz → 28 s）；注册 `:167`；compatible `:196` | `CONFIG_AIROHA_WATCHDOG=y`、`WATCHDOG_CORE=y`、`WATCHDOG_NOWAYOUT` 未设、`WATCHDOG_HANDLE_BOOT_ENABLED=y` |
| LED | `drivers/leds/leds-gpio.c`（标准） | 模块产物 `build151/drivers/leds/leds-gpio.ko` 存在 | `CONFIG_LEDS_GPIO=m`、`LEDS_CLASS=y`、`LEDS_TRIGGERS=y`、`LEDS_TRIGGER_DEFAULT_ON=y`、`LEDS_CLASS_MULTICOLOR=y` |
| PWM | `drivers/pwm/pwm-airoha.c` | compatible `:602` | 当前 initrd 未加载、无 consumer |
| 软看门狗回退 | `drivers/misc/roscompat/roscompat_watchdog.c` | minor 130 `:25`；misc_register `:181-182`；注释“A real watchdog driver may own 10:130 already.” `:181` | 内建 roscompat |

**运行时旁证**：

- 真机 Boot #82：`roscompat: soft watchdog not registered (-16)` → 真实 WDT 已占用 10:130（§2.2.6）。
- 真机 Boot #82 第 1231 行：`airoha-xpon 1fb64000.ethernet: PON LED triggers registered: eth5-registration, eth5-los, eth5-online`（PON 驱动在 56.85 s 注册 LED trigger，晚于 `ros.insmodpondelay=45`）。
- 真机 Boot #82 的 initrd（`cpio -it`，576 个 `.ko`）**不含 `leds-gpio.ko`**，`proc_modules.txt`（Boot #65）也未加载它 → 当前 GPIO LED classdev 不存在。

### 3.4 能力结论

- **温度**：SoC 内部 TADC 传感器 + thermal zone + 95/120 °C trips + CPU cooling，配置与 DTB 均在位；官方 sys2 可直接消费 `thermal_zone0/temp`（type `cpu-thermal`）。
- **看门狗**：真实 WDT 在 0x1fbf0100，24 s 默认超时、支持 magic close、nowayout 关闭；官方守护进程可喂。
- **LED**：DTS/DTB 声明了 6 个 GPIO LED 与 PON 触发器，但当前启动镜像缺 `leds-gpio.ko`，且官方 LED 服务受类名/板级配置约束。
- **电压/风扇/PoE/SFP 温度**：硬件不存在，NO-GO。

---

## 4. GO/NO-GO 判定与理由

### 4.1 温度 / `/system health`：GO（已满足，运行时待 Boot #83 确认）

- 官方消费证据：sys2 `FUN_0002b8ac` 扫描 `/sys/class/thermal`，仅接受 `cpu-thermal`/`soc-thermal`；`FUN_0002b77c` 按毫摄氏度读 `thermal_zoneN/temp`；`FUN_000273c0` 的 `cpu-temperature` 项以该值 > -273 为显示条件。
- 硬件证据：PONWRT `an7581.dtsi:305-331/649-655`；Boot #82 DTB 实际存在；`AIROHA_THERMAL=y`、`THERMAL_OF=y`。
- 因此无需新增模块；`/system health` 应显示 `cpu-temperature`（数值为 CPU 结温）。
- 未闭环：真机 sysfs 实读与 CLII 菜单显示未采集（本波禁止上板）。列入 Boot #83 验收项（D4）。

### 4.2 看门狗：GO（已满足），行为策略为用户决策 D1

- 官方消费证据：`nova/bin/watchdog` 默认使能，open `/dev/watchdog`、每 400 ms 1 字节 write + fsync、magic `'V'` 关闭；无设备时仅记录错误并继续。
- 硬件证据：`AIROHA_WATCHDOG=y` + DTB 节点 + 真机 soft watchdog `-EBUSY` 反证。
- 因此无需新增模块。
- **D1（用户决策）**：RAM-only 开发启动是否保留官方默认的硬件看门狗？保留 = 与官方一致，守护进程/内核挂死后 ≤24 s 复位（开发会话可能被打断）；屏蔽 = 偏离官方行为，需要显式机制（DT 禁用/启动期 disarm），本波未实现。

### 4.3 LED：分层判定

| 层 | 判定 | 理由 |
|---|---|---|
| L1 LED class 基础设施（6 个 GPIO LED） | **GAP（部署）** | DTS/DTB 声明齐全，`leds-gpio.ko` 存在但未进 Boot #82 initrd；需启动打包/模块加载表纳入（非本模块代码）。 |
| L2 PON 触发器 | **GO（已有）** | airoha-xpon 运行时注册 `eth5-registration/los/online`（Boot #82 日志 1231 行）；但注册时刻 56.85 s 晚于 led 服务启动，加载顺序需注意。 |
| L3 官方 LED 菜单/分组 | **GO（模块已交付）/ 配置与命名 NO-GO** | 官方 `led` 无条件加载 `ledgroup.ko`；本波已实现并通过 QEMU。官方 LED 菜单仍受 D2/D3 约束。 |

**D2（用户决策）**：是否把 `leds-gpio.ko` 加入启动加载表（推荐是；否则 LED 物理不可见，PHASEB 视觉验证无从谈起）。
**D3（用户决策）**：是否把 DTS LED 命名改为官方 `led` 服务可识别的名字（增加 `label = "led1"…` 等），并为 `system.x3` 增加 `xg-040g-md` 板级 LED 配置（数据文件扩展，S-8 允许但需结构分析与记录）。若不做，则官方 `/system leds` 菜单在本板保持不可用，仅保留内核触发器语义。

### 4.4 电压/电流/风扇/功率：NO-GO（硬件不具备）

- sys2 有条件消费 hwmon `in*_input`/`power0_*`/`pwm*`，但 PONWRT DTS 无 ADC/PMIC/hwmon/fan 节点，`/sys/class/hwmon` 无传感器；菜单项不会出现。
- 这是硬件边界，不是契约缺口；不实现任何伪传感器。

### 4.5 PoE / SFP 温度 / 交换芯片温度：N/A 或 NO-GO

- PoE：官方 feature `!poe`，无 DTS 节点，N/A。
- SFP 温度：本板无 SFP I2C/温度节点，NO-GO。
- 独立交换芯片/PHY 温度：EN7581 交换功能集成在 SoC 内，无独立温度源；`switch-temperature`/`phy-temperature` 项不出现，NO-GO（硬件不具备）。

---

## 5. 交付模块：`ledgroup.ko`（S-9 独立模块）

### 5.1 恢复依据（REA → 源码逐项对应）

| 官方行为（`ledgroup.ko` 5.6.3 arm64） | 恢复源码实现（`fwdfast_kmod/ledgroup/ledgroup.c`） |
|---|---|
| `init_module@0x101450`：4 组循环 | `LEDGROUP_GROUPS=4`，`ledgroup_init()` 循环注册 |
| 每组 `snprintf("group%u", id)` + `led_classdev_register_ext(NULL, &cdev, NULL)` | `ledgroup_register()`：`cdev_name`/`cdev.name`/`led_classdev_register_ext` |
| `cdev.max_brightness = 255`（字节写 ff + 3×00） | `cdev.max_brightness = 255` |
| `cdev.brightness_set = ledgroup_set`（cdev+0x20，5.6.3 的 brightness_set） | `cdev.brightness_set = ledgroup_set` |
| 每组件 8 个 trigger：`snprintf("group%u.%u")` + `led_trigger_register` | `LEDGROUP_TRIGGERS=8`，`trigger_name`/`triggers[i].name`/`led_trigger_register` |
| `ledgroup_set@0x100304`：统计 `led_cdevs` 非空槽数 N；槽 i 阈值 `i*255/N`；亮度 ≥ 阈值+1 → 255，否则 0；`led_trigger_event` | 同算法：`attached` 计数、`threshold=(index*255)/attached`、`brightness >= threshold+1 ? LED_FULL : LED_OFF` |
| 卸载：`led_trigger_unregister` ×8 + `led_classdev_unregister` | `ledgroup_unregister()` 同序 |

差异说明（仅 API 漂移，不改行为）：

- 5.6.3 `struct led_trigger` 尾部有 0x48 处的私有指针写入；该字段在 6.18 无对应且官方 `ledgroup_set` 从不读取，故不移植。
- 6.18 `led_trigger_event()` 内部改用 RCU 遍历并 `led_set_brightness()`；语义等价（对已挂 LED 设置亮度），回调仍使用非睡眠的 `brightness_set` 路径。
- 官方用固定内存偏移从 classdev 反推同类 trigger 数组；本实现用 `container_of()`，行为等价且不依赖结构体尺寸。

### 5.2 构建

- 目标内核：`kernel149/build151`（Boot #82 运行内核 6.18.60 #151）。
- 工具链：`/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl`（与内核 banner 的 `toolchain-15f71509c9` 完全一致；首次用错 `toolchain-0336f60730` 已重编）。
- 模块元数据：`name=ledgroup`、`vermagic=6.18.60 SMP mod_unload aarch64`、`license=GPL`、`depends=`（空）。
- 未定义符号：`led_classdev_register_ext`、`led_classdev_unregister`、`led_trigger_register`、`led_trigger_unregister`、`led_trigger_event`、`kmalloc_caches`、`__kmalloc_cache_noprof`、`kfree`、`snprintf`（全部为 6.18.60 内核导出符号）。
- `Module.symvers` 构建前后 0-diff（构建前备份 `/tmp/Module.symvers.health.bak2`）。
- 产物：`ledgroup.ko` 45,880 B，sha256 **`2b5f404e79ad1f4a02e710802d4c1bc87fea0f618fa9fff17ed5d0ad669a3223`**。

### 5.3 QEMU 验证（S-7 第 3 步）

- 环境：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`，内核 `build151/arch/arm64/boot/Image.gz`（6.18.60 #151），最小 initramfs（静态 aarch64 `health-init` + `ledgroup.ko`）。
- 方法：finit_module 加载 → 检查 4 个 group classdev → 检查 group0 的 8 个 trigger → 把 group0.0/group0.1 分别挂到 group1/group2 → 写 group0 亮度并读回 group1/group2 亮度 → 卸载/重载。
- 结果：**RESULT=PASS（0 failures）**，逐项：

| 测试 | 结果 |
|---|---|
| finit_module ledgroup.ko | PASS |
| `/sys/class/leds/group0..3` 存在 | PASS ×4 |
| group0/trigger 含 group0.0..group0.7 | PASS ×8 |
| 挂载 group0.0→group1、group0.1→group2 | PASS |
| 单槽亮度 200 → group1=255 | PASS |
| 双槽亮度 100 → slot0=255、slot1=0（阈值 0/127） | PASS |
| 双槽亮度 200 → 两槽均 255 | PASS |
| 亮度 0 → 两槽均 0 | PASS |
| delete_module → group0 消失 | PASS |
| 重新加载 → group0 恢复 | PASS |

- 证据：`evidence/module/qemu_ledgroup.log`、`evidence/module/init.c`、`evidence/module/build.log`。
- 限制：QEMU virt 无 EN7581 GPIO/DT LED，测试用 group classdev 自身作为触发器挂载目标验证扇出算法；真实 GPIO LED 链路由 leds-gpio/PON 触发器负责，属上板步骤。

### 5.4 部署/集成要求（未执行）

1. 将 `ledgroup.ko` 放入 initrd 的 6.18.60 模块视图，并加入启动加载列表（`ros.insmod` 数字别名方案或等价 modprobed 别名），使官方 `led` 服务调用 `loadMany("ledgroup.ko")` 前模块已就绪；官方服务对加载失败是容错的（不退出）。
2. 不得替换官方 `lib/modules/5.6.3/misc/ledgroup.ko`（官方二进制禁改）；使用我们的 6.18.60 版本，由 compat 模块加载层映射。
3. 与 `leds-gpio.ko`（D2）和 LED trigger 注册时序（PON 触发在 56.85 s 注册）一起安排加载顺序，否则 `groupN` 存在但无物理 LED 挂入。
4. 本波未上板、未 commit；源码在 `fwdfast_kmod/ledgroup/`，证据在 `pon_campaign/health_family_20261211/`。

---

## 6. 待用户裁定的设计决策

| ID | 决策 | 选项 | 影响 |
|---|---|---|---|
| D1 | RAM-only 开发启动是否保留 EN7581 硬件看门狗 | (a) 保留官方默认（守护进程 400 ms 喂狗，超时 24 s）；(b) 开发期 disarm/屏蔽 | (a) 与官方一致、保护系统，但开发会话可能因服务异常被复位；(b) 偏离官方，需要额外机制 |
| D2 | 是否把 `leds-gpio.ko` 加入启动加载表 | 是/否 | 否则 6 个 GPIO LED 无 classdev，PHASEB 视觉验证与官方 LED 菜单均无从谈起 |
| D3 | 是否扩展 LED DTS 命名与 `system.x3` 板级配置 | 增加 `label="led…"` + 新增 xg-040g-md 条目 / 仅保留内核触发器 | 决定官方 `/system leds` 菜单是否可用；`system.x3` 属数据文件扩展，S-8 允许但需结构分析与逐次记录 |
| D4 | Boot #83 是否加入健康族验收 | 读取 `/sys/class/thermal/thermal_zone0/{type,temp}`、`/system health` 输出、`/dev/watchdog` 真实节点确认 | 关闭温度 GO 的运行态证据缺口 |

---

## 7. 负结果与未决项（S-13 三件套）

| 编号 | 结论 | 检测方法 | 覆盖面 | 未覆盖面 |
|---|---|---|---|---|
| N1 | 本板 DTS 无电压/电流/风扇/ADC/PMIC/hwmon 芯片节点 | `grep -n 'fan\|adc\|ina2\|pmic\|voltage\|hwmon'` 于 PONWRT `an7581.dtsi`、XG common dtsi、an758x common dtsi | 三份 PONWRT XG 相关 DTS | 未遍历 PONWRT 全部 44 份 DTS；未读原理图；不排除 SoC 内不可由 sys2 消费的隐藏传感器 |
| N2 | 本板无 SFP 温度/I2C 温度源 | 同上检索 + Boot #82 DTB 节点枚举 | 启动 DTB 与 PONWRT DTS | 未在真机 I2C 总线上扫描未知器件 |
| N3 | PoE 不适用 | Boot #82 feature 列表 `!poe`；DTS 检索无 PoE 节点 | 启动镜像特性位 + DTS | 无 |
| N4 | 官方 `led` 服务枚举不到本板 6 个 LED | REA `FUN_0001d820` 过滤逻辑 + 6.18 `led_compose_name` 命名规则 + DTS 无 `label` | 静态全链路 | 未在真机加载 leds-gpio 后枚举 `/sys/class/leds` 实测 |
| N5 | `system.x3` 无 xg-040g-md/rb5009 板条目 | `grep -ac 'xg-040g'`/`'rb5009'` 于官方 `nova/etc/leds/system.x3` | 该官方数据文件 | X3 为二进制格式，未做字段级解析；不排除运行期由 sstore 生成板条目 |
| N6 | Boot #82 initrd 不含 `leds-gpio.ko` | `dumpimage -p 2` 提取 ramdisk + `cpio -it` 枚举 576 个 `.ko` | 该启动镜像 | 后续 Boot 镜像可能已变化；以各自镜像为准 |
| N7 | 健康 vtable `+0x2c` 槽（0x26550）未恢复 | REA `inspect-native-instruction` 可解码，但 Ghidra 无 procedure；`decompile ram:0x26550` 返回空 | 该地址与相邻指令 | Ghidra 未索引函数（ghidra-9996/10154 限制）；不影响 `cpu-temperature`（+0x44 已解析） |
| N8 | 喂狗周期精确单位未做秒表测量 | 代码常量 400 + nova 定时器毫秒换算证据（sys2 `(count/10)*100`、同二进制 60000） | 静态 REA + 行为日志 | 未做 pet #600（240 s）级运行态计数 |
| N9 | 无 `/dev/watchdog` 时官方行为仅静态确认 | REA `FUN_00013fcc` 失败分支 + `FUN_00014cac` 返回路径 | 官方二进制全路径 | 未在缺失 WDT 的真机环境运行官方守护进程复核 |

---

## 8. 证据索引与自校验

报告目录：`.../staging/wp12/pon_campaign/health_family_20261211/`

```
health_family_20261211.md                 本报告
SHA256SUMS                                全目录哈希（报告生成后计算）
evidence/consumers/                       官方消费者 REA 伪代码与字节证据
  watchdog_0x156bc.c  watchdog_0x13fcc.c  watchdog_0x13f78.c  watchdog_0x14cac.c  watchdog_0x13c50.c
  led_0x1e4bc.c  led_0x1d820.c  led_0x1c238.c  led_0x16c94.c  led_0x17b78.c  led_0x15b84.c  led_0x15c4c.c  led_0x15548.c
  sys2_0x22a38.c  sys2_0x2b8ac.c  sys2_0x2b77c.c  sys2_0x273c0.c  sys2_0x261bc.c  sys2_0x26280.c  sys2_0x2a9fc.c  sys2_0x26e20.c  sys2_0x2b460.c
  watchdog_magic_bytes.jsonl              REA read-bytes: 0x16328='S', 0x1632a='V', 0x168d4
  sys2_gdss_vtable.json                   REA read-bytes: 0x50aa4, 160 B
evidence/en7581/                          PONWRT DTS（file:line）、Boot #82 DTB、驱动、内核配置
  ponwrt_dts_nodes.txt
  boot82_dtb_health_nodes.txt
  boot82_board_dtb.sha256
  driver_refs.txt
  kernel_config.txt
evidence/module/                          交付模块与验证证据
  ledgroup.c  Makefile  init.c  ledgroup.ko  build.log  qemu_ledgroup.log
  rea_official_ledgroup/                  官方 ledgroup.ko 全量 REA 语料
evidence/artifacts/hashes.txt             官方产物/启动镜像/模块/工具链哈希
```

规范源码位置：`/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/ledgroup/`（`ledgroup.c`、`Makefile`、`init.c`、`ledgroup.ko`）。

关键哈希：

| 对象 | sha256 |
|---|---|
| `ledgroup.ko` | `2b5f404e79ad1f4a02e710802d4c1bc87fea0f618fa9fff17ed5d0ad669a3223` |
| `ledgroup.c` | `9cae6955d833eb6947f70367832739e0973773c94c09e96e51fed599a57d014c` |
| 官方 `ledgroup.ko` | `e96623f5dfa91bf65682df7c8d728770057829b81f077b92e518c50bf3ce3f03` |
| 官方 `sys2` | `9886fe6da4c0a6c43abdbadff29251f7ca91421f12c4a42921c74b9ad50a5038` |
| 官方 `watchdog` | `df034b9dc3f7a8682028b4f2499b5f5e57d005144ece1bd8f693c87808de125c` |
| 官方 `led` | `f51eeeb8ab5c7bdf8de084475f126510764dae5c93c81ecc2021e674d9f632e7` |
| Boot #82 DTB | `cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244` |

---

## 附录 A：消费者 → 内核接口矩阵

| 官方二进制 | 内核接口 | 消费方式 | REA 证据 |
|---|---|---|---|
| `nova/bin/sys2` | `/sys/class/thermal/thermal_zone%d/temp`、`/type` | 读；仅 `cpu-thermal`/`soc-thermal`；毫摄氏度/1000 | `FUN_0002b8ac`、`FUN_0002b77c` |
| `nova/bin/sys2` | `/sys/class/hwmon/hwmon%d/temp%d_input` | 读，取最大值 | `FUN_0002b77c`、`FUN_000261bc/26280` |
| `nova/bin/sys2` | `/sys/class/hwmon/.../in%d_input|min|max|label` | 读，电压/电流项条件显示 | `FUN_0002b460`、`FUN_00026e20`、vtable `+0x24` |
| `nova/bin/sys2` | `/sys/class/hwmon/.../power0_max|cap`、`pwm%d`、`pwm%d_enable`、`detect`、`external_temp`、`log_event` | 读/写（风扇控制） | `FUN_00026d74`、`FUN_00029060`、`FUN_00029134/291f8/29330/2943c` |
| `nova/bin/sys2` | `insmod misc/{stm8_fan,fan_i2c,simple_fan}.ko`、`hwmon/lm75.ko` | 条件加载（他板） | `FUN_00022a38` |
| `nova/bin/watchdog` | `/dev/watchdog` | open(O_WRONLY)、1B write + fsync 每 400 ms、`'V'` magic close | `FUN_00013fcc`、`FUN_00013f78`、`FUN_000156bc` |
| `nova/bin/watchdog` | `/proc/sys/kernel/softlockup_panic`、`hung_task_panic` | write | `FUN_00013fcc` |
| `nova/bin/mode` | `/dev/watchdog` | open、write、ioctl 0x5201、write、fsync、close | `FUN_00020444` |
| `nova/bin/led` | `/sys/class/leds/*/{trigger,brightness,max_brightness}` | 枚举/读/写 | `FUN_0001d820`、`FUN_0001c238` |
| `nova/bin/led` | `/sys/class/leds/group0/trigger` | 读 | `FUN_00016c94` |
| `nova/bin/led` | `/sys/firmware/devicetree/base/leds/` | stat（hard-config 检测） | `FUN_00016668` |
| `nova/bin/led` | 内核 LED trigger API | 经 `ledgroup.ko` 暴露 `groupN`/`groupN.M` | 官方 `ledgroup.ko` REA |
| `nova/bin/logmaker` | `/sys/class/hwmon` | 读 | 字符串 @0x13708 |

## 附录 B：EN7581 能力矩阵（PONWRT DTS 权威）

| 能力 | DTS file:line | 驱动 file:line | 内核配置 | Boot #82 DTB | 判定 |
|---|---|---|---|---|---|
| 温度传感器 | `an7581.dtsi:649-655` | `airoha_thermal.c:818,738,774,372` | `AIROHA_THERMAL=y`、`THERMAL_OF=y` | 有 | GO |
| 热区/降频 | `an7581.dtsi:305-331` | thermal core + CPU_THERMAL | `THERMAL=y`、`CPU_THERMAL=y` | 有 | GO |
| 看门狗 | `an7581.dtsi:392-397` | `airoha_wdt.c:43,54,68,80,160,167,196` | `AIROHA_WATCHDOG=y` | 有 | GO（D1） |
| GPIO LED ×6 | `an7581-nokia_xg-040g-md-common.dtsi:26-75` | `leds-gpio.c`（模块未加载） | `LEDS_GPIO=m` | 有节点 | GAP（D2） |
| PON LED triggers | DTB `linux,default-trigger` | airoha-xpon（运行时注册 eth5-*） | — | 运行时日志确认 | GO |
| PWM | `an7581.dtsi:675-678` | `pwm-airoha.c:602` | 未加载 | 有节点 | N/A（无 consumer） |
| 复位键 | `...common.dtsi:15-24` | gpio-keys | — | 有 | N/A（非健康族） |
| 风扇 | 无 | — | — | — | NO-GO |
| 电压/电流监测 | 无 | — | — | — | NO-GO |
| PoE | 无 | — | — | — | N/A |
| SFP 温度 | 无 | — | — | — | NO-GO |

## 附录 C：官方 `ledgroup.ko` REA 关键伪代码

`init_module@0x101450`（节选，Ghidra 变量名）：

```
param0 = &DAT_00100398;
lVar1 = 0;
do {
  param0_00 = param0 + 0x160;
  snprintf(param0, 8, "group%u", lVar1);
  *(char **)(param0 + 8) = param0;                 // cdev.name
  *(code **)(param0 + 0x28) = ledgroup_set;        // cdev.brightness_set
  led_classdev_register_ext(0, param0 + 8, 0);
  ...
  param4 = 0;
  pcVar2 = param0 + 0x1a8;
  do {
    snprintf(param0_00, 9, "group%u.%u", lVar1, param4);
    *(char **)pcVar2 = param0_00;                  // trigger.name
    *(char **)(pcVar2 + 0x48) = param0;            // 5.6.3 私有尾部字段
    led_trigger_register(pcVar2);
    param4++;
    pcVar2 += 0x50;
  } while (param4 != 8);
  lVar1++;
  param0 += 0x428;
} while (lVar1 != 4);
```

`ledgroup_set@0x100304`（算法）：

```
attached = 0;
for each of 8 slots: if (!list_empty(slot.led_cdevs)) attached++;
index = 0;
for each of 8 slots:
  if (list_empty(slot.led_cdevs)) continue;
  threshold = attached ? index*255/attached : 0;
  index++;
  led_trigger_event(slot, brightness >= threshold+1 ? 255 : 0);
```

## 附录 D：QEMU 验证日志（摘要）

```
HEALTH-QEMU: kernel=6.18.60
[    0.880979] ledgroup: loading out-of-tree module taints kernel.
PASS: finit_module ledgroup.ko
PASS: /sys/class/leds/group0 .. group3
PASS: group0.0 .. group0.7
PASS: attach group0.0 -> group1 / group0.1 -> group2
PASS: bar: slot0 on/off, slot1 on/off (brightness 100/200/0)
PASS: delete_module ledgroup / group0 removed / reload ledgroup
HEALTH-QEMU: RESULT=PASS (0 failures)
```
