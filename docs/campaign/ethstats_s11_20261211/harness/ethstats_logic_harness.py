#!/usr/bin/env python3
# S-11 ethernet-stats logic harness (server-side, no kernel build needed).
#
# Validates the en7581_ethstats.c contract against:
#   1. the REA-derived RouterOS block layout (0x7e u64: 2 flags + 124 values;
#      net id = 0x44c + index; value at +0x10 + idx*8),
#   2. en7581_regs.h GDM register offsets,
#   3. the intended semantic mapping (idx -> GDM MIB register macro),
#   4. the frozen switch.ko 124-name table.
#
# It parses the real source files, so the checks follow the shipped code.
import json
import re
import sys

SRC = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_ethstats_s11"
REGS = SRC + "/en7581_regs.h"
STATS = SRC + "/en7581_ethstats.c"
DP = SRC + "/en7581_dp.c"

GDM_BASE = {1: 0x0500, 2: 0x1500, 3: 0x1100, 4: 0x2500}

fail = []


def check(cond, msg):
    if not cond:
        fail.append(msg)


def parse_regs():
    txt = open(REGS).read()
    macros = {}
    for m in re.finditer(r"#define\s+(REG_FE_GDM_[A-Z0-9_]+)\(_n\)\s+(.+)", txt):
        macros[m.group(1)] = m.group(2).strip()
    return macros


def eval_body(body, n):
    b = body.replace("(_n)", "(%d)" % n).replace("_n", "(%d)" % n)
    # resolve GDM_BASE(k) for a literal k
    def gb(m):
        return hex(GDM_BASE[int(m.group(1))])
    b = re.sub(r"GDM_BASE\((\d+)\)", gb, b)
    b = b.replace("/", "//")
    if not re.fullmatch(r"[0-9a-fx()+\-* /]+", b):
        raise ValueError("cannot evaluate %r" % body)
    return int(eval(b, {"__builtins__": {}}, {}))


def parse_stats():
    txt = open(STATS).read()
    num = int(re.search(r"#define EN7581_ETHSTATS_NUM\s+(0x[0-9a-fA-F]+|\d+)", txt).group(1), 0)
    names = re.findall(r'^\t"([^"]*)",$', txt, re.M)
    # table entries: one- or two-line initializers
    table = []
    for m in re.finditer(
            r"\{\s*(\d+),\s*GDM_REL\((REG_FE_GDM_[A-Z0-9_]+)\)"
            r"(?:,\s*(GDM_REL\((REG_FE_GDM_[A-Z0-9_]+)\)|GDM_NO_HI))?\s*\}",
            txt):
        idx = int(m.group(1))
        lo = m.group(2)
        hi = m.group(4) if m.group(3) and m.group(3) != "GDM_NO_HI" else None
        table.append({"idx": idx, "lo": lo, "hi": hi})
    return num, names, table


