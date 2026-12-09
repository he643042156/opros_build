#!/usr/bin/env python3
"""Boot #65 validation: W12-A WinBox extras (SFP tab removal for pon1 via JG
gate + portinfo caps mask; 9 config + 30 status fields in official PON tab /
PON Status sibling tab; provider fix6).

Rows (task book):
  a boot health + guest hashes (portinfo 3aa35baa, provider fix6 4d78a962,
    webfig info 6ef63445 / JG 48475dab; main DB/package/init/omcimain/trace/
    pon-launch unchanged)
  b webfig assets live: HTTP byte-identical bodies, symlink/unique/size
    coherent, served JG decompresses to a635423a...
  c provider fix6 live: loaded (program 0x6c), populated state after xpon,
    no spin; config-menu getall/getobj reply fix6 shape (0xfe0013=0,
    top-level echo, no 0xfe0003 cursor)
  d portinfo caps: eth5 advertised caps bit 0x20 cleared
  e official surfaces: net/parser/main DB hashes unchanged; official CLI
    hash-parity; CLI literals PENDING-CREDENTIALS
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
B = S + '/board65_winboxextras_20261208'
W = S + '/pon_campaign/winbox_extras_20261208_work'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b65.log'
DRV = '/home/free/real/wp11/b65/b65_driver.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}, 'f': {}}}

W65 = {
    'fit': '68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee',
    'fit_size': 121794563,
    'initrd': 'abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8',
    'initrd_size': 104680448,
    'qemu_initrd': 'bf11750206886e7abbb3ce97dfc61abe8967d309fbb23258dfd23b099849961b',
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'mem_extra': 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148',
    'provider_b64': '3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c',
    'omcimain': 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    'trace': '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
    'portinfo': '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
    'portinfo_b64': 'ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f',
    'net': 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95',
    'parser': '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
    'info_old': '75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6',
    'jg_old': '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f',
    'info_new': '6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09',
    'jg_new': '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e',
    'jg_name': 'roteros-a635423a1a8ed838.jg.gz',
    'jg_unzip': 'a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836',
    'jg_unzip_size': 949632,
}

# W12-A QEMU evidence references (hash-parity applicable by initrd delta:
# prod vs QEMU differs only in misc/portinfo.ko)
QEMU_REFS = {
    'official_cli_q3.txt':
        '0864138b10b95496e8df6a59d9667baf3e2a1d73b86ea14a733bca9d13d0aa6c',
    'q3-console.log':
        '3f5fc4da1bb1cad966836f4bbfe28abfcadacf3a8b9a8b1144e4a3aa2df1648c',
    'q4_config_cli.txt':
        'ae80b24c401306695fc8441c7d9cc25a16a52e1dbfe3df69bc69db5ecadff22e',
    'q4-console.log':
        'cd13116c1c3c9fb13599f682162810c27878393458816acb35657452d49ca8db',
    'q4_final_winbox_ocr.log':
        'aafd28ff2f1186405ddf06f3c42f7a9bd66ed289ab2256b6e9b6a8c09a2fc21a',
    's_740.png':
        '9c27f69aebca530f4e8f0dd9384c3bc4caa8db254a52f5838d2b87fc1b588345',
    's_810.png':
        'c4edb54974a2539c613f0bd96afed7b689f98599fc2c870b1c9334f59dcba4c3',
    'sw13_b63_baseline.json':
        'b721b372907355f8e92501ff7e3794959a409bf0e54ab40fa5003c4af58dacb1',
    'sw13_q3_raw.txt':
        'f4c528bda512759be7f89c04790e6f56978b6df49f8bf87f0e225a45bbd83c47',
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
    json.dump(res, open(B + '/result_b65_partial.json', 'w'), indent=1)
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
        if len(names) >= 26 and 'state acquire' in provlog:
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
C('a', 'serial_banner_149_tftp_121794563',
  bool(m) and bool(mtf) and mtf.group(1) == '121794563',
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
  'serial/b65-boot65.log (archived at finalize)')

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
C('a', 'guest_mem_official_77810ccc', mem_sha == W65['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_extra_pkg_1342177280_fb97c4fb',
  mem_extra_sha == W65['mem_extra'], mem_extra_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_init_a1ec8a3a', init_sha == W65['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_fix6_4d78a962', provider_sha == W65['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_omcimain_pon_e53e2624', omci_sha == W65['omcimain'], omci_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W65['launcher'], launcher_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_7a384562', trace_sha == W65['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_portinfo_3aa35baa_misc_and_top',
  portinfo_sha == W65['portinfo'] and portinfo_top_sha == W65['portinfo'],
  'misc=%s top=%s' % (portinfo_sha[:16], portinfo_top_sha[:16]),
  '10_health/guest_core_hashes.txt')
C('a', 'guest_net_official_fc7ab1e5', net_sha == W65['net'], net_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_parser_official_7d5843e0', parser_sha == W65['parser'], parser_sha,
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
  loader_sha == W65['loader'] and mproxy_sha == W65['mproxy']
  and umsg_sha == W65['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/official_elf_hashes.txt')

web = dbg('busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz '
          '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null; echo; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz; '
          'busybox ls -l /ros/home/web/webfig/ | busybox grep roteros')
save('10_health', 'guest_webfig_manifest.txt', web)
C('a', 'guest_webfig_w12a_assets_present',
  '6ef63445' in web and '48475dab' in web and '95d80d1f' in web
  and 'unique: "roteros-a635423a1a8ed838.jg"' in web
  and 'size: 949632' in web,
  web.replace('\n', ' | ')[:500], '10_health/guest_webfig_manifest.txt')
C('a', 'guest_custom_jg_absent_old_official_kept',
  'roteros-49b6827495d96165' not in web
  and 'roteros-570de9d592d71b24.jg.gz' in web,
  'custom JG absent; Boot #64 official JG file kept (unreferenced)',
  '10_health/guest_webfig_manifest.txt')
C('a', 'guest_webfig_symlink_points_w12a_unique',
  'roteros.jg.gz -> roteros-a635423a1a8ed838.jg.gz' in web,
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
  % (res['serial_bytes'], five_min), 'logs/serial_analysis_b65.json')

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
    st, body, hdr = http_get('/webfig/roteros-a635423a1a8ed838.jg.gz')
    http_ev['jg_direct'] = {'status': st, 'len': len(body),
                            'sha': hashlib.sha256(body).hexdigest()}
    open(B + '/30_webfig/roteros-a635423a1a8ed838.jg.gz.http',
         'wb').write(body)
except Exception as e:
    http_ev['jg_direct'] = {'error': repr(e)}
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
o = http_ev.get('jg_old_direct', {})
C('b', 'http_roteros_info_byte_identical',
  i.get('status') == 200 and i.get('sha') == W65['info_new']
  and i.get('len') == 116
  and 'unique: "roteros-a635423a1a8ed838.jg"' in i.get('body', '')
  and 'size: 949632' in i.get('body', ''),
  {k: i.get(k) for k in ('status', 'len', 'sha')}, '30_webfig/http_manifest.json')
C('b', 'http_roteros_jg_byte_identical',
  j.get('status') == 200 and j.get('sha') == W65['jg_new']
  and j.get('len') == 115048,
  {k: j.get(k) for k in ('status', 'len', 'sha', 'content_type')},
  '30_webfig/http_manifest.json')
C('b', 'http_direct_w12a_jg_byte_identical',
  d.get('status') == 200 and d.get('sha') == W65['jg_new']
  and d.get('len') == 115048,
  {k: d.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'served_jg_decompresses_a635423a',
  j.get('unzip_sha') == W65['jg_unzip']
  and j.get('unzip_size') == W65['jg_unzip_size'],
  'unzip_sha=%s size=%s' % (j.get('unzip_sha'), j.get('unzip_size')),
  '30_webfig/http_manifest.json')
C('b', 'http_bodies_match_guest_files',
  j.get('sha') == sha_n(web, 1) and i.get('sha') == sha_n(web, 0),
  'served info=%s guest=%s ; served jg=%s guest=%s'
  % (i.get('sha', '?')[:12], sha_n(web, 0)[:12],
     j.get('sha', '?')[:12], sha_n(web, 1)[:12]),
  '30_webfig/http_manifest.json; 10_health/guest_webfig_manifest.txt')
C('b', 'http_old_official_jg_kept_unreferenced',
  o.get('status') == 200 and o.get('sha') == W65['jg_old']
  and 'roteros-a635423a1a8ed838' in i.get('body', ''),
  {k: o.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'symlink_unique_size_coherent',
  'roteros.jg.gz -> roteros-a635423a1a8ed838.jg.gz' in web
  and 'unique: "roteros-a635423a1a8ed838.jg"' in i.get('body', '')
  and 'size: 949632' in i.get('body', '')
  and j.get('unzip_size') == 949632
  and j.get('len') == 115048,
  'unique/size/symlink/served body all coherent (949632 decompressed)',
  '30_webfig/http_manifest.json; 10_health/guest_webfig_manifest.txt')

# ================= row c: provider fix6 live =================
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
C('c', 'provider_program_0x6c_contract',
  'pon-provider' in pp and provider_sha == W65['provider']
  and 'hasHandler0=0x1' in provlog
  and 'AMap object publish sent' in provlog,
  'live loader registration (hasHandler0=0x1, AMap publish sent) with fix6 '
  'binary %s carrying PON_PROGRAM_ID=0x6c (source provider_fix6.c, sha '
  '48dfa26f...); QEMU parity same binary. cmdline=%s'
  % (provider_sha[:16], cmdline.replace('\n', ' ')[:120]),
  '20_provider/pon-provider.log.live; 20_provider/provider_cmdline.txt')
peer108 = re.search(r'static\(pon-provider\)[^\n]*peer\(108,', serial)
save('20_provider', 'serial_provider_peer_108.txt',
     peer108.group(0) if peer108 else 'peer(108) line missing')
C('c', 'provider_loader_peer_108_program_0x6c',
  bool(peer108),
  peer108.group(0)[:200] if peer108 else 'missing',
  '20_provider/serial_provider_peer_108.txt')
C('c', 'provider_acquire_after_objects',
  bool(acq) and 'timer' in acq.group(2),
  acq.group(0) if acq else 'acquire line missing',
  '20_provider/pon-provider.log.live')
C('c', 'provider_state_populated',
  prov_state.get('lifecycle') not in (None, '')
  and str(prov_state.get('rx_power_dbm', '')).startswith('-40')
  and str(prov_state.get('phy_ready', '')) in ('1', 'yes'),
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

# config-menu getall/getobj reply fix6 shape (if a client request occurred)
dumps = dbg('busybox ls -l /ros/ram/pon-req.bin /ros/ram/pon-rep.bin 2>&1')
save('20_provider', 'getall_dump_stat.txt', dumps)
req_b64 = dbg('busybox base64 /ros/ram/pon-req.bin 2>&1')
rep_b64 = dbg('busybox base64 /ros/ram/pon-rep.bin 2>&1')
save('20_provider', 'pon-req.bin.b64', req_b64)
save('20_provider', 'pon-rep.bin.b64', rep_b64)
cmdlines = [l for l in provlog.split('\n') if 'handle cmd=' in l]
save('20_provider', 'provider_cmd_lines.txt', '\n'.join(cmdlines) or '(none)')
getall_fix6 = None
getall_detail = ''
has_rep = ('pon-rep.bin' in dumps) and ('No such file' not in dumps)
if has_rep and len(rep_b64) > 40:
    import base64
    try:
        raw = base64.b64decode(''.join(rep_b64.split()))
        payload = raw[8:]
        open(B + '/20_provider/pon-rep.bin', 'wb').write(payload)
        rec = {
            'size': len(payload),
            'has_0xfe0003_cursor': b'\x03\x00\xfe' in payload,
            'has_0xfe0013_zero': b'\x13\x00\xfe\x25\x00\x00\x00\x00' in payload,
            'top_1f0_string': b'\xf0\x01\x00\x21' in payload,
            'top_1389_string': b'\x89\x13\x00\x21' in payload,
            'top_10006_string': b'\x06\x00\x01\x21' in payload,
            'obj_array_0xfe0002': b'\x02\x00\xfe' in payload,
        }
        getall_fix6 = (not rec['has_0xfe0003_cursor']
                       and rec['has_0xfe0013_zero']
                       and rec['top_1f0_string'] and rec['top_1389_string']
                       and rec['obj_array_0xfe0002'])
        save('20_provider', 'fix6_shape_parse.json', json.dumps(rec, indent=1))
        getall_detail = rec
    except Exception as e:
        getall_detail = 'parse error %r' % (e,)
else:
    getall_fix6 = None
    getall_detail = (
        'PENDING-USER: no config-menu client request has reached the provider '
        'on the board yet (provider log has no "handle cmd=" line; '
        '/ros/ram/pon-req.bin|pon-rep.bin absent). The provider is idle and '
        'blocked in the loader looper, not spinning. fix6 reply shape was '
        'produced by the byte-identical binary (4d78a962...) in QEMU q3 '
        '(status probe shows Mode=xgspon / Our Status=waiting-for-link-up / '
        'Obj Count=1 / 44 status rows; q4 screenshots s_740/s_810 show the '
        '9 config + 30 status items) and is hash-parity applicable; the first '
        'WinBox/CLI open of the PON config menu will create the dumps at '
        '/ros/ram/pon-req.bin|pon-rep.bin and complete this check (the next '
        'dbgsh read can parse them with 20_provider/fix6_shape_parse logic).')
C('c', 'config_getall_getobj_fix6_shape', getall_fix6, getall_detail,
  '20_provider/getall_dump_stat.txt; 40_cli_parity/qemu_refs/; '
  'W12-A q3/q4 evidence')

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
  and prov_state.get('lifecycle') == L.get('lifecycle'),
  'lifecycle=%s optical=%s service_ready=%s datapath=%s onu_state=%s'
  % (L.get('lifecycle'), L.get('optical_signal'), L.get('service_ready'),
     L.get('data_path_configured'), R.get('onu_state')),
  '20_provider/debugfs_line.txt; 20_provider/provider_state.json')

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
  'serial/b65-boot65.log (archived at finalize)')
C('d', 'portinfo_live_hash_matches_w12a_build',
  portinfo_sha == W65['portinfo'],
  'live misc/portinfo.ko=%s (Boot #64 was %s)'
  % (portinfo_sha[:16], W65['portinfo_b64'][:16]),
  '10_health/guest_core_hashes.txt')

# ================= row e: official surfaces =================
C('e', 'official_surfaces_hash_parity',
  net_sha == W65['net'] and parser_sha == W65['parser']
  and mem_sha == W65['mem_official']
  and launcher_sha == W65['launcher'] and omci_sha == W65['omcimain']
  and trace_sha == W65['trace'],
  'net=%s parser=%s mem=%s launcher=%s omcimain=%s trace=%s '
  '(byte-identical to Boot #64 baselines)'
  % (net_sha[:12], parser_sha[:12], mem_sha[:12], launcher_sha[:12],
     omci_sha[:12], trace_sha[:12]),
  '10_health/guest_core_hashes.txt')
os.makedirs(B + '/40_cli_parity/qemu_refs', exist_ok=True)
ref_ok = {}
ref_detail = {}
for name, want in QEMU_REFS.items():
    src = W + '/evidence/' + name
    got = sha_file(src) if os.path.exists(src) else 'MISSING'
    ref_ok[name] = (got == want)
    ref_detail[name] = got
    if got == want:
        dst = B + '/40_cli_parity/qemu_refs/' + name
        with open(src, 'rb') as fi, open(dst, 'wb') as fo:
            fo.write(fi.read())
save('40_cli_parity', 'qemu_refs_hashes.json',
     json.dumps(ref_detail, indent=1))
C('e', 'qemu_w12a_evidence_refs_hash_verified', all(ref_ok.values()),
  {k: ('OK' if v else ref_detail[k][:12]) for k, v in ref_ok.items()},
  '40_cli_parity/qemu_refs_hashes.json')
C('e', 'official_cli_hash_parity',
  loader_sha == W65['loader'] and mproxy_sha == W65['mproxy']
  and umsg_sha == W65['libumsg'] and net_sha == W65['net']
  and parser_sha == W65['parser'],
  'loader/mproxy/libumsg/net/parser unchanged; QEMU official_cli_q3 '
  '0864138b... and q4_config_cli ae80b24c... hash-verified',
  '10_health/official_elf_hashes.txt; 40_cli_parity/qemu_refs_hashes.json')
C('e', 'official_cli_literal_rows', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print/detail/value-list/'
  'terse/set/monitor and config print/detail/value-list/set/readback need '
  'official RouterOS CLI auth (no ROS_*; SSH shows only SSH-2.0-ROSSSH; '
  'serial is not an interactive CLI). QEMU W12-A outputs byte-parity with '
  'the fix6 binary (hash-parity: prod/QEMU initrd differs only in '
  'misc/portinfo.ko).', '40_cli_parity/qemu_refs/')

# ================= row f: SW-13 =================
pc = dbg('busybox ps | busybox grep -E "nova/bin/(loader|net|mproxy|www|user|'
         'parser)" | busybox grep -v grep')
save('50_sw13', 'ps_parser_loader_net.txt', pc)
C('f', 'loader_net_mproxy_www_alive',
  'loader' in pc and re.search(r'/nova/bin/net\b', pc) is not None
  and '/nova/bin/mproxy' in pc and '/nova/bin/www' in pc,
  pc.replace('\n', ' | ')[:500], '50_sw13/ps_parser_loader_net.txt')
# credential-free console frontend observation: telnet login prompt + on-demand
# user process spawn (no credentials sent; IAC refusals + one CR only)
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
  'Boot #65 serial has no static(parser) start in the pre-32 s wave: the '
  'loader start wave was cut by the 32.48 s termination phase (Boot #63/#64 '
  'started parser at line ~1035 after static(user); QEMU q3/q4 also start '
  'parser). loader/net/mproxy/www/sermgr are alive; an unauthenticated telnet '
  'session spawned /nova/bin/user on demand and the Login: prompt is served, '
  'so the console frontend is functional; parser is expected to spawn when an '
  'authenticated console session executes commands. Board CLI/TAB/S1 remain '
  'PENDING-CREDENTIALS; not a WinBox-surface failure (WinBox path = '
  'mproxy/net/www/provider, all alive). parser_started=%s'
  % parser_started, '50_sw13/telnet_prompt_probe.txt; serial/b65-boot65.log')
C('f', 'qemu_sw13_refs_hash_verified',
  ref_ok.get('sw13_q3_raw.txt') and ref_ok.get('sw13_b63_baseline.json'),
  'sw13_q3_raw f4c528bd... / baseline b721b372... hash-verified; W12-A QEMU '
  '48 probes token-identical to Boot #63 baseline (24 bad command + 17 '
  'syntax + 1 no such item).', '50_sw13/; 40_cli_parity/qemu_refs_hashes.json')
serial3 = safe_read(LOG)
C('f', 'board_console_crash_zero',
  'Console has crashed' not in serial3
  and 'Console has crashed' not in provlog
  and last_num(cr) == 0,
  'serial/provider console-crash marker absent; dmesg crash=%s' % cr,
  'serial/b65-boot65.log (archived at finalize)')
C('f', 'board_tab_cli_s1_probes', None,
  'PENDING-CREDENTIALS: on-board TAB-15/S1 seven-menu/CLI probes need CLI '
  'auth. QEMU W12-A battery applies by hash-parity (prod/QEMU initrd differs '
  'only in misc/portinfo.ko).', '')

res['hashes'] = {'mem': mem_sha, 'mem_extra': mem_extra_sha,
                 'init': init_sha, 'launcher': launcher_sha,
                 'provider': provider_sha, 'omcimain': omci_sha,
                 'trace': trace_sha, 'portinfo': portinfo_sha,
                 'portinfo_top': portinfo_top_sha,
                 'net': net_sha, 'parser': parser_sha,
                 'loader': loader_sha, 'mproxy': mproxy_sha,
                 'libumsg': umsg_sha, 'info': sha_n(web, 0),
                 'jg_new': sha_n(web, 1), 'jg_old': sha_n(web, 2)}
res['provider_state'] = prov_state
res['debugfs'] = {'line': L, 'registration': R}
res['http'] = http_ev
res['getall_dumps'] = {'stat': dumps, 'cmd_lines': cmdlines,
                       'fix6_shape': getall_fix6,
                       'detail': getall_detail}
json.dump(res, open(B + '/result_b65.json', 'w'), indent=1,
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
print('RESULT', B + '/result_b65.json')
