#!/usr/bin/env python3
"""Boot #53 item b: SW-13 board confirmation.

- TAB completion of `/interface ethernet switch `: exactly the 13 official S1
  entries, zero of the 18 Music entries.
- 40-probe matrix: absent=40 with 23 bad-command + 17 syntax-error classes.
- S1 seven menus unchanged (six empty prints; reset-counters -> no such item).
- C5 ATU full-table dump (debugfs, 3 reads) and C6 static FDB add/remove spot
  on lan2 (lan3 excluded per user directive).
- 0 crash after the block.
"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/20_sw13"; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, K.S + "/sw13_20261207")
import sw13_classify as SC

res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT53-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")

TAB_EXPECT = ["host", "port", "port-isolation", "rule", "vlan", "edit",
              "export", "find", "print", "reset", "reset-counters", "set",
              "unset"]
MUSIC = ["acl", "acl/policer", "dscp-qos-map", "dscp-to-dscp",
         "egress-vlan-tag", "egress-vlan-translation", "ingress-port-policer",
         "ingress-vlan-translation", "l3hw-settings",
         "l3hw-settings/advanced", "l3hw-settings/advanced/monitor",
         "l3hw-settings/monitor", "mac-based-vlan", "multicast-fdb",
         "one2one-vlan-switching", "policer-qos-map", "port-leakage",
         "protocol-based-vlan", "qos", "qos-group", "qos/map", "qos/map/ip",
         "qos/map/vlan", "qos/monitor", "qos/port", "qos/port/reset-counters",
         "qos/priority-flow-control", "qos/profile", "qos/reset-counters",
         "qos/settings", "qos/tx-manager", "qos/tx-manager/queue",
         "reserved-fdb", "shaper", "stats", "trunk", "unicast-fdb",
         "unicast-fdb/flush"]

log = open(OUT + "/cli_transcript.log", "w", encoding="utf-8")
s = K.connect(log=log)
s.run("/system identity print", timeout=20)

# ---------------- TAB completion ----------------
s.buf = b""
s._send(":put \"__TAB_B__\"\r")
s._pump_until(lambda: b"__TAB_B__" in re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]", b"", s.buf), timeout=10)
s.buf = b""
s._send("/interface ethernet switch \t")
t0 = time.time()
while time.time() - t0 < 2.0:
    s._recv(0.2)
tab_raw = re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]", b"", s.buf).decode("utf-8", "replace")
open(OUT + "/tab_raw.txt", "w", encoding="utf-8").write(tab_raw.replace("\r", ""))
s._send("\x03")
time.sleep(0.5)
s._recv(0.3)
s.buf = b""
s.run(":put \"__TAB_E__\"", timeout=12)
tab_region = tab_raw
# isolate after the echoed prefix line, before the prompt
lines = [ln.rstrip() for ln in tab_region.replace("\r", "").split("\n")]
keep = []
for ln in lines:
    st = ln.strip()
    if not st or st.startswith(":put "):
        continue
    if re.search(r"\[[^\]]+\]\s*>", st):
        continue
    keep.append(st)
tab_text = "\n".join(keep)
open(OUT + "/tab_completion.txt", "w", encoding="utf-8").write(tab_text + "\n")
present = [x for x in TAB_EXPECT if re.search(r"(?<![\w.\-])" + re.escape(x) + r"(?![\w.\-])", tab_text)]
music_hits = [x for x in MUSIC if re.search(r"(?<![\w.\-])" + re.escape(x) + r"(?![\w.\-])", tab_text)]
res["tab_present"] = present
res["tab_music_hits"] = music_hits
K.C(res, "tab_13_official_entries", len(present) == 13, present)
K.C(res, "tab_zero_music", not music_hits, music_hits)

# ---------------- 40 probes + control + S1 ----------------
probe_out = {}
for p in SC.PROBES:
    cmd = SC.probe_cmd(p)
    try:
        probe_out[cmd] = s.run(cmd, timeout=25)
    except Exception as ex:  # noqa: BLE001
        probe_out[cmd] = "<RUNNER-ERROR %s>" % ex
probe_out["/interface ethernet switch definitelynotamenu print"] = \
    s.run("/interface ethernet switch definitelynotamenu print", timeout=25)
json.dump(probe_out, open(OUT + "/probe_results.json", "w"), indent=1,
          ensure_ascii=False)
probe_json = OUT + "/probe_results.json"
SC.do_probe(probe_json, "boot53-board", OUT + "/probe_classified.json")
cls = json.load(open(OUT + "/probe_classified.json"))
counts = cls["counts"]
from collections import Counter
classes = Counter(v["class"] for v in cls["probes"].values())
res["probe_counts"] = counts
res["probe_classes"] = dict(classes)
K.C(res, "probes_absent_40", counts["absent"] == 40 and counts["empty"] == 0
    and counts["table"] == 0, counts)
K.C(res, "probe_class_split_23_17",
    classes.get("bad_command", 0) == 23 and classes.get("syntax_error", 0) == 17,
    dict(classes))
K.C(res, "probe_negative_control_bad_command",
    cls.get("control_class") == "bad_command", cls.get("control_class"))

s1 = {}
s1_cmds = [
    "/interface ethernet switch print",
    "/interface ethernet switch host print",
    "/interface ethernet switch port print",
    "/interface ethernet switch port-isolation print",
    "/interface ethernet switch rule print",
    "/interface ethernet switch vlan print",
    "/interface ethernet switch reset-counters numbers=0",
]
for c in s1_cmds:
    try:
        s1[c] = s.run(c, timeout=25)
    except Exception as ex:  # noqa: BLE001
        s1[c] = "<RUNNER-ERROR %s>" % ex
json.dump(s1, open(OUT + "/s1_menus.json", "w"), indent=1, ensure_ascii=False)
open(OUT + "/s1_menus.txt", "w", encoding="utf-8").write(
    "\n".join("### %s\n%s" % (c, s1[c]) for c in s1_cmds))
empties = []
for c in s1_cmds[:6]:
    clean = SC.clean_out(s1[c], c).strip()
    empties.append(clean == "")
reset_ok = "no such item" in (s1[s1_cmds[6]] or "").lower()
K.C(res, "s1_six_prints_empty", all(empties), empties)
K.C(res, "s1_reset_counters_no_such_item", reset_ok, s1[s1_cmds[6]][:300])

# ---------------- C5 ATU dump x3 ----------------
atu = []
for i in range(3):
    t0 = time.time()
    o, e = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)
    dt = time.time() - t0
    atu.append({"i": i, "dt": round(dt, 3), "err": e, "out": o or "",
                "count": (re.search(r"count=(\d+)", o or "") or [None, None])[1],
                "table": (re.search(r"table=(\d+)", o or "") or [None, None])[1],
                "truncated": (re.search(r"truncated=(\d+)", o or "") or [None, None])[1],
                "seq": (re.search(r"seq=(\d+)", o or "") or [None, None])[1]})
open(OUT + "/c5_atu_dump.json", "w").write(json.dumps(atu, indent=2))
c5_ok = all(a["err"] is None and a["count"] and a["table"] == "2048"
            and a["truncated"] == "0" for a in atu)
seqs = [int(a["seq"]) for a in atu if a["seq"] and a["seq"].isdigit()]
c5_seq_ok = len(seqs) == 3 and seqs[0] < seqs[1] < seqs[2]
K.C(res, "c5_atu_dump_3x_ok", bool(c5_ok), [(a["count"], a["table"], a["truncated"], a["seq"]) for a in atu])
K.C(res, "c5_seq_monotonic", bool(c5_seq_ok), seqs)

# ---------------- C6 static FDB add/remove spot on lan2 ----------------
BR = "br-b53"
MAC = "02:dd:57:38:c6:01"
c6 = {}
try:
    c6["bridge_add"] = s.run("/interface bridge add name=%s protocol-mode=none comment=c53" % BR, timeout=25)
    c6["port_add"] = s.run("/interface bridge port add bridge=%s interface=lan2 comment=c53" % BR, timeout=25)
    c6["atu_before"], _ = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)
    c6["host_add"] = s.run("/interface bridge host add mac-address=%s bridge=%s interface=lan2 comment=c53" % (MAC, BR), timeout=25)
    c6["atu_add"], _ = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)
    c6["host_remove"] = s.run("/interface bridge host remove [find mac-address=%s]" % MAC, timeout=25)
    c6["atu_remove"], _ = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)
finally:
    try:
        c6["cleanup_host"] = s.run("/interface bridge host remove [find mac-address=%s]" % MAC, timeout=20)
    except Exception:  # noqa: BLE001
        pass
    try:
        c6["cleanup_port"] = s.run("/interface bridge port remove [find where comment=c53]", timeout=20)
        c6["cleanup_bridge"] = s.run("/interface bridge remove [find name=%s]" % BR, timeout=20)
    except Exception:  # noqa: BLE001
        pass
open(OUT + "/c6_fdb.json", "w").write(json.dumps(c6, indent=2))
add_line = [ln for ln in (c6.get("atu_add") or "").split("\n") if MAC in ln]
rem_line = [ln for ln in (c6.get("atu_remove") or "").split("\n") if MAC in ln]
c6_ok = bool(add_line) and ("0x04" in add_line[0] or "0x04" in " ".join(add_line)) and not rem_line
K.C(res, "c6_static_fdb_add_atu", bool(add_line), add_line[:2])
K.C(res, "c6_static_fdb_remove_atu_gone", not rem_line, rem_line[:2])
K.C(res, "c6_cleanup", "br-b53" not in (s.run("/interface bridge print", timeout=20) or ""), "")

# ---------------- crash scan after block ----------------
crash, _ = K.dbg("dmesg | busybox grep -cE \"Oops|BUG:|kernel panic|Call trace\"; "
                 "dmesg | busybox grep -E \"Oops|BUG:|kernel panic|Call trace\" | tail -n 8; echo CRASH2_END", timeout=25)
K.save if False else None
open(OUT + "/dmesg_after_sw13.txt", "w").write(crash or "")
crash_clean = bool(crash) and "CRASH2_END" in crash and not any(
    x in crash for x in ("Oops", "BUG:", "kernel panic", "Call trace"))
K.C(res, "zero_crash_after_sw13", crash_clean, (crash or "")[:300])
try:
    s.close()
except Exception:  # noqa: BLE001
    pass
log.close()
json.dump(res, open(OUT + "/result.json", "w"), indent=2, ensure_ascii=False)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("SW13_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]:
        print("FAIL", k, v.get("detail", ""))
