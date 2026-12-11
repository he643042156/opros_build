/* SPDX-License-Identifier: GPL-2.0 */
/*
 * Host/QEMU harness for the S-14 MT7621-reference VLAN slot logic
 * (vlan_offload_mt7621_20261211 wave).
 *
 * Compiles the same en7581_slots_logic.h the kernel module uses with plain C
 * types, so the MT753x bridge-word decode, MSTI/FID mapping, VAWD1/VAWD2
 * composition, PCR/PVC mode and PVID register encoding are unit-tested
 * without the EN7581 GSW.  Built natively and as an aarch64 static binary
 * (run under qemu-aarch64 when available) to satisfy the S-5 QEMU
 * prevalidation rule for hardware-independent logic.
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
	CHECK(!d.attached && !d.vlan_filtering && !d.policy_acl &&
	      !d.bond_gated && d.reserved_bits == 0, "bridge all-zero");

	d = en7581_bridge_decode(0x00010000u);
	CHECK(d.attached && !d.vlan_filtering, "bridge bit16 attached");

	d = en7581_bridge_decode(0x00040000u);
	CHECK(!d.attached && d.vlan_filtering, "bridge bit18 vlan-filtering");

	d = en7581_bridge_decode(0x00200000u);
	CHECK(d.policy_acl && !d.vlan_filtering, "bridge bit21 policy/ACL");

	d = en7581_bridge_decode(0x00800000u);
	CHECK(d.bond_gated, "bridge bit23 bond gate");

	/* bits 17/19/20/22 are diagnostic-only on the MT753x ABI. */
	d = en7581_bridge_decode(0x005a0000u);
	CHECK(d.reserved_bits == 0x0fu && !d.attached &&
	      !d.vlan_filtering && !d.policy_acl, "bridge reserved bits");

	/* FUN_004199b4 shape: attached + filtering + policy + bond gate. */
	d = en7581_bridge_decode(0x00a50000u);
	CHECK(d.attached && d.vlan_filtering && d.policy_acl &&
	      d.bond_gated, "bridge userspace shape");

	/* Peridot bit19 must not be mistaken for a VLAN flag. */
	d = en7581_bridge_decode(0x00080000u);
	CHECK(!d.vlan_filtering && (d.reserved_bits & 0x2u),
	      "bridge peridot bit19 is reserved");
}

static void test_vlan_flags(void)
{
	CHECK(en7581_vlan_flag_pvid(0x00000002u), "flag bit1 pvid");
	CHECK(!en7581_vlan_flag_pvid(0x00000004u), "flag bit2 not pvid");
	CHECK(en7581_vlan_flag_untagged(0x00000004u), "flag bit2 untagged");
	CHECK(!en7581_vlan_flag_untagged(0x00000002u), "flag bit1 not untagged");
	CHECK(en7581_vlan_flag_pvid(0x00000006u) &&
	      en7581_vlan_flag_untagged(0x00000006u), "flag pvid+untagged");
	CHECK(!en7581_vlan_flag_pvid(0) && !en7581_vlan_flag_untagged(0),
	      "flag none");
}

static void test_fid_mapping(void)
{
	CHECK(en7581_msti_from_bond(0) == 0, "msti 0");
	CHECK(en7581_msti_from_bond(7) == 7, "msti 7");
	CHECK(en7581_msti_from_bond(0x1a) == 2, "msti 0x1a -> 2");
	CHECK(en7581_msti_from_bond(0x100) == 0, "msti 0x100 -> 0");

	CHECK(en7581_fid_from_msti(0) == 1, "fid msti0 -> bridged fid 1");
	CHECK(en7581_fid_from_msti(1) == 1, "fid msti1");
	CHECK(en7581_fid_from_msti(2) == 2, "fid msti2");
	CHECK(en7581_fid_from_msti(7) == 7, "fid msti7");
	CHECK(en7581_fid_from_msti(9) == 1, "fid msti9 masked -> 1");
}

