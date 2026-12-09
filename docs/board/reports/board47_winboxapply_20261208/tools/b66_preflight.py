#!/usr/bin/env python3
"""Boot #66 preflight (W13-A WinBox dropdowns + real Apply): FIT/TFTP/bootargs
gates, FIT+initrd member verification, Boot #65->#66 delta proof, prod/QEMU
hash parity, relay identity, and read-only pre-state snapshot of the running
Boot #65 board. Runs on ax3lab host (free@192.168.50.112). Single-flight flock
holder (b66_lock_hold.sh) must already be running. No power action here."""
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
B = S + '/board66_winboxapply_20261208'
OUT = B + '/00_preflight'
W = S + '/pon_campaign/winbox_apply_20261208_work'
W65 = S + '/pon_campaign/winbox_extras_20261208_work'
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


def dbg_retry(cmd, timeout=30, tries=6, delay=4):
    last = ''
    for _ in range(tries):
        try:
            last = dbg(cmd, timeout=timeout)
            if last:
                return last
        except OSError:
            pass
        time.sleep(delay)
    return last


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def sha_in(t):
    m = re.search(r'([0-9a-f]{64})', t or '')
    return m.group(1) if m else ''


def sha_n(t, i):
    ls = [l for l in (t or '').split('\n') if l.strip()]
    return sha_in(ls[i]) if len(ls) > i else ''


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


# ---------------- W13-A report + FIT / TFTP / bootargs gates ----------------
REPORT = S + '/pon_campaign/winbox_apply_20261208.md'
REPORT_SHA = 'bd7d1a7c9ded9e841bd01a2a0cc723497dafdad65fcb48644c080dd57b7b8b6e'
rep_sha = sha_file(REPORT)
C('w13a_report_sha', rep_sha == REPORT_SHA, rep_sha)

FIT_SRC = W + '/fit66/xg-md-boot66-w13a.itb'
FIT_TFTP = '/srv/tftp/xg-md/xg-md-boot66-w13a.itb'
FIT_SHA = 'f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d'
FIT_SIZE = 121909675
src_sha = sha_file(FIT_SRC)
src_size = os.path.getsize(FIT_SRC)
C('fit_src_sha_size', src_sha == FIT_SHA and src_size == FIT_SIZE,
  'sha=%s size=%d' % (src_sha, src_size))

