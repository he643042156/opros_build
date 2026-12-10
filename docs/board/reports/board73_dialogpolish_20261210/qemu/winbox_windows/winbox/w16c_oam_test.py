#!/usr/bin/env python3
"""OAM family test: page must show OAM tab, edit 5 fields, Apply."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/oamtest"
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


def snap(tag, hwnd):
    p, lines = x.ocr_lines(hwnd, tag)
    print("==", tag, p)
    for a, b, c in sorted(lines, key=lambda t: t[1]):
        if 440 <= b <= 800:
            print("%4d %4d %s" % (a, b, c))
    return lines


def text_into(hwnd, ox, oy, lines, needle, text):
    lab = find(lines, needle, ymin=440, ymax=1000)
    print("label", needle, lab)
    if not lab:
        return False
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
    w.ctrl_a(); w.paste_text(text); time.sleep(0.4)
    return True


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
    print("tabline:", tb)
    RES["tabline"] = tb[0][2] if tb else None
    x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    lines = snap("oam", hwnd)
    # dropdown oam operator -> ieee
    lab = find(lines, "oamoperator", ymin=440, ymax=1000) or find(lines, "operator", ymin=440, ymax=1000)
    print("op label", lab)
    if lab:
        x.click_at(hwnd, ox, oy, 1080, lab[1], wait=1.0)
        p2, l2 = x.ocr_lines(hwnd, "opdd")
        opts = [(a, b, c) for a, b, c in l2 if c.strip() and 500 <= b <= 850]
        print("opts", opts)
        pick = None
        for a, b, c in opts:
            if "ieee" in w.norm(c):
                pick = (a, b, c); break
        if pick:
            x.click_at(hwnd, ox, oy, pick[0] + 8, pick[1] + 6, wait=1.0)
    text_into(hwnd, ox, oy, lines, "oammodel", "MODL")
    text_into(hwnd, ox, oy, lines, "firmware", "FW1")
    text_into(hwnd, ox, oy, lines, "chipset", "0011223344556677")
    text_into(hwnd, ox, oy, lines, "geports", "8") or text_into(hwnd, ox, oy, lines, "ports", "8")
    lines = snap("oam_filled", hwnd)
    ap = find(lines, "apply", ymin=520, ymax=1000)
    print("apply", ap)
    if ap:
        x.click_at(hwnd, ox, oy, ap[0] + 15, ap[1] - 2, wait=2.5)
    lines = snap("oam_applied", hwnd)
finally:
    json.dump(RES, open(os.path.join(OUT, "oam.json"), "w"), indent=1)
    proc.terminate()
