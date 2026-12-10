#!/usr/bin/env python3
"""Open pon1 dialog on the probe JG and dump the Actions panel OCR."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/probe"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = "127.0.0.1:18998"


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION")
    raise SystemExit(1)
res = {}
try:
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    row = find(lines, "sfp1", xmin=200, xmax=1400)
    print("pon row:", row)
    if row:
        x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
        w.key(0x0D, 3.0)
        p, lines = x.ocr_lines(hwnd, "dialog")
        sel = [(a, b, c) for a, b, c in lines if 250 <= b <= 700]
        res["dialog"] = {"png": p, "lines": sel}
        for a, b, c in sel:
            print("%4d %4d %s" % (a, b, c))
finally:
    json.dump(res, open(os.path.join(OUT, "dialog.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    proc.terminate()
