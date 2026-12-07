#!/usr/bin/env python3
"""Update the Boot #55 ledger SHA256SUMS reference (ASCII-safe edit)."""
import hashlib

L = ("/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/"
     "BOARD_BOOT_LEDGER.md")
SUMS = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
        "realdevice_merge/staging/wp12/board55_w5b/SHA256SUMS")

h = hashlib.sha256()
with open(SUMS, "rb") as f:
    for ch in iter(lambda: f.read(1 << 20), b""):
        h.update(ch)
n = open(SUMS, "rb").read().count(b"\n")
hx = h.hexdigest()

lines = open(L, encoding="utf-8").read().split("\n")
done = 0
for i, ln in enumerate(lines):
    if "$S/board55_w5b/" in ln and "SHA256SUMS" in ln:
        new = ln.replace("216", str(n)).replace("2ff0f81b", hx[:8])
        if new != ln:
            lines[i] = new
            done += 1
open(L, "w", encoding="utf-8").write("\n".join(lines))
print("updated_lines=%d files=%d sha=%s" % (done, n, hx))