def expected_mapping():
    # Hardcoded semantic contract: RouterOS slot -> GDM MIB register.
    e = {}
    e[0] = "REG_FE_GDM_RX_ETH_BC_CNT"
    e[2] = "REG_FE_GDM_RX_ETH_MC_CNT"
    e[3] = "REG_FE_GDM_RX_ETH_CRC_ERR_CNT"
    e[5] = "REG_FE_GDM_RX_ETH_RUNT_CNT"
    e[6] = "REG_FE_GDM_RX_ETH_FRAG_CNT"
    e[7] = "REG_FE_GDM_RX_ETH_E64_CNT_L"
    e[8] = "REG_FE_GDM_RX_ETH_L64_CNT_L"
    e[9] = "REG_FE_GDM_RX_ETH_L127_CNT_L"
    e[10] = "REG_FE_GDM_RX_ETH_L255_CNT_L"
    e[11] = "REG_FE_GDM_RX_ETH_L511_CNT_L"
    e[12] = "REG_FE_GDM_RX_ETH_L1023_CNT_L"
    e[13] = "REG_FE_GDM_RX_ETH_LONG_CNT"
    e[15] = "REG_FE_GDM_RX_OVERFLOW_DROP_CNT"
    e[16] = "REG_FE_GDM_RX_OK_BYTE_CNT_L"
    e[17] = "REG_FE_GDM_TX_ETH_BC_CNT"
    e[19] = "REG_FE_GDM_TX_ETH_MC_CNT"
    e[21] = "REG_FE_GDM_TX_ETH_E64_CNT_L"
    e[22] = "REG_FE_GDM_TX_ETH_L64_CNT_L"
    e[23] = "REG_FE_GDM_TX_ETH_L127_CNT_L"
    e[24] = "REG_FE_GDM_TX_ETH_L255_CNT_L"
    e[25] = "REG_FE_GDM_TX_ETH_L511_CNT_L"
    e[26] = "REG_FE_GDM_TX_ETH_L1023_CNT_L"
    e[27] = "REG_FE_GDM_TX_ETH_LONG_CNT"
    e[29] = "REG_FE_GDM_TX_OK_BYTE_CNT_L"
    e[44] = "REG_FE_GDM_RX_OK_PKT_CNT_L"
    e[50] = "REG_FE_GDM_RX_ETH_JABBER_CNT"
    e[51] = "REG_FE_GDM_RX_ETH_DROP_CNT"
    e[52] = "REG_FE_GDM_TX_OK_PKT_CNT_L"
    e[55] = "REG_FE_GDM_TX_ETH_DROP_CNT"
    e[59] = "REG_FE_GDM_TX_ETH_RUNT_CNT"
    e[97] = "REG_FE_GDM_RX_ERROR_DROP_CNT"
    return e


