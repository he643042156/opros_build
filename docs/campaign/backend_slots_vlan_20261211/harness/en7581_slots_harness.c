/* SPDX-License-Identifier: GPL-2.0 */
/*
 * Host harness for the backend_slots_vlan_20261211 slot logic.
 *
 * Compiles en7581_slots_logic.h with plain C types, so the same decision
 * code and VTU encoder the kernel module uses can be exercised without the
 * EN7581 GSW.  It is built both natively and as an aarch64 static binary
 * (run under qemu-aarch64 when available) to satisfy the QEMU prevalidation
 * rule for hardware-independent logic.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;

#include "en7581_slots_logic.h"

static int failures;

#define CHECK(cond, name)						\
	do {								\
		if (cond) {						\
			printf("PASS %s\n", name);			\
		} else {						\
			printf("FAIL %s\n", name);			\
			failures++;					\
		}							\
	} while (0)

static void test_bridge_decode(void)
{
	struct en7581_bridge_decoded d;

	d = en7581_bridge_decode(0);
	CHECK(!d.bridged && !d.igmp_snoop && !d.policy_update && !d.bond_gated,
	      "bridge all-zero");

	d = en7581_bridge_decode(0x00010000u);
	CHECK(d.bridged && !d.igmp_snoop && !d.policy_update, "bridge bit16");

	d = en7581_bridge_decode(0x00080000u);
	CHECK(d.igmp_snoop && !d.bridged, "bridge bit19 igmp");

	d = en7581_bridge_decode(0x00700000u);
	CHECK(d.policy_update && d.policy_bits == 7, "bridge policy 20..22");

	d = en7581_bridge_decode(0x00810000u);
	CHECK(d.bridged && d.bond_gated, "bridge bit23 bond gate");

	/* User-space FUN_00029078 shape: bits 21..23 only, bit16 clear. */
	d = en7581_bridge_decode(0x00e00000u);
	CHECK(!d.bridged && d.policy_update && d.bond_gated &&
	      d.policy_bits == 6, "bridge userspace shape");
}

static void test_vlan_unaware(void)
{
	CHECK(en7581_pvc_vlan_unaware() == 0x1c0u, "PVC VLAN-unaware value");
}

static void test_flush_vlan_args(void)
{
	/* arg = {start[11:0], end[23:12], bond[31:24]} */
	unsigned int arg = (0x1au << 24) | (0xabcu << 12) | 0x123u;

	CHECK(en7581_vlan_range_start(arg) == 0x123u, "vlan range start");
	CHECK(en7581_vlan_range_end(arg) == 0xabcu, "vlan range end");
	CHECK(en7581_msti_from_bond(arg >> 24) == 0x1au, "msti from bond");
	CHECK(en7581_msti_from_bond(0x100u) == 0, "msti mask 6 bits");
	CHECK(en7581_msti_from_bond(0x41u) == 1, "msti wrap 0x41 -> 1");
}

static void test_selftest_poke(void)
{
	CHECK(en7581_selftest_poke_valid(0x00000000u), "poke reg 0");
	CHECK(en7581_selftest_poke_valid(0x00007ffcu), "poke last word");
	CHECK(!en7581_selftest_poke_valid(0x00008000u), "poke past window");
	CHECK(!en7581_selftest_poke_valid(0x00010000u), "poke page field");
	CHECK(!en7581_selftest_poke_valid(0x01000000u), "poke reg field");
}

static void test_mac(void)
{
	static const u8 ok[6] = { 0x02, 0x00, 0x00, 0x00, 0x00, 0x01 };
	static const u8 mcast[6] = { 0x01, 0x00, 0x5e, 0x00, 0x00, 0x01 };
	static const u8 zero[6] = { 0, 0, 0, 0, 0, 0 };
	static const u8 local[6] = { 0x02, 0x00, 0x00, 0x00, 0x00, 0x00 };

	CHECK(en7581_mac_usable(ok), "mac unicast");
	CHECK(!en7581_mac_usable(mcast), "mac multicast rejected");
	CHECK(!en7581_mac_usable(zero), "mac zero rejected");
	CHECK(en7581_mac_usable(local), "mac locally-administered");
	CHECK(!en7581_mac_usable(NULL), "mac NULL rejected");
}

static void test_vtu_encoding(void)
{
	/* Same word gsw_vlan_update() builds for PORT_MEM(0x04), FID 1. */
	u32 want = EN7581_VTU_IVL_MAC | EN7581_VTU_VTAG_EN |
		   (0x04u << 16) | (1u << 1) | 1u;

	CHECK(en7581_vtu_vawd1(0x04, EN7581_VTU_FID_BRIDGED, true) == want,
	      "VAWD1 add word");
	CHECK(en7581_vtu_vawd1(0x04, 1, true) == 0x50040003u,
	      "VAWD1 literal 0x50040003");

	/* Egress tag 2 (tagged) for port 2: bits 5:4 => 0x20. */
	CHECK(en7581_vtu_vawd2_member(0xffffffffu, 2, 2) == 0xffffffefu,
	      "VAWD2 set tagged port2");
	/* Egress tag 0 (disabled) for port 0: clear bits 1:0. */
	CHECK(en7581_vtu_vawd2_member(0xffffffffu, 0, 0) == 0xfffffffcu,
	      "VAWD2 clear port0");
}

int main(void)
{
	printf("en7581_slots_harness: logic unit tests\n");
	test_bridge_decode();
	test_vlan_unaware();
	test_flush_vlan_args();
	test_selftest_poke();
	test_mac();
	test_vtu_encoding();
	if (failures) {
		printf("RESULT FAIL (%d)\n", failures);
		return 1;
	}
	printf("RESULT PASS\n");
	return 0;
}
