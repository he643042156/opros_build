#!/usr/bin/env python3
"""Boot B repeat: capture final export plus post-boot store state / kernel-side
management address via dbgsh, into evidence files."""
import json, os, socket, subprocess, sys, time
Q="/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/seed_clean_20261211"
sys.path.insert(0, Q+"/qemu")
from qrt import QRos
SSH=int(sys.argv[1]); DBG=int(sys.argv[2]); TAG=sys.argv[3] if len(sys.argv)>3 else "bootB2"
DBGTOOL="/home/free/xg-040g-md/bin/xg_dbgsh.py"

def wait_port(port, timeout=240):
    t=time.time()
    while time.time()-t<timeout:
        try:
            s=socket.create_connection(('127.0.0.1',port),timeout=2); s.close(); return True
        except OSError: time.sleep(2)
    return False

if not wait_port(SSH): raise SystemExit("ssh port never opened")
log=open("%s/transcripts/%s_pty.log"%(Q,TAG),"wb")
s=None; err=None
for attempt in range(18):
    try:
        s=QRos(port=SSH, log=log); s.connect(timeout=60); break
    except Exception as e:
        err=e
        try:
            if s is not None: s.close()
        except Exception: pass
        s=None
        time.sleep(3)
if s is None: raise SystemExit("no login: %r"%err)
time.sleep(1.0)
res={}
for c,t in [("/system identity print",60),("/export",120)]:
    try: out=s.run(c, timeout=t)
    except Exception as e:
        out="ERROR: %r"%e
        try: s.recover()
        except Exception: pass
    res[c]=out
json.dump(res, open("%s/transcripts/%s.json"%(Q,TAG),"w"), indent=1)
print("IDENTITY:\n"+res["/system identity print"])
print("EXPORT:\n"+res["/export"])
try: s.close()
except Exception: pass

def dbg(cmd, outfile, timeout=25):
    p=subprocess.run(["python3", DBGTOOL, "--board", "127.0.0.1", "--port", str(DBG), "--timeout", str(timeout), cmd],
                     capture_output=True, text=True, timeout=timeout+20)
    open("%s/evidence/%s"%(Q,outfile),"w").write(p.stdout)
    print("saved", outfile, "rc=", p.returncode)
    return p.stdout

dbg("ls -la /flashseed/store; echo ---SHA---; sha256sum /flashseed/store/*; echo ---CMD---; cat /proc/cmdline; echo ---ADDR---; ip -4 addr show; echo ---ROUTE---; ip route; echo ---END---",
    TAG+"_store_cmdline_addr.txt", 30)
print("BOOTB2_CAPTURE_DONE")
