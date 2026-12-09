#!/usr/bin/env python3
"""Boot #65 preflight: W12-A WinBox-extras FIT/TFTP/bootargs gates,
FIT+initrd member verification, Boot #64->#65 delta proof, prod/QEMU hash
parity, relay identity, and read-only pre-state snapshot of the running
Boot #64 board.

Runs on ax3lab host (free@192.168.50.112). Single-flight flock holder must
already be running (b65_lock_hold.sh). No power action here.
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import tempfile
import time
import stat
import shutil

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board65_winboxextras_20261208'
OUT = B + '/00_preflight'
W = S + '/pon_campaign/winbox_extras_20261208_work'
BE = '/home/free/real/wp11'
BOARD = '192.168.50.136'
LOCK = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock'
os.makedirs(OUT, exist_ok=True)

res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'checks': {}}


def save(name, text):
    p = os.path.join(OUT, name)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(name, ok, detail=''):
    res['checks'][name] = {'ok': bool(ok) if ok is not None else None,
                           'detail': str(detail)[:6000]}
    print('%-58s %s | %s' % (name,
                             'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
                             str(detail)[:240]), flush=True)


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


def sha_n(t, i):
    ls = [l for l in (t or '').split('\n') if l.strip()]
    return sha_in(ls[i]) if len(ls) > i else ''


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def last_num(t):
    m = re.search(r'(\d+)\s*$', (t or '').strip())
    return int(m.group(1)) if m else -1


def cpio_members(p):
    r = subprocess.run(['cpio', '-it'], stdin=open(p, 'rb'),
                       capture_output=True)
    return [x for x in r.stdout.decode('utf-8', 'replace').split('\n') if x]


def extract(src, dst):
    with open(src, 'rb') as f:
        subprocess.run(['cpio', '-idm', '--quiet', '--no-absolute-filenames'],
                       cwd=dst, stdin=f, check=True)


def tree_hashes(root):
    out = {}
    for dirpath, dirnames, files in os.walk(root, followlinks=False):
        for fn in files:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode):
                out[rel] = 'LINK:' + os.readlink(p)
            elif stat.S_ISREG(st.st_mode):
                h = hashlib.sha256()
                with open(p, 'rb') as f:
                    for c in iter(lambda: f.read(1 << 20), b''):
                        h.update(c)
                out[rel] = h.hexdigest()
            else:
                out[rel] = 'SPECIAL:%o' % st.st_mode
    return out


# ---------------- W12-A report + FIT / TFTP / bootargs gates ----------------
REPORT = S + '/pon_campaign/winbox_extras_20261208.md'
REPORT_SHA = '0e10bbea42d0c17106fc3a8d5876876889ae31ef8dcf75ae014758cad8629661'
rep_sha = sha_file(REPORT)
C('w12a_report_sha', rep_sha == REPORT_SHA, rep_sha)

FIT_SRC = W + '/fit/xg-md-boot65-w12a.itb'
FIT_TFTP = '/srv/tftp/xg-md/xg-md-boot65-w12a.itb'
FIT_SHA = '68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee'
FIT_SIZE = 121794563
src_sha = sha_file(FIT_SRC)
src_size = os.path.getsize(FIT_SRC)
C('fit_src_sha_size', src_sha == FIT_SHA and src_size == FIT_SIZE,
  'sha=%s size=%d' % (src_sha, src_size))

PRIOR = {
    'xg-md-boot64-w11a-w10d.itb':
        'e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb',
    'xg-md-boot63-w10d.itb':
        'e16ddea41a50d1728a5375fce2b2c332e195c83007963b09c218ef6eefe879cf',
    'xg-md-boot62-w10c.itb':
        '791c2ed5134af0b1eae3c010424b41d63eafffe89d9966d37fb263d1f42eea17',
    'xg-md-boot61-w10b.itb':
        '2af4b821eddb2cf78cc2bebafa19006adda5046615cb4c53844a8fc772ee502c',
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
    cp = subprocess.run(['cp', '-f', FIT_SRC, FIT_TFTP], capture_output=True,
                        text=True)
    C('fit_tftp_copy', cp.returncode == 0, cp.stderr)
tftp_sha = sha_file(FIT_TFTP)
C('fit_tftp_matches', tftp_sha == FIT_SHA and
  os.path.getsize(FIT_TFTP) == FIT_SIZE,
  'sha=%s size=%d' % (tftp_sha, os.path.getsize(FIT_TFTP)))
prior_after = {}
for name in PRIOR:
    p = '/srv/tftp/xg-md/' + name
    prior_after[name] = sha_file(p) if os.path.exists(p) else 'MISSING'
C('prior_fits_kept_after', prior_before == prior_after,
  {k: v[:12] for k, v in prior_after.items()})

BA_SHA = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
BA_LINE_SHA = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
BA_SRC = BE + '/b61_bootargs_pon.txt'
ba_raw = open(BA_SRC, 'rb').read()
ba_line = ba_raw.rstrip(b'\r\n')
ba_sha = hashlib.sha256(ba_raw).hexdigest()
ba_line_sha = hashlib.sha256(ba_line).hexdigest()
C('bootargs_file_sha_960B', ba_sha == BA_SHA and len(ba_raw) == 960,
  'sha=%s size=%d' % (ba_sha, len(ba_raw)))
C('bootargs_line_959B', len(ba_line) == 959 and ba_line_sha == BA_LINE_SHA,
  'line_len=%d line_sha=%s' % (len(ba_line), ba_line_sha))
for dst in (B + '/bootargs_b65.txt', BE + '/b65_bootargs_pon.txt'):
    open(dst, 'wb').write(ba_raw)
    C('bootargs_staged_' + os.path.basename(dst), sha_file(dst) == BA_SHA, dst)

# ---------------- single-flight lock held externally ----------------
lk = subprocess.run(
    ['bash', '-c', 'exec 9>>"$0"; flock -n 9 && echo LOCK_FREE || echo LOCK_BUSY',
     LOCK], capture_output=True, text=True)
C('single_flight_lock_held', 'LOCK_BUSY' in lk.stdout,
  'external holder test: %s' % lk.stdout.strip())
locklog = BE + '/b65/lock_holder.log'
C('lock_holder_log', os.path.exists(locklog) and 'LOCKED_BY=' in
  open(locklog, encoding='utf-8', errors='replace').read(),
  open(locklog, encoding='utf-8', errors='replace').read().strip()
  if os.path.exists(locklog) else 'MISSING')
orph = subprocess.run(
    ['bash', '-c', 'ps -ef | grep -E "wp12y_boot|b65_lock|b65_boot" | '
                   'grep -v grep'], capture_output=True, text=True).stdout
save('orphan_check.txt', orph)
own_pids = {str(os.getpid())}
C('no_competing_boot_drivers',
  'wp12y_boot' not in orph and 'b65_boot_launch' not in orph,
  orph.strip()[:500] or 'none')

# ---------------- FIT member verification (from TFTP copy) ----------------
FITMEM = {
    0: ('kernel', '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea',
        17088104),
    1: ('fdt', 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244',
        24213),
    2: ('ramdisk', 'abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8',
        104680448),
}
fitmem = {}
for idx, (nm, want, wsz) in FITMEM.items():
    op = OUT + '/fit_member_%s' % nm
    subprocess.run(['dumpimage', '-T', 'flat_dt', '-p', str(idx), '-o', op,
                    FIT_TFTP], check=True, capture_output=True)
    hs = sha_file(op)
    sz = os.path.getsize(op)
    fitmem[nm] = {'sha': hs, 'size': sz, 'expected_sha': want,
                  'expected_size': wsz, 'ok': hs == want and sz == wsz}
    os.unlink(op)
C('fit_member_manifest_3of3', all(v['ok'] for v in fitmem.values()),
  {k: ('OK' if v['ok'] else '%s/%d' % (v['sha'][:12], v['size']))
   for k, v in fitmem.items()})
save('fit_member_manifest.json', json.dumps(fitmem, indent=1))
dump = subprocess.run(['dumpimage', '-l', FIT_TFTP], capture_output=True,
                      text=True).stdout
save('fit_layout_dumpimage.txt', dump)

# ---------------- initrd member verification ----------------
INITRD_PROD = W + '/fit/initrd-boot65-w12a.cpio'
INITRD_QEMU = W + '/fit/initrd-boot65-qemu.cpio'
INITRD64 = S + '/pon_campaign/w11a_20261208/fit/initrd-boot64-w11a.cpio'
INITRD_SHA = FITMEM[2][1]
QEMU_SHA = 'bf11750206886e7abbb3ce97dfc61abe8967d309fbb23258dfd23b099849961b'
INITRD64_SHA = 'c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393'
for nm, p, want, wsz in (
        ('boot65_prod', INITRD_PROD, INITRD_SHA, 104680448),
        ('boot65_qemu', INITRD_QEMU, QEMU_SHA, 104679424),
        ('boot64_base', INITRD64, INITRD64_SHA, 104560156)):
    got = sha_file(p) if os.path.exists(p) else 'MISSING'
    ok = (got == want) and (wsz is None or os.path.getsize(p) == wsz)
    C('initrd_%s_sha' % nm, ok,
      'sha=%s size=%s' % (got,
                          os.path.getsize(p) if os.path.exists(p) else '?'))

mem_prod = cpio_members(INITRD_PROD)
mem_qemu = cpio_members(INITRD_QEMU)
mem_64 = cpio_members(INITRD64)
res['cpio_member_counts'] = {'boot65_prod': len(mem_prod),
                             'boot65_qemu': len(mem_qemu),
                             'boot64_base': len(mem_64)}
C('cpio_counts_boot65_plus1_vs_boot64',
  len(mem_prod) == len(mem_qemu) and len(mem_prod) == len(mem_64) + 1,
  res['cpio_member_counts'])

MEMBERS = {
    './init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    './ros/nova/lib/console/1073741824.mem':
        '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    './ros/nova/lib/console/1342177280.mem':
        'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5',
    './ros/usr/sbin/pon-launch':
        'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    './ros/nova/bin/pon-provider':
        '4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148',
    './ros/bndl/pon/nova/bin/omcimain':
        'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    './ros/trace.so':
        '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    './ros/home/web/webfig/roteros.info':
        '6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09',
    './ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz':
        '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e',
    './ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz':
        '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f',
    './ros/nova/bin/loader':
        '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    './ros/nova/bin/mproxy':
        'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    './ros/lib/libumsg.so':
        'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
    './ros/lib/modules/6.18.60/misc/portinfo.ko':
        '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
    './ros/lib/modules/6.18.60/portinfo.ko':
        '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
    './ros/nova/bin/net':
        'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95',
    './ros/nova/bin/parser':
        '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
}
ABSENT = ['./ros/home/web/webfig/roteros-49b6827495d96165.jg.gz']
LINKS = {'./ros/home/web/webfig/roteros.jg.gz':
         'roteros-a635423a1a8ed838.jg.gz'}

d = tempfile.mkdtemp(prefix='b65_ir_')
try:
    with open(INITRD_PROD, 'rb') as f:
        subprocess.run(['cpio', '-idm', '--quiet'], cwd=d, stdin=f, check=True)
    got = {}
    for rel in MEMBERS:
        p = os.path.join(d, rel)
        got[rel] = sha_file(p) if os.path.isfile(p) else 'MISSING'
    absent_ok = {}
    for rel in ABSENT:
        p = os.path.join(d, rel)
        absent_ok[rel] = not os.path.lexists(p)
    link_ok = {}
    for rel, want in LINKS.items():
        p = os.path.join(d, rel)
        link_ok[rel] = (os.path.islink(p) and os.readlink(p) == want)
    info_p = os.path.join(d, './ros/home/web/webfig/roteros.info')
    info_txt = open(info_p, encoding='utf-8', errors='replace').read() \
        if os.path.exists(info_p) else ''
    jg_path = os.path.join(
        d, './ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz')
    jg_unzip_sha = ''
    jg_unzip_size = -1
    if os.path.exists(jg_path):
        uz = subprocess.run(['gzip', '-dc', jg_path], capture_output=True)
        jg_unzip_sha = hashlib.sha256(uz.stdout).hexdigest()
        jg_unzip_size = len(uz.stdout)
        save('jg_decompressed_manifest.txt',
             'sha256=%s\nsize=%d\n' % (jg_unzip_sha, jg_unzip_size))
finally:
    shutil.rmtree(d, ignore_errors=True)
res['initrd_members'] = {k: {'got': v, 'expected': MEMBERS[k],
                             'ok': v == MEMBERS[k]}
                         for k, v in got.items()}
C('initrd_key_members_17of17',
  all(got[k] == MEMBERS[k] for k in MEMBERS),
  {k.split('/')[-1]: ('OK' if got[k] == MEMBERS[k] else got[k])
   for k in MEMBERS})
C('initrd_custom_jg_absent', all(absent_ok.values()), absent_ok)
C('initrd_jg_symlink_new_unique', all(link_ok.values()), link_ok)
C('initrd_roteros_info_extras_content',
  'unique: "roteros-a635423a1a8ed838.jg"' in info_txt
  and 'size: 949632' in info_txt and 'version: "7.26beta7"' in info_txt
  and 'roteros-49b6827495d96165' not in info_txt,
  info_txt.strip()[:300])
C('initrd_new_jg_decompresses_a635423a',
  jg_unzip_sha ==
  'a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836'
  and jg_unzip_size == 949632,
  'sha=%s size=%d' % (jg_unzip_sha, jg_unzip_size))
save('initrd_members.json', json.dumps(
    {'initrd': INITRD_PROD, 'sha256': INITRD_SHA,
     'cpio_members': len(mem_prod), 'members': res['initrd_members'],
     'absent': absent_ok, 'links': link_ok,
     'roteros_info': info_txt.strip(),
     'jg_decompressed': {'sha256': jg_unzip_sha, 'size': jg_unzip_size}},
    indent=1, ensure_ascii=False))


# ---------------- tree hashes: Boot #64 -> Boot #65 (W12-A delta proof) ----
a = tempfile.mkdtemp(prefix='b65_b64_')
b = tempfile.mkdtemp(prefix='b65_b65_')
try:
    extract(INITRD64, a)
    extract(INITRD_PROD, b)
    ha, hb = tree_hashes(a), tree_hashes(b)
    only_a = sorted(set(ha) - set(hb))
    only_b = sorted(set(hb) - set(ha))
    diff = sorted(k for k in set(ha) & set(hb) if ha[k] != hb[k])
    delta = {'files_boot64': len(ha), 'files_boot65': len(hb),
             'only_boot64': only_a, 'only_boot65': only_b, 'diff': diff,
             'diff_detail': {k: {'boot64': ha[k], 'boot65': hb[k]}
                             for k in diff}}
    expect_only = ['ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz']
    expect_diff = ['ros/home/web/webfig/roteros.info',
                   'ros/home/web/webfig/roteros.jg.gz',
                   'ros/lib/modules/6.18.60/misc/portinfo.ko',
                   'ros/nova/bin/pon-provider']
    delta_ok = (only_a == [] and only_b == expect_only
                and diff == expect_diff)
    delta['ok'] = delta_ok
    delta['expected_only_boot65'] = expect_only
    delta['expected_diff'] = expect_diff
finally:
    shutil.rmtree(a, ignore_errors=True)
    shutil.rmtree(b, ignore_errors=True)
res['boot64_to_boot65_delta'] = delta
save('boot64_to_boot65_delta.json', json.dumps(delta, indent=1,
                                               ensure_ascii=False))
C('boot64_to_boot65_delta_w12a_exact', delta_ok,
  {'files': (delta['files_boot64'], delta['files_boot65']),
   'only_boot65': only_b, 'diff': diff})

# ---------------- hash-parity: prod vs QEMU initrd ----------------
a = tempfile.mkdtemp(prefix='b65_prod_')
b = tempfile.mkdtemp(prefix='b65_qemu_')
try:
    extract(INITRD_PROD, a)
    extract(INITRD_QEMU, b)
    ha, hb = tree_hashes(a), tree_hashes(b)
    only_a = sorted(set(ha) - set(hb))
    only_b = sorted(set(hb) - set(ha))
    diff = sorted(k for k in set(ha) & set(hb) if ha[k] != hb[k])
    parity = {'files_prod': len(ha), 'files_qemu': len(hb),
              'only_prod': only_a, 'only_qemu': only_b, 'diff': diff,
              'diff_detail': {k: {'prod': ha[k], 'qemu': hb[k]}
                              for k in diff}}
    expect_diff = ['ros/lib/modules/6.18.60/misc/portinfo.ko']
    ok = (not only_a and not only_b and diff == expect_diff)
    parity['ok'] = ok
finally:
    shutil.rmtree(a, ignore_errors=True)
    shutil.rmtree(b, ignore_errors=True)
res['initrd_qemu_parity'] = parity
save('initrd_qemu_parity.json', json.dumps(parity, indent=1))
C('initrd_hash_parity_two_portinfo_diffs', ok,
  {k: parity.get(k) for k in ('files_prod', 'files_qemu', 'diff')})

# ---------------- relay identity ----------------
relay_p = OUT + '/relay_identity_b65_raw.txt'
ident = subprocess.run(
    ['lxc', 'exec', 'xgser', '--', 'env',
     'WP12I_RELAY=/dev/ttyUSB0', 'WP12I_CONSOLE=/dev/ttyACM1',
     'perl', '/home/free/real/wp11/b65_relay_ident.pl'],
    capture_output=True, text=True, timeout=60)
relay_out = (ident.stdout or '') + (ident.stderr or '')
save('relay_identity.txt', relay_out)
m = re.search(r'reply_len=(\d+) hex=([0-9a-f]+)', relay_out)
C('relay_ident_c1_13B', bool(m) and m.group(1) == '13'
  and m.group(2).startswith('c1') and len(m.group(2)) == 26,
  relay_out.replace('\n', ' | ')[:300])
mcb = re.search(r'console_bytes=(\d+)', relay_out)
C('console_capture_channel', bool(mcb), 'console_bytes=%s' %
  (mcb.group(1) if mcb else '?'))

# ---------------- running Boot #64 pre-state (read-only) ----------------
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

pre = {}
try:
    ver = dbg('busybox cat /proc/version')
    save('proc_version_pre.txt', ver)
    pre['version'] = ver
    C('pre_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:200])
    cmd = dbg('busybox cat /proc/cmdline')
    save('proc_cmdline_pre.txt', cmd)
    pre['cmdline'] = cmd
    C('pre_cmdline_pon_phaseb',
      'ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko' in cmd
      and 'ros.insmodpondelay=45' in cmd and '/usr/sbin/pon-launch' in cmd,
      cmd[-240:])
    mods = dbg('busybox cat /proc/modules')
    save('proc_modules_pre.txt', mods)
    pre['modules'] = [l.split()[0] for l in mods.split('\n')
                      if l.split() and l.split()[0] != '~']
    C('pre_modules_26', len(pre['modules']) == 26,
      'count=%d names=%s' % (len(pre['modules']), pre['modules']))
    shas = dbg('busybox sha256sum /ros/nova/bin/net /ros/nova/bin/parser '
               '/ros/nova/bin/loader /ros/nova/bin/mproxy '
               '/ros/lib/libumsg.so /ros/nova/lib/console/1073741824.mem '
               '/init /ros/nova/bin/pon-provider '
               '/ros/bndl/pon/nova/bin/omcimain /ros/trace.so '
               '/ros/lib/modules/6.18.60/misc/portinfo.ko '
               '/ros/ram/pon.conf /ros/etc/config/pon 2>&1')
    save('pre_hashes.txt', shas)
    pre['hashes'] = shas
    pre_net = sha_n(shas, 0)
    pre_parser = sha_n(shas, 1)
    pre_provider = sha_n(shas, 7)
    pre_portinfo = sha_n(shas, 10)
    pre_ponconf = sha_n(shas, 11)
    pre_etcconf = sha_n(shas, 12)
    pre['hashes_parsed'] = {'net': pre_net, 'parser': pre_parser,
                            'provider': pre_provider,
                            'portinfo': pre_portinfo,
                            'pon_conf': pre_ponconf,
                            'etc_config_pon': pre_etcconf}
    C('pre_hash_surface_boot64_baseline',
      pre_net == 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95'
      and pre_parser == '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd'
      and pre_provider == '3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c'
      and pre_portinfo == 'ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f'
      and '77810ccc' in shas and 'a1ec8a3a' in shas and 'e53e2624' in shas
      and '7a384562' in shas,
      'net=%s parser=%s provider=%s portinfo=%s' % (
          pre_net[:12], pre_parser[:12], pre_provider[:12],
          pre_portinfo[:12]))
    pkg = dbg('busybox ls -l /ros/nova/lib/console/ 2>&1')
    save('console_dir_pre.txt', pkg)
    C('pre_extra_pkg_present_boot64',
      '1073741824.mem' in pkg and '1342177280.mem' in pkg,
      pkg.replace('\n', ' | ')[:400])
    web = dbg('busybox sha256sum /ros/home/web/webfig/roteros.info '
              '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
              'busybox readlink /ros/home/web/webfig/roteros.jg.gz')
    save('pre_webfig.txt', web)
    pre['webfig'] = web
    C('pre_webfig_official_boot64',
      '75dd8dae' in web and '95d80d1f' in web
      and 'roteros-570de9d592d71b24.jg.gz' in web
      and 'roteros-49b6827495d96165' not in web,
      web.replace('\n', ' | ')[:400])
    conf = dbg('busybox cat /ros/ram/pon.conf 2>&1')
    save('pre_pon_conf.txt', conf)
    pre['pon_conf'] = conf
    C('pre_pon_conf_baseline',
      "option mode 'xgpon'" in conf and '4C41420000000001' in conf
      and pre_ponconf != '',
      'pon_conf_sha=%s len=%d' % (pre_ponconf[:16], len(conf)))
    line = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/line 2>&1')
    save('pre_debugfs_line.txt', line)
    pre['debugfs_line'] = line
    C('pre_debugfs_mode_xgpon',
      'configured_mode: xgpon' in line and 'active_mode: xgpon' in line,
      line.replace('\n', ' | ')[:300])
    cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
    save('dmesg_crash_pre.txt', cr)
    pre['dmesg_crash'] = cr
    C('pre_dmesg_crash_zero', last_num(cr) == 0, 'crash_lines=%s' % cr)
    upt = dbg('busybox uptime; busybox cat /proc/uptime')
    save('uptime_pre.txt', upt)
    pre['uptime'] = upt
except OSError as e:
    C('pre_state_dbgsh', False, 'dbgsh connection failed: %r' % (e,))
res['pre_state'] = pre
json.dump(res, open(os.path.join(OUT, 'preflight_result.json'), 'w'),
          indent=1, ensure_ascii=False)
fails = [k for k, v in res['checks'].items() if v['ok'] is False]
print('RESULT', OUT + '/preflight_result.json')
print('PREFLIGHT_FAIL_COUNT', len(fails), fails)
raise SystemExit(1 if fails else 0)
