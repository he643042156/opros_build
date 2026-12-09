#!/usr/bin/env python3
"""Boot #57 preflight (read-only): document Boot #56 running state.

Runs on ax3lab host. Credentials only from ROS_*/SSHPASS environment
(rosenv.sh). Read-only commands; no config changes.
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
OUT = S + "/board57_shell_20261207/00_preflight"
BOARD = os.environ.get("ROS_HOST", "192.168.50.136")
os.makedirs(OUT, exist_ok=True)

res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "board": BOARD, "checks": {}}


def save(name, text):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:4000]}
    print("%-40s %s | %s" % (name, "PASS" if ok else "FAIL", str(detail)[:200]),
          flush=True)


def cli(cmd, timeout=30):
    env = dict(os.environ)
    if not env.get("SSHPASS"):
        env["SSHPASS"] = env.get("ROS_PASSWORD", "")
    argv = ["sshpass", "-e", "ssh", "-T",
            "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            "-o", "ConnectTimeout=6", "-o", "LogLevel=ERROR",
            "-o", "PubkeyAuthentication=no",
            "-o", "PreferredAuthentications=password,keyboard-interactive",
            "admin@%s" % BOARD, cmd]
    p = subprocess.run(argv, capture_output=True, text=True, env=env,
                       timeout=timeout)
    return p.stdout or "", p.stderr or "", p.returncode


def dbg(cmd, timeout=20):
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
        if re.match(r"^\s*~ #\s*$", ln):
            continue
        keep.append(ln)
    return "\n".join(keep).strip("\n"), None


# ---- reachability ----
ping = subprocess.run(["ping", "-c", "2", "-W", "2", BOARD],
                      capture_output=True, text=True)
save("ping_mgmt.txt", ping.stdout)
C("mgmt_ip_ping", ping.returncode == 0,
  " ".join(ping.stdout.strip().splitlines()[-2:]))

banner = ""
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    banner = so.recv(128).decode("ascii", "replace").strip()
    so.close()
except OSError as e:
    banner = "ERR %r" % (e,)
save("ssh_banner.txt", banner)
C("ssh_banner_rosssh", banner.startswith("SSH-2.0-ROSSSH"), banner)

# ---- official CLI identity ----
r, e, rc = cli("/system resource print")
save("cli_system_resource_pre.txt", r)
ver = re.search(r"version:\s*(\S+)", r or "")
wsr = re.search(r"write-sect-since-reboot:\s*(\d+)", r or "")
wst = re.search(r"write-sect-total:\s*(\d+)", r or "")
upt = re.search(r"uptime:\s*(\S+)", r or "")
C("cli_version", bool(ver), ver.group(1) if ver else "?")
C("write_sect_0_0", bool(wsr and wst and wsr.group(1) == "0"
                         and wst.group(1) == "0"),
  "since=%s total=%s" % (wsr.group(1) if wsr else "?",
                         wst.group(1) if wst else "?"))
save("cli_uptime_pre.txt", "uptime=" + (upt.group(1) if upt else "?") + "\n")

# ---- /system/shell pre-state (expect hidden on Boot #56) ----
shell1, _, _ = cli('/system/shell cmd="echo PRE_B57"')
save("cli_system_shell_pre.txt", shell1)
C("shell_hidden_pre", "bad command name shell" in shell1.lower(), shell1.strip())
sh1, _, _ = cli('sh cmd="echo PRE_B57"')
save("cli_sh_pre.txt", sh1)
C("sh_hidden_pre", "bad command name sh" in sh1.lower(), sh1.strip())

# ---- guest identity via dbgsh ----
mem, err = dbg("busybox sha256sum /ros/nova/lib/console/1073741824.mem 2>&1")
save("dbg_mem_sha_pre.txt", mem or "")
mem_sha = (re.search(r"([0-9a-f]{64})", mem or "") or [None, ""])[1]
C("guest_mem_pre_is_leverb",
  mem_sha.startswith("5a566ab8"), mem_sha or (mem or "")[:200])

init, err = dbg("busybox sha256sum /init 2>&1")
save("dbg_init_sha_pre.txt", init or "")
init_sha = (re.search(r"([0-9a-f]{64})", init or "") or [None, ""])[1]
C("guest_init_pre_is_production",
  init_sha.startswith("a61e2478"), init_sha or (init or "")[:200])

pkg, err = dbg("busybox ls -ld /ros/ram/pckg/option 2>&1; "
               "busybox [ -L /ros/ram/pckg/option ] && echo IS_SYMLINK || "
               "echo NOT_SYMLINK; "
               "busybox ls -ld /ros/bndl/option 2>&1; "
               "busybox ls -ld /ros/pckg/option 2>&1; "
               "busybox ls -d /ros/ram/syscap 2>&1; "
               "busybox cat /proc/version")
save("dbg_option_layout_pre.txt", pkg or "")
C("option_layout_pre_not_symlink",
  "NOT_SYMLINK" in (pkg or "")
  and re.search(r"drwx[^\n]*/ros/ram/pckg/option", pkg or "") is not None,
  (pkg or "").replace("can't access tty; job control turned off\n", "")[:400])

cmdline, err = dbg("busybox cat /proc/cmdline")
save("dbg_cmdline_pre.txt", cmdline or "")
C("cmdline_22_modules_pre",
  "ros.insmod=/packet_hook.ko" in (cmdline or "")
  and "/imq.ko" in (cmdline or ""), (cmdline or "")[-220:])

res["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
res["pass"] = all(v["ok"] for v in res["checks"].values())
with open(os.path.join(OUT, "preflight_result.json"), "w") as f:
    json.dump(res, f, indent=1)
print("PREFLIGHT_PASS=%s checks=%d" % (res["pass"], len(res["checks"])))