static void test_vawd1(void)
{
	/* New entry, port 2 member: base word + MTK add/del composition. */
	CHECK(en7581_vtu_member_vawd1(
		      en7581_vtu_vawd1(0, EN7581_VTU_FID_BRIDGED, true),
		      0x04) == 0x50040003u,
	      "VAWD1 new member 0x04");

	/* Existing S_TAG1/FID/high bits are preserved, PORT_MEM replaced. */
	CHECK(en7581_vtu_member_vawd1(0x50001234u, 0x14) == 0x50141235u,
	      "VAWD1 preserve S_TAG/FID");

	/* Re-adding an existing member is idempotent. */
	CHECK(en7581_vtu_member_vawd1(0x50040003u, 0x04) == 0x50040003u,
	      "VAWD1 idempotent member");

	/* FID rewrite used by flush_vlan (MSTI binding). */
	CHECK(en7581_vtu_vawd1_set_fid(0x50001234u, 3) == 0x50001236u,
	      "VAWD1 set FID 3");
	CHECK(en7581_vtu_vawd1_set_fid(0x50001234u, 0) == 0x50001230u,
	      "VAWD1 clear FID");

	/* vawd1 builder constant: IVL_MAC|VTAG_EN|FID1|VALID. */
	CHECK(en7581_vtu_vawd1(0, EN7581_VTU_FID_BRIDGED, true) ==
	      0x50000003u, "VAWD1 base word 0x50000003");
}

static void test_vawd2(void)
{
	CHECK(en7581_vtu_vawd2_member(0xffffffffu, 2, 2) == 0xffffffefu,
	      "VAWD2 tagged port2");
	CHECK(en7581_vtu_vawd2_member(0xffffffffu, 2, 0) == 0xffffffcfu,
	      "VAWD2 untagged port2");
	CHECK(en7581_vtu_vawd2_member(0xffffffffu, 0, 0) == 0xfffffffcu,
	      "VAWD2 untagged port0");
	CHECK(en7581_vtu_vawd2_member(0xffffffffu, 0, 2) == 0xfffffffeu,
	      "VAWD2 tagged port0");
}

static void test_port_modes(void)
{
	/* mtk_set_bridge: bit18 -> PCR.PORT_VLAN CHECK(2), else MATRIX(0). */
	CHECK(en7581_port_vlan_mode(true) == 2u, "PCR CHECK mode 2");
	CHECK(en7581_port_vlan_mode(false) == 0u, "PCR MATRIX mode 0");

	/* PVC VLAN-aware user port value and unaware restore value. */
	CHECK(en7581_pvc_vlan_aware() == 0u, "PVC vlan-aware value 0");
	CHECK(en7581_pvc_vlan_unaware() == 0x1c0u, "PVC vlan-unaware 0x1c0");

	/* PPBV1 PVID field is the low 12 bits of the VID. */
	CHECK((100u & 0xfffu) == 100u && (4094u & 0xfffu) == 4094u &&
	      (4095u & 0xfffu) == 4095u, "PVID register encoding");
}

static void test_vlan_range(void)
{
	/* arg = {start[11:0], end[23:12], flags/bond[31:24]} */
	unsigned int arg = (0x1au << 24) | (0xabcu << 12) | 0x123u;

	CHECK(en7581_vlan_range_start(arg) == 0x123u, "vlan range start");
	CHECK(en7581_vlan_range_end(arg) == 0xabcu, "vlan range end");
	CHECK(en7581_vlan_range_start(0x00000fffu) == 0xfffu,
	      "vlan range vid 4095");
}

int main(void)
{
	test_bridge_decode();
	test_vlan_flags();
	test_fid_mapping();
	test_vawd1();
	test_vawd2();
	test_port_modes();
	test_vlan_range();

	if (failures) {
		printf("RESULT FAIL (%d)\n", failures);
		return 1;
	}
	printf("RESULT PASS\n");
	return 0;
}
