#!/usr/bin/env python3
"""W16-C probe: insert several action-entry variants into v17 and emit a
servable JG (gz + info) for runtime swap into the running QEMU guest."""
import gzip, hashlib, json, os, sys

S = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign"
V17 = os.path.join(S, "dialog_polish_20261210_work/build/roteros-dd34e6b71e47f9c4.jg")
OUT = "/tmp/w16c/probe"

CABLE_TEST = (b"{name:'Cable Test',type:'contextmenu',autostart:1,"
              b"link:[{dst:'Interface'}],open:'Interfaces',tab:'Cable Test'}")
ENTRIES = [
    b"{name:'W16C-A-PLAIN',type:'contextmenu',autostart:1,link:[],open:'Interfaces',tab:'AIROHA-POND'}",
    b"{name:'W16C-B-GATE',type:'contextmenu',autostart:1,link:[],on:'pon',open:'Interfaces',tab:'AIROHA-POND'}",
    b"{name:'W16C-C-LINK',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],on:'pon',open:'Interfaces',tab:'AIROHA-POND'}",
    b"{name:'W16C-D-CABLE',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],on:'pon',open:'Interfaces',tab:'Cable Test'}",
    b"{name:'W16C-E-GROUP',type:'contextmenu',autostart:1,group:'Tools',link:[],on:'pon',open:'Interfaces',tab:'AIROHA-POND'}",
    b"{name:'W16C-F-NOON',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Interfaces',tab:'AIROHA-POND'}",
    b"{name:'W16C-G-DINT',type:'contextmenu',autostart:1,link:[],open:'Interfaces',tab:'Detect Internet'}",
    b"{name:'W16C-H-DSTATE',type:'contextmenu',autostart:1,link:[],open:'Interfaces',tab:'Detect Internet State'}",
]

s = open(V17, "rb").read()
assert s.count(CABLE_TEST) == 1
pos = s.find(CABLE_TEST) + len(CABLE_TEST)
ins = b"".join(b"," + e for e in ENTRIES)
out = s[:pos] + ins + s[pos:]
sha = hashlib.sha256(out).hexdigest()
unique = "roteros-%s.jg" % sha[:16]
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, unique), "wb").write(out)
gz = unique + ".gz"
with open(os.path.join(OUT, gz), "wb") as fh:
    with gzip.GzipFile(filename="", mode="wb", fileobj=fh, compresslevel=9, mtime=0) as g:
        g.write(out)
info = ('{ crc: 2208956530, size: %d, name: "roteros.jg", '
        'unique: "%s", version: "7.26beta7" },\n' % (len(out), unique))
open(os.path.join(OUT, "roteros.info"), "w", newline="\n").write(info)
meta = {"unique": unique, "size": len(out), "sha256": sha,
        "gz": gz, "gz_sha256": hashlib.sha256(open(os.path.join(OUT, gz), "rb").read()).hexdigest(),
        "entries": [e.decode() for e in ENTRIES]}
json.dump(meta, open(os.path.join(OUT, "probe_meta.json"), "w"), indent=1)
print(json.dumps(meta, indent=1))
