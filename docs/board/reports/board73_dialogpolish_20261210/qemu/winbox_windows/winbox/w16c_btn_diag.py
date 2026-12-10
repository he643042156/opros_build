#!/usr/bin/env python3
"""Button click diagnostic: Cancel / Reset / Apply behavior on the item page."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/btndiag"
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
    print("offset", ox, oy)
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    hit = find(lines, "airoha", xmin=1400)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, "item")
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    print("tabline", tb)
    x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "omci")
    lab = find(lines, "operator", ymin=440, ymax=1000)
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
    w.ctrl_a(); w.paste_text("ZZZ"); time.sleep(0.6)
    p, lines = x.ocr_lines(hwnd, "filled")
    for key in ("cancel", "apply", "OK"):
        print(key, find(lines, key, ymin=520, ymax=1000))
    cancel = find(lines, "cancel", ymin=520, ymax=1000)
    if cancel:
        x.click_at(hwnd, ox, oy, cancel[0] + 15, cancel[1] - 8, wait=2.0)
    p, lines2 = x.ocr_lines(hwnd, "after_cancel")
    still = find(lines2, "operator", ymin=440, ymax=1000)
    print("after cancel still open:", bool(still))
finally:
    proc.terminate()
