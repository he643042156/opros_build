#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Raw dbgsh exchange self-test: connect after a delay, send a marker line,
dump what comes back.  Diagnostic only."""
import socket
import sys
import time

port = int(sys.argv[1])
delay = float(sys.argv[2])
cmd = sys.argv[3] if len(sys.argv) > 3 else "echo __M89B__; uname -a; echo __M89E__"

time.sleep(delay)
try:
    s = socket.create_connection(("127.0.0.1", port), timeout=5)
except OSError as e:
    print("CONNECT_ERR", e)
    sys.exit(1)
s.settimeout(0.5)
try:
    print("BANNER", repr(s.recv(4096)[:300]))
except Exception as e:
    print("BANNER_ERR", e)
time.sleep(0.3)
s.sendall((cmd + "\n").encode())
out = b""
end = time.time() + 8
while time.time() < end:
    try:
        d = s.recv(65536)
        if not d:
            print("EOF")
            break
        out += d
    except socket.timeout:
        continue
    except OSError as e:
        print("READ_ERR", e)
        break
print("RAW", repr(out[-3000:]))
s.close()
