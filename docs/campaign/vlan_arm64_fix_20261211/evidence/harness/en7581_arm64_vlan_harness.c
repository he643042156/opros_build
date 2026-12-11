// SPDX-License-Identifier: GPL-2.0
/*
 * XG040G-VLAN-ARM64-FIX harness
 *
 * Replays the REA-derived arm64 bridge2 message sequence against the pure
 * logic helpers used by en7581_fp:
 *   1. 0x89fe sub 2 bridge word (FUN_00029078 bit layout, verified against
 *      the official arm64 ath8327_set_bridge consumer: bit16/18/21).
 *   2. 0x89fe sub 4/5 VLAN range (FUN_000286f4: flags<<24 | end<<12 | start).
 *   3. sub 4 while vlan-filtering=no  -> request cached, no VTU write.
 *   4. sub 6 ingress-filtering=yes    -> arm64 replay trigger.
 *   5. VTU VAWD1/VAWD2 words the replay writes for Boot #85's VID10/VID20.
 *
 * The same source is compiled for the host and for qemu-aarch64-static, so
 * the log must be byte-identical on both (S-5).
 */
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

#include "en7581_slots_logic.h"

#define EGRESS_UNTAG	0u
#define EGRESS_TAG	2u
#define USER_PMAP	0x1cu
#define CPU_PORT	6u

static int checks;
static int failures;

static void check(bool cond, const char *what)
{
	checks++;
	if (!cond) {
		failures++;
		printf("FAIL %s\n", what);
	} else {
		printf("PASS %s\n", what);
	}
}

/* FUN_00029078 (arm64) word composition, from the REA pseudocode. */
static unsigned int arm64_bridge_word(bool attached, bool filtering,
				      bool f28, bool f32, bool f84,
				      unsigned int aux23, unsigned int low16)
{
	unsigned int w = 1u << 16;	/* constant bit16 */

	(void)attached;			/* bit16 is set unconditionally */

	if (f28)
		w |= 1u << 17;		/* bridge+0x28 != 0 */
	if (filtering)
		w |= 1u << 18;		/* bridge+0x68: vlan-filtering */
	if (f32)
		w |= 1u << 19;		/* bridge+0x32 != 0 */
	if (f84)
		w |= 1u << 20;		/* bridge+0x84 != 0 */
	w |= (aux23 & 0x7u) << 21;	/* FUN_0004a928/FUN_00029054 bits */
	if (filtering)
		w |= low16 & 0xffffu;	/* low16 of *(u32 *)(bridge+0x80) */
	return w;
}

static unsigned int vtu_v1(unsigned int mask)
{
	return en7581_vtu_member_vawd1(
		en7581_vtu_vawd1(0, EN7581_VTU_FID_BRIDGED, true), mask);
}

