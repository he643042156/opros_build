#!/usr/bin/env python3
"""Boot #57 row b: official /system/shell command validation.

Runs harmless commands through the official CLI action, the `sh` alias, and
an interactive shell session ending with `exit`. Read-only; no config change.
Evidence -> $S/board57_shell_20261207/20_shell/.
"""
import json
import os
import re
import sys
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
B = S + "/board57_shell_20261207"
OUT = B + "/20_shell"
BOARD = os.environ.get("ROS_HOST", "192.168.50.136")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
import ros_pty  # noqa: E402

ANSI = ros_pty.ANSI_RE
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "transcript": []}


def C(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:4000]}
    print("%-40s %s | %s" % (name, "PASS" if ok else "FAIL",
                             str(detail)[:220]), flush=True)


def save(name, text):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def clean(txt):
    return ANSI.sub(b"", txt).decode("utf-8", "replace").replace("\r", "")


s = ros_pty.RosSession(host=BOARD, user=os.environ.get("ROS_USER", "admin"))
s.connect(timeout=45)
s.run("/system identity print", timeout=20)
res["transcript"].append("=== connected: /system identity print ===\n" +
                         s.run("/system identity print", timeout=20))

# ---- 1. cmd= form ----
c1 = '/system/shell cmd="echo BOARD_PARITY_OK; id; pwd"'
out1 = s.run(c1, timeout=45)
res["transcript"].append(">>> %s\n%s" % (c1, out1))
save("shell_cmd_output.txt", out1)
C("shell_cmd_executes", "BOARD_PARITY_OK" in (out1 or ""), (out1 or "").strip())
C("shell_cmd_uid0", re.search(r"uid=0\b", out1 or "") is not None,
  [ln for ln in (out1 or "").split("\n") if "uid=" in ln][:2])
PWD = re.search(r"(/flash/rw/pckg|/var/pckg)", out1 or "")
C("shell_cmd_workdir", PWD is not None, PWD.group(1) if PWD else (out1 or "")[:200])

# ---- 2. sh alias ----
c2 = 'sh cmd="echo ALIAS_PARITY_OK; id"'
out2 = s.run(c2, timeout=45)
res["transcript"].append(">>> %s\n%s" % (c2, out2))
save("sh_alias_output.txt", out2)
C("sh_alias_executes", "ALIAS_PARITY_OK" in (out2 or ""), (out2 or "").strip())
C("sh_alias_uid0", re.search(r"uid=0\b", out2 or "") is not None,
  [ln for ln in (out2 or "").split("\n") if "uid=" in ln][:2])

# ---- 3. TAB /system/ contains shell ----
s.buf = b""
s._send(':put "__TAB_B__"\r')
s._pump_until(lambda: "__TAB_B__" in clean(s.buf), timeout=10)
s.buf = b""
s._send("/system/\t")
t0 = time.time()
while time.time() - t0 < 2.5:
    s._recv(0.2)
tab_raw = clean(s.buf)
save("tab_system_raw.txt", tab_raw)
s._send("\x03")
time.sleep(0.5)
s._recv(0.3)
s.buf = b""
s.run(':put "__TAB_E__"', timeout=12)
tab_tokens = set(re.findall(r"[A-Za-z0-9_-]+", tab_raw))
C("tab_system_contains_shell", "shell" in tab_tokens,
  sorted(tab_tokens)[:40])
res["tab_system_tokens"] = sorted(tab_tokens)

# ---- 4. interactive shell ----
s.buf = b""
s._send("/system/shell\r")
entered = False
end = time.time() + 30
inter = ""
while time.time() < end:
    s._recv(0.2)
    inter = clean(s.buf)
    if re.search(r"(?m)^[^\n]*#\s*$", inter):
        entered = True
        break
save("interactive_enter_raw.txt", inter)
C("interactive_enter", entered, inter[-300:])

if entered:
    step = "echo INTERACTIVE_OK\r"
    s._send(step)
    t = time.time() + 10
    while time.time() < t:
        s._recv(0.2)
        if "INTERACTIVE_OK" in clean(s.buf):
            break
    s._send("id\r")
    time.sleep(1.0)
    s._recv(0.4)
    s._send("pwd\r")
    time.sleep(1.0)
    s._recv(0.4)
    s._send("exit\r")
    t = time.time() + 20
    exited = False
    while time.time() < t:
        s._recv(0.2)
        txt = clean(s.buf)
        tail = txt[-500:]
        if re.search(r"\[[^\]]+\]\s*>", tail) and "exit" in txt:
            exited = True
            break
    inter_all = clean(s.buf)
    save("interactive_transcript_raw.txt", inter_all)
    C("interactive_command_ok", "INTERACTIVE_OK" in inter_all,
      inter_all[-400:])
    C("interactive_exit_returned", exited, inter_all[-300:])
    res["transcript"].append("=== interactive ===\n" + inter_all)
else:
    C("interactive_command_ok", False, "did not enter shell")
    C("interactive_exit_returned", False, "did not enter shell")

# full transcript
save("parity_shell_transcript.txt", "\n\n".join(res["transcript"]))
s.close()

res["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
res["pass"] = all(v["ok"] for v in res["checks"].values())
with open(os.path.join(OUT, "shell_result.json"), "w") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("SHELL_ROW_PASS=%s checks=%d" % (res["pass"], len(res["checks"])))
