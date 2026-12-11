#!/usr/bin/env python3
"""Apply the backend_slots_vlan_20261211 backend changes.

Anchored string/line edits with a fail-closed check: every edit must find
its anchor exactly once.  Prints a unified diff of all changes; with
--apply writes the files (a .bak_backend_slots_vlan copy is made first).
"""
import difflib
import os
import shutil
import sys

TREE = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag"
APPLY = "--apply" in sys.argv

FP_H = os.path.join(TREE, "en7581_fp.h")
GSW_H = os.path.join(TREE, "en7581_gsw.h")
GSW_C = os.path.join(TREE, "en7581_gsw.c")
OPS_C = os.path.join(TREE, "en7581_switch_ops.c")

changed = {}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def replace_once(text, old, new, tag):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"anchor {tag}: expected 1 occurrence, found {n}")
    return text.replace(old, new, 1)


def insert_before_line(text, needle, block, tag):
    lines = text.splitlines(keepends=True)
    idx = [i for i, ln in enumerate(lines) if needle in ln]
    if len(idx) != 1:
        raise SystemExit(f"anchor {tag}: expected 1 line, found {len(idx)}")
    lines.insert(idx[0], block)
    return "".join(lines)


def insert_after_line(text, needle, block, tag):
    lines = text.splitlines(keepends=True)
    idx = [i for i, ln in enumerate(lines) if needle in ln]
    if len(idx) != 1:
        raise SystemExit(f"anchor {tag}: expected 1 line, found {len(idx)}")
    lines.insert(idx[0] + 1, block)
    return "".join(lines)


# ---------------------------------------------------------------- fp.h
t = load(FP_H)
block = """\t/*
\t * [A] Backend-slot state (backend_slots_vlan_20261211 wave).
\t * sw_mac is the last MAC accepted by type->set_mac_address();
\t * bridge_flags/igmp_snoop mirror the last type->set_bridge() word;
\t * vid_stid records flush_vlan() VID->MSTI assignments (the EN7581
\t * VTU has no SID field, see en7581_gsw_flush_vlan()).  Guarded by
\t * gsw_lock.
\t */
\tu8\t\t\tsw_mac[6];\t\t/* [A] switch MAC (software state) */
\tu32\t\t\tbridge_flags;\t\t/* [A] last set_bridge word */
\tu8\t\t\tvid_stid[4096];\t\t/* [A] VID -> MSTI assignment */
\tbool\t\t\tigmp_snoop;\t\t/* [A] bridge bit19 */

"""
t = insert_before_line(t, "napi_node;", block, "fp.h napi_node")
changed[FP_H] = t

# --------------------------------------------------------------- gsw.h
t = load(GSW_H)
block = """/* [A] backend_slots_vlan_20261211: +0x68/+0x98/+0xd0/+0x190 slots. */
int en7581_gsw_set_mac_address(struct switch_port *port, const u8 *addr);
int en7581_gsw_set_bridge(struct switch_mac *mac, u32 *bridge);
int en7581_gsw_flush_vlan(struct switch_mac *mac, u32 bond, u16 vid);
void en7581_gsw_self_test(struct switch_mac *mac, u32 flags, u32 reserved,
\t\t\t  u32 len, u32 data_low);
"""
t = insert_after_line(t, "int en7581_gsw_port_set_vlan_opts(struct switch_port *port, u32 flags);",
                      block, "gsw.h vlan_opts proto")
changed[GSW_H] = t

# --------------------------------------------------------------- gsw.c
t = load(GSW_C)
t = replace_once(t, '#include "en7581_gsw.h"\n',
                 '#include "en7581_gsw.h"\n#include "en7581_slots_logic.h"\n\n'
                 '/* The harness tests these pure helpers; keep them in sync with\n'
                 ' * the real register macros here (compile-time only). */\n'
                 'static_assert(EN7581_GSW_WINDOW_LIMIT == EN7581_GSW_REG_MAX + 4);\n'
                 'static_assert(EN7581_VTU_IVL_MAC == IVL_MAC);\n'
                 'static_assert(EN7581_VTU_VTAG_EN == VTAG_EN);\n'
                 'static_assert(EN7581_VTU_FID_BRIDGED == EN7581_GSW_FID_BRIDGED);\n'
                 'static_assert(EN7581_PVC_VLAN_UNAWARE ==\n'
                 '\t      (VLAN_ATTR(EN7581_GSW_VLAN_TRANSPARENT) |\n'
                 '\t       PVC_EG_TAG(EN7581_GSW_VLAN_EG_CONSISTENT) |\n'
                 '\t       EN7581_GSW_VLAN_ACC_ALL));\n'
                 'static_assert((0x04u << 16) == PORT_MEM(0x04));\n'
                 'static_assert((1u << 1) == FID(1));\n'
                 'static_assert((0x3u << 4) == ETAG_CTRL_P(2, 3));\n',
                 "gsw.c include")

