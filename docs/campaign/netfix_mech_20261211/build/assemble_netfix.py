#!/usr/bin/env python3
"""XG040G-NETFIX-MECH initrd assembly (kernel #153 module set).

Official load-path mechanism (decided from evidence before implementing):
  * RouterOS services run chrooted into /ros (compat_init.c: chroot("/ros")
    before exec'ing /nova/bin/loader), so libumsg insmod()'s
    "/lib/modules/<uname.release>/<path>" resolves to
    "/ros/lib/modules/6.18.60/<path>" for /nova/bin/net.
  * Official rootfs ships real .ko files at the exact upstream paths under
    /lib/modules/5.6.3/ (sch_codel.ko, ebt_ip.ko, xt_tcpmss.ko, ...), has no
    /sbin/modprobe and no modprobe modules.dep; module selection is the net
    T2 path table (0x1d2cb0) + libumsg, not depmod.
  * Therefore the fix is exact-path placement in the loader namespace
    (ros/lib/modules/6.18.60/...), with the established root-namespace
    aliases (lib/modules/6.18.60/... -> /ros/...) added for pre-chroot
    consumers and belt-and-braces.  No modprobe, no depmod.
"""
import sys, os, hashlib

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/qemu")
from mkinitrd_k149 import parse, emit

W = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod"
V = W + "/realdevice_merge/staging/wp12/pon_campaign/netfix_mech_20261211"
K = "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build152"
FP = W + "/en7581_fp_netfix_build/en7581_fp.ko"

BASE = "/tmp/b84fit/initrd-boot84-vlanmfc.cpio"
OUT = V + "/initrd/initrd-netfix-k153.cpio"

BASE_SHA = "b26895c706f12da296b5bc024a8b494c565395ebd11a858d4ad775f06673d464"
EXPECT = {
    K + "/net/sched/sch_codel.ko":          "ed068090fd25bcd5e716f17c9f3f819e840c63ce832d7e8346119ffe82a1f298",
    K + "/net/netfilter/xt_tcpmss.ko":      "0705b02b5edd37d64caefa53daa80a5ca12637ca5d50d318bd7f1a1b51e791b0",
    K + "/net/netfilter/xt_helper.ko":      "bb1ef412a6e3bf064f330c49d7144f684da74d0459038025548ed2c375c8ca93",
    K + "/net/netfilter/xt_realm.ko":       "800d28be73625feeff98997667581c7688578c896d4c809f0ae5ac2904a8fbd2",
    K + "/net/ipv6/netfilter/ip6t_NPT.ko":  "df0833e8819a45f6edb1a4bacbd83d108b76b93561d49e54c078c3a8101d200a",
    FP:                                     "6f9c859f92d5cdc8037926d6a99c8a924a3ed79e064376a1c4e07643a70056f8",
}

# official request path -> source (real file added under /ros) or alias target
NEW = {
    # net T2 request path (relative to /lib/modules/6.18.60/)
    "kernel/net/sched/sch_codel.ko":         ("file", K + "/net/sched/sch_codel.ko"),
    "kernel/net/netfilter/xt_tcpmss.ko":     ("file", K + "/net/netfilter/xt_tcpmss.ko"),
    "kernel/net/netfilter/xt_helper.ko":     ("file", K + "/net/netfilter/xt_helper.ko"),
    "kernel/net/netfilter/xt_realm.ko":      ("file", K + "/net/netfilter/xt_realm.ko"),
    "kernel/net/ipv6/netfilter/ip6t_NPT.ko": ("file", K + "/net/ipv6/netfilter/ip6t_NPT.ko"),
    # existing ros/ real file at a different relative path -> chroot alias
    "kernel/net/sched/sch_cake.ko":          ("link-rel", "../../../net/sched/sch_cake.ko"),
    "kernel/net/netfilter/xt_mac.ko":        ("link-rel", "../../../net/netfilter/xt_mac.ko"),
}

