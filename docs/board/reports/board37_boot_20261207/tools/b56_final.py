#!/usr/bin/env python3
"""Boot #56 final end-state check (read-only; board intentionally left RUNNING)."""
import json
import os
import re
import socket
import subprocess
import sys
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
sys.path.insert(0, S + "/board55_w5b/tools")
import b55_common as P  # noqa: E402

K = P.K
B56 = S + "/board56_boot_20261207"
SER = "/home/free/real/wp11/b56-boot56.log"
P.E = B56
P.OUT = B56
P.SER = SER
P.LAUNCH = B56 + "/logs/boot_driver_latest.log"
P.set_views()

BOARD = "192.168.50.136"
BOOT_MODS = [
    "packet_hook", "phy_helper", "switch", "bridge2", "bridge2_netfilter",
    "nf_tables", "xt_physdev", "xt_misc", "ebtables", "ebtable_filter",
    "ebtable_nat", "air_en8811h", "en7581_fp", "portinfo_eth5", "ipip",
    "sit", "ip6_tunnel", "ip6_gre", "sch_htb", "cls_linear", "cls_fw", "imq",
]
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}}


def save(sub, name, text):
    d = os.path.join(B56, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:2000]}
    print("%-44s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


ping = subprocess.run(["ping", "-c", "2", "-W", "2", BOARD],
                      capture_output=True, text=True)
save("10_health", "final_ping.txt", ping.stdout)
C("mgmt_ping_final", ping.returncode == 0,
  " ".join(ping.stdout.strip().splitlines()[-2:]))

bn = ""
try:
    s = socket.create_connection((BOARD, 22), timeout=4)
    s.settimeout(3)
    bn = s.recv(128).decode("ascii", "replace").strip()
    s.close()
except OSError as ex:
    bn = "ERR %r" % (ex,)
C("ssh_banner_final", bn.startswith("SSH-2.0-ROSSSH"), bn)

pv, err = K.dbg("busybox cat /proc/version")
save("10_health", "final_proc_version.txt", pv or "")
C("kernel_149_final", "6.18.60" in (pv or "") and "#149" in (pv or ""),
  (pv or "")[:200])

mods, order, raw, err = P.module_table()
save("10_health", "final_proc_modules.txt", raw or "")
missing = [m for m in BOOT_MODS if m not in mods]
C("boot_modules_final", set(missing) <= {"xt_physdev", "xt_misc"},
  "present=%d missing=%s" % (len(BOOT_MODS) - len(missing), missing))
C("bridge2_final", "bridge2" in mods and "bridge2_netfilter" in mods,
  "bridge2=%s bnf=%s" % ("bridge2" in mods, "bridge2_netfilter" in mods))

dmesg, err = K.dbg("busybox dmesg", timeout=40)
save("10_health", "final_dmesg.txt", dmesg or "")
cr = P.crash_lines(dmesg or "")
C("dmesg_no_crash_final", not cr, "; ".join(cr[:3]))

r = K.ssh_one("/system resource print", timeout=25)
txt = r["out"] or ""
save("10_health", "final_cli_resource.txt", txt)
wsr = re.search(r"write-sect-since-reboot:\s*(\d+)", txt)
wst = re.search(r"write-sect-total:\s*(\d+)", txt)
upt = re.search(r"uptime:\s*(\S+)", txt)
C("write_sect_0_0_final",
  bool(wsr and wst and wsr.group(1) == "0" and wst.group(1) == "0"),
  "since_reboot=%s total=%s uptime=%s" %
  (wsr.group(1) if wsr else "?", wst.group(1) if wst else "?",
   upt.group(1) if upt else "?"))

ser = ""
if os.path.exists(SER):
    with open(SER, encoding="utf-8", errors="replace") as f:
        ser = f.read()
scr = P.crash_lines(ser)
C("serial_no_crash_final", not scr, "; ".join(scr[:3]))
res["serial_bytes"] = len(ser.encode("utf-8", "replace"))

res["pass"] = all(v["ok"] for v in res["checks"].values())
with open(os.path.join(B56, "10_health", "final_state.json"), "w") as f:
    json.dump(res, f, indent=1)
print("FINAL_PASS=%d checks=%d fail=%d" %
      (res["pass"], len(res["checks"]),
       sum(1 for v in res["checks"].values() if not v["ok"])), flush=True)
sys.exit(0 if res["pass"] else 1)
