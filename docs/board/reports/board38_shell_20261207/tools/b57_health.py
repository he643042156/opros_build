#!/usr/bin/env python3
"""Boot #57 row a: boot health + .mem restoration + option layout.

Read-only. Uses official CLI (ros_pty) and guest compat shell (TCP 2222).
Evidence -> $S/board57_shell_20261207/10_health/.
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
B = S + "/board57_shell_20261207"
OUT = B + "/10_health"
SER = "/home/free/real/wp11/b57-boot57.log"
BOARD = os.environ.get("ROS_HOST", "192.168.50.136")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
import ros_pty  # noqa: E402

MEM_OFFICIAL = ("77810cccfd0b19d0a9d3e808de12cf4d2096296185898d1786"
                "13968bd542f7e2")
INIT_PATCHED = ("f659b64168960a098e3922d750ef17539ba33ea78435d6cb8"
                "9e224e1892dc711")
EXPECTED = [
    "packet_hook.ko", "phy_helper.ko", "switch.ko", "bridge2.ko",
    "bridge2_netfilter.ko", "nf_tables.ko", "xt_physdev.ko", "xt_misc.ko",
    "ebtables.ko", "ebtable_filter.ko", "ebtable_nat.ko", "air_en8811h.ko",
    "en7581_fp.ko", "portinfo.ko", "ipip.ko", "sit.ko", "ip6_tunnel.ko",
    "ip6_gre.ko", "sch_htb.ko", "cls_linear.ko", "cls_fw.ko", "imq.ko",
]
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}}


def save(sub, name, text):
    d = os.path.join(B, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:4000]}
    print("%-42s %s | %s" % (name, "PASS" if ok else "FAIL",
                             str(detail)[:220]), flush=True)


def crash_lines(text):
    bad = []
    lines = (text or "").split("\n")
    for i, ln in enumerate(lines):
        if re.search(r"Oops|BUG:|kernel panic", ln):
            bad.append(ln)
        if "Call trace" in ln:
            ctx = "\n".join(lines[i:i + 4])
            if "dev_add_pack" not in ctx:
                bad.append(ln + " || " + ctx.replace("\n", " / "))
    return bad


def dbg(cmd, timeout=25):
    try:
        s = socket.create_connection((BOARD, 2222), timeout=4)
    except OSError as e:
        return "", "connect: %s" % e
    s.settimeout(0.5)
    try:
        s.recv(4096)
    except OSError:
        pass
    s.sendall(("echo D_BEGIN\n" + cmd + "\necho D_END\n").encode())
    out = b""
    end = time.time() + timeout
    while time.time() < end:
        try:
            d = s.recv(65536)
            if not d:
                break
            out += d
            if b"D_END" in out:
                break
        except socket.timeout:
            continue
        except OSError:
            break
    s.close()
    txt = out.decode("utf-8", "replace").replace("\r", "")
    keep = []
    for ln in txt.split("\n"):
        if re.match(r"^\s*(~ #\s*)?(echo )?D_(BEGIN|END)\s*$", ln):
            continue
        if "can't access tty; job control turned off" in ln:
            continue
        ln = re.sub(r"^\s*~ #\s?", "", ln)
        if not ln.strip():
            continue
        keep.append(ln)
    return "\n".join(keep).strip("\n"), None


def sha_in(text):
    m = re.search(r"([0-9a-f]{64})", text or "")
    return m.group(1) if m else ""


# ---- 0. serial segment ----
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
C("serial_no_oops_warn_bug", not crash_lines(ser),
  "; ".join(crash_lines(ser)[:4]))
ser_norm = re.sub(r"\[\s*\d+\.\d+\][^\n]*\n?", "", ser)
ins = re.findall(r"compat: (?:late )?insmod /([A-Za-z0-9_.]+)", ser_norm)
save("10_health", "serial_insmod_order.txt", "\n".join(ins))
C("serial_22_insmod_order", ins[:22] == EXPECTED, ins[:24])
opt1 = "compat: /bndl/option mounted from /option" in ser
opt2 = "compat: /pckg/option -> /bndl/option" in ser
save("10_health", "serial_option_layout_lines.txt",
     "bndl_mount_line=%s\npckg_symlink_line=%s" % (opt1, opt2))
C("serial_option_layout_lines", opt1 and opt2,
  "mount=%s symlink=%s" % (opt1, opt2))
feat = ""
for ln in ser.split("\n"):
    if ln.strip().startswith("Features:"):
        feat = ln.strip()
save("10_health", "serial_features_line.txt", feat or "(not present)")
feat_has_option = (re.search(r"(?<![\w!-])option(?![\w-])", feat)
                   is not None) if feat else False
# The mode Features dump is emitted by QEMU in the shell-parity evidence; it is
# not guaranteed on the board serial. If present it must list option; if absent
# the gate is proven behaviorally by /system/shell visibility (row b).
C("serial_feature_option_on", (not feat) or feat_has_option,
  (feat[:180] if feat else "(no Features line on serial; behavior via row b)"))

# ---- 1. reachability ----
ping = subprocess.run(["ping", "-c", "2", "-W", "2", BOARD],
                      capture_output=True, text=True)
save("10_health", "ping_mgmt.txt", ping.stdout)
C("mgmt_ip_ping", ping.returncode == 0,
  " ".join(ping.stdout.strip().splitlines()[-2:]))
bn = ""
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode("ascii", "replace").strip()
    so.close()
except OSError as e:
    bn = "ERR %r" % (e,)
save("10_health", "ssh_banner.txt", bn)
C("ssh_banner_rosssh", bn.startswith("SSH-2.0-ROSSSH"), bn)

# ---- 2. guest kernel identity ----
pv, _ = dbg("busybox cat /proc/version")
save("10_health", "proc_version.txt", pv or "")
C("kernel_version_149", "6.18.60" in (pv or "") and "#149" in (pv or ""),
  (pv or "")[:200])
cmdline, _ = dbg("busybox cat /proc/cmdline")
save("10_health", "proc_cmdline.txt", cmdline or "")
C("cmdline_22_module_bootargs",
  "ros.insmod=/packet_hook.ko" in (cmdline or "")
  and "ros.insmodlate=/sit.ko" in (cmdline or "")
  and "/imq.ko" in (cmdline or ""), (cmdline or "")[-240:])

# ---- 3. modules ----
mods, _ = dbg("busybox cat /proc/modules")
save("10_health", "proc_modules.txt", mods or "")
listed = []
for ln in (mods or "").split("\n"):
    parts = ln.split()
    if len(parts) >= 2 and parts[0] != "~":
        listed.append(parts[0])
# /proc/modules lists newest first; reverse to obtain load order.
order = list(reversed(listed))
exp_names = ["portinfo_eth5" if n == "portinfo" else n
             for n in (e[:-3] for e in EXPECTED)]
present = [n for n in exp_names if n in order]
order_boot = [n for n in order if n in exp_names]
save("10_health", "proc_modules_load_order.txt", "\n".join(order))
C("modules_22_present", present == exp_names,
  "present=%d missing=%s" % (len(present),
                             [n for n in exp_names if n not in order]))
C("modules_order_established", order_boot == exp_names, order_boot)
C("switch_before_bridge2",
  "switch" in order and "bridge2" in order
  and order.index("switch") < order.index("bridge2"), order[:8])
C("bridge2_before_bridge2_netfilter",
  "bridge2" in order and "bridge2_netfilter" in order
  and order.index("bridge2") < order.index("bridge2_netfilter"), order[:8])
C("nf_tables_before_ebtables",
  "nf_tables" in order and "ebtables" in order
  and order.index("nf_tables") < order.index("ebtables"), order[:8])
dmesg, _ = dbg("busybox dmesg", timeout=45)
save("10_health", "dmesg.txt", dmesg or "")
C("dmesg_no_oops_warn_bug", not crash_lines(dmesg or ""),
  "; ".join(crash_lines(dmesg or "")[:4]))

# ---- 4. official CLI ----
sess = ros_pty.RosSession(host=BOARD, user=os.environ.get("ROS_USER", "admin"))
sess.connect(timeout=45)
r = sess.run("/system resource print", timeout=30)
save("10_health", "cli_system_resource.txt", r)
wsr = re.search(r"write-sect-since-reboot:\s*(\d+)", r)
wst = re.search(r"write-sect-total:\s*(\d+)", r)
ver = re.search(r"version:\s*(\S+)", r)
board = re.search(r"board-name:\s*(\S+)", r)
upt = re.search(r"uptime:\s*(\S+)", r)
C("write_sect_0_0",
  bool(wsr and wst and wsr.group(1) == "0" and wst.group(1) == "0"),
  "since_reboot=%s total=%s" % (wsr.group(1) if wsr else "?",
                                wst.group(1) if wst else "?"))
C("cli_version_7.26beta7", bool(ver and ver.group(1) == "7.26beta7"),
  ver.group(1) if ver else "?")
C("cli_board_name", bool(board and board.group(1) == "xg-040g-md"),
  board.group(1) if board else "?")
C("cli_uptime_present", bool(upt), upt.group(1) if upt else "?")
r2 = sess.run("/system identity print", timeout=20)
save("10_health", "cli_system_identity.txt", r2)
C("cli_identity_via_ssh", "name:" in (r2 or ""), (r2 or "").strip()[:120])

# ---- 5. .mem / init / option layout (process-1 mount namespace view) ----
mem, _ = dbg("busybox sha256sum /ros/nova/lib/console/1073741824.mem 2>&1")
save("10_health", "dbg_mem_sha.txt", mem or "")
mem_sha = sha_in(mem)
C("guest_mem_official_77810ccc", mem_sha == MEM_OFFICIAL, mem_sha)

init, _ = dbg("busybox sha256sum /init 2>&1")
save("10_health", "dbg_init_sha.txt", init or "")
init_sha = sha_in(init)
C("guest_init_fixed_f659b641", init_sha == INIT_PATCHED, init_sha)

layout, _ = dbg("busybox ls -ld /ros/bndl/option 2>&1; "
                "busybox ls -l /ros/bndl/option/bin/bash 2>&1; "
                "busybox readlink /ros/ram/pckg/option 2>&1; "
                "busybox [ -L /ros/ram/pckg/option ] && echo IS_SYMLINK || "
                "echo NOT_SYMLINK; "
                "busybox mount 2>/dev/null | busybox grep bndl; "
                "busybox ls -d /ros/ram/syscap 2>&1; "
                "busybox cat /proc/version")
save("10_health", "dbg_option_layout.txt", layout or "")
C("option_bndl_dir_exists",
  re.search(r"drwx[^\n]*/ros/bndl/option", layout or "") is not None,
  (layout or "")[:140])
C("option_pckg_symlink",
  "IS_SYMLINK" in (layout or "")
  and "/bndl/option" in (layout or ""), (layout or "")[:200])
C("option_bndl_is_mount",
  re.search(r"on /ros/bndl/option", layout or "") is not None,
  [ln for ln in (layout or "").split("\n") if "bndl" in ln][:2])
C("option_bash_present",
  re.search(r"/ros/bndl/option/bin/bash", layout or "") is not None,
  [ln for ln in (layout or "").split("\n")
   if "bin/bash" in ln][:2])
syscap_lines = [ln for ln in (layout or "").split("\n")
                if "/ros/ram/syscap" in ln]
syscap_absent = bool(syscap_lines) and all(
    "No such file or directory" in ln for ln in syscap_lines)
C("no_runtime_syscap_created", syscap_absent,
  syscap_lines[:2] if syscap_lines else "(probe line missing)")

sess.close()

res["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
res["pass"] = all(v["ok"] for v in res["checks"].values())
with open(os.path.join(OUT, "health_result.json"), "w") as f:
    json.dump(res, f, indent=1)
print("HEALTH_PASS=%s checks=%d fail=%d" %
      (res["pass"], len(res["checks"]),
       sum(1 for v in res["checks"].values() if not v["ok"])))
