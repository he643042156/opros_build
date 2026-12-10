#!/usr/bin/env python3
"""W16-C final QEMU WinBox matrix (own instance, tunnel 18998).

Q1 item page four tabs + PON Status rows
Q2 OMCI edit + DES checkbox + Apply (bool slot)
Q3 mode gating (xgspon->OMCI, epon-10g-10g->OAM)
Q4 OAM edit + Apply
Q5 lifecycle reopen
Q6 pon1 dialog: no SFP tab, PON Status dialog tab present, official PON rows only
Q7 dialog PON Status tab rows
Q8 Actions list: AIROHA-POND NOT present (research verdict: item-page action
   crashes WinBox; not shipped)
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import os, json, time
sys.path.insert(0, r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/rc16")
import wb as x
w = x.w
OUT = r"E:/project/ipq_router/XG-040G-MD/fwdfast/.agent_tmp/w16c/winbox/final"
os.makedirs(OUT, exist_ok=True)
w.SHOTS = os.path.join(OUT, "shots")
os.makedirs(w.SHOTS, exist_ok=True)
HOST = "127.0.0.1:18998"
RES = {"host": HOST, "steps": {}}


def save(tag, p, lines):
    RES["steps"][tag] = {"png": p, "lines": [(a, b, c) for a, b, c in lines]}
    print("--", tag, p)


def find(lines, needle, xmin=0, ymin=0, ymax=2000, xmax=4000):
    ndl = w.norm(needle)
    for a, b, c in lines:
        if ymin <= b <= ymax and xmin <= a <= xmax and ndl in w.norm(c):
            return (a, b, c)
    return None


def tabline(lines):
    for a, b, c in lines:
        n = w.norm(c)
        if "mode" in n and ("ponstatus" in n or "omci" in n or "oam" in n):
            return (a, b, c)
    return None


def click_item_tab(hwnd, ox, oy, lines, name, tag):
    tb = tabline(lines)
    if not tb:
        print("no item tab strip"); return None, None
    dx = {"mode": 8, "omci": 55, "oam": 55, "pon status": 150}
    xp = tb[0] + dx.get(name.lower(), 8)
    x.click_at(hwnd, ox, oy, xp, tb[1], wait=1.5)
    p, lines2 = x.ocr_lines(hwnd, tag)
    save(tag, p, lines2)
    return p, lines2


def text_into(hwnd, ox, oy, lines, needle, tag, text, ymin=440, ymax=900):
    lab = find(lines, needle, ymin=ymin, ymax=ymax)
    if not lab:
        print("label not found:", needle); return False
    x.click_at(hwnd, ox, oy, 1080, lab[1], wait=0.6)
    w.ctrl_a(); w.paste_text(text); time.sleep(0.4)
    return True


def apply(hwnd, ox, oy, lines, tag):
    ap = find(lines, "apply", ymin=520, ymax=800)
    if not ap:
        print("apply not found"); return None
    x.click_at(hwnd, ox, oy, ap[0] + 10, ap[1] + 8, wait=3.0)
    p, lines2 = x.ocr_lines(hwnd, tag)
    save(tag, p, lines2)
    return lines2


def open_item_page(hwnd, ox, oy, tag):
    x.open_interfaces(hwnd, ox, oy)
    p, lines = x.ocr_lines(hwnd, tag + "_ifaces")
    hit = find(lines, "airoha", xmin=1400)
    print("config hit:", hit)
    if not hit:
        return None, None
    x.click_at(hwnd, ox, oy, hit[0] + 10, hit[1] + 8, wait=3.0)
    p, lines = x.ocr_lines(hwnd, tag)
    save(tag, p, lines)
    return p, lines


def main():
    proc, hwnd, ox, oy = x.launch(host=HOST)
    if not hwnd:
        print("NO SESSION"); return 1
    try:
        # ---- item page ----
        p, lines = open_item_page(hwnd, ox, oy, "p1_item")
        tb = tabline(lines)
        print("item tabs:", tb)
        # Q1 PON Status rows
        p, lines = click_item_tab(hwnd, ox, oy, lines, "PON Status", "p1_status")
        rows_hit = find(lines, "line state") or find(lines, "optical") or find(lines, "data path")
        RES["q1_status_rows"] = bool(rows_hit)
        print("status rows hit:", rows_hit)
        # Q2 OMCI edits
        p, lines = click_item_tab(hwnd, ox, oy, lines, "OMCI", "p1_omci")
        text_into(hwnd, ox, oy, lines, "operator", "opid", "AB")
        des = find(lines, "enhanced", ymin=440, ymax=900) or find(lines, "security", ymin=440, ymax=900)
        print("des label:", des)
        if des:
            x.click_at(hwnd, ox, oy, 985, des[1], wait=0.8)
        text_into(hwnd, ox, oy, lines, "alloc", "alloc", "60")
        p, lines = x.ocr_lines(hwnd, "p1_omci_filled")
        save("p1_omci_filled", p, lines)
        lines = apply(hwnd, ox, oy, lines, "p1_omci_applied") or lines
        # Q3 mode -> OAM family
        tb = tabline(lines)
        print("tabs after omci apply:", tb)
        lab = find(lines, "Mode", ymin=500, ymax=620)
        if lab:
            x.click_at(hwnd, ox, oy, 1080, lab[1], wait=1.0)
            p2, lines2 = x.ocr_lines(hwnd, "p1_modedd")
            opts = [(a, b, c) for a, b, c in lines2 if c.strip() and a > 900]
            print("mode opts:", opts)
            pick = None
            for a, b, c in opts:
                if "epon" in w.norm(c) and "10g" in w.norm(c):
                    pick = (a, b, c); break
            if pick:
                x.click_at(hwnd, ox, oy, pick[0] + 8, pick[1] + 8, wait=1.5)
        p, lines = x.ocr_lines(hwnd, "p1_oam_family")
        save("p1_oam_family", p, lines)
        print("tabs after epon:", tabline(lines))
        # Q4 OAM edits
        p, lines = click_item_tab(hwnd, ox, oy, lines, "OAM", "p1_oam")
        lab = find(lines, "oamoperator", ymin=440, ymax=900) or find(lines, "operator", ymin=440, ymax=900)
        if lab:
            x.click_at(hwnd, ox, oy, 1080, lab[1], wait=1.0)
            p2, lines2 = x.ocr_lines(hwnd, "p1_oamdd")
            opts = [(a, b, c) for a, b, c in lines2 if c.strip() and a > 900]
            pick = None
            for a, b, c in opts:
                if "ieee" in w.norm(c):
                    pick = (a, b, c); break
            if pick:
                x.click_at(hwnd, ox, oy, pick[0] + 8, pick[1] + 8, wait=1.0)
        text_into(hwnd, ox, oy, lines, "oammodel", "oammodel", "MODL")
        text_into(hwnd, ox, oy, lines, "firmware", "oamfw", "FW1")
        text_into(hwnd, ox, oy, lines, "chipset", "oamchip", "0011223344556677")
        text_into(hwnd, ox, oy, lines, "geports", "oamge", "8") or \
            text_into(hwnd, ox, oy, lines, "ports", "oamge2", "8")
        p, lines = x.ocr_lines(hwnd, "p1_oam_filled")
        save("p1_oam_filled", p, lines)
        lines = apply(hwnd, ox, oy, lines, "p1_oam_applied") or lines
        # Q5 lifecycle reopen
        w.key(0x1B, 0.3); w.key(0x1B, 0.3)
        time.sleep(1.0)
        p, lines = open_item_page(hwnd, ox, oy, "p2_item")
        print("tabs after reopen:", tabline(lines))
        w.key(0x1B, 0.3); w.key(0x1B, 0.3)
        time.sleep(1.0)

        # ---- pon1 dialog ----
        x.open_interfaces(hwnd, ox, oy)
        p, lines = x.ocr_lines(hwnd, "dialog_ifaces")
        row = find(lines, "sfp1", xmin=200, xmax=1400) or find(lines, "pon1", xmin=200, xmax=1400)
        print("pon row:", row)
        if row:
            x.click_at(hwnd, ox, oy, row[0] + 10, row[1] + 8, wait=0.8)
            w.key(0x0D, 3.0)
            p, lines = x.ocr_lines(hwnd, "dialog")
            save("dialog", p, lines)
            strip = find(lines, "general")
            print("dialog tab strip:", strip)
            RES["q6_tab_strip"] = strip[2] if strip else None
            # Q6 PON tab official rows only
            if strip:
                x.click_at(hwnd, ox, oy, strip[0] + 60, strip[1], wait=1.2)
                p, lines = x.ocr_lines(hwnd, "dialog_pon")
                save("dialog_pon", p, lines)
                txt = " ".join(c for a, b, c in lines).lower()
                RES["q6_pon_has_official"] = ("olt max mtu" in txt or "vendor id" in txt)
                RES["q6_pon_has_config_block"] = any(k in txt for k in
                    ["disable enhanced", "alloc id", "oam operator", "oam model", "oam firmware", "oam chipset", "oam ge"])
                print("pon official rows:", RES["q6_pon_has_official"], "config block:", RES["q6_pon_has_config_block"])
                # Q7 PON Status tab: click candidate xs, stop when status rows appear
                found = False
                base = strip
                for dx in (95, 115, 135, 155, 175, 195):
                    x.click_at(hwnd, ox, oy, base[0] + dx, base[1], wait=1.2)
                    p, l2 = x.ocr_lines(hwnd, "dialog_st_%d" % dx)
                    txt2 = " ".join(c for a, b, c in l2).lower()
                    if "line state" in txt2 or "optical" in txt2 or "data path" in txt2:
                        save("dialog_status", p, l2)
                        RES["q7_status_rows_hit_dx"] = dx
                        found = True
                        break
                RES["q7_status_rows"] = found
                print("dialog status rows found:", found)
            # Q8 Actions list check
            txt = " ".join(c for a, b, c in lines).lower()
            RES["q8_action_present"] = "airoha-pond" in [w.norm(c) for a, b, c in lines if 1200 <= a <= 1450]
            print("actions list lines:", [(a, b, c) for a, b, c in lines if 1200 <= a <= 1450 and 380 <= b <= 650])
    finally:
        json.dump(RES, open(os.path.join(OUT, "matrix.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
