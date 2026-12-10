#!/usr/bin/env python3
"""W16-C final v17 Run A: item page PON Status rows + OMCI Apply + lifecycle,
then pon1 dialog (tabs, PON official rows, PON Status tab, Actions list)."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/finalA"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = os.environ.get("W16C_HOST", "127.0.0.1:18998")
RES = {"host": HOST, "steps": {}}


def save(tag, p, lines, y0=0, y1=2000):
    sel = [(a, b, c) for a, b, c in lines if y0 <= b <= y1]
    RES["steps"][tag] = {"png": p, "lines": sel}
    print("--", tag, p)
    for a, b, c in sorted(sel, key=lambda t: t[1]):
        print("%4d %4d %s" % (a, b, c))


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
    print("config hit:", hit)
    if not hit:
        return None
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, tag)
    save(tag, p, lines, 440, 760)
    return lines


def tabstrip(lines):
    return [l for l in lines if "ponstatus" in w.norm(l[2]) and "mode" in w.norm(l[2])]


proc, hwnd, ox, oy = x.launch(host=HOST)
if not hwnd:
    print("NO SESSION"); raise SystemExit(1)
try:
    # ---- item page ----
    lines = open_page(hwnd, ox, oy, "item")
    tb = tabstrip(lines)
    RES["item_tabs"] = tb[0][2] if tb else None
    print("item tabs:", tb)
    # PON Status rows
    x.click_at(hwnd, ox, oy, tb[0][0] + 150, tb[0][1], wait=1.5)
    p, lines = x.ocr_lines(hwnd, "item_status")
    save("item_status", p, lines, 440, 900)
    RES["item_status_rows"] = bool(find(lines, "line state") or find(lines, "optical") or find(lines, "data path"))
    # OMCI edits
    tb = tabstrip(lines) or tb
    x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
    p, lines = x.ocr_lines(hwnd, "item_omci")
    save("item_omci", p, lines, 440, 760)
    lab = find(lines, "operator", ymin=440, ymax=1000)
    if lab:
        x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
        w.ctrl_a(); w.paste_text("AB"); time.sleep(0.5)
    des = find(lines, "enhanced", ymin=440, ymax=1000)
    if des:
        x.click_at(hwnd, ox, oy, 990, des[1], wait=0.8)
    lab2 = find(lines, "alloc", ymin=440, ymax=1000)
    if lab2:
        x.click_at(hwnd, ox, oy, 1080, lab2[1], wait=0.6)
        w.ctrl_a(); w.paste_text("60"); time.sleep(0.5)
    p, lines = x.ocr_lines(hwnd, "item_filled")
    save("item_filled", p, lines, 440, 760)
    ap = find(lines, "apply", ymin=520, ymax=1000)
    print("apply:", ap)
    if ap:
        x.click_at(hwnd, ox, oy, ap[0] + 15, ap[1] - 2, wait=2.5)
    p, lines = x.ocr_lines(hwnd, "item_applied")
    save("item_applied", p, lines, 440, 760)
    # lifecycle reopen
    w.key(0x1B, 0.3); w.key(0x1B, 0.3)
    time.sleep(1.0)
    lines2 = open_page(hwnd, ox, oy, "item_reopen")
    tb = tabstrip(lines2 or [])
    print("reopen tabs:", tb)
    if tb:
        x.click_at(hwnd, ox, oy, tb[0][0] + 55, tb[0][1], wait=1.2)
        p, lines2 = x.ocr_lines(hwnd, "item_reopen_omci")
        save("item_reopen_omci", p, lines2, 440, 760)
        RES["lifecycle_operator"] = find(lines2, "AB", ymin=440, ymax=760) is not None
    # close item page
    w.key(0x1B, 0.3); w.key(0x1B, 0.3)
    time.sleep(1.0)
    # ---- pon1 dialog ----
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, "dialog_ifaces")
    row = find(lines, "sfp1", xmin=200, xmax=1400) or find(lines, "pon1", xmin=200, xmax=1400)
    if not row:
        print("ROW NOT FOUND"); raise SystemExit(4)
    x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
    w.key(0x0D, 3.0)
    p, lines = x.ocr_lines(hwnd, "dialog")
    save("dialog", p, lines, 250, 900)
    strip = find(lines, "general")
    RES["dialog_tab_strip"] = strip[2] if strip else None
    RES["dialog_has_sfp"] = any("sfp" == w.norm(c) or w.norm(c).endswith(" sfp") or w.norm(c).startswith("sfp ")
                                for a, b, c in lines if 300 <= b <= 360)
    print("dialog strip:", strip, "has_sfp:", RES["dialog_has_sfp"])
    if strip:
        # PON tab official rows
        x.click_at(hwnd, ox, oy, strip[0] + 60, strip[1], wait=1.2)
        p, lines = x.ocr_lines(hwnd, "dialog_pon")
        save("dialog_pon", p, lines, 380, 760)
        txt = " ".join(c for a, b, c in lines).lower()
        RES["pon_official_rows"] = ("olt max mtu" in txt or "vendor id" in txt or "omcc" in txt)
        RES["pon_config_block_absent"] = not any(k in txt for k in
            ["disable enhanced", "alloc id", "oam operator", "oam model", "oam firmware", "oam chipset", "oam ge"])
        # PON Status tab (scan)
        found = False
        for dx in (90, 110, 130, 150, 170, 190):
            x.click_at(hwnd, ox, oy, strip[0] + dx, strip[1], wait=1.2)
            p, l2 = x.ocr_lines(hwnd, "dst_%d" % dx)
            t2 = " ".join(c for a, b, c in l2).lower()
            if "line state" in t2 or "optical" in t2 or "data path" in t2:
                save("dialog_status", p, l2, 380, 900)
                RES["dialog_status_dx"] = dx
                found = True
                break
        RES["dialog_status_rows"] = found
        # Actions list (re-OCR dialog lines from the last capture)
        lines = l2 if found else lines
        acts = [(a, b, c) for a, b, c in lines if 1200 <= a <= 1500 and 380 <= b <= 700]
        RES["actions"] = acts
        RES["action_airoha_present"] = any("airoha" in w.norm(c) for a, b, c in acts)
        print("actions:", acts)
finally:
    json.dump(RES, open(os.path.join(OUT, "runA.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    proc.terminate()
