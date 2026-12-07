#!/usr/bin/env python3
"""Boot #53 SW-13 final evaluation: parse the captured TAB listing, re-read
S1 menus after C6 cleanup, and evaluate C6 evidence case-insensitively."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/20_sw13"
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

# ---- TAB from captured raw ----
raw = open(OUT + "/tab2_raw.txt", encoding="utf-8", errors="replace").read()
flat = raw.replace("\r", " ").replace("\n", " ")
start = flat.find("/interface ethernet switch ")
end = flat.find("[admin@", start + 1)
region = flat[start + len("/interface ethernet switch "):end if end > 0 else None]
region = re.sub(r"\s+", " ", region).strip()
open(OUT + "/tab_final_completion.txt", "w", encoding="utf-8").write(region + "\n")
tokens = [t for t in region.split(" ") if t]
present = [x for x in TAB_EXPECT if x in tokens]
music_hits = [x for x in MUSIC if x in tokens]
res["tab_region"] = region
res["tab_tokens"] = tokens
K.C(res, "tab_13_official_entries", len(tokens) == 13 and len(present) == 13, tokens)
K.C(res, "tab_exact_official_set", set(tokens) == set(TAB_EXPECT), tokens)
K.C(res, "tab_zero_music", not music_hits, music_hits)

# ---- fresh S1 read after C6 cleanup ----
log = open(OUT + "/cli_transcript_s1_final.log", "w", encoding="utf-8")
s = K.connect(log=log)
time.sleep(2)
s1 = {}
for c in ["/interface ethernet switch print",
          "/interface ethernet switch host print",
          "/interface ethernet switch port print",
          "/interface ethernet switch port-isolation print",
          "/interface ethernet switch rule print",
          "/interface ethernet switch vlan print",
          "/interface ethernet switch reset-counters numbers=0",
          "/interface bridge print",
          "/interface bridge port print",
          "/interface bridge host print"]:
    try:
        s1[c] = s.run(c, timeout=25)
    except Exception as ex:  # noqa: BLE001
        s1[c] = "<RUNNER-ERROR %s>" % ex
json.dump(s1, open(OUT + "/s1_menus_final.json", "w"), indent=1, ensure_ascii=False)
def norm(t): return re.sub(r"\s+", " ", (t or "").replace("\r", " ")).strip()
root = s1["/interface ethernet switch print"]
host = s1["/interface ethernet switch host print"]
port = s1["/interface ethernet switch port print"]
iso = s1["/interface ethernet switch port-isolation print"]
rule = s1["/interface ethernet switch rule print"]
vlan = s1["/interface ethernet switch vlan print"]
reset = s1["/interface ethernet switch reset-counters numbers=0"]
K.C(res, "s1_root_switch1_mt7531", "switch1" in root and "MT7531" in root, root[:200])
# Boot #52 baseline host table had exactly the 00:00 placeholder row; a
# dynamic C6 spot entry may still be aging. Require no C6 test MAC now.
host_clean = "02:DD:57:38:C6:01" not in host.upper()
K.C(res, "s1_host_no_c6_residue", host_clean, host[:300])
K.C(res, "s1_host_baseline_00_row_or_empty",
    ("00:00:00:00:00:00" in host) or norm(host) == "", host[:300])
K.C(res, "s1_port_official_entries", all(x in port for x in ("lan2", "lan3", "lan4", "switch1-cpu")), "")
K.C(res, "s1_port_isolation_official_entries", all(x in iso for x in ("lan2", "lan3", "lan4", "switch1-cpu")), "")
K.C(res, "s1_rule_empty", norm(rule) == "", rule[:120])
K.C(res, "s1_vlan_empty", norm(vlan) == "", vlan[:120])
K.C(res, "s1_reset_counters_board_baseline_empty", norm(reset) == "", reset[:120])
K.C(res, "no_bridge_leftover", norm(s1["/interface bridge print"]) == "", s1["/interface bridge print"][:200])
K.C(res, "no_bridge_port_leftover", norm(s1["/interface bridge port print"]) == "", s1["/interface bridge port print"][:200])
K.C(res, "no_bridge_host_leftover", "C6:01" not in s1["/interface bridge host print"].upper(), s1["/interface bridge host print"][:200])
# port line vs Boot52 baseline modulo lan3 link state
base = open(K.S + "/board34_wp12c52/20_g2/pre_port_print.txt", encoding="utf-8", errors="replace").read()
p_now = norm(port); p_base = norm(base)
K.C(res, "s1_port_matches_boot52_modulo_lan3_link",
    p_now.replace("R lan3", "lan3") == p_base.replace("R lan3", "lan3"),
    {"now": p_now[:240], "boot52": p_base[:240]})
try: s.close()
except Exception: pass
log.close()

# ---- C6 evaluation from follow-up evidence (case-insensitive) ----
c6 = json.load(open(OUT + "/c6_fdb_followup.json"))
MACU = "02:DD:57:38:C6:01"
hp = c6.get("host_print", "").upper()
add_atu = c6.get("atu_add", "")
rem_atu = c6.get("atu_remove", "")
add_line = [ln for ln in add_atu.split("\n") if MACU in ln.upper()]
rem_line = [ln for ln in rem_atu.split("\n") if MACU in ln.upper()]
K.C(res, "c6_host_config_entry_present", MACU in hp, hp[:300])
K.C(res, "c6_atu_static_entry_add", bool(add_line) and "0X04" in add_line[0].upper() and add_line[0].rstrip().endswith("1"), add_line[:2])
K.C(res, "c6_atu_entry_gone_after_remove", not rem_line, rem_line[:2])
K.C(res, "c6_cleanup_no_bridge", "br-b53" not in (c6.get("bridge_final") or ""), "")

# ---- crash scan ----
crash, _ = K.dbg("dmesg | busybox grep -cE \"Oops|BUG:|kernel panic|Call trace\"; "
                 "dmesg | busybox grep -E \"Oops|BUG:|kernel panic|Call trace\" | tail -n 8; echo CRASH4_END", timeout=25)
open(OUT + "/dmesg_after_sw13_final.txt", "w").write(crash or "")
K.C(res, "zero_crash_after_sw13", bool(crash) and "CRASH4_END" in crash and not any(
    x in crash for x in ("Oops", "BUG:", "kernel panic", "Call trace")), (crash or "")[:300])
json.dump(res, open(OUT + "/result_final.json", "w"), indent=2, ensure_ascii=False)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("SW13C_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]: print("FAIL", k, v.get("detail", ""))
