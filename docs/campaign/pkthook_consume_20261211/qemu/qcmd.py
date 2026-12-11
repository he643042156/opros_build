#!/usr/bin/env python3
"""Run a command block in the guest dbgsh and print output."""
import socket, sys, time
port = int(sys.argv[1]); timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
cmd = sys.stdin.read()
s = socket.create_connection(("127.0.0.1", port), timeout=6)
s.settimeout(1.0)
try: s.recv(65536)
except OSError: pass
s.sendall(("echo D_BEGIN\n" + cmd + "\necho D_END\n").encode())
out = b""; end = time.time() + timeout
while time.time() < end:
    try:
        d = s.recv(65536)
        if not d: break
        out += d
        if b"D_END" in out: break
    except socket.timeout:
        continue
s.close()
sys.stdout.write(out.decode("utf-8", "replace"))
