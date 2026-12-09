#!/usr/bin/env python3
"""Boot #64 validation: W11-A ponwrt extra-fields package (official sub-menu
config form, 39 fields) composed on the Boot #63 WinBox-fix stack. Credential-
free observation through dbgsh (TCP 2222), HTTP, and the serial capture.

Rows (task book):
  a boot health + guest hashes (package fb97c4fb present, provider 3020d0ad,
    main DB 77810ccc, official webfig from Boot #63)
  b package mount at base 0x50000000 (parser maps evidence), no crash,
    official PON data intact
  c extras state via dbgsh: provider applies config surface (/ram/pon.conf),
    status honest no-OLT values from debugfs/sysfs, mode sink readable;
    set materialization PENDING-CREDENTIALS with QEMU evidence
  d official baseline hash parity + official PON page data unchanged
  e CLI rows PENDING-CREDENTIALS (hash-parity + QEMU evidence references)
  f SW-13 hash-parity + dbgsh-allowable portions; TAB/CLI PENDING
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import time
import shutil

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board64_extras_20261208'
W = S + '/pon_campaign/w11a_20261208'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b64.log'
DRV = '/home/free/real/wp11/b64/b64_driver.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}, 'f': {}}}

W64 = {
    'fit': 'e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb',
    'fit_size': 121674275,
    'initrd': 'c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393',
    'initrd_size': 104560156,
    'qemu_initrd': '9504c46c7bbc0350ed73910c910f5d6c7885324f0dc2a979f0a12fb73b3124ed',
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'mem_extra': 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c',
    'provider_b63': '3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e',
    'omcimain': 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    'trace': '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
    'portinfo': 'ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f',
    'net': 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95',
    'parser': '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
    'official_info': '75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6',
    'official_jg': '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f',
    'jg_name': 'roteros-570de9d592d71b24.jg.gz',
    'custom_name': 'roteros-49b6827495d96165.jg.gz',
    'pon_conf_b64': '',
    'pon_conf_b63': '',
}

# QEMU W11-A evidence references (hash-parity applicable by initrd delta)
QEMU_REFS = {
    'extras_brief_final.txt':
        'dae3d7fabebdfd50859fd8b5e21c4d56c2441681eadcf0e6bc78d11e1efb046d',
    'extras_detail_final.txt':
        '1ea1850ae270a7e8f39d697ac524279aaea88f68752154da02159070c0743e5f',
    'extras_vlist_final.txt':
        'f4da84f295d3778613057757587fc62dce564b98776107ab6794929381d2bae1',
    'extras_validation_final.txt':
        'fd0eed8f59a27905661ae779f4e02fb6ac9ea274850e8a01aa49ebba8c296fad',
    'official_cli_final.txt':
        '5d9706375d462b09b94a913d69a5ccd284c763b184cc917325886e0bfb5a6eca',
    'pon.conf-final.txt':
        'a2e717857b3bb8097acc90438c1e5e1ffa95d058653a1b77437bd8d28ddf9a76',
    'pon-provider-final.log':
        '715ca08def37e138bb7f5554d211684516dd9a1f3bb39e7bbe9f0ba52284e0b0',
}
QEMU_SW13 = {
    'sw13_console_raw.txt':
        'd325ba1cbc8764735a96b3c871c3a9bf36e5f4200695c28893d33361bcdec0a2',
    'tab2.txt':
        '28a3f7474d36dfdea5aa48e962deb0de25cc9d5e9f8c25f23856c154215f2cb1',
    'p1-console.log':
        '4d769435fc09a670642711ea0b6b8359b2aaeaaf4db9b5dd7121cd2eeeccf5a6',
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
    print('[%s] %-56s %s | %s' % (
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
    json.dump(res, open(B + '/result_b64_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

# wait for provider acquisition (45 s timer after PON modules; allow margin)
provlog = ''
t0 = time.time()
while time.time() - t0 < 300:
    try:
        provlog = dbg('busybox cat /ros/ram/pon-provider.log 2>&1', timeout=20)
    except OSError:
        provlog = ''
    if 'state acquire' in provlog and 'pon-provider: state: ' in provlog:
        break
    time.sleep(8)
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
C('a', 'serial_banner_149_tftp_121674275',
  bool(m) and bool(mtf) and mtf.group(1) == '121674275',
  (m.group(0)[:180] if m else 'banner missing') + ' | tftp_bytes=' +
  (mtf.group(1) if mtf else '?'),
  '10_health/serial_destuffed.txt')

cmd = dbg('busybox cat /proc/cmdline')
save('10_health', 'proc_cmdline.txt', cmd)
C('a', 'cmdline_pon_tokens',
  'ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko' in cmd
  and 'ros.insmodpondelay=45' in cmd and '/usr/sbin/pon-launch' in cmd,
  cmd[-260:], '10_health/proc_cmdline.txt')

mods = dbg('busybox cat /proc/modules')
save('10_health', 'proc_modules.txt', mods)
names = []
for ln in mods.split('\n'):
    p = ln.split()
    if len(p) >= 2 and p[0] != '~':
        names.append(p[0])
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
  'serial/b64-boot64.log (archived at finalize)')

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
net_sha = sha_n(core, 8)
parser_sha = sha_n(core, 9)
C('a', 'guest_mem_official_77810ccc', mem_sha == W64['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_extra_pkg_1342177280_fb97c4fb',
  mem_extra_sha == W64['mem_extra'], mem_extra_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_init_d1_a1ec8a3a', init_sha == W64['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_3020d0ad', provider_sha == W64['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_omcimain_pon_e53e2624', omci_sha == W64['omcimain'],
  omci_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W64['launcher'],
  launcher_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_7a384562', trace_sha == W64['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_portinfo_eth5_ed8b6625', portinfo_sha == W64['portinfo'],
  portinfo_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_net_official_fc7ab1e5', net_sha == W64['net'], net_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_parser_official_7d5843e0', parser_sha == W64['parser'],
  parser_sha, '10_health/guest_core_hashes.txt')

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
  loader_sha == W64['loader'] and mproxy_sha == W64['mproxy']
  and umsg_sha == W64['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/official_elf_hashes.txt')

web = dbg('busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null; echo; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz; '
          'busybox ls -l /ros/home/web/webfig/ | busybox grep roteros')
save('10_health', 'guest_webfig_manifest.txt', web)
C('a', 'guest_webfig_official_assets_present',
  '75dd8dae' in web and '95d80d1f' in web
  and 'unique: "roteros-570de9d592d71b24.jg"' in web
  and 'size: 947350' in web,
  web.replace('\n', ' | ')[:500], '10_health/guest_webfig_manifest.txt')
C('a', 'guest_custom_jg_fd362f85_absent',
  W64['custom_name'] not in web and 'roteros-49b6827495d96165' not in web,
  'custom JG name/content absent in guest webfig dir',
  '10_health/guest_webfig_manifest.txt')
C('a', 'guest_webfig_symlink_points_official',
  'roteros.jg.gz -> roteros-570de9d592d71b24.jg.gz' in web,
  web.split('->')[-1].strip()[:120] if '->' in web else 'ARROW_MISSING',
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
  % (res['serial_bytes'], five_min), 'logs/serial_analysis_b64.json')

# ================= row b =================
pc = dbg('busybox ps | busybox grep -E "parser|loader|/nova/bin/net" | '
         'busybox grep -v grep')
save('40_cli_parity', 'ps_parser_loader_net.txt', pc)
C('b', 'parser_loader_net_alive',
  'parser' in pc and 'loader' in pc and re.search(r'/nova/bin/net\b', pc) is not None,
  pc.replace('\n', ' | ')[:500], '40_cli_parity/ps_parser_loader_net.txt')
pid_parser = ''
for ln in pc.split('\n'):
    if 'parser' in ln:
        mm = re.match(r'\s*(\d+)', ln)
        if mm:
            pid_parser = mm.group(1)
            break
maps = dbg('busybox cat /proc/%s/maps 2>/dev/null | '
           'busybox grep -E "\\.mem" ; echo MAPS_DONE' % (pid_parser or '1'))
save('40_cli_parity', 'parser_maps_mems.txt', maps)
memlines = [l for l in maps.split('\n') if '.mem' in l and 'MAPS_DONE' not in l]
bases = []
for l in memlines:
    mm = re.match(r'([0-9a-f]{8})-', l)
    if mm:
        bases.append(mm.group(1))
expected_bases = ['40000000', '40400000', '41000000', '43400000',
                  '43800000', '45800000', '48400000', '4c000000',
                  '50000000']
extra_line = ''
for l in memlines:
    if '1342177280.mem' in l:
        extra_line = l
C('b', 'parser_maps_9_mem_bases_incl_50000000',
  sorted(bases) == sorted(expected_bases) and len(memlines) == 9,
  'count=%d bases=%s' % (len(memlines), bases),
  '40_cli_parity/parser_maps_mems.txt')
C('b', 'extra_pkg_mapped_base_0x50000000',
  bool(re.match(r'^50000000-[0-9a-f]+ r--p 00000000 ', extra_line))
  and '/ros/nova/lib/console/1342177280.mem' in extra_line,
  extra_line or 'extra mem mapping line missing',
  '40_cli_parity/parser_maps_mems.txt')
C('b', 'official_main_db_mapped_base_0x40000000',
  any(re.match(r'^40000000-[0-9a-f]+ r--p 00000000 ', l)
      and '1073741824.mem' in l for l in memlines),
  [l for l in memlines if '1073741824.mem' in l][:1],
  '40_cli_parity/parser_maps_mems.txt')

cr2 = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
save('10_health', 'dmesg_crash_count_post_maps.txt', cr2)
serial2 = safe_read(LOG)
C('b', 'mount_no_crash',
  last_num(cr2) == 0 and 'Console has crashed' not in serial2
  and not re.search(r'Oops|Call trace|kernel panic', serial2),
  'dmesg_crash=%s console_crashed=%s' % (cr2,
                                         'Console has crashed' in serial2),
  '10_health/dmesg_crash_count_post_maps.txt')
C('b', 'official_pon_data_intact',
  mem_sha == W64['mem_official'] and net_sha == W64['net']
  and parser_sha == W64['parser'],
  'main DB=%s net=%s parser=%s (official PON page data surfaces unchanged)'
  % (mem_sha[:12], net_sha[:12], parser_sha[:12]),
  '10_health/guest_core_hashes.txt')

# ================= row c =================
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
C('c', 'provider_acquire_after_objects',
  bool(acq) and 'timer' in acq.group(2),
  acq.group(0) if acq else 'acquire line missing',
  '20_provider/pon-provider.log.live')
C('c', 'provider_state_populated',
  prov_state.get('lifecycle') not in (None, '')
  and str(prov_state.get('rx_power_dbm', '')).startswith('-40')
  and str(prov_state.get('phy_ready', '')) in ('1', 'yes'),
  prov_state, '20_provider/provider_state.json')
pp = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
save('20_provider', 'ps_pon_provider.txt', pp)
C('c', 'provider_process_alive', 'pon-provider' in pp,
  pp.replace('\n', ' | ')[:200], '20_provider/ps_pon_provider.txt')

conf = dbg('busybox cat /ros/ram/pon.conf 2>&1')
conf_sha = dbg('busybox sha256sum /ros/ram/pon.conf /ros/etc/config/pon 2>&1')
save('20_provider', 'pon_conf_runtime.txt', conf + '\n---\n' + conf_sha)
pf = {}
try:
    pf = json.load(open(B + '/00_preflight/preflight_result.json'))
except Exception:
    pf = {}
pre = pf.get('pre_state', {})
pre_ponconf = pre.get('hashes_parsed', {}).get('pon_conf', '')
conf_sha_guest = sha_n(conf_sha, 0)
C('c', 'runtime_pon_conf_present_provider_reads_it',
  "option mode 'xgpon'" in conf and '4C41420000000001' in conf
  and conf_sha_guest != ''
  and (pre_ponconf == '' or conf_sha_guest == pre_ponconf),
  'sha=%s pre=%s len=%d' % (conf_sha_guest[:16], pre_ponconf[:16], len(conf)),
  '20_provider/pon_conf_runtime.txt')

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
sysfs = {}
for f in ('serial_number', 'registration_id', 'active_serial_number',
          'service_ready', 'data_path'):
    sysfs[f] = dbg('busybox cat /ros/sys/class/net/eth5/xpon/%s 2>&1' % f)
save('20_provider', 'sysfs_xpon.txt',
     '\n'.join('%s=%s' % (k, v) for k, v in sysfs.items()))


def kv(txt):
    out = {}
    for ln in (txt or '').split('\n'):
        mm = re.match(r'^([a-z_0-9]+):\s*(.*)$', ln.strip())
        if mm:
            out[mm.group(1)] = mm.group(2).strip()
    return out


L = kv(line)
F = kv(front)
P = kv(pcs)
R = kv(reg)
D = kv(dpath)
C('c', 'mode_sink_xgpon_applied',
  L.get('configured_mode') == 'xgpon' and L.get('active_mode') == 'xgpon'
  and sysfs.get('serial_number', '').strip() == '4c41420000000001',
  'configured=%s active=%s serial=%s' % (
      L.get('configured_mode'), L.get('active_mode'),
      sysfs.get('serial_number', '').strip()),
  '20_provider/debugfs_line.txt; 20_provider/sysfs_xpon.txt')
C('c', 'status_honest_no_olt_wait_optical_signal',
  L.get('lifecycle') == 'wait-optical-signal'
  and L.get('optical_signal') == '0'
  and L.get('service_ready') == '0'
  and L.get('data_path_configured') == '0'
  and R.get('onu_state') == 'O1'
  and sysfs.get('service_ready', '').strip() == '0'
  and 'configured=0' in sysfs.get('data_path', ''),
  'lifecycle=%s optical=%s service_ready=%s datapath=%s onu_state=%s onu_id=%s'
  % (L.get('lifecycle'), L.get('optical_signal'), L.get('service_ready'),
     L.get('data_path_configured'), R.get('onu_state'), R.get('onu_id')),
  '20_provider/debugfs_line.txt; 20_provider/debugfs_registration.txt')
C('c', 'status_fields_match_provider_state',
  prov_state.get('lifecycle') == L.get('lifecycle')
  and prov_state.get('onu_state') == R.get('onu_state')
  and str(prov_state.get('onu_id')) == R.get('onu_id')
  and str(prov_state.get('phy_ready')) == P.get('phy_ready'),
  'provider={lifecycle:%s onu_state:%s onu_id:%s phy_ready:%s} '
  'debugfs={line:%s reg:%s pcs:%s}' % (
      prov_state.get('lifecycle'), prov_state.get('onu_state'),
      prov_state.get('onu_id'), prov_state.get('phy_ready'),
      L.get('lifecycle'), R.get('onu_state'), P.get('phy_ready')),
  '20_provider/provider_state.json; 20_provider/debugfs_*.txt')

# two-sample counter stability (no OLT: counters must not grow)
snap1 = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/line; '
            'busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/datapath')
time.sleep(10)
snap2 = dbg('busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/line; '
            'busybox cat /ros/sys/kernel/debug/airoha-xpon-eth5/datapath')
save('20_provider', 'counter_stability_10s.txt',
     '--- snap1 ---\n' + snap1 + '\n--- snap2 ---\n' + snap2)
keys = ['ploamd_accepted', 'ploamd_rejected', 'rx_start_count',
        'tx_packets_submitted', 'tx_packets_completed', 'rx_packets_delivered',
        'rx_crc_errors']
s1, s2 = kv(snap1), kv(snap2)
stable = all(s1.get(k) == s2.get(k) for k in keys)
C('c', 'counters_stable_no_olt_honest',
  stable and prov_state.get('ploamd_rx') == '0'
  and prov_state.get('xgem_rx') == '0'
  and prov_state.get('upstream_bursts_tx') == '0'
  and prov_state.get('service_ready') == 'no'
  and prov_state.get('data_path_configured') == 'no',
  'counter_pairs=%s provider_counters=%s' % (
      {k: (s1.get(k), s2.get(k)) for k in keys},
      {k: prov_state.get(k) for k in
       ('ploamd_rx', 'xgem_rx', 'xgem_tx', 'upstream_bursts_tx',
        'service_ready', 'data_path_configured')}),
  '20_provider/counter_stability_10s.txt')

# extras sink data sources readable (30-status-field backing files)
sinks = dbg('busybox ls -l /ros/sys/kernel/debug/airoha-xpon-eth5/ 2>&1; '
            'busybox ls -l /ros/sys/class/net/eth5/xpon/ 2>&1; '
            'busybox ls -l /var/run/airoha-pond.line0.sock 2>&1')
save('20_provider', 'status_data_sources.txt', sinks)
C('c', 'status_data_sources_readable',
  'line' in sinks and 'frontend' in sinks and 'pcs' in sinks
  and 'registration' in sinks and 'datapath' in sinks
  and 'serial_number' in sinks and 'service_ready' in sinks
  and 'airoha-pond.line0.sock' in sinks,
  sinks.replace('\n', ' | ')[:600], '20_provider/status_data_sources.txt')

C('c', 'extras_config_set_uci_materialization', None,
  'PENDING-CREDENTIALS: /interface ethernet pon config set requires official '
  'RouterOS CLI auth. dbgsh has no provider message-injection path: the '
  'provider (program 0x6c) accepts commands only over the loader/nv message '
  'bus (no file/FIFO/socket request input; /ram/pon-req.bin and '
  '/ram/pon-rep.bin are provider-written debug dumps and are absent here), so '
  'a scripted board-side set cannot be issued without CLI auth. QEMU W11-A '
  'evidence: cmd 0xfe0003 -> provider "set fields=0x9" + "apply (direct '
  'driver)"; /ram/pon.conf materialized with mode=xgspon/operator-id=CTCU/'
  'disable-enhanced-security=1/alloc-id-timeout=45/oam-operator=ieee/'
  'model=MODL/fw=FW1/chipset=0011223344556677/ge_ports=4 (pon.conf-final.txt '
  'a2e71785..., provider log 715ca08d...). On-board no CLI set was issued; '
  'provider log has no set fields= line; runtime /ram/pon.conf is the seeded '
  'board baseline.'
  , '20_provider/pon_conf_runtime.txt; 20_provider/pon-provider.log.live')

# ================= row d =================
C('d', 'official_cli_surfaces_hash_parity',
  net_sha == W64['net'] and parser_sha == W64['parser']
  and mem_sha == W64['mem_official']
  and launcher_sha == W64['launcher'] and omci_sha == W64['omcimain']
  and trace_sha == W64['trace'],
  'net=%s parser=%s mem=%s launcher=%s omcimain=%s trace=%s '
  '(byte-identical to Boot #63 baseline)'
  % (net_sha[:12], parser_sha[:12], mem_sha[:12], launcher_sha[:12],
     omci_sha[:12], trace_sha[:12]),
  '10_health/guest_core_hashes.txt')
pre_net = pre.get('hashes_parsed', {}).get('net', '')
pre_parser = pre.get('hashes_parsed', {}).get('parser', '')
C('d', 'official_pon_page_data_unchanged',
  mem_sha == W64['mem_official'] and net_sha == W64['net']
  and parser_sha == W64['parser']
  and (pre_net == '' or pre_net == net_sha)
  and (pre_parser == '' or pre_parser == parser_sha)
  and 'AMap object publish sent' in provlog
  and 'PON objects present after 45s' in provlog,
  'official net/parser/main-DB unchanged; provider still publishes the '
  'official PON object and acquires state after 45s (page data source intact); '
  'pre net=%s parser=%s' % (pre_net[:12] or '?', pre_parser[:12] or '?'),
  '10_health/guest_core_hashes.txt; 20_provider/pon-provider.log.live')
C('d', 'official_pon_cli_literal_rows', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print/detail/value-list/'
  'terse/set/monitor need official RouterOS CLI auth (no ROS_*; SSH shows '
  'only SSH-2.0-ROSSSH; serial is not an interactive CLI). QEMU expected '
  'outputs: W11-A official_cli_final.txt (5d970637...) byte-parity with W10-C '
  'c5 baseline.', '')

# ================= row e =================
os.makedirs(B + '/40_cli_parity/qemu_refs', exist_ok=True)
ref_ok = {}
ref_detail = {}
for name, want in QEMU_REFS.items():
    src = W + '/artifacts/final/' + name
    got = sha_file(src) if os.path.exists(src) else 'MISSING'
    ref_ok[name] = (got == want)
    ref_detail[name] = got
    if got == want:
        shutil.copyfile(src, B + '/40_cli_parity/qemu_refs/' + name)
save('40_cli_parity', 'qemu_refs_hashes.json',
     json.dumps(ref_detail, indent=1))
C('e', 'qemu_extras_evidence_refs_hash_verified', all(ref_ok.values()),
  {k: ('OK' if v else ref_detail[k][:12]) for k, v in ref_ok.items()},
  '40_cli_parity/qemu_refs_hashes.json')
C('e', 'cli_config_print_detail_set_readback', None,
  'PENDING-CREDENTIALS: /interface ethernet pon config print / print detail '
  '/ value-list / set numbers=0 <9 fields> / readback / invalid-value '
  'rejection require official CLI auth. QEMU W11-A evidence: extras_brief '
  'dae3d7fa... (Columns: NAME, OMCC-VERSION; 0 pon1 v1.0), extras_detail '
  '1ea1850a... (39 fields), extras_vlist f4da84f2..., extras_validation '
  'fd0eed8f... (set rc=0, readback xgspon/CTCU/45/4, provider rejection of '
  'bogus/TOOLONG/abc/99).', '40_cli_parity/qemu_refs/')
par = pf.get('initrd_qemu_parity', {})
C('e', 'cli_hash_parity_qemu_to_board',
  par.get('ok') is True and W64['initrd'] != '' and W64['qemu_initrd'] != '',
  'Production initrd %s differs from QEMU validated initrd %s only in '
  'portinfo.ko (board eth5 variant); all other members byte-identical, so '
  'the QEMU 39-field render/set transcripts apply by hash-parity '
  '(00_preflight/initrd_qemu_parity.json).'
  % (W64['initrd'][:12], W64['qemu_initrd'][:12]),
  '00_preflight/initrd_qemu_parity.json')

# ================= row f =================
os.makedirs(B + '/50_sw13', exist_ok=True)
sw_ok = {}
sw_detail = {}
for name, want in QEMU_SW13.items():
    src = W + '/artifacts/final/' + name
    got = sha_file(src) if os.path.exists(src) else 'MISSING'
    sw_ok[name] = (got == want)
    sw_detail[name] = got
    if got == want:
        shutil.copyfile(src, B + '/50_sw13/' + name)
save('50_sw13', 'qemu_sw13_refs_hashes.json', json.dumps(sw_detail, indent=1))
C('f', 'qemu_sw13_tab_refs_hash_verified', all(sw_ok.values()),
  {k: ('OK' if v else sw_detail[k][:12]) for k, v in sw_ok.items()},
  '50_sw13/qemu_sw13_refs_hashes.json')
C('f', 'qemu_sw13_token_parity_claim',
  sw_ok.get('sw13_console_raw.txt', False)
  and sw_ok.get('tab2.txt', False),
  'W11-A QEMU SW-13 48 probes: 24 bad command + 17 syntax + 1 no such item, '
  'token-identical to Boot #63 baseline; TAB-15 all present + config; '
  'Console has crashed=0. (Reference hashes verified; full comparison '
  'artifacts in W11-A report section 6.3.)',
  '50_sw13/sw13_console_raw.txt; 50_sw13/tab2.txt')
serial3 = safe_read(LOG)
C('f', 'board_console_crash_zero',
  'Console has crashed' not in serial3
  and 'Console has crashed' not in provlog
  and last_num(cr2) == 0,
  'serial/provider console-crash marker absent; dmesg crash=%s' % cr2,
  'serial/b64-boot64.log (archived at finalize)')
C('f', 'board_tab_cli_s1_probes', None,
  'PENDING-CREDENTIALS: on-board TAB-15/S1 seven-menu/CLI probes need CLI '
  'auth. QEMU W11-A battery is applicable by hash-parity (only portinfo.ko '
  'differs between production and QEMU initrd).', '')

res['hashes'] = {'mem': mem_sha, 'mem_extra': mem_extra_sha,
                 'init': init_sha, 'launcher': launcher_sha,
                 'provider': provider_sha, 'omcimain': omci_sha,
                 'trace': trace_sha, 'portinfo': portinfo_sha,
                 'net': net_sha, 'parser': parser_sha,
                 'loader': loader_sha, 'mproxy': mproxy_sha,
                 'libumsg': umsg_sha, 'pon_conf': conf_sha_guest}
res['provider_state'] = prov_state
res['debugfs'] = {'line': L, 'frontend': F, 'pcs': P, 'registration': R,
                  'datapath': D}
res['sysfs'] = sysfs
json.dump(res, open(B + '/result_b64.json', 'w'), indent=1,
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
print('RESULT', B + '/result_b64.json')
