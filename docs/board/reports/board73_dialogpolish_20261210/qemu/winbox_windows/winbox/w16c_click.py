#!/usr/bin/env python3
"""W16-C probe click-through: click the W16C-C-LINK action (target
Interfaces/AIROHA-POND) from the pon1 dialog and OCR the result."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/click"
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


def snap(tag, hwnd, ox, oy, sel=None):
    p, lines = x.ocr_lines(hwnd, tag)
    if sel:
        lines = [(a, b, c) for a, b, c in lines if sel[0] <= b <= sel[1]]
    print("== %s %s" % (tag, p))
    for a, b, c in lines:
        print("%4d %4d %s" % (a, b, c))
    return p, lines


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
    if not row:
        raise SystemExit("row not found")
    x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
    w.key(0x0D, 3.0)
    p, lines = snap("dialog", hwnd, ox, oy, (340, 700))
    res["dialog"] = [(a, b, c) for a, b, c in lines]
    hit = find(lines, "W16C-C", xmin=1200, xmax=1450)
    print("action hit:", hit)
    if hit:
        x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=4.0)
        p, lines = x.ocr_lines(hwnd, "after_click")
        res["after_click_png"] = p
        for a, b, c in lines:
            if 250 <= b <= 760:
                print("%4d %4d %s" % (a, b, c))
        res["after_click"] = [(a, b, c) for a, b, c in lines if 250 <= b <= 760]
finally:
    json.dump(res, open(os.path.join(OUT, "click.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    proc.terminate()
