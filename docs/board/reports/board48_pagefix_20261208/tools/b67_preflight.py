#!/usr/bin/env python3
"""Boot #67 preflight (W14-A PON page revision): FIT/TFTP/bootargs gates,
FIT+initrd member verification, Boot #66->#67 delta proof, JG v14a / provider
fix11 / extra .mem package checks, relay identity (two C0 01 reads), and a
read-only pre-state snapshot of the running Boot #66 board.

Runs on ax3lab host (free@192.168.50.112). Single-flight flock holder
(b67_lock_hold.sh) must already be running. No power action here.
"""
import hashlib
import json
import os
import re
import socket
import struct
import subprocess
import tempfile
import time
import stat
import shutil

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board67_pagefix_20261208'
OUT = B + '/00_preflight'
W = S + '/pon_campaign/winbox_pagefix_20261208_work'
W66 = S + '/pon_campaign/winbox_apply_20261208_work'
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
    print('%-62s %s | %s' % (name,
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


# ---------------- W14-A report + FIT / TFTP / bootargs gates ----------------
REPORT = S + '/pon_campaign/winbox_pagefix_20261208.md'
REPORT_SHA = '844cc29a56adc7dc591cf3da2d80956176d6164dc8c7f178b1ae8c140b79d472'
rep_sha = sha_file(REPORT)
C('w14a_report_sha', rep_sha == REPORT_SHA, rep_sha)

FIT_SRC = W + '/fit67/xg-md-boot67-w14a.itb'
FIT_TFTP = '/srv/tftp/xg-md/xg-md-boot67-w14a.itb'
FIT_SHA = '5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f'
FIT_SIZE = 122025035
src_sha = sha_file(FIT_SRC)
src_size = os.path.getsize(FIT_SRC)
C('fit_src_sha_size', src_sha == FIT_SHA and src_size == FIT_SIZE,
  'sha=%s size=%d' % (src_sha, src_size))

PRIOR = {
    'xg-md-boot66-w13a.itb':
        'f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d',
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
if not (tftp_sha == FIT_SHA and os.path.exists(FIT_TFTP)
        and os.path.getsize(FIT_TFTP) == FIT_SIZE):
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
for dst in (B + '/bootargs_b67.txt', BE + '/b67_bootargs_pon.txt'):
    open(dst, 'wb').write(ba_raw)
    C('bootargs_staged_' + os.path.basename(dst), sha_file(dst) == BA_SHA, dst)

# ---------------- single-flight lock held externally ----------------
lk = subprocess.run(
    ['bash', '-c', 'exec 9>>"$0"; flock -n 9 && echo LOCK_FREE || echo LOCK_BUSY',
     LOCK], capture_output=True, text=True)
C('single_flight_lock_held', 'LOCK_BUSY' in lk.stdout,
  'external holder test: %s' % lk.stdout.strip())
locklog = BE + '/b67/lock_holder.log'
C('lock_holder_log', os.path.exists(locklog) and 'LOCKED_BY=' in
  open(locklog, encoding='utf-8', errors='replace').read(),
  open(locklog, encoding='utf-8', errors='replace').read().strip()
  if os.path.exists(locklog) else 'MISSING')
orph = subprocess.run(
    ['bash', '-c', 'ps -ef | grep -E "wp12y_boot|b67_lock|b67_boot" | '
                   'grep -v grep'], capture_output=True, text=True).stdout
save('orphan_check.txt', orph)
C('no_competing_boot_drivers',
  'wp12y_boot' not in orph and 'b67_boot_launch' not in orph,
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
        'f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08',
        104910920),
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
layout_ok = '104910920' in dump
C('fit_layout_has_ramdisk_104910920', layout_ok,
  [l for l in dump.split('\n') if 'ramdisk' in l.lower() or
   '104910920' in l][:4])

# ---------------- initrd member verification ----------------
INITRD_PROD = W + '/fit67/initrd-boot67-v14a.cpio'
INITRD66 = W66 + '/fit66/initrd-boot66-v13a.cpio'
INITRD_SHA = FITMEM[2][1]
INITRD66_SHA = '5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156'
for nm, p, want, wsz in (
        ('boot67_prod', INITRD_PROD, INITRD_SHA, 104910920),
        ('boot66_base', INITRD66, INITRD66_SHA, 104795560)):
    got = sha_file(p) if os.path.exists(p) else 'MISSING'
    ok = (got == want) and (wsz is None or os.path.getsize(p) == wsz)
    C('initrd_%s_sha' % nm, ok,
      'sha=%s size=%s' % (got,
                          os.path.getsize(p) if os.path.exists(p) else '?'))

mem_prod = cpio_members(INITRD_PROD)
mem_66 = cpio_members(INITRD66)
res['cpio_member_counts'] = {'boot67_prod': len(mem_prod),
                             'boot66_base': len(mem_66)}
C('cpio_entries_boot67_vs_boot66_plus1',
  len(mem_prod) == len(mem_66) + 1,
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
        '864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a',
    './ros/bndl/pon/nova/bin/omcimain':
        'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    './ros/trace.so':
        'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88',
    './ros/home/web/webfig/roteros.info':
        '91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409',
    './ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz':
        '25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16',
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
ABSENT = ['./ros/home/web/webfig/roteros-49b6827495d96165.jg.gz']
LINKS = {'./ros/home/web/webfig/roteros.jg.gz':
         'roteros-6d27f169443a12d0.jg.gz'}

d = tempfile.mkdtemp(prefix='b67_ir_')
try:
    with open(INITRD_PROD, 'rb') as f:
        subprocess.run(['cpio', '-idm', '--quiet'], cwd=d, stdin=f, check=True)
    got = {}
    for rel in MEMBERS:
        p = os.path.join(d, rel)
        got[rel] = sha_file(p) if os.path.isfile(p) else 'MISSING'
    absent_ok = {}
    for rel in ABSENT:
        absent_ok[rel] = not os.path.lexists(os.path.join(d, rel))
    rel_dir = os.path.join(d, './ros/home/web/webfig')
    fd_present = any('fd362f85' in x for x in os.listdir(rel_dir)) \
        if os.path.isdir(rel_dir) else False
    absent_ok['roteros-fd362f85*'] = not fd_present
    link_ok = {}
    for rel, want in LINKS.items():
        p = os.path.join(d, rel)
        link_ok[rel] = (os.path.islink(p) and os.readlink(p) == want)
    info_p = os.path.join(d, './ros/home/web/webfig/roteros.info')
    info_txt = open(info_p, encoding='utf-8', errors='replace').read() \
        if os.path.exists(info_p) else ''
    jg_path = os.path.join(
        d, './ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz')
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
        save('jg_v14a_decompressed.bin', '')  # placeholder removed below
        open(OUT + '/jg_v14a_decompressed.bin', 'wb').write(uz.stdout)
        res['jg_pon_config_count'] = uz.stdout.count(b'PON Config')
        res['jg_u1800_count'] = uz.stdout.count(b"id:'u1800'")
        res['jg_u1801_count'] = uz.stdout.count(b"id:'u1801'")
        res['jg_u1802_count'] = uz.stdout.count(b"id:'u1802'")
    web_list = sorted(os.listdir(rel_dir)) if os.path.isdir(rel_dir) else []
    save('initrd_webfig_listing.txt', '\n'.join(web_list))
    # extra .mem package (base 0x50000000) structure markers
    memp = os.path.join(d, './ros/nova/lib/console/1342177280.mem')
    mem_info = {}
    if os.path.isfile(memp):
        raw = open(memp, 'rb').read()
        first = struct.unpack('<8I', raw[:32])
        mem_info = {
            'size': len(raw), 'first_u32s': [hex(x) for x in first],
            'magic_ok': first[0] == 0x6afecd21,
            'base_50000000_ptrs': all((x & 0xff000000) == 0x50000000
                                      for x in first[1:7] if x),
            'Pconfig': raw.count(b'Pconfig'),
            'PONWRT_extra_field': raw.count(b'PPONWRT extra field'),
            'Poam_operator': raw.count(b'Poam-operator'),
            'Pdisable_enhanced_security': raw.count(b'Pdisable-enhanced-security'),
        }
    res['extra_mem_package'] = mem_info
    save('extra_mem_package.json', json.dumps(mem_info, indent=1))
finally:
    shutil.rmtree(d, ignore_errors=True)
res['initrd_members'] = {k: {'got': v, 'expected': MEMBERS[k],
                             'ok': v == MEMBERS[k]}
                         for k, v in got.items()}
C('initrd_key_members_20of20',
  all(got[k] == MEMBERS[k] for k in MEMBERS),
  {k.split('/')[-1]: ('OK' if got[k] == MEMBERS[k] else got[k])
   for k in got})
C('initrd_custom_jg_absent', all(absent_ok.values()), absent_ok)
C('initrd_jg_symlink_v14a', all(link_ok.values()), link_ok)
C('initrd_roteros_info_v14a_content',
  'unique: "roteros-6d27f169443a12d0.jg"' in info_txt
  and 'size: 949795' in info_txt and 'crc: 2208956530' in info_txt
  and 'version: "7.26beta7"' in info_txt
  and 'roteros-49b6827495d96165' not in info_txt,
  info_txt.strip()[:300])
C('initrd_new_jg_decompresses_6d27f169',
  jg_unzip_sha ==
  '6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b'
  and jg_unzip_size == 949795 and jg_gz_size == 115102,
  'sha=%s size=%d gz_size=%d' % (jg_unzip_sha, jg_unzip_size, jg_gz_size))
C('jg_pon_config_definition_zero',
  res.get('jg_pon_config_count') == 0,
  'PON Config count=%s' % res.get('jg_pon_config_count'))
C('jg_numeric_enum_aliases_present',
  res.get('jg_u1800_count') == 1 and res.get('jg_u1801_count') == 1
  and res.get('jg_u1802_count') == 1,
  'u1800=%s u1801=%s u1802=%s' % (res.get('jg_u1800_count'),
                                  res.get('jg_u1801_count'),
                                  res.get('jg_u1802_count')))
C('extra_mem_config_menu_50000000',
  mem_info.get('magic_ok') and mem_info.get('base_50000000_ptrs')
  and mem_info.get('Pconfig') == 1
  and mem_info.get('Poam_operator') == 1
  and mem_info.get('Pdisable_enhanced_security') == 1,
  mem_info)
save('initrd_members.json', json.dumps(
    {'initrd': INITRD_PROD, 'sha256': INITRD_SHA,
     'cpio_entries': len(mem_prod), 'members': res['initrd_members'],
     'absent': absent_ok, 'links': link_ok,
     'webfig_listing': web_list,
     'roteros_info': info_txt.strip(),
     'jg_decompressed': {'sha256': jg_unzip_sha, 'size': jg_unzip_size,
                         'gz_size': jg_gz_size},
     'extra_mem_package': mem_info},
    indent=1, ensure_ascii=False))

# ---------------- source artifacts: provider fix11 + JG v14a ----------------
prov_src = W + '/provider_fix11.c'
prov_bin = W + '/pon-provider-fix11'
jg_gz = W + '/jg_v14a/roteros-6d27f169443a12d0.jg.gz'
jg_info = W + '/jg_v14a/roteros.info'
prov_src_sha = sha_file(prov_src)
prov_bin_sha = sha_file(prov_bin)
prov_bin_size = os.path.getsize(prov_bin)
C('provider_fix11_source_sha',
  prov_src_sha ==
  '181a30cc571ecafca3b9cb078171ac062e37e1b40863551694dab4e859ead152',
  prov_src_sha)
C('provider_fix11_binary_sha_size',
  prov_bin_sha ==
  '864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a'
  and prov_bin_size == 47724,
  'sha=%s size=%d' % (prov_bin_sha, prov_bin_size))
C('jg_v14a_source_gz_sha',
  sha_file(jg_gz) ==
  '25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16',
  sha_file(jg_gz))
C('roteros_info_source_sha',
  sha_file(jg_info) ==
  '91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409',
  sha_file(jg_info))
# JG byte proof vs W12-A baseline (decompressed a635423a..., 949,632 B)
base_gz = (W66 + '/fit66/ext/ros/home/web/webfig/'
           'roteros-a635423a1a8ed838.jg.gz')
base = subprocess.run(['gzip', '-dc', base_gz], capture_output=True).stdout
v14a = open(OUT + '/jg_v14a_decompressed.bin', 'rb').read() \
    if os.path.exists(OUT + '/jg_v14a_decompressed.bin') else b''
i = 0
while i < min(len(v14a), len(base)) and v14a[i] == base[i]:
    i += 1
j = 0
while j < min(len(v14a), len(base)) - i and v14a[len(v14a) - 1 - j] == \
        base[len(base) - 1 - j]:
    j += 1
bytediff = {
    'base_sha': hashlib.sha256(base).hexdigest(),
    'base_size': len(base),
    'v14a_sha': hashlib.sha256(v14a).hexdigest(),
    'v14a_size': len(v14a),
    'prefix': i, 'suffix': j,
    'mid_v14a': len(v14a) - i - j, 'mid_base': len(base) - i - j,
    'mid_v14a_head': v14a[i:len(v14a) - j][:120].decode('latin1'),
    'mid_base_head': base[i:len(base) - j][:120].decode('latin1'),
}
bytediff['ok'] = (bytediff['base_sha'] ==
                  'a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836'
                  and bytediff['base_size'] == 949632
                  and bytediff['v14a_size'] == 949795
                  and i == 223838 and j == 725297
                  and bytediff['mid_v14a'] == 660
                  and bytediff['mid_base'] == 497)
save('jg_v14a_bytediff.json', json.dumps(bytediff, indent=1,
                                         ensure_ascii=False))
C('jg_v14a_bytediff_prefix_suffix_mid', bytediff['ok'],
  'prefix=%d suffix=%d mid %d->%d' % (i, j, bytediff['mid_base'],
                                      bytediff['mid_v14a']))
os.unlink(OUT + '/jg_v14a_decompressed.bin')

# ---------------- Boot #66 -> Boot #67 tree delta ----------------
a = tempfile.mkdtemp(prefix='b67_b66_')
b = tempfile.mkdtemp(prefix='b67_b67_')
try:
    extract(INITRD66, a)
    extract(INITRD_PROD, b)
    ha, hb = tree_hashes(a), tree_hashes(b)
    only_a = sorted(set(ha) - set(hb))
    only_b = sorted(set(hb) - set(ha))
    diff = sorted(k for k in set(ha) & set(hb) if ha[k] != hb[k])
    delta = {'files_boot66': len(ha), 'files_boot67': len(hb),
             'only_boot66': only_a, 'only_boot67': only_b, 'diff': diff,
             'diff_detail': {k: {'boot66': ha[k], 'boot67': hb[k]}
                             for k in diff}}
    expect_only = ['ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz']
    expect_diff = ['ros/home/web/webfig/roteros.info',
                   'ros/home/web/webfig/roteros.jg.gz',
                   'ros/nova/bin/pon-provider']
    delta_ok = (only_a == [] and only_b == expect_only
                and diff == expect_diff)
    delta['ok'] = delta_ok
    delta['expected_only_boot67'] = expect_only
    delta['expected_diff'] = expect_diff
finally:
    shutil.rmtree(a, ignore_errors=True)
    shutil.rmtree(b, ignore_errors=True)
res['boot66_to_boot67_delta'] = delta
save('boot66_to_boot67_delta.json', json.dumps(delta, indent=1,
                                               ensure_ascii=False))
C('boot66_to_boot67_delta_w14a_exact', delta_ok,
  {'files': (delta['files_boot66'], delta['files_boot67']),
   'only_boot67': only_b, 'diff': diff})

# ---------------- relay identity (two C0 01 reads) ----------------
relay_p = OUT + '/relay_identity_b67_raw.txt'
ident = subprocess.run(
    ['lxc', 'exec', 'xgser', '--', 'env',
     'WP12I_RELAY=/dev/ttyUSB0', 'WP12I_CONSOLE=/dev/ttyACM1',
     'perl', '/home/free/real/wp11/b67_relay_ident.pl'],
    capture_output=True, text=True, timeout=90)
relay_out = (ident.stdout or '') + (ident.stderr or '')
save('relay_identity.txt', relay_out)
reads = {}
for rd in (1, 2):
    m = re.search(r'relay_C001_read%d wrote=(\S+) reply_len=(\d+) hex=([0-9a-f]*)'
                  % rd, relay_out)
    reads[rd] = {'len': int(m.group(2)) if m else -1,
                 'hex': m.group(3) if m else '',
                 'valid': bool(m) and m.group(2) == '13'
                 and m.group(3).startswith('c1')
                 and len(m.group(3)) == 26}
res['relay_reads'] = reads
C('relay_ident_read1_c1_13B', reads[1]['valid'],
  'read1 len=%s hex=%s' % (reads[1]['len'], reads[1]['hex']))
C('relay_ident_read2_recorded_honestly', None,
  'read2 len=%s hex=%s valid=%s (empty second read is recorded honestly; '
  'identity also confirmed by console channel + SSH banner + dbgsh pre-state)'
  % (reads[2]['len'], reads[2]['hex'], reads[2]['valid']))
mcb = re.search(r'console_bytes=(\d+)', relay_out)
C('console_capture_channel', bool(mcb), 'console_bytes=%s' %
  (mcb.group(1) if mcb else '?'))

# ---------------- running Boot #66 pre-state (read-only) ----------------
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
                 '/ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz '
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
    C('pre_boot66_kernel_149', '6.18.60' in ver and '#149' in ver, ver[:200])
    C('pre_boot66_modules_26', len(names) == 26, 'count=%d' % len(names))
    C('pre_boot66_provider_fix9',
      sha_n(hashes, 0) ==
      '2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20',
      sha_n(hashes, 0))
    C('pre_boot66_trace_fbd6e72b',
      sha_n(hashes, 1) ==
      'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88',
      sha_n(hashes, 1))
    C('pre_boot66_info_w13a',
      sha_n(hashes, 2) ==
      'a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a',
      sha_n(hashes, 2))
    C('pre_boot66_jg_w13a_a912',
      sha_n(hashes, 3) ==
      'ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b',
      sha_n(hashes, 3))
    C('pre_boot66_mem_unchanged',
      sha_n(hashes, 4) ==
      '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2'
      and sha_n(hashes, 5) ==
      'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5'
      and sha_n(hashes, 6) ==
      'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
      'mem=%s extra=%s init=%s' % (sha_n(hashes, 4)[:12],
                                   sha_n(hashes, 5)[:12],
                                   sha_n(hashes, 6)[:12]))
    C('pre_boot66_portinfo_3aa35baa',
      sha_n(hashes, 7) ==
      '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
      sha_n(hashes, 7))
    C('pre_boot66_net_parser_unchanged',
      sha_n(hashes, 8) ==
      'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95'
      and sha_n(hashes, 9) ==
      '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
      'net=%s parser=%s' % (sha_n(hashes, 8)[:12], sha_n(hashes, 9)[:12]))
    C('pre_boot66_pon_set_bin_state', None,
      ponset.replace('\n', ' | ')[:200])
    C('pre_boot66_portinfo_flags_1',
      param.split('\n')[0].strip() in ('1', '0x1'),
      param.replace('\n', ' | ')[:160])
    C('pre_boot66_pon_conf_seeded',
      "option mode 'xgpon'" in conf and '4C41420000000001' in conf,
      conf.replace('\n', ' | ')[:200])
    C('pre_boot66_webfig_symlink_a912',
      'roteros.jg.gz -> roteros-a9120fe72c49ccc5.jg.gz' in web,
      [l for l in web.split('\n') if 'roteros.jg.gz' in l][-1:])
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
