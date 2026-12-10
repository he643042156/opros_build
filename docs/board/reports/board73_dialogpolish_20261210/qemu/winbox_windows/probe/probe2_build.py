#!/usr/bin/env python3
"""W16-C probe2: action-target discrimination (official item pages vs action/map)."""
import gzip, hashlib, json, os

S = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign"
V17 = os.path.join(S, "dialog_polish_20261210_work/build/roteros-dd34e6b71e47f9c4.jg")
OUT = "/tmp/w16c/probe2"
CABLE_TEST = (b"{name:'Cable Test',type:'contextmenu',autostart:1,"
              b"link:[{dst:'Interface'}],open:'Interfaces',tab:'Cable Test'}")
ENTRIES = [
    b"{name:'W16C-I-DINT',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Interfaces',tab:'Detect Internet'}",
    b"{name:'W16C-J-PKG',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Packages',tab:'Check For Updates'}",
    b"{name:'W16C-K-APOND2',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'AIROHA-POND',tab:'AIROHA-POND'}",
    b"{name:'W16C-L-DSTATE',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Interfaces',tab:'Detect Internet State'}",
    b"{name:'W16C-M-FDB',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Interfaces',tab:'FDB'}",
    b"{name:'W16C-N-CABLE',type:'contextmenu',autostart:1,link:[{dst:'Interface'}],open:'Interfaces',tab:'Cable Test'}",
]
s = open(V17, "rb").read()
assert s.count(CABLE_TEST) == 1
pos = s.find(CABLE_TEST) + len(CABLE_TEST)
out = s[:pos] + b"".join(b"," + e for e in ENTRIES) + s[pos:]
sha = hashlib.sha256(out).hexdigest()
unique = "roteros-%s.jg" % sha[:16]
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, unique), "wb").write(out)
gz = unique + ".gz"
with open(os.path.join(OUT, gz), "wb") as fh:
    with gzip.GzipFile(filename="", mode="wb", fileobj=fh, compresslevel=9, mtime=0) as g:
        g.write(out)
open(os.path.join(OUT, "roteros.info"), "w", newline="\n").write(
    '{ crc: 2208956530, size: %d, name: "roteros.jg", unique: "%s", version: "7.26beta7" },\n' % (len(out), unique))
json.dump({"unique": unique, "size": len(out), "sha256": sha, "gz": gz,
           "gz_sha256": hashlib.sha256(open(os.path.join(OUT, gz), "rb").read()).hexdigest()},
          open(os.path.join(OUT, "probe_meta.json"), "w"), indent=1)
print(json.dumps({"unique": unique, "size": len(out), "sha256": sha, "gz": gz}, indent=1))
