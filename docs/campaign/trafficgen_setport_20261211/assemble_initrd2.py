#!/usr/bin/env python3
"""Parameterized initrd assembler for the SET_PORT wave (pos or neg)."""
import sys

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/qemu")
from mkinitrd_k149 import parse, emit

BASE, OUT, INIT, TG, TGM = sys.argv[1:6]
buf = open(BASE, "rb").read()
entries, off = parse(buf)
tail = buf[off:]
names = {e["name"]: e for e in entries}

def put(path, src):
    if path not in names:
        raise SystemExit("missing member " + path)
    data = open(src, "rb").read()
    names[path]["data"] = data
    print("replace %-64s %8d B" % (path, len(data)))

put("init", INIT)
put("ros/lib/modules/6.18.60/misc/traffic_gen.ko", TG)

tm_data = open(TGM, "rb").read()
maxino = max(int(e["hdr"][6:14], 16) for e in entries)
name = "ros/skbbin_bounce_test.ko"
hdr = bytearray(b"070701")
hdr += b"%08x" % (maxino + 1)
hdr += b"%08x" % 0o100755
hdr += b"%08x" % 0
hdr += b"%08x" % 0
hdr += b"%08x" % 1
hdr += b"%08x" % 0
hdr += b"%08x" % len(tm_data)
for _ in range(4):
    hdr += b"%08x" % 0
hdr += b"%08x" % (len(name) + 1)
hdr += b"%08x" % 0
entries.insert(-1, {"hdr": bytes(hdr), "name": name, "data": tm_data})
print("add     %-64s %8d B" % (name, len(tm_data)))

out = emit(entries, tail)
open(OUT, "wb").write(out)
import hashlib
print("wrote", OUT, len(out), hashlib.sha256(out).hexdigest())
