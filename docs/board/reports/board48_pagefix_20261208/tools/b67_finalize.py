#!/usr/bin/env python3
"""Boot #67 finalize: end-state re-verify (board RUNNING on Boot #67 W14-A
stack), serial/driver/marker archive, single-flight lock release/free-check."""
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board67_pagefix_20261208'
BE = '/home/free/real/wp11'
BOARD = '192.168.50.136'
LOCK = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock'
os.makedirs(B + '/60_final', exist_ok=True)
os.makedirs(B + '/serial', exist_ok=True)
os.makedirs(B + '/logs', exist_ok=True)

res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'checks': {}}


def C(name, ok, detail='', evidence=''):
    res['checks'][name] = {'ok': bool(ok) if ok is not None else None,
                           'detail': str(detail)[:4000],
                           'evidence': str(evidence)[:500]}
    print('%-46s %s | %s' % (name,
                             'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
                             str(detail)[:220]), flush=True)


def dbg(cmd, timeout=25):
    s = socket.create_connection((BOARD, 2222), timeout=5)
    s.settimeout(0.4)
    try:
        s.recv(4096)
    except OSError:
        pass
    s.sendall(('echo D_BEGIN\n' + cmd + '\necho D_END\n').encode())
    out = b''
    end = time.time() + timeout
    while time.time() < end:
        try:
            d = s.recv(65536)
            if not d:
                break
            out += d
            if b'D_END' in out:
                break
        except socket.timeout:
            continue
    s.close()
    t = out.decode('utf-8', 'replace').replace('\r', '')
    keep = []
    for ln in t.split('\n'):
        if re.match(r'^\s*(~ #\s*)?(echo )?D_(BEGIN|END)\s*$', ln):
            continue
        if "can't access tty" in ln:
            continue
        ln = re.sub(r'^\s*~ #\s?', '', ln)
        if ln.strip():
            keep.append(ln)
    return '\n'.join(keep).strip('\n')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def last_num(t):
    m = re.search(r'(\d+)\s*$', (t or '').strip())
    return int(m.group(1)) if m else -1


# ---- wait for boot driver DONE ----
drv = BE + '/b67/b67_driver.log'
done = False
t0 = time.time()
while time.time() - t0 < 1200:
    txt = open(drv, encoding='utf-8', errors='replace').read() \
        if os.path.exists(drv) else ''
    if 'DONE ' in txt:
        done = True
        break
    time.sleep(3)
C('driver_done', done,
  (open(drv, encoding='utf-8', errors='replace').read().strip()
   .replace('\n', ' | ')[:300]) if os.path.exists(drv) else 'MISSING')

up = dbg('busybox uptime; busybox cat /proc/uptime')
ver = dbg('busybox cat /proc/version')
mods = dbg('busybox cat /proc/modules')
names = [l.split()[0] for l in mods.split('\n')
         if l.split() and l.split()[0] != '~']
cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz '
          '/ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz '
          '/ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz '
          '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz')
shas = dbg('busybox sha256sum /ros/nova/bin/pon-provider '
           '/ros/bndl/pon/nova/bin/omcimain '
           '/ros/nova/lib/console/1073741824.mem '
           '/ros/nova/lib/console/1342177280.mem /init '
           '/ros/lib/modules/6.18.60/misc/portinfo.ko '
           '/ros/lib/modules/6.18.60/portinfo.ko '
           '/ros/nova/bin/net /ros/nova/bin/parser /ros/trace.so 2>&1')
prov = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
netp = dbg('busybox ps | busybox grep "/nova/bin/net" | busybox grep -v grep')
wwwp = dbg('busybox ps | busybox grep "/nova/bin/www" | busybox grep -v grep')
conf = dbg('busybox cat /ros/ram/pon.conf 2>&1 | busybox head -8')
line = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/line 2>&1')
pin = dbg('busybox dmesg | busybox grep -c "sfp-rate masked"')
pinparam = dbg('busybox cat /sys/module/portinfo_eth5/parameters/flags')
ping = subprocess.run(['ping', '-c', '3', '-W', '2', BOARD],
                      capture_output=True, text=True)
bn = ''
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode('ascii', 'replace').strip()
    so.close()
except OSError as e:
    bn = 'ERR %r' % (e,)
http = subprocess.run(
    ['bash', '-c', 'curl -s -m 10 -o /tmp/b67_final_jg '
                   'http://%s/webfig/roteros.jg.gz && sha256sum /tmp/b67_final_jg'
                   % BOARD], capture_output=True, text=True).stdout

