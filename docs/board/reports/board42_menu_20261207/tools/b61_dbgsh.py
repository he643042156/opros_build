#!/usr/bin/env python3
"""Boot #61 dbgsh helper (server side, credential-free observation).

Usage: b61_dbgsh.py 'shell command line; quoting is passed verbatim'
Sends the command to the guest's compat root shell on TCP 2222 and prints the
captured output between echo markers.  Read-only by convention: the caller is
responsible for not modifying guest or official state.
"""
import re
import socket
import sys
import time

BOARD = '192.168.50.136'
PORT = 2222


def dbg(cmd, timeout=30):
    s = socket.create_connection((BOARD, PORT), timeout=6)
    s.settimeout(0.5)
    try:
        s.recv(4096)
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
    txt = out.decode('utf-8', 'replace').replace('\r', '')
    keep = []
    for ln in txt.split('\n'):
        if re.match(r'^\s*(~ #\s*)?(echo )?D_(BEGIN|END)\s*$', ln):
            continue
        if "can't access tty" in ln:
            continue
        ln = re.sub(r'^\s*~ #\s?', '', ln)
        if ln.strip():
            keep.append(ln)
    return '\n'.join(keep).strip('\n')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    print(dbg(sys.argv[1]))
