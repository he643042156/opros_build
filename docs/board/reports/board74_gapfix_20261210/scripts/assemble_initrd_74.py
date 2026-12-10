#!/usr/bin/env python3
"""W-INTEG: assemble boot #74 gap-fix initrd from the boot #73 base.

- Replaces every recovered OOT module binary with the kernel-#150 rebuild.
- Replaces every in-tree module that exists in build150 at the same path.
- Adds the gap-fix modules (vendor + mainline) with official loader paths,
  flat aliases, and compact numeric /ros aliases used by ros.insmod*.
- Replaces the webfig JG three-piece with JG v18 when available.
- Test-only variant (--test) additionally embeds the QEMU spot-gate binaries.

Usage: assemble_initrd_74.py [--test] [--out PATH]
"""
import sys, os, hashlib, json

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/qemu")
from mkinitrd_k149 import parse, emit

C = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign"
B = C + "/gapfix_integ_20261210_work"
KOBJ = "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build150"
M = B + "/modules/ko"
BASE = B + "/initrd/initrd-boot73-base.cpio"
CHROOT = "ros/lib/modules/6.18.60/"
HOST = "lib/modules/6.18.60/"

# ---------------------------------------------------------------- module tables
# OOT modules already present in boot #73 (canonical chroot-relative path).
OOT_REPL = [
    ("packet_hook", "drivers/net/packet_hook.ko"),
    ("phy_helper", "drivers/net/phy_helper.ko"),
    ("switch", "drivers/net/switch.ko"),
    ("en7581_fp", "drivers/net/en7581_fp.ko"),
    ("imq", "drivers/net/imq.ko"),
    ("mpls_fp", "drivers/net/mpls_fp.ko"),
    ("vxlan2", "drivers/net/vxlan2.ko"),
    ("bridge2", "net/bridge/bridge2.ko"),
    ("bridge2_netfilter", "net/bridge/bridge2_netfilter.ko"),
    ("xt_misc", "net/netfilter/xt_misc.ko"),
    ("cls_linear", "net/sched/cls_linear.ko"),
    ("cls_fw", "net/sched/cls_fw.ko"),
    ("mesh", "misc/mesh.ko"),
    ("ovpn", "misc/ovpn.ko"),
    ("pppoefp", "misc/pppoefp.ko"),
    ("traffic_gen", "misc/traffic_gen.ko"),
    ("dot1x", "misc/dot1x.ko"),
    ("romon", "misc/romon.ko"),
    ("portinfo", "misc/portinfo.ko"),
    ("l2tp", "net/l2tp.ko"),
    ("unicl", "net/ipv4/unicl.ko"),
]
# OOT modules new in #74: (name, target rel, source basename, alias rels)
OOT_NEW = [
    ("sch_pcq", "net/sched/sch_pcq.ko", "sch_pcq.ko",
     ["kernel/net/sched/sch_pcq.ko"]),
    ("proto_agr", "net/sched/proto_agr.ko", "proto_agr.ko",
     ["kernel/net/sched/proto_agr.ko"]),
    ("sch_agr", "net/sched/sch_agr.ko", "sch_agr.ko",
     ["kernel/net/sched/sch_agr.ko"]),
    ("ipt_same", "net/ipv4/netfilter/ipt_same.ko", "ipt_same.ko",
     ["net/ipv4/netfilter/ipt_SAME.ko", "kernel/net/ipv4/netfilter/ipt_SAME.ko"]),
    ("xt_tarpit", "net/ipv4/netfilter/xt_tarpit.ko", "xt_tarpit.ko",
     ["net/ipv4/netfilter/ipt_TARPIT.ko", "kernel/net/ipv4/netfilter/ipt_TARPIT.ko"]),
    ("xt_tls", "net/netfilter/xt_tls.ko", "xt_tls.ko",
     ["kernel/net/netfilter/xt_tls.ko"]),
    ("xt_layer7", "net/netfilter/xt_layer7.ko", "xt_layer7.ko",
     ["kernel/net/netfilter/xt_layer7.ko"]),
    ("appmark", "misc/appmark.ko", "appmark.ko",
     ["kernel/misc/appmark.ko"]),
    ("pptp", "net/pptp.ko", "pptp.ko", ["kernel/net/pptp.ko"]),
    ("sstp", "misc/sstp.ko", "sstp.ko", ["kernel/misc/sstp.ko"]),
    ("nf_conntrack_rtsp", "kernel/net/netfilter/nf_conntrack_rtsp.ko",
     "nf_conntrack_rtsp.ko", ["net/netfilter/nf_conntrack_rtsp.ko"]),
    ("nf_nat_rtsp", "kernel/net/netfilter/nf_nat_rtsp.ko",
     "nf_nat_rtsp.ko", ["net/netfilter/nf_nat_rtsp.ko"]),
]
# Out-of-config modules absent from build150: rebuilt externally against #150.
EBT = "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/ebtbuild150/net/bridge/netfilter/"
PONFE = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/phaseb_20261207/baseline/frontend_src/"
PONXP = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/pon_xpon_src/"
SPECIAL = {}
for _n in ("ebtables", "ebtable_filter", "ebtable_nat", "ebt_802_3", "ebt_arp",
           "ebt_arpreply", "ebt_dnat", "ebt_ip", "ebt_ip6", "ebt_limit",
           "ebt_mark", "ebt_mark_m", "ebt_pkttype", "ebt_redirect",
           "ebt_snat", "ebt_stp", "ebt_vlan"):
    SPECIAL[_n + ".ko"] = EBT + _n + ".ko"