PRIOR = {
    'xg-md-boot65-w12a.itb':
        '68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee',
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

tftp_sha = sha_file(FIT_TFTP) if os.path.exists(FIT_TFTP) else 'MISSING'
if not (tftp_sha == FIT_SHA and os.path.getsize(FIT_TFTP) == FIT_SIZE):
    cp = subprocess.run(['cp', '-f', FIT_SRC, FIT_TFTP], capture_output=True,
                        text=True)
    C('fit_tftp_copy', cp.returncode == 0, cp.stderr)
    tftp_sha = sha_file(FIT_TFTP)
C('fit_tftp_matches', tftp_sha == FIT_SHA
  and os.path.getsize(FIT_TFTP) == FIT_SIZE,
  'sha=%s size=%d' % (tftp_sha, os.path.getsize(FIT_TFTP)))
prior_after = {}
for name in PRIOR:
    p = '/srv/tftp/xg-md/' + name
    prior_after[name] = sha_file(p) if os.path.exists(p) else 'MISSING'
C('prior_fits_kept_after', prior_before == prior_after,
  {k: v[:12] for k, v in prior_after.items()})

BA_SHA = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
BA_LINE_SHA = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
BA_SRC = BE + '/b65_bootargs_pon.txt'
ba_raw = open(BA_SRC, 'rb').read()
ba_line = ba_raw.rstrip(b'\r\n')
ba_sha = hashlib.sha256(ba_raw).hexdigest()
ba_line_sha = hashlib.sha256(ba_line).hexdigest()
C('bootargs_file_sha_960B', ba_sha == BA_SHA and len(ba_raw) == 960,
  'sha=%s size=%d' % (ba_sha, len(ba_raw)))
C('bootargs_line_959B', len(ba_line) == 959 and ba_line_sha == BA_LINE_SHA,
  'line_len=%d line_sha=%s' % (len(ba_line), ba_line_sha))
for dst in (B + '/bootargs_b66.txt', BE + '/b66_bootargs_pon.txt'):
    open(dst, 'wb').write(ba_raw)
    C('bootargs_staged_' + os.path.basename(dst), sha_file(dst) == BA_SHA, dst)

# ---------------- single-flight lock held externally ----------------
lk = subprocess.run(
    ['bash', '-c', 'exec 9>>"$0"; flock -n 9 && echo LOCK_FREE || echo LOCK_BUSY',
     LOCK], capture_output=True, text=True)
C('single_flight_lock_held', 'LOCK_BUSY' in lk.stdout,
  'external holder test: %s' % lk.stdout.strip())
locklog = BE + '/b66/lock_holder.log'
C('lock_holder_log', os.path.exists(locklog) and 'LOCKED_BY=' in
  open(locklog, encoding='utf-8', errors='replace').read(),
  open(locklog, encoding='utf-8', errors='replace').read().strip()
  if os.path.exists(locklog) else 'MISSING')
orph = subprocess.run(
    ['bash', '-c', 'ps -ef | grep -E "wp12y_boot|b66_lock|b66_boot" | '
                   'grep -v grep'], capture_output=True, text=True).stdout
save('orphan_check.txt', orph)
C('no_competing_boot_drivers',
  'wp12y_boot' not in orph and 'b66_boot_launch' not in orph,
  orph.strip()[:500] or 'none')

# ---------------- FIT member verification (from TFTP copy) ----------------
FITMEM = {
    0: ('kernel',
        '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea',
        17088104),
    1: ('fdt',
        'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244',
        24213),
    2: ('ramdisk',
        '5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156',
        104795560),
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
layout_ok = ('ramdisk' in dump and '104795560' in dump.replace(',', '')
             or '104795560' in dump)
C('fit_layout_has_ramdisk_104795560', layout_ok,
  [l for l in dump.split('\n') if 'ramdisk' in l.lower() or
   '104795560' in l][:4])

# ---------------- initrd member verification ----------------
INITRD_PROD = W + '/fit66/initrd-boot66-v13a.cpio'
INITRD_QEMU = W + '/fit66/initrd-boot66-qemu.cpio'
INITRD65 = W65 + '/fit/initrd-boot65-w12a.cpio'
INITRD_SHA = FITMEM[2][1]
QEMU_SHA = 'b3fb11281c255f047f781f1bf48ef809bd6c1c144c9f7b62ba643c57c0b79445'
INITRD65_SHA = 'abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8'
for nm, p, want, wsz in (
        ('boot66_prod', INITRD_PROD, INITRD_SHA, 104795560),
        ('boot66_qemu', INITRD_QEMU, QEMU_SHA, 104794800),
        ('boot65_base', INITRD65, INITRD65_SHA, 104680448)):
    got = sha_file(p) if os.path.exists(p) else 'MISSING'
    ok = (got == want) and (wsz is None or os.path.getsize(p) == wsz)
    C('initrd_%s_sha' % nm, ok,
      'sha=%s size=%s' % (got,
                          os.path.getsize(p) if os.path.exists(p) else '?'))

mem_prod = cpio_members(INITRD_PROD)
mem_qemu = cpio_members(INITRD_QEMU)
mem_65 = cpio_members(INITRD65)
res['cpio_member_counts'] = {'boot66_prod': len(mem_prod),
                             'boot66_qemu': len(mem_qemu),
                             'boot65_base': len(mem_65)}
C('cpio_counts_boot66_vs_boot65',
  len(mem_prod) == len(mem_qemu) and len(mem_prod) == len(mem_65) + 1,
  res['cpio_member_counts'])

MEMBERS = {
    './init':
        'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    './ros/nova/lib/console/1073741824.mem':
        '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    './ros/nova/lib/console/1342177280.mem':
        'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5',
    './ros/usr/sbin/pon-launch':
        'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    './ros/nova/bin/pon-provider':
        '2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20',
    './ros/bndl/pon/nova/bin/omcimain':
        'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    './ros/trace.so':
        'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88',
    './ros/home/web/webfig/roteros.info':
        'a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a',
    './ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz':
        'ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b',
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
ABSENT = ['./ros/home/web/webfig/roteros-49b6827495d96165.jg.gz',
          './ros/home/web/webfig/roteros-fd362f85f84bf914.jg.gz']
LINKS = {'./ros/home/web/webfig/roteros.jg.gz':
         'roteros-a9120fe72c49ccc5.jg.gz'}

d = tempfile.mkdtemp(prefix='b66_ir_')
try:
    with open(INITRD_PROD, 'rb') as f:
        subprocess.run(['cpio', '-idm', '--quiet'], cwd=d, stdin=f, check=True)
    got = {}
    for rel in MEMBERS:
        p = os.path.join(d, rel)
        got[rel] = sha_file(p) if os.path.isfile(p) else 'MISSING'
    absent_ok = {}
    for rel in ABSENT:
        rel_dir = os.path.dirname(rel)
        base = os.path.basename(rel)
        present = False
        if 'fd362f85' in base:
            dd = os.path.join(d, rel_dir)
            if os.path.isdir(dd):
                present = any('fd362f85' in x for x in os.listdir(dd))
        else:
            present = os.path.lexists(os.path.join(d, rel))
        absent_ok[rel] = not present
    link_ok = {}
    for rel, want in LINKS.items():
        p = os.path.join(d, rel)
        link_ok[rel] = (os.path.islink(p) and os.readlink(p) == want)
    info_p = os.path.join(d, './ros/home/web/webfig/roteros.info')
    info_txt = open(info_p, encoding='utf-8', errors='replace').read() \
        if os.path.exists(info_p) else ''
    jg_path = os.path.join(
        d, './ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz')
    jg_unzip_sha = ''
    jg_unzip_size = -1
    jg_gz_size = -1
    if os.path.exists(jg_path):
        jg_gz_size = os.path.getsize(jg_path)
        uz = subprocess.run(['gzip', '-dc', jg_path], capture_output=True)
        jg_unzip_sha = hashlib.sha256(uz.stdout).hexdigest()
        jg_unzip_size = len(uz.stdout)
        save('jg_decompressed_manifest.txt',
             'sha256=%s\nsize=%d\n' % (jg_unzip_sha, jg_unzip_size))
    web_list = sorted(os.listdir(os.path.join(
        d, './ros/home/web/webfig'))) if os.path.isdir(os.path.join(
            d, './ros/home/web/webfig')) else []
    save('initrd_webfig_listing.txt', '\n'.join(web_list))
finally:
    shutil.rmtree(d, ignore_errors=True)
res['initrd_members'] = {k: {'got': v, 'expected': MEMBERS[k],
                             'ok': v == MEMBERS[k]}
                         for k, v in got.items()}
C('initrd_key_members_18of18',
  all(got[k] == MEMBERS[k] for k in MEMBERS),
  {k.split('/')[-1]: ('OK' if got[k] == MEMBERS[k] else got[k])
   for k in MEMBERS})
C('initrd_custom_jg_absent', all(absent_ok.values()), absent_ok)
C('initrd_jg_symlink_new_unique', all(link_ok.values()), link_ok)
C('initrd_roteros_info_extras_content',
  'unique: "roteros-a9120fe72c49ccc5.jg"' in info_txt
  and 'size: 950472' in info_txt and 'version: "7.26beta7"' in info_txt
  and 'roteros-49b6827495d96165' not in info_txt,
  info_txt.strip()[:300])
C('initrd_new_jg_decompresses_a9120fe7',
  jg_unzip_sha ==
  'a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521'
  and jg_unzip_size == 950472 and jg_gz_size == 115241,
  'sha=%s size=%d gz_size=%d' % (jg_unzip_sha, jg_unzip_size, jg_gz_size))
save('initrd_members.json', json.dumps(
    {'initrd': INITRD_PROD, 'sha256': INITRD_SHA,
     'cpio_members': len(mem_prod), 'members': res['initrd_members'],
     'absent': absent_ok, 'links': link_ok,
     'webfig_listing': web_list,
     'roteros_info': info_txt.strip(),
     'jg_decompressed': {'sha256': jg_unzip_sha, 'size': jg_unzip_size,
                         'gz_size': jg_gz_size}},
    indent=1, ensure_ascii=False))

# ---------------- tree hashes: Boot #65 -> Boot #66 (W13-A delta proof) ----
a = tempfile.mkdtemp(prefix='b66_b65_')
b = tempfile.mkdtemp(prefix='b66_b66_')
try:
    extract(INITRD65, a)
    extract(INITRD_PROD, b)
    ha, hb = tree_hashes(a), tree_hashes(b)
    only_a = sorted(set(ha) - set(hb))
    only_b = sorted(set(hb) - set(ha))
    diff = sorted(k for k in set(ha) & set(hb) if ha[k] != hb[k])
    delta = {'files_boot65': len(ha), 'files_boot66': len(hb),
             'only_boot65': only_a, 'only_boot66': only_b, 'diff': diff,
             'diff_detail': {k: {'boot65': ha[k], 'boot66': hb[k]}
                             for k in diff}}
    expect_only = ['ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz']
    expect_diff = ['ros/home/web/webfig/roteros.info',
                   'ros/home/web/webfig/roteros.jg.gz',
                   'ros/nova/bin/pon-provider',
                   'ros/trace.so']
    delta_ok = (only_a == [] and only_b == expect_only
                and diff == expect_diff)
    delta['ok'] = delta_ok
    delta['expected_only_boot66'] = expect_only
    delta['expected_diff'] = expect_diff
finally:
    shutil.rmtree(a, ignore_errors=True)
    shutil.rmtree(b, ignore_errors=True)
res['boot65_to_boot66_delta'] = delta
save('boot65_to_boot66_delta.json', json.dumps(delta, indent=1,
                                               ensure_ascii=False))
C('boot65_to_boot66_delta_w13a_exact', delta_ok,
  {'files': (delta['files_boot65'], delta['files_boot66']),
   'only_boot66': only_b, 'diff': diff})

# ---------------- hash-parity: prod vs QEMU initrd ----------------
a = tempfile.mkdtemp(prefix='b66_prod_')
b = tempfile.mkdtemp(prefix='b66_qemu_')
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
C('initrd_hash_parity_only_portinfo_diff', ok,
  {k: parity.get(k) for k in ('files_prod', 'files_qemu', 'diff')})

# ---------------- relay identity ----------------
relay_p = OUT + '/relay_identity_b66_raw.txt'
ident = subprocess.run(
    ['lxc', 'exec', 'xgser', '--', 'env',
     'WP12I_RELAY=/dev/ttyUSB0', 'WP12I_CONSOLE=/dev/ttyACM1',
     'perl', '/home/free/real/wp11/b66_relay_ident.pl'],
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

# ---------------- running Boot #65 pre-state (read-only) ----------------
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
C('ssh_banner_pre_rosssh', bn.startswith('SSH-2.0-ROSSSH'), bn)

pre_ready = False
t0 = time.time()
while time.time() - t0 < 120:
    try:
        if 'READY' in dbg('busybox echo READY', 8):
            pre_ready = True
            break
    except OSError:
        pass
    time.sleep(3)
C('dbgsh_ready_pre', pre_ready, 'after %.1fs' % (time.time() - t0))

pre = {}
if pre_ready:
    ver = dbg('busybox cat /proc/version')
    mods = dbg('busybox cat /proc/modules')
    names = [l.split()[0] for l in mods.split('\n')
             if l.split() and l.split()[0] != '~']
    hashes = dbg('busybox sha256sum /ros/nova/bin/pon-provider '
                 '/ros/trace.so '
                 '/ros/home/web/webfig/roteros.info '
                 '/ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz '
                 '/ros/nova/lib/console/1073741824.mem '
                 '/ros/nova/lib/console/1342177280.mem /init '
                 '/ros/lib/modules/6.18.60/misc/portinfo.ko '
                 '/ros/nova/bin/net /ros/nova/bin/parser 2>&1')
    web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
              'busybox readlink /ros/home/web/webfig/roteros.jg.gz; '
              'busybox cat /ros/home/web/webfig/roteros.info')
    ponset = dbg('busybox ls -l /ros/ram/pon-set.bin 2>&1')
    param = dbg('busybox cat /sys/module/portinfo_eth5/parameters/flags 2>&1; '
                'busybox cat /sys/module/portinfo_eth5/parameters/ifname 2>&1')
    prov = dbg('busybox cat /ros/ram/pon-provider.log 2>&1 | busybox tail -30')
    conf = dbg('busybox cat /ros/ram/pon.conf 2>&1 | busybox head -8')
    pre = {'version': ver, 'modules': names, 'hashes_raw': hashes,
           'webfig': web, 'pon_set': ponset, 'portinfo_params': param,
           'provider_log_tail': prov, 'pon_conf': conf}
    save('pre_proc_version.txt', ver)
    save('pre_proc_modules.txt', mods)
    save('pre_guest_hashes.txt', hashes)
    save('pre_webfig.txt', web)
    save('pre_pon_set_stat.txt', ponset)
    save('pre_portinfo_params.txt', param)
    save('pre_provider_log_tail.txt', prov)
    save('pre_pon_conf.txt', conf)
    C('pre_boot65_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:200])
    C('pre_boot65_modules_26', len(names) == 26,
      'count=%d' % len(names))
    C('pre_boot65_provider_fix6',
      sha_n(hashes, 0) ==
      '4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148',
      sha_n(hashes, 0))
    C('pre_boot65_trace_7a384562',
      sha_n(hashes, 1) ==
      '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
      sha_n(hashes, 1))
    C('pre_boot65_info_w12a',
      sha_n(hashes, 2) ==
      '6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09',
      sha_n(hashes, 2))
    C('pre_boot65_jg_w12a_a635',
      sha_n(hashes, 3) ==
      '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e',
      sha_n(hashes, 3))
    C('pre_boot65_mem_unchanged',
      sha_n(hashes, 4) ==
      '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2'
      and sha_n(hashes, 5) ==
      'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5'
      and sha_n(hashes, 6) ==
      'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
      'mem=%s extra=%s init=%s' % (sha_n(hashes, 4)[:12],
                                   sha_n(hashes, 5)[:12],
                                   sha_n(hashes, 6)[:12]))
    C('pre_boot65_portinfo_3aa35baa',
      sha_n(hashes, 7) ==
      '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
      sha_n(hashes, 7))
    C('pre_boot65_net_parser_unchanged',
      sha_n(hashes, 8) ==
      'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95'
      and sha_n(hashes, 9) ==
      '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
      'net=%s parser=%s' % (sha_n(hashes, 8)[:12], sha_n(hashes, 9)[:12]))
    C('pre_boot65_pon_set_bin_absent', 'No such file' in ponset,
      ponset.replace('\n', ' | ')[:200])
    C('pre_boot65_portinfo_flags_1',
      param.split('\n')[0].strip() in ('1', '0x1'),
      param.replace('\n', ' | ')[:160])
    C('pre_boot65_pon_conf_seeded',
      "option mode 'xgpon'" in conf and '4C41420000000001' in conf,
      conf.replace('\n', ' | ')[:200])
res['pre_state'] = pre
json.dump(pre, open(OUT + '/pre_state.json', 'w'), indent=1,
          ensure_ascii=False)
json.dump(res, open(OUT + '/preflight_result.json', 'w'), indent=1,
          ensure_ascii=False)
checks = res['checks']
fails = [k for k, v in checks.items() if v['ok'] is False]
pends = [k for k, v in checks.items() if v['ok'] is None]
print('FAILS', len(fails), fails)
print('PENDING', len(pends), pends)
print('RESULT', OUT + '/preflight_result.json')
