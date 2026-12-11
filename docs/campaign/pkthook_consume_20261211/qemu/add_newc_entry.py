#!/usr/bin/env python3
"""Insert one newc entry before TRAILER!!! in a cpio archive.
usage: add_newc_entry.py <in.cpio> <out.cpio> <entry-name> <file> [mode]
"""
import sys, struct
src, dst, target, newfile = sys.argv[1:5]
mode = int(sys.argv[5], 8) if len(sys.argv) > 5 else 0o100755
newdata = open(newfile, "rb").read()
f = open(src, "rb"); o = open(dst, "wb")
inserted = 0
while True:
    hdr = f.read(110)
    if len(hdr) < 110: break
    if hdr[:6] not in (b"070701", b"070702"): raise SystemExit("bad magic")
    fields = [int(hdr[6+i*8:14+i*8],16) for i in range(13)]
    namesize = fields[11]; fsize = fields[6]
    name = f.read(namesize); pad1 = (4-(110+namesize)%4)%4; f.read(pad1)
    data = f.read(fsize); pad2 = (4-fsize%4)%4; f.read(pad2)
    nm = name.rstrip(b"\x00").decode("utf-8","replace")
    if nm == "TRAILER!!!" and not inserted:
        nb = target.encode() + b"\x00"
        h = "070701" + "".join("%08X" % v for v in (
            0, mode, 0, 0, 1, 0, len(newdata), 0, 0, 0, 0, len(nb), 0))
        o.write(h.encode()); o.write(nb); o.write(b"\x00"*((4-(110+len(nb))%4)%4))
        o.write(newdata); o.write(b"\x00"*((4-len(newdata)%4)%4))
        inserted += 1
    o.write(hdr); o.write(name); o.write(b"\x00"*pad1); o.write(data); o.write(b"\x00"*pad2)
    if nm == "TRAILER!!!": break
f.close(); o.close()
print("inserted", inserted, target, len(newdata))
if inserted != 1: raise SystemExit("failed")
