#!/usr/bin/env python3
"""SW-13: machine check of `/interface ethernet switch` TAB completion.

Token-set model: extract every whitespace-delimited token from the dedicated
completion transcript, intersect with the 31-entry known universe, and compare
exactly against the expected set.

Usage: sw13_completion_check.py <raw_transcript> <reverted|control> <out.txt>
"""
import re
import sys

MUSIC = ["acl", "dscp-qos-map", "dscp-to-dscp", "egress-vlan-tag",
         "egress-vlan-translation", "ingress-port-policer",
         "ingress-vlan-translation", "mac-based-vlan", "multicast-fdb",
         "one2one-vlan-switching", "policer-qos-map", "port-leakage",
         "protocol-based-vlan", "qos-group", "reserved-fdb", "shaper",
         "trunk", "unicast-fdb"]
COMMON = ["host", "port", "port-isolation", "rule", "vlan", "edit", "export",
          "find", "print", "reset", "reset-counters", "set", "unset"]
UNIVERSE = set(COMMON) | set(MUSIC)

path, mode, outp = sys.argv[1], sys.argv[2], sys.argv[3]
txt = open(path, encoding="latin1").read()
txt = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>]", "", txt)
txt = txt.replace("\r", "")
# Tokens: split on whitespace, then split each token on "/" so that the
# path-suffixed first completion entry (e.g. "/interface ethernet switch/host")
# contributes "host".  Only universe members are retained.
tokens = set()
for w in re.split(r"\s+", txt):
    for comp in w.split("/"):
        if comp in UNIVERSE:
            tokens.add(comp)
got = tokens & UNIVERSE
want = set(COMMON) if mode == "reverted" else UNIVERSE

# Terminal column wrap can split a word across lines (observed:
# "policer" / "-qos-map"); whitespace-stripped substring matching recovers it.
stripped = re.sub(r"\s+", "", txt)
missing = sorted(t for t in want if t not in stripped)
wrap_joined = sorted(t for t in want if t not in got and t in stripped)
extra = sorted(got - want)
# Music-absence assertion for the reverted profile (no false-positive-prone
# token is a substring of another Music token; see report note).
music_leak = []
if mode == "reverted":
    music_leak = sorted(m for m in MUSIC if m in stripped)

lines = []
lines.append("SW-13 completion check (%s)" % mode)
lines.append("transcript: %s" % path)
lines.append("expected: %d entries (%s)" % (len(want), "S1 only" if mode == "reverted" else "S1 + 18 Music"))
lines.append("observed exact universe tokens: %d -> %s" % (len(got), " ".join(sorted(got))))
lines.append("wrap-joined (present after whitespace strip): %r" % (wrap_joined,))
lines.append("missing (substring): %r" % (missing,))
lines.append("unexpected exact tokens: %r" % (extra,))
if mode == "reverted":
    lines.append("Music tokens leaked into listing: %r" % (music_leak,))
ok = (not missing) and (not extra) and (not music_leak)
lines.append("VERDICT: %s" % ("PASS" if ok else "FAIL"))
open(outp, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if ok else 1)
