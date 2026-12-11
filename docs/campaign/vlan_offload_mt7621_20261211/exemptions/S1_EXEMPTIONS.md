# S-1 豁免记录 — XG040G-VLANOFFLOAD-MT7621

- 日期：2026-12-11
- 结论：**S-1 豁免 0 项；冻结 `switch.ko` 源码与二进制均未改动。**

## 判定依据

1. **obj_add 守卫**：官方 mmips `switch.ko::switch_port_obj_add`（REA 0x12bd4）为
   `if ((*(u32 *)(obj + 4) - 2) > 1) return 0xffffff86;`，只接受 obj id {2,3}；
   `PORT_VLAN(1)` 同样被拒。与冻结核心 `switch/switch_dev.c` 的 {2,3} 白名单逐位一致
   （arm64 官方为 `0xffffffa1`，错误码数值不同、拒绝语义相同）。
2. **ioctl 0x89fe 分派**：官方 mmips `switch_ioctl_89fe`（REA 0x1894c）case 2/4/5/7/9/11
   → `set_bridge`/`port_add_vlan`/`port_del_vlan`/`flush_vlan`/`set_aging`/`fdb_get`；
   冻结核心 `switch/switch_port.c:2103-2175` 已有同一分派，且 case 4/5 以 `port=NULL`
   与 `flags=arg>>24` 调用后端——正是本波后端实现所依赖的官方形态，无需修改。
3. **NETLINK-31**：官方 mmips `switch_netlink_rx`（REA 0x14d24）对非 4/5/6 类型调用
   `type+0xe0`（arm64 `+0x1a0`）；MTK 后端该槽为 NULL。冻结核心保持同一分派与 NULL
   后端槽，属于官方 parity，不需要 S-1。
4. **未触碰文件**：本波只修改 `modules/en7581_fp/*` 五个文件（见补丁
   `patches/01_en7581_fp_mt7621_vlan.patch`）；未写入 `modules/switch_work_c6/`，
   未重建/未替换任何 `switch.ko`。

## 备注

- 若未来要把 NETLINK-31 VLAN（type 0x202）或 switchdev `PORT_VLAN` 接通硬件，属于
  **超 official-parity** 的冻结核扩展，必须另立 S-1 豁免；本波不做。
- 本波对 `set_bridge` bit21（ACL/L2 policy）与 IGMP/MLD snooping 寄存器只做 REA 取证，
  未写后端代码，因此也不涉及 S-1。
