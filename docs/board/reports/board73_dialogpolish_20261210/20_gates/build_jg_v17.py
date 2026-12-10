#!/usr/bin/env python3
"""W16-C JG v17 builder.

v17 = v16 (official JG + AIROHA-POND item page) + three user-directed dialog edits:
  1. SFP tab gate retarget: {name:'SFP',type:'tab',on:'sfp'} -> on:'sfprate'
     (official mechanism; portinfo advertises caps & ~0x20 since W12-A).
  2. PON Status dialog tab restore: official status element bound to the config
     submenu path [108,0] cmd 0xfe0004, carrying ONLY the PON Status tab and the
     30 read-only status rows (W12-A construction minus the 9 config rows).
     Inserted immediately before the Ethernet tab marker in the iface type page.
  3. AIROHA-POND dialog action: research only, NOT SHIPPED. WinBox 4.5
     terminates when a dialog action opens any item page (official controls
     'Detect Internet' and 'Modem' included); action/map/query targets work.
     The page remains reachable via the Interfaces Configuration column.

Inverse proof: undo all three edits + the v16 item insertion -> official bytes.
"""
import gzip, hashlib, json, os, re, sys

BS = 92
Q = (34, 39)
S = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign"
OFF = os.path.join(S, "winbox_item_20261209_work/official/official_roteros.jg")
V14 = os.path.join(S, "winbox_edit_20261210_work/impl/roteros-v14a.jg")
V16 = os.path.join(S, "winbox_impl_20261210_work/jg/roteros-3e6f6c9a5e5e04c1.jg")
OUT = os.path.dirname(os.path.abspath(__file__))

OFF_SHA = "3adc422f3f9684cbfb4d408b3c2d98bbd19f3a3274fa49c8ad2db8fa41271109"
V16_SHA = "3e6f6c9a5e5e04c1284290e8a8e25ca6a97bc9500f1d210bf67bee0ac04486d6"

SFP_OLD = b"{name:'SFP',type:'tab',on:'sfp'}"
SFP_NEW = b"{name:'SFP',type:'tab',on:'sfprate'}"
ETH_TAB = b"{name:'Ethernet',type:'tab'}"
CABLE_TEST = (b"{name:'Cable Test',type:'contextmenu',autostart:1,"
              b"link:[{dst:'Interface'}],open:'Interfaces',tab:'Cable Test'}")


def skip_string(t, i):
    q = t[i]
    i += 1
    while i < len(t):
        if t[i] == BS:
            i += 2
            continue
        if t[i] == q:
            return i + 1
        i += 1
    raise ValueError("unterminated string")


def match_bytes(t, i, op, cl):
    op = op[0] if isinstance(op, bytes) else ord(op)
    cl = cl[0] if isinstance(cl, bytes) else ord(cl)
    depth = 0
    while i < len(t):
        c = t[i]
        if c in Q:
            i = skip_string(t, i)
            continue
        if c == op:
            depth += 1
        elif c == cl:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unterminated bracket")


def match(t, i, op, cl):
    return match_bytes(t, i, op, cl)


def array_elements(t, a):
    b = match(t, a, b"[", b"]")
    j = a + 1
    while j < b - 1:
        while j < b - 1 and t[j] in b" \t\r\n,":
            j += 1
        if j >= b - 1:
            break
        if t[j] == 123:
            e = match(t, j, b"{", b"}")
            yield j, e
            j = e
        elif t[j] == 91:
            j = match(t, j, b"[", b"]")
        else:
            j += 1


def own_children(t, a, b):
    i = a + 1
    depth = 0
    while i < b:
        c = t[i]
        if c in Q:
            i = skip_string(t, i)
            continue
        if c == 123:
            depth += 1
        elif c == 125:
            depth -= 1
        elif c == 99 and depth == 0 and t.startswith(b"c:[", i):
            for j, e in array_elements(t, i + 2):
                yield j, e
            return
        i += 1