SPECIAL["airoha-pon-frontend-core.ko"] = PONFE + "airoha-pon-frontend-core.ko"
SPECIAL["airoha-en7572.ko"] = PONFE + "airoha-en7572.ko"
SPECIAL["airoha-paged-bosa.ko"] = PONFE + "airoha-paged-bosa.ko"
SPECIAL["airoha-xpon.ko"] = PONXP + "airoha-xpon.ko"

# Mainline modules new in #74: build150 rel -> target rel under CHROOT
IN_TREE_NEW = [
    ("crypto/sha1.ko", "kernel/crypto/sha1.ko",
     ["kernel/crypto/sha1_generic.ko", "crypto/sha1.ko", "crypto/sha1_generic.ko"]),
    ("net/netfilter/nf_conntrack_ftp.ko", "kernel/net/netfilter/nf_conntrack_ftp.ko", []),
    ("net/netfilter/nf_nat_ftp.ko", "kernel/net/netfilter/nf_nat_ftp.ko", []),
    ("net/netfilter/nf_conntrack_irc.ko", "kernel/net/netfilter/nf_conntrack_irc.ko", []),
    ("net/netfilter/nf_nat_irc.ko", "kernel/net/netfilter/nf_nat_irc.ko", []),
    ("net/netfilter/nf_conntrack_sip.ko", "kernel/net/netfilter/nf_conntrack_sip.ko", []),
    ("net/netfilter/nf_nat_sip.ko", "kernel/net/netfilter/nf_nat_sip.ko", []),
    ("net/netfilter/nf_conntrack_tftp.ko", "kernel/net/netfilter/nf_conntrack_tftp.ko", []),
    ("net/netfilter/nf_nat_tftp.ko", "kernel/net/netfilter/nf_nat_tftp.ko", []),
    ("net/netfilter/nf_conntrack_pptp.ko", "kernel/net/netfilter/nf_conntrack_pptp.ko", []),
    ("net/ipv4/netfilter/nf_nat_pptp.ko", "kernel/net/ipv4/netfilter/nf_nat_pptp.ko", []),
    ("net/netfilter/nf_conntrack_h323.ko", "kernel/net/netfilter/nf_conntrack_h323.ko", []),
    ("net/ipv4/netfilter/nf_nat_h323.ko", "kernel/net/ipv4/netfilter/nf_nat_h323.ko", []),
    ("net/netfilter/xt_REDIRECT.ko", "kernel/net/netfilter/xt_REDIRECT.ko", []),
    ("net/netfilter/xt_NETMAP.ko", "kernel/net/netfilter/xt_NETMAP.ko", []),
    ("net/netfilter/xt_connbytes.ko", "kernel/net/netfilter/xt_connbytes.ko", []),
    ("net/netfilter/xt_statistic.ko", "kernel/net/netfilter/xt_statistic.ko", []),
    ("net/netfilter/xt_string.ko", "kernel/net/netfilter/xt_string.ko", []),
    ("lib/ts_kmp.ko", "kernel/lib/ts_kmp.ko", []),
    ("lib/ts_bm.ko", "kernel/lib/ts_bm.ko", []),
    ("lib/ts_fsm.ko", "kernel/lib/ts_fsm.ko", []),
    ("net/sched/sch_sfq.ko", "kernel/net/sched/sch_sfq.ko",
     ["net/sched/sch_sfq.ko"]),
    ("net/sched/sch_red.ko", "kernel/net/sched/sch_red.ko",
     ["net/sched/sch_red.ko"]),
]
# Load-list order. (alias number, module name, target rel)
LOAD = [
    (1, "packet_hook", "drivers/net/packet_hook.ko"),
    (2, "phy_helper", "drivers/net/phy_helper.ko"),
    (3, "switch", "drivers/net/switch.ko"),
    (4, "bridge2", "net/bridge/bridge2.ko"),
    (5, "bridge2_netfilter", "net/bridge/bridge2_netfilter.ko"),
    (6, "nf_tables", "kernel/net/netfilter/nf_tables.ko"),
    (7, "xt_physdev", "kernel/net/netfilter/xt_physdev.ko"),
    (8, "xt_misc", "net/netfilter/xt_misc.ko"),
    (9, "ebtables", "kernel/net/bridge/netfilter/ebtables.ko"),
    (10, "ebtable_filter", "kernel/net/bridge/netfilter/ebtable_filter.ko"),
    (11, "ebtable_nat", "kernel/net/bridge/netfilter/ebtable_nat.ko"),
    (12, "air_en8811h", "kernel/drivers/net/phy/air_en8811h.ko"),
    (13, "en7581_fp", "drivers/net/en7581_fp.ko"),
    (14, "portinfo", "misc/portinfo.ko"),
    (15, "ipip", "kernel/net/ipv4/ipip.ko"),
    (16, "sha1", "kernel/crypto/sha1.ko"),
    (17, "slhc", "kernel/drivers/net/slip/slhc.ko"),
    (18, "ppp_generic", "kernel/drivers/net/ppp/ppp_generic.ko"),
    (19, "nf_conntrack_ftp", "kernel/net/netfilter/nf_conntrack_ftp.ko"),
    (20, "nf_nat_ftp", "kernel/net/netfilter/nf_nat_ftp.ko"),
    (21, "nf_conntrack_irc", "kernel/net/netfilter/nf_conntrack_irc.ko"),
    (22, "nf_nat_irc", "kernel/net/netfilter/nf_nat_irc.ko"),
    (23, "nf_conntrack_sip", "kernel/net/netfilter/nf_conntrack_sip.ko"),
    (24, "nf_nat_sip", "kernel/net/netfilter/nf_nat_sip.ko"),
    (25, "nf_conntrack_tftp", "kernel/net/netfilter/nf_conntrack_tftp.ko"),
    (26, "nf_nat_tftp", "kernel/net/netfilter/nf_nat_tftp.ko"),
    (27, "nf_conntrack_pptp", "kernel/net/netfilter/nf_conntrack_pptp.ko"),
    (28, "nf_nat_pptp", "kernel/net/ipv4/netfilter/nf_nat_pptp.ko"),
    (29, "nf_conntrack_h323", "kernel/net/netfilter/nf_conntrack_h323.ko"),
    (30, "nf_nat_h323", "kernel/net/ipv4/netfilter/nf_nat_h323.ko"),
    (31, "nf_conntrack_rtsp", "kernel/net/netfilter/nf_conntrack_rtsp.ko"),
    (32, "nf_nat_rtsp", "kernel/net/netfilter/nf_nat_rtsp.ko"),
    (33, "sit", "kernel/net/ipv6/sit.ko"),
    (34, "ip6_tunnel", "kernel/net/ipv6/ip6_tunnel.ko"),
    (35, "ip6_gre", "kernel/net/ipv6/ip6_gre.ko"),
    (36, "sch_htb", "kernel/net/sched/sch_htb.ko"),
    (37, "cls_linear", "net/sched/cls_linear.ko"),
    (38, "cls_fw", "net/sched/cls_fw.ko"),
    (39, "imq", "drivers/net/imq.ko"),
    (40, "pptp", "net/pptp.ko"),
    (41, "sstp", "misc/sstp.ko"),
    (42, "sch_pcq", "net/sched/sch_pcq.ko"),
    (43, "sch_sfq", "kernel/net/sched/sch_sfq.ko"),
    (44, "sch_red", "kernel/net/sched/sch_red.ko"),
    (45, "ts_kmp", "kernel/lib/ts_kmp.ko"),
    (46, "ts_bm", "kernel/lib/ts_bm.ko"),
    (47, "ts_fsm", "kernel/lib/ts_fsm.ko"),
    (48, "xt_REDIRECT", "kernel/net/netfilter/xt_REDIRECT.ko"),
    (49, "xt_NETMAP", "kernel/net/netfilter/xt_NETMAP.ko"),
    (50, "xt_connbytes", "kernel/net/netfilter/xt_connbytes.ko"),
    (51, "xt_statistic", "kernel/net/netfilter/xt_statistic.ko"),
    (52, "xt_string", "kernel/net/netfilter/xt_string.ko"),
    (53, "ipt_same", "net/ipv4/netfilter/ipt_same.ko"),
    (54, "xt_tarpit", "net/ipv4/netfilter/xt_tarpit.ko"),
    (55, "xt_tls", "net/netfilter/xt_tls.ko"),
    (56, "xt_layer7", "net/netfilter/xt_layer7.ko"),
    (57, "appmark", "misc/appmark.ko"),
    (58, "proto_agr", "net/sched/proto_agr.ko"),
    (59, "sch_agr", "net/sched/sch_agr.ko"),
    (60, "ros_prov", None),  # root /ros_prov.ko, alias -> /ros_prov.ko
]
EARLY_MAX = 32

