# E15 RouterOS 统计块契约与 JG id 对照

## E15.1 块布局（net FUN_00036914 + switch.ko en7581_gsw_stat_block）

| 偏移 | 内容 | 说明 |
|---|---|---|
| +0x000 | flags[0] u64 | 第 0..63 槽有效位 |
| +0x008 | flags[1] u64 | 第 64..123 槽有效位（高 4 位无效） |
| +0x010 + i*8 | value[i] u64 | i = 0..123 |

块大小 = 2*8 + 124*8 = 0x3f0 = 1008 B = 126 u64。net 用
`ETHTOOL_GSSET_INFO(sset_mask=bit1)` 得到的计数必须等于 126，否则整块丢弃
（FUN_00036814 L38-52）。GSTATS 应答即 `[flags0, flags1, value0..value123]`。

## E15.2 net 消息 id = 0x44c + index（REA）

FUN_00036914: `nv::message::insert<nv::u64_array_id>(..., uVar7 + 0x44c)`,
`uVar7 = 0..0x7b`。因此 JG v18 的 Q44c..Q4c7 与 124 槽一一对应。

## E15.3 板载 JG v18（`a9871cdf…`，950,106 B 文本）抽样核对

| JG id | 索引 | JG 名称 | switch.ko 槽名 |
|---|---|---|---|
| Q44c | 0 | Rx Broadcast | rx broadcast |
| Q44e | 2 | Rx Multicast | rx multicast |
| Q44f | 3 | Rx FCS Error | rx fcs err |
| Q451 | 5 | Rx Too Short | rx too short |
| Q45c | 16 | Rx Bytes | rx byte |
| Q469 | 29 | Tx Bytes | tx byte |
| Q478 | 44 | Rx Packets | rx packet |
| Q480 | 52 | Tx Packets | tx packet |
| Q4ab | 95 | Rx Unicast | rx unicast |
| Q4ad | 97 | Rx Error Events | rx error events |

结论：net 的统计显示只依赖“接口 ethtool 126 值块 + flags 有效位”，
不依赖 switch 端口身份、也不依赖 0x89f8 寄存器地址公式。
