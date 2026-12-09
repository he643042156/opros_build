#!/usr/bin/env python3
"""W12-A: build a patched RouterOS webfig .jg carrying the PON extras page.

Modes:
  nested-item  insert {type:'item',path:[108,0]} page as a child of the
               Ethernet type page (hoping for a tab in the iface dialog)
  nested-map   same but type:'map'
  top-map      insert as a child of the Interfaces node (W10-A style)

Options:
  --sfp-gate sfprate   change the SFP tab gate on:'sfp' -> on:'sfprate'
  --probe-only         only a few fields (fast UI probe)

Outputs into OUTDIR: roteros-<hash>.jg.gz, roteros.info, linktext.txt,
patch_meta.json.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import re
import sys

BS = chr(92)
Q = "\"'"


def skip_string(s, i):
    q = s[i]
    i += 1
    while i < len(s):
        if s[i] == BS:
            i += 2
            continue
        if s[i] == q:
            return i + 1
        i += 1
    raise ValueError("unterminated string")


def match(s, i, op, cl):
    depth = 0
    while i < len(s):
        c = s[i]
        if c in Q:
            i = skip_string(s, i)
            continue
        if c == op:
            depth += 1
        elif c == cl:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unterminated " + op)


def own_children(seg):
    """Yield (start,end) of the first c:[...] array element objects."""
    depth = 0
    i = 0
    while i < len(seg):
        c = seg[i]
        if c in Q:
            i = skip_string(seg, i)
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == "c" and depth == 1 and seg.startswith("c:[", i):
            start = i + 2
            end = match(seg, start, "[", "]")
            arr = seg[start + 1:end - 1]
            j = 0
            while j < len(arr):
                while j < len(arr) and arr[j] in " \t\r\n,":
                    j += 1
                if j >= len(arr):
                    return
                if arr[j] == "{":
                    e = match(arr, j, "{", "}")
                    yield start + 1 + j, start + 1 + e
                    j = e
                elif arr[j] == "[":
                    j = match(arr, j, "[", "]")
                elif arr[j] in Q:
                    j = skip_string(arr, j)
                else:
                    j += 1
            return
        i += 1


def find_top(raw, want_name=None, want_title=None):
    i = raw.find("[") + 1
    while i < len(raw):
        while i < len(raw) and raw[i] in " \t\r\n,":
            i += 1
        if i >= len(raw) or raw[i] != "{":
            break
        e = match(raw, i, "{", "}")
        seg = raw[i:e]
        n = re.search(r"name:\s*'([^']*)'", seg[:300])
        t = re.search(r"title:\s*'([^']*)'", seg[:400])
        if (want_name and n and n.group(1) == want_name) or \
           (want_title and t and t.group(1) == want_title):
            return i, e
        i = e
    raise ValueError("top node not found")


def find_child(raw, a, b, want_title=None, want_name=None):
    seg = raw[a:b]
    for ca, cb in own_children(seg):
        ch = seg[ca:cb]
        n = re.search(r"name:\s*'([^']*)'", ch[:300])
        t = re.search(r"title:\s*'([^']*)'", ch[:400])
        if (want_title and t and t.group(1) == want_title) or \
           (want_name and n and n.group(1) == want_name):
            return a + ca, a + cb
    raise ValueError("child not found (%r/%r)" % (want_title, want_name))


def c_array_span(seg, base):
    """Span of the first depth-1 c:[ array (absolute offsets)."""
    depth = 0
    i = 0
    while i < len(seg):
        c = seg[i]
        if c in Q:
            i = skip_string(seg, i)
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == "c" and depth == 1 and seg.startswith("c:[", i):
            start = i + 2
            end = match(seg, start, "[", "]")
            return base + start, base + end
        i += 1
    raise ValueError("c array not found")


CONFIG = [
    ("Mode", "s1f0"), ("Operator ID", "s1f9"), ("Disable Enhanced Security", "s1fb"),
    ("Alloc ID Timeout", "s1fc"), ("OAM Operator", "s1fd"), ("OAM Model", "s201"),
    ("OAM Firmware Version", "s205"), ("OAM Chipset ID", "s206"),
    ("OAM GE Ports", "s207"),
]
STATUS = [
    ("Line State", "s220"), ("Optical Signal", "s221"), ("RX Power", "s222"),
    ("PHY Status", "s223"), ("XGTC State", "s224"), ("ONU State", "s225"),
    ("ONU ID", "s226"), ("Upstream TX Armed", "s227"),
    ("Data Path Configured", "s228"), ("Service Ready", "s229"),
    ("XGTC RX", "s22a"), ("PLOAMd RX", "s22b"), ("XGEM RX", "s22c"),
    ("Upstream Bursts TX", "s22d"), ("PLOAMu TX", "s22e"), ("XGEM TX", "s22f"),
    ("OMCI Channel", "s230"), ("LOID Auth", "s231"), ("OMCI RX Messages", "s232"),
    ("OMCI TX Messages", "s233"), ("OMCI Parse Errors", "s234"),
    ("T-CONT Count", "s235"), ("GEM Port Count", "s236"),
    ("GEM IWTP Count", "s237"), ("VLAN Rule Count", "s238"),
    ("VLAN IDs", "s239"), ("Data Path State", "s23a"), ("Active Alloc ID", "s23b"),
    ("Active GEM ID", "s23c"), ("Data Path Errors", "s23d"),
]


def page_def(mode, probe_only, minimal=False):
    if minimal:
        return ("{name:'PON Config',title:'PON Config',type:'%s',"
                "path:[108,0],c:[{name:'Mode',type:'string',id:'s1f0'}]}"
                % mode)
    cfg = CONFIG[:2] if probe_only else CONFIG
    st = STATUS[:2] if probe_only else STATUS
    kids = ["{name:'Line',type:'tab'}"]
    for name, fid in cfg:
        kids.append("{name:'%s',type:'string',id:'%s',width:140}" % (name, fid))
    kids.append("{name:'Status',type:'tab'}")
    for name, fid in st:
        kids.append("{name:'%s',type:'string',id:'%s',ro:1,width:140}"
                    % (name, fid))
    head = ("{name:'PON Config',title:'PON Config',type:'%s',path:[108,0],"
            "nonaddable:1,autorefresh:1000,c:[" % mode)
    return head + ",".join(kids) + "]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jg")
    ap.add_argument("outdir")
    ap.add_argument("--mode", choices=["nested-item", "nested-map", "top-map",
                                       "gate-only", "pon-status", "pon-tabpath",
                                       "pon-tabsection", "pon-table"], default="nested-item")
    ap.add_argument("--sfp-gate", choices=["sfprate", "none"], default="none")
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--minimal", action="store_true")
    ap.add_argument("--cmd", type=lambda x: int(x, 0), default=1)
    ap.add_argument("--status-path", default="108,0")
    ap.add_argument("--tab-style", choices=["array", "string", "inline"], default="array")
    args = ap.parse_args()

    raw = gzip.open(args.jg, "rb").read().decode("utf-8")
    meta = {"input": os.path.abspath(args.jg), "input_size": len(raw),
            "mode": args.mode, "sfp_gate": args.sfp_gate}

    if args.sfp_gate == "sfprate":
        old = "{name:'SFP',type:'tab',on:'sfp'}"
        new = "{name:'SFP',type:'tab',on:'sfprate'}"
        n = raw.count(old)
        if n != 1:
            raise SystemExit("SFP tab marker count %d != 1" % n)
        raw = raw.replace(old, new)
        meta["sfp_tab_offset"] = raw.find(new)

    if args.mode == "gate-only":
        pass
    elif args.mode == "pon-table":
        ia, ib = find_top(raw, want_name="Interfaces")
        ea, eb = find_child(raw, ia, ib, want_title="Ethernet")
        marker = "{name:'Ethernet',type:'tab'}"
        seg = raw[ea:eb]
        if seg.count(marker) != 1:
            raise SystemExit("Ethernet tab marker count %d" % seg.count(marker))
        pos = ea + seg.find(marker)
        if args.probe_only:
            views = ("{name:'Mode',type:'string',id:'s1f0'},"
                     "{name:'Line State',type:'string',id:'s220'}")
        else:
            views = ",".join(
                ["{name:'%s',type:'string',id:'%s'%s}"
                 % (n, f, "" if i < len(CONFIG) else ",ro:1")
                 for i, (n, f) in enumerate(CONFIG + STATUS)])
        elem = "{name:'PON Config',type:'table',path:[108,0],views:[%s]}," % views
        raw = raw[:pos] + elem + raw[pos:]
        meta["target_page"] = [ea, eb]
        meta["insert_at"] = pos
    elif args.mode == "pon-tabsection":
        ia, ib = find_top(raw, want_name="Interfaces")
        ea, eb = find_child(raw, ia, ib, want_title="Ethernet")
        marker = "{name:'Ethernet',type:'tab'}"
        seg = raw[ea:eb]
        if seg.count(marker) != 1:
            raise SystemExit("Ethernet tab marker count %d" % seg.count(marker))
        pos = ea + seg.find(marker)
        if args.probe_only:
            kids = ("{name:'PON Mode',type:'string',id:'s1f0',ro:1},"
                    "{name:'Line State',type:'string',id:'s220',ro:1}")
        else:
            kids = ",".join(
                ["{name:'%s',type:'string',id:'%s',width:140%s}"
                 % (n, f, "" if i < len(CONFIG) else ",ro:1")
                 for i, (n, f) in enumerate(CONFIG + STATUS)])
        if args.tab_style == "array":
            tab = "{name:'PON Config',type:'tab',path:[108,0]}"
        elif args.tab_style == "string":
            tab = "{name:'PON Config',type:'tab',path:'108,0'}"
        else:
            tab = "{name:'PON Config',type:'tab',inline:1,path:[108,0]}"
        elem = "%s,%s," % (tab, kids)
        raw = raw[:pos] + elem + raw[pos:]
        meta["target_page"] = [ea, eb]
        meta["insert_at"] = pos
    elif args.mode == "pon-tabpath":
        ia, ib = find_top(raw, want_name="Interfaces")
        ea, eb = find_child(raw, ia, ib, want_title="Ethernet")
        marker = "{name:'Ethernet',type:'tab'}"
        seg = raw[ea:eb]
        if seg.count(marker) != 1:
            raise SystemExit("Ethernet tab marker count %d" % seg.count(marker))
        pos = ea + seg.find(marker)
        if args.probe_only:
            kids = ("{name:'PON Mode',type:'string',id:'s1f0',ro:1},"
                    "{name:'Line State',type:'string',id:'s220',ro:1}")
        else:
            kids = ",".join(
                ["{name:'%s',type:'string',id:'%s',width:140%s}"
                 % (n, f, "" if i < len(CONFIG) else ",ro:1")
                 for i, (n, f) in enumerate(CONFIG + STATUS)])
        elem = ("{name:'PON Config',type:'tab',path:[108,0],c:[%s]},"
                % kids)
        raw = raw[:pos] + elem + raw[pos:]
        meta["target_page"] = [ea, eb]
        meta["insert_at"] = pos
    elif args.mode == "pon-status":
        ia, ib = find_top(raw, want_name="Interfaces")
        ea, eb = find_child(raw, ia, ib, want_title="Ethernet")
        marker = "{name:'Ethernet',type:'tab'}"
        seg = raw[ea:eb]
        if seg.count(marker) != 1:
            raise SystemExit("Ethernet tab marker count %d" % seg.count(marker))
        pos = ea + seg.find(marker)
        if args.probe_only:
            if args.status_path == "20,0":
                children = "{name:'Test Status',type:'string',id:'s1389',ro:1}"
            elif args.status_path == "108,0" and args.cmd == 0xfe0004:
                children = ("{name:'PON Mode',type:'string',id:'s1f0',ro:1},"
                            "{name:'Our Status',type:'string',id:'s1389',ro:1},"
                            "{name:'Obj Count',type:'number',id:'ufe0019',ro:1},"
                            "{name:'Line State',type:'string',id:'s220',ro:1}")
            else:
                children = ("{name:'PON Mode',type:'string',id:'s1f0',ro:1},"
                            "{name:'Line State',type:'string',id:'s220',ro:1}")
        else:
            cfg_s = ",".join(
                ["{name:'%s',type:'string',id:'%s',width:140}" % (n, f)
                 for (n, f) in CONFIG])
            st_s = ",".join(
                ["{name:'%s',type:'string',id:'%s',width:140,ro:1}" % (n, f)
                 for (n, f) in STATUS])
            children = ("%s,{name:'PON Status',type:'tab'},%s"
                        % (cfg_s, st_s))
        elem = ("{type:'status',path:[%s],cmd:%d,on:'pon',c:[%s]},"
                % (args.status_path, args.cmd, children))
        raw = raw[:pos] + elem + raw[pos:]
        meta["target_page"] = [ea, eb]
        meta["insert_at"] = pos
    elif args.mode.startswith("nested"):
        ia, ib = find_top(raw, want_name="Interfaces")
        ea, eb = find_child(raw, ia, ib, want_title="Ethernet")
        # The Ethernet type page is the one with inherit:'iface'
        seg = raw[ea:eb]
        if "inherit:'iface'" not in seg:
            raise SystemExit("Ethernet child is not the iface type page")
        arr_s, arr_e = c_array_span(seg, ea)
        ins = arr_e - 1
        page = page_def("item" if args.mode == "nested-item" else "map",
                        args.probe_only, args.minimal)
        before = raw[:ins].rstrip()
        sep = "" if before.endswith("[") else ","
        raw = raw[:ins] + sep + page + raw[ins:]
        meta["target_page"] = [ea, eb]
        meta["insert_at"] = ins
    else:
        ia, ib = find_top(raw, want_name="Interfaces")
        seg = raw[ia:ib]
        arr_s, arr_e = c_array_span(seg, ia)
        ins = arr_e - 1
        page = page_def("map", args.probe_only, args.minimal)
        before = raw[:ins].rstrip()
        sep = "" if before.endswith("[") else ","
        raw = raw[:ins] + sep + page + raw[ins:]
        meta["target_page"] = [ia, ib]
        meta["insert_at"] = ins

    data = raw.encode("utf-8")
    sha = hashlib.sha256(data).hexdigest()
    unique = "roteros-%s.jg" % sha[:16]
    os.makedirs(args.outdir, exist_ok=True)
    gzname = unique + ".gz"
    with open(os.path.join(args.outdir, gzname), "wb") as f:
        gz = gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0,
                           compresslevel=9)
        gz.write(data)
        gz.close()
    with open(os.path.join(args.outdir, "linktext.txt"), "w") as f:
        f.write(gzname)
    with open(os.path.join(args.outdir, "roteros.info"), "w") as f:
        f.write('{ crc: 2208956530, size: %d, name: "roteros.jg", '
                'unique: "%s", version: "7.26beta7" },\n' % (len(data), unique))
    meta.update({"decompressed_size": len(data), "decompressed_sha256": sha,
                 "unique": unique, "gz_size": os.path.getsize(
                     os.path.join(args.outdir, gzname)),
                 "gz_sha256": hashlib.sha256(
                     open(os.path.join(args.outdir, gzname), "rb").read()
                 ).hexdigest()})
    with open(os.path.join(args.outdir, "patch_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(json.dumps(meta, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
