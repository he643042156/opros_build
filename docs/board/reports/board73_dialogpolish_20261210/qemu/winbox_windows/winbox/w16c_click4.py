#!/usr/bin/env python3
"""W16-C action click v4: click, then report ALL WinBox.exe PIDs and all their
top-level windows after the click, plus launcher exit code."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import ctypes, os, json, subprocess, time
from ctypes import wintypes
from PIL import ImageGrab
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
u = ctypes.windll.user32
LABEL = sys.argv[1] if len(sys.argv) > 1 else "W16C-I-DINT"
TAG = sys.argv[2] if len(sys.argv) > 2 else "idint4"
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/clicks"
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


def winbox_pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq WinBox.exe", "/FO", "CSV"],
                         capture_output=True, text=True, errors="replace").stdout
    pids = []
    for ln in out.splitlines()[1:]:
        parts = [p.strip('"') for p in ln.split('","')]
        if len(parts) >= 2 and parts[0].lower() == "winbox.exe":
            pids.append(int(parts[1]))
    return pids


def windows_of(pids):
    out = []
    for h, t, c in w.enum_windows():
        wp = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(wp))
        if wp.value in pids:
            r = wintypes.RECT()
            u.GetWindowRect(h, ctypes.byref(r))
            out.append({"pid": wp.value, "hwnd": h, "title": t, "class": c,
                        "rect": [r.left, r.top, r.right, r.bottom],
                        "visible": bool(u.IsWindowVisible(h))})
    return out


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION")
    raise SystemExit(1)
res = {"label": LABEL}
try:
    print("before click pids", winbox_pids())
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "ifaces")
    row = find(lines, "sfp1", xmin=200, xmax=1400)
    x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
    w.key(0x0D, 3.0)
    p, lines = x.ocr_lines(hwnd, "dialog")
    hit = find(lines, LABEL, xmin=1200, xmax=1450)
    print("hit", hit)
    if not hit:
        raise SystemExit(2)
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=4.0)
    res["launcher_poll"] = proc.poll() if hasattr(proc, "poll") else None
    pids = winbox_pids()
    res["pids_after"] = pids
    wins = windows_of(pids)
    res["windows_after"] = wins
    print("pids after:", pids)
    for o in wins:
        print("WIN", o)
    ImageGrab.grab().save(os.path.join(OUT, TAG + "_fullscreen.png"))
finally:
    json.dump(res, open(os.path.join(OUT, TAG + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    try:
        proc.terminate()
    except Exception:
        pass
