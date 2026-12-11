# net 守护进程 MediatekSwitchOps 证据注记（XG040G-VLAN-ARM64-FIX）

## 来源
- 二进制：/nova/bin/net（arm32，ET_EXEC，LOAD0 VA 0x10000）。
- REA 语料：work/pseudocode_user/nova__bin__net（decompile-all）。
- 表地址由 REA 伪代码 FUN_000927ec（SwitchFactory）给出：
  * MediatekSwitchOps 分支：`puVar3[0]=&PTR_FUN_001af1a0`，`ppuVar5=&PTR_LAB_001afa68`。
  * 选择谓词 FUN_00067f7c(type)：type ∈ {0x0e, 0x22, 0x27, 0x2d}。
  * 本板 en7581_fp 上报 variant=39(0x27)（dmesg: `switch0 id=51 variant=39 ports=3`）→ 命中 MediatekSwitchOps。
- 原始字节读取（结构交叉核对，REA 已定位表地址；ET_EXEC 映射 VA=0x10000+fileoff）：
  0x1af1a0: 00091bd8 00091bf8 000919c4 0001dce8 0001dce8 0008dc0c 00065e18
  0x1af1bc: 00066c14 00066c44 00066c70 0001dd00 0001dd48 00028b04 0008ebe4
  0x1af1d8: 0008dc38 0008dc64 00028a6c 00065e20 0001dd08 ...
  0x1afc98(generic fallback): 0008d9e4 0008d83c 0008de54 00032f94 0 0
- 状态：仅确认“net 也是 MTK 家族硬件配置的一个生产者候选”；其 VLAN/VTU 寄存器写面未逐条 REA（net 大二进制 Ghidra 默认 330 s 超时；本波 ops 表读取为数据面交叉核对）。不影响 en7581_fp 槽语义结论；列为后续面（S-13）。

## 与 bridge2 的关系
- bridge2 的 0x89fe 面见报告 §2；net 的 0x89fe 面（本波语料扫描）为 sub1/sub10 及 0x89f8/0x89f9 寄存器读写批、0x89f0/1/2/3/5/6/fa/fc 直接命令。
- net 的 SwitchFactory 与 bridge2 的 HW 对象类分派相互独立；本板两条用户态路径都可能触达冻结核。
