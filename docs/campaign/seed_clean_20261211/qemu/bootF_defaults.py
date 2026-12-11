#!/usr/bin/env python3
"""Boot F (fresh store): capture official built-in default values visible to CLI."""
import json, os, socket, sys, time
Q="/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/seed_clean_20261211"
sys.path.insert(0, Q+"/qemu")
from qrt import QRos

PORT=int(sys.argv[1]); TAG=sys.argv[2] if len(sys.argv)>2 else "bootF"

def wait_port(port, timeout=240):
    t=time.time(); last=None
    while time.time()-t<timeout:
        try:
            s=socket.create_connection(('127.0.0.1',port),timeout=2); s.close(); return True
        except OSError as e:
            last=e; time.sleep(2)
    print('port wait failed:', last, file=sys.stderr); return False

if not wait_port(PORT):
    sys.exit(2)
log=open("%s/transcripts/%s_pty.log"%(Q,TAG),"wb")
s=None; err=None
for attempt in range(12):
    try:
        s=QRos(port=PORT, log=log)
        s.connect(timeout=60)
        break
    except Exception as e:
        err=e
        try:
            if s is not None: s.close()
        except Exception: pass
        s=None
        print("connect attempt %d failed: %r"%(attempt+1, e), file=sys.stderr)
        time.sleep(3)
if s is None:
    raise SystemExit("no login: %r"%err)
time.sleep(1.0)
cmds=[
 "/system identity print",
 "/ip ssh print",
 "/system logging action print detail",
 "/system logging print detail",
 "/ip address print detail",
 "/ip dhcp-client print detail",
 "/ip route print detail",
 "/system resource print",
 "/system routerboard print",
 "/export",
]
res={}
for c in cmds:
    try:
        res[c]=s.run(c, timeout=90)
    except Exception as e:
        res[c]="ERROR: %r"%e
        try: s.recover()
        except Exception: pass
    print("== %s ==\n%s"%(c,res[c]))
    sys.stdout.flush()
json.dump(res, open("%s/transcripts/%s.json"%(Q,TAG),"w"), indent=1)
with open("%s/transcripts/%s_raw.txt"%(Q,TAG),"w") as f:
    for c in cmds:
        f.write("### %s\n%s\n### rc=0\n"%(c,res[c]))
try: s.close()
except Exception: pass
print("BOOTF_DONE")
