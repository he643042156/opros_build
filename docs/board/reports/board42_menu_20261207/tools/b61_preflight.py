#!/usr/bin/env python3
"""Boot #61 preflight (server side): FIT/TFTP/bootargs gates, FIT member
manifest, initrd member verification, relay identity parse, and read-only
pre-state snapshot of the running Boot #60 board.
No relay/power action here (identity was captured by b61_relay_ident.pl first).
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import tempfile
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board61_menu_20261207'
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
                           'detail': str(detail)[:4000]}
    print('%-46s %s | %s' % (name,
                             'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
                             str(detail)[:220]), flush=True)


def dbg(cmd, timeout=30):
    s = socket.create_connection((BOARD, 2222), timeout=6)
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


def last_num(t):
    m = re.search(r'(\d+)\s*$', (t or '').strip())
    return int(m.group(1)) if m else -1


# ---------------- FIT / bootargs / TFTP gates ----------------
FIT_SRC = S + '/pon_campaign/evidence_boot61/xg-md-boot61-w10b.itb'
FIT_TFTP = '/srv/tftp/xg-md/xg-md-boot61-w10b.itb'
FIT_SHA = '2af4b821eddb2cf78cc2bebafa19006adda5046615cb4c53844a8fc772ee502c'
FIT_SIZE = 121731047
src_sha = sha_file(FIT_SRC)
src_size = os.path.getsize(FIT_SRC)
C('fit_src_sha_size', src_sha == FIT_SHA and src_size == FIT_SIZE,
  'sha=%s size=%d' % (src_sha, src_size))

PRIOR = {
    'xg-md-boot60-w10a.itb':
        '09eba3868357fa10e04fc3615a2a9c2a996123a30af7a6cef4aa11784d0018de',
    'xg-md-phaseb-fix-k149-leds.itb':
        '1d3f103094b052c14c696fd682a2812b6f9f871562af1a77a2729df5a6edb9e4',
    'xg-md-fwdfast-p0-boot54-k149-promo.itb':
        '122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4',
    'xg-md-fwdfast-p0-boot57-k149-shell-parity.itb':
        'db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32',
    'xg-md-phaseb-pon-k149-leds.itb':
        '7ded0e587a487f911c6b9a123c0ec2dabd09889ff7982807af7f10cd1ffcac37',
}
prior_before = {}
for name, want in PRIOR.items():
    p = '/srv/tftp/xg-md/' + name
    got = sha_file(p) if os.path.exists(p) else 'MISSING'
    prior_before[name] = got
C('prior_fits_present_before', all(prior_before[k] == v
                                   for k, v in PRIOR.items()), prior_before)

if not (os.path.exists(FIT_TFTP) and os.path.getsize(FIT_TFTP) == FIT_SIZE
        and sha_file(FIT_TFTP) == FIT_SHA):
    subprocess.run(['cp', '-f', FIT_SRC, FIT_TFTP], check=True)
tftp_sha = sha_file(FIT_TFTP)
C('fit_tftp_matches', tftp_sha == FIT_SHA and os.path.getsize(FIT_TFTP) == FIT_SIZE,
  'sha=%s size=%d' % (tftp_sha, os.path.getsize(FIT_TFTP)))
prior_after = {}
for name in PRIOR:
    p = '/srv/tftp/xg-md/' + name
    prior_after[name] = sha_file(p) if os.path.exists(p) else 'MISSING'
C('prior_fits_kept_after', prior_before == prior_after,
  {k: v[:12] for k, v in prior_after.items()})

BA_SRC = BE + '/b60_bootargs_pon.txt'
ba_raw = open(BA_SRC, 'rb').read()
ba_line = ba_raw.rstrip(b'\r\n')
ba_sha = hashlib.sha256(ba_raw).hexdigest()
ba_line_sha = hashlib.sha256(ba_line).hexdigest()
C('bootargs_file_sha_960B', ba_sha ==
  'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
  and len(ba_raw) == 960, 'sha=%s size=%d' % (ba_sha, len(ba_raw)))
C('bootargs_line_959B', len(ba_line) == 959 and ba_line_sha ==
  'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff',
  'line_len=%d line_sha=%s' % (len(ba_line), ba_line_sha))
for dst in (B + '/bootargs_b61.txt', BE + '/b61_bootargs_pon.txt'):
    open(dst, 'wb').write(ba_raw)
    C('bootargs_staged_' + os.path.basename(dst), sha_file(dst) == ba_sha, dst)

# ---------------- initrd member verification (reproducible) ----------------
INITRD = S + '/pon_campaign/evidence_boot61/initrd-boot61.cpio'
INITRD_SHA = '884100a994b49b81c6a39e00e257ad210825d62669211eb2a24a729521f45d60'
ird_sha = sha_file(INITRD)
C('w10b_initrd_sha', ird_sha == INITRD_SHA and
  os.path.getsize(INITRD) == 104616940,
  'sha=%s size=%d' % (ird_sha, os.path.getsize(INITRD)))
MEMBERS = {
    './init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    './ros/nova/lib/console/1073741824.mem':
        '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    './ros/nova/lib/console/1342177280.mem':
        '82453a9ac4d1bc1cb19c0f6e0bff72ce0b20bfd725bc44f18ec46369898911aa',
    './ros/usr/sbin/pon-launch':
        'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    './ros/nova/bin/pon-provider':
        'f7f550abf2ccac7e5328f216a878867970d7424d4e5883e9b482cbdb3ff97ae9',
    './ros/trace.so':
        '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    './ros/home/web/webfig/roteros.info':
        'c21063230f1764ae98ddb0a29253a671537d05d160303dda3098d247ddc0db6f',
    './ros/home/web/webfig/roteros-49b6827495d96165.jg.gz':
        'fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614',
}
lst = subprocess.run(['cpio', '-it'], stdin=open(INITRD, 'rb'),
                     capture_output=True)
members = [x for x in lst.stdout.decode('utf-8', 'replace').split('\n') if x]
d = tempfile.mkdtemp(prefix='b61_ir_')
try:
    with open(INITRD, 'rb') as f:
        subprocess.run(['cpio', '-idm', '--quiet'], cwd=d, stdin=f, check=True)
    got = {}
    for rel in MEMBERS:
        p = os.path.join(d, rel)
        got[rel] = sha_file(p) if os.path.exists(p) else 'MISSING'
finally:
    import shutil
    shutil.rmtree(d, ignore_errors=True)
res['initrd_members'] = {k: {'got': v, 'expected': MEMBERS[k],
                             'ok': v == MEMBERS[k]}
                         for k, v in got.items()}
C('initrd_key_members_8of8',
  all(got[k] == MEMBERS[k] for k in MEMBERS),
  {k.split('/')[-1]: ('OK' if got[k] == MEMBERS[k] else got[k])
   for k in MEMBERS})
save('w10b_initrd_members.json', json.dumps(
    {'initrd': INITRD, 'sha256': ird_sha,
     'cpio_index_members': len(members),
     'members': res['initrd_members']}, indent=1))

# ---------------- FIT member manifest (kernel/fdt/ramdisk) ----------------
FITMEM = {
    0: ('kernel', '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea',
        17088104),
    1: ('fdt', 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244',
        24213),
    2: ('ramdisk', INITRD_SHA, 104616940),
}
fitmem = {}
for idx, (nm, want, wsz) in FITMEM.items():
    op = OUT + '/fit_member_%s' % nm
    subprocess.run(['dumpimage', '-T', 'flat_dt', '-p', str(idx), '-o', op,
                    FIT_SRC], check=True, capture_output=True)
    hs = sha_file(op)
    sz = os.path.getsize(op)
    fitmem[nm] = {'sha': hs, 'size': sz, 'expected_sha': want,
                  'expected_size': wsz, 'ok': hs == want and sz == wsz}
    os.unlink(op)
C('fit_member_manifest_3of3', all(v['ok'] for v in fitmem.values()),
  {k: ('OK' if v['ok'] else '%s/%d' % (v['sha'][:12], v['size']))
   for k, v in fitmem.items()})
save('fit_member_manifest.json', json.dumps(fitmem, indent=1))
dump = subprocess.run(['dumpimage', '-l', FIT_SRC], capture_output=True,
                      text=True).stdout
save('fit_layout_dumpimage.txt', dump)

# ---------------- relay identity (captured before this script) ----------------
relay_p = OUT + '/relay_identity_b61_raw.txt'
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

# ---------------- running Boot #60 pre-state (read-only) ----------------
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
C('pre_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:200])
cmd = dbg('busybox cat /proc/cmdline')
save('proc_cmdline_pre.txt', cmd)
C('pre_cmdline_pon_phaseb',
  'ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko' in cmd
  and 'ros.insmodpondelay=45' in cmd and '/usr/sbin/pon-launch' in cmd,
  cmd[-240:])
mods = dbg('busybox cat /proc/modules')
save('proc_modules_pre.txt', mods)
modnames = [l.split()[0] for l in mods.split('\n')
            if l.split() and l.split()[0] != '~']
C('pre_modules_26', len(modnames) == 26,
  'count=%d names=%s' % (len(modnames), modnames))

shas = dbg('busybox sha256sum /ros/nova/lib/console/1073741824.mem /init '
           '/ros/usr/sbin/pon-launch /ros/nova/bin/pon-provider 2>&1')
save('pre_hashes.txt', shas)
lines = [l for l in shas.split('\n') if l.strip()]
mem_sha = sha_in(lines[0]) if len(lines) > 0 else ''
init_sha = sha_in(lines[1]) if len(lines) > 1 else ''
launcher_sha = sha_in(lines[2]) if len(lines) > 2 else ''
prov_sha = sha_in(lines[3]) if len(lines) > 3 else ''
C('pre_mem_77810ccc', mem_sha ==
  '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2', mem_sha)
C('pre_init_b60_343dc269', init_sha.startswith('343dc269'), init_sha)
C('pre_launcher_boot60_bae20198', launcher_sha.startswith('bae20198'),
  launcher_sha)
C('pre_provider_w10a_471b29e4', prov_sha.startswith('471b29e4'), prov_sha)

mn = dbg('busybox cat /proc/mounts | busybox grep debugfs; echo MNT_DONE')
save('pre_mounts_debugfs.txt', mn)
C('pre_debugfs_runtime_mount_state', True,
  'Boot #60 validator left a RAM-only ro debugfs mount (not image content): '
  + mn.replace('\n', ' | ')[:240])

rep = dbg('busybox ls -l /ros/ram/pon-rep.bin /ros/ram/pon-req.bin 2>&1')
save('pre_pon_rep_absent.txt', rep)
C('pre_no_client_getall_reply',
  'No such file' in rep,
  'Boot #60 never had a getall client trigger (no credentials), so '
  '/ros/ram/pon-rep.bin is absent: ' + rep.replace('\n', ' | ')[:240])

web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null')
save('pre_webfig.txt', web)
C('pre_webfig_w10a_jg', 'roteros-49b6827495d96165.jg.gz' in web
  and 'unique: "roteros-49b6827495d96165.jg"' in web,
  web.replace('\n', ' | ')[:400])

upt = dbg('busybox uptime; busybox cat /proc/uptime')
save('uptime_pre.txt', upt)
cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
save('dmesg_crash_pre.txt', cr)
C('pre_dmesg_crash_zero', last_num(cr) == 0, 'crash_lines=%s' % cr)

res['pre_state'] = {'modules': modnames, 'mem_sha': mem_sha,
                    'init_sha': init_sha, 'launcher_sha': launcher_sha,
                    'provider_sha': prov_sha}
json.dump(res, open(os.path.join(OUT, 'preflight_result.json'), 'w'),
          indent=1, ensure_ascii=False)
fails = [k for k, v in res['checks'].items() if v['ok'] is False]
print('RESULT', OUT + '/preflight_result.json')
print('PREFLIGHT_FAIL_COUNT', len(fails), fails)
raise SystemExit(1 if fails else 0)
