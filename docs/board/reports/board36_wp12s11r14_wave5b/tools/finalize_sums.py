#!/usr/bin/env python3
"""Regenerate SHA256SUMS, update ledger reference, verify sums."""
import hashlib
import os
import re
import subprocess

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12/board55_w5b")
L = ("/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/"
     "BOARD_BOOT_LEDGER.md")

files = []
for root, _dirs, names in os.walk(S):
    for n in names:
        p = os.path.join(root, n)
        rel = os.path.relpath(p, S)
        if rel in ("SHA256SUMS",) or rel.endswith(".pyc"):
            continue
        files.append(p)
files.sort()
lines = []
for p in files:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    lines.append("%s  ./%s\n" % (h.hexdigest(), os.path.relpath(p, S)))
sums_path = os.path.join(S, "SHA256SUMS")
with open(sums_path, "w", encoding="utf-8") as f:
    f.writelines(lines)
h = hashlib.sha256()
with open(sums_path, "rb") as f:
    for ch in iter(lambda: f.read(1 << 20), b""):
        h.update(ch)
hx = h.hexdigest()
n = len(lines)

text = open(L, encoding="utf-8").read()
pat = re.compile(r"(\d+) 件，`([0-9a-f]{8})…`")
out_lines, cnt = [], 0
for ln in text.split("\n"):
    if "$S/board55_w5b/" in ln and "SHA256SUMS" in ln:
        ln, k = pat.subn("%d 件，`%s…`" % (n, hx[:8]), ln)
        cnt += k
    out_lines.append(ln)
open(L, "w", encoding="utf-8").write("\n".join(out_lines))
print("sums_files=%d sums_sha=%s ledger_subs=%d" % (n, hx, cnt))
r = subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=S,
                   capture_output=True, text=True)
bad = [ln for ln in (r.stdout or "").splitlines() if not ln.endswith("OK")]
print("verify_rc=%d bad=%s" % (r.returncode, bad[:5]))