int main(void)
{
	struct en7581_vlan_cache_entry cache[EN7581_VLAN_CACHE_MAX];
	struct en7581_bridge_decoded d;
	unsigned int arg, flags, w, v1, v2;
	int count = 0;
	int i;

	memset(cache, 0, sizeof(cache));

	/* ---- 1. arm64 set_bridge word ---- */
	w = arm64_bridge_word(true, true, false, false, false, 0, 0);
	d = en7581_bridge_decode(w);
	check(d.attached, "arm64 word bit16 attached");
	check(d.vlan_filtering, "arm64 word bit18 vlan-filtering");
	check(!d.policy_acl, "arm64 word bit21 policy clear by default");

	w = arm64_bridge_word(true, false, false, false, false, 0, 0);
	d = en7581_bridge_decode(w);
	check(!d.vlan_filtering,
	      "arm64 word filtering-off word does not set bit18");

	w = arm64_bridge_word(true, true, true, true, true, 3, 0x00a5);
	d = en7581_bridge_decode(w);
	check(d.vlan_filtering && d.attached,
	      "arm64 word full field composition decodes");
	check((w & 0xffffu) == 0x00a5,
	      "arm64 word keeps bridge+0x80 low16 (pvid hint)");
	check(d.policy_acl, "arm64 word bit21 policy from aux bits");

	/* ---- 2. arm64 VLAN range arg (sub 4 add, flags = pvid|untagged) ---- */
	arg = (6u << 24) | (20u << 12) | 10u;
	flags = arg >> 24;
	check(en7581_vlan_flag_pvid(flags), "sub4 flags bit1 pvid");
	check(en7581_vlan_flag_untagged(flags), "sub4 flags bit2 untagged");
	check(en7581_vlan_range_start(arg) == 10, "sub4 range start VID10");
	check(en7581_vlan_range_end(arg) == 20, "sub4 range end VID20");
	check(flags == 6u, "sub4 flags word is 6 (pvid|untagged)");

	/* ---- 3. Boot #85 requests cached while filtering is off ---- */
	check(en7581_vlan_cache_merge(cache, &count, 10, 1u << 2,
				      EGRESS_UNTAG),
	      "cache VID10 lan2 (port2)");
	check(en7581_vlan_cache_merge(cache, &count, 20, 1u << 3,
				      EGRESS_UNTAG),
	      "cache VID20 lan3 (port3)");
	check(count == 2, "cache holds two VLANs");
	check(en7581_vlan_cache_find(cache, count, 10) >= 0,
	      "cache finds VID10");
	check(en7581_vlan_cache_find(cache, count, 20) >= 0,
	      "cache finds VID20");

	/* A second request for VID10 from another port merges membership. */
	check(en7581_vlan_cache_merge(cache, &count, 10, 1u << 3, EGRESS_TAG),
	      "merge VID10 lan3 tagged");
	{
		int k = en7581_vlan_cache_find(cache, count, 10);

		check(k >= 0 && cache[k].mask == 0x0cu,
		      "VID10 member mask 0x0c after merge");
		check(k >= 0 && ((cache[k].egress2 >> 4) & 3u) == EGRESS_UNTAG,
		      "VID10 port2 egress untagged");
		check(k >= 0 && ((cache[k].egress2 >> 6) & 3u) == EGRESS_TAG,
		      "VID10 port3 egress tagged");
		v1 = vtu_v1(cache[k].mask);
		check(v1 == (EN7581_VTU_IVL_MAC | EN7581_VTU_VTAG_EN |
			     (0x0cu << 16) | (EN7581_VTU_FID_BRIDGED << 1) | 1u),
		      "replay VAWD1 VID10 members 0x0c");
		v2 = cache[k].egress2;
		check(v2 == (EGRESS_TAG << 6),
		      "replay VAWD2 VID10 tag/untag bits");
	}

	/* Undo the tagged merge; the state must return to Boot #85's view. */
	en7581_vlan_cache_remove(cache, &count, 10, 1u << 3);
	{
		int k = en7581_vlan_cache_find(cache, count, 10);

		check(k >= 0 && cache[k].mask == 0x04u,
		      "VID10 member mask back to port2");
		check(k >= 0 && (cache[k].egress2 & 0xccu) == 0,
		      "VID10 port3 egress bits cleared on del");
	}

	/* ---- 4. arm64 sub 6 trigger predicate ---- */
	check(en7581_arm64_filter_enable(EN7581_PORT_OPTS_INGRESS, 10, false, 2),
	      "trigger: ingress bit + pvid + cache while filtering off");
	check(!en7581_arm64_filter_enable(EN7581_PORT_OPTS_INGRESS, 10, true, 2),
	      "trigger blocked when filtering already on");
	check(!en7581_arm64_filter_enable(EN7581_PORT_OPTS_INGRESS, 0, false, 2),
	      "trigger blocked without pvid");
	check(!en7581_arm64_filter_enable(EN7581_PORT_OPTS_INGRESS, 10, false, 0),
	      "trigger blocked without cached VLANs");
	check(!en7581_arm64_filter_enable(0, 10, false, 2),
	      "trigger blocked without ingress-filtering bit");
	check(!en7581_arm64_filter_enable(EN7581_PORT_OPTS_INGRESS, 10, true, 0),
	      "trigger blocked in steady filtering state");

	/* ---- 5. master-form mask + per-port deletion ---- */
	{
		int before = count;
		unsigned int master_mask = USER_PMAP | (1u << CPU_PORT);

		check(en7581_vlan_cache_merge(cache, &count, 1, master_mask,
					      EGRESS_UNTAG),
		      "cache master-form VID1");
		i = en7581_vlan_cache_find(cache, count, 1);
		check(i >= 0 && cache[i].mask == master_mask,
		      "VID1 mask includes user ports and CPU");
		en7581_vlan_cache_remove(cache, &count, 1, 1u << 2);
		check(i >= 0 && cache[i].mask == (master_mask & ~(1u << 2)),
		      "VID1 port2 removal keeps other members");
		en7581_vlan_cache_remove(cache, &count, 1,
					 master_mask & ~(1u << 2));
		check(en7581_vlan_cache_find(cache, count, 1) < 0,
		      "VID1 entry dropped when last member leaves");
		check(count == before, "cache count restored after master tests");
	}

	/* ---- 6. cache capacity and invalid VID 0 ---- */
	{
		struct en7581_vlan_cache_entry big[EN7581_VLAN_CACHE_MAX];
		int n = 0;
		bool ok = true;

		memset(big, 0, sizeof(big));
		check(!en7581_vlan_cache_merge(big, &n, 0, 1u << 2,
					       EGRESS_UNTAG),
		      "VID0 is never cached");
		for (i = 0; i < EN7581_VLAN_CACHE_MAX; i++)
			ok &= en7581_vlan_cache_merge(big, &n,
						      (unsigned short)(100 + i),
						      1u << 2, EGRESS_UNTAG);
		check(ok && n == EN7581_VLAN_CACHE_MAX,
		      "cache accepts EN7581_VLAN_CACHE_MAX VLANs");
		check(!en7581_vlan_cache_merge(big, &n, 4094, 1u << 2,
					       EGRESS_UNTAG),
		      "cache rejects the 65th VLAN");
	}

	printf("checks=%d failures=%d\n", checks, failures);
	printf("RESULT %s\n", failures ? "FAIL" : "PASS");
	return failures ? 1 : 0;
}