def name_of(seg):
    m = re.search(rb"(?:name|title):\s*'([^']*)'", seg[:300])
    return m.group(1).decode("utf-8", "replace") if m else "?"


def find_top(t, want_name):
    ra = t.find(b"[")
    for j, e in array_elements(t, ra):
        if name_of(t[j:e]) == want_name:
            return j, e
    raise ValueError("top node not found: " + want_name)


def find_child_page(t, a, b, want_title, want_inherit=None):
    for j, e in own_children(t, a, b):
        seg = t[j:e]
        if name_of(seg) != want_title:
            continue
        if want_inherit is not None and want_inherit not in seg:
            continue
        return j, e
    raise ValueError("child page not found: " + want_title)


def status_rows():
    t = open(V14, "rb").read()
    head = b"{name:'Line State',type:'string',id:'s220'"
    a = t.find(head)
    assert a > 0, "Line State row not found"
    b = t.find(b"{name:'Data Path Errors',type:'string',id:'s23d'", a)
    assert b > a, "Data Path Errors row not found"
    e = match(t, b, "{", "}")
    rows = t[a:e]
    n = rows.count(b"{name:'")
    assert n == 30, "expected 30 status rows, got %d" % n
    assert b"ro:1" in rows
    return rows


def main():
    off = open(OFF, "rb").read()
    assert hashlib.sha256(off).hexdigest() == OFF_SHA, "official JG hash mismatch"
    v16 = open(V16, "rb").read()
    assert hashlib.sha256(v16).hexdigest() == V16_SHA, "v16 JG hash mismatch"
    rows = status_rows()
    # rows must be byte-identical to the item page's 30-row construction
    assert v16.count(rows) == 1, "v16 status rows not found exactly once"

    v17 = v16

    # 1) SFP gate retarget
    n = v17.count(SFP_OLD)
    assert n == 1, "SFP tab marker count %d != 1" % n
    sfp_off = v17.find(SFP_OLD)
    v17 = v17.replace(SFP_OLD, SFP_NEW)

    # 2) PON Status dialog element (W12-A semantics, no 9 config rows)
    status_elem = (b"{type:'status',path:[108,0],cmd:16646148,on:'pon',c:["
                   b"{name:'PON Status',type:'tab'}," + rows + b"]},")
    ia, ib = find_top(v17, "Interfaces")
    ea, eb = find_child_page(v17, ia, ib, "Ethernet", want_inherit=b"inherit:'iface'")
    seg = v17[ea:eb]
    assert seg.count(ETH_TAB) == 1, "Ethernet tab marker count in page %d != 1" % seg.count(ETH_TAB)
    assert seg.count(b"id:'b1388'") == 1, "pon field declaration missing"
    pos = ea + seg.find(ETH_TAB)
    v17 = v17[:pos] + status_elem + v17[pos:]
    status_off = pos

    # 3) AIROHA-POND dialog action: NOT SHIPPED. Research verdict (see report):
    #    WinBox 4.5 terminates when a dialog action (contextmenu) opens ANY
    #    item page, including official 'Detect Internet' / 'Modem'; official
    #    action/map/query page targets work. Evidence: probe2/probe3 QEMU
    #    matrices. The page stays reachable via the Interfaces Configuration
    #    column; no unofficial syntax is used.

    # ---------- inverse proof ----------
    r = v17
    # remove status element
    assert r[status_off:status_off + len(status_elem)] == status_elem
    r = r[:status_off] + r[status_off + len(status_elem):]
    # restore SFP gate
    assert r[sfp_off:sfp_off + len(SFP_NEW)] == SFP_NEW
    r = r[:sfp_off] + SFP_OLD + r[sfp_off + len(SFP_NEW):]
    assert r == v16, "inverse edits do not restore v16 bytes"
    # undo v16 item insertion -> official
    key = b"{title:'Detect Internet',type:'item',path:[132,1]"
    di = off.find(key)
    assert di > 0
    de = match(off, di, "{", "}")
    item = v16[de + 1:de + 1 + (len(v16) - len(off) - 1)]
    assert v16[:de] + b"," + item + v16[de + 1 + len(item):] == v16
    assert v16[:de] + v16[de + 1 + len(item):] == off, "item removal does not restore official bytes"

    # ---------- structure checks ----------
    checks = {}
    checks["size"] = len(v17)
    checks["v16_size_delta"] = len(v17) - len(v16)
    checks["sfp_tab_official_gate_count"] = v17.count(SFP_OLD)
    checks["sfp_tab_sfprate_gate_count"] = v17.count(SFP_NEW)
    checks["pon_status_tab_count"] = v17.count(b"{name:'PON Status',type:'tab'}")
    checks["status_rows_occurrences"] = v17.count(rows)
    checks["dialog_status_element_count"] = v17.count(
        b"{type:'status',path:[108,0],cmd:16646148,on:'pon',c:[")
    checks["airoha_title_count"] = v17.count(b"title:'AIROHA-POND'")
    checks["item_page_count"] = v17.count(b"{title:'AIROHA-POND',type:'item',path:[108,0]")
    assert checks["sfp_tab_official_gate_count"] == 0
    assert checks["sfp_tab_sfprate_gate_count"] == 1
    assert checks["pon_status_tab_count"] == 2, "dialog+item PON Status tabs"
    assert checks["status_rows_occurrences"] == 2, "rows twice (dialog + item page)"
    assert checks["dialog_status_element_count"] == 1
    assert checks["airoha_title_count"] == 1
    assert checks["item_page_count"] == 1

    data = v17
    sha = hashlib.sha256(data).hexdigest()
    unique = "roteros-%s.jg" % sha[:16]
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, unique)
    open(p, "wb").write(data)
    gzname = unique + ".gz"
    with open(os.path.join(OUT, gzname), "wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh,
                           compresslevel=9, mtime=0) as gz:
            gz.write(data)
    info = ('{ crc: 2208956530, size: %d, name: "roteros.jg", '
            'unique: "%s", version: "7.26beta7" },\n' % (len(data), unique))
    open(os.path.join(OUT, "roteros.info"), "w", newline="\n").write(info)
    open(os.path.join(OUT, "jg_link.txt"), "w", newline="\n").write(gzname)

    # dialog region parity: remove our three dialog-region edits -> official bytes
    a, b = 213900, 243400 + (len(v16) - len(off))  # v16 item insertion shifts region
    meta = {
        "variant": "v17",
        "kind": "v16 + PON-Status-dialog-tab + SFP-sfprate-gate (action entry not shipped: WinBox item-page action crash)",
        "baseline_v16": "3e6f6c9a (950093 B)",
        "unique": unique,
        "unique_stem": unique[:-3],
        "insert_offset_item": de,
        "sfp_gate_edit_offset_in_v16": sfp_off,
        "status_insert_offset_v17": status_off,
        "status_elem_len": len(status_elem),
        "decompressed_sha256": sha,
        "decompressed_size": len(data),
        "gz_sha256": hashlib.sha256(open(os.path.join(OUT, gzname), "rb").read()).hexdigest(),
        "gz_size": os.path.getsize(os.path.join(OUT, gzname)),
        "info_sha256": hashlib.sha256(open(os.path.join(OUT, "roteros.info"), "rb").read()).hexdigest(),
        "inverse_edits_equal_v16": True,
        "inverse_item_removal_equals_official": True,
        "structure_checks": checks,
    }
    json.dump(meta, open(os.path.join(OUT, "patch_meta.json"), "w"), indent=1)
    print(json.dumps(meta, indent=1))
    print("v17: %s size=%d sha=%s gz=%s" % (p, len(data), sha, meta["gz_sha256"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
