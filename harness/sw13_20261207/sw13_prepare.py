#!/usr/bin/env python3
"""SW-13: build byte-level revert record and the reverted console .mem.

Reads:
  official rootfs .mem (77810ccc...) - read only
  Lever B patched .mem (5a566ab8...) - read only
Writes into the SW-13 scratch dir:
  reverted/1073741824.mem  (copy of official)
  sw13_mem_diff.json       (field-level diff, inverse of the 39 Lever B edits)
No modification of official rootfs; no board operations.
"""
import hashlib
import json
import os
import shutil
import struct
import sys

S = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12"
SCR = os.path.join(S, "sw13_20261207")
OFFICIAL = "/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/lib/console/1073741824.mem"
PATCHED = os.path.join(S, "switch/mem_experiment/1073741824.mem")
OUTMEM = os.path.join(SCR, "reverted/1073741824.mem")

os.makedirs(os.path.dirname(OUTMEM), exist_ok=True)

off = open(OFFICIAL, "rb").read()
pat = open(PATCHED, "rb").read()
assert len(off) == len(pat), (len(off), len(pat))

def sha(b):
    return hashlib.sha256(b).hexdigest()

print("official size=%d sha256=%s" % (len(off), sha(off)))
print("patched  size=%d sha256=%s" % (len(pat), sha(pat)))
assert sha(off) == "77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2"
assert sha(pat) == "5a566ab8d959db12f317ed55a3b80462d2e18b94ac044a50f45b2f7619200b13"

# differing runs
runs = []
i = 0
n = len(off)
while i < n:
    if off[i] != pat[i]:
        j = i
        while j < n and off[j] != pat[j]:
            j += 1
        runs.append((i, j))
        i = j
    else:
        i += 1
print("differing runs:", [(hex(a), hex(b - 1), b - a) for a, b in runs])
total = sum(b - a for a, b in runs)
print("total differing bytes:", total)
assert total == 151, total

def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]

# expected differing byte set: 0x227c0,0x227c1,0x227c2,0x227c4 plus every
# nonzero byte of the 148-byte appended vector (official area is all zero)
diffset = set()
for a, b in runs:
    diffset.update(range(a, b))
expected = {0x227c0, 0x227c1, 0x227c2, 0x227c4}
expected |= {0x1f9000 + k for k, byt in enumerate(pat[0x1f9000:0x1f9094]) if byt != 0}
assert diffset == expected, sorted(hex(x) for x in diffset ^ expected)[:20]
assert off[0x1f9000:0x1f9094] == b"\x00" * 148

edits = [
    {
        "file_offset": 0x227c0, "va": 0x400227b0, "record": "/interface/ethernet/switch[S1]",
        "field": "record+0x10 child vector pointer (low 3 bytes differ; 0x40 high byte same)",
        "old_hex": pat[0x227c0:0x227c4].hex(), "new_hex": off[0x227c0:0x227c4].hex(),
        "old_value": "0x%08x" % u32(pat, 0x227c0), "new_value": "0x%08x" % u32(off, 0x227c0),
        "reason": "revert Lever B appended child vector pointer 0x401f9000 -> original 0x4003a158",
        "evidence": "wp12t §6 Lever B; mem_experiment manifest edit for +0x10",
    },
    {
        "file_offset": 0x227c4, "va": 0x400227b4, "record": "/interface/ethernet/switch[S1]",
        "field": "record+0x14 child vector byte length",
        "old_hex": pat[0x227c4:0x227c8].hex(), "new_hex": off[0x227c4:0x227c8].hex(),
        "old_value": "0x%08x" % u32(pat, 0x227c4), "new_value": "0x%08x" % u32(off, 0x227c4),
        "reason": "revert Lever B child vector length 0x94 (37*4) -> 0x4c (19*4)",
        "evidence": "wp12t §6 Lever B; mem_experiment manifest edit for +0x14",
    },
]

vec = []
for k in range(37):
    vo = 0x1f9000 + 4 * k
    vec.append({"index": k, "file_offset": hex(vo),
                "patched_u32": "0x%08x" % u32(pat, vo),
                "official_u32": "0x%08x" % u32(off, vo)})
edits.append({
    "file_offset": 0x1f9000, "va": 0x401f9000,
    "record": "/interface/ethernet/switch[S1] appended child vector (Lever B free-area copy)",
    "field": "vector[0..36] (148 B); revert to all-zero free area",
    "old_hex": pat[0x1f9000:0x1f9094].hex(), "new_hex": off[0x1f9000:0x1f9094].hex(),
    "reason": "remove the 37-entry vector appended into the zero-filled free area; official file has all-zero spare area here",
    "evidence": "wp12t §6 (0x1f9000 free-area proof, 32,588 free bytes, zero references)",
    "vector": vec,
})

rec = {
    "task": "SW-13 console .mem revert",
    "date": "2026-12-07",
    "mode": "whole-file replace (disposition option 1) + byte-level inverse record",
    "official_source": OFFICIAL,
    "official_sha256": sha(off),
    "official_size": len(off),
    "rollback_original": PATCHED,
    "rollback_original_sha256": sha(pat),
    "output": OUTMEM,
    "output_sha256": sha(off),
    "differing_runs": [{"start": hex(a), "end": hex(b - 1), "len": b - a} for a, b in runs],
    "total_differing_bytes": total,
    "structure_analysis": os.path.join(S, "switch/wp12t_console_mem_structure.md"),
    "s8": True,
    "edits": edits,
}
shutil.copyfile(OFFICIAL, OUTMEM)
out = open(OUTMEM, "rb").read()
assert sha(out) == sha(off), "copy mismatch"
assert out == off
json.dump(rec, open(os.path.join(SCR, "sw13_mem_diff.json"), "w"), indent=1)
print("wrote", OUTMEM, "sha256", sha(out), "size", len(out))
print("wrote", os.path.join(SCR, "sw13_mem_diff.json"))
