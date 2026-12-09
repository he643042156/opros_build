#!/usr/bin/env python3
# Read-only board CLI probe for Wave 6-A baseline. Host/port/user fixed; password
# supplied via ROS_PASSWORD env or the QEMU-observed default candidates (1, empty).
import os, pty, re, select, sys, time
host=os.environ.get('BHOST','192.168.50.136'); port=os.environ.get('BPORT','22')
user=os.environ.get('BUSER','admin')
pw=os.environ.get('ROS_PASSWORD','1')
outp=sys.argv[1]; rawp=sys.argv[2]
cmds=sys.argv[3:]
ANSI=re.compile(rb'\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>]')
def rd(fd,buf,t=1.0):
    end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([fd],[],[],0.15)
        if not r: continue
        try: d=os.read(fd,65536)
        except OSError: return False
        if not d: return False
        buf.extend(d)
    return True
def one(password):
    buf=bytearray()
    argv=['sshpass','-p',password,'ssh','-tt','-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null','-o','ConnectTimeout=10','-o','PreferredAuthentications=password','-o','PubkeyAuthentication=no','-p',port,'%s@%s'%(user,host)]
    pid,fd=pty.fork()
    if pid==0: os.execvp(argv[0],argv)
    rd(fd,buf,2.5)
    for _ in range(40):
        if b'[admin@' in bytes(buf) or b'[%s@'%user.encode() in bytes(buf): break
        if b'Permission denied' in bytes(buf) or b'denied' in bytes(buf).lower(): break
        rd(fd,buf,0.5)
    if b'@' not in bytes(buf) or b'Permission denied' in bytes(buf):
        try: os.close(fd)
        except OSError: pass
        try: os.kill(pid,15)
        except OSError: pass
        return None, bytes(buf)
    os.write(fd,b'\r'); rd(fd,buf,0.5)
    def sendln(s,t=1.2):
        os.write(fd,s.encode()+b'\r'); rd(fd,buf,t)
    for i,c in enumerate(cmds):
        sendln(':put "__B%d__"'%i)
        for _ in range(20):
            if ('__B%d__'%i).encode() in bytes(buf): break
            rd(fd,buf,0.3)
        if c.startswith('TAB:'):
            os.write(fd,c[4:].encode()+b'\t'); rd(fd,buf,2.0); os.write(fd,b'\x03'); rd(fd,buf,0.8)
        else:
            sendln(c,2.0)
        sendln(':put "__E%d__"'%i)
        for _ in range(30):
            if ('__E%d__'%i).encode() in bytes(buf): break
            rd(fd,buf,0.4)
    sendln(':put "__ZZ__"')
    for _ in range(20):
        if b'__ZZ__' in bytes(buf): break
        rd(fd,buf,0.4)
    raw=bytes(buf)
    try: os.write(fd,b'quit\r')
    except OSError: pass
    try: os.close(fd)
    except OSError: pass
    try: os.kill(pid,15)
    except OSError: pass
    return raw, None
raw=None; err=None
for cand in (pw, '', '1'):
    raw,err=one(cand)
    if raw is not None: break
if raw is None:
    open(rawp,'wb').write(err or b'')
    print('LOGIN_FAILED'); sys.exit(1)
text=ANSI.sub(b'',raw).decode(errors='replace').replace('\r','')
open(rawp,'w').write(text)
lines=text.split('\n'); res={}; cur=None; b=[]
for ln in lines:
    s=ln.strip()
    m=re.fullmatch(r'__B(\d+)__',s); m2=re.fullmatch(r'__E(\d+)__',s)
    if m: cur=int(m.group(1)); b=[]
    elif m2 and cur is not None and int(m2.group(1))==cur:
        keep=[x for x in b if x.strip() and '@' not in x and not re.fullmatch(r'\s*:put "__[BE]\d+__"\s*',x)]
        res[cur]='\n'.join(keep); cur=None; b=[]
    elif cur is not None: b.append(ln)
    if s=='__ZZ__': break
import json
out={c:res.get(i,'<NO-MARKER>') for i,c in enumerate(cmds)}
json.dump(out,open(outp,'w'),indent=1,ensure_ascii=False)
for c in cmds:
    print('  %-60s -> %s'%(c,(out[c].strip().split('\n')[0][:100] if out[c].strip() else '<empty>')))
