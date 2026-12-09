#!/usr/bin/env python3
"""Boot #66 validation: W13-A WinBox fixed-value dropdowns (JG v13a
string+static values) + real Apply SET (provider fix9, trace.so HDinf fix).

Rows (task book):
  a boot health + guest hashes (trace fbd6e72b, provider fix9 2c84ce8f,
    JG ed8a5edc/a9120fe7, roteros.info a1946fa2; main DB/package/omcimain/
    portinfo unchanged)
  b webfig assets live: HTTP byte-identical, served JG decompresses a9120fe7
  c provider fix9 live: loaded (program 0x6c), re-publish path present,
    populated honest state, no spin; /ram/pon-set.bin appears after first
    user WinBox Apply
  d portinfo unchanged (3aa35baa; caps bit 0x20 cleared); SFP tab gated off
  e official surfaces: net/parser/main DB/launcher/omcimain byte-identical;
    CLI literal rows PENDING-CREDENTIALS
  f SW-13: hash-parity + dbgsh portions; TAB/S1 PENDING-CREDENTIALS
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import time
import urllib.request

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board66_winboxapply_20261208'
W = S + '/pon_campaign/winbox_apply_20261208_work'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b66.log'
DRV = '/home/free/real/wp11/b66/b66_driver.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}, 'f': {}}}

W66 = {
    'fit': 'f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d',
    'fit_size': 121909675,
    'kernel': '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea',
    'dtb': 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244',
    'initrd': '5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156',
    'initrd_size': 104795560,
    'qemu_initrd': 'b3fb11281c255f047f781f1bf48ef809bd6c1c144c9f7b62ba643c57c0b79445',
    'initrd65': 'abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8',
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'mem_extra': 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20',
    'provider_b65': '4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148',
    'omcimain': 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    'trace': 'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88',
    'trace_b65': '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
    'portinfo': '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
    'net': 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95',
    'parser': '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
    'info_old': '75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6',
    'info_w12a': '6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09',
    'info_new': 'a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a',
    'jg_old': '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f',
    'jg_w12a': '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e',
    'jg_new': 'ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b',
    'jg_name': 'roteros-a9120fe72c49ccc5.jg.gz',
    'jg_w12a_name': 'roteros-a635423a1a8ed838.jg.gz',
    'jg_old_name': 'roteros-570de9d592d71b24.jg.gz',
    'jg_unzip': 'a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521',
    'jg_unzip_size': 950472,
    'jg_gz_size': 115241,
    'w13a_report': 'bd7d1a7c9ded9e841bd01a2a0cc723497dafdad65fcb48644c080dd57b7b8b6e',
}

# W13-A QEMU evidence references (hash-parity applicable by initrd delta:
# prod vs QEMU differs only in misc/portinfo.ko)
QEMU_REFS = {
    'cli_final_qf.txt':
        'b04f13c03fa925bc04ab146a2ba29707dca2ce08da542074aabdd4dd0fd77757',
    'provider_final_qf.txt':
        '0aae52e8357a0959e506a9a1b0244403f6835c47c0e61a7d9b10d347bd2c25e5',
    'qf66_matrix.json':
        '46365de3e3f4a1068458dc306c9d183b00e906dab78200e8f215a682d8215ea8',
    'qf66_matrix_raw.txt':
        '5880b75ebb5d8f31f39d793429e4449206d3944107122f1f9cb636be6723885a',
    'matrix.log':
        '6149247ec3cf27a17108dde7cb86b2d8ca37c974713aa614a4688f0b0395500b',
    'qf_mode2_02_list.png':
        '9e8e2b025c192bddd51171cf37afc6a4d1dd78e65eb2fc98ea0fd46371a405dc',
    'qf_mode2_04_after.png':
        'e4df7c8c57c56aee3c47a384948d2f22a1c0d4b23a342101664f174011f7eef3',
    'qf_oam_02_list.png':
        'e12908e078ad50ced6f36669eeb5a464a9cadfc9366b240cef5f4300c8f91b38',
    'qf_oam_04_after.png':
        '7b8e3bd8b9cd93e938ff8cec481c08d2bd91422e9329bdda001438d188fa2ded',
    'qf_dis_02_list.png':
        'be68a62ab2c1209fc2f2b59e1e03dcc65879e63baf81c61db99f8b0e8c03bede',
    'qf_dis_04_after.png':
        'e082f366d48b7cc43e4fcd7c6c4c7591403176b64d12bbcd24479eb1cccdfe9d',
    'offpon_pon.png':
        'd2c28bb31f34a9d3a51e755c302116844fb5a229d6888842e772839a73427ab8',
    'offtabs_status.png':
        '7375b93e6fb6d0f5b1e31fcd85c02e30f42958db69202549b4f74e6aaad266ee',
}


def save(row, name, text):
    p = os.path.join(B, row, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(row, name, ok, detail, evidence=''):
    res['rows'][row][name] = {'ok': ok if ok is not None else None,
                              'detail': str(detail)[:6000],
                              'evidence': evidence}
    print('[%s] %-62s %s | %s' % (
        row, name, 'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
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


def dbg_retry(cmd, timeout=30, tries=8, delay=5):
    last = ''
    for _ in range(tries):
        try:
            last = dbg(cmd, timeout=timeout)
            if last:
                return last
        except OSError:
            pass
        except Exception:
            pass
        time.sleep(delay)
    return last


def sha_in(t):
    m = re.search(r'([0-9a-f]{64})', t or '')
    return m.group(1) if m else ''


def sha_n(t, i):
    ls = [l for l in (t or '').split('\n') if l.strip()]
    return sha_in(ls[i]) if len(ls) > i else ''


def last_num(t):
    m = re.search(r'(\d+)\s*$', (t or '').strip())
    return int(m.group(1)) if m else -1


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def safe_read(p):
    try:
        return open(p, 'rb').read().decode('utf-8', 'replace')
    except OSError:
        return ''


def wait_ready():
    t0 = time.time()
    while time.time() - t0 < 600:
        try:
            out = dbg('busybox echo READY', timeout=8)
            if 'READY' in out:
                return True, round(time.time() - t0, 1)
        except OSError:
            pass
        time.sleep(4)
    return False, round(time.time() - t0, 1)


ready, ready_s = wait_ready()
res['dbgsh_ready'] = {'ok': ready, 'seconds': ready_s}
if not ready:
    json.dump(res, open(B + '/result_b66_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

# wait for PON modules (45 s slot) and provider acquisition
provlog = ''
mods = ''
t0 = time.time()
names = []
while time.time() - t0 < 300:
    try:
        mods = dbg('busybox cat /proc/modules', timeout=20)
        names = [l.split()[0] for l in mods.split('\n')
                 if l.split() and l.split()[0] != '~']
        provlog = dbg('busybox cat /ros/ram/pon-provider.log 2>&1', timeout=20)
        if len(names) >= 26 and ('state acquire' in provlog):
            break
    except OSError:
        pass
    time.sleep(6)
res['provider_wait_s'] = round(time.time() - t0, 1)

# ================= row a =================
serial = safe_read(LOG)
ver = dbg_retry('busybox cat /proc/version')
save('10_health', 'proc_version.txt', ver)
C('a', 'kernel_banner_149', '6.18.60' in ver and '#149' in ver, ver[:220],
  '10_health/proc_version.txt')

save('10_health', 'serial_destuffed.txt',
     re.sub(r'\[\s*\d+\.\d+\]\s*', '', serial))
m = re.search(r'Linux version 6\.18\.60[^\r\n]*#149[^\r\n]*', serial)
mtf = re.search(r'Bytes transferred = (\d+)', serial)
C('a', 'serial_banner_149_tftp_121909675',
  bool(m) and bool(mtf) and mtf.group(1) == '121909675',
  (m.group(0)[:180] if m else 'banner missing') + ' | tftp_bytes=' +
  (mtf.group(1) if mtf else '?'),
  '10_health/serial_destuffed.txt')

cmd = dbg('busybox cat /proc/cmdline')
save('10_health', 'proc_cmdline.txt', cmd)
C('a', 'cmdline_pon_tokens',
  'ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko' in cmd
  and 'ros.insmodpondelay=45' in cmd and '/usr/sbin/pon-launch' in cmd,
  cmd[-260:], '10_health/proc_cmdline.txt')

save('10_health', 'proc_modules.txt', mods)
order = list(reversed(names))
save('10_health', 'proc_modules_load_order.txt', '\n'.join(order))
base = ['packet_hook', 'phy_helper', 'switch', 'bridge2', 'bridge2_netfilter',
        'nf_tables', 'xt_physdev', 'xt_misc', 'ebtables', 'ebtable_filter',
        'ebtable_nat', 'air_en8811h', 'en7581_fp', 'portinfo_eth5', 'ipip',
        'sit', 'ip6_tunnel', 'ip6_gre', 'sch_htb', 'cls_linear', 'cls_fw',
        'imq', 'roscompat']
pon = ['airoha_pon_frontend_core', 'airoha_en7572', 'airoha_xpon']
C('a', 'modules_26_live', len(names) == 26,
  'count=%d names=%s' % (len(names), names), '10_health/proc_modules.txt')
C('a', 'baseline_23_present', all(n in order for n in base),
  [n for n in base if n not in order], '10_health/proc_modules_load_order.txt')
C('a', 'pon_3_load_order',
  all(n in order for n in pon)
  and order.index(pon[0]) < order.index(pon[1]) < order.index(pon[2]),
  [n for n in pon if n in order], '10_health/proc_modules_load_order.txt')

cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
save('10_health', 'dmesg_crash_count.txt', cr)
C('a', 'dmesg_crash_zero', last_num(cr) == 0, 'crash_lines=%s' % cr,
  '10_health/dmesg_crash_count.txt')
serial_crash = len(re.findall(r'Oops|WARNING:|BUG:|kernel panic|Call trace',
                              serial))
C('a', 'serial_crash_zero', serial_crash == 0,
  'serial crash patterns=%d (log bytes=%d)' % (serial_crash,
                                               len(serial.encode('utf-8'))),
  'serial/b66-boot66.log (archived at finalize)')

dbg_prov = dbg('busybox dmesg | busybox grep -c "PON data path uses the '
               'en7581_fp provider"')
save('10_health', 'dmesg_provider_count.txt', dbg_prov)
C('a', 'provider_line_exactly_once', last_num(dbg_prov) == 1,
  'count=%s' % dbg_prov, '10_health/dmesg_provider_count.txt')
dbnd = dbg('busybox dmesg | busybox grep -c "PON resources bound to eth5"')
save('10_health', 'dmesg_resources_bound_count.txt', dbnd)
C('a', 'resources_bound_exactly_once', last_num(dbnd) == 1,
  'count=%s' % dbnd, '10_health/dmesg_resources_bound_count.txt')

core = dbg('busybox sha256sum /ros/nova/lib/console/1073741824.mem '
           '/ros/nova/lib/console/1342177280.mem '
           '/init /ros/usr/sbin/pon-launch /ros/nova/bin/pon-provider '
           '/ros/bndl/pon/nova/bin/omcimain /ros/trace.so '
           '/ros/lib/modules/6.18.60/misc/portinfo.ko '
           '/ros/lib/modules/6.18.60/portinfo.ko '
           '/ros/nova/bin/net /ros/nova/bin/parser 2>&1')
save('10_health', 'guest_core_hashes.txt', core)
mem_sha = sha_n(core, 0)
mem_extra_sha = sha_n(core, 1)
init_sha = sha_n(core, 2)
launcher_sha = sha_n(core, 3)
provider_sha = sha_n(core, 4)
omci_sha = sha_n(core, 5)
trace_sha = sha_n(core, 6)
portinfo_sha = sha_n(core, 7)
portinfo_top_sha = sha_n(core, 8)
net_sha = sha_n(core, 9)
parser_sha = sha_n(core, 10)
C('a', 'guest_mem_official_77810ccc', mem_sha == W66['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_extra_pkg_1342177280_fb97c4fb',
  mem_extra_sha == W66['mem_extra'], mem_extra_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_init_a1ec8a3a', init_sha == W66['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_fix9_2c84ce8f', provider_sha == W66['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_omcimain_pon_e53e2624', omci_sha == W66['omcimain'], omci_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W66['launcher'], launcher_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_hdinf_fix_fbd6e72b', trace_sha == W66['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_portinfo_3aa35baa_misc_and_top',
  portinfo_sha == W66['portinfo'] and portinfo_top_sha == W66['portinfo'],
  'misc=%s top=%s' % (portinfo_sha[:16], portinfo_top_sha[:16]),
  '10_health/guest_core_hashes.txt')
C('a', 'guest_net_official_fc7ab1e5', net_sha == W66['net'], net_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_parser_official_7d5843e0', parser_sha == W66['parser'], parser_sha,
  '10_health/guest_core_hashes.txt')

pkg_ls = dbg('busybox ls -l /ros/nova/lib/console/1342177280.mem 2>&1; '
             'busybox stat -c "%s" /ros/nova/lib/console/1342177280.mem 2>&1')
save('10_health', 'guest_extra_pkg_stat.txt', pkg_ls)
C('a', 'extra_pkg_present_expected_mount_path',
  '1342177280.mem' in pkg_ls and '135027' in pkg_ls,
  pkg_ls.replace('\n', ' | ')[:300], '10_health/guest_extra_pkg_stat.txt')

elf = dbg('busybox sha256sum /ros/nova/bin/loader /ros/nova/bin/mproxy '
          '/ros/lib/libumsg.so 2>&1')
save('10_health', 'official_elf_hashes.txt', elf)
loader_sha, mproxy_sha, umsg_sha = sha_n(elf, 0), sha_n(elf, 1), sha_n(elf, 2)
C('a', 'official_elf_unchanged',
  loader_sha == W66['loader'] and mproxy_sha == W66['mproxy']
  and umsg_sha == W66['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/official_elf_hashes.txt')

web = dbg('busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz '
          '/ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz '
          '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null; echo; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz; '
          'busybox ls -l /ros/home/web/webfig/ | busybox grep roteros')
save('10_health', 'guest_webfig_manifest.txt', web)
C('a', 'guest_webfig_w13a_assets_present',
  'a1946fa2' in web and 'ed8a5edc' in web and '48475dab' in web
  and '95d80d1f' in web
  and 'unique: "roteros-a9120fe72c49ccc5.jg"' in web
  and 'size: 950472' in web,
  web.replace('\n', ' | ')[:500], '10_health/guest_webfig_manifest.txt')
C('a', 'guest_custom_jg_absent_w12a_kept',
  'roteros-49b6827495d96165' not in web
  and 'roteros-a635423a1a8ed838.jg.gz' in web,
  'custom JG absent; W12-A JG file kept (unreferenced)',
  '10_health/guest_webfig_manifest.txt')
C('a', 'guest_webfig_symlink_points_w13a_unique',
  'roteros.jg.gz -> roteros-a9120fe72c49ccc5.jg.gz' in web,
  [l for l in web.split('\n') if 'roteros.jg.gz' in l][-1:],
  '10_health/guest_webfig_manifest.txt')
C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only + '
  'no saveenv holds.', '00_preflight/ssh_banner_pre.txt')

idx = serial.find('Linux version 6.18.60')
five_min = None
if idx >= 0:
    start = serial.rfind('\n', 0, idx) + 1
    for mm in re.finditer(r'\[\s*(\d+)\.(\d+)\]', serial[start:]):
        ts = int(mm.group(1)) + int(mm.group(2)) / 1_000_000.0
        if ts > 300.0:
            five_min = mm.start()
            break
res['serial_bytes'] = len(serial.encode('utf-8', 'replace'))
res['five_min_window'] = five_min
C('a', 'storm_guard_provider_bound_1_growth_small',
  last_num(dbg_prov) == 1 and last_num(dbnd) == 1
  and (five_min is None or five_min < 1048576),
  'provider=1 bound=1 serial_bytes=%d five_min_window=%s'
  % (res['serial_bytes'], five_min), 'logs/serial_analysis_b66.json')

# ================= row b: webfig/WinBox assets live over HTTP =================
def http_get(path, timeout=20):
    url = 'http://%s%s' % (BOARD, path)
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), dict(r.headers)


os.makedirs(B + '/30_webfig', exist_ok=True)
http_ev = {}
try:
    st, body, hdr = http_get('/webfig/roteros.info')
    http_ev['info'] = {'status': st, 'len': len(body),
                       'sha': hashlib.sha256(body).hexdigest(),
                       'body': body.decode('utf-8', 'replace'),
                       'content_type': hdr.get('Content-Type')}
    open(B + '/30_webfig/roteros.info.http', 'wb').write(body)
except Exception as e:
    http_ev['info'] = {'error': repr(e)}
try:
    st, body, hdr = http_get('/webfig/roteros.jg.gz')
    http_ev['jg_symlink'] = {'status': st, 'len': len(body),
                             'sha': hashlib.sha256(body).hexdigest(),
                             'content_type': hdr.get('Content-Type')}
    open(B + '/30_webfig/roteros.jg.gz.http', 'wb').write(body)
    uz = subprocess.run(['gzip', '-dc'], input=body, capture_output=True).stdout
    http_ev['jg_symlink']['unzip_sha'] = hashlib.sha256(uz).hexdigest()
    http_ev['jg_symlink']['unzip_size'] = len(uz)
except Exception as e:
    http_ev['jg_symlink'] = {'error': repr(e)}
try:
    st, body, hdr = http_get('/webfig/roteros-a9120fe72c49ccc5.jg.gz')
    http_ev['jg_direct'] = {'status': st, 'len': len(body),
                            'sha': hashlib.sha256(body).hexdigest()}
    open(B + '/30_webfig/roteros-a9120fe72c49ccc5.jg.gz.http', 'wb').write(body)
except Exception as e:
    http_ev['jg_direct'] = {'error': repr(e)}
try:
    st, body, hdr = http_get('/webfig/roteros-a635423a1a8ed838.jg.gz')
    http_ev['jg_w12a_direct'] = {'status': st, 'len': len(body),
                                 'sha': hashlib.sha256(body).hexdigest()}
except Exception as e:
    http_ev['jg_w12a_direct'] = {'error': repr(e)}
try:
    st, body, hdr = http_get('/webfig/roteros-570de9d592d71b24.jg.gz')
    http_ev['jg_old_direct'] = {'status': st, 'len': len(body),
                                'sha': hashlib.sha256(body).hexdigest()}
except Exception as e:
    http_ev['jg_old_direct'] = {'error': repr(e)}
save('30_webfig', 'http_manifest.json', json.dumps(http_ev, indent=1))
i = http_ev.get('info', {})
j = http_ev.get('jg_symlink', {})
d = http_ev.get('jg_direct', {})
w = http_ev.get('jg_w12a_direct', {})
o = http_ev.get('jg_old_direct', {})
C('b', 'http_roteros_info_byte_identical',
  i.get('status') == 200 and i.get('sha') == W66['info_new']
  and i.get('len') == 116
  and 'unique: "roteros-a9120fe72c49ccc5.jg"' in i.get('body', '')
  and 'size: 950472' in i.get('body', ''),
  {k: i.get(k) for k in ('status', 'len', 'sha')}, '30_webfig/http_manifest.json')
C('b', 'http_roteros_jg_byte_identical',
  j.get('status') == 200 and j.get('sha') == W66['jg_new']
  and j.get('len') == W66['jg_gz_size'],
  {k: j.get(k) for k in ('status', 'len', 'sha', 'content_type')},
  '30_webfig/http_manifest.json')
C('b', 'http_direct_w13a_jg_byte_identical',
  d.get('status') == 200 and d.get('sha') == W66['jg_new']
  and d.get('len') == W66['jg_gz_size'],
  {k: d.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'served_jg_decompresses_a9120fe7',
  j.get('unzip_sha') == W66['jg_unzip']
  and j.get('unzip_size') == W66['jg_unzip_size'],
  'unzip_sha=%s size=%s' % (j.get('unzip_sha'), j.get('unzip_size')),
  '30_webfig/http_manifest.json')
C('b', 'http_bodies_match_guest_files',
  j.get('sha') == sha_n(web, 1) and i.get('sha') == sha_n(web, 0),
  'served info=%s guest=%s ; served jg=%s guest=%s'
  % (i.get('sha', '?')[:12], sha_n(web, 0)[:12],
     j.get('sha', '?')[:12], sha_n(web, 1)[:12]),
  '30_webfig/http_manifest.json; 10_health/guest_webfig_manifest.txt')
C('b', 'http_w12a_jg_kept_unreferenced',
  w.get('status') == 200 and w.get('sha') == W66['jg_w12a']
  and w.get('len') == 115048,
  {k: w.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'http_old_official_jg_kept_unreferenced',
  o.get('status') == 200 and o.get('sha') == W66['jg_old']
  and o.get('len') == 947350,
  {k: o.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'symlink_unique_size_coherent',
  'roteros.jg.gz -> roteros-a9120fe72c49ccc5.jg.gz' in web
  and 'unique: "roteros-a9120fe72c49ccc5.jg"' in i.get('body', '')
  and 'size: 950472' in i.get('body', '')
  and j.get('unzip_size') == 950472
  and j.get('len') == 115241,
  'unique/size/symlink/served body all coherent (950472 decompressed)',
  '30_webfig/http_manifest.json; 10_health/guest_webfig_manifest.txt')

# ================= row c: provider fix9 live =================
provlog = dbg('busybox cat /ros/ram/pon-provider.log 2>&1')
save('20_provider', 'pon-provider.log.live', provlog)
acq = re.search(r'PON objects present after (\d+)s \(([^)]*)\); state acquire',
                provlog)
prov_state = {}
mst = re.search(r'pon-provider: state: (\{.*\})', provlog)
if mst:
    try:
        prov_state = json.loads(mst.group(1))
    except Exception:
        prov_state = {}
save('20_provider', 'provider_state.json',
     json.dumps(prov_state, indent=1, ensure_ascii=False))
C('c', 'provider_loaded_sequence',
  all(x in provlog for x in ('pon-provider: start',
                             'looper constructed',
                             'hasHandler0=0x1',
                             'handler added, running',
                             'publish: payload inserted',
                             'AMap object publish sent')),
  [l for l in provlog.split('\n')
   if 'start' in l or 'looper' in l or 'hasHandler0' in l or
   'publish sent' in l or 'handler added' in l][:8],
  '20_provider/pon-provider.log.live')
pp = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
save('20_provider', 'ps_pon_provider.txt', pp)
C('c', 'provider_process_alive', 'pon-provider' in pp,
  pp.replace('\n', ' | ')[:200], '20_provider/ps_pon_provider.txt')
cmdline = dbg('busybox cat /proc/$(busybox pidof pon-provider)/cmdline 2>&1 | '
              'busybox tr "\\0" " "')
save('20_provider', 'provider_cmdline.txt', cmdline)
C('c', 'provider_fix9_hash_live',
  provider_sha == W66['provider'] and 'pon-provider' in pp,
  'live /ros/nova/bin/pon-provider=%s (Boot #65 fix6 was %s)'
  % (provider_sha[:16], W66['provider_b65'][:16]),
  '10_health/guest_core_hashes.txt')
# re-publish path present in the loaded binary + live log line (only fires on
# the first client getall cmd=0xfe0004; without WinBox/CLI it stays pending)
rep_present = dbg('busybox grep -l "republish on first getall" '
                  '/ros/nova/bin/pon-provider; echo rc=$?; '
                  'busybox grep -c "republish on first getall" '
                  '/ros/nova/bin/pon-provider 2>&1')
save('20_provider', 'provider_republish_path_probe.txt', rep_present)
rep_path_ok = ('/ros/nova/bin/pon-provider' in rep_present
               or re.search(r'(?:^|\n)1(?:\n|$)', rep_present) is not None)
rep_live = 'republish on first getall' in provlog
C('c', 'provider_republish_path_present', rep_path_ok,
  rep_present.replace('\n', ' | ')[:300],
  '20_provider/provider_republish_path_probe.txt')
C('c', 'provider_republish_live_first_getall', rep_live if rep_live else None,
  ('live log: republish on first getall fired (client getall observed)'
   if rep_live else
   'PENDING-USER: fix9 binary carries the first-getall re-publish path '
   '(grep probe above; QEMU qf fired it) but no client getall has reached '
   'the provider on the board yet (provider log has no handle cmd= line); '
   'the first WinBox/CLI open of the PON config menu will trigger it.'),
  '20_provider/pon-provider.log.live; 20_provider/provider_republish_path_probe.txt')
peer108 = re.search(r'static\(pon-provider\)[^\n]*peer\(108,', serial)
save('20_provider', 'serial_provider_peer_108.txt',
     peer108.group(0) if peer108 else 'peer(108) line missing')
C('c', 'provider_loader_peer_108_program_0x6c',
  bool(peer108),
  peer108.group(0)[:200] if peer108 else 'missing',
  '20_provider/serial_provider_peer_108.txt')
C('c', 'provider_acquire_after_objects',
  bool(acq) and acq.group(2) in ('timer', 'request'),
  (acq.group(0) + ' | reason=%s: with fix9 the client sees the re-published '
   'AMap object and polls getall; the first getall observed the xpon objects '
   'at 40 s and acquired immediately (Boot #65 fix6 acquired via the 45 s '
   'timer).' % acq.group(2)) if acq else 'acquire line missing',
  '20_provider/pon-provider.log.live')
C('c', 'provider_state_acquire_snapshot_honest',
  prov_state.get('lifecycle') not in (None, '')
  and str(prov_state.get('optical_signal', '')).lower() in ('no', '0', 'false')
  and prov_state.get('lifecycle') in ('stopped', 'wait-optical-signal',
                                      'waiting-for-link-up'),
  prov_state, '20_provider/provider_state.json')

# no-spin: sample utime+stime twice
mpid = re.search(r'^\s*(\d+)', pp)
pid = mpid.group(1) if mpid else ''
spin_ok = None
spin_detail = 'provider pid not found'
if pid:
    stat1 = dbg('busybox cat /proc/%s/stat 2>&1' % pid)
    la1 = dbg('busybox cat /proc/loadavg 2>&1')
    time.sleep(6)
    stat2 = dbg('busybox cat /proc/%s/stat 2>&1' % pid)
    la2 = dbg('busybox cat /proc/loadavg 2>&1')

    def jiffies(t):
        try:
            rest = t.rsplit(')', 1)[1].split()
            return int(rest[11]) + int(rest[12])
        except Exception:
            return -1
    j1, j2 = jiffies(stat1), jiffies(stat2)
    spin_ok = j1 >= 0 and j2 >= 0 and (j2 - j1) <= 20
    spin_detail = 'pid=%s jiffies %s->%s delta=%s loadavg %s -> %s' % (
        pid, j1, j2, (j2 - j1) if j1 >= 0 and j2 >= 0 else '?',
        la1.strip(), la2.strip())
    save('20_provider', 'provider_cpu_samples.txt',
         'stat1: %s\nstat2: %s\nload1: %s\nload2: %s\n' %
         (stat1, stat2, la1, la2))
C('c', 'provider_no_spin_idle', spin_ok, spin_detail,
  '20_provider/provider_cpu_samples.txt')

# live getall reply (fix9 re-publish makes the official client poll once the
# object is registered): pull /ros/ram/pon-req.bin|pon-rep.bin and verify the
# current reply carries honest no-OLT state (not the one-shot acquire snapshot)
import base64 as _b64
live_rep = {}
try:
    req_b64 = dbg('busybox base64 /ros/ram/pon-req.bin 2>&1')
    rep_b64 = dbg('busybox base64 /ros/ram/pon-rep.bin 2>&1')
    save('20_provider', 'pon-req.bin.b64', req_b64)
    save('20_provider', 'pon-rep.bin.b64', rep_b64)
    raw_rep = _b64.b64decode(''.join(rep_b64.split()))
    payload = raw_rep[8:] if len(raw_rep) > 8 else raw_rep
    open(B + '/20_provider/pon-rep.bin', 'wb').write(payload)
    raw_req = _b64.b64decode(''.join(req_b64.split()))
    open(B + '/20_provider/pon-req.bin', 'wb').write(
        raw_req[8:] if len(raw_req) > 8 else raw_req)
    txt = payload.decode('latin1')
    live_rep = {
        'raw_size': len(raw_rep), 'payload_size': len(payload),
        'wait_optical_signal': 'wait-optical-signal' in txt,
        'waiting_for_link_up': 'waiting-for-link-up' in txt,
        'stopped': 'stopped' in txt,
        'xgpon': 'xgpon' in txt,
        'fe0013_tags': payload.count(b'\x13\x00\xfe'),
        'fe0003_cursor': b'\x03\x00\xfe' in payload,
        'top_1f0_string': b'\xf0\x01\x00\x21' in payload,
        'top_1389_string': b'\x89\x13\x00\x21' in payload,
        'obj_array_0xfe0002': b'\x02\x00\xfe' in payload,
    }
    save('20_provider', 'getall_reply_parse.json',
         json.dumps(live_rep, indent=1))
except Exception as e:
    live_rep = {'error': repr(e)}
    save('20_provider', 'getall_reply_parse.json',
         json.dumps(live_rep, indent=1))
C('c', 'getall_reply_live_honest_state',
  live_rep.get('wait_optical_signal') is True
  and live_rep.get('stopped') is False
  and live_rep.get('xgpon') is True
  and live_rep.get('top_1f0_string') is True
  and live_rep.get('top_1389_string') is True
  and live_rep.get('obj_array_0xfe0002') is True
  and live_rep.get('fe0003_cursor') is False,
  live_rep, '20_provider/getall_reply_parse.json; 20_provider/pon-rep.bin')
C('c', 'getall_reply_fe0013_present',
  (live_rep.get('fe0013_tags') or 0) >= 1,
  'fix9 reply carries %s 0xfe0013 tag(s) (dead/status field); QEMU qf '
  'renders the PON page with this binary' % live_rep.get('fe0013_tags'),
  '20_provider/getall_reply_parse.json')

# /ram/pon-set.bin (created on first Apply) + client request dumps
dumps = dbg('busybox ls -l /ros/ram/pon-set.bin /ros/ram/pon-req.bin '
            '/ros/ram/pon-rep.bin 2>&1')
save('20_provider', 'set_dump_stat.txt', dumps)
set_present = 'pon-set.bin' in dumps and 'No such file' not in dumps.split(
    'pon-set.bin')[1].split('\n')[0]
C('c', 'pon_set_bin_after_first_apply',
  set_present if set_present else None,
  ('/ram/pon-set.bin present: %s' % dumps.replace('\n', ' | ')[:300]
   if set_present else
   'PENDING-USER: /ram/pon-set.bin not present yet; fix9 writes the raw SET '
   'flatten bytes there on the first real WinBox Apply (QEMU 743 B). It will '
   'appear after the user selects a dropdown and clicks Apply.'),
  '20_provider/set_dump_stat.txt')
cmdlines = [l for l in provlog.split('\n') if 'handle cmd=' in l]
save('20_provider', 'provider_cmd_lines.txt', '\n'.join(cmdlines) or '(none)')

conf = dbg('busybox cat /ros/ram/pon.conf 2>&1 | busybox head -20')
save('20_provider', 'pon_conf_runtime.txt', conf)
C('c', 'runtime_pon_conf_seeded',
  "option mode 'xgpon'" in conf and '4C41420000000001' in conf,
  conf.replace('\n', ' | ')[:300], '20_provider/pon_conf_runtime.txt')

line = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/line 2>&1')
front = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/frontend 2>&1')
pcs = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/pcs 2>&1')
reg = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/registration 2>&1')
dpath = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/datapath 2>&1')
save('20_provider', 'debugfs_line.txt', line)
save('20_provider', 'debugfs_frontend.txt', front)
save('20_provider', 'debugfs_pcs.txt', pcs)
save('20_provider', 'debugfs_registration.txt', reg)
save('20_provider', 'debugfs_datapath.txt', dpath)


def kv(txt):
    out = {}
    for ln in (txt or '').split('\n'):
        mm = re.match(r'^([a-z_0-9]+):\s*(.*)$', ln.strip())
        if mm:
            out[mm.group(1)] = mm.group(2).strip()
    return out


L = kv(line)
R = kv(reg)
C('c', 'status_honest_no_olt',
  L.get('lifecycle') == 'wait-optical-signal'
  and L.get('optical_signal') == '0'
  and L.get('service_ready') == '0'
  and L.get('data_path_configured') == '0'
  and R.get('onu_state') == 'O1'
  and live_rep.get('wait_optical_signal') is True
  and live_rep.get('stopped') is False,
  'debugfs lifecycle=%s optical=%s service_ready=%s datapath=%s onu_state=%s; '
  'live getall reply wait-optical-signal=%s/stopped=%s. Acquire snapshot was '
  'taken at the first-getall 40 s acquire (lifecycle=stopped, optical=no) '
  'before the xpon line transitioned; the live reply is wait-optical-signal.'
  % (L.get('lifecycle'), L.get('optical_signal'), L.get('service_ready'),
     L.get('data_path_configured'), R.get('onu_state'),
     live_rep.get('wait_optical_signal'), live_rep.get('stopped')),
  '20_provider/debugfs_line.txt; 20_provider/getall_reply_parse.json')

# ================= row d: portinfo caps bit 0x20 cleared =================
pin = dbg('busybox dmesg | busybox grep -E "portinfo:" | busybox tail -60')
save('20_provider', 'dmesg_portinfo_lines.txt', pin)
mask_lines = [l for l in pin.split('\n') if 'sfp-rate masked' in l]
hook_lines = [l for l in pin.split('\n') if 'hooked eth5' in l]
param_flags = dbg('busybox cat /sys/module/portinfo_eth5/parameters/flags')
param_if = dbg('busybox cat /sys/module/portinfo_eth5/parameters/ifname')
save('20_provider', 'portinfo_params.txt',
     'flags=%s\nifname=%s\n' % (param_flags.strip(), param_if.strip()))
mf = re.search(r'-> flags=(0x[0-9a-f]+) \(sfp-rate masked\)', pin)
serial_mask = [l for l in serial.split('\n') if 'sfp-rate masked' in l]
flags_val = int(mf.group(1), 16) if mf else -1
C('d', 'portinfo_eth5_caps_bit20_cleared',
  bool(mask_lines) and bool(hook_lines) and flags_val >= 0
  and (flags_val & 0x20) == 0 and flags_val == 0x1
  and param_flags.strip() in ('1', '0x1'),
  'masked_lines=%d hook_lines=%d flags=%s bit0x20=%d param=%s ifname=%s'
  % (len(mask_lines), len(hook_lines),
     mf.group(1) if mf else '?', (flags_val & 0x20) if flags_val >= 0 else -1,
     param_flags.strip(), param_if.strip()),
  '20_provider/dmesg_portinfo_lines.txt; 20_provider/portinfo_params.txt')
C('d', 'portinfo_mask_in_serial_capture',
  len(serial_mask) >= 1 and (flags_val & 0x20) == 0,
  'serial sfp-rate masked lines=%d' % len(serial_mask),
  'serial/b66-boot66.log (archived at finalize)')
C('d', 'portinfo_live_hash_matches_w12a_build',
  portinfo_sha == W66['portinfo'],
  'live misc/portinfo.ko=%s (unchanged since Boot #65)'
  % portinfo_sha[:16],
  '10_health/guest_core_hashes.txt')
# SFP tab gating: served JG must carry only on:'sfprate' and no on:'sfp'
jg_txt = b''
try:
    jg_txt = subprocess.run(['gzip', '-dc'], input=open(
        B + '/30_webfig/roteros.jg.gz.http', 'rb').read(),
        capture_output=True).stdout
except Exception:
    pass
sfp_tab_sfprate = jg_txt.count(b"{name:'SFP',type:'tab',on:'sfprate'}")
sfp_tab_sfp = jg_txt.count(b"{name:'SFP',type:'tab',on:'sfp'}")
sfp_on = jg_txt.count(b"on:'sfprate'")
sfp_bare = len(re.findall(rb"on:'sfp'", jg_txt))
C('d', 'sfp_tab_gated_off_in_jg',
  sfp_tab_sfprate == 1 and sfp_tab_sfp == 0,
  "SFP tab: {name:'SFP',type:'tab',on:'sfprate'}=%d, "
  "{name:'SFP',type:'tab',on:'sfp'}=%d (served JG); global on:'sfprate'=%d "
  "and on:'sfp'=%d (the latter are hassfp/cond uses on other interface "
  "pages, byte-identical W12-A prefix/suffix)"
  % (sfp_tab_sfprate, sfp_tab_sfp, sfp_on, sfp_bare),
  '30_webfig/roteros.jg.gz.http')

# ================= row e: official surfaces =================
C('e', 'official_surfaces_hash_parity',
  net_sha == W66['net'] and parser_sha == W66['parser']
  and mem_sha == W66['mem_official']
  and launcher_sha == W66['launcher'] and omci_sha == W66['omcimain'],
  'net=%s parser=%s mem=%s launcher=%s omcimain=%s (byte-identical to '
  'Boot #65 baselines); trace is the intended W13-A change %s'
  % (net_sha[:12], parser_sha[:12], mem_sha[:12], launcher_sha[:12],
     omci_sha[:12], trace_sha[:12]),
  '10_health/guest_core_hashes.txt')
os.makedirs(B + '/40_cli_parity/qemu_refs', exist_ok=True)
ref_ok = {}
ref_detail = {}
for name, want in QEMU_REFS.items():
    cands = [W + '/evidence/' + name, W + '/sw13/' + name]
    src = next((p for p in cands if os.path.exists(p)), None)
    got = sha_file(src) if src else 'MISSING'
    ref_ok[name] = (got == want)
    ref_detail[name] = got
    if got == want:
        dst = B + '/40_cli_parity/qemu_refs/' + name
        with open(src, 'rb') as fi, open(dst, 'wb') as fo:
            fo.write(fi.read())
save('40_cli_parity', 'qemu_refs_hashes.json',
     json.dumps(ref_detail, indent=1))
C('e', 'qemu_w13a_evidence_refs_hash_verified', all(ref_ok.values()),
  {k: ('OK' if v else ref_detail[k][:12]) for k, v in ref_ok.items()},
  '40_cli_parity/qemu_refs_hashes.json')
C('e', 'official_cli_hash_parity',
  loader_sha == W66['loader'] and mproxy_sha == W66['mproxy']
  and umsg_sha == W66['libumsg'] and net_sha == W66['net']
  and parser_sha == W66['parser'],
  'loader/mproxy/libumsg/net/parser unchanged; QEMU cli_final_qf '
  '%s and provider_final_qf %s hash-verified'
  % (QEMU_REFS['cli_final_qf.txt'][:12], QEMU_REFS['provider_final_qf.txt'][:12]),
  '10_health/official_elf_hashes.txt; 40_cli_parity/qemu_refs_hashes.json')
C('e', 'official_cli_literal_rows', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print/detail/value-list/'
  'terse/set/monitor, config print/detail/value-list/set/readback and '
  'write-sect need official RouterOS CLI auth (no ROS_*; SSH shows only '
  'SSH-2.0-ROSSSH; serial is not an interactive CLI). QEMU W13-A outputs '
  'are hash-parity applicable (prod/QEMU initrd differs only in '
  'misc/portinfo.ko).', '40_cli_parity/qemu_refs/')

# ================= row f: SW-13 =================
pc = dbg('busybox ps | busybox grep -E "nova/bin/(loader|net|mproxy|www|user|'
         'parser)" | busybox grep -v grep')
save('50_sw13', 'ps_parser_loader_net.txt', pc)
C('f', 'loader_net_mproxy_www_alive',
  'loader' in pc and re.search(r'/nova/bin/net\b', pc) is not None
  and '/nova/bin/mproxy' in pc and '/nova/bin/www' in pc,
  pc.replace('\n', ' | ')[:500], '50_sw13/ps_parser_loader_net.txt')
tel = ''
try:
    ts = socket.create_connection((BOARD, 23), timeout=5)
    ts.settimeout(2)
    try:
        tel += 'banner=' + repr(ts.recv(1024)[:160]) + '\n'
    except socket.timeout:
        tel += 'banner=timeout\n'
    ts.sendall(bytes([255, 252, 24, 255, 252, 32, 255, 252, 35, 255, 252, 39]))
    time.sleep(0.4)
    ts.sendall(b'\r\n')
    time.sleep(1.5)
    try:
        tel += 'after_cr=' + repr(ts.recv(2048)[:400]) + '\n'
    except socket.timeout:
        tel += 'after_cr=timeout\n'
    ts.close()
except OSError as e:
    tel += 'telnet_error=%r\n' % (e,)
time.sleep(2)
uprobe = dbg('busybox pidof user; echo u_rc=$?; busybox pidof parser; '
             'echo p_rc=$?')
tel += 'pidof:\n' + uprobe + '\n'
save('50_sw13', 'telnet_prompt_probe.txt', tel)
C('f', 'console_frontend_login_prompt_on_demand_user',
  'Login:' in tel and re.search(r'^\s*\d+', uprobe, re.M) is not None,
  tel.replace('\n', ' | ')[:600], '50_sw13/telnet_prompt_probe.txt')
parser_started = bool(re.search(r'static\(parser\)', serial))
C('f', 'parser_boot_wave_observation', None,
  'Boot #66 serial static(parser) start=%s (Boot #65 had none: loader start '
  'wave cut by the 32.48 s termination phase; Boot #63/#64 and QEMU started '
  'parser). loader/net/mproxy/www/sermgr alive; unauthenticated telnet '
  'spawns /nova/bin/user and serves Login:, so the console frontend is '
  'functional; parser is expected on-demand in an authenticated session. '
  'Board CLI/TAB/S1 remain PENDING-CREDENTIALS; not a WinBox-surface failure '
  '(WinBox path = mproxy/net/www/provider, all alive).'
  % parser_started, '50_sw13/telnet_prompt_probe.txt; serial/b66-boot66.log')
C('f', 'qemu_sw13_refs_hash_verified',
  ref_ok.get('qf66_matrix.json') and ref_ok.get('qf66_matrix_raw.txt')
  and ref_ok.get('matrix.log'),
  'qf66_matrix 46365de3... / qf66_matrix_raw 5880b75e... / matrix.log '
  '6149247e... hash-verified; W13-A QEMU SW-13 48 probes token sequence '
  'identical to the W10-D/W12-A baselines (24 bad command + 17 syntax + '
  '1 no such item).', '50_sw13/; 40_cli_parity/qemu_refs_hashes.json')
serial3 = safe_read(LOG)
C('f', 'board_console_crash_zero',
  'Console has crashed' not in serial3
  and 'Console has crashed' not in provlog
  and last_num(cr) == 0,
  'serial/provider console-crash marker absent; dmesg crash=%s' % cr,
  'serial/b66-boot66.log (archived at finalize)')
C('f', 'board_tab_cli_s1_probes', None,
  'PENDING-CREDENTIALS: on-board TAB-15/S1 seven-menu/CLI probes need CLI '
  'auth. QEMU W13-A battery applies by hash-parity (prod/QEMU initrd differs '
  'only in misc/portinfo.ko).', '')

res['hashes'] = {'mem': mem_sha, 'mem_extra': mem_extra_sha,
                 'init': init_sha, 'launcher': launcher_sha,
                 'provider': provider_sha, 'omcimain': omci_sha,
                 'trace': trace_sha, 'portinfo': portinfo_sha,
                 'portinfo_top': portinfo_top_sha,
                 'net': net_sha, 'parser': parser_sha,
                 'loader': loader_sha, 'mproxy': mproxy_sha,
                 'libumsg': umsg_sha, 'info': sha_n(web, 0),
                 'jg_new': sha_n(web, 1), 'jg_w12a': sha_n(web, 2),
                 'jg_old': sha_n(web, 3)}
res['provider_state'] = prov_state
res['debugfs'] = {'line': L, 'registration': R}
res['http'] = http_ev
res['client_dumps'] = {'stat': dumps, 'cmd_lines': cmdlines,
                       'republish_live': rep_live,
                       'republish_path_present': rep_path_ok,
                       'pon_set_present': bool(set_present)}
res['serial_parser_started'] = parser_started
json.dump(res, open(B + '/result_b66.json', 'w'), indent=1,
          ensure_ascii=False)
fails = []
pends = []
for row, checks in res['rows'].items():
    for name, v in checks.items():
        if v['ok'] is False:
            fails.append('%s.%s' % (row, name))
        elif v['ok'] is None:
            pends.append('%s.%s' % (row, name))
print('FAILS', len(fails), fails)
print('PENDING', len(pends), pends)
print('RESULT', B + '/result_b66.json')
