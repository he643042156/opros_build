#!/usr/bin/env python3
"""Read-only guest health/assets/markers via dbgsh (QEMU W16-B)."""
import sys
sys.path.insert(0, "/home/free/xg-040g-md/bin")
import xg_dbgsh

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 36992

CMDS = [
    ("libumsg", "busybox sha256sum /ros/lib/libumsg.so /ros/nova/bin/bridge2 2>&1"),
    ("provider_markers",
     "busybox grep -a -e 'explicit id' -e 'AMap object publish' -e 'hasHandler0' "
     "-e 'republish on first getall' /ros/ram/pon-provider.log | busybox tail -8"),
    ("modules", "busybox cat /proc/modules | busybox wc -l"),
    ("crash", "busybox dmesg | busybox grep -cE 'Oops|WARNING:|BUG:|kernel panic'"),
    ("provider_ps", "busybox ps | busybox grep pon-provider | busybox grep -v grep"),
    ("write_sect", "busybox cat /ros/ram/pon.conf | busybox wc -l"),
]
for name, cmd in CMDS:
    print("###", name)
    try:
        print(xg_dbgsh.run(cmd, "127.0.0.1", PORT, 20.0))
    except Exception as e:
        print("ERR", e)
