# EVIDENCE INDEX — XG040G-VLANOFFLOAD-MT7621

All analysis is server-side REA 6.10.1 + Ghidra 12.2.  Address convention:

- Relocatable kernel modules: Ghidra analysis address = ELF section VMA +
  0x10010 for `.text` (image base 0x10000, `.text` file offset 0x40);
  `.data` starts at analysis address 0x151f0 (file offset 0x5220).
- mmips user-space ELF (ET_EXEC): addresses are the ELF virtual addresses.

## REA evidence ids

| target | operation | evidence id |
|---|---|---|
| mediatek_switch.ko (sha 63fa1ef1...) | decompile-all, 112 functions | ev_3e223c61f076434b8d695dbe68dc1e0d93dfbcef764373cb2742eb5ecb0a7528 |
| mediatek_switch.ko `.data` 0x152d8 (id14 type) | read-bytes 128 | ev_b1279f49b45fcbd337f1849e1bd01d4764b26fc66fd28218acc708f5fbebfcbd |
| mediatek_switch.ko `.data` 0x151f0 (id51 type) | read-bytes 128 | ev_b2ccefa5c544888abbb94d5d339afc2a99a75c323ff8b4270484c42539b32460 |
| switch.ko mmips (sha fde800e4...) | decompile-all, 249 functions | ev_f729f10f325515a8d13fef90c449a2fec65c4aba434e1eca01e8cc2fa4a0763e |
| switch.ko `mtk_netlink_rx` 0x14d24 (seeded) | function analysis | ev_3b023ca689f4152dc3f0728545a10379c5a2e1c96291a40699f82192e476370d |
| nova/bin/bridge2 mmips (sha c9c09661...) | decompile-all | ev_b793983ac9f19bc1f7dec96b9f0d2bbfc422cac520a2d464261ded09ccabae48 |

Seeded decompile-all runs (function-entry seeds for code reached only through
data/vtables): `rea/mediatek_switch_seeded`, `rea/mediatek_switch_seeded2`,
`rea/switch_mmips_seeded`, `rea/bridge2_mmips` under
`/home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/`.

## Evidence files in this directory

| file | source | proves |
|---|---|---|
| 00_artifact.txt | download + unsquashfs | artifact provenance, exact version, module hashes |
| 01_mediatek_switch_type_slot_map.tsv | REA read-bytes of both type structs + relocation table | 47-slot table, id51/id14 values, arm64 offset cross-reference |
| mtk_0x11858.c | REA seeded decompile | `mtk_set_bridge`: bit18 VLAN filtering (PCR/PVC/VTU enable), bit21 ACL entries 3..5 |
| mtk_0x10a7c.c | REA seeded decompile | `mtk_flush_vlan`: VAWD1 FID = MSTI + VTCR write |
| mtk_0x13714.c | REA seeded decompile | `mtk_port_add_vlan`: VTU membership/egress + PVID (PPBV1) |
| mtk_0x139b8.c | REA seeded decompile | `mtk_port_del_vlan`: membership clear, entry invalidate, PVID untouched |
| mtk_0x10b40.c | REA seeded decompile | `mtk_set_stp`: per-FID SSP state, MSTI<=7 |
| mtk_0x113d8.c | REA seeded decompile | `mtk_port_set_vlan_opts` |
| mtk_0x10184.c | REA seeded decompile | FID/port-mask helper used by set_bridge |
| mtk_0x1114c.c, mtk_0x10fa0.c, mtk_0x11750.c, mtk_0x110d0.c | REA seeded decompile | ACL entry/mask/rule helper bodies used by set_bridge (`0x90` FUNC 5/9/11) |
| core_0x14d24.c | REA seeded decompile | `switch_netlink_rx`: type high-byte dispatch, slot +0xe0/+0xe4 (arm64 +0x1a0/+0x1a8) |
| core_0x12bd4.c / core_0x12b7c.c | REA seeded decompile | `switch_port_obj_add/del`: `(obj->id - 2) > 1` guard |
| core_0x1894c.c | REA seeded decompile | `switch_ioctl_89fe`: sub2/4/5/7/9/11 dispatch and slot offsets |
| core_0x10cbc.c, core_0x10fa0.c | REA seeded decompile | `switch_pre_start` / `switch_self_test` slot offset anchors (+0xa4/+0xa8/+0xb8, +0xd8) |
| bridge2user_0x4199b4.c, _0x4196cc.c | REA decompile | mmips `nova/bin/bridge2` builds/sends the set_bridge word via 0x89fe sub 2 |
| bridge2user_0x4195fc.c, _0x419688.c | REA decompile | mmips bridge2 sends 0x89fe sub 4/5 (VLAN range add/del) and sub 3 |
| bridge2user_0x432fe0.c | REA decompile | bridge config `+0x68` = vlan-filtering flag ("vlan-filtering is disabled" branch) |
| 06_mt7531_rm_citations.md | MT7531 RM text + mt753x_regs.h | chip-level register facts, including the IGMP/MLD snooping registers |
| 07_prior_corpus_crossrefs.md | project corpus | Boot #5/#12 observations, prior audits, documentation claims |

## Method notes / limitations

- The MIPS modules are relocatable ELF; Ghidra addresses are analysis
  coordinates, not load addresses (REA provider limitation, recorded in every
  evidence file).
- `mtk_netlink_rx` and the switchdev callbacks are reached only through
  runtime-filled function pointers; they were recovered with
  `REA_GHIDRA_SEED_FILE` function seeds.  Seeded analysis is a documented
  decode step, not a proof of runtime reachability by itself.
- Two argument sets invisible to the decompiler (0x89fe sub 4/5 fourth
  argument; set_bridge ACL call arguments) were cross-checked with objdump
  *after* REA, as permitted by R-07; the cross-check is called out in the
  report.
