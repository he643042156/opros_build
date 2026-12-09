#!/usr/bin/env python3
"""Regenerate $S/board65_winboxextras_20261208/SHA256SUMS over all deliverables."""
import hashlib
import os

B = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12/board65_winboxextras_20261208")


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


rows = []
for root, dirs, files in os.walk(B):
    for fn in sorted(files):
        p = os.path.join(root, fn)
        if fn == "SHA256SUMS":
            continue
        rows.append("%s  %s" % (sha(p), os.path.relpath(p, B)))
rows.sort(key=lambda x: x.split("  ", 1)[1])
open(B + "/SHA256SUMS", "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("SHA256SUMS files=%d sha=%s" % (len(rows), sha(B + "/SHA256SUMS")))
