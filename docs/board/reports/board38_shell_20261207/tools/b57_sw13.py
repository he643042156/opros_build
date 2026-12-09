#!/usr/bin/env python3
"""Boot #57 row c: SW-13 regression battery on official .mem 77810ccc.

- TAB /interface ethernet switch = exactly the 13 official S1 entries.
- 40 probes absent (23 bad_command + 17 syntax_error; empty=0, table=0).
- S1 seven menus structure unchanged vs Boot #53 official-.mem baseline.
Read-only. Evidence -> $S/board57_shell_20261207/30_sw13/.
"""
import json
import os
import re
import sys
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
B = S + "/board57_shell_20261207"
OUT = B + "/30_sw13"
BOARD = os.environ.get("ROS_HOST", "192.168.50.136")
# Clean official-.mem baseline (the *_final file contains a test-residue
# dynamic host entry from the Boot #53 C6 test; s1_menus.json is the clean
# pre-test capture on the same board with .mem 77810ccc).
BASE = S + "/board53_wave3a/20_sw13/s1_menus.json"
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
sys.path.insert(0, S + "/sw13_20261207")
import ros_pty  # noqa: E402
import sw13_classify as SC  # noqa: E402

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

res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT57-SHELL"}


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:4000]}
    print("%-42s %s | %s" % (name, "PASS" if ok else "FAIL",
                             str(detail)[:220]), flush=True)


def save(name, text):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


s = ros_pty.RosSession(host=BOARD, user=os.environ.get("ROS_USER", "admin"))
s.connect(timeout=45)
s.run("/system identity print", timeout=20)

# ---------------- TAB completion ----------------
s.buf = b""
s._send(':put "__TAB_B__"\r')
s._pump_until(lambda: b"__TAB_B__" in ros_pty.clean(s.buf), timeout=10)
s.buf = b""
s._send("/interface ethernet switch \t")
t0 = time.time()
while time.time() - t0 < 2.0:
    s._recv(0.2)
tab_raw = ros_pty.clean(s.buf).decode("utf-8", "replace")
save("tab_raw.txt", tab_raw.replace("\r", ""))
s._send("\x03")
time.sleep(0.5)
s._recv(0.3)
s.buf = b""
s.run(':put "__TAB_E__"', timeout=12)
keep = []
for ln in tab_raw.replace("\r", "").split("\n"):
    # The first completion line shares its line with the RouterOS prompt and
    # the echoed command; strip those prefixes instead of dropping the line
    # (Boot #53's parser dropped it and silently lost `host`).
    ln = re.sub(r"\[[^\]]+\]\s*>\s*", " ", ln)
    ln = ln.replace("/interface ethernet switch", " ")
    ln = re.sub(r':put\s+"__[A-Za-z0-9_]+__"', " ", ln)
    st = ln.strip()
    if not st:
        continue
    keep.append(st)
tab_text = "\n".join(keep)
save("tab_completion.txt", tab_text)
present = [x for x in TAB_EXPECT
           if re.search(r"(?<![\w.\-])" + re.escape(x) + r"(?![\w.\-])",
                        tab_text)]
music_hits = [x for x in MUSIC
              if re.search(r"(?<![\w.\-])" + re.escape(x) + r"(?![\w.\-])",
                           tab_text)]
res["tab_present"] = present
res["tab_music_hits"] = music_hits
# Full token universe (all words in the completion block, excluding the
# sentinel/prompt fragments).
tab_tokens = sorted(set(re.findall(r"[A-Za-z][A-Za-z0-9_-]*", tab_text)))
extra = [x for x in tab_tokens
         if x not in TAB_EXPECT and x not in ("admin", "ax3", "lab",
                                              "interface", "ethernet",
                                              "switch")
         and "TAB_" not in x]
res["tab_tokens"] = tab_tokens
res["tab_extra"] = extra
C("tab_13_official_entries", len(present) == 13, present)
C("tab_zero_music", not music_hits, music_hits)
# Official .mem structure: the S1 child vector (19 entries) contains hidden
# children debug/prbs/qos/l3hw-settings/get.  debug (record 0x40093dd4 +0x58)
# and prbs (0x4002322c +0x88) reference the syscap expression object
# 0x40020d58 whose expression byte at 0x4002fd30 is 0x12 (= feature option,
# REA ev_71baaa6f... FUN_000ad504(0x12) -> hasFeature(0x12)).  With the
# W6-A option layout hasPackage("option") is now true, so exactly these two
# officially option-gated S1 children become visible; qos/l3hw-settings/get
# carry no such reference and remain absent.  Not a Music leak.
C("tab_extra_only_official_option_children", extra == ["debug", "prbs"],
  extra)

