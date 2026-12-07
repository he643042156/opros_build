#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Append kit members to an existing RouterOS initramfs (newc cpio).

The Linux initramfs unpacker accepts concatenated newc archives: after a
TRAILER entry it resets and scans for the next archive magic.  This script
leaves the base archive byte-identical and appends one new newc archive that
contains only the kit files, so no official member is touched.

Usage:
  mkinitrd_append.py BASE.cpio OUT.cpio target=hostfile [target=hostfile ...]

Target paths are relative to the initramfs root, e.g. ros/m89f1.
"""
import hashlib
import os
import stat
import sys

NEWC = b"070701"
NUL = b"\x00"


def newc_member(ino, name, data, mode):
    namez = name.encode() + NUL
    fields = (
        ino,            # ino
        mode,           # mode (file type + permissions)
        0,              # uid
        0,              # gid
        1,              # nlink
        0,              # mtime
        len(data),      # filesize
        0, 0, 0, 0,     # devmajor, devminor, rdevmajor, rdevminor
        len(namez),     # namesize
        0,              # check
    )
    hdr = NEWC + b"".join(b"%08x" % f for f in fields)
    out = bytearray(hdr + namez)
    out += NUL * ((-len(out)) % 4)
    out += data
    out += NUL * ((-len(data)) % 4)
    return bytes(out)


def newc_trailer(ino):
    return newc_member(ino, "TRAILER!!!", b"", 0)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    base_path, out_path = sys.argv[1], sys.argv[2]
    members = []
    for arg in sys.argv[3:]:
        if "=" not in arg:
            sys.exit("bad member argument: %s" % arg)
        target, host = arg.split("=", 1)
        if not os.path.isfile(host):
            sys.exit("missing host file: %s" % host)
        with open(host, "rb") as f:
            data = f.read()
        mode = stat.S_IFREG | 0o755 if os.access(host, os.X_OK) else stat.S_IFREG | 0o644
        members.append((target, data, mode, host))

    with open(base_path, "rb") as f:
        base = f.read()

    archive = bytearray()
    ino = 0x1000
    print("base: %s size=%d sha256=%s" % (
        base_path, len(base), hashlib.sha256(base).hexdigest()))
    for target, data, mode, host in members:
        ino += 1
        archive += newc_member(ino, target, data, mode)
        print("add: %s <- %s size=%d mode=%04o sha256=%s" % (
            target, host, len(data), mode,
            hashlib.sha256(data).hexdigest()))
    ino += 1
    archive += newc_trailer(ino)

    out = base + bytes(archive)
    with open(out_path, "wb") as f:
        f.write(out)
    print("out: %s size=%d sha256=%s (base_prefix_ok=%s)" % (
        out_path, len(out), hashlib.sha256(out).hexdigest(),
        out[:len(base)] == base))


if __name__ == "__main__":
    main()
