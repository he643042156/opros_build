#!/usr/bin/env python3
import os,re,sys,time
sys.path.insert(0,'/home/free/xg-ros/qemu-xg/m3b/scripts')
import chr_console as CC
log=sys.argv[1]; fifo=sys.argv[2]; pw=sys.argv[3]; cmds=sys.argv[4:]
c=CC.Console(log,fifo)
def compact(t): return re.sub(r'[\r\n]+','',t)
# manual first-login: empty password, then set new password pw
c.send('\r')
deadline=time.time()+40; state='poke'; steps=[]
while time.time()<deadline:
    c.pump(0.5)
    s=compact(c.clean(c.raw[-1200:])).rstrip()
    steps.append(s[-100:])
    if re.search(r'\[[^\]]+\]\s*>\s*$', s):
        print('LOGIN_OK'); break
    if s.endswith('Login:'):
        c.send('admin\r'); state='user'; continue
    if s.endswith('Password:'):
        c.send('\r'); state='pass'; continue
    if s.endswith('new password>'):
        c.send(pw+'\r'); state='new1'; continue
    if s.endswith('repeat new password>'):
        c.send(pw+'\r'); state='new2'; continue
    if 'incorrect' in s.lower() or 'failed' in s.lower():
        print('LOGIN_FAIL', s[-200:]); sys.exit(2)
    c.send('\r')
else:
    print('LOGIN_TIMEOUT', steps[-3:]); sys.exit(3)
for cmd in cmds:
    r=CC.run_cmd(c, cmd, 20)
    print('### '+cmd)
    print((r.get('text') or '').strip()[-1500:])
    print()
print('### RAW_TAIL')
print(c.tail(3000))
