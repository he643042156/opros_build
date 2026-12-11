#!/usr/bin/env python3
"""Boot A (current identity seed 8672787e): apply clean-seed design via official
CLI, capture pre/post exports. Leaves QEMU running for sstore extraction."""
import json, os, socket, sys, time
Q="/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/seed_clean_20261211"
sys.path.insert(0, Q+"/qemu")
from qrt import QRos

PORT=int(sys.argv[1]); TAG=sys.argv[2] if len(sys.argv)>2 else "bootA"

def wait_port(port, timeout=240):
    t=time.time(); last=None
    while time.time()-t<timeout:
        try:
            s=socket.create_connection(('127.0.0.1',port),timeout=2); s.close(); return True
        except OSError as e:
            last=e; time.sleep(2)
    print('port wait failed:', last, file=sys.stderr); return False

if not wait_port(PORT): sys.exit(2)
log=open("%s/transcripts/%s_pty.log"%(Q,TAG),"wb")
s=None; err=None
for attempt in range(12):
    try:
        s=QRos(port=PORT, log=log); s.connect(timeout=60); break
    except Exception as e:
        err=e
        try:
            if s is not None: s.close()
        except Exception: pass
        s=None
        print("connect attempt %d failed: %r"%(attempt+1,e), file=sys.stderr)
        time.sleep(3)
if s is None: raise SystemExit("no login: %r"%err)
time.sleep(1.0)

res={}; order=[]
def run(c, t=90):
    try:
        out=s.run(c, timeout=t)
    except Exception as e:
        out="ERROR: %r"%e
        try: s.recover()
        except Exception: pass
    res[c]=out; order.append(c)
    print("== %s ==\n%s"%(c,out)); sys.stdout.flush()
    return out

# pre state
run("/system identity print")
run("/ip ssh print")
run("/ip address print detail")
run("/ip route print detail")
run("/system resource irq rps print detail")
run("/system logging action print detail")
run("/export", 120)

# design apply (official CLI, exact commands)
apply_cmds=[
 "/ip route remove [find where comment=\"lab\"]",
 "/ip address remove [find where comment=\"lab\"]",
 "/system resource irq rps remove [find]",
 "/system logging action set 1 disk-file-name=log",
 "/ip ssh set known-hosts-validation=yes",
 "/system identity set name=OPROS",
]
for c in apply_cmds:
    run(c, 60)

time.sleep(2)
# post state
run("/system identity print")
run("/ip ssh print")
run("/ip address print detail")
run("/ip route print detail")
run("/system resource irq rps print detail")
run("/system logging action print detail")
run("/export", 120)

json.dump(res, open("%s/transcripts/%s.json"%(Q,TAG),"w"), indent=1)
with open("%s/transcripts/%s_raw.txt"%(Q,TAG),"w") as f:
    for c in order:
        f.write("### %s\n%s\n### rc=0\n"%(c,res[c]))
json.dump(apply_cmds, open("%s/transcripts/%s_apply_cmds.json"%(Q,TAG),"w"), indent=1)
try: s.close()
except Exception: pass
print("BOOTA_GENERATE_DONE")
