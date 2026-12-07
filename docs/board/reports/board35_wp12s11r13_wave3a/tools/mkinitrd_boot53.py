#!/usr/bin/env python3
"""Boot #53 initrd: mesh-kit base (SW-13 revert + m89f1 kit) + W2-C ovpn.ko.

Base : mesh_89f1/qemu/initrd-bootq-m89f1-k147.cpio
       9d0f3dceed7e3808d2b2b136ac804c1a772aff9678fec9892cbd0e86803ec001 / 114372584 B
Replace ONLY the two lib/modules/6.18.60/misc/ovpn.ko members with
$R/ovpn/ovpn.ko c7f06dab... The appended mesh-kit archive (tail) is copied raw.
"""
import hashlib, json, os, sys

BASE = sys.argv[1]; OUT = sys.argv[2]; KO = sys.argv[3]; PROOF = sys.argv[4]
BASE_SHA = "9d0f3dceed7e3808d2b2b136ac804c1a772aff9678fec9892cbd0e86803ec001"
BASE_SIZE = 114372584
KO_SHA = "c7f06dab5919f807a593888a4bb995298ea6bf74b7ecac87521dfe631f2a3b0b"
KO_SIZE = 511544
TARGET_SUFFIX = b"lib/modules/6.18.60/misc/ovpn.ko"
OLD_KO_SHA = "ea47284c0c77d74b0b71c4da5ac93868b5945a5505550b001db3286c5bbcde5f"
OLD_KO_SIZE = 511376
INIT_SHA = "a61e2478c6b48bb354b24723f0bb065161e6437ba7da453c04f70261e53eef20"
MEM_SHA = "77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2"
MESH = {
 "ros/m89f1": "235107b1314aef11a83c39fb54f0a2e942b34bb5eea03d98b8f1e7e28b018bd3",
 "ros/m89f1.aarch64": "a52e35cec08fbb1373b7850a103f10d5489519e6630da73796db1c41c865a2fe",
 "ros/m89f1_probe.ko": "b982b92d235488dc9af143ece2fed465ff20f0dc612500dd5ca8bf6de2e9b741",
 "ros/m89f1_qemu.ko": "373b9c82d5d53fb4fdca8bba6ae216d7388da8b58980e5a408768ee04ba8afda",
 "ros/kprobe_tracefs_m89f1.sh": "78a36a675c10009e2bc762f03a51edf1e759f2280b64bbbaa3c7c63b61095cf9",
}

def align4(x): return (x + 3) & ~3

def parse(data, off=0):
    entries = []
    n = len(data)
    while off + 110 <= n:
        hdr = data[off:off+110]
        magic = hdr[:6]
        if magic not in (b"070701", b"070702"):
            raise SystemExit("bad magic at %d: %r" % (off, magic))
        f = [int(hdr[6+8*i:6+8*(i+1)], 16) for i in range(13)]
        (ino, mode, uid, gid, nlink, mtime, fsize, dmaj, dmin, rmaj, rmin,
         namesize, chk) = f
        ns = off + 110
        name = data[ns:ns+namesize-1]
        ds = align4(ns + namesize)
        de = ds + fsize
        if de > n: raise SystemExit("truncated %r" % name)
        entries.append({"magic": magic, "fields": f, "name": name,
                        "payload": data[ds:de], "raw_with_pad": data[off:align4(de)],
                        "mode": mode, "fsize": fsize})
        off = align4(de)
        if name == b"TRAILER!!!": return entries, off
    raise SystemExit("no TRAILER!!!")

def make_header(magic, fields, payload, namesize):
    f = list(fields); f[6] = len(payload); f[11] = namesize
    f[12] = (sum(payload) & 0xFFFFFFFF) if magic == b"070702" else 0
    return magic + b"".join(b"%08X" % v for v in f)

def sha(b): return hashlib.sha256(b).hexdigest()

base = open(BASE, "rb").read()
assert len(base) == BASE_SIZE, len(base)
assert sha(base) == BASE_SHA, sha(base)
ko = open(KO, "rb").read()
assert len(ko) == KO_SIZE and sha(ko) == KO_SHA, (len(ko), sha(ko))

entries, used = parse(base)
bodies, trailer = entries[:-1], entries[-1]
tail = base[used:]
targets = [i for i, e in enumerate(bodies) if e["name"].endswith(TARGET_SUFFIX)]
assert len(targets) == 2, [bodies[i]["name"] for i in targets]
for i in targets:
    assert bodies[i]["fsize"] == OLD_KO_SIZE and sha(bodies[i]["payload"]) == OLD_KO_SHA, bodies[i]["name"]

out = bytearray()
for i, e in enumerate(bodies):
    if i in targets:
        name = e["name"] + b"\x00"
        hdr = make_header(e["magic"], e["fields"], ko, len(name))
        out += hdr + name + b"\x00" * (align4(len(hdr)+len(name)) - (len(hdr)+len(name)))
        out += ko + b"\x00" * (align4(len(ko)) - len(ko))
    else:
        out += e["raw_with_pad"]
out += trailer["raw_with_pad"]
out += tail
data = bytes(out)

# re-parse output first archive + tail
oent, oused = parse(data)
assert oused == used + 2 * (KO_SIZE - OLD_KO_SIZE), (oused, used)
obodies = oent[:-1]
assert len(obodies) == len(bodies)
for i, e in enumerate(obodies):
    if i not in targets:
        assert e["raw_with_pad"] == bodies[i]["raw_with_pad"], e["name"]
    else:
        assert e["payload"] == ko
assert data[oused:] == tail, "tail changed"

mem = [e for e in obodies if e["name"].endswith(b"nova/lib/console/1073741824.mem")]
assert mem, "mem member missing"
for e in mem: assert sha(e["payload"]) == MEM_SHA, (e["name"], sha(e["payload"]))
init = [e for e in obodies if e["name"] == b"init"]
assert len(init) == 1 and sha(init[0]["payload"]) == INIT_SHA

# parse appended tail archive
tent, tused = parse(tail, 0)
assert tused == len(tail), (tused, len(tail))
tmap = {e["name"].decode(): sha(e["payload"]) for e in tent[:-1]}
for k, v in MESH.items():
    assert tmap.get(k) == v, (k, tmap.get(k), v)
assert set(tmap) == set(MESH), tmap

open(OUT, "wb").write(data)
proof = {
 "base": {"path": BASE, "size": len(base), "sha256": sha(base)},
 "output": {"path": OUT, "size": len(data), "sha256": sha(data)},
 "new_ko": {"path": KO, "size": len(ko), "sha256": sha(ko)},
 "replaced": [{"name": obodies[i]["name"].decode(), "old_sha256": OLD_KO_SHA,
               "old_size": OLD_KO_SIZE, "new_sha256": KO_SHA, "new_size": KO_SIZE}
              for i in targets],
 "mem_members": [{"name": e["name"].decode(), "sha256": sha(e["payload"])} for e in mem],
 "init_sha256": INIT_SHA,
 "mesh_tail_members": tmap,
 "assertions": {"base_sha_ok": True, "only_two_ovpn_changed": True,
                "tail_raw_identical": True, "mem_sha_77810ccc": True,
                "init_sha_a61e2478": True, "mesh_tail_hashes_ok": True},
}
json.dump(proof, open(PROOF, "w"), indent=2); open(PROOF, "a").write("\n")
print(json.dumps(proof, indent=2))
