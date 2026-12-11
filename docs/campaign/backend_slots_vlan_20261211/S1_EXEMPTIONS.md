# S-1 豁免记录 — XG040G-BACKEND-SLOTS-VLAN

- 日期：2026-12-11
- 范围：`backend_slots_vlan_20261211` 波次
- **结论：冻结 `switch.ko` 改动 0 项，S-1 豁免 0 项。**

## 1. 判定依据

Part B 要求：若官方 `switch.ko` 在 `PORT_VLAN`（或等效 VLAN offload 路径）上分派到后端 ops，则在 S-1 协议下修改我方冻结副本。REA 复核结果：

| 候选 | 官方行为 | 我方冻结副本 | 是否需要改 |
|---|---|---|---|
| switchdev `SWITCHDEV_OBJ_ID_PORT_VLAN` | `switch_port_obj_add`（符号 0x2100）只接受 obj id {2,3}（id=1 → `-EOPNOTSUPP` 0xffffffa1） | 同样只接受 {2,3} | 否 |
| NETLINK 31 VLAN 对象（net type 0x202） | `switch_netlink_rx`（0x4670）分派 `type+0x1a0`；官方 Peridot +0x1a0/+0x1a8 均 NULL → 不编程 | `sw_nl_input` 对 VLAN 类返回 `-EOPNOTSUPP`；后端 +0x1a0/+0x1a8 NULL | 否（二者均不触达硬件） |
| 私有 ioctl `0x89fe` sub2/4/5/7 | `switch_ioctl`（0x6ba0）分派 `+0x98/+0xb8/+0xc0/+0xd0` | **已有同一分派**（`switch_port.c` 2110-2165） | 否 |
| FDB/VLAN 合并 | FDB 事件带 VID 进 `fdb_set`，不编程 VLAN 过滤 | 同 | 否 |

因此本波只改 `en7581_fp` 后端（非冻结模块），不触发 S-1。

## 2. 未采用的候选（记录，不实施）

`sw_nl_input` 对 VLAN/FDB 类返回 `-EOPNOTSUPP` 应答，而官方 `switch_netlink_rx` 在 `type+0x1a0 == NULL` 时是静默跳过、不回错误。两者都不触达硬件；若 Boot #84 观测到 net 因该应答产生错误日志/行为差异，可另立 S-1 把 `sw_nl_input` 对齐为官方“NULL 即静默”的分派形状。本波不预改，避免无证据的冻结改动。

## 3. 豁免清单

（空）