TEST_FILES = [
    ("ros/qtest/appmark_test", C + "/gap_fix_20261210_work/G02/test/appmark_test"),
    ("ros/qtest/appmark_test32", C + "/gap_fix_20261210_work/G02/test/appmark_test32"),
    ("ros/qtest/pcqtest", C + "/gap_fix_20261210_work/G34/qemu/pcqtest"),
    ("ros/qtest/agr_smoke", C + "/gap_fix_20261210_work/G05/qemu/agr_smoke"),
    ("ros/qtest/g16_smoke", C + "/gap_fix_20261210_work/G16/qemu/g16_smoke"),
    ("ros/qtest/rhlp_test.ko", B + "/qemu-tests/rhlp_test.ko"),
    ("ros/qtest/l7test.ko", B + "/qemu-tests/l7test.ko"),
    ("ros/qtest/appmark_test_match.ko", B + "/qemu-tests/appmark_test_match.ko"),
]


def mkent(path, mode, data, ino):
    name = path.encode() + b"\0"
    fields = [ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name), 0]
    hdr = b"070701" + b"".join(("%08x" % f).encode() for f in fields)
    return {"hdr": hdr, "name": path, "data": data}


def main():
    test_mode = "--test" in sys.argv
    out = B + "/initrd/initrd-boot74-gapfix" + ("-test" if test_mode else "") + ".cpio"
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]

    base = open(BASE, "rb").read()
    entries, off = parse(base)
    tail = base[off:]
    trailer = entries[-1]
    entries = entries[:-1]
    byname = {e["name"]: e for e in entries}
    ino = [200000]
    added = []

    def add_parents(path):
        parts = path.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            d = "/".join(parts[:i])
            if d and d not in byname:
                e = mkent(d, 0o040755, b"", ino[0]); ino[0] += 1
                byname[d] = e
                added.append(e)

    def newent(path, mode, data):
        add_parents(path)
        e = mkent(path, mode, data, ino[0]); ino[0] += 1
        if path in byname:
            raise SystemExit("duplicate add: " + path)
        byname[path] = e
        added.append(e)
        return e

    def mode_of(e):
        try:
            return int(e["hdr"][14:22], 16)
        except ValueError:
            return 0

    def replace_if_real(path, data):
        e = byname.get(path)
        if e is not None and (mode_of(e) & 0o170000) == 0o100000:
            e["data"] = data
            return True
        return False

    def ensure_real(path, data, mode=0o100755):
        e = byname.get(path)
        if e is None:
            newent(path, mode, data)
            return "add"
        # replace data; convert symlink to regular file if needed
        e["data"] = data
        if e["hdr"][0:6] in (b"070701", b"070702"):
            # mode field bytes 14..22 in newc header
            e["hdr"] = e["hdr"][:14] + ("%08x" % mode).encode() + e["hdr"][22:]
        return "replace"

    def ensure_symlink(path, target):
        e = byname.get(path)
        if e is None:
            newent(path, 0o120777, target.encode())
            return "add"
        if e["hdr"][14:22] == b"00000000" or not (int(e["hdr"][14:22], 16) & 0o170000) == 0o120000:
            # replace non-symlink with symlink
            e["data"] = target.encode()
            e["hdr"] = e["hdr"][:14] + b"0000a1ff" + e["hdr"][22:]
            return "replace"
        e["data"] = target.encode()
        return "ok"

    manifest = {"replaced": {}, "added": {}, "load_early": "", "load_late": "",
                "test_mode": test_mode}

    # 1. OOT replacements (existing modules)
    for name, rel in OOT_REPL:
        src = M + "/" + ("portinfo_eth5.ko" if name == "portinfo" else name + ".ko")
        if not os.path.exists(src):
            raise SystemExit("missing OOT ko: " + src)
        data = open(src, "rb").read()
        h = hashlib.sha256(data).hexdigest()
        act1 = ensure_real(CHROOT + rel, data)
        act2 = replace_if_real(HOST + rel, data)
        manifest["replaced"][name] = {"rel": rel, "sha256": h, "size": len(data),
                                      "actions": [act1, act2]}
        # keep flat chroot alias pointing at rel
        bn = os.path.basename(rel)
        ensure_symlink(CHROOT + bn, bn if rel == bn else rel)
        ensure_symlink(HOST + bn, "/" + CHROOT + rel)
        ensure_symlink("ros/" + bn, "lib/modules/6.18.60/" + rel)

    # 2. root real modules
    for path, src in (("roscompat.ko", KOBJ + "/drivers/misc/roscompat/roscompat.ko"),
                      ("tun.ko", KOBJ + "/drivers/net/tun.ko")):
        if not os.path.exists(src):
            raise SystemExit("missing root ko: " + src)
        data = open(src, "rb").read()
        h = hashlib.sha256(data).hexdigest()
        acts = [ensure_real(path, data)]
        if path == "tun.ko":
            acts.append(ensure_real("ros/tun.ko", data))
        manifest["replaced"][path] = {"sha256": h, "size": len(data), "actions": acts}

    # 3a. special rebuilds (config-off / platform modules) by basename
    n_sp = 0
    sp_hits = {}
    for e in entries:
        if (mode_of(e) & 0o170000) != 0o100000:
            continue
        bn = os.path.basename(e["name"])
        src = SPECIAL.get(bn)
        if not src or "/bndl/" in e["name"]:
            continue
        if not os.path.exists(src):
            raise SystemExit("missing special ko: " + src)
        e["data"] = open(src, "rb").read()
        sp_hits.setdefault(bn, []).append(e["name"])
        n_sp += 1
    manifest["special_replaced"] = {"count": n_sp, "modules": sp_hits}

    # 3b. in-tree replacements: map any module-root path (with or without the
    # kernel/ install prefix) to the matching build150 artifact.
    n_it = 0
    unmapped = []
    for e in list(entries):
        n = e["name"]
        if (mode_of(e) & 0o170000) != 0o100000:
            continue
        if not n.endswith(".ko"):
            continue
        rel = None
        for pre in (CHROOT, HOST):
            if n.startswith(pre):
                rel = n[len(pre):]
                break
        if rel is None:
            continue
        cands = [rel]
        if rel.startswith("kernel/"):
            cands.append(rel[len("kernel/"):])
        bpath = None
        for c in cands:
            if os.path.exists(KOBJ + "/" + c):
                bpath = KOBJ + "/" + c
                break
        if bpath is None:
            unmapped.append(n)
            continue
        e["data"] = open(bpath, "rb").read()
        n_it += 1
    manifest["in_tree_replaced"] = n_it
    manifest["unmapped_in_tree"] = unmapped

    # 4. new OOT modules
    for name, rel, srcbn, aliases in OOT_NEW:
        src = M + "/" + srcbn
        if not os.path.exists(src):
            raise SystemExit("missing new OOT ko: " + src)
        data = open(src, "rb").read()
        h = hashlib.sha256(data).hexdigest()
        ensure_real(CHROOT + rel, data)
        ensure_symlink(CHROOT + os.path.basename(rel), rel)
        ensure_symlink(HOST + rel, "/" + CHROOT + rel)
        ensure_symlink(HOST + os.path.basename(rel), "/" + CHROOT + rel)
        ensure_symlink("ros/" + os.path.basename(rel), "lib/modules/6.18.60/" + rel)
        for a in aliases:
            ensure_symlink(HOST + a, "/" + CHROOT + rel)
            # relative alias under CHROOT
            tgt = os.path.relpath(rel, os.path.dirname(a)) if os.path.dirname(a) else rel
            ensure_symlink(CHROOT + a, tgt)
        manifest["added"][name] = {"rel": rel, "sha256": h, "size": len(data),
                                   "aliases": aliases}

    # 5. new in-tree modules
    for buildrel, rel, aliases in IN_TREE_NEW:
        src = KOBJ + "/" + buildrel
        if not os.path.exists(src):
            raise SystemExit("missing new in-tree ko: " + src)
        data = open(src, "rb").read()
        h = hashlib.sha256(data).hexdigest()
        ensure_real(CHROOT + rel, data)
        ensure_symlink(CHROOT + os.path.basename(rel), rel)
        ensure_symlink(HOST + rel, "/" + CHROOT + rel)
        ensure_symlink(HOST + os.path.basename(rel), "/" + CHROOT + rel)
        ensure_symlink("ros/" + os.path.basename(rel), "lib/modules/6.18.60/" + rel)
        aliases = list(aliases)
        if rel.startswith("kernel/"):
            aliases.append(rel[len("kernel/"):])
        for a in aliases:
            tgt = os.path.relpath(rel, os.path.dirname(a)) if os.path.dirname(a) else rel
            ensure_symlink(CHROOT + a, tgt)
            ensure_symlink(HOST + a, "/" + CHROOT + rel)
        manifest["added"]["mainline:" + buildrel] = {"rel": rel, "sha256": h,
                                                     "size": len(data), "aliases": aliases}

    # 6. ros_prov at root + alias
    src = M + "/ros_prov.ko"
    if not os.path.exists(src):
        raise SystemExit("missing ros_prov.ko")
    data = open(src, "rb").read()
    h = hashlib.sha256(data).hexdigest()
    ensure_real("ros_prov.ko", data)
    ensure_symlink("ros/ros_prov.ko", "/ros_prov.ko")
    manifest["added"]["ros_prov"] = {"rel": "ros_prov.ko", "sha256": h,
                                     "size": len(data), "aliases": []}

    # 7. numeric load-list aliases
    early, late = [], []
    order = []
    for num, name, rel in LOAD:
        # Extensionless aliases: U-Boot CONFIG_SYS_CBSIZE=1024 caps the whole
        # "setenv bootargs ..." console line; "/N" entries keep both lists small
        # enough (~229 B instead of ~409 B).  finit_module does not require a
        # .ko suffix.
        path = "/%d" % num
        if rel is None:
            target = "/ros_prov.ko"
        else:
            target = "lib/modules/6.18.60/" + rel
        ensure_symlink("ros/%d" % num, target)
        (early if num <= EARLY_MAX else late).append(path)
        order.append((num, name, rel or "ros_prov.ko", target))
    manifest["load_early"] = ",".join(early)
    manifest["load_late"] = ",".join(late)
    manifest["order"] = order
    mp = ["# boot74 ros.insmod alias map (numeric /ros/N -> module)"]
    for num, name, rel, target in order:
        mp.append("%d\t%s\t/%s" % (num, name, target))
    newent("ros/INSMOD_MAP.txt", 0o100644, ("\n".join(mp) + "\n").encode())

    # 8. modules.dep additions (best effort, informational for the official loader)
    dep_add = []
    deps = {
        "nf_nat_ftp": "nf_conntrack_ftp", "nf_nat_irc": "nf_conntrack_irc",
        "nf_nat_sip": "nf_conntrack_sip", "nf_nat_tftp": "nf_conntrack_tftp",
        "nf_nat_pptp": "nf_conntrack_pptp nf_conntrack_proto_gre",
        "nf_nat_h323": "nf_conntrack_h323",
        "nf_nat_rtsp": "nf_conntrack_rtsp",
        "sstp": "ppp_generic", "pptp": "ppp_generic",
        "ppp_generic": "slhc", "sch_agr": "", "proto_agr": "",
    }
    for e in entries:
        pass
    # (modules.dep is optional for explicit-path finit_module; not rewritten
    #  here to avoid disturbing the official module tree's dependency copies.)

    # 9. webfig JG v18 three-piece
    v18 = C + "/jg_v18"
    jg = None
    if os.path.isdir(v18):
        files = [f for f in os.listdir(v18) if f.startswith("roteros-") and f.endswith(".jg.gz")]
        if len(files) == 1:
            jg = files[0]
    if jg:
        data = open(os.path.join(v18, jg), "rb").read()
        h = hashlib.sha256(data).hexdigest()
        info = open(os.path.join(v18, "roteros.info"), "rb").read()
        ensure_real("ros/home/web/webfig/" + jg, data)
        ensure_real("ros/home/web/webfig/roteros.info", info)
        ensure_symlink("ros/home/web/webfig/roteros.jg.gz", jg)
        # drop stale v17 payload (leave old official JG untouched)
        for e in list(entries):
            if e["name"].startswith("ros/home/web/webfig/roteros-") and \
               e["name"].endswith(".jg.gz") and os.path.basename(e["name"]) != jg and \
               not e["name"].endswith("roteros.jg.gz"):
                entries.remove(e)
                byname.pop(e["name"], None)
        manifest["webfig"] = {"jg": jg, "sha256": h, "info_sha256": hashlib.sha256(info).hexdigest()}
    else:
        manifest["webfig"] = {"jg": None, "status": "JG_V18_NOT_FOUND"}

    # 10. QEMU test payload
    if test_mode:
        for path, src in TEST_FILES:
            if not os.path.exists(src):
                raise SystemExit("missing test payload: " + src)
            data = open(src, "rb").read()
            ensure_real(path, data)
        manifest["test_payload"] = [p for p, _ in TEST_FILES]

    # emit: entries (mutated) + added, then trailer
    outbuf = emit(entries + added + [trailer], tail)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "wb").write(outbuf)
    manifest["output"] = out
    manifest["sha256"] = hashlib.sha256(outbuf).hexdigest()
    manifest["size"] = len(outbuf)
    manifest["members"] = len(entries) + len(added) + 1
    mp = out + ".manifest.json"
    open(mp, "w").write(json.dumps(manifest, indent=1, sort_keys=True))
    print(json.dumps({k: manifest[k] for k in
                      ("output", "sha256", "size", "members", "load_early", "load_late")},
                     indent=1))
    print("early_len", len(manifest["load_early"]), "late_len", len(manifest["load_late"]))


if __name__ == "__main__":
    main()
