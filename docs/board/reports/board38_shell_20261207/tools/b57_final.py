#!/usr/bin/env python3
"""Boot #57 row e: final state + serial archive (device left RUNNING).

Read-only. Copies the completed serial capture into the deliverable tree and
re-verifies management reachability, write-sect 0/0, module count, 0 crash.
"""
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
B = S + "/board57_shell_20261207"
OUT = B + "/40_final"
SER_SRC = "/home/free/real/wp11/b57-boot57.log"
MARK_SRC = SER_SRC + ".marker"
BOARD = os.environ.get("ROS_HOST", "192.168.50.136")
os.makedirs(OUT, exist_ok=True)
os.makedirs(B + "/serial", exist_ok=True)
os.makedirs(B + "/logs", exist_ok=True)

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
import ros_pty  # noqa: E402

res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}}


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:4000]}
    print("%-40s %s | %s" % (name, "PASS" if ok else "FAIL",
                             str(detail)[:220]), flush=True)


def save(sub, name, text):
    p = os.path.join(B, sub, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def sha_path(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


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
        if ln.strip():
            keep.append(ln)
    return "\n".join(keep).strip("\n"), None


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


# ---- reachability ----
ping = subprocess.run(["ping", "-c", "3", "-W", "2", BOARD],
                      capture_output=True, text=True)
save("40_final", "ping_final.txt", ping.stdout)
C("mgmt_ping_final", ping.returncode == 0,
  " ".join(ping.stdout.strip().splitlines()[-2:]))
bn = ""
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode("ascii", "replace").strip()
    so.close()
except OSError as e:
    bn = "ERR %r" % (e,)
save("40_final", "ssh_banner_final.txt", bn)
C("ssh_banner_final", bn.startswith("SSH-2.0-ROSSSH"), bn)

# ---- CLI state ----
sess = ros_pty.RosSession(host=BOARD, user=os.environ.get("ROS_USER", "admin"))
sess.connect(timeout=45)
r = sess.run("/system resource print", timeout=30)
save("40_final", "cli_system_resource_final.txt", r)
wsr = re.search(r"write-sect-since-reboot:\s*(\d+)", r)
wst = re.search(r"write-sect-total:\s*(\d+)", r)
upt = re.search(r"uptime:\s*(\S+)", r)
C("write_sect_0_0_final",
  bool(wsr and wst and wsr.group(1) == "0" and wst.group(1) == "0"),
  "since=%s total=%s" % (wsr.group(1) if wsr else "?",
                         wst.group(1) if wst else "?"))
save("40_final", "cli_uptime_final.txt",
     "uptime=" + (upt.group(1) if upt else "?") + "\n")
sess.close()

mods, _ = dbg("busybox cat /proc/modules")
order = [ln.split()[0] for ln in (mods or "").split("\n") if ln.split()]
save("40_final", "proc_modules_final.txt", mods or "")
save("40_final", "proc_modules_order_final.txt", "\n".join(order))
need_final = ["packet_hook", "switch", "bridge2", "bridge2_netfilter",
              "en7581_fp", "imq"]
C("modules_present_final",
  all(n in order for n in need_final),
  "count=%d order=%r" % (len(order), order[:8]))
dmesg, _ = dbg("busybox dmesg", timeout=45)
save("40_final", "dmesg_final.txt", dmesg or "")
C("dmesg_no_crash_final", not crash_lines(dmesg or ""),
  "; ".join(crash_lines(dmesg or "")[:4]))

# ---- serial archive ----
if os.path.exists(SER_SRC):
    shutil.copy2(SER_SRC, B + "/serial/b57-boot57.log")
    ser_sha = sha_path(B + "/serial/b57-boot57.log")
    ser_size = os.path.getsize(B + "/serial/b57-boot57.log")
    C("serial_capture_archived", True,
      "size=%d sha256=%s" % (ser_size, ser_sha))
    res["serial"] = {"size": ser_size, "sha256": ser_sha}
    if os.path.exists(MARK_SRC):
        shutil.copy2(MARK_SRC, B + "/serial/b57-boot57.log.marker")
        res["serial"]["marker_sha256"] = sha_path(
            B + "/serial/b57-boot57.log.marker")
else:
    C("serial_capture_archived", False, "missing " + SER_SRC)
if os.path.exists("/home/free/real/wp11/b57-launch.log"):
    shutil.copy2("/home/free/real/wp11/b57-launch.log",
                 B + "/logs/driver_events_b57.txt")
    res["driver_events_sha256"] = sha_path(B + "/logs/driver_events_b57.txt")

res["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
res["pass"] = all(v["ok"] for v in res["checks"].values())
res["end_state"] = "RUNNING (not powered off)"
with open(os.path.join(OUT, "final_state.json"), "w") as f:
    json.dump(res, f, indent=1)
print("FINAL_PASS=%s end_state=RUNNING" % res["pass"])
