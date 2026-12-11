#!/usr/bin/env python3
"""Run one command in a QEMU guest dbgsh, command text from stdin.

usage: gdbg.py <port>   (reads command from stdin)
"""
import socket
import sys
import time

port = int(sys.argv[1])
cmd = sys.stdin.read()
timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
s = socket.create_connection(('127.0.0.1', port), timeout=6)
s.settimeout(2)
try:
    s.recv(65536)
except OSError:
    pass
s.sendall(('echo D_BEGIN\n' + cmd + '\necho D_END\n').encode())
out = b''
end = time.time() + timeout
while time.time() < end:
    try:
        d = s.recv(65536)
        if not d:
            break
        out += d
        if b'D_END' in out:
            break
    except socket.timeout:
        continue
s.close()
sys.stdout.write(out.decode('utf-8', 'replace'))
