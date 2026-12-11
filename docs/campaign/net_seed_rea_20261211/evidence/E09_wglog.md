# E09 genl 家族：wireguard 与 wglog

## net 消费点
- `FUN_000d4398`（`functions/0xd4398.c` L20-33）：
  `local_2020=0x50010`（nlmsghdr.len=0x10, type=GENL_ID_CTRL?），`FUN_000cf990(&local_2024,3)`
  = CTRL_CMD_GETFAMILY，`FUN_000d0320(&local_2024,2,"wireguard")` = CTRL_ATTR_FAMILY_NAME；
  回复族 id 存入 `*param_2`。失败打印 `"message exchange error"`。
- `FUN_000dc5d4`（`0xdc5d4.c` L54-90）：
  `string::string(&local_3c,"wglog")` → `FUN_000d447c(...,"wglog",&local_3c)` 解析族；
  失败打印 `"error: could not get wglog generic netlink family"`；
  成功则 `socket(0x10,3,0x10)`（NETLINK_GENERIC）、`bind`、
  `setsockopt(fd,0x10e,1,...)`（NETLINK_ADD_MEMBERSHIP，组 1）、
  `nv::ThinRunner::addSocket(...FUN_000dc9d4...)`。

## 三方对照
| 件 | `wglog` 命中 | `wireguard` 族名 |
|---|---:|---|
| 官方厂商 `work/rootfs/lib/modules/5.6.3/kernel/drivers/net/wireguard/wireguard.ko` | 2 | 厂商 5.6.3 模块 |
| 我方 6.18 构建 `ros/lib/modules/6.18.60/kernel/drivers/net/wireguard/wireguard.ko` | 0 | 上游 `WG_GENL_NAME`（netlink.c:759） |
| 内核源码 `linux-6.18.60-151-src/drivers/net/wireguard/netlink.c` | 0（另见 .name=WG_GENL_NAME） | `wireguard` |
| config | — | `CONFIG_WIREGUARD=m` |

## 判定
- `wireguard`（配置）：上游提供，**COVERED（条件：模块已加载）**。
- `wglog`（日志）：厂商补丁族，我方无 → **GAP（日志面）**，不影响 WG 数据面。
- 附带：net 请求 `kernel/drivers/net/wireguard/wireguard.ko`；Boot #84 FIT 仅有
  `ros/lib/modules/6.18.60/kernel/drivers/net/wireguard/wireguard.ko`，无 lib 别名（观测 O1）。
