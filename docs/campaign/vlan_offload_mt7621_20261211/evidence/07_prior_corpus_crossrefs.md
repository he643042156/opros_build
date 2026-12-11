# Prior-corpus cross references (XG040G-VLANOFFLOAD-MT7621)

These project documents are used as context/corroboration; they are NOT the
primary evidence of this wave (primary evidence is the mmips REA in the
sibling files).

| document | path | what it establishes |
|---|---|---|
| backend_slots_vlan_20261211.md | E:/project/ipq_router/XG-040G-MD/fwdfast/work_backend_slots_vlan_20261211/backend_slots_vlan_20261211.md | The wave this report corrects: it used the Marvell Peridot (RB5009, type 35) as the "official reference" and concluded an official-parity negative for bridge VLAN offload. Its Part B §2.1 row 1/2/3 and §9 limitation 2/3 are superseded by S-14 and this wave's MT7621 evidence. |
| wp12e_vtu_rea.md | E:/project/ipq_router/XG-040G-MD/fwdfast/doc/20261202_0128/rea/wp12e_vtu_rea.md | vendor alder/hk VLAN-op semantics (vid1 skip, PVID-only add); arm64 user-space static census found no 0x89FE sub4/5/6 producers; Boot #5 VTU/PCR/PPBV1 register observations (VID 1 PVID+untagged and tagged VID 100 were written); NETLINK-31 type 0x202 is net's VLAN path. |
| wp12at_bridge_vlan_offload_audit.md | E:/project/ipq_router/XG-040G-MD/fwdfast/fwdfast_kmod/realdevice_merge/staging/wp12/switch/wp12at_bridge_vlan_offload_audit.md | §7a/§7c: kernel switchdev attr/obj paths are rejected by the vendor core (same as ours); Boot #12 kprobe attributed every official en7581_gsw_port_add_vlan/del_vlan/set_vlan_opts call to comm=bridge2 via switch_port_ioctl -> switch_port_siocdevprivate -> dev_ifsioc -> dev_ioctl -> sock_ioctl; records the MikroTik documentation claim that MT7621/MT7531/EN7523 support bridge HW vlan-filtering since v7.1 (EN7581 not named). |
| MT7531 register manual | E:/project/ipq_router/XG-040G-MD/fwdfast/work_wp12p3/mt7531_rm.txt | chip register semantics (see 06_mt7531_rm_citations.md). |
| mt753x SDK driver | E:/project/ipq_router/tmp/mt753x_src/ | MT753x register macros and VLAN/PVID programming reference. |

Consequence for the verdict:

1. The slots-wave "official-parity negative" was based on (a) the wrong
   switch family (Marvell Peridot) and (b) an arm64-only user-space census.
   On the same-chip-family reference (RB750Gr3, mmips 7.26beta7),
   nova/bin/bridge2 DOES produce 0x89FE sub 2/4/5 and the mediatek backend
   implements set_bridge/port_add_vlan/port_del_vlan with real VTU/PCR/PVC/
   PVID writes.  The negative is therefore overturned for the private-ioctl
   VLAN path (S-14), while the switchdev PORT_VLAN rejection and the NULL
   NETLINK-31 backend hooks remain true on MT7621 as well.
2. Boot #5's live register observations (VID 1 PVID|UNTAGGED add and tagged
   non-PVID VID 100 add reaching the VTU) are consistent with the MTK backend
   semantics implemented by this wave, and inconsistent with the old
   alder-derived "vid1 skip / PVID-only" code that the backend carried.
3. The CLI 'H' hardware-offload flag is bridge2's per-port offload state.
   The project corpus records the MikroTik documentation claim for this chip
   family; the definitive same-device check is the Boot #84 board gate
   (H flag + VTU/PCR/PPBV1 dump + forwarding/counters negative control).
   No primary MikroTik documentation file was found under the corpus path
   named in the brief; the claim above is cited from the prior corpus audit,
   not from a first-party document handled by this wave.
