#!/usr/bin/env python3
'''Boot #58 preflight: read-only snapshot of running Boot #57 (no auth CLI).'''
import hashlib, json, os, re, socket, subprocess, time
S=('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
   'realdevice_merge/staging/wp12')
B=S+'/board58_pon_20261207'; OUT=B+'/00_preflight'
BOARD='192.168.50.136'
os.makedirs(OUT,exist_ok=True)
res={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'checks':{}}
def save(name,text):
    p=os.path.join(OUT,name)
    open(p,'w',encoding='utf-8',errors='replace').write(
        text if str(text).endswith('\n') else str(text)+'\n')
def C(name,ok,detail=''):
    res['checks'][name]={'ok':bool(ok),'detail':str(detail)[:2000]}
    print('%-40s %s | %s'%(name,'PASS' if ok else 'FAIL',str(detail)[:200]))
def dbg(cmd,timeout=30):
    s=socket.create_connection((BOARD,2222),timeout=5); s.settimeout(0.5)
    try: s.recv(4096)
    except OSError: pass
    s.sendall(('echo D_BEGIN\n'+cmd+'\necho D_END\n').encode())
    out=b''; end=time.time()+timeout
    while time.time()<end:
        try:
            d=s.recv(65536)
            if not d: break
            out+=d
            if b'D_END' in out: break
        except socket.timeout: continue
    s.close()
    txt=out.decode('utf-8','replace').replace('\r','')
    keep=[]
    for ln in txt.split('\n'):
        if re.match(r'^\s*(~ #\s*)?(echo )?D_(BEGIN|END)\s*$',ln): continue
        if "can't access tty" in ln: continue
        ln=re.sub(r'^\s*~ #\s?','',ln)
        if ln.strip(): keep.append(ln)
    return '\n'.join(keep).strip('\n')
def sha_in(t):
    m=re.search(r'([0-9a-f]{64})',t or ''); return m.group(1) if m else ''
# reachability
ping=subprocess.run(['ping','-c','2','-W','2',BOARD],capture_output=True,text=True)
save('ping_mgmt.txt',ping.stdout)
C('mgmt_ping',ping.returncode==0,ping.stdout.strip().splitlines()[-2:])
bn=''
try:
    so=socket.create_connection((BOARD,22),timeout=4); so.settimeout(3)
    bn=so.recv(128).decode('ascii','replace').strip(); so.close()
except OSError as e: bn='ERR %r'%(e,)
save('ssh_banner.txt',bn)
C('ssh_banner_rosssh',bn.startswith('SSH-2.0-ROSSSH'),bn)
ver=dbg('busybox cat /proc/version'); save('proc_version.txt',ver)
C('kernel_149','6.18.60' in ver and '#149' in ver,ver[:160])
cmd=dbg('busybox cat /proc/cmdline'); save('proc_cmdline.txt',cmd)
C('boot57_22module_cmdline','ros.insmod=/packet_hook.ko' in cmd and '/imq.ko' in cmd and 'ros.insmodpon=' not in cmd,cmd[-200:])
mods=dbg('busybox cat /proc/modules'); save('proc_modules.txt',mods)
modnames=[l.split()[0] for l in mods.split('\n') if l.split() and l.split()[0]!='~']
C('boot57_module_count_23',len(modnames)==23,'count=%d'%len(modnames))
dev=dbg('busybox cat /proc/net/dev'); save('proc_net_dev.txt',dev)
lnk=dbg('busybox ls /sys/class/net'); save('sys_class_net.txt',lnk)
C('eth5_present','eth5' in lnk.split(),lnk.replace('\n',','))
eth5=dbg('busybox ls /sys/class/net/eth5; echo ---; busybox cat /sys/class/net/eth5/address; busybox cat /sys/class/net/eth5/operstate')
save('eth5_pre.txt',eth5)
C('eth5_no_xpon_pre','xpon' not in eth5.split(),eth5.replace('\n',' | ')[:160])
ctl=dbg('busybox ls /sys/class/net 2>&1 | busybox grep -E "omci|oam" ; echo RC=0')
save('pon_ctrl_pre.txt',ctl)
C('no_pon_ctrl_pre','RC=1' in ctl,ctl)
led=dbg('busybox ls /sys/class/leds'); save('leds_pre.txt',led)
dmesg=dbg('busybox dmesg',timeout=45); save('dmesg_pre.txt',dmesg)
bad=[l for l in dmesg.split('\n') if re.search(r'Oops|BUG:|kernel panic',l)]
C('dmesg_pre_no_crash',not bad,bad[:2])
mem=dbg('busybox sha256sum /ros/nova/lib/console/1073741824.mem 2>&1'); save('dbg_mem_sha_pre.txt',mem)
C('mem_77810ccc',sha_in(mem).startswith('77810ccc'),sha_in(mem))
init=dbg('busybox sha256sum /init 2>&1'); save('dbg_init_sha_pre.txt',init)
C('init_f659b641',sha_in(init).startswith('f659b641'),sha_in(init))
up=dbg('busybox uptime'); save('uptime_pre.txt',up)
json.dump(res,open(os.path.join(OUT,'preflight_result.json'),'w'),indent=1)
print('RESULT',OUT+'/preflight_result.json')