old_add = """\t\tv1 = IVL_MAC | VTAG_EN | PORT_MEM(members) |
\t\t     FID(EN7581_GSW_FID_BRIDGED) | VLAN_VALID;
\t\tv2 &= ~ETAG_CTRL_P_MASK(port);
\t\tv2 |= ETAG_CTRL_P(port, egress);
"""
new_add = """\t\tv1 = en7581_vtu_vawd1(members, EN7581_GSW_FID_BRIDGED,
\t\t\t\t\t    true);
\t\tv2 = en7581_vtu_vawd2_member(v2, port, egress);
"""
t = replace_once(t, old_add, new_add, "gsw.c vlan add encode")

t = replace_once(t, "\t\tv2 &= ~ETAG_CTRL_P_MASK(port);\n",
                 "\t\tv2 = en7581_vtu_vawd2_member(v2, port, 0);\n",
                 "gsw.c vlan del encode")

slots = r"""
/* ---------------------------------------------- backend_slots_vlan slots */

/*
 * en7581_gsw_set_mac_address - type->set_mac_address (+0x68).
 *
 * Official reference: mv88e6xxx_set_mac_address (marvell_amethyst.ko REA
 * 0x100d88) is upstream mv88e6xxx_g2_set_switch_mac(): it writes the
 * chip-global six-byte MV88E6XXX_G2_SWITCH_MAC register one indexed byte at
 * a time and ignores the port id.  The EN7581 GSW has no switch- or
 * port-level MAC address register - the MT7531 register map stores MAC
 * addresses only in the ATU (MT7531 RM s2.4.1 "MAC Address Table"), and the
 * in-tree mt7530 driver exposes no MAC programming hook - so the slot
 * validates the address and keeps the requested value in backend state.
 * The frozen core updates the port net_device address itself right after
 * this call (switch_port_set_mac_address()).
 */
int en7581_gsw_set_mac_address(struct switch_port *port, const u8 *addr)
{
	struct en7581_fp *fp;
	unsigned long flags;

	if (!port)
		return -EINVAL;
	fp = gsw_fp_for_mac(port->mac);
	if (!fp)
		return -ENODEV;
	if (!en7581_mac_usable(addr))
		return -EADDRNOTAVAIL;

	spin_lock_irqsave(&fp->gsw_lock, flags);
	memcpy(fp->sw_mac, addr, ETH_ALEN);
	spin_unlock_irqrestore(&fp->gsw_lock, flags);

	pr_debug(EN7581_FP_NAME ": switch MAC %pM stored (GSW has no MAC register)\n",
		 addr);
	return 0;
}

/* Caller holds fp->gsw_lock.  mt7530_port_set_vlan_unaware() equivalent. */
static void gsw_port_vlan_unaware_locked(struct en7581_fp *fp, u8 id)
{
	struct en7581_gsw_port_state *st = &gsw_ports[id];

	st->pvid = 0;
	st->frame_types = EN7581_GSW_VLAN_ACC_ALL;
	st->vlan_filtering = false;

	gsw_rmw(fp, MT7530_PCR_P(id), PCR_PORT_VLAN_MASK,
		EN7581_GSW_PORT_MATRIX_MODE);
	gsw_rmw(fp, MT7530_PVC_P(id),
		VLAN_ATTR_MASK | PVC_EG_TAG_MASK | ACC_FRM_MASK,
		en7581_pvc_vlan_unaware());
	gsw_rmw(fp, MT7530_PPBV1_P(id), G0_PORT_VID_MASK, G0_PORT_VID_DEF);
}

/*
 * en7581_gsw_set_bridge - type->set_bridge (+0x98).
 *
 * Official reference: mv88e6xxx_set_bridge (REA 0x101e18).  The official
 * userspace (nova/bin/bridge2 FUN_00029078, called from FUN_0005132c and
 * FUN_00051388) sends one 32-bit bridge word through switch_ioctl 0x89fe
 * sub 2; the frozen core stores it in mac->bridge_id and calls this slot.
 * Official bit semantics, decoded from the Peridot body:
 *
 *   bit16  bridge attached; when clear Peridot resets the port VLAN
 *          context through its default-port helper.
 *   bit19  per-port IGMP/MLD snooping (port CTL0 0x400 write).
 *   bit20..22 6393X L2 policy pointer updates (the 01:80:C2 BPDU
 *          policy tables; not representable on this GSW).
 *   bit23  read by the frozen core to gate bond_add/bond_flush.
 *
 * EN7581 mapping: bit16 clear restores the VLAN-unaware port defaults
 * (PCR matrix mode, PVC transparent/consistent/accept-all, PVID 0, cached
 * PVID/frame types cleared).  Per-port VLAN-aware mode is driven separately
 * by 0x89fe sub 6 -> port_set_vlan_opts(), exactly as the official Marvell
 * backend uses port_8021q mode there; this slot must not invent a second
 * control.  The GSW has no IGMP-snoop enable bit (MDB entries are offloaded
 * by +0xd8 mdb_set/ATU) and no L2 policy table; bits19..22 are recorded in
 * fp->bridge_flags for the debug surface and have no register write.
 */
int en7581_gsw_set_bridge(struct switch_mac *mac, u32 *bridge)
{
	struct en7581_fp *fp = gsw_fp_for_mac(mac);
	struct en7581_bridge_decoded d;
	unsigned long flags;
	u32 b;
	u8 i;

	if (!fp || !bridge)
		return -EINVAL;

	b = *bridge;
	d = en7581_bridge_decode(b);

	spin_lock_irqsave(&fp->gsw_lock, flags);
	fp->bridge_flags = b;
	fp->igmp_snoop = d.igmp_snoop;

	if (!d.bridged) {
		for (i = 0; i < EN7581_GSW_NUM_PORTS; i++) {
			if (!(EN7581_GSW_USER_PMAP & BIT(i)))
				continue;
			gsw_port_vlan_unaware_locked(fp, i);
		}
	}
	spin_unlock_irqrestore(&fp->gsw_lock, flags);

	pr_debug(EN7581_FP_NAME
		 ": bridge flags %08x (bridged=%u igmp=%u policy=%u)\n",
		 b, d.bridged, d.igmp_snoop, d.policy_update);
	return 0;
}

/*
 * en7581_gsw_flush_vlan - type->flush_vlan (+0xd0).
 *
 * Official reference: mv88e6xxx_msti_set (REA 0x101b40).  It records the
 * VID -> MSTI byte in the FDB container and, when the VTU entry exists,
 * writes the six-bit SID (G1 VTU_SID) and commits it with VTU_LOAD_PURGE;
 * the switch_ioctl 0x89fe sub 7 range loop supplies {start,end,bond} and
 * calls this slot once per VID with bond = arg >> 24.
 *
 * The MT7531-family VTU has no SID/STU field: its per-port STP state is
 * indexed by FID in MT7530_SSP_P(), not by VLAN (MT7531 RM s2.4.2; FID is
 * three bits, so re-keying each VLAN to a private FID would also break the
 * bridged-FID ATU entries).  The backend therefore records the assignment
 * in fp->vid_stid[] for diagnostics and leaves the VTU entry on the bridged
 * FID.  No official userspace producer exists for sub 7 (see the campaign
 * report Part C), so this limitation is not reachable from the official
 * control plane.
 */
int en7581_gsw_flush_vlan(struct switch_mac *mac, u32 bond, u16 vid)
{
	struct en7581_fp *fp = gsw_fp_for_mac(mac);
	unsigned long flags;
	u8 stid;

	if (!fp)
		return -ENODEV;
	if (vid > 4094)
		return -EINVAL;

	stid = en7581_msti_from_bond(bond);

	spin_lock_irqsave(&fp->gsw_lock, flags);
	fp->vid_stid[vid] = stid;
	spin_unlock_irqrestore(&fp->gsw_lock, flags);

	pr_debug(EN7581_FP_NAME ": vid %u assigned to MSTI %u (recorded only)\n",
		 vid, stid);
	return 0;
}

/* One bounded register line for the self-test dump. */
static void gsw_selftest_reg(struct en7581_fp *fp, const char *tag, u32 reg)
{
	if (!gsw_valid_off(fp, reg))
		return;
	pr_info(EN7581_FP_NAME ": %s[%04x] = %08x\n", tag, reg,
		gsw_rd(fp, reg));
}

/*
 * en7581_gsw_self_test - type->self_test (+0x190).
 *
 * Official reference: mv88e6xxx_debug (REA 0x1035d8), reached from the
 * switch0 netdev ethtool .self_test through switch_self_test() with
 * (mac, test->flags, test->reserved, test->len, 0).
 *
 *   flags bit4  register poke: reserved selects the register, len is the
 *               write value; the official body reads, writes, reads again
 *               and prints both reads to dmesg.
 *   flags bit3  full diagnostic dump to dmesg.  The EN7581 dump below is
 *               bounded (per-port control registers plus a 16-entry VTU
 *               sample; complete ATU/VTU snapshots already exist on
 *               0x89FB/0x89FC and debugfs) instead of the Marvell 75-MIB /
 *               4K-table flood.
 *
 * The len != 0 write guard is a deliberate safety deviation from the
 * official unconditional write: ethtool passes len = number of test
 * results, and a zero-length request must not clear an arbitrary register.
 */
void en7581_gsw_self_test(struct switch_mac *mac, u32 flags, u32 reserved,
			  u32 len, u32 data_low)
{
	struct en7581_fp *fp = gsw_fp_for_mac(mac);
	unsigned long lflags;
	u32 i, shown;
	u16 vid;

	(void)data_low;	/* 6.18 UAPI has no fifth ethtool_test word */

	if (!fp)
		return;

	if (flags & BIT(4)) {
		u32 reg = reserved & 0xffff;

		if (en7581_selftest_poke_valid(reserved) &&
		    gsw_valid_off(fp, reg)) {
			spin_lock_irqsave(&fp->gsw_lock, lflags);
			pr_info(EN7581_FP_NAME ": rd reg %08x: %08x\n",
				reg, gsw_rd(fp, reg));
			if (len) {
				gsw_wr(fp, reg, len);
				pr_info(EN7581_FP_NAME ": wr reg %08x: %08x\n",
					reg, len);
				pr_info(EN7581_FP_NAME ": rd reg %08x: %08x\n",
					reg, gsw_rd(fp, reg));
			}
			spin_unlock_irqrestore(&fp->gsw_lock, lflags);
		} else {
			pr_info(EN7581_FP_NAME
				": self-test register poke out of range: %08x\n",
				reserved);
		}
	}

	if (flags & BIT(3)) {
		spin_lock_irqsave(&fp->gsw_lock, lflags);
		pr_info(EN7581_FP_NAME ": self-test dump, bridge flags %08x\n",
			fp->bridge_flags);
		for (i = 0; i < EN7581_GSW_NUM_PORTS; i++) {
			u32 pcr = gsw_rd(fp, MT7530_PCR_P(i));
			u32 pvc = gsw_rd(fp, MT7530_PVC_P(i));
			u32 pvid = gsw_rd(fp, MT7530_PPBV1_P(i));
			u32 ssp = gsw_rd(fp, MT7530_SSP_P(i));

			pr_info(EN7581_FP_NAME
				": port%u pcr=%08x pvc=%08x pvid=%08x ssp=%08x\n",
				i, pcr, pvc, pvid, ssp);
		}
		gsw_selftest_reg(fp, "mfc", MT753X_MFC);
		gsw_selftest_reg(fp, "vtcr", MT7530_VTCR);
		for (vid = 0, shown = 0; vid < 16 && shown < 16; vid++) {
			u32 v1;

			if (gsw_vlan_cmd(fp, EN7581_GSW_VTCR_RD_VID, vid))
				continue;
			v1 = gsw_rd(fp, MT7530_VAWD1);
			if (!(v1 & VLAN_VALID))
				continue;
			pr_info(EN7581_FP_NAME
				": vtu vid%u vawd1=%08x vawd2=%08x\n",
				vid, v1, gsw_rd(fp, MT7530_VAWD2));
			shown++;
		}
		spin_unlock_irqrestore(&fp->gsw_lock, lflags);
	}
}

"""
t = insert_before_line(t, "int en7581_gsw_fdb_set(struct switch_mac *mac, u32 port, u8 flags, void *fdb)",
                       slots, "gsw.c fdb_set")