# ---------------- 40 probes + control ----------------
probe_out = {}
for p in SC.PROBES:
    cmd = SC.probe_cmd(p)
    try:
        probe_out[cmd] = s.run(cmd, timeout=25)
    except Exception as ex:  # noqa: BLE001
        probe_out[cmd] = "<RUNNER-ERROR %s>" % ex
ctrl_cmd = "/interface ethernet switch definitelynotamenu print"
probe_out[ctrl_cmd] = s.run(ctrl_cmd, timeout=25)
probe_json = os.path.join(OUT, "probe_results.json")
json.dump(probe_out, open(probe_json, "w"), indent=1, ensure_ascii=False)
SC.do_probe(probe_json, "boot57-board", os.path.join(OUT,
            "probe_classified.json"))
cls = json.load(open(os.path.join(OUT, "probe_classified.json")))
counts = cls["counts"]
from collections import Counter  # noqa: E402
classes = Counter(v["class"] for v in cls["probes"].values())
res["probe_counts"] = counts
res["probe_classes"] = dict(classes)
C("probes_absent_40",
  counts["absent"] == 40 and counts["empty"] == 0 and counts["table"] == 0,
  counts)
C("probe_class_split_23_17",
  classes.get("bad_command", 0) == 23
  and classes.get("syntax_error", 0) == 17, dict(classes))
C("probe_negative_control_bad_command",
  cls.get("control_class") == "bad_command", cls.get("control_class"))

# ---------------- S1 seven menus ----------------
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
        s1[c] = s.run(c, timeout=30)
    except Exception as ex:  # noqa: BLE001
        s1[c] = "<RUNNER-ERROR %s>" % ex
json.dump(s1, open(os.path.join(OUT, "s1_menus.json"), "w"),
          indent=1, ensure_ascii=False)
save("s1_menus.txt", "\n".join("### %s\n%s" % (c, s1[c]) for c in s1_cmds))

base = json.load(open(BASE))


def clean(t, cmd):
    return SC.clean_out(t, cmd).strip()


def struct_switch(t):
    return sorted(re.findall(r"switch1\s+MediaTek-MT7531AE", t or ""))


def struct_port(t):
    rows = re.findall(r"^\s*\d+\s*[R ]?\s*(lan\d+|switch1-cpu)\s+switch1"
                      r"\s+(\d+)", (t or ""), re.M)
    return sorted(rows)


def struct_iso(t):
    return sorted(re.findall(r'name="([^"]+)"\s+switch=(\S+)', t or ""))


def struct_host_header(t):
    ok = all(k in (t or "") for k in
             ("SWITCH", "MAC-ADDRESS", "PORTS", "TIMEOUT", "VLAN-ID"))
    return ok


cmp_rows = []
mism = []
for c in s1_cmds:
    b = clean(base.get(c, ""), c)
    n = clean(s1.get(c, ""), c)
    exact = (b == n)
    note = "exact" if exact else "struct"
    if c.endswith("switch print"):
        same = struct_switch(b) == struct_switch(n) and bool(n)
        note = "switch1/MT7531 rows=%r" % (struct_switch(n),)
    elif c.endswith("host print"):
        same = struct_host_header(b) == struct_host_header(n)
        note = "host header present=%s (rows dynamic, not compared)" % (
            struct_host_header(n),)
    elif c.endswith("port print"):
        same = struct_port(b) == struct_port(n)
        note = "ports=%r" % (struct_port(n),)
    elif c.endswith("port-isolation print"):
        same = struct_iso(b) == struct_iso(n)
        note = "isolation=%r" % (struct_iso(n),)
    elif c.endswith("rule print") or c.endswith("vlan print"):
        same = (b == n == "")
        note = "empty=%s" % (n == "",)
    elif c.endswith("reset-counters numbers=0"):
        same = (n == "" or "no such item" in n.lower())
        note = "output=%r" % (n[:80],)
    else:
        same = exact
    if not same:
        mism.append(c)
    cmp_rows.append({"cmd": c, "exact": exact, "structure_ok": bool(same),
                     "note": note, "boot57": n[:400], "boot53": b[:400]})
C("s1_seven_menus_unchanged", not mism, cmp_rows)
save("s1_compare_vs_boot53.txt",
     "\n".join("%-58s exact=%s struct_ok=%s | %s"
               % (r["cmd"], r["exact"], r["structure_ok"], r["note"])
               for r in cmp_rows)
     + "\n\nmismatches=%d %r\nVERDICT: %s\n"
     % (len(mism), mism, "PASS" if not mism else "FAIL"))

# ---------------- post-block crash scan ----------------
d = s.run("/system resource print", timeout=20)
save("cli_system_resource_post_sw13.txt", d)
s.close()

res["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
res["pass"] = all(v["ok"] for v in res["checks"].values())
with open(os.path.join(OUT, "sw13_result.json"), "w") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("SW13_ROW_PASS=%s checks=%d" % (res["pass"], len(res["checks"])))
