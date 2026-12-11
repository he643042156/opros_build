# MT7531 register-manual citations (vendor evidence, Windows corpus)

File: `E:/project/ipq_router/XG-040G-MD/fwdfast/work_wp12p3/mt7531_rm.txt`
(830-page MT7531 register manual text extraction; the project board's GSW
reports CREV 0x7530 = MT7530 class, and RouterOS's same-family backend is the
MediaTek mt753x driver).

| Topic | Citation (line anchor / section) | Fact used |
|---|---|---|
| Ingress port VLAN modes | §2.5.2 (around line 733; printed page 17) | 2'b00 Port Matrix, 2'b01 Fallback, 2'b10 Check, 2'b11 Security |
| VLAN membership resolution | §2.5.3 (around line 762; printed page 17) | Check mode: VID hit -> PORT_MEM in VLAN table; NotHit -> frame dropped (NOT PCR matrix) |
| Egress VLAN tag process | §2.5.4 (around line 810; printed page 18) | VTU hit -> EG_CON/EG_TAG in VLAN table (VAWD2) |
| VTCR 0x90 | line 3204 (printed page 49) | BUSY[31], IDX_INVLD[16], FUNC[15:12]: 0 read VLAN, 1 write VLAN, 2 invalidate, 3 valid; 4/5 ACL entry; 8/9 ACL mask; 10/11 ACL rule |
| VAWD1 0x94 / VAWD2 0x98 | lines 3270-3300 (printed page 49) | VLAN/ACL write data I/II |
| PVC 0x2010+p*0x100 | lines 5280-5350 (printed page 74) | EG_TAG[10:8]: 0 disabled, 1 consistent, 4 untagged, 5 swap, 6 tagged, 7 stack; VLAN_ATTR[7:6]: user/stack/translation/transparent; ACC_FRM[1:0] admit-all/tagged/untagged |
| PCR 0x2004+p*0x100 | lines 4852, 6080, 7325, 8518 (port pages) | PORT_VLAN[1:0] mode; PORT_MATRIX[23:16] |
| Port STP state (SSP) 0x2000+p*0x100 | vendor mtk_set_stp REA 0x10b40 + mt753x_regs.h | two-bit state per FID: bits [2*fid+1:2*fid]; MSTI <= 7 |
| IGMP/MLD snooping registers | ISC 0x18 line 1486; IMC 0x1C line 1557; per-port PIC at 0x2008+p*0x100, lines 5000/6214/7438/8653/9877/11109/12472 | The chip family DOES have IGMP/MLD snooping control registers (correcting the earlier "no equivalent register" limitation) |
| MT753x register map | mt753x_regs.h (E:/project/ipq_router/tmp/mt753x_src/) | VTCR 0x90/VAWD1 0x94/VAWD2 0x98; PORT_CTRL_REG(p,r)=0x2000+p*0x100+r; PCR 0x04, PIC 0x08, PVC 0x10, PPBV1 0x14; VAWD1 FID bits [3:1], PORT_MEM [23:16], VALID bit0; VAWD2 2-bit egress tag per port |

Negative/cross-check notes:
- The same-family official backend (`mediatek_switch.ko`) does NOT program the
  ISC/IMC/PIC snooping registers in `mtk_set_bridge`; its two live bridge-word
  bits are bit18 (VLAN filtering -> PCR/PVC/VTU) and bit21 (ACL/L2 policy
  entries 3..5).  Chip capability != RouterOS use, recorded as S-13 negative.
- The official `mtk_flush_vlan` (REA 0x10a7c) writes VAWD1 bits [3:1] (FID) and
  commits with VTCR FUNC=1; that is the MT753x "MSTI" binding.  The earlier
  slots-wave statement "VTU has no SID/STU field" is true for the Marvell
  Peridot model but does not describe MT753x: the FID is the STP database.
