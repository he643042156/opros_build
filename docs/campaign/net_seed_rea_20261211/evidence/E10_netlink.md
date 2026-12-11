# E10 NETLINK 面逐项

## NETLINK-31（switch 控制面）
- net 表 T3 `0x1c4780..0x1c48e7`：11 条 `0x1c` 步长记录（ctor/0/0/dtor/inner1/inner2/thunk），
  由 `SwitchNetlink::start()`（F3：`FUN_0017d788`）注册；F3 波订阅类型
  0x108/0x202/0x203/0x205/0x206/0x207/0x300/0x800/0x801/0x803（事件通知，无计数器）。
- 我方 `kernel149/modsrc/switch/switch_nl.c`：
  - L56 `#define SW_NL_PROTO 31`；L412 `netlink_kernel_create(&init_net, 31, &cfg)`；
  - L247 `sw_nl_input()`；L68-95 `sw_nl_op/sw_nl_obj`（GET/SET/ADD/DEL/PORT/IFINDEX/EVENT）；
  - L367-390 `switch_netlink_multicast_ex(group,obj,...)`，唯一调用 `switch_dev.c:750` group=4；
  - 芯片类对象 `-EOPNOTSUPP`（文档化限制 A09/C-13；官方控制通道为 0x89F0..0x89FE ioctl）。
- 判定：CONTRACT-COVERED（文档化边界），非新缺口。

## NETLINK-27 / 29 / 12 / 0
| proto | 证据 | 我方 |
|---:|---|---|
| 27 | net `0x3b6b8.c:96`、`0x41dd0.c:349` `socket(0x10,3,0x1b)` | packet_hook `FP_NETLINK_PROTO 27`（packet_hook.h:29 → fwdfast.h:28） |
| 29 | net `0xc526c.c` `socket(0x10,3,0x1d)` + `ADDRLIST netlink` 串 | packet_hook `addrlist.c:46 FP_ADDRLIST_NETLINK 29`、`:607 netlink_kernel_create` |
| 12 | net `0xc2fb8.c:42` `nv::Netlink(p,0xc,0,…)` | 内核 nfnetlink（`NETFILTER_NETLINK=y`） |
| 0 | net `0x24cbc.c:201`、`0x5dd38.c:31`（groups 0x104） | 内核 rtnetlink |

## 附：协议 31 的“10 个 group 掩码”
net `bind` 的 nl_groups 值不是内核组位图语义的逐组生产者；厂商 switch.ko 也只广播 group 4
（本波复核 `switch.ko` 反编译 `0x1021a8.c:25 netlink_broadcast(...,param_1,...)` 与
`0x105b28.c:166/242 netlink_broadcast(...,4,...)`）。故为 A09/C-13 既有边界。
