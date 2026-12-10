#!/usr/bin/env python3
"""Read the live PRinf[126] / HDinf[70,279,280,282] entries from a guest
loader process via dbgsh + /proc/<pid>/mem (read-only)."""
import struct
import sys

sys.path.insert(0, "/home/free/xg-040g-md/bin")
import xg_dbgsh

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 36992
PRINF_BASE = 0x863DC
HDINF_BASE = 0x872D8
HDINF_STRIDE = 0x38
SLOTS = (70, 279, 280, 282)


def run(cmd):
    return xg_dbgsh.run(cmd, "127.0.0.1", PORT, 15.0)


def read_mem(addr, n):
    out = run("busybox dd if=/proc/%d/mem bs=1 skip=%d count=%d 2>/dev/null | busybox hexdump -v -e '1/1 \"%%02x\"'"
              % (PID, addr, n))
    hx = "".join(c for c in out if c in "0123456789abcdef")
    return bytes.fromhex(hx[:n * 2])


def cstr(addr, maxn=64):
    try:
        b = read_mem(addr, min(maxn, 64))
    except Exception:
        return None
    z = b.find(b"\0")
    return b[:z].decode("latin1", "replace") if z >= 0 else None


ps = run("busybox ps | busybox grep /nova/bin/loader | busybox grep -v grep")
PID = int(ps.split()[0])
maps = run("busybox cat /proc/%d/maps | busybox grep libumsg" % PID)
base = None
for ln in maps.splitlines():
    parts = ln.split()
    if len(parts) >= 6 and parts[5].endswith("libumsg.so") and parts[2] == "00000000":
        base = int(parts[0].split("-")[0], 16)
        break
if base is None:
    print("libumsg base not found"); sys.exit(1)
print("loader_pid=%d libumsg_base=%#x" % (PID, base))

# PRinf[126]
va = base + PRINF_BASE + 126 * 0x1C
b = read_mem(va, 0x1C)
namep, namel, pid = struct.unpack_from("<III", b, 0)
name = cstr(namep, namel + 4)
print("PRinf[126] va=%#x name=%r len=%d pid=%#x" % (va, name, namel, pid))

for slot in SLOTS:
    va = base + HDINF_BASE + slot * HDINF_STRIDE
    b = read_mem(va, 0x38)
    hd0, hd1, hd2, hd3, hd4 = struct.unpack_from("<IIIII", b, 0)
    idlo = struct.unpack_from("<I", b, 0x20)[0]
    idhi = struct.unpack_from("<I", b, 0x24)[0]
    hname = cstr(hd1, hd2 + 4) if hd1 else None
    hpath = cstr(hd3, hd4 + 4) if hd3 else None
    print("HDinf[%3d] va=%#x prinf=%#x name=%r path=%r pathlen=%d id=%08x%08x"
          % (slot, va, hd0, hname, hpath, hd4, idhi, idlo))
