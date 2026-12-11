#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
# Arm64 VLAN replay wiring for en7581_fp (XG040G-VLAN-ARM64-FIX).
# Applies exact-match transforms to the authoritative module tree.
import io
import os
import sys

ROOT = "/home/free/xg-040g-md/fwdfast_rea/git/opros_dev/modules/en7581_fp"
LOGIC = os.path.join(ROOT, "en7581_slots_logic.h")
GSW = os.path.join(ROOT, "en7581_gsw.c")


def read(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def replace_once(text, old, new, tag):
    n = text.count(old)
    if n != 1:
        raise SystemExit("anchor %s matched %d times (expected 1)" % (tag, n))
    return text.replace(old, new)


logic = read(LOGIC)
gsw = read(GSW)

if "EN7581_VLAN_CACHE_MAX" in logic:
    raise SystemExit("logic header already patched")

logic_anchor = "#endif /* _EN7581_SLOTS_LOGIC_H */"
logic_add = r'''
/* ------------------------------------ arm64 VLAN request cache/replay */
/*
 * RouterOS 7.26beta7 arm64 REA (nova/bin/bridge2): FUN_000286f4 (vtable at
 * 0x54780) emits 0x89fe sub 5-flag VLAN range add/del and FUN_00028640
 * (vtable slot 0x54b00) emits sub 6 port VLAN options; FUN_00028694 emits
 * sub 8 and FUN_00028608 sub 1.  FUN_00029078 (set_bridge, 0x89fe sub 2) is
 * reached only through the HW-object slot invoked from "HW: switchEnable"
 * (FUN_0002d6b0).  The backend therefore keeps every port_add_vlan request
 * while vlan-filtering is off and applies them either when a set_bridge
 * bit18 word arrives or when the arm64 per-port sub 6 call carries
 * ingress-filtering (frozen core port->opts bit 7).
 */
#define EN7581_VLAN_CACHE_MAX		64
#define EN7581_PORT_OPTS_INGRESS	(1u << 7)

struct en7581_vlan_cache_entry {
	unsigned short	vid;
	unsigned short	mask;		/* PORT_MEM bits */
	unsigned short	egress2;	/* VAWD2: 2 bits/port */
};

static inline int
en7581_vlan_cache_find(const struct en7581_vlan_cache_entry *cache,
		       int count, unsigned short vid)
{
	int i;

	for (i = 0; i < count; i++)
		if (cache[i].vid == vid)
			return i;
	return -1;
}

/* Merge one add request.  Returns false only when the cache is full. */
static inline bool
en7581_vlan_cache_merge(struct en7581_vlan_cache_entry *cache, int *count,
			unsigned short vid, unsigned short add_mask,
			unsigned int egress)
{
	struct en7581_vlan_cache_entry *e;
	unsigned int port;
	int i;

	if (!vid)
		return false;
	i = en7581_vlan_cache_find(cache, *count, vid);
	if (i >= 0) {
		e = &cache[i];
	} else {
		if (*count >= EN7581_VLAN_CACHE_MAX)
			return false;
		e = &cache[(*count)++];
		e->vid = vid;
		e->mask = 0;
		e->egress2 = 0;
	}
	e->mask = (e->mask | add_mask) & 0xffu;
	for (port = 0; port < 8; port++) {
		if (add_mask & (1u << port))
			e->egress2 = en7581_vtu_vawd2_member(e->egress2, port,
							     egress);
	}
	return true;
}

static inline void
en7581_vlan_cache_remove(struct en7581_vlan_cache_entry *cache, int *count,
			 unsigned short vid, unsigned short del_mask)
{
	struct en7581_vlan_cache_entry *e;
	unsigned int port;
	int i;

	if (!vid)
		return;
	i = en7581_vlan_cache_find(cache, *count, vid);
	if (i < 0)
		return;
	e = &cache[i];
	e->mask = (e->mask & ~del_mask) & 0xffu;
	for (port = 0; port < 8; port++) {
		if (del_mask & (1u << port))
			e->egress2 = en7581_vtu_vawd2_member(e->egress2, port,
							     0);
	}
	if (!e->mask) {
		cache[i] = cache[*count - 1];
		(*count)--;
	}
}

/*
 * Arm64 trigger predicate: the synchronous per-port sub 6 call reports
 * ingress-filtering while the bridge is transitioning to vlan-filtering.
 * Require a programmed PVID and at least one cached VLAN so a stray option
 * update cannot flip an unprepared port into CHECK mode.
 */
static inline bool
en7581_arm64_filter_enable(unsigned int port_opts, unsigned int pvid,
			   bool already_filtering, int cache_count)
{
	return !already_filtering && (port_opts & EN7581_PORT_OPTS_INGRESS) &&
	       pvid && cache_count > 0;
}

''' + logic_anchor
logic = replace_once(logic, logic_anchor, logic_add, "logic-tail")

if "arm64_vlan_autoreplay" in gsw:
    raise SystemExit("gsw already patched")

state_anchor = '''static struct en7581_gsw_port_state gsw_ports[EN7581_GSW_PORTS];
'''
state_add = '''static struct en7581_gsw_port_state gsw_ports[EN7581_GSW_PORTS];

/*
 * Arm64 VLAN replay (XG040G-VLAN-ARM64-FIX).
 *
 * The arm64 bridge2 0x89fe surface was recovered with REA after seeding the
 * five functions Ghidra's first pass missed (0x28608/0x28640/0x286f4/
 * 0x28758/0x2878c).  It drives the same sub 2/3/4/5/6/8/9/10 ABI as the
 * mmips reference, but the set_bridge emitter (FUN_00029078) is only
 * reached through the HW-object slot called from "HW: switchEnable"
 * (FUN_0002d6b0); the per-port VLAN add/del and option calls are
 * synchronous.  Boot #84 proved that the set_bridge producer never reached
 * this backend (kprobe 0 hits, no inlining: en7581_ops_set_bridge is a
 * 20-byte bl wrapper), while sub 4 programmed PPBV1.  Keep membership
 * requests even while filtering is off and apply them from the synchronous
 * arm64 sub 6 ingress-filtering transition (port->opts bit 7) or from a
 * later set_bridge bit18 word.  Default on; module parameter is the
 * one-line rollback.
 */
static bool arm64_vlan_autoreplay = true;
module_param(arm64_vlan_autoreplay, bool, 0644);
MODULE_PARM_DESC(arm64_vlan_autoreplay,
	"replay cached VLAN membership when arm64 per-port filtering options enable vlan-filtering");
static struct en7581_vlan_cache_entry gsw_vlan_cache[EN7581_VLAN_CACHE_MAX];
static int gsw_vlan_cache_count;
'''
gsw = replace_once(gsw, state_anchor, state_add, "gsw-state")

helper_anchor = '''int en7581_gsw_port_set_vlan_opts(struct switch_port *port, u32 flags)
'''
helper_add = '''/* Caller holds fp->gsw_lock.  Enter the MT753x CHECK-mode filtering state
 * and replay every VLAN request cached while filtering was off. */
static void gsw_vlan_filtering_enable_locked(struct en7581_fp *fp)
{
	struct en7581_vlan_cache_entry *e;
	u32 v1;
	u8 i;
	int k;

	fp->vlan_filtering = true;
	for (i = 0; i < EN7581_GSW_NUM_PORTS; i++) {
		if (!(EN7581_GSW_USER_PMAP & BIT(i)))
			continue;
		gsw_ports[i].vlan_filtering = true;
		gsw_rmw(fp, MT7530_PCR_P(i), PCR_PORT_VLAN_MASK,
			en7581_port_vlan_mode(true));
		gsw_rmw(fp, MT7530_PVC_P(i),
			VLAN_ATTR_MASK | PVC_EG_TAG_MASK | ACC_FRM_MASK,
			en7581_pvc_vlan_aware());
	}

	/* Official VTCR write VID 0xfff (mtk_set_bridge bit18). */
	gsw_wr(fp, MT7530_VAWD1,
	       en7581_vtu_vawd1(BIT(EN7581_GSW_CPU_PORT),
				EN7581_VTU_FID_BRIDGED, true));
	gsw_wr(fp, MT7530_VAWD2, 0);
	gsw_vlan_cmd(fp, EN7581_GSW_VTCR_WR_VID, 0xfff);

	/* Replay the arm64 synchronous requests that were gated off while
	 * fp->vlan_filtering was false (mtk_port_add_vlan capability gate). */
	for (k = 0; k < gsw_vlan_cache_count; k++) {
		e = &gsw_vlan_cache[k];
		v1 = en7581_vtu_vawd1(0, EN7581_VTU_FID_BRIDGED, true);
		v1 = en7581_vtu_member_vawd1(v1, e->mask);
		gsw_wr(fp, MT7530_VAWD1, v1);
		gsw_wr(fp, MT7530_VAWD2, e->egress2);
		gsw_vlan_cmd(fp, EN7581_GSW_VTCR_WR_VID, e->vid);
	}
	udelay(50);
}

int en7581_gsw_port_set_vlan_opts(struct switch_port *port, u32 flags)
'''
gsw = replace_once(gsw, helper_anchor, helper_add, "helper-before-opts")

opts_old = '''	spin_lock_irqsave(&fp->gsw_lock, lflags);
	gsw_rmw(fp, MT7530_PVC_P(port->id & 0x7), ACC_FRM_MASK,
		gsw_acc_frm(st->frame_types));
	spin_unlock_irqrestore(&fp->gsw_lock, lflags);
'''
opts_new = '''	spin_lock_irqsave(&fp->gsw_lock, lflags);
	gsw_rmw(fp, MT7530_PVC_P(port->id & 0x7), ACC_FRM_MASK,
		gsw_acc_frm(st->frame_types));
	if (arm64_vlan_autoreplay &&
	    en7581_arm64_filter_enable(port->opts, st->pvid,
				       fp->vlan_filtering,
				       gsw_vlan_cache_count)) {
		gsw_vlan_filtering_enable_locked(fp);
		pr_info_ratelimited(EN7581_FP_NAME
			": arm64 replay: filtering enabled from port%u opts=%08x cache=%d\\n",
			port->id & 0x7, port->opts, gsw_vlan_cache_count);
	}
	spin_unlock_irqrestore(&fp->gsw_lock, lflags);
'''
gsw = replace_once(gsw, opts_old, opts_new, "opts-trigger")

add_anchor = '''	/* mtk_port_add_vlan gates the VTU update on the VLAN-filtering
	 * capability bit (REA 0x13714: mac+0x2e0a & 4); the PVID write below
	 * is outside that gate. */
'''
add_new = '''	/* Keep the request for the arm64 replay path even when the VTU
	 * write below is gated off. */
	if (!en7581_vlan_cache_merge(gsw_vlan_cache, &gsw_vlan_cache_count,
				     vid, mask & PORT_MEM_MASK, egress))
		pr_warn_ratelimited(EN7581_FP_NAME
			": VLAN %u cache full, request not replayed later\\n",
			vid);

	/* mtk_port_add_vlan gates the VTU update on the VLAN-filtering
	 * capability bit (REA 0x13714: mac+0x2e0a & 4); the PVID write below
	 * is outside that gate. */
'''
gsw = replace_once(gsw, add_anchor, add_new, "add-cache")

del_anchor = '''	spin_lock_irqsave(&fp->gsw_lock, lflags);
	ret = gsw_vlan_cmd(fp, EN7581_GSW_VTCR_RD_VID, vid);
'''
del_new = '''	spin_lock_irqsave(&fp->gsw_lock, lflags);
	en7581_vlan_cache_remove(gsw_vlan_cache, &gsw_vlan_cache_count, vid,
				 mask & PORT_MEM_MASK);
	ret = gsw_vlan_cmd(fp, EN7581_GSW_VTCR_RD_VID, vid);
'''
gsw = replace_once(gsw, del_anchor, del_new, "del-cache")

# set_bridge: replace the filtering branch body with the shared helper.
sb_old = '''	spin_lock_irqsave(&fp->gsw_lock, flags);
	fp->bridge_flags = b;
	fp->vlan_filtering = d.vlan_filtering;

	for (i = 0; i < EN7581_GSW_NUM_PORTS; i++) {
		if (!(EN7581_GSW_USER_PMAP & BIT(i)))
			continue;
		gsw_ports[i].vlan_filtering = d.vlan_filtering;
		if (d.vlan_filtering) {
			gsw_rmw(fp, MT7530_PCR_P(i), PCR_PORT_VLAN_MASK,
				en7581_port_vlan_mode(true));
			gsw_rmw(fp, MT7530_PVC_P(i),
				VLAN_ATTR_MASK | PVC_EG_TAG_MASK |
				ACC_FRM_MASK,
				en7581_pvc_vlan_aware());
		} else if (!d.attached) {
			/* Bridge word 0 (FUN_004196cc): the port leaves the
			 * bridge and returns to the standalone unaware
			 * defaults, including PVID/frame-type reset. */
			gsw_port_vlan_unaware_locked(fp, i);
		} else {
			gsw_rmw(fp, MT7530_PCR_P(i), PCR_PORT_VLAN_MASK,
				en7581_port_vlan_mode(false));
			gsw_rmw(fp, MT7530_PVC_P(i),
				VLAN_ATTR_MASK | PVC_EG_TAG_MASK |
				ACC_FRM_MASK,
				VLAN_ATTR(EN7581_GSW_VLAN_TRANSPARENT) |
				PVC_EG_TAG(EN7581_GSW_VLAN_EG_CONSISTENT) |
				EN7581_GSW_VLAN_ACC_ALL);
		}
	}

	if (d.vlan_filtering) {
		/*
		 * Official VTCR write VID 0xfff: VAWD1 carries the FID base
		 * and the CPU/port mask (0x50000001 low word in the vendor
		 * build), VAWD2 is zero.
		 */
		gsw_wr(fp, MT7530_VAWD1,
		       en7581_vtu_vawd1(BIT(EN7581_GSW_CPU_PORT),
					EN7581_VTU_FID_BRIDGED, true));
		gsw_wr(fp, MT7530_VAWD2, 0);
		gsw_vlan_cmd(fp, EN7581_GSW_VTCR_WR_VID, 0xfff);
		udelay(50);
	}
	spin_unlock_irqrestore(&fp->gsw_lock, flags);
'''
sb_new = '''	spin_lock_irqsave(&fp->gsw_lock, flags);
	fp->bridge_flags = b;

	if (d.vlan_filtering) {
		/*
		 * Official MTK bit18 sequence (PCR CHECK, PVC EG_TAG
		 * disabled, VTCR VID 0xfff); the helper additionally
		 * replays membership requests cached while filtering was
		 * off, covering the arm64 flow whose deferred replay never
		 * reached this backend (Boot #84: set_bridge kprobe 0).
		 */
		gsw_vlan_filtering_enable_locked(fp);
	} else {
		fp->vlan_filtering = false;
		for (i = 0; i < EN7581_GSW_NUM_PORTS; i++) {
			if (!(EN7581_GSW_USER_PMAP & BIT(i)))
				continue;
			gsw_ports[i].vlan_filtering = false;
			if (!d.attached) {
				/* Bridge word 0 (FUN_004196cc): the port
				 * leaves the bridge and returns to the
				 * standalone unaware defaults, including
				 * PVID/frame-type reset. */
				gsw_port_vlan_unaware_locked(fp, i);
			} else {
				gsw_rmw(fp, MT7530_PCR_P(i),
					PCR_PORT_VLAN_MASK,
					en7581_port_vlan_mode(false));
				gsw_rmw(fp, MT7530_PVC_P(i),
					VLAN_ATTR_MASK | PVC_EG_TAG_MASK |
					ACC_FRM_MASK,
					VLAN_ATTR(EN7581_GSW_VLAN_TRANSPARENT) |
					PVC_EG_TAG(EN7581_GSW_VLAN_EG_CONSISTENT) |
					EN7581_GSW_VLAN_ACC_ALL);
			}
		}
	}
	spin_unlock_irqrestore(&fp->gsw_lock, flags);
'''
gsw = replace_once(gsw, sb_old, sb_new, "set-bridge")

write(LOGIC, logic)
write(GSW, gsw)
print("patched OK")
