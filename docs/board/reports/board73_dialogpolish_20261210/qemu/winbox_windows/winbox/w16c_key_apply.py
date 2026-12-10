#!/usr/bin/env python3
"""Keyboard commit test: edit Operator ID, Tab, Enter, Enter."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/keyapply"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = os.environ.get("W16C_HOST", "127.0.0.1:18998")
VAL = sys.argv[1] if len(sys.argv) > 1 else "KV1"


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
    x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "omci")
    lab = find(lines, "operator", ymin=440, ymax=1000)
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
    w.ctrl_a(); w.paste_text(VAL); time.sleep(0.6)
    w.key(0x09, 0.4)   # Tab
    w.key(0x0D, 0.8)   # Enter
    w.key(0x0D, 2.5)   # Enter again
    p, lines = x.ocr_lines(hwnd, "after")
    still = find(lines, "operator", ymin=440, ymax=1000)
    print("still open:", bool(still))
    for a, b, c in lines:
        if 440 <= b <= 700:
            print(a, b, c)
finally:
    proc.terminate()
