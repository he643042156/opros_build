#!/usr/bin/env python3
"""Insert the official devtmpfs-at-/ros/dev provisioning into compat_init_d1.c."""
import sys

src, dst = sys.argv[1], sys.argv[2]
data = open(src, "rb").read()
eol = b"\r\n" if b"\r\n" in data[:400] else b"\n"
text = data.decode("latin-1")
lines = text.split(eol.decode("latin-1"))

anchor = '\tmount_or_die("/sys", "/ros/sys", "sysfs", MS_BIND, NULL);'
idx = None
for i, l in enumerate(lines):
    if l == anchor:
        idx = i
        break
if idx is None:
    raise SystemExit("anchor not found")
if any("devtmpfs mounted at /ros/dev" in l for l in lines):
    raise SystemExit("already patched")

block = [
    '\t/*',
    '\t * Official rootfs ships an empty /dev.  On an official device the',
    '\t * kernel devtmpfs is mounted at the userspace root, so a misc device',
    '\t * registered by a module (traffic_gen etc.) gets its /dev node',
    '\t * automatically; no userspace script or mknod list is involved',
    '\t * (verified: the shipped rootfs /dev has 0 entries and no rootfs',
    '\t * binary contains the string "devtmpfs").  Our chroot /ros/dev is a',
    '\t * plain directory in the rootfs image, so mount the same devtmpfs',
    '\t * singleton there; dynamic nodes then appear exactly as they do on',
    '\t * an official device.  Non-fatal: fall back to the mknod mirror.',
    '\t */',
    '\tif (mount("devtmpfs", "/ros/dev", "devtmpfs", 0, NULL) != 0) {',
    '\t\tint e = errno;',
    '',
    '\t\tmsg("compat: devtmpfs at /ros/dev failed: ");',
    '\t\tmsg(strerror(e));',
    '\t\tmsg("\\n");',
    '\t} else {',
    '\t\tmsg("compat: devtmpfs mounted at /ros/dev\\n");',
    '\t}',
]
lines[idx + 1:idx + 1] = block
open(dst, "wb").write(eol.decode("latin-1").join(lines).encode("latin-1"))
print("inserted at line", idx + 1, "eol", repr(eol.decode("latin-1")))
