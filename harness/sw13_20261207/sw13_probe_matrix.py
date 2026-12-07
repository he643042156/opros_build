#!/usr/bin/env python3
"""SW-13: drive the 40-probe matrix + S1 7-menu regression in one CLI session.

Usage: sw13_probe_matrix.py <port> <label>   # label e.g. reverted / control
Writes <label>_matrix.json and <label>_matrix_raw.txt in CWD.
"""
import json
import subprocess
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
port, label = sys.argv[1], sys.argv[2]
cmds = ["/interface ethernet switch definitelynotamenu print"]
cmds += ["/interface ethernet switch %s print" % p for p in PROBES]
cmds += S1
p = subprocess.run([sys.executable, "-I", "sw13_cli.py", port,
                    "%s_matrix.json" % label, "%s_matrix_raw.txt" % label]
                   + cmds)
sys.exit(p.returncode)
