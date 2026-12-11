#!/usr/bin/env python3
"""Assemble the trafficgen_setport QEMU initrd from the ROSCOMPAT base.

Replaces /init and the real traffic_gen.ko in the chroot rootfs, and adds
the C3 bounce harness module under /ros.  Preserves all other members.
"""
import sys

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/kernel149/qemu")
from mkinitrd_k149 import parse, emit

W = "/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211"
BASE = "/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/roscompat4631_20261211/qemu/initrd-4631.cpio"
OUT = W + "/qemu/initrd-setport.cpio"

INIT = W + "/build/init-new"
TG = W + "/build/modsrc/traffic_gen/traffic_gen.ko"
TGM = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/skbbin_grow_bounce_20261211/testmod/skbbin_bounce_test.ko"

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
    return data

init_data = put("init", INIT)
tg_data = put("ros/lib/modules/6.18.60/misc/traffic_gen.ko", TG)

# add the bounce test module (new entry)
tm_data = open(TGM, "rb").read()
maxino = max(int(e["hdr"][6:14], 16) for e in entries)
name = "ros/skbbin_bounce_test.ko"
hdr = bytearray(b"070701")
hdr += b"%08x" % (maxino + 1)
hdr += b"%08x" % 0o100755      # mode
hdr += b"%08x" % 0             # uid
hdr += b"%08x" % 0             # gid
hdr += b"%08x" % 1             # nlink
hdr += b"%08x" % 0             # mtime
hdr += b"%08x" % len(tm_data)  # filesize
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
