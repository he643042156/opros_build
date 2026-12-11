#!/usr/bin/env python3
"""Append the wave ledger row to the CAMPAIGN ledger under an exclusive flock."""
import fcntl
import hashlib
import json
import os
import time

W = "/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211"
L = "/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/ledger/results.jsonl"

row = json.load(open(W + "/ledger_row.json", encoding="utf-8"))
row["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
line = json.dumps(row, ensure_ascii=False) + "\n"

def snap():
    data = open(L, "rb").read()
    return len(data), data.count(b"\n"), hashlib.sha256(data).hexdigest()

before = snap()
with open(L, "a", encoding="utf-8") as f:
    fcntl.flock(f.fileno(), fcntl.LOCK_EX)
    f.write(line)
    f.flush()
    os.fsync(f.fileno())
    fcntl.flock(f.fileno(), fcntl.LOCK_UN)
after = snap()

# idempotency guard: count how many rows already carry this id
ids = [json.loads(x).get("id") for x in open(L, encoding="utf-8") if x.strip()]
out = {
    "id": row["id"],
    "time": row["time"],
    "before": {"bytes": before[0], "lines": before[1], "sha256": before[2]},
    "after": {"bytes": after[0], "lines": after[1], "sha256": after[2]},
    "rows_with_id": ids.count(row["id"]),
}
json.dump(out, open(W + "/ledger_append.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
