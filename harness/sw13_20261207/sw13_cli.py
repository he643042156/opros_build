#!/usr/bin/env python3
"""SW-13: persistent RouterOS CLI session over SSH pty with sentinel attribution.

Supports plain commands, TAB:<prefix> (write prefix + TAB, capture completion
listing), and RAW:<text> (write text verbatim).  Saves:
  - attributed JSON  {command: output}
  - raw ANSI-stripped transcript
Retries the whole session on SSH auth rate-limit / transient failure.

Usage: sw13_cli.py <port> <out.json> <raw_out.txt> <cmd...>
"""
import json
import os
import pty
import re
import select
import sys
import time

port = sys.argv[1]
outp = sys.argv[2]
rawp = sys.argv[3]
cmds = sys.argv[4:]

ANSI = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>]")


def one_session(password):
    ssh = ["sshpass", "-p", password, "ssh", "-tt",
           "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
           "-o", "ConnectTimeout=8", "-o", "PreferredAuthentications=password",
           "-o", "ServerAliveInterval=15",
           "-p", port, "admin@127.0.0.1"]
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(ssh[0], ssh)
    buf = bytearray()

    def rd(t=0.6):
        end = time.time() + t
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.15)
            if not r:
                continue
            try:
                d = os.read(fd, 65536)
            except OSError:
                return False
            if not d:
                return False
            buf.extend(d)
        return True

    def wait_line(pat, t=20.0):
        end = time.time() + t
        rx = re.compile(rb"(?:^|\n)\s*" + re.escape(pat.encode()) + rb"\s*(?:\n|$)")
        while time.time() < end:
            if rx.search(bytes(buf)):
                return True
            if not rd(0.25):
                return False
        return False

    def sendln(s, settle=0.35):
        os.write(fd, s.encode() + b"\r")
        rd(settle)

    rd(2)
    if not wait_line("", 0.1) and b"[admin@" not in bytes(buf):
        pass
    for _ in range(50):
        if b"[admin@" in bytes(buf):
            break
        if b"Permission denied" in bytes(buf) or b"password" in bytes(buf).lower():
            break
        rd(0.5)
    if b"[admin@" not in bytes(buf):
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            os.kill(pid, 15)
        except OSError:
            pass
        return None, bytes(buf)

    # tolerate any first-login banner prompts
    for _ in range(3):
        os.write(fd, b"\r")
        rd(0.5)

    for i, c in enumerate(cmds):
        sendln(':put "__B%d__"' % i)
        wait_line("__B%d__" % i, 10)
        if c.startswith("TAB:"):
            os.write(fd, c[4:].encode() + b"\t")
            rd(1.6)
            rd(1.0)
            os.write(fd, b"\x03")  # Ctrl-C: abort the partially typed path so
            rd(0.8)                # the following :put sentinel executes
        elif c.startswith("RAW:"):
            os.write(fd, c[4:].encode())
            rd(1.2)
        else:
            sendln(c, 0.5)
            rd(2.2)
        sendln(':put "__E%d__"' % i)
        wait_line("__E%d__" % i, 15)
        rd(0.4)
    sendln(':put "__ZZ__"', 0.5)
    wait_line("__ZZ__", 10)
    rd(1.0)
    raw = bytes(buf)
    try:
        os.write(fd, b"quit\r")
    except OSError:
        pass
    try:
        os.close(fd)
    except OSError:
        pass
    try:
        os.kill(pid, 15)
    except OSError:
        pass
    return raw, None


raw = None
last_err = None
for password in ("1", ""):
    for attempt in range(4):
        raw, err = one_session(password)
        if raw is not None:
            break
        last_err = err
        time.sleep(2.0)
    if raw is not None:
        break
if raw is None:
    print("LOGIN FAILED; last buffer: %r" % (last_err or b"")[:300])
    sys.exit(1)

text = ANSI.sub(b"", raw).decode(errors="replace").replace("\r", "")
open(rawp, "w", encoding="utf-8").write(text)

lines = text.split("\n")
res = {}
cur = None
buf2 = []
for ln in lines:
    s = ln.strip()
    m = re.fullmatch(r"__B(\d+)__", s)
    m2 = re.fullmatch(r"__E(\d+)__", s)
    if m:
        cur = int(m.group(1))
        buf2 = []
    elif m2:
        if cur is not None and int(m2.group(1)) == cur:
            keep = [x for x in buf2
                    if x.strip() and "[admin@" not in x
                    and not re.fullmatch(r"\s*:put \"__[BE]\d+__\"\s*", x)]
            res[cur] = "\n".join(keep)
            cur = None
            buf2 = []
    elif cur is not None:
        buf2.append(ln)
    if s == "__ZZ__":
        break
out = {c: res.get(i, "<NO-MARKER>") for i, c in enumerate(cmds)}
json.dump(out, open(outp, "w"), indent=1, ensure_ascii=False)
print("wrote", outp, "raw", rawp, "commands=%d" % len(cmds))
for c in cmds:
    v = out[c].strip()
    first = v.split("\n")[0][:90] if v else "<empty>"
    print("  %-52s -> %s" % (c, first))
