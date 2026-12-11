# 证据索引（XG040G-VLAN-ARM64-FIX）

| 结论 | 证据 |
|---|---|
| 首轮“arm64 无 sub4/5”为种子缺口 | rea/seeds_bridge2_gap.tsv；rea/gs_fn_286f4.json（0x286f4 sub=5-flag）；rea/query_timings_gapseed.tsv |
| sub2 生产者 0x29078 与 word 位布局 | rea/gs_fn_28608.json（同族 wrapper 0x28608）；rea/in_29078.json；rea/out_29078.json；报告 §2.1 |
| 通用 HW 对象 vtable 0x54ad4 / CPSS 0x553b4 | rea/va_fn_28640.json、va_fn_287b8.json、va_fn_2c860.json、va_fn_2c8e8.json、va_fn_2c948.json、va_fn_2f680.json；报告 §2.2 |
| clear/age/opts/stp 生产者 | rea/gs_fn_2878c.json、va_fn_287b8.json、va_fn_28640.json、gs_fn_28608.json |
| 引用/调用关系 | rea/in_*.json、rea/xr_*.json、rea/out_*.json |
| libumsg wrapper | rea/libumsg_ifreq.json、rea/libumsg_ifreq_in.json（记录 Ghidra 合函数限制） |
| net 守护进程 MTK 家族生产者候选 | rea/net_ops_vtable_notes.md、rea/net_inspect_1af1a0.err（超时记录） |
| 官方 arm64 参考后端 | 既有语料 work/pseudocode/lib__modules__5.6.3__drivers__net__{ath8327,marvell_amethyst,prestera_dx_mac,hk_eth,alder_eth}（报告 §4.2 引 REA 地址） |
| 环路拓扑证据 | 既有 boot84 证据 pon_campaign/boot84_20261211/evidence/transcripts/{b85_vl_phase,vlan_bridge_detail,b85_storm_dmesg2,b85_storm_switch}.txt 与 logs/b85_armed_serial.log（报告 §5.3） |
| 实现与构建 | patch/、build/ |
| harness | harness/ |
