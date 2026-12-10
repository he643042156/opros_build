#!/usr/bin/env python3
"""Calibrate the AIROHA-POND Apply path: edit Operator ID then Enter, then
(if still open) click Apply at calibrated offsets."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/applycal"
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
    print("NO SESSION"); raise SystemExit(1)
try:
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    hit = find(lines, "airoha", xmin=1400)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, "item")
    print("item lines:", [(a,b,c) for a,b,c in lines if 250 <= b <= 760])
    t = [l for l in lines if "mode" in w.norm(l[2]) and "ponstatus" in w.norm(l[2])]
    if not t:
        # retry configuration click at new coordinates
        hit2 = find(lines, "airoha", xmin=1400)
        print("retry hit:", hit2)
        if hit2:
            x.click_at(hwnd, ox, oy, hit2[0] + 10, hit2[1] + 8, wait=3.0)
            p, lines = x.ocr_lines(hwnd, "item2")
            print("item2 lines:", [(a,b,c) for a,b,c in lines if 250 <= b <= 760])
            t = [l for l in lines if "mode" in w.norm(l[2]) and "ponstatus" in w.norm(l[2])]
    if not t:
        print("ITEM PAGE NOT FOUND"); raise SystemExit(3)
    x.click_at(hwnd, ox, oy, t[0][0] + 55, t[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "omci")
    lab = find(lines, "operator", ymin=440, ymax=900)
    print("opid label:", lab)
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
    w.ctrl_a(); w.paste_text("QQ"); time.sleep(0.6)
    p, lines = x.ocr_lines(hwnd, "filled")
    ap = find(lines, "apply", ymin=520, ymax=800)
    print("apply:", ap)
    # Try Enter first
    w.key(0x0D, 3.0)
    p, lines2 = x.ocr_lines(hwnd, "after_enter")
    still = find(lines2, "operator", ymin=440, ymax=900)
    print("still open after Enter:", bool(still))
    if still:
        # click Apply center variants
        for dy in (-25, -15, -5, 0, 5):
            x.click_at(hwnd, ox, oy, ap[0] + 30, ap[1] + dy, wait=2.0)
            p3, l3 = x.ocr_lines(hwnd, "apply_dy%d" % dy)
            print("clicked apply dy", dy, "still open:", bool(find(l3, "operator", ymin=440, ymax=900)))
            if not find(l3, "operator", ymin=440, ymax=900):
                break
finally:
    proc.terminate()