changed[GSW_C] = t

# --------------------------------------------------------------- ops.c
t = load(OPS_C)
old_hdr = """ * Deliberate NULL slots (design section 7.2):
 *   set_isolation, set_mac_address, set_bridge (phase 1:
 *   membership reaches the chip through PCR/PVID ops), flush_vlan,
 *   self_test, ioctl, reserved_1a0, reserved_1a8.
 *   bond_flush/bond_add/bond_set_state are filled by C19 (below).
"""
new_hdr = """ * Slots filled by the backend_slots_vlan_20261211 wave (official
 * Peridot parity: marvell_amethyst.ko type 35 fills the same four):
 *   +0x068 set_mac_address   switch-wide MAC state (no GSW MAC register)
 *   +0x098 set_bridge        0x89fe sub 2 bridge word; bit16 detach resets
 *                            the port VLAN context
 *   +0x0d0 flush_vlan        0x89fe sub 7 VID->MSTI record (VTU has no SID)
 *   +0x190 self_test         ethtool register poke / bounded chip dump
 *
 * Deliberate NULL slots (design section 7.2 and official parity):
 *   set_isolation, ioctl, reserved_1a0, reserved_1a8.  Official Peridot
 *   also leaves set_isolation and ioctl NULL, so both stay NULL here.
 *   bond_flush/bond_add/bond_set_state are filled by C19 (below).
"""
t = replace_once(t, old_hdr, new_hdr, "ops.c header")

