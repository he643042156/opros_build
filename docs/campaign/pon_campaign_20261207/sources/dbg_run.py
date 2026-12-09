#!/usr/bin/env python3
"""Run commands through compat_init's /dbgsh (busybox sh over TCP).

No credentials: ros.dbgsh is a root shell in the initramfs namespace that
the boot command line enables for lab diagnostics.

Usage: dbg_run.py <port> <outfile> <command> [command...]
"""
import re
import socket
import sys
import time

port = int(sys.argv[1])
outp = sys.argv[2]
cmds = sys.argv[3:]

ANSI = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>]")


def main():
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    s.settimeout(0.5)
    buf = bytearray()

    def drain(t=0.6):
        end = time.time() + t
        while time.time() < end:
            try:
                d = s.recv(65536)
            except socket.timeout:
                continue
            if not d:
                return False
            buf.extend(d)
        return True

    drain(1.0)
    s.sendall(b"export PS1=''\n")
    drain(0.5)
    results = {}
    for i, cmd in enumerate(cmds):
        s.sendall(b"echo __B%d__\n" % i)
        s.sendall(cmd.encode() + b"\n")
        s.sendall(b"echo __E%d__\n" % i)
        end = time.time() + 20
        start = len(buf)
        while time.time() < end:
            drain(0.2)
            txt = bytes(buf[start:])
            if (b"__B%d__" % i) in txt and (b"__E%d__" % i) in txt:
                break
        txt = bytes(buf[start:])
        clean = ANSI.sub(b"", txt).decode(errors="replace").replace("\r", "")
        lines = clean.split("\n")
        keep = []
        active = False
        for ln in lines:
            st = ln.strip()
            if st == "__B%d__" % i:
                active = True
                continue
            if st == "__E%d__" % i:
                active = False
                continue
            if active:
                keep.append(ln)
        results[cmd] = "\n".join(keep)
    s.close()

    with open(outp, "w", encoding="utf-8") as f:
        for cmd in cmds:
            f.write("===== %s =====\n%s\n" % (cmd, results.get(cmd, "")))
    for cmd in cmds:
        first = "\n".join([l for l in results.get(cmd, "").split("\n")
                           if l.strip()][:4])
        print("--- %s\n%s" % (cmd, first))


if __name__ == "__main__":
    main()
