#!/usr/bin/env python3
"""W16-C probe click-through v2: enumerate WinBox windows after clicking the
W16C-C-LINK action, OCR whichever window is present, and grab the full screen."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import ctypes, os, json, time
from ctypes import wintypes
from PIL import ImageGrab
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
u = ctypes.windll.user32
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/click2"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = "127.0.0.1:18998"


def rect(h):
    r = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    return r


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


def dump_windows(pid):
    out = []
    for h, t, c in w.enum_windows():
        wp = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(wp))
        if wp.value != pid:
            continue
        r = rect(h)
        vis = u.IsWindowVisible(h)
        out.append({"hwnd": h, "title": t, "class": c, "rect": [r.left, r.top, r.right, r.bottom],
                    "visible": bool(vis)})
    for o in out:
        print("WIN", o)
    return out


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION")
    raise SystemExit(1)
res = {"pid": proc.pid, "session": [hwnd, ox, oy]}
try:
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    row = find(lines, "sfp1", xmin=200, xmax=1400)
    print("row", row)
    x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
    w.key(0x0D, 3.0)
    p, lines = x.ocr_lines(hwnd, "dialog")
    hit = find(lines, "W16C-C", xmin=1200, xmax=1450)
    print("hit", hit)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=4.0)
    res["alive_after_click"] = proc.poll() is None
    res["windows"] = dump_windows(proc.pid)
    # full screen grab
    try:
        img = ImageGrab.grab()
        fp = os.path.join(OUT, "fullscreen.png")
        img.save(fp)
        print("fullscreen saved", fp)
        res["fullscreen"] = fp
    except Exception as e:
        print("grab err", e)
    # OCR largest visible window
    cands = [o for o in res["windows"] if o["visible"] and "QWindow" in o["class"]]
    if cands:
        best = max(cands, key=lambda o: (o["rect"][2] - o["rect"][0]) * (o["rect"][3] - o["rect"][1]))
        print("largest:", best)
        try:
            p, lines = x.ocr_lines(best["hwnd"], "after_click")
            res["after_click"] = [(a, b, c) for a, b, c in lines if 0 <= b <= 1000]
            for a, b, c in res["after_click"]:
                print("%4d %4d %s" % (a, b, c))
        except Exception as e:
            print("ocr err", e)
finally:
    json.dump(res, open(os.path.join(OUT, "click2.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    proc.terminate()
