#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Marker-based RouterOS compat debug-shell client for the m89f1 kit.

Why not the shared ros_dbgsh.py: the guest shell echoes the command text, so
a plain grep for a string that also appears in the command (a readiness
marker, or the crash-scan pattern words) can match the echo instead of real
output.  This client sends one line:

    echo __M89B__; <cmd>; echo __M89E__

and extracts only the lines between the exact marker outputs.  The echoed
input line is "echo __M89B__; ...", never equal to the marker alone.

Env: DBG_HOST (127.0.0.1), DBG_PORT (15462), DBG_TIMEOUT (60).
"""
import os
import re
import socket
import sys
import time

HOST = os.environ.get("DBG_HOST", "127.0.0.1")
PORT = int(os.environ.get("DBG_PORT", "15462"))
TIMEOUT = float(os.environ.get("DBG_TIMEOUT", "60"))

ANSI = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>]")


def decode(buf):
    return ANSI.sub(b"", buf).decode(errors="replace").replace("\r", "")


def marker_seen(buf):
    return any(ln.strip() == "__M89E__" for ln in decode(buf).split("\n"))


def run(cmd):
    s = socket.create_connection((HOST, PORT), timeout=5)
    s.settimeout(0.5)
    try:
        s.recv(8192)
    except OSError:
        pass
    time.sleep(0.2)
    s.sendall(("echo __M89B__; %s; echo __M89E__\n" % cmd).encode())

    out = b""
    end = time.time() + TIMEOUT
    while time.time() < end:
        try:
            data = s.recv(65536)
            if not data:
                break
            out += data
            if marker_seen(out):
                break
        except socket.timeout:
            continue
        except OSError:
            break
    s.close()

    # The compat shell may print its prompt on the same line as the output:
    #   ~ # __M89B__
    # Strip that prompt before comparing the markers.
    lines = []
    for raw in decode(out).split("\n"):
        ln = raw.strip()
        if ln.startswith("~ # "):
            ln = ln[4:].strip()
        elif ln in ("~ #", "#", "sh:"):
            ln = ""
        lines.append(ln)

    try:
        begin = lines.index("__M89B__")
    except ValueError:
        return ""
    result = []
    for ln in lines[begin + 1:]:
        if ln == "__M89E__":
            break
        if ln and "can't access tty" not in ln:
            result.append(ln)
    return "\n".join(result)


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: %s <cmd> [cmd ...]" % sys.argv[0])
    for cmd in sys.argv[1:]:
        print(run(cmd))


if __name__ == "__main__":
    main()