EBT = ["ebt_802_3", "ebt_arp", "ebt_arpreply", "ebt_dnat", "ebt_ip",
       "ebt_ip6", "ebt_limit", "ebt_mark", "ebt_mark_m", "ebt_pkttype",
       "ebt_redirect", "ebt_snat", "ebt_stp", "ebt_vlan"]

FP_REAL = "ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def regular(e):
    return (int(e["hdr"][14:22], 16) & 0o170000) == 0o100000

buf = open(BASE, "rb").read()
assert sha(buf) == BASE_SHA, sha(buf)
entries, off = parse(buf)
tail = buf[off:]
names = {e["name"]: e for e in entries}
maxino = max(int(e["hdr"][6:14], 16) for e in entries)
nextino = [maxino + 1]
added = []

def new_entry(name, mode, data, nlink=1):
    hdr = bytearray(b"070701")
    hdr += b"%08x" % nextino[0]; nextino[0] += 1
    hdr += b"%08x" % mode
    hdr += b"%08x" % 0
    hdr += b"%08x" % 0
    hdr += b"%08x" % nlink
    hdr += b"%08x" % 0
    hdr += b"%08x" % len(data)
    for _ in range(4):
        hdr += b"%08x" % 0
    hdr += b"%08x" % (len(name) + 1)
    hdr += b"%08x" % 0
    return {"hdr": bytes(hdr), "name": name, "data": data}

def add_dir(name):
    if name in names:
        return
    added.append(new_entry(name, 0o040755, b"", nlink=2)); names[name] = added[-1]

def add_file(name, data):
    assert name not in names, name
    added.append(new_entry(name, 0o100755, data)); names[name] = added[-1]

def add_link(name, target):
    assert name not in names, (name, target)
    added.append(new_entry(name, 0o120777, target.encode())); names[name] = added[-1]

# 1) replace the real en7581_fp.ko (pause ethtool callbacks)
fp_data = open(FP, "rb").read()
assert sha(fp_data) == EXPECT[FP], sha(fp_data)
assert names[FP_REAL]["data"] is not None and regular(names[FP_REAL]), "fp entry not regular"
names[FP_REAL]["data"] = fp_data

# 2) real files at the official paths inside the loader namespace (/ros)
for rel, (kind, src) in sorted(NEW.items()):
    if kind != "file":
        continue
    data = open(src, "rb").read()
    assert sha(data) == EXPECT[src], (src, sha(data))
    dst = "ros/lib/modules/6.18.60/" + rel
    d = os.path.dirname(dst)
    while d and d != "ros":
        add_dir(d); d = os.path.dirname(d)
    add_file(dst, data)
    add_link("lib/modules/6.18.60/" + rel, "/" + dst)

# 3) chroot-namespace aliases for files that already exist elsewhere under ros/
for rel, (kind, tgt) in sorted(NEW.items()):
    if kind != "link-rel":
        continue
    dst = "ros/lib/modules/6.18.60/" + rel
    d = os.path.dirname(dst)
    while d and d != "ros":
        add_dir(d); d = os.path.dirname(d)
    add_link(dst, tgt)
    add_link("lib/modules/6.18.60/" + rel, "/" + dst)

# 4) 14 ebt match modules: the real files are already at the loader-namespace
#    official path ros/lib/modules/6.18.60/kernel/net/bridge/netfilter/;
#    add the root-namespace aliases so both views resolve.
for m in EBT:
    real = "ros/lib/modules/6.18.60/kernel/net/bridge/netfilter/%s.ko" % m
    assert real in names and regular(names[real]), real
    add_link("lib/modules/6.18.60/kernel/net/bridge/netfilter/%s.ko" % m,
             "/" + real)