wrappers = """
/* ------------------------------------ backend_slots_vlan_20261211 slots */

static int en7581_ops_set_mac_address(struct switch_port *port,
				      const u8 *addr)
{
	return en7581_gsw_set_mac_address(port, addr);
}

static int en7581_ops_set_bridge(struct switch_mac *mac, u32 *bridge)
{
	return en7581_gsw_set_bridge(mac, bridge);
}

static int en7581_ops_flush_vlan(struct switch_mac *mac, u32 bond, u16 vid)
{
	return en7581_gsw_flush_vlan(mac, bond, vid);
}

static void en7581_ops_self_test(struct switch_mac *mac, u32 flags,
				 u32 reserved, u32 len, u32 data_low)
{
	en7581_gsw_self_test(mac, flags, reserved, len, data_low);
}
"""
t = insert_before_line(t, "/* ------------------------------------------------------------ lifecycle */",
                       wrappers, "ops.c wrappers")

t = replace_once(t, "\t.set_switched\t\t= en7581_ops_set_switched,\n",
                 "\t.set_switched\t\t= en7581_ops_set_switched,\n"
                 "\t.set_mac_address\t= en7581_ops_set_mac_address,\n"
                 "\t.set_bridge\t\t= en7581_ops_set_bridge,\n"
                 "\t.flush_vlan\t\t= en7581_ops_flush_vlan,\n"
                 "\t.self_test\t\t= en7581_ops_self_test,\n",
                 "ops.c initializer")

