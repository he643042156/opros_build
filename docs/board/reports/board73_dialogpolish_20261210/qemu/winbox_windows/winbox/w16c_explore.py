#!/usr/bin/env python3
"""W16-C exploration: open AIROHA-POND page and pon1 dialog on own QEMU
(tunnel 127.0.0.1:18998 -> server 37081), dump OCR lines and save screenshots."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
BASE = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c"
OUT = os.path.join(BASE, "winbox", "explore")
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = "127.0.0.1:18998"
RES = {"host": HOST, "steps": {}}


def snap(tag, ymin=0, ymax=2000, xmin=0, xmax=4000):
    p, lines = x.ocr_lines(HWND, tag)
    sel = [(a, b, c) for a, b, c in lines if ymin <= b <= ymax and xmin <= a <= xmax]
    RES["steps"][tag] = {"png": p, "lines": sel}
    print("== %s %s" % (tag, p))
    for a, b, c in sel:
        print("%4d %4d %s" % (a, b, c))
    return p, lines


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION")
    raise SystemExit(1)
HWND = hwnd
print("session hwnd=%s offset=(%s,%s)" % (hwnd, ox, oy))
try:
    # --- open Interfaces, then AIROHA-POND from Configuration column ---
    x.open_interfaces(hwnd, ox, oy)
    snap("ifaces", ymin=250, ymax=800)
    p, lines = x.ocr_lines(hwnd, "ifaces_all")
    hit = find(lines, "airoha", xmin=1400)
    print("AIROHA config hit:", hit)
    if hit:
        x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
        snap("item_page", ymin=250, ymax=760)
    # close page(s)
    w.key(0x1B, 0.3); w.key(0x1B, 0.3)
    time.sleep(1.0)
    # --- open pon1 dialog ---
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces2_all")
    row = find(lines, "sfp1", xmin=200, xmax=1400) or find(lines, "pon1", xmin=200, xmax=1400)
    print("pon row:", row)
    if row:
        x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
        w.key(0x0D, 3.0)
        snap("dialog", ymin=250, ymax=900)
finally:
    json.dump(RES, open(os.path.join(OUT, "explore.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    proc.terminate()
