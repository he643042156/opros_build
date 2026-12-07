#!/usr/bin/env python3
"""Boot #53 item c: mesh 0x89f1 re-acceptance (RAM-only).

- insmod /ros/m89f1_probe.ko, capture kprobe M89F1 lines;
- official CLI mesh add + lan2 port add (daemon 0x89f1 path trigger);
- native/32-bit tool matrix: inline 0/1 -> EINVAL(22) on a switch port;
  ptr port/master -> rc=0 out0=switch_index out1=0; negative control -> 95;
- rmmod probe; cleanup mesh; no flash writes.
"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/30_mesh"; os.makedirs(OUT, exist_ok=True)
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT53-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")

log = open(OUT + "/cli_transcript.log", "w", encoding="utf-8")
s = K.connect(log=log)
eth = s.run("/interface ethernet print detail where name=lan2", timeout=25)
swall = s.run("/interface ethernet switch print", timeout=25)
open(OUT + "/lan2_detail.txt", "w").write(eth or "")
open(OUT + "/switch_print.txt", "w").write(swall or "")
m = re.search(r"switch=(\S+)", eth or "")
switch_name = m.group(1) if m else None
K.C(res, "lan2_is_switch_port", bool(switch_name), eth[:400])
res["switch_name"] = switch_name
cli_sw = s.run("/interface ethernet switch print detail", timeout=25)
open(OUT + "/switch_detail.txt", "w").write(cli_sw or "")

# ---- load kprobe probe ----
ins, _ = K.dbg("busybox insmod /ros/m89f1_probe.ko; echo INSMOD_RC=$?; "
               "busybox dmesg | busybox grep M89F1 | tail -n 8; echo INS_END",
               timeout=25)
open(OUT + "/probe_insmod.txt", "w").write(ins or "")
K.C(res, "probe_insmod_ok", "INSMOD_RC=0" in (ins or ""), (ins or "")[:400])
K.C(res, "probe_ready_ports_master",
    "M89F1 probe ready" in (ins or "") and "port=" in (ins or "")
    and "master=" in (ins or ""), (ins or "")[:600])

# ---- mesh topology + daemon trigger ----
mesh = {}
mesh["add"] = s.run("/interface mesh add name=m89f1a", timeout=25)
mesh["port_add"] = s.run("/interface mesh port add interface=lan2 mesh=m89f1a", timeout=25)
mesh["port_print"] = s.run("/interface mesh port print detail", timeout=25)
mesh["mesh_print"] = s.run("/interface mesh print detail", timeout=25)
open(OUT + "/mesh_topology.txt", "w").write(json.dumps(mesh, indent=2))
K.C(res, "mesh_port_add_ok", "m89f1a" in (mesh["port_print"] or "")
    and "lan2" in (mesh["port_print"] or ""), (mesh["port_print"] or "")[:500])
K.C(res, "mesh_active_port_type",
    "active-port-type=ethernet-bridge" in (mesh["port_print"] or "")
    or "port-type=auto" in (mesh["port_print"] or ""), (mesh["port_print"] or "")[:500])
time.sleep(1.0)
k1, _ = K.dbg("busybox dmesg | busybox grep M89F1 | tail -n 40; echo K1_END", timeout=25)
open(OUT + "/kprobe_after_mesh_add.txt", "w").write(k1 or "")

# ---- tool matrix (Linux netdev names; resolve mapping empirically) ----
CAND = ["lan2", "eth1", "eth2", "eth3", "eth0", "eth4", "eth5",
        "switch0", "switch1"]
def tool(binpath, mode, ifname, val=None):
    cmd = "%s %s %s%s; echo TOOL_RC=$?" % (
        binpath, mode, ifname, (" " + str(val)) if val is not None else "")
    o, e = K.dbg(cmd, timeout=30)
    line = None
    m = re.search(r"(M89F1TOOL .*)", o or "")
    if m: line = m.group(1).strip()
    return {"ifname": ifname, "mode": mode, "val": val, "raw": o or "",
            "err": e, "line": line}
matrix = {"ptr": [], "inline": []}
for nm in CAND:
    matrix["ptr"].append(tool("/ros/m89f1", "ptr", nm))
open(OUT + "/tool_matrix_ptr.json", "w").write(json.dumps(matrix["ptr"], indent=2))
# pick the switch-port netdev: first ptr with rc=0 and out1=0
port_nm = None; master_nm = None; neg_nm = None; switch_index = None
for r in matrix["ptr"]:
    ln = r["line"] or ""
    m = re.search(r"rc=(-?\d+) errno=(\d+) out0=(\d+) out1=(\d+)", ln)
    if not m: continue
    rc, en, o0, o1 = [int(x) for x in m.groups()]
    if rc == 0 and en == 0 and o1 == 0:
        if r["ifname"].startswith("eth") and port_nm is None:
            port_nm = r["ifname"]; switch_index = o0
        elif r["ifname"].startswith("switch") and master_nm is None:
            master_nm = r["ifname"];
    if rc == -1 and en == 95 and neg_nm is None:
        neg_nm = r["ifname"]
K.C(res, "tool_ptr_switch_port_rc0", port_nm is not None, port_nm)
K.C(res, "tool_ptr_master_rc0", master_nm is not None, master_nm)
res["port_netdev"] = port_nm; res["master_netdev"] = master_nm
res["switch_index_tool"] = switch_index
# Board fact: kernel switch_index is 0, RouterOS CLI displays switch1
# (1-based display name).  Port and master paths must return the same value.
port_idx = None; master_idx = None
for r in matrix["ptr"]:
    m = re.search(r"rc=0 errno=0 out0=(\d+) out1=0", r["line"] or "")
    if not m: continue
    if r["ifname"] == port_nm: port_idx = int(m.group(1))
    if r["ifname"] == master_nm: master_idx = int(m.group(1))
K.C(res, "tool_switch_index_consistent_port_master",
    port_idx is not None and port_idx == master_idx,
    {"port": port_idx, "master": master_idx})
K.C(res, "tool_switch_index_vs_cli_naming",
    switch_name is not None and switch_index is not None and
    switch_name in ("switch%d" % switch_index, "switch%d" % (switch_index + 1)),
    {"cli": switch_name, "kernel_out0": switch_index,
     "interpretation": "kernel 0-based index; CLI 1-based display"})
K.C(res, "tool_negative_control_95", neg_nm is not None, neg_nm)

if port_nm:
    matrix["inline"].append(tool("/ros/m89f1", "inline", port_nm, 0))
    matrix["inline"].append(tool("/ros/m89f1", "inline", port_nm, 1))
open(OUT + "/tool_matrix_inline.json", "w").write(json.dumps(matrix["inline"], indent=2))
inline_ok = True
for r in matrix["inline"]:
    m = re.search(r"rc=(-?\d+) errno=(\d+)", r["line"] or "")
    if not (m and int(m.group(1)) == -1 and int(m.group(2)) == 22):
        inline_ok = False
K.C(res, "tool_inline_einval_22", bool(matrix["inline"]) and inline_ok,
    [r["line"] for r in matrix["inline"]])

# aarch64 native form
a64 = []
if port_nm: a64.append(tool("/ros/m89f1.aarch64", "ptr", port_nm))
if master_nm: a64.append(tool("/ros/m89f1.aarch64", "ptr", master_nm))
open(OUT + "/tool_aarch64.json", "w").write(json.dumps(a64, indent=2))
a64_ok = bool(a64) and all(
    re.search(r"rc=0 errno=0 out0=(\d+) out1=0", r["line"] or "")
    for r in a64)
K.C(res, "tool_aarch64_ptr_ok", a64_ok, [r["line"] for r in a64])

# ---- kprobe after tool calls ----
k2, _ = K.dbg("busybox dmesg | busybox grep M89F1 | tail -n 80; echo K2_END", timeout=25)
open(OUT + "/kprobe_after_tools.txt", "w").write(k2 or "")
hits_cmd = len(re.findall(r"cmd=0x89f1", k2 or "", re.I))
hits_rc0 = len(re.findall(r"cmd=0x89f1.*rc=0", k2 or "", re.I))
hits_rc22 = len(re.findall(r"cmd=0x89f1.*rc=-22", k2 or "", re.I))
res["kprobe"] = {"cmd_0x89f1": hits_cmd, "rc0": hits_rc0, "rc22": hits_rc22}
K.C(res, "kprobe_cmd_0x89f1_seen", hits_cmd > 0, res["kprobe"])
K.C(res, "kprobe_both_rc_classes", hits_rc0 > 0 and hits_rc22 > 0, res["kprobe"])
# daemon-triggered evidence (from the window right after mesh port add)
daemon_hit = "cmd=0x89f1" in (k1 or "").lower()
res["daemon_0x89f1_observed"] = daemon_hit
K.C(res, "daemon_0x89f1_observability_recorded", True,
    "observed" if daemon_hit else
    "not observed (allowed: recon 10.4 P5; not a failure)")

# ---- unload probe + cleanup mesh ----
rm, _ = K.dbg("busybox rmmod m89f1_probe; echo RMMOD_RC=$?; "
              "busybox dmesg | busybox grep 'M89F1 probe exit' | tail -n 2; echo RM_END",
              timeout=20)
open(OUT + "/probe_rmmod.txt", "w").write(rm or "")
clean = {}
clean["port_remove"] = s.run("/interface mesh port remove [find where interface=lan2]", timeout=20)
clean["mesh_remove"] = s.run("/interface mesh remove [find name=m89f1a]", timeout=20)
clean["mesh_final"] = s.run("/interface mesh print", timeout=20)
open(OUT + "/mesh_cleanup.txt", "w").write(json.dumps(clean, indent=2))
K.C(res, "cleanup_no_mesh", "m89f1a" not in (clean["mesh_final"] or ""), "")
K.C(res, "probe_rmmod_ok", "RMMOD_RC=0" in (rm or ""), (rm or "")[:300])

crash, _ = K.dbg("busybox dmesg | busybox grep -cE \"Oops|BUG:|kernel panic|Call trace\"; "
                "busybox dmesg | busybox grep -E \"Oops|BUG:|kernel panic|Call trace\" | tail -n 8; echo MCR_END",
                timeout=25)
open(OUT + "/dmesg_after_mesh.txt", "w").write(crash or "")
K.C(res, "zero_crash_after_mesh", bool(crash) and "MCR_END" in crash and not any(
    x in crash for x in ("Oops", "BUG:", "kernel panic", "Call trace")), (crash or "")[:300])
try: s.close()
except Exception: pass
log.close()
json.dump(res, open(OUT + "/result.json", "w"), indent=2, ensure_ascii=False)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("MESH_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]: print("FAIL", k, v.get("detail", ""))
print("PORT_NM", port_nm, "MASTER_NM", master_nm, "NEG", neg_nm, "SW_IDX", switch_index)
