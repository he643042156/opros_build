#!/usr/bin/env python3
"""Mode-first Apply test: set Mode=xgspon, Apply, then edit Operator ID, Apply."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/modeapply"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = os.environ.get("W16C_HOST", "127.0.0.1:18998")
VAL = sys.argv[1] if len(sys.argv) > 1 else "MO1"


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


def snap(tag, hwnd, y0=440, y1=700):
    p, lines = x.ocr_lines(hwnd, tag)
    print("==", tag, p)
    for a, b, c in lines:
        if y0 <= b <= y1:
            print("%4d %4d %s" % (a, b, c))
    return p, lines


def click_apply(hwnd, ox, oy, lines, tag):
    ap = find(lines, "apply", ymin=560, ymax=760)
    print("apply button:", ap)
    if not ap:
        return lines
    x.click_at(hwnd, ox, oy, ap[0] + 15, ap[1] - 2, wait=2.5)
    p, lines = x.ocr_lines(hwnd, tag)
    print("== after apply", tag)
    for a, b, c in lines:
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
    p, lines = snap("item", hwnd)
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    print("tabline:", tb)
    x.click_at(hwnd, ox, oy, tb[0][0] + 8, tb[0][1], wait=1.2)   # Mode tab
    p, lines = snap("mode_tab", hwnd)
    lab = find(lines, "Mode", ymin=500, ymax=620)
    sel = find(lines, "Selection", ymin=500, ymax=640)
    print("mode label:", lab, "selection:", sel)
    target_y = (sel[1] if sel else (lab[1] + 17))
    x.click_at(hwnd, ox, oy, 1080, target_y, wait=1.2)
    p, lines2 = x.ocr_lines(hwnd, "dd")
    opts = [(a, b, c) for a, b, c in lines2 if c.strip() and 520 <= b <= 800]
    print("dropdown options:")
    for o in opts:
        print("  ", o)
    pick = None
    for a, b, c in opts:
        if "xgspon" in w.norm(c):
            pick = (a, b, c); break
    if not pick:
        for a, b, c in opts:
            if "gpon" in w.norm(c) and "x" not in w.norm(c):
                pick = (a, b, c); break
    print("pick:", pick)
    if pick:
        x.click_at(hwnd, ox, oy, pick[0] + 8, pick[1] + 6, wait=1.5)
    p, lines = snap("mode_selected", hwnd)
    lines = click_apply(hwnd, ox, oy, lines, "mode_applied")
    # now OMCI tab + operator
    tb = [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]
    if tb:
        x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    p, lines = snap("omci", hwnd)
    lab = find(lines, "operator", ymin=440, ymax=1000)
    print("opid label:", lab)
    if lab:
        x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
        w.ctrl_a(); w.paste_text(VAL); time.sleep(0.6)
        w.key(0x09, 0.3)
    p, lines = snap("omci_filled", hwnd)
    lines = click_apply(hwnd, ox, oy, lines, "omci_applied")
finally:
    proc.terminate()