# 5) advisory modules.dep/modules.dep.system lines (informational only; no
#    modprobe exists and none is added -- the load mechanism is libumsg)
DEP_ADD = """kernel/net/sched/sch_codel.ko:
kernel/net/sched/sch_cake.ko:
kernel/net/netfilter/xt_tcpmss.ko:
kernel/net/netfilter/xt_helper.ko:
kernel/net/netfilter/xt_realm.ko:
kernel/net/netfilter/xt_mac.ko:
kernel/net/ipv6/netfilter/ip6t_NPT.ko:
"""
for nm in ("lib/modules/6.18.60/modules.dep",
           "ros/lib/modules/6.18.60/modules.dep.system"):
    e = names.get(nm)
    if e is None or not regular(e):
        continue
    txt = e["data"].decode()
    missing = [ln for ln in DEP_ADD.splitlines() if ln.split(":")[0] not in txt]
    if missing:
        if txt and not txt.endswith("\n"):
            txt += "\n"
        e["data"] = (txt + "\n".join(missing) + "\n").encode()
        print("dep note: appended %d lines to %s" % (len(missing), nm))

# splice before TRAILER
tidx = next(i for i, e in enumerate(entries) if e["name"] == "TRAILER!!!")
entries[tidx:tidx] = added
os.makedirs(os.path.dirname(OUT), exist_ok=True)
out = emit(entries, tail)
open(OUT, "wb").write(out)
print("wrote %s %d B sha256=%s (%d entries, +%d)" %
      (OUT, len(out), sha(out), len(entries), len(added)))

# ---- verify both namespaces resolve every net T2 request ----
es2, _ = parse(out)
nm = {e["name"]: e for e in es2}

def _resolve_arc(ns, arc, depth=0):
    """Resolve one archive-relative path; ns='ros' chroot semantics for
    absolute symlink targets, ns='' for the initramfs root namespace."""
    if depth > 20:
        return None
    parts = arc.split("/")
    cur = ""
    for i, comp in enumerate(parts):
        if comp in ("", "."):
            continue
        nxt = (cur + "/" + comp) if cur else comp
        e = nm.get(nxt)
        if e is not None and (int(e["hdr"][14:22], 16) & 0o170000) == 0o120000:
            tgt = e["data"].decode()
            rest = "/".join(parts[i + 1:])
            if tgt.startswith("/"):
                base = ("ros/" + tgt.lstrip("/")) if ns == "ros" else tgt.lstrip("/")
            else:
                base = os.path.normpath(os.path.join(os.path.dirname(nxt), tgt))
            return _resolve_arc(ns, base + (("/" + rest) if rest else ""), depth + 1)
        cur = nxt
    e = nm.get(cur)
    if e is not None and (int(e["hdr"][14:22], 16) & 0o170000) == 0o100000:
        return cur
    return None


def resolve(ns, path):
    """ns='ros' models the chrooted loader; ns='' the initramfs root."""
    arc = (("ros/" + path.lstrip("/")) if ns == "ros" else path.lstrip("/"))
    return _resolve_arc(ns, arc)

reqs = []
seed = W + "/realdevice_merge/staging/wp12/pon_campaign/net_seed_rea_20261211/work/strings.tsv"
for line in open(seed, encoding="utf-8"):
    f = line.rstrip("\n").split("\t", 2)
    if len(f) == 3 and f[2].endswith(".ko") and not f[2].startswith("%"):
        reqs.append(f[2])
print("requests: %d" % len(reqs))
bad = 0
lines = []
for r in sorted(set(reqs)):
    a = resolve("ros", "/lib/modules/6.18.60/" + r)
    b = resolve("", "/lib/modules/6.18.60/" + r)
    lines.append("%-46s ros:%-6s root:%-6s %s" % (r, "YES" if a else "NO", "YES" if b else "NO", a or b or ""))
    if not a:
        bad += 1
print("\n".join(lines))
print("chroot-unreachable: %d (expected: builtin-covered + vendor-absent set)" % bad)
open(V + "/evidence/netfix_reachability.txt", "w").write("\n".join(lines) + "\n")
