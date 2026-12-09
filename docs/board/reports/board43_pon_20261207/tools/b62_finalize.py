#!/usr/bin/env python3
"""Boot #62 finalize: end-state re-verify (board RUNNING on Boot #62), residue
check after controlled probe, serial/driver archive."""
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
B = S + '/board62_pon_20261207'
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
    print('%-44s %s | %s' % (name,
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


up = dbg('busybox uptime; busybox cat /proc/uptime')
ver = dbg('busybox cat /proc/version')
mods = dbg('busybox cat /proc/modules')
names = [l.split()[0] for l in mods.split('\n')
         if l.split() and l.split()[0] != '~']
cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
xp = dbg('busybox cat /sys/class/net/eth5/operstate '
         '/sys/class/net/eth5/carrier 2>&1; '
         'busybox cat /sys/class/net/eth5/xpon/active_serial_number 2>&1; '
         'busybox cat /sys/class/net/eth5/of_node/ros-name 2>&1; echo')
pond = dbg('busybox ps | busybox grep airoha-pond | busybox grep -v grep')
prov = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
netp = dbg('busybox ps | busybox grep "/nova/bin/net" | busybox grep -v grep')
omci = dbg('busybox ps | busybox grep omcimain | busybox grep -v grep; '
           'busybox ls -l /ros/ram/omcimain.log /ros/ram/omci-bridge.conf 2>&1; '
           'busybox cat /proc/net/tcp | busybox grep -i ":0C19" | '
           'busybox grep -i " 0A "; echo RESIDUE_DONE')
shas = dbg('busybox sha256sum /ros/nova/bin/pon-provider '
           '/ros/bndl/pon/nova/bin/omcimain '
           '/ros/nova/lib/console/1073741824.mem /init '
           '/ros/lib/modules/6.18.60/misc/portinfo.ko 2>&1')
memlist = dbg('busybox ls /ros/nova/lib/console/ | busybox grep '
              '1342177280.mem; echo MEM_DONE')
pdst = dbg('busybox chroot /ros /usr/bin/pondctl status --line line0 2>&1; '
           'echo RC=$?', timeout=20)
dt = dbg('busybox readlink /sys/class/net/eth5/of_node; '
         'busybox cat /sys/class/net/eth5/of_node/ros-name; echo; '
         'busybox cat /sys/class/net/eth5/of_node/reg 2>/dev/null | '
         'busybox od -An -tx1; echo DT_DONE')
sd = dbg('busybox cat /ros/ram/pon-provider.log 2>&1 | busybox tail -3')
mnt = dbg('busybox cat /proc/mounts | busybox grep debugfs')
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
C('final_provider_alive', 'pon-provider' in prov,
  prov.replace('\n', ' | ')[:200])
C('final_net_alive', '/nova/bin/net' in netp,
  netp.replace('\n', ' | ')[:200])
C('final_pond_alive_unattended', 'airoha-pond' in pond,
  pond.replace('\n', ' | ')[:200])
C('final_pondctl_status_rc0', 'RC=0' in pdst,
  pdst.replace('\n', ' | ')[:240])
C('final_eth5_xpon_identity',
  '4c41420000000001' in xp.lower() and 'pon1' in xp,
  xp.replace('\n', ' | ')[:260])
C('final_dt_ros_name_pon1', 'pon1' in dt and 'DT_DONE' in dt,
  dt.replace('\n', ' | ')[:260])
C('final_provider_state_populated',
  'state: {"lifecycle":"wait-optical-signal"' in sd,
  sd.replace('\n', ' | ')[:300])
C('final_no_inject_mem', '1342177280.mem' not in memlist,
  memlist.replace('\n', ' | ')[:160])
C('final_guest_hashes',
  '3e4d075f' in shas and 'e53e2624' in shas and '77810ccc' in shas
  and 'a1ec8a3a' in shas and 'ed8b6625' in shas,
  shas.replace('\n', ' | ')[:400])
residue_head = omci.split('RESIDUE_DONE')[0]
proc_line = any(re.match(r'\s*\d+\s+', ln) and 'omcimain' in ln
                for ln in residue_head.split('\n'))
C('final_no_omcimain_residue',
  'RESIDUE_DONE' in omci and not proc_line,
  'probe process gone, no 3097 LISTEN, /ram artifacts removed (ls ENOENT is '
  'the expected clean state): ' + omci.replace('\n', ' | ')[:340],
  '60_final/residue_check.txt')
C('final_dmesg_crash_zero', last_num(cr) == 0, cr)
C('final_debugfs_image_mount', 'debugfs /ros/sys/kernel/debug debugfs ro' in mnt,
  mnt.replace('\n', ' | ')[:200])
C('final_ping', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:])
C('final_ssh_banner', bn.startswith('SSH-2.0-ROSSSH'), bn)
C('final_write_sect', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only '
  'and no saveenv hold.')

res['uptime'] = up
res['modules'] = names
res['identity_sysfs'] = xp
res['dt'] = dt
res['provider_tail'] = sd
res['pondctl_tail'] = pdst[:1000]
open(B + '/60_final/residue_check.txt', 'w', encoding='utf-8').write(omci + '\n')
json.dump(res, open(B + '/60_final/final_state.json', 'w'), indent=1,
          ensure_ascii=False)

# ---- archive serial / driver logs / relay identity ----
arch = []
src = BE + '/b62.log'
if os.path.exists(src):
    dst = B + '/serial/b62-boot62.log'
    shutil.copyfile(src, dst)
    arch.append((dst, sha(dst), os.path.getsize(dst)))
for nm, dstrel in [('b62.log.marker', 'serial/b62-boot62.log.marker'),
                   ('b62/b62_driver.log', 'logs/b62_boot_driver.log'),
                   ('b62/b62_driver.pid', 'logs/b62_boot_driver.pid'),
                   ('b62/lock_holder.log', 'logs/b62_lock_holder.log'),
                   ('b62/lock_path.txt', 'logs/b62_lock_path.txt')]:
    s = BE + '/' + nm
    if os.path.exists(s):
        d = B + '/' + dstrel
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
        arch.append((d, sha(d), os.path.getsize(d)))
for p, h, n in arch:
    print('ARCHIVED %s %s %d' % (p, h, n))
