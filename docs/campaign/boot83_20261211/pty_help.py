#!/usr/bin/env python3
"""Interactive RouterOS CLI help capture for the traffic-generator stream menu."""
import os
import sys
import time

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
from ros_pty import RosSession  # noqa: E402

BD = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/boot83_20261211"
log = open(BD + "/transcripts/pty_help.log", "wb")
s = RosSession(log=log)
s.connect()
time.sleep(1.0)
s._recv(0.5)

out = b""

def pump(seconds):
    global out
    deadline = time.time() + seconds
    while time.time() < deadline:
        d = s._recv(0.5)
        if d:
            out += d

def probe(text):
    global out
    out += b"\n===PROBE " + text.encode() + b"===\n"
    s._send(text.encode())
    pump(3.0)
    s._send(b"\x03")
    pump(1.0)
    s._send(b"\r")
    pump(1.0)

probe("/tool traffic-generator stream add ?")
probe("/tool traffic-generator stream add tx-template=")
s._send(b" ?")
pump(3.0)
s._send(b"\x03")
pump(1.0)
s._send(b"\r")
pump(1.0)

s.close()
open(BD + "/transcripts/pty_help_raw.bin", "wb").write(out)
print(out.decode("utf-8", "replace"))
