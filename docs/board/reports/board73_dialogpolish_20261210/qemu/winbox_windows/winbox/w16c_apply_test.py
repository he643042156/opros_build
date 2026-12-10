#!/usr/bin/env python3
"""Apply test: open AIROHA-POND, OMCI tab, type a marker into Operator ID,
click Apply at the calibrated button center. Usage: w16c_apply_test.py VALUE TAG"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
VAL = sys.argv[1] if len(sys.argv) > 1 else "ZZ"
TAG = sys.argv[2] if len(sys.argv) > 2 else "t"
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/applytests"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = os.environ.get("W16C_HOST", "127.0.0.1:18998")
RES = {"value": VAL, "tag": TAG, "steps": {}}


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


def save(tag, p, lines):
    RES["steps"][tag] = {"png": p, "lines": [(a, b, c) for a, b, c in lines]}
    print("--", tag, p)


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION"); raise SystemExit(1)
try:
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    hit = find(lines, "airoha", xmin=1400)
    print("hit:", hit)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, "item")
    save("item", p, lines)
    t = [l for l in lines if "mode" in w.norm(l[2]) and "ponstatus" in w.norm(l[2])]
    if not t:
        # maybe already open: find tab line anywhere
        t = [l for l in lines if "ponstatus" in w.norm(l[2])]
    if not t:
        print("ITEM PAGE NOT FOUND"); raise SystemExit(3)
    x.click_at(hwnd, ox, oy, t[0][0] + 55, t[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "omci")
    save("omci", p, lines)
    lab = find(lines, "operator", ymin=440, ymax=1000)
    print("opid label:", lab)
    if not lab:
        print("OPID NOT FOUND"); raise SystemExit(4)
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.7)
    w.ctrl_a(); w.paste_text(VAL); time.sleep(0.7)
    p, lines = x.ocr_lines(hwnd, "filled")
    save("filled", p, lines)
    ap = find(lines, "apply", ymin=520, ymax=1000)
    print("apply:", ap)
    ok = find(lines, "OK", ymin=520, ymax=1000, xmin=1180)
    print("ok:", ok)
    if ap:
        for i in range(2):
            x.click_at(hwnd, ox, oy, ap[0] + 10, ap[1] - 8, wait=2.5)
    if ok:
        x.click_at(hwnd, ox, oy, ok[0] + 10, ok[1] - 8, wait=3.0)
        p, lines = x.ocr_lines(hwnd, "after_apply")
        save("after_apply", p, lines)
finally:
    json.dump(RES, open(os.path.join(OUT, TAG + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    proc.terminate()
