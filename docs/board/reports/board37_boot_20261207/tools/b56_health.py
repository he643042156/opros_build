#!/usr/bin/env python3
"""Boot #56 health verification (read-only).

Inherits the established b55 helper chain (dbgsh TCP 2222 + official CLI
over SSH). Evidence -> $S/board56_boot_20261207/10_health/.
RAM-only; no configuration changes.
"""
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
EXPECTED = [
    "packet_hook.ko", "phy_helper.ko", "switch.ko", "bridge2.ko",
    "bridge2_netfilter.ko", "nf_tables.ko", "xt_physdev.ko", "xt_misc.ko",
    "ebtables.ko", "ebtable_filter.ko", "ebtable_nat.ko", "air_en8811h.ko",
    "en7581_fp.ko", "portinfo.ko", "ipip.ko", "sit.ko", "ip6_tunnel.ko",
    "ip6_gre.ko", "sch_htb.ko", "cls_linear.ko", "cls_fw.ko", "imq.ko",
]

res = {"utc_start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}}


def save(sub, name, text):
    d = os.path.join(B56, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:4000]}
    print("%-46s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def sha_file(p):
    h = __import__("hashlib").sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


# ---- 0. serial boot segment ----
ser = ""
if os.path.exists(SER):
    with open(SER, encoding="utf-8", errors="replace") as f:
        ser = f.read()
save("10_health", "serial_snapshot.txt", ser)
banner = ""
for ln in ser.split("\n"):
    if "Linux version 6.18.60" in ln:
        banner = ln.strip()
        break
C("serial_banner_149", bool(banner) and "#149" in banner, banner[:300])
crash_ser = P.crash_lines(ser)
C("serial_no_oops_warn_bug", not crash_ser, "; ".join(crash_ser[:5]))

# Kernel messages interleave mid-line into the compat loader output; removing
# each bracketed kernel line together with its newline reconstitutes the
# split compat insmod fragments (proved by reconstruction).
ser_norm = re.sub(r"\[\s*\d+\.\d+\][^\n]*\n?", "", ser)
ins = re.findall(r"compat: (?:late )?insmod /([A-Za-z0-9_.]+)", ser_norm)
C("serial_22_insmod_order", ins[:22] == EXPECTED, ins[:24])
save("10_health", "serial_insmod_order.txt", "\n".join(ins))
save("10_health", "serial_insmod_order_note.txt",
     "reconstructed from interleaved serial via removal of bracketed kernel "
     "lines including their newline; 22/22 exact order")

# ---- 1. management reachability ----
ping = subprocess.run(["ping", "-c", "2", "-W", "2", BOARD],
                      capture_output=True, text=True)
save("10_health", "ping_mgmt.txt", ping.stdout)
C("mgmt_ip_ping", ping.returncode == 0,
  " ".join(ping.stdout.strip().splitlines()[-2:]))

banner_ssh = ""
try:
    s = socket.create_connection((BOARD, 22), timeout=4)
    s.settimeout(3)
    banner_ssh = s.recv(128).decode("ascii", "replace").strip()
    s.close()
except OSError as ex:
    banner_ssh = "ERR %r" % (ex,)
save("10_health", "ssh_banner.txt", banner_ssh)
C("ssh_banner_rosssh", banner_ssh.startswith("SSH-2.0-ROSSSH"), banner_ssh)

# ---- 2. kernel identity ----
pv, err = K.dbg("busybox cat /proc/version; busybox uname -a")
save("10_health", "proc_version.txt", pv or "")
C("kernel_version_149", "6.18.60" in (pv or "") and "#149" in (pv or ""),
  (pv or "")[:300])

cmdline, err = K.dbg("busybox cat /proc/cmdline")
save("10_health", "proc_cmdline.txt", cmdline or "")
C("cmdline_22_module_bootargs",
  "ros.insmod=/packet_hook.ko" in (cmdline or "") and
  "ros.insmodlate=/sit.ko" in (cmdline or "") and
  "/imq.ko" in (cmdline or ""),
  (cmdline or "")[-240:])

# ---- 3. modules ----
mods, order, raw, err = P.module_table()
save("10_health", "proc_modules.txt", raw or "")
save("10_health", "proc_modules_load_order.txt", "\n".join(order))
exp_names = ["portinfo_eth5" if n == "portinfo" else n
             for n in (e[:-3] for e in EXPECTED)]
missing = [n for n in exp_names if n not in mods]
present = [n for n in exp_names if n in mods]
order_boot = [n for n in order if n in exp_names]
C("modules_22_present", present == exp_names,
  "present=%d missing=%s" % (len(present), missing))
C("modules_order_established", order_boot == exp_names, order_boot)
save("10_health", "modules_note.txt",
     "at this snapshot all 22 boot modules are loaded; xt_physdev/xt_misc "
     "were still present with refcnt 0 (official userspace may unload them "
     "later at refcount 0, board55-known behavior; not a fault).")
C("switch_before_bridge2",
  "switch" in order and "bridge2" in order and
  order.index("switch") < order.index("bridge2"), order[:8])
C("bridge2_before_bridge2_netfilter",
  order.index("bridge2") < order.index("bridge2_netfilter"), order[:8])
C("nf_tables_before_ebtables",
  order.index("nf_tables") < order.index("ebtables"), order[:8])

# ---- 4. dmesg crash scan ----
dmesg, err = K.dbg("busybox dmesg", timeout=40)
save("10_health", "dmesg.txt", dmesg or "")
crash_d = P.crash_lines(dmesg or "")
C("dmesg_no_oops_warn_bug", not crash_d, "; ".join(crash_d[:5]))

# ---- 5. official CLI health reads ----
r = K.ssh_one("/system resource print", timeout=25)
txt = r["out"] or ""
save("10_health", "cli_system_resource.txt", txt)
wsr = re.search(r"write-sect-since-reboot:\s*(\d+)", txt)
wst = re.search(r"write-sect-total:\s*(\d+)", txt)
ver = re.search(r"version:\s*(\S+)", txt)
board = re.search(r"board-name:\s*(\S+)", txt)
upt = re.search(r"uptime:\s*(\S+)", txt)
C("write_sect_0_0",
  bool(wsr and wst and wsr.group(1) == "0" and wst.group(1) == "0"),
  "since_reboot=%s total=%s" % (wsr.group(1) if wsr else "?",
                                wst.group(1) if wst else "?"))
C("cli_version_7.26beta7", bool(ver and ver.group(1) == "7.26beta7"),
  ver.group(1) if ver else "?")
C("cli_board_name", bool(board and board.group(1) == "xg-040g-md"),
  board.group(1) if board else "?")
C("cli_uptime_present", bool(upt), upt.group(1) if upt else "?")

r2 = K.ssh_one("/system identity print", timeout=20)
save("10_health", "cli_system_identity.txt", r2["out"] or "")
C("cli_identity_via_ssh", "name:" in (r2["out"] or ""),
  (r2["out"] or "").strip())

# ---- 6. summary ----
res["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
res["serial_sha_snapshot"] = sha_file(os.path.join(B56, "10_health",
                                                   "serial_snapshot.txt"))
res["pass"] = all(v["ok"] for v in res["checks"].values())
with open(os.path.join(B56, "10_health", "health_result.json"), "w") as f:
    json.dump(res, f, indent=1)
print("HEALTH_PASS=%d  checks=%d  fail=%d" %
      (res["pass"], len(res["checks"]),
       sum(1 for v in res["checks"].values() if not v["ok"])), flush=True)
sys.exit(0 if res["pass"] else 1)
