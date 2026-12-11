#!/usr/bin/env python3
"""Capture packet-template add interactive prompts (no args, then with name)."""
import sys
import time

sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
from ros_pty import RosSession  # noqa: E402

BD = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/boot83_20261211"
log = open(BD + "/transcripts/pty_probe3.log", "wb")
s = RosSession(log=log)
s.connect()
time.sleep(1.0)
s._recv(0.5)

out = b""


def pump(seconds):
    global out
    deadline = time.time() + seconds
    while time.time() < deadline:
        d = s._recv(0.4)
        if d:
            out += d


def seg(title):
    global out
    out += ("\n===== %s =====\n" % title).encode()


seg("packet-template add (no args)")
s.send_line("/tool traffic-generator packet-template add")
pump(6.0)
s._send(b"\x03")
pump(1.5)
s.send_line("")
pump(1.0)

seg("packet-template add name=b83t, wait 8s")
s.send_line("/tool traffic-generator packet-template add name=b83t")
pump(8.0)
s._send(b"\x03")
pump(1.5)
s.send_line("")
pump(1.0)

seg("packet-template print after")
s.send_line("/tool traffic-generator packet-template print detail")
pump(4.0)
s.send_line("")
pump(1.0)

s.close()
open(BD + "/transcripts/pty_probe3_raw.bin", "wb").write(out)
print(out.decode("utf-8", "replace"))
