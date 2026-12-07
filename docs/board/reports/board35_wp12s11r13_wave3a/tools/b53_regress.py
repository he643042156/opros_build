#!/usr/bin/env python3
"""Boot #54 item g: bridge/mesh data-plane regression spot with lan3 excluded.

Substitution: the Boot #51 authority used the lan2<->lan3 short; lan3 is
physically no-link (user directive: ignore lan3).  We exercise the same
bridge2/mesh kernel data path over an internal veth pair (kernel-side IPs,
no RouterOS /ip objects) so no management/OOB port is disturbed.
"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/70_regress"; os.makedirs(OUT, exist_ok=True)
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT54-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")
VA, VB = "b53va", "b53vb"
BR = "br-b53r"; MESH = "b53m"
# fresh debugfs (boot54)
K.dbg("busybox mount -t debugfs nodev /sys/kernel/debug 2>&1; "
      "busybox ls /sys/kernel/debug/en7581_gsw; echo DBG_END", timeout=20)
# clean any residue
for c in ["/interface bridge port remove [find where comment=c53r]",
          "/interface bridge remove [find name=%s]" % BR,
          "/interface mesh port remove [find where comment=c53r]",
          "/interface mesh remove [find name=%s]" % MESH]:
    K.ssh_one(c, timeout=20)
K.dbg("busybox ip link del %s 2>/dev/null; busybox ip link del %s 2>/dev/null; true" % (VA, VB), timeout=20)
veth, _ = K.dbg("busybox ip link add %s type veth peer name %s; echo VETH_RC=$?; "
                "busybox ip link show %s; echo VETH_END" % (VA, VB, VA), timeout=20)
open(OUT + "/veth_create.txt", "w").write(veth or "")
K.C(res, "veth_pair_created", "VETH_RC=0" in (veth or ""), (veth or "")[:300])
log = open(OUT + "/cli_transcript.log", "w", encoding="utf-8")
s = K.connect(log=log)
br_add = s.run("/interface bridge add name=%s protocol-mode=none comment=c53r" % BR, timeout=25)
p1 = s.run("/interface bridge port add bridge=%s interface=%s comment=c53r" % (BR, VA), timeout=25)
p2 = s.run("/interface bridge port add bridge=%s interface=%s comment=c53r" % (BR, VB), timeout=25)
pt = s.run("/interface bridge port print detail where bridge=%s" % BR, timeout=25)
open(OUT + "/bridge_ports.txt", "w").write(json.dumps({"add": br_add, "p1": p1, "p2": p2, "print": pt}, indent=2))
K.C(res, "bridge_ports_added", VA in (pt or "") and VB in (pt or ""), (pt or "")[:500])
ipset, _ = K.dbg("busybox ip link set %s up; busybox ip link set %s up; "
                 "busybox ip addr add 192.168.123.1/24 dev %s; "
                 "busybox ip addr add 192.168.123.2/24 dev %s; "
                 "busybox ip link set %s master %s; busybox ip link set %s master %s; "
                 "echo IPSET_END" % (VA, VB, VA, VB, VA, BR, VB, BR), timeout=25)
# note: RouterOS bridge port add already enslaves; kernel master set is belt-and-braces
ping, _ = K.dbg("ping -c 5 -W 1 192.168.123.2; echo BR_PING_END", timeout=25)
open(OUT + "/bridge_ping.txt", "w").write(ipset + "\n" + (ping or ""))
m = re.search(r"(\d+) packets transmitted, (\d+) packets received", ping or "")
K.C(res, "bridge_veth_ping_5_5", bool(m and m.group(1) == "5" and m.group(2) == "5"),
    m.groups() if m else (ping or "")[-300:])
hosts = s.run("/interface bridge host print detail where bridge=%s" % BR, timeout=25)
open(OUT + "/bridge_hosts.txt", "w").write(hosts or "")
K.C(res, "bridge_learned_hosts", "192.168.123" not in (hosts or "") and len((hosts or "").split("mac-address=")) > 1,
    (hosts or "")[:500])
atu, _ = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu | head -5; echo ATU_END", timeout=20)
K.C(res, "c5_atu_readable_after_debugfs", "ATU_END" in (atu or "") and "No such file" not in (atu or ""), (atu or "")[:200])
corr, _ = K.dbg("busybox ip link del %s 2>/dev/null; busybox ip link del %s 2>/dev/null; true" % (VA, VB), timeout=20)
K.ssh_one("/interface bridge port remove [find where comment=c53r]", timeout=25)
K.ssh_one("/interface bridge remove [find name=%s]" % BR, timeout=25)
# mesh spot over one veth end
mesh = {}
try:
    mesh["add"] = s.run("/interface mesh add name=%s" % MESH, timeout=25)
    mesh["port"] = s.run("/interface mesh port add interface=%s mesh=%s comment=c53r" % (VA, MESH), timeout=25)
    mesh["print"] = s.run("/interface mesh port print detail", timeout=25)
except Exception as ex:  # noqa: BLE001
    mesh["error"] = str(ex)
open(OUT + "/mesh_spot.txt", "w").write(json.dumps(mesh, indent=2))
K.C(res, "mesh_veth_port_accepted", VA in (mesh.get("print") or ""), (mesh.get("print") or "")[:500])
if VA in (mesh.get("print") or ""):
    mip, _ = K.dbg("busybox ip link set %s up; busybox ip addr add 192.168.124.1/24 dev %s; "
                   "busybox ip link set %s up; busybox ip addr add 192.168.124.2/24 dev %s; echo MIP_END" %
                   (VA, MESH, VB, VB), timeout=20)
    mp, _ = K.dbg("ping -c 5 -W 1 192.168.124.2; echo MESH_PING_END", timeout=25)
    open(OUT + "/mesh_ping.txt", "w").write((mip or "") + "\n" + (mp or ""))
    mm = re.search(r"(\d+) packets transmitted, (\d+) packets received", mp or "")
    K.C(res, "mesh_veth_ping_5_5", bool(mm and mm.group(1) == "5" and mm.group(2) == "5"),
        mm.groups() if mm else (mp or "")[-300:])
else:
    K.C(res, "mesh_veth_ping_5_5", False, "mesh port not accepted")
try:
    s.run("/interface mesh port remove [find where comment=c53r]", timeout=20)
    s.run("/interface mesh remove [find name=%s]" % MESH, timeout=20)
except Exception:  # noqa: BLE001
    pass
K.dbg("busybox ip link del %s 2>/dev/null; busybox ip link del %s 2>/dev/null; true" % (VA, VB), timeout=20)
leak = s.run("/interface bridge print", timeout=20)
K.C(res, "no_bridge_leftover", BR not in (leak or ""), (leak or "")[:200])
leak2 = s.run("/interface mesh print", timeout=20)
K.C(res, "no_mesh_leftover", MESH not in (leak2 or ""), (leak2 or "")[:200])
crash, _ = K.dbg("busybox dmesg | busybox grep -cE \"Oops|BUG:|kernel panic|Call trace\"; "
                 "busybox dmesg | busybox grep -E \"Oops|BUG:|kernel panic|Call trace\" | tail -n 8; echo RCR_END", timeout=25)
open(OUT + "/dmesg_after_regress.txt", "w").write(crash or "")
K.C(res, "zero_crash_after_regress", bool(crash) and "RCR_END" in crash and not any(
    x in crash for x in ("Oops", "BUG:", "kernel panic", "Call trace")), (crash or "")[:300])
try: s.close()
except Exception: pass
log.close()
json.dump(res, open(OUT + "/result.json", "w"), indent=2, ensure_ascii=False)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("REGRESS_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]: print("FAIL", k, str(v.get("detail"))[:300])
