#!/usr/bin/env python3
"""OAM tab scan + edit + Apply on final v17 (mode already epon-10g-10g)."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/oam2"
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
    p, lines = x.ocr_lines(hwnd, "item")
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    print("strip:", tb)
    RES["strip"] = tb[0][2] if tb else None
    found = False
    for dx in (55, 75, 95, 115, 135):
        x.click_at(hwnd, ox, oy, tb[0][0] + dx, tb[0][1], wait=1.3)
        p, l2 = x.ocr_lines(hwnd, "t%d" % dx)
        t = " ".join(c for a, b, c in l2).lower()
        if "oam operator" in t or "oam model" in t:
            print("OAM tab at dx", dx)
            RES["oam_dx"] = dx
            found = True
            break
    RES["oam_found"] = found
    if not found:
        raise SystemExit(2)
    for a, b, c in sorted(l2, key=lambda t: t[1]):
        if 440 <= b <= 900:
            print("%4d %4d %s" % (a, b, c))
    # operator dropdown -> ieee
    lab = find(l2, "operator", ymin=440, ymax=1000)
    if lab:
        x.click_at(hwnd, ox, oy, 1080, lab[1], wait=1.0)
        p3, l3 = x.ocr_lines(hwnd, "opdd")
        opts = [(a, b, c) for a, b, c in l3 if c.strip() and 500 <= b <= 900]
        print("opts:", opts)
        pick = None
        for a, b, c in opts:
            if "ieee" in w.norm(c):
                pick = (a, b, c); break
        if pick:
            x.click_at(hwnd, ox, oy, pick[0] + 8, pick[1] + 6, wait=1.0)
    text_into(hwnd, ox, oy, l2, "oammodel", "MODL")
    text_into(hwnd, ox, oy, l2, "firmware", "FW1")
    text_into(hwnd, ox, oy, l2, "chipset", "0011223344556677")
    text_into(hwnd, ox, oy, l2, "geports", "8") or text_into(hwnd, ox, oy, l2, "ports", "8")
    p, lines = x.ocr_lines(hwnd, "filled")
    for a, b, c in sorted(lines, key=lambda t: t[1]):
        if 440 <= b <= 760:
            print("%4d %4d %s" % (a, b, c))
    ap = find(lines, "apply", ymin=520, ymax=1000)
    print("apply:", ap)
    if ap:
        x.click_at(hwnd, ox, oy, ap[0] + 15, ap[1] - 2, wait=2.5)
    p, lines = x.ocr_lines(hwnd, "applied")
    RES["applied_png"] = p
finally:
    json.dump(RES, open(os.path.join(OUT, "oam2.json"), "w"), indent=1)
    proc.terminate()
