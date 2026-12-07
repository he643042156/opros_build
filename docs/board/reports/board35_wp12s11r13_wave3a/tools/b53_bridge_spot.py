#!/usr/bin/env python3
"""Boot #54 item g substitute: bridge2 hardware FDB spot on lan2 (lan3
excluded), plus mesh control-plane spot (data-plane E: no lan2<->lan3 short,
kernel has no veth)."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/70_regress"; os.makedirs(OUT, exist_ok=True)
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT54-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")
BR = "br-b53g"; MAC = "02:DD:57:38:C6:02"; MESH = "b53m"
log = open(OUT + "/cli_transcript_spot.log", "w", encoding="utf-8")
s = K.connect(log=log)
c = {}
c["bridge_add"] = s.run("/interface bridge add name=%s protocol-mode=none comment=c53g" % BR, timeout=25)
c["port_add"] = s.run("/interface bridge port add bridge=%s interface=lan2 comment=c53g" % BR, timeout=25)
c["port_print"] = s.run("/interface bridge port print detail where bridge=%s" % BR, timeout=25)
c["atu_before"] = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)[0] or ""
c["host_add"] = s.run("/interface bridge host add mac-address=%s bridge=%s interface=lan2 comment=c53g" % (MAC, BR), timeout=25)
c["host_print"] = s.run("/interface bridge host print detail where mac-address=%s" % MAC, timeout=25)
c["atu_add"] = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)[0] or ""
c["host_remove"] = s.run("/interface bridge host remove [find where mac-address=%s]" % MAC, timeout=25)
c["atu_remove"] = K.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)[0] or ""
# mesh control-plane only (lan2 single port; no second link for data plane)
m = {}
m["add"] = s.run("/interface mesh add name=%s" % MESH, timeout=25)
m["port"] = s.run("/interface mesh port add interface=lan2 mesh=%s comment=c53g" % MESH, timeout=25)
m["print"] = s.run("/interface mesh port print detail", timeout=25)
s.run("/interface mesh port remove [find where comment=c53g]", timeout=20)
s.run("/interface mesh remove [find name=%s]" % MESH, timeout=20)
s.run("/interface bridge host remove [find where comment=c53g]", timeout=20)
s.run("/interface bridge port remove [find where comment=c53g]", timeout=20)
s.run("/interface bridge remove [find name=%s]" % BR, timeout=20)
c["bridge_final"] = s.run("/interface bridge print", timeout=20)
c["mesh_final"] = s.run("/interface mesh print", timeout=20)
try: s.close()
except Exception: pass
log.close()
open(OUT + "/bridge_mesh_spot.json", "w").write(json.dumps({"bridge": c, "mesh": m}, indent=2))
MACU = MAC.upper()
add_line = [ln for ln in c["atu_add"].split("\n") if MACU in ln.upper()]
rem_line = [ln for ln in c["atu_remove"].split("\n") if MACU in ln.upper()]
K.C(res, "bridge_port_lan2_present", "lan2" in (c["port_print"] or ""), (c["port_print"] or "")[:300])
K.C(res, "bridge_host_config_present", MACU in (c["host_print"] or "").upper(), (c["host_print"] or "")[:300])
K.C(res, "bridge_atu_static_add", bool(add_line), add_line[:2])
K.C(res, "bridge_atu_gone_remove", not rem_line, rem_line[:2])
K.C(res, "mesh_port_control_plane", "lan2" in (m["print"] or ""), (m["print"] or "")[:400])
res["mesh_data_plane"] = "E: lan3 NO-CARRIER (user directive: ignore lan3); kernel veth unsupported (RTNETLINK Not supported); no substitute L2 pair"
json.dump(res, open(OUT + "/result_spot.json", "w"), indent=2, ensure_ascii=False)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("BRSPOT_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]: print("FAIL", k, str(v.get("detail"))[:300])
