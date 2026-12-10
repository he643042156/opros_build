#!/usr/bin/env python3
"""Run C: mode back to xgspon -> OMCI family; DES bool 0->1 Apply; lifecycle."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/runC"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = os.environ.get("W16C_HOST", "127.0.0.1:18998")
RES = {}


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


def open_page(hwnd, ox, oy, tag):
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, tag + "_ifaces")
    hit = find(lines, "airoha", xmin=1400)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, tag)
    return lines


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION"); raise SystemExit(1)
try:
    lines = open_page(hwnd, ox, oy, "item")
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    RES["strip"] = tb[0][2] if tb else None
    print("strip:", tb)
    # OMCI tab
    x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "omci")
    for a, b, c in sorted(lines, key=lambda t: t[1]):
        if 440 <= b <= 760:
            print("%4d %4d %s" % (a, b, c))
    des = find(lines, "enhanced", ymin=440, ymax=1000)
    print("des:", des)
    if des:
        x.click_at(hwnd, ox, oy, 990, des[1], wait=0.8)
    p, lines = x.ocr_lines(hwnd, "toggled")
    ap = find(lines, "apply", ymin=520, ymax=1000)
    print("apply:", ap)
    if ap:
        x.click_at(hwnd, ox, oy, ap[0] + 15, ap[1] - 2, wait=2.5)
    p, lines = x.ocr_lines(hwnd, "applied")
    RES["applied_png"] = p
    # lifecycle reopen
    w.key(0x1B, 0.3); w.key(0x1B, 0.3)
    time.sleep(1.0)
    lines2 = open_page(hwnd, ox, oy, "reopen")
    tb = [l for l in lines2 if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    if tb:
        x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
        p, l3 = x.ocr_lines(hwnd, "reopen_omci")
        for a, b, c in sorted(l3, key=lambda t: t[1]):
            if 440 <= b <= 760:
                print("%4d %4d %s" % (a, b, c))
        RES["reopen_png"] = p
finally:
    json.dump(RES, open(os.path.join(OUT, "runC.json"), "w"), indent=1)
    proc.terminate()
