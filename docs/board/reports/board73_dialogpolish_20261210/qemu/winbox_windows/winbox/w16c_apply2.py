#!/usr/bin/env python3
"""Apply test with Mode pre-set via CLI: OMCI edits + Apply, then OAM family."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/apply2"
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


def snap(tag, hwnd):
    p, lines = x.ocr_lines(hwnd, tag)
    print("==", tag, p)
    for a, b, c in sorted(lines, key=lambda t: t[1]):
        if 440 <= b <= 760:
            print("%4d %4d %s" % (a, b, c))
    return lines


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION"); raise SystemExit(1)
try:
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    hit = find(lines, "airoha", xmin=1400)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    lines = snap("item", hwnd)
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    # OMCI tab
    x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    lines = snap("omci", hwnd)
    lab = find(lines, "operator", ymin=440, ymax=1000)
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
    w.ctrl_a(); w.paste_text("AB"); time.sleep(0.5)
    des = find(lines, "enhanced", ymin=440, ymax=1000) or find(lines, "security", ymin=440, ymax=1000)
    print("des:", des)
    if des:
        x.click_at(hwnd, ox, oy, 990, des[1], wait=0.8)
    lab2 = find(lines, "alloc", ymin=440, ymax=1000)
    if lab2:
        x.click_at(hwnd, ox, oy, 1080, lab2[1], wait=0.6)
        w.ctrl_a(); w.paste_text("60"); time.sleep(0.5)
    lines = snap("filled", hwnd)
    ap = find(lines, "apply", ymin=520, ymax=1000)
    print("apply:", ap)
    if ap:
        x.click_at(hwnd, ox, oy, ap[0] + 15, ap[1] - 2, wait=2.5)
    lines = snap("applied", hwnd)
finally:
    proc.terminate()