C('final_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:160])
C('final_modules_26', len(names) == 26, 'count=%d' % len(names))
C('final_provider_alive_fix11_864b45f4',
  'pon-provider' in prov and '864b45f4' in shas,
  prov.replace('\n', ' | ')[:160])
C('final_net_www_alive', '/nova/bin/net' in netp and '/nova/bin/www' in wwwp,
  (netp + ' | ' + wwwp).replace('\n', ' | ')[:240])
C('final_webfig_w14a_live',
  '91dd088c' in web and '25cf3cdc' in web and 'ed8a5edc' in web
  and '48475dab' in web and '95d80d1f' in web
  and 'roteros.jg.gz -> roteros-6d27f169443a12d0.jg.gz' in web
  and 'roteros-49b6827495d96165' not in web,
  web.replace('\n', ' | ')[:500])
C('final_http_served_jg_w14a',
  '25cf3cdc' in http, http.strip()[:160])
C('final_guest_hashes',
  '864b45f4' in shas and 'e53e2624' in shas and '77810ccc' in shas
  and 'fb97c4fb' in shas and 'a1ec8a3a' in shas and '3aa35baa' in shas
  and 'fc7ab1e5' in shas and '7d5843e0' in shas and 'fbd6e72b' in shas,
  shas.replace('\n', ' | ')[:500])
C('final_pon_conf_runtime',
  "option mode 'xgpon'" in conf and '4C41420000000001' in conf,
  conf.replace('\n', ' | ')[:300])
C('final_debugfs_mode_xgpon',
  'configured_mode: xgpon' in line and 'active_mode: xgpon' in line,
  line.replace('\n', ' | ')[:240])
C('final_portinfo_mask_lines', last_num(pin) >= 1 and pinparam.strip() in ('1', '0x1'),
  'sfp-rate masked lines=%s param flags=%s' % (pin, pinparam.strip()))
C('final_dmesg_crash_zero', last_num(cr) == 0, cr)
C('final_ping', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:])
C('final_ssh_banner', bn.startswith('SSH-2.0-ROSSSH'), bn)
C('final_write_sect', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only and '
  'no saveenv hold.')

res['uptime'] = up
res['modules'] = names
res['webfig'] = web
res['hashes'] = shas
res['pon_conf_head'] = conf
res['debugfs_line'] = line
res['http_served_jg'] = http
json.dump(res, open(B + '/60_final/final_state.json', 'w'), indent=1,
          ensure_ascii=False)

# ---- archive serial / marker / driver / lock logs ----
arch = []
src = BE + '/b67.log'
if os.path.exists(src):
    dst = B + '/serial/b67-boot67.log'
    shutil.copyfile(src, dst)
    arch.append((dst, sha(dst), os.path.getsize(dst)))
for nm, dstrel in [('b67.log.marker', 'serial/b67-boot67.log.marker'),
                   ('b67/b67_driver.log', 'logs/b67_boot_driver.log'),
                   ('b67/b67_driver.pid', 'logs/b67_boot_driver.pid'),
                   ('b67/lock_holder.log', 'logs/b67_lock_holder.log'),
                   ('b67/lock_path.txt', 'logs/b67_lock_path.txt'),
                   ('b67/lock_holder.pid', 'logs/b67_lock_holder.pid'),
                   ('b67/lock_hold.out', 'logs/b67_lock_hold.out'),
                   ('b67_bootargs_pon.txt', 'logs/b67_bootargs_pon.txt'),
                   ('b67_relay_ident.pl', 'logs/b67_relay_ident.pl')]:
    s = BE + '/' + nm
    if os.path.exists(s):
        d = B + '/' + dstrel
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
        arch.append((d, sha(d), os.path.getsize(d)))
for p, h, n in arch:
    print('ARCHIVED %s %s %d' % (p, h, n))
res['archived'] = [{'path': p, 'sha256': h, 'size': n} for p, h, n in arch]

# ---- release single-flight lock ----
pidp = BE + '/b67/lock_holder.pid'
holder = open(pidp).read().strip() if os.path.exists(pidp) else ''
rel = {'holder_pid': holder, 'killed': False, 'free_after': False}
if holder:
    try:
        os.kill(int(holder), 15)
        rel['killed'] = True
    except OSError as e:
        rel['kill_error'] = repr(e)
time.sleep(1.5)
lk = subprocess.run(
    ['bash', '-c', 'exec 9>>"$0"; flock -n 9 && echo LOCK_FREE || echo LOCK_BUSY',
     LOCK], capture_output=True, text=True)
rel['free_after'] = 'LOCK_FREE' in lk.stdout
rel['probe'] = lk.stdout.strip()
open(B + '/60_final/lock_release.txt', 'w', encoding='utf-8').write(
    json.dumps(rel, indent=1) + '\n')
C('lock_released_free', rel['free_after'], rel)
res['lock_release'] = rel
json.dump(res, open(B + '/60_final/final_state.json', 'w'), indent=1,
          ensure_ascii=False)
print('FINAL', B + '/60_final/final_state.json')
