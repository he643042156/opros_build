#!/usr/bin/env python3
"""SW-13: classify 40-probe results and compare S1 7-menu outputs.

Usage:
  sw13_classify.py <probe.json> <label> <out.json>
  sw13_classify.py --compare <reverted.json> <control.json> <out.txt>
"""
import json
import re
import sys

PROBES = [
    "acl", "acl/policer", "dscp-qos-map", "dscp-to-dscp", "egress-vlan-tag",
    "egress-vlan-translation", "ingress-port-policer",
    "ingress-vlan-translation", "l3hw-settings", "l3hw-settings/advanced",
    "l3hw-settings/advanced/monitor", "l3hw-settings/monitor",
    "mac-based-vlan", "multicast-fdb", "one2one-vlan-switching",
    "policer-qos-map", "port-leakage", "protocol-based-vlan", "qos",
    "qos-group", "qos/map", "qos/map/ip", "qos/map/vlan", "qos/monitor",
    "qos/port", "qos/port/reset-counters", "qos/priority-flow-control",
    "qos/profile", "qos/reset-counters", "qos/settings", "qos/tx-manager",
    "qos/tx-manager/queue", "reserved-fdb", "rule/reset-counters",
    "rule/reset-counters-all", "shaper", "stats", "trunk", "unicast-fdb",
    "unicast-fdb/flush",
]
S1 = [
    "/interface ethernet switch print",
    "/interface ethernet switch host print",
    "/interface ethernet switch port print",
    "/interface ethernet switch port-isolation print",
    "/interface ethernet switch rule print",
    "/interface ethernet switch vlan print",
    "/interface ethernet switch reset-counters numbers=0",
]
PROMPT = re.compile(r"in@[A-Za-z0-9_.-]+\]")


def clean_out(text, cmd):
    keep = []
    for ln in (text or "").split("\n"):
        s = ln.strip()
        if not s:
            continue
        if PROMPT.search(s):
            continue
        if s.startswith("<") and s.endswith(">"):
            continue
        if s.startswith(":put "):
            continue
        if cmd.strip() and s == cmd.strip():
            continue
        keep.append(ln.rstrip())
    return "\n".join(keep)


def classify(out, cmd=""):
    low = (out or "").lower()
    if "bad command name" in low:
        return "bad_command"
    if "syntax error" in low:
        return "syntax_error"
    if ("expected end of command" in low or "no such command" in low
            or "bad parameter" in low):
        return "bad_command_variant"
    if not clean_out(out, cmd).strip():
        return "empty"
    return "table"


def probe_cmd(p):
    return "/interface ethernet switch %s print" % p


def do_probe(path, label, outj):
    data = json.load(open(path))
    results = {}
    counts = {"empty": 0, "table": 0, "absent": 0}
    for p in PROBES:
        cmd = probe_cmd(p)
        out = data.get(cmd, "<MISSING>")
        cls = classify(out, cmd)
        if cls in ("bad_command", "syntax_error", "bad_command_variant"):
            counts["absent"] += 1
        else:
            counts[cls] += 1
        results[p] = {"class": cls, "out": out,
                      "clean": clean_out(out, cmd), "cmd": cmd}
    ctrl = data.get("/interface ethernet switch definitelynotamenu print", "")
    ctrl_cls = classify(ctrl, "/interface ethernet switch definitelynotamenu print")
    print("== %s: absent=%d empty=%d table=%d (control=%s)"
          % (label, counts["absent"], counts["empty"], counts["table"], ctrl_cls))
    for p in PROBES:
        v = results[p]
        first = (v["out"] or "").strip().split("\n")[0][:80]
        print("  %-32s %-18s %s" % (p, v["class"], first))
    json.dump({"label": label, "counts": counts, "control": ctrl,
               "control_class": ctrl_cls, "probes": results},
              open(outj, "w"), indent=1, ensure_ascii=False)
    print("wrote", outj)
    return counts


def do_compare(rev_path, ctl_path, outp):
    rev = json.load(open(rev_path))
    ctl = json.load(open(ctl_path))
    mism = []
    lines = []
    for cmd in S1:
        ro = clean_out(rev.get(cmd, "<MISSING>"), cmd)
        co = clean_out(ctl.get(cmd, "<MISSING>"), cmd)
        ok = (ro == co and ro != "<MISSING>")
        if not ok:
            mism.append(cmd)
        lines.append("%-58s %s" % (cmd, "IDENTICAL" if ok else "MISMATCH")
                     + "  rev=%r ctl=%r" % (ro[:120], co[:120]))
        print(lines[-1])
    text = ("SW-13 S1 seven-menu regression (reverted vs control)\n"
            + "\n".join(lines) + "\n\nmismatches=%d %r\nVERDICT: %s\n"
            % (len(mism), mism, "PASS" if not mism else "FAIL"))
    open(outp, "w").write(text)
    print("wrote", outp)
    return 0 if not mism else 1


if __name__ == "__main__":
    if sys.argv[1] == "--compare":
        sys.exit(do_compare(sys.argv[2], sys.argv[3], sys.argv[4]))
    do_probe(sys.argv[1], sys.argv[2], sys.argv[3])