old_tail = """\t/*
\t * Deliberate NULL slots.  The design leaves these unset exactly as
\t * the vendor alder instance did; see the file header for the list.
\t * set_bridge is NULL in phase 1: bridge membership is applied
\t * through the PCR/PVID operations above.  fdb_get is implemented
\t * below (0x89FE sub 11); the vendor only wired that slot for its
\t * Marvell variants, so the ATU variant body is the Airoha ATU key
\t * probe described in en7581_gsw_fdb_get().
\t *
\t * The C1/C2/C4 slots named in the file header are NOT NULL any
\t * more and must not be listed here; only the slots above stay
\t * deliberate NULLs.
\t */
"""
new_tail = """\t/*
\t * Deliberate NULL slots, official-parity checked: set_isolation and
\t * ioctl are NULL in the official Peridot backend too
\t * (peridot_ops_coverage.tsv), and reserved_1a0/reserved_1a8 are the
\t * unclaimed netlink hooks (official Core dispatches there; every
\t * official backend leaves them NULL).  fdb_get is implemented below
\t * (0x89FE sub 11) as the Airoha ATU key probe.
\t */
"""
t = replace_once(t, old_tail, new_tail, "ops.c tail comment")
changed[OPS_C] = t

# ---------------------------------------------------------------- output
for path, new in changed.items():
    old = load(path)
    diff = difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                fromfile=path + ".orig",
                                tofile=path + ".new")
    sys.stdout.writelines(diff)
    if APPLY:
        shutil.copy2(path, path + ".bak_backend_slots_vlan")
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"WROTE {path}", file=sys.stderr)
print("OK anchors all matched" + (" and files written" if APPLY else
                                   " (dry run; pass --apply)"), file=sys.stderr)
