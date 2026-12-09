#!/usr/bin/env python3
"""Phase B member-level newc cpio editor.

Usage: phaseb_patch_initrd.py <src.cpio> <dst.cpio> <spec>

Spec lines:
  dir     <member> <mode-octal>
  replace <member> <source-file>
  add     <member> <source-file> <mode-octal>

Untouched members are copied back with their original raw header+payload,
so only the requested members differ.  Added members get deterministic
headers (ino 0x50000000+, mtime 0, uid/gid 0).  The trailer is preserved.
"""
import stat
import sys

SRC, DST, SPEC = sys.argv[1], sys.argv[2], sys.argv[3]


def parse(data):
    entries = []
    off = 0
    n = len(data)
    while off + 110 <= n:
        hdr = data[off:off + 110]
        if hdr[:6] not in (b"070701", b"070702"):
            raise SystemExit("bad magic at %d: %r" % (off, hdr[:6]))
        f = [int(hdr[6 + 8 * i:6 + 8 * (i + 1)], 16) for i in range(13)]
        (ino, mode, uid, gid, nlink, mtime, fsize,
         devmaj, devmin, rdevmaj, rdevmin, namesize, chk) = f
        name_start = off + 110
        name = data[name_start:name_start + namesize - 1]
        data_start = (name_start + namesize + 3) & ~3
        data_end = data_start + fsize
        if data_end > n:
            raise SystemExit("truncated entry %r" % name)
        # raw must include the post-payload padding: untouched entries are
        # copied verbatim and the next header has to stay 4-byte aligned.
        raw_end = (data_end + 3) & ~3
        entries.append({
            "hdr": hdr, "name": name, "fsize": fsize, "mode": mode,
            "payload": data[data_start:data_end],
            "raw": data[off:raw_end],
        })
        off = (data_end + 3) & ~3
        if name == b"TRAILER!!!":
            return entries, off
    raise SystemExit("no TRAILER!!!")


def new_entry(name, mode, payload=b"", ino=0x50000000, nlink=1):
    nb = name.encode("latin1")
    hdr = b"070701"
    fields = [ino, mode, 0, 0, nlink, 0, len(payload),
              0, 0, 0, 0, len(nb) + 1, 0]
    for v in fields:
        hdr += b"%08x" % v
    out = bytearray(hdr)
    out += nb + b"\0"
    while len(out) & 3:
        out += b"\0"
    out += payload
    while len(out) & 3:
        out += b"\0"
    return bytes(out)


ops = []
with open(SPEC) as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        ops.append(parts)

src = open(SRC, "rb").read()
entries, used = parse(src)
print("src=%s size=%d entries=%d used=%d" % (SRC, len(src), len(entries), used))

replace = {}
adds = []
for parts in ops:
    kind, member = parts[0], parts[1]
    if kind == "replace":
        replace[member] = open(parts[2], "rb").read()
    elif kind == "add":
        adds.append((member, parts[2], parts[3]))
    elif kind == "dir":
        adds.append((member, None, parts[2]))
    else:
        raise SystemExit("bad op %r" % (parts,))

out = bytearray()
seen = set()
for e in entries:
    name = e["name"].decode("latin1")
    if name in replace:
        if (e["mode"] & 0o170000) != 0o100000:
            raise SystemExit("refusing to replace non-regular member %s "
                             "(mode %o)" % (name, e["mode"]))
        payload = replace[name]
        hdr = bytearray(e["hdr"])
        hdr[54:62] = ("%08x" % len(payload)).encode()
        out += bytes(hdr)
        out += e["name"] + b"\0"
        while len(out) & 3:
            out += b"\0"
        out += payload
        while len(out) & 3:
            out += b"\0"
        seen.add(name)
    elif name == "TRAILER!!!":
        for idx, (member, path, mode) in enumerate(adds):
            if path is None:
                out += new_entry(member,
                                 (stat.S_IFDIR | int(mode, 8)),
                                 b"", ino=0x50000100 + idx, nlink=2)
            else:
                out += new_entry(member,
                                 (stat.S_IFREG | int(mode, 8)),
                                 open(path, "rb").read(),
                                 ino=0x50000200 + idx)
            seen.add(member)
        out += e["raw"]
    else:
        out += e["raw"]

missing = set(replace) - seen
if missing:
    raise SystemExit("replace targets absent: %s" % sorted(missing))

data = bytes(out)
# verify
entries2, used2 = parse(data)
by_name = {e["name"].decode("latin1"): e for e in entries2}
orig = {e["name"].decode("latin1"): e for e in entries}
for name, e in orig.items():
    if name in replace:
        if by_name[name]["payload"] != replace[name]:
            raise SystemExit("payload not replaced: %s" % name)
    else:
        if by_name[name]["raw"] != e["raw"]:
            raise SystemExit("unrelated entry changed: %s" % name)
for member, path, mode in adds:
    if member not in by_name:
        raise SystemExit("added member missing: %s" % member)
if len(entries2) != len(entries) + len(adds):
    raise SystemExit("entry count %d != %d" % (len(entries2),
                                               len(entries) + len(adds)))
open(DST, "wb").write(data)
print("dst=%s size=%d entries=%d replaced=%d added=%d"
      % (DST, len(data), len(entries2), len(replace), len(adds)))