def main():
    macros = parse_regs()
    num, names, table = parse_stats()

    # ---- 1. RouterOS contract constants -------------------------------
    check(num == 0x7e, "EN7581_ETHSTATS_NUM must be 0x7e, got %r" % num)
    check(len(names) == 124, "name table must have 124 entries, got %d" % len(names))

    # frozen switch.ko table identity (a copy in the module must match)
    sp = open("/home/free/xg-040g-md/fwdfast_rea/work/kernel149/modsrc/switch/switch_port.c").read()
    m = re.search(r"static const char \* const switch_stat_names\[\] = \{(.*?)\};", sp, re.S)
    ref = re.findall(r'"([^"]*)"', m.group(1))
    check(names == ref, "name table differs from switch.ko switch_stat_names")

    # ---- 2. table integrity -------------------------------------------
    check(len(table) == 31, "expected 31 GDM-fed slots, parsed %d" % len(table))
    idxs = [t["idx"] for t in table]
    check(len(idxs) == len(set(idxs)), "duplicate slot index in table")
    check(all(0 <= i < 124 for i in idxs), "slot index out of 0..123")

    exp = expected_mapping()
    got = {t["idx"]: t["lo"] for t in table}
    check(set(got) == set(exp),
          "slot set mismatch: missing=%s extra=%s" %
          (sorted(set(exp) - set(got)), sorted(set(got) - set(exp))))
    for i, mac in sorted(exp.items()):
        check(got.get(i) == mac,
              "slot %d: expected %s, source has %s" % (i, mac, got.get(i)))

    # ---- 3. macro offsets / 64-bit pairing ----------------------------
    for t in table:
        check(t["lo"] in macros, "macro %s missing in en7581_regs.h" % t["lo"])
        off_lo = eval_body(macros[t["lo"]], 1) - GDM_BASE[1]
        # the module reads at GDM_BASE(gdm) + offset; GDM base must cancel
        for gdm in (1, 2, 4):
            check(eval_body(macros[t["lo"]], gdm) - GDM_BASE[gdm] == off_lo,
                  "%s: offset differs for GDM%d" % (t["lo"], gdm))
        if t["hi"]:
            check(t["hi"] in macros, "macro %s missing" % t["hi"])
            off_hi = eval_body(macros[t["hi"]], 1) - GDM_BASE[1]
            # The GDM H word lives in the 0x280/0x2b8/0x2e8 high block,
            # not next to the L word: it must differ and stay in-range.
            check(off_hi != off_lo,
                  "%s/%s resolve to the same register" % (t["lo"], t["hi"]))
            check(0x200 < off_hi <= 0x2ff,
                  "%s high word offset %#x outside the GDM high block" %
                  (t["hi"], off_hi))
        else:
            off_hi = None
        t["off_lo"] = off_lo
        t["off_hi"] = off_hi

    # ---- 4. net FUN_00036914 simulation -------------------------------
    # Mock FE reads: 32-bit regs return off; H:L pairs return (0x10000+off)<<32|off.
    def mock32(off):
        return 0xA5A50000 + off

    def mock64(lo, hi):
        return (0xA5A50000 + hi) << 32 | (0xA5A50000 + lo)

    blk = {"flags": [0, 0], "value": [0] * 124}
    for t in table:
        v = mock64(t["off_lo"], t["off_hi"]) if t["hi"] else mock32(t["off_lo"])
        blk["value"][t["idx"]] = v
        blk["flags"][t["idx"] >> 6] |= 1 << (t["idx"] & 63)

    # kernel-side copy-out: data[0..1] flags, data[2+i] values
    data = [0] * 126
    data[0], data[1] = blk["flags"]
    data[2:] = blk["value"]
    check(len(data) * 8 == 0x3f0, "block size %d != 0x3f0" % (len(data) * 8))

    # net walk: id 0x44c+i valid iff flags bit i; value = data[2+i]
    net_vals = {}
    for i in range(124):
        if (data[i >> 6] >> (i & 63)) & 1:
            net_vals[0x44C + i] = data[2 + i]

    must = {0x44C: 0, 0x44E: 2, 0x44F: 3, 0x451: 5, 0x453: 7,
            0x45C: 16, 0x469: 29, 0x478: 44, 0x480: 52, 0x4AD: 97}
    for nid, i in must.items():
        check(nid in net_vals, "net id %#x (slot %d) is not valid" % (nid, i))
        want = blk["value"][i]
        check(net_vals.get(nid) == want,
              "net id %#x value mismatch" % nid)

    # untouched slots must stay invalid and absent from net
    for i in (1, 4, 14, 18, 20, 28, 30, 45, 61, 95):
        check(((data[i >> 6] >> (i & 63)) & 1) == 0,
              "slot %d must be invalid" % i)
        check(0x44C + i not in net_vals, "slot %d leaked to net" % i)

    # ---- 5. ethtool wiring --------------------------------------------
    dp = open(DP).read()
    for table_name, dev in (("en7581_dp_eth0_ethtool_ops", "eth0"),
                            ("en7581_dp_eth1_ethtool_ops", "eth1"),
                            ("en7581_dp_pon_ethtool_ops", "eth5")):
        m = re.search(table_name + r"\s*=\s*\{(.*?)\};", dp, re.S)
        check(m is not None, "%s not found" % table_name)
        body = m.group(1) if m else ""
        for cb in ("en7581_ethstats_get_sset_count",
                   "en7581_ethstats_get_strings",
                   "en7581_ethstats_get_stats"):
            check(cb in body, "%s missing %s" % (dev, cb))

    # ---- report -------------------------------------------------------
    out = {
        "status": "PASS" if not fail else "FAIL",
        "block_u64": len(data),
        "block_bytes": len(data) * 8,
        "valid_slots": len(table),
        "valid_bits": [i for i in range(124) if (data[i >> 6] >> (i & 63)) & 1],
        "net_ids_checked": sorted(net_vals),
        "failures": fail,
    }
    print(json.dumps(out, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())
