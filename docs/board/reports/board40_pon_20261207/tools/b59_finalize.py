#!/usr/bin/env python3
"""Boot #59 finalize: end-state re-verify, serial archive, SHA256SUMS."""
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
B = S + '/board59_pon_20261207'
BE = '/home/free/real/wp11'
BOARD = '192.168.50.136'
os.makedirs(B + '/50_final', exist_ok=True)
os.makedirs(B + '/serial', exist_ok=True)

res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'checks': {}}


def C(name, ok, detail='', evidence=''):
    res['checks'][name] = {'ok': bool(ok) if ok is not None else None,
                           'detail': str(detail)[:2000],
                           'evidence': str(evidence)[:500]}
    print('%-36s %s | %s' % (name,
                             'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
                             str(detail)[:180]), flush=True)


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


up = dbg('busybox uptime')
ver = dbg('busybox cat /proc/version')
mods = dbg('busybox cat /proc/modules')
names = [l.split()[0] for l in mods.split('\n')
         if l.split() and l.split()[0] != '~']
cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
xp = dbg('busybox ls /sys/class/net/eth5/xpon >/dev/null 2>&1; echo XPON_RC=$?; '
         'busybox ls /sys/class/net | busybox grep -E "^(omci|oam)"')
pond = dbg('busybox ps | busybox grep -v grep | busybox grep -c airoha-pond')
sel = dbg('busybox tail -5 /ros/ram/pon-selftest.log 2>&1')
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

C('final_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:160])
C('final_modules_26', len(names) == 26, 'count=%d' % len(names))
C('final_xpon_bound', 'XPON_RC=0' in xp and 'omci0' in xp.split()
  and 'oam0' in xp.split(), xp.replace('\n', ' | ')[:220])
C('final_pond_alive', pond.strip().split('\n')[-1].strip() != '0',
  'pond_count=%s' % pond)
C('final_selftest_done', 'done' in sel,
  sel.replace('\n', ' | ')[:300])
C('final_ping', ping.returncode == 0, ping.stdout.strip().splitlines()[-2:])
C('final_ssh_banner', bn.startswith('SSH-2.0-ROSSSH'), bn)
C('final_dmesg_crash_zero', cr.strip().split('\n')[-1].strip() == '0', cr)
C('final_write_sect', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only '
  'and no saveenv hold.', '')

res['uptime'] = up
res['modules'] = names
res['eth5_xpon'] = xp
res['selftest_tail'] = sel
json.dump(res, open(B + '/50_final/final_state.json', 'w'), indent=1)

# ---- archive serial / driver logs ----
arch = []
src = BE + '/b59-boot59.log'
if os.path.exists(src):
    dst = B + '/serial/b59-boot59.log'
    shutil.copyfile(src, dst)
    arch.append((dst, sha(dst), os.path.getsize(dst)))
for nm, dstrel in [('b59-boot59_driver.log', 'logs/b59_boot_driver.log'),
                   ('b59-boot59.log.marker', 'serial/b59-boot59.log.marker'),
                   ('b59_relay_ident.txt', '00_preflight/relay_ident_raw.txt')]:
    s = BE + '/' + nm
    if os.path.exists(s):
        d = B + '/' + dstrel
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
        arch.append((d, sha(d), os.path.getsize(d)))
for p, h, n in arch:
    print('ARCHIVED %s %s %d' % (p, h, n))

# ---- SHA256SUMS ----
rows = []
for root, dirs, files in os.walk(B):
    for fn in sorted(files):
        p = os.path.join(root, fn)
        if fn == 'SHA256SUMS':
            continue
        rel = os.path.relpath(p, B)
        rows.append('%s  %s' % (sha(p), rel))
rows.sort(key=lambda x: x.split('  ', 1)[1])
open(B + '/SHA256SUMS', 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
print('SHA256SUMS files=%d sha=%s' % (len(rows), sha(B + '/SHA256SUMS')))
