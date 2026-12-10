#!/usr/bin/env python3
"""W16-B JG v16 builder: official 7.26beta7 served JG + one AIROHA-POND item page.

Baseline: official_roteros.jg sha256 3adc422f... (947,187 B, pre-W12-A bytes).
v16 = official + inserted item page after the Detect Internet item (vRC1 page).
The pon1 dialog therefore returns to official byte parity (W12-A's status block
and the sfprate gate edit are absent because the baseline is the official JG).

Inverse proof: removing out[de:de+1+len(ITEM)] yields the official bytes exactly.
Dialog-region parity: the Ethernet type-page region [213900,243400) is compared
against the official baseline bytes.
"""
import gzip, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign"
OFF = os.path.join(S, "winbox_item_20261209_work/official/official_roteros.jg")
V14 = os.path.join(S, "winbox_edit_20261210_work/impl/roteros-v14a.jg")
OUT = HERE


def match_end(t, i):
    depth = 0
    q = None
    esc = False
    while i < len(t):
        c = t[i:i + 1]
        if q is not None:
            if esc:
                esc = False
            elif c == b"\\":
                esc = True
            elif c == q:
                q = None
        else:
            if c in (b"'", b'"'):
                q = c
            elif c == b"{":
                depth += 1
            elif c == b"}":
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    raise ValueError("unterminated")


def status_rows():
    t = open(V14, "rb").read()
    head = b"{name:'Line State',type:'string',id:'s220'"
    a = t.find(head)
    assert a > 0, "Line State row not found"
    b = t.find(b"{name:'Data Path Errors',type:'string',id:'s23d'", a)
    assert b > a, "Data Path Errors row not found"
    e = match_end(t, b)
    rows = t[a:e]
    n = rows.count(b"{name:'")
    assert n == 30, "expected 30 status rows, got %d" % n
    return rows


ROWS = status_rows()

ITEM = (
    b"{title:'AIROHA-POND',type:'item',path:[108,0],c:["
    b"{name:'Mode',type:'tab'},"
    b"{name:'mode',title:'Mode',type:'enm',id:'u1800',"
    b"values:{type:'static',map:['','gpon','xgpon','xgspon','epon-1g',"
    b"'epon-10g-1g','epon-10g-10g']}},"
    b"{name:'omcifam',type:'cond',hidedynamicly:1,"
    b"c:[{on:'mode',pred:{type:'number',value:[0,1,2,3]}}]},"
    b"{name:'oamfam',type:'cond',hidedynamicly:1,"
    b"c:[{on:'mode',pred:{type:'number',value:[4,5,6]}}]},"
    b"{name:'OMCI',type:'tab',on:'omcifam'},"
    b"{name:'Operator ID',type:'string',id:'s1f9',max:4},"
    b"{name:'Disable Enhanced Security',type:'bool',id:'b1802'},"
    b"{name:'Alloc ID Timeout',type:'number',id:'u1803',min:0,max:86400},"
    b"{name:'OAM',type:'tab',on:'oamfam'},"
    b"{name:'OAM Operator',type:'enm',id:'u1801',"
    b"values:{type:'static',map:['ieee','ctc']}},"
    b"{name:'OAM Model',type:'string',id:'s201',max:4,opt:1},"
    b"{name:'OAM Firmware Version',type:'string',id:'s205',max:127,opt:1},"
    b"{name:'OAM Chipset ID',type:'string',id:'s206',max:16,opt:1},"
    b"{name:'OAM GE Ports',type:'number',id:'u1804',min:1,max:64},"
    b"{name:'PON Status',type:'tab'},"
    b"{type:'status',path:[108,0],cmd:16646148,c:[" + ROWS + b"]}"
    b"]}"
)


def build(s, item):
    key = b"{title:'Detect Internet',type:'item',path:[132,1]"
    di = s.find(key)
    assert di > 0, "Detect Internet item not found"
    de = match_end(s, di)
    return s[:de] + b"," + item + s[de:], de


def main():
    s = open(OFF, "rb").read()
    offsha = hashlib.sha256(s).hexdigest()
    assert offsha.startswith("3adc422f"), "official JG hash mismatch: " + offsha
    out, de = build(s, ITEM)
    # inverse proof
    removed = out[:de] + out[de + 1 + len(ITEM):]
    assert removed == s, "inverse removal does not restore official bytes"
    # dialog region parity: the official bytes of the Ethernet type-page region
    a, b = 213900, 243400
    reg_official = s[a:b]
    pre = s[a:de] if de > a else b""
    post = s[max(de, a):b] if b > de else b""
    assert pre + post == reg_official
    sha = hashlib.sha256(out).hexdigest()
    unique = "roteros-%s.jg" % sha[:16]
    p = os.path.join(OUT, unique)
    open(p, "wb").write(out)
    with open(p + ".gz", "wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh,
                           compresslevel=9, mtime=0) as gz:
            gz.write(out)
    info = ('{ crc: 2208956530, size: %d, name: "roteros.jg", '
            'unique: "%s", version: "7.26beta7" },\n' % (len(out), unique))
    open(os.path.join(OUT, "roteros.info"), "w", newline="\n").write(info)
    open(os.path.join(OUT, "jg_link.txt"), "w", newline="\n").write(unique + ".gz")
    meta = {
        "variant": "v16",
        "kind": "official+AIROHA-POND-item",
        "baseline": "official_roteros.jg 3adc422f (947187 B)",
        "unique": unique,
        "unique_stem": unique[:-3],
        "insert_offset": de,
        "item_len": len(ITEM),
        "decompressed_sha256": sha,
        "decompressed_size": len(out),
        "gz_sha256": hashlib.sha256(open(p + ".gz", "rb").read()).hexdigest(),
        "gz_size": os.path.getsize(p + ".gz"),
        "info_sha256": hashlib.sha256(open(os.path.join(OUT, "roteros.info"), "rb").read()).hexdigest(),
        "dialog_region_parity": {
            "region": [a, b],
            "official_sha256": hashlib.sha256(reg_official).hexdigest(),
            "inverse_removal_equals_official": True,
        },
        "inverse_removal_sha256": hashlib.sha256(removed).hexdigest(),
    }
    json.dump(meta, open(os.path.join(OUT, "patch_meta.json"), "w"), indent=1)
    print("v16: %s size=%d sha=%s gz=%s" % (p, len(out), sha, meta["gz_sha256"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
