#!/usr/bin/env python3
"""Dropdown diagnostic: open the Mode dropdown and dump every OCR line."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/dddiag"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = os.environ.get("W16C_HOST", "127.0.0.1:18998")


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION"); raise SystemExit(1)
try:
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    hit = find(lines, "airoha", xmin=1400)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, "item")
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    print("tabline", tb)
    x.click_at(hwnd, ox, oy, tb[0][0] + 8, tb[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "mode_tab")
    print("-- mode tab lines 450..700")
    for a, b, c in sorted(lines, key=lambda t: t[1]):
        if 450 <= b <= 700:
            print("%4d %4d %s" % (a, b, c))
    # click the dropdown box center: label Mode at y; value box to the right
    lab = find(lines, "Mode", ymin=500, ymax=620)
    print("mode label:", lab)
    x.click_at(hwnd, ox, oy, 1080, lab[1] + 20, wait=1.5)
    p, lines2 = x.ocr_lines(hwnd, "dd_open")
    print("-- after dropdown click, all lines 400..900")
    for a, b, c in sorted(lines2, key=lambda t: t[1]):
        if 400 <= b <= 900:
            print("%4d %4d %s" % (a, b, c))
finally:
    proc.terminate()
