#!/usr/bin/env python3
"""Boot #59 preflight (host side): lock/identity/FIT gates + read-only board snapshot.
No relay/power action here; relay identity is captured by b59_relay_ident.pl first.
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board59_pon_20261207'
OUT = B + '/00_preflight'
BE = '/home/free/real/wp11'
BOARD = '192.168.50.136'
os.makedirs(OUT, exist_ok=True)

res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'checks': {}}


def save(name, text):
    p = os.path.join(OUT, name)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(name, ok, detail=''):
    res['checks'][name] = {'ok': bool(ok) if ok is not None else None,
                           'detail': str(detail)[:2000]}
    print('%-38s %s | %s' % (name,
                             'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
                             str(detail)[:180]), flush=True)


def dbg(cmd, timeout=30):
    s = socket.create_connection((BOARD, 2222), timeout=5)
    s.settimeout(0.5)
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
    txt = out.decode('utf-8', 'replace').replace('\r', '')
    keep = []
    for ln in txt.split('\n'):
        if re.match(r'^\s*(~ #\s*)?(echo )?D_(BEGIN|END)\s*$', ln):
            continue
        if "can't access tty" in ln:
            continue
        ln = re.sub(r'^\s*~ #\s?', '', ln)
        if ln.strip():
            keep.append(ln)
    return '\n'.join(keep).strip('\n')


def sha_in(t):
    m = re.search(r'([0-9a-f]{64})', t or '')
    return m.group(1) if m else ''


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


# ---------------- FIT / bootargs gates ----------------
FIT_SRC = (S + '/pon_campaign/phaseb_fix_20261207/fit/'
           'xg-md-phaseb-fix-k149-leds.itb')
FIT_TFTP = '/srv/tftp/xg-md/xg-md-phaseb-fix-k149-leds.itb'
FIT_SHA = '1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4'
FIT_SIZE = 121430319
src_sha = sha_file(FIT_SRC)
src_size = os.path.getsize(FIT_SRC)
C('fit_src_sha_size', src_sha == FIT_SHA and src_size == FIT_SIZE,
  'sha=%s size=%d' % (src_sha, src_size))
if not (os.path.exists(FIT_TFTP) and os.path.getsize(FIT_TFTP) == FIT_SIZE
        and sha_file(FIT_TFTP) == FIT_SHA):
    subprocess.run(['cp', '-f', FIT_SRC, FIT_TFTP], check=True)
tftp_sha = sha_file(FIT_TFTP)
C('fit_tftp_matches', tftp_sha == FIT_SHA, 'sha=%s size=%d' %
  (tftp_sha, os.path.getsize(FIT_TFTP)))
prev = {}
for name, sha in [
        ('xg-md-fwdfast-p0-boot54-k149-promo.itb',
         '122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4'),
        ('xg-md-fwdfast-p0-boot57-k149-shell-parity.itb',
         'db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32'),
        ('xg-md-phaseb-pon-k149-leds.itb',
         '7ded0e587a487f911c6b9a123c0ec2dabd09889ff7982807af7f10cd1ffcac37')]:
    p = '/srv/tftp/xg-md/' + name
    got = sha_file(p) if os.path.exists(p) else 'MISSING'
    prev[name] = got
C('prior_fits_kept', all(prev[k] != 'MISSING' for k in prev), prev)

BA_SRC = S + '/board58_pon_20261207/00_preflight/bootargs_b58.txt'
BA_DST = BE + '/b59_bootargs_pon.txt'
ba_raw = open(BA_SRC, 'rb').read()
ba_line = ba_raw.rstrip(b'\r\n')
ba_sha = hashlib.sha256(ba_raw).hexdigest()
ba_line_sha = hashlib.sha256(ba_line).hexdigest()
C('bootargs_file_sha', ba_sha ==
  'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
  and len(ba_raw) == 960,
  'sha=%s size=%d' % (ba_sha, len(ba_raw)))
C('bootargs_line_959B', len(ba_line) == 959 and ba_line_sha ==
  'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff',
  'line_len=%d line_sha=%s' % (len(ba_line), ba_line_sha))
open(BA_DST, 'wb').write(ba_raw)
C('bootargs_staged_container', sha_file(BA_DST) == ba_sha, BA_DST)

# ---------------- relay identity (captured before this script) ----------------
relay_p = BE + '/b59_relay_ident.txt'
relay = open(relay_p, encoding='utf-8', errors='replace').read() \
    if os.path.exists(relay_p) else 'MISSING'
save('relay_identity.txt', relay)
m = re.search(r'reply_len=(\d+) hex=([0-9a-f]+)', relay)
C('relay_ident_c1_13B', bool(m) and m.group(1) == '13'
  and m.group(2).startswith('c1') and len(m.group(2)) == 26,
  relay.replace('\n', ' | ')[:300])
mcb = re.search(r'console_bytes=(\d+)', relay)
C('console_capture_channel', bool(mcb), 'console_bytes=%s' %
  (mcb.group(1) if mcb else '?'))

# ---------------- board running state (read-only) ----------------
ping = subprocess.run(['ping', '-c', '2', '-W', '2', BOARD],
                      capture_output=True, text=True)
save('ping_mgmt_pre.txt', ping.stdout)
C('mgmt_ping_pre', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:])
bn = ''
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode('ascii', 'replace').strip()
    so.close()
except OSError as e:
    bn = 'ERR %r' % (e,)
save('ssh_banner_pre.txt', bn)
C('ssh_banner_rosssh_pre', bn.startswith('SSH-2.0-ROSSSH'), bn)

ver = dbg('busybox cat /proc/version')
save('proc_version_pre.txt', ver)
C('pre_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:180])
cmd = dbg('busybox cat /proc/cmdline')
save('proc_cmdline_pre.txt', cmd)
C('pre_cmdline_production_22mod',
  'ros.insmod=/packet_hook.ko' in cmd and '/imq.ko' in cmd
  and 'ros.insmodpon=' not in cmd, cmd[-220:])
mods = dbg('busybox cat /proc/modules')
save('proc_modules_pre.txt', mods)
modnames = [l.split()[0] for l in mods.split('\n') if l.split() and l.split()[0] != '~']
pon_live = [n for n in modnames
            if n in ('airoha_pon_frontend_core', 'airoha_en7572', 'airoha_xpon')]
C('pre_no_pon_modules', not pon_live, 'count=%d pon=%s' %
  (len(modnames), pon_live))
net = dbg('busybox ls /sys/class/net')
save('sys_class_net_pre.txt', net)
C('pre_eth5_present', 'eth5' in net.split(), net.replace('\n', ','))
eth5 = dbg('busybox cat /sys/class/net/eth5/address; '
           'busybox cat /sys/class/net/eth5/operstate')
save('eth5_pre.txt', eth5)
C('pre_eth5_f7_down', '02:dd:57:d4:b6:f7' in eth5.lower()
  and 'down' in eth5, eth5.replace('\n', ' | '))
ctl = dbg('busybox ls /sys/class/net | busybox grep -E "^(omci|oam)"; echo GREP_RC=$?')
save('pon_objects_pre.txt', ctl)
C('pre_no_omci_oam', 'GREP_RC=1' in ctl, ctl)
leds = dbg('busybox ls /sys/class/leds')
save('leds_pre.txt', leds)
dmg = dbg('busybox dmesg | busybox grep -cE "Oops|BUG:|kernel panic"')
save('dmesg_crash_pre.txt', dmg)
C('pre_dmesg_crash_zero', dmg.strip().split('\n')[-1].strip() == '0', dmg)
mem = dbg('busybox sha256sum /ros/nova/lib/console/1073741824.mem 2>&1')
save('dbg_mem_sha_pre.txt', mem)
init = dbg('busybox sha256sum /init 2>&1')
save('dbg_init_sha_pre.txt', init)
up = dbg('busybox uptime')
save('uptime_pre.txt', up)
res['pre_state'] = {'modules': modnames, 'mem_sha': sha_in(mem),
                    'init_sha': sha_in(init)}
C('pre_state_recorded', True, 'modules=%d mem=%s init=%s' %
  (len(modnames), sha_in(mem)[:8], sha_in(init)[:8]))

json.dump(res, open(os.path.join(OUT, 'preflight_result.json'), 'w'), indent=1)
print('RESULT', OUT + '/preflight_result.json')
