#!/usr/bin/env python3
"""Boot #53 SW-13 follow-up: corrected TAB parse, S1 baseline comparison,
C5 ATU dump (debugfs mounted), C6 static-FDB add/remove spot on lan2."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/20_sw13"; os.makedirs(OUT, exist_ok=True)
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
log = open(OUT + "/cli_transcript_followup.log", "w", encoding="utf-8")
s = K.connect(log=log)
s.run("/system identity print", timeout=20)

# ---- TAB, corrected parse: everything after the LAST prefix echo ----
s.buf = b""
s._send(":put \"__TAB2_B__\"\r")
s._pump_until(lambda: b"__TAB2_B__" in re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]", b"", s.buf), timeout=10)
s.buf = b""
s._send("/interface ethernet switch \t")
t0 = time.time()
while time.time() - t0 < 2.0:
    s._recv(0.2)
raw = re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]", b"", s.buf).decode("utf-8", "replace")
open(OUT + "/tab2_raw.txt", "w", encoding="utf-8").write(raw.replace("\r", ""))
s._send("\x03"); time.sleep(0.5); s._recv(0.3)
s.buf = b""
s.run(":put \"__TAB2_E__\"", timeout=12)
flat = raw.replace("\r", "").replace("\n", " ")
pos = flat.rfind("/interface ethernet switch ")
tail = flat[pos + len("/interface ethernet switch "):] if pos >= 0 else ""
# strip the trailing echoed prefix (if the terminal repeated it) and prompts
tail = tail.split("[admin@")[0]
open(OUT + "/tab2_completion.txt", "w", encoding="utf-8").write(tail.strip() + "\n")
tokens = [t for t in re.split(r"\s+", tail.strip()) if t]
present = [x for x in TAB_EXPECT if x in tokens]
music_hits = [x for x in MUSIC if x in tokens]
res["tab_tokens"] = tokens
res["tab_present"] = present
res["tab_music_hits"] = music_hits
K.C(res, "tab_13_official_entries", len(tokens) == 13 and len(present) == 13,
    tokens)
K.C(res, "tab_exact_official_set", set(tokens) == set(TAB_EXPECT), tokens)
K.C(res, "tab_zero_music", not music_hits, music_hits)

# ---- S1 menus vs Boot #52 baseline ----
BOOT52 = K.S + "/board34_wp12c52/20_g2"
s1 = {}
for c in ["/interface ethernet switch print",
          "/interface ethernet switch host print",
          "/interface ethernet switch port print",
          "/interface ethernet switch port-isolation print",
          "/interface ethernet switch rule print",
          "/interface ethernet switch vlan print",
          "/interface ethernet switch reset-counters numbers=0"]:
    try:
        s1[c] = s.run(c, timeout=25)
    except Exception as ex:  # noqa: BLE001
        s1[c] = "<RUNNER-ERROR %s>" % ex
json.dump(s1, open(OUT + "/s1_menus_followup.json", "w"), indent=1, ensure_ascii=False)
def norm(t):
    return re.sub(r"\s+", " ", (t or "").replace("\r", " ")).strip()
base = {}
for name, f in [("root", "pre_root_print.txt"), ("host", "pre_host_print.txt"),
                ("port", "pre_port_print.txt"), ("rule", "pre_rule_print.txt"),
                ("vlan", "pre_vlan_print.txt")]:
    p = BOOT52 + "/" + f
    base[name] = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""
root_ok = "switch1" in (s1["/interface ethernet switch print"] or "") and \
          "MT7531" in (s1["/interface ethernet switch print"] or "")
host_ok = "00:00:00:00:00:00" in (s1["/interface ethernet switch host print"] or "")
port_ok = all(x in (s1["/interface ethernet switch port print"] or "")
              for x in ("lan2", "lan3", "lan4", "switch1-cpu"))
iso_ok = all(x in (s1["/interface ethernet switch port-isolation print"] or "")
             for x in ("lan2", "lan3", "lan4", "switch1-cpu"))
rule_empty = norm(s1["/interface ethernet switch rule print"]) == ""
vlan_empty = norm(s1["/interface ethernet switch vlan print"]) == ""
K.C(res, "s1_root_switch1_mt7531", root_ok, (s1["/interface ethernet switch print"] or "")[:200])
K.C(res, "s1_host_baseline_row", host_ok, (s1["/interface ethernet switch host print"] or "")[:200])
K.C(res, "s1_port_official_entries", port_ok, "")
K.C(res, "s1_port_isolation_official_entries", iso_ok, "")
K.C(res, "s1_rule_empty", rule_empty, s1["/interface ethernet switch rule print"][:120])
K.C(res, "s1_vlan_empty", vlan_empty, s1["/interface ethernet switch vlan print"][:120])
# reset-counters on the real board succeeds silently (Boot #44 baseline
# TC-INTERFACE-ETHERNET-SWITCH-RESET-COUNTERS: empty output = PASS)
K.C(res, "s1_reset_counters_board_baseline_empty",
    norm(s1["/interface ethernet switch reset-counters numbers=0"]) == "",
    s1["/interface ethernet switch reset-counters numbers=0"][:200])
# port output differs from Boot #52 only by the expected lan3 R flag
p_now = norm(s1["/interface ethernet switch port print"])
p_base = norm(base["port"])
diff_expected = p_now.replace(" lan3 ", " lan3 ") != p_base
K.C(res, "s1_port_matches_boot52_modulo_lan3_link",
    p_now.replace("R lan3", "lan3") == p_base.replace("R lan3", "lan3"),
    {"now": p_now[:240], "boot52": p_base[:240]})

# ---- C5 ATU dump x3 ----
atu = []
for i in range(3):
    t0 = time.time(); o, e = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)
    dt = time.time() - t0
    atu.append({"i": i, "dt": round(dt, 3), "err": e, "out": o or "",
                "count": (re.search(r"count=(\d+)", o or "") or [None, None])[1],
                "table": (re.search(r"table=(\d+)", o or "") or [None, None])[1],
                "truncated": (re.search(r"truncated=(\d+)", o or "") or [None, None])[1],
                "seq": (re.search(r"seq=(\d+)", o or "") or [None, None])[1]})
open(OUT + "/c5_atu_dump_followup.json", "w").write(json.dumps(atu, indent=2))
c5_ok = all(a["err"] is None and a["count"] and a["table"] == "2048"
            and a["truncated"] == "0" for a in atu)
seqs = [int(a["seq"]) for a in atu if a["seq"] and a["seq"].isdigit()]
K.C(res, "c5_atu_dump_3x_ok", bool(c5_ok), [(a["count"], a["table"], a["truncated"], a["seq"]) for a in atu])
K.C(res, "c5_seq_monotonic", len(seqs) == 3 and seqs[0] < seqs[1] < seqs[2], seqs)

# ---- C6 static FDB add/remove on lan2 ----
BR = "br-b53"; MAC = "02:dd:57:38:c6:01"
c6 = {}
c6["bridge_add"] = s.run("/interface bridge add name=%s protocol-mode=none comment=c53" % BR, timeout=25)
c6["port_add"] = s.run("/interface bridge port add bridge=%s interface=lan2 comment=c53" % BR, timeout=25)
c6["port_print"] = s.run("/interface bridge port print detail where interface=lan2", timeout=25)
c6["atu_before"] = (K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)[0] or "")
c6["host_add"] = s.run("/interface bridge host add mac-address=%s bridge=%s interface=lan2 comment=c53" % (MAC, BR), timeout=25)
c6["host_print"] = s.run("/interface bridge host print detail where mac-address=%s" % MAC, timeout=25)
c6["atu_add"] = (K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)[0] or "")
c6["host_remove"] = s.run("/interface bridge host remove [find where mac-address=%s]" % MAC, timeout=25)
c6["host_print_after"] = s.run("/interface bridge host print detail where mac-address=%s" % MAC, timeout=25)
c6["atu_remove"] = (K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)[0] or "")
c6["cleanup_host"] = s.run("/interface bridge host remove [find where comment=c53]", timeout=20)
c6["cleanup_port"] = s.run("/interface bridge port remove [find where comment=c53]", timeout=20)
c6["cleanup_bridge"] = s.run("/interface bridge remove [find name=%s]" % BR, timeout=20)
c6["bridge_final"] = s.run("/interface bridge print", timeout=20)
open(OUT + "/c6_fdb_followup.json", "w").write(json.dumps(c6, indent=2))
add_line = [ln for ln in c6["atu_add"].split("\n") if MAC in ln]
rem_line = [ln for ln in c6["atu_remove"].split("\n") if MAC in ln]
K.C(res, "c6_host_entry_present_after_add", MAC in (c6["host_print"] or ""), (c6["host_print"] or "")[:300])
K.C(res, "c6_atu_static_entry_add", bool(add_line) and "0x04" in add_line[0] and "1" in add_line[0], add_line[:2])
K.C(res, "c6_host_entry_gone_after_remove", MAC not in (c6["host_print_after"] or ""), (c6["host_print_after"] or "")[:200])
K.C(res, "c6_atu_entry_gone_after_remove", not rem_line, rem_line[:2])
K.C(res, "c6_cleanup_no_bridge", "br-b53" not in (c6["bridge_final"] or ""), (c6["bridge_final"] or "")[:200])

# ---- crash scan ----
crash, _ = K.dbg("dmesg | busybox grep -cE \"Oops|BUG:|kernel panic|Call trace\"; "
                 "dmesg | busybox grep -E \"Oops|BUG:|kernel panic|Call trace\" | tail -n 8; echo CRASH3_END", timeout=25)
open(OUT + "/dmesg_after_sw13_followup.txt", "w").write(crash or "")
K.C(res, "zero_crash_after_sw13", bool(crash) and "CRASH3_END" in crash and not any(
    x in crash for x in ("Oops", "BUG:", "kernel panic", "Call trace")), (crash or "")[:300])
try: s.close()
except Exception: pass
log.close()
json.dump(res, open(OUT + "/result_followup.json", "w"), indent=2, ensure_ascii=False)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("SW13B_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]: print("FAIL", k, v.get("detail", ""))
