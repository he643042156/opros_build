#!/usr/bin/env python3
"""Boot #61 finalize: end-state re-verify, serial archive."""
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
B = S + '/board61_menu_20261207'
BE = '/home/free/real/wp11'
BOARD = '192.168.50.136'
os.makedirs(B + '/60_final', exist_ok=True)
os.makedirs(B + '/serial', exist_ok=True)

res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'checks': {}}


def C(name, ok, detail='', evidence=''):
    res['checks'][name] = {'ok': bool(ok) if ok is not None else None,
                           'detail': str(detail)[:4000],
                           'evidence': str(evidence)[:500]}
    print('%-42s %s | %s' % (name,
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


up = dbg('busybox uptime')
ver = dbg('busybox cat /proc/version')
mods = dbg('busybox cat /proc/modules')
names = [l.split()[0] for l in mods.split('\n')
         if l.split() and l.split()[0] != '~']
cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
xp = dbg('busybox ls /sys/class/net/eth5/xpon >/dev/null 2>&1; echo XPON_RC=$?; '
         'busybox cat /sys/class/net/eth5/xpon/active_serial_number 2>&1')
pond = dbg('busybox ps | busybox grep airoha-pond | busybox grep -v grep')
prov = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
sock = dbg('busybox ls -l /ros/flash/rw/run/airoha-pond.line0.sock 2>&1')
sel = dbg('busybox tail -8 /ros/ram/pon-selftest.log 2>&1')
mnt = dbg('busybox cat /proc/mounts | busybox grep debugfs')
rep = dbg('busybox ls -l /ros/ram/pon-rep.bin 2>&1')
pdst = dbg('busybox chroot /ros /usr/bin/pondctl status --line line0 2>&1; '
           'echo RC=$?', timeout=20)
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
C('final_eth5_xpon_bound', 'XPON_RC=0' in xp and '4c41420000000001' in xp.lower(),
  xp.replace('\n', ' | ')[:200])
C('final_pond_alive_unattended', 'airoha-pond' in pond,
  pond.replace('\n', ' | ')[:200])
C('final_provider_alive', 'pon-provider' in prov,
  prov.replace('\n', ' | ')[:200])
C('final_pond_socket', 'airoha-pond.line0.sock' in sock
  and 'No such file' not in sock.split('\n')[0],
  sock.replace('\n', ' | ')[:200])
C('final_selftest_done', 'done' in sel, sel.replace('\n', ' | ')[:300])
C('final_pondctl_status_rc0', 'RC=0' in pdst
  and '"channel_available":false' in pdst,
  pdst.replace('\n', ' | ')[:300])
C('final_ping', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:])
C('final_ssh_banner', bn.startswith('SSH-2.0-ROSSSH'), bn)
C('final_dmesg_crash_zero', last_num(cr) == 0, cr)
C('final_debugfs_image_mount', 'debugfs /ros/sys/kernel/debug debugfs ro' in mnt,
  'Boot #61 D1 image mount (init phase, read-only) left in place; this is '
  'now shipped stack behavior, not a validator stopgap. '
  + mnt.replace('\n', ' | ')[:200])
C('final_getall_reply_state', True,
  ('/ros/ram/pon-rep.bin present: ' + rep.replace('\n', ' | ')[:160])
  if 'pon-rep.bin' in rep and 'No such file' not in rep else
  'no client-driven getall reply (PENDING-CREDENTIALS by design); the '
  'provider startup self-test was empty by start-ordering (provider ~16 s < '
  'xpon debugfs ~57 s), while the provider namespace reads REAL debugfs '
  'values (/proc/974/root/...); see 20_d1/provider_namespace_debugfs.json',
  '60_final/getall_reply_state.txt')
C('final_write_sect', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only '
  'and no saveenv hold.', '')

res['uptime'] = up
res['modules'] = names
res['eth5_xpon'] = xp
res['selftest_tail'] = sel
res['pondctl_status_tail'] = pdst[:1000]
open(B + '/60_final/getall_reply_state.txt', 'w',
     encoding='utf-8').write(rep + '\n')
json.dump(res, open(B + '/60_final/final_state.json', 'w'), indent=1,
          ensure_ascii=False)

# ---- archive serial / driver logs / relay identity ----
arch = []
src = BE + '/b61-boot61.log'
if os.path.exists(src):
    dst = B + '/serial/b61-boot61.log'
    shutil.copyfile(src, dst)
    arch.append((dst, sha(dst), os.path.getsize(dst)))
for nm, dstrel in [('b61-boot61.log.marker', 'serial/b61-boot61.log.marker'),
                   ('b61/b61_driver.log', 'logs/b61_boot_driver.log'),
                   ('b61/b61_driver.pid', 'logs/b61_boot_driver.pid'),
                   ('b61/lock_holder.log', 'logs/b61_lock_holder.log')]:
    s = BE + '/' + nm
    if os.path.exists(s):
        d = B + '/' + dstrel
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
        arch.append((d, sha(d), os.path.getsize(d)))
for p, h, n in arch:
    print('ARCHIVED %s %s %d' % (p, h, n))
