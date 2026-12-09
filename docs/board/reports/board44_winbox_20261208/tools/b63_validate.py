#!/usr/bin/env python3
"""Boot #63 validation: W10-D official webfig assets restored (custom JG
removed) on top of the Boot #62 stack; WinBox 4.5 native PON page is the
surface. Credential-free observation through dbgsh (TCP 2222), HTTP, and the
serial capture.

Rows (task book):
  a boot health + guest hashes (official webfig assets present, custom absent)
  b webfig/winbox assets live (HTTP byte-identical, symlink chain, no custom)
  c provider/omcimain/trace still loaded (unchanged hashes)
  d official CLI surfaces hash-parity (transcripts PENDING-CREDENTIALS)
  e SW-13 hash-parity + dbgsh-allowable portions (TAB/CLI PENDING)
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
B = S + '/board63_winbox_20261208'
W = S + '/pon_campaign/winbox_fix_20261207_work'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b63.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}}}

W63 = {
    'fit': 'e16ddea41a50d1728a5375fce2b2c332e195c83007963b09c218ef6eefe879cf',
    'fit_size': 121539103,
    'initrd': '7872fb02553ad8bc3e28b81844a9105ff2294308429b6fabffde0e089cbfe4fa',
    'qemu_initrd': 'cf161100aebfc413b41ceed0905244423d059266c3798de8b87ca36580f41fab',
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e',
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
    'custom_jg': 'fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614',
    'jg_name': 'roteros-570de9d592d71b24.jg.gz',
    'custom_name': 'roteros-49b6827495d96165.jg.gz',
    'info_content': ('{ crc: 2208956530, size: 947350, name: "roteros.jg", '
                     'unique: "roteros-570de9d592d71b24.jg", '
                     'version: "7.26beta7" },'),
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
    print('[%s] %-52s %s | %s' % (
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


def safe_read_log():
    try:
        return open(LOG, 'rb').read().decode('utf-8', 'replace')
    except OSError:
        return ''


def wait_ready():
    t0 = time.time()
    while time.time() - t0 < 420:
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
    json.dump(res, open(B + '/result_b63_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

# ================= row a =================
ver = dbg_retry('busybox cat /proc/version')
save('10_health', 'proc_version.txt', ver)
C('a', 'kernel_banner_149', '6.18.60' in ver and '#149' in ver, ver[:220],
  '10_health/proc_version.txt')

serial = safe_read_log()
save('10_health', 'serial_destuffed.txt',
     re.sub(r'\[\s*\d+\.\d+\]\s*', '', serial))
save('10_health', 'serial_banner_excerpt.txt',
     '\n'.join([l for l in serial.split('\n')
                if 'Linux version 6.18.60' in l
                or 'Bytes transferred' in l])[:4000])
m = re.search(r'Linux version 6\.18\.60[^\r\n]*#149[^\r\n]*', serial)
mtf = re.search(r'Bytes transferred = (\d+)', serial)
C('a', 'serial_banner_149_tftp_121539103',
  bool(m) and bool(mtf) and mtf.group(1) == '121539103',
  (m.group(0)[:180] if m else 'banner missing') + ' | tftp_bytes=' +
  (mtf.group(1) if mtf else '?'),
  '10_health/serial_banner_excerpt.txt')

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
  'serial crash patterns=%d (log bytes=%d)' % (serial_crash, len(serial)),
  'serial/b63-boot63.log (archived at finalize)')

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
           '/init /ros/usr/sbin/pon-launch /ros/nova/bin/pon-provider '
           '/ros/bndl/pon/nova/bin/omcimain /ros/trace.so '
           '/ros/lib/modules/6.18.60/misc/portinfo.ko '
           '/ros/nova/bin/net /ros/nova/bin/parser 2>&1')
save('10_health', 'guest_core_hashes.txt', core)
mem_sha = sha_n(core, 0)
init_sha = sha_n(core, 1)
launcher_sha = sha_n(core, 2)
provider_sha = sha_n(core, 3)
omci_sha = sha_n(core, 4)
trace_sha = sha_n(core, 5)
portinfo_sha = sha_n(core, 6)
net_sha = sha_n(core, 7)
parser_sha = sha_n(core, 8)
C('a', 'guest_mem_official_77810ccc', mem_sha == W63['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_init_d1_a1ec8a3a', init_sha == W63['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_3e4d075f', provider_sha == W63['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_omcimain_pon_e53e2624', omci_sha == W63['omcimain'],
  omci_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W63['launcher'],
  launcher_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_7a384562', trace_sha == W63['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_portinfo_eth5_ed8b6625', portinfo_sha == W63['portinfo'],
  portinfo_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_net_official_fc7ab1e5', net_sha == W63['net'], net_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_parser_official_7d5843e0', parser_sha == W63['parser'],
  parser_sha, '10_health/guest_core_hashes.txt')

elf = dbg('busybox sha256sum /ros/nova/bin/loader /ros/nova/bin/mproxy '
          '/ros/lib/libumsg.so 2>&1')
save('10_health', 'official_elf_hashes.txt', elf)
loader_sha, mproxy_sha, umsg_sha = sha_n(elf, 0), sha_n(elf, 1), sha_n(elf, 2)
C('a', 'official_elf_unchanged',
  loader_sha == W63['loader'] and mproxy_sha == W63['mproxy']
  and umsg_sha == W63['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/official_elf_hashes.txt')

con = dbg('busybox ls -l /ros/nova/lib/console/ 2>&1; echo C_DONE')
save('10_health', 'console_dir.txt', con)
C('a', 'console_no_inject_mem_1342177280',
  '1073741824.mem' in con and '1342177280.mem' not in con and 'C_DONE' in con,
  con.replace('\n', ' | ')[:400], '10_health/console_dir.txt')

web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null; echo; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz')
save('10_health', 'guest_webfig_manifest.txt', web)
C('a', 'guest_webfig_official_assets_present',
  'roteros-570de9d592d71b24.jg.gz' in web
  and 'unique: "roteros-570de9d592d71b24.jg"' in web
  and 'size: 947350' in web,
  web.replace('\n', ' | ')[:500],
  '10_health/guest_webfig_manifest.txt')
C('a', 'guest_custom_jg_fd362f85_absent',
  W63['custom_name'] not in web and 'roteros-49b6827495d96165' not in web,
  'custom JG name/content absent in guest webfig dir',
  '10_health/guest_webfig_manifest.txt')
C('a', 'guest_webfig_symlink_points_official',
  'roteros.jg.gz -> roteros-570de9d592d71b24.jg.gz' in web
  and 'roteros-570de9d592d71b24.jg.gz' in web.split('->')[-1],
  web.split('->')[-1].strip()[:120] if '->' in web else 'ARROW_MISSING',
  '10_health/guest_webfig_manifest.txt')
C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only + '
  'no saveenv holds.', '00_preflight/ssh_banner_pre.txt')

serial_bytes = len(serial.encode('utf-8', 'replace'))
idx = serial.find('Linux version 6.18.60')
five_min = None
if idx >= 0:
    start = serial.rfind('\n', 0, idx) + 1
    for mm in re.finditer(r'\[\s*(\d+)\.(\d+)\]', serial[start:]):
        ts = int(mm.group(1)) + int(mm.group(2)) / 1_000_000.0
        if ts > 300.0:
            five_min = mm.start()
            break
res['serial_bytes'] = serial_bytes
res['five_min_window'] = five_min
C('a', 'storm_guard_provider_bound_1_growth_small',
  last_num(dbg_prov) == 1 and last_num(dbnd) == 1
  and (five_min is None or five_min < 1048576),
  'provider=1 bound=1 serial_bytes=%d five_min_window=%s'
  % (serial_bytes, five_min), 'logs/serial_analysis_b63.json')

# ================= row b =================
gum = dbg('busybox cat /ros/ram/gum.list 2>/dev/null | busybox tail -1')
save('50_webfig', 'gum_list_tail.txt', gum)
C('b', 'gum_list_official_line',
  'unique: "roteros-570de9d592d71b24.jg"' in gum
  and 'size: 947350' in gum and 'roteros-49b6827495d96165' not in gum,
  gum.replace('\n', ' | ')[:300], '50_webfig/gum_list_tail.txt')

http = {}
for rel, want in [('roteros.info', W63['official_info']),
                  ('roteros.jg.gz', W63['official_jg']),
                  (W63['jg_name'], W63['official_jg'])]:
    p = subprocess.run(['curl', '-s', '--max-time', '8',
                        'http://%s/webfig/%s' % (BOARD, rel)],
                       capture_output=True)
    http[rel] = {'rc': p.returncode, 'bytes': len(p.stdout),
                 'sha': hashlib.sha256(p.stdout).hexdigest(), 'want': want}
neg = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}',
                      '--max-time', '8',
                      'http://%s/webfig/%s' % (BOARD, W63['custom_name'])],
                     capture_output=True, text=True)
http['custom_jg_status'] = {'http_code': neg.stdout.strip()}
C('b', 'webfig_http_official_byte_identical',
  all(v['sha'] == v['want'] for k, v in http.items() if 'sha' in v)
  and http['roteros.info']['bytes'] == 116
  and http['roteros.jg.gz']['bytes'] == 947350,
  http, '50_webfig/http_hashes.json')
C('b', 'webfig_http_custom_jg_404',
  neg.stdout.strip() in ('404', '403'),
  'custom JG HTTP status=%s (asset no longer served)' % neg.stdout.strip(),
  '50_webfig/http_hashes.json')
save('50_webfig', 'http_hashes.json', json.dumps(http, indent=1))
C('b', 'no_custom_pon_tab_insertion',
  'roteros-49b6827495d96165' not in web and 'roteros-49b6827495d96165' not in gum,
  'The custom JG carries the W10-A Interfaces->PON page; it is absent from '
  'the guest webfig dir, symlink, roteros.info and /ram/gum.list, so the '
  'official client native page is the only PON surface (asset-level proof).',
  '10_health/guest_webfig_manifest.txt')
C('b', 'winbox_native_pon_page_user_visible', None,
  'USER-VISIBLE: WinBox 4.5 -> Interfaces -> pon1 -> PON tab. QEMU machine '
  'evidence (W10-D m02_pon_tab.png/b01_pon.png/c04_applied.png) shows the '
  'official native PON tab populated and bidirectionally writable; the board '
  'click needs the user (WinBox login), recorded PENDING-CREDENTIALS.', '')

# ================= row c =================
C('c', 'provider_trace_omcimain_hashes_unchanged',
  provider_sha == W63['provider'] and trace_sha == W63['trace']
  and omci_sha == W63['omcimain'],
  'provider=%s trace=%s omcimain=%s (identical to Boot #62 baseline)'
  % (provider_sha[:12], trace_sha[:12], omci_sha[:12]),
  '10_health/guest_core_hashes.txt')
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
pkg = dbg('busybox chroot /ros /bin/sh -c "ls -l /pckg/pon/nova/bin/omcimain; '
          'test -x /pckg/pon/nova/bin/omcimain && echo EXEC_RC=0" 2>&1')
save('20_provider', 'pckg_pon.txt', pkg)
C('c', 'omcimain_package_exposed',
  '/pckg/pon/nova/bin/omcimain' in pkg and 'EXEC_RC=0' in pkg,
  pkg.replace('\n', ' | ')[:300], '20_provider/pckg_pon.txt')
omci_ps = dbg('busybox ps | busybox grep omcimain | busybox grep -v grep; '
              'echo PS_DONE')
save('20_provider', 'omcimain_natural_ps.txt', omci_ps)
C('c', 'omcimain_natural_absent_no_olt', None,
  'UNCHANGED no-OLT behavior (same as Boot #62): eth5/pon1 carrier=0, so '
  'official net keeps the PON@eth5 object and defers OmciClient; no '
  'omcimain process in natural boot. Raw=%r'
  % omci_ps.replace('\n', ' | ')[:200],
  '20_provider/omcimain_natural_ps.txt')
ldp = len(re.findall(r'compat: LD_PRELOAD=/trace.so', serial))
C('c', 'trace_preload_marker', ldp >= 1,
  'compat: LD_PRELOAD=/trace.so occurrences=%d (trace.so still loaded for the '
  'official CLI path; WinBox official page does not need the provider)' % ldp,
  '10_health/serial_destuffed.txt')
pond = dbg('busybox ps | busybox grep airoha-pond | busybox grep -v grep; '
           'busybox cat /proc/net/unix | busybox grep airoha-pond | head -2')
save('20_provider', 'pond_state.txt', pond)
C('c', 'pond_alive', 'airoha-pond' in pond and
  'airoha-pond.line0.sock' in pond, pond.replace('\n', ' | ')[:400],
  '20_provider/pond_state.txt')

# ================= row d =================
pre = {}
try:
    pre = json.load(open(B + '/00_preflight/preflight_result.json')).get(
        'pre_state', {})
except Exception:
    pre = {}
pre_hashes = pre.get('hashes', '')
pre_net = sha_n(pre_hashes, 0)
pre_parser = sha_n(pre_hashes, 1)
C('d', 'cli_surfaces_hash_parity',
  net_sha == W63['net'] and parser_sha == W63['parser']
  and mem_sha == W63['mem_official']
  and (pre_net == '' or pre_net == net_sha)
  and (pre_parser == '' or pre_parser == parser_sha),
  'net=%s parser=%s mem=%s; pre-Boot62 net=%s parser=%s (byte-identical '
  'official CLI surfaces)' % (net_sha[:12], parser_sha[:12], mem_sha[:12],
                             (pre_net or '?')[:12], (pre_parser or '?')[:12]),
  '10_health/guest_core_hashes.txt')
C('d', 'cli_print_detail_value_list_set_monitor', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print/detail/value-list/'
  'terse/set/monitor require official RouterOS CLI authentication (no ROS_*; '
  'SSH shows only SSH-2.0-ROSSSH banner; serial is not an interactive CLI). '
  'QEMU expected outputs: W10-D b63 report and c5_cli.json (sha 77581978...).',
  '')
C('d', 'cli_official_mem_surface_unchanged',
  mem_sha == W63['mem_official'],
  'official main DB 1073741824.mem = %s (never modified)' % mem_sha,
  '10_health/guest_core_hashes.txt')

# ================= row e =================
sw13p = W + '/evidence/b63_sw13_compare.json'
tabp = W + '/evidence/b63_tab15_compare.json'
try:
    sw13 = json.load(open(sw13p))
except Exception:
    sw13 = {}
try:
    tab = json.load(open(tabp))
except Exception:
    tab = {}
C('e', 'qemu_sw13_48_probes_zero_diff',
  sw13.get('verdict') == 'PASS'
  and sw13.get('counts', {}).get('absent') == 40
  and sw13.get('console_crashed') == 0
  and sw13.get('probe_class_mismatches') == []
  and sw13.get('s1_mismatches') == [],
  'QEMU b63_sw13_compare.json: %s (sha %s)'
  % (sw13, sha_file(sw13p)[:16] if os.path.exists(sw13p) else 'MISSING'),
  '50_sw13/qemu_b63_sw13_compare.json')
C('e', 'qemu_tab15_15_of_15',
  tab.get('verdict') == 'PASS' and tab.get('bad') == [],
  'QEMU b63_tab15_compare.json: %s (sha %s)'
  % (tab, sha_file(tabp)[:16] if os.path.exists(tabp) else 'MISSING'),
  '50_sw13/qemu_b63_tab15_compare.json')
os.makedirs(B + '/50_sw13', exist_ok=True)
for src, dst in ((sw13p, 'qemu_b63_sw13_compare.json'),
                 (tabp, 'qemu_b63_tab15_compare.json'),
                 (W + '/evidence/b63_sw13.json', 'qemu_b63_sw13.json'),
                 (W + '/evidence/b63_tab15.json', 'qemu_b63_tab15.json')):
    if os.path.exists(src):
        open(os.path.join(B, '50_sw13', dst), 'w').write(open(src).read())
pc = dbg('busybox ps | busybox grep -E "parser|loader|net$" | busybox grep -v grep')
save('40_cli_parity', 'ps_parser_loader_net.txt', pc)
C('e', 'dbgsh_parser_loader_net_alive',
  'parser' in pc and 'loader' in pc and re.search(r'\bnet\b', pc) is not None,
  pc.replace('\n', ' | ')[:500], '40_cli_parity/ps_parser_loader_net.txt')
pid_parser = ''
for ln in pc.split('\n'):
    if 'parser' in ln:
        mm = re.match(r'\s*(\d+)', ln)
        if mm:
            pid_parser = mm.group(1)
            break
maps = dbg('busybox cat /proc/%s/maps 2>/dev/null | '
           'busybox grep -E "1073741824.mem|1342177280.mem" ; echo MAPS_DONE'
           % (pid_parser or '1'))
save('40_cli_parity', 'parser_maps_mems.txt', maps)
C('e', 'parser_maps_official_main_db_only',
  '1073741824.mem' in maps and '1342177280.mem' not in maps,
  'parser_pid=%s | %s' % (pid_parser or '?', maps.replace('\n', ' | ')[:400]),
  '40_cli_parity/parser_maps_mems.txt')
C('e', 'console_crash_zero',
  'Console has crashed' not in serial and 'Console has crashed' not in provlog,
  'serial/console crash marker absent; QEMU SW-13 no-crash applies by '
  'hash-parity.', 'serial/b63-boot63.log')
C('e', 'tabs_cli_s1_on_board', None,
  'PENDING-CREDENTIALS: on-board TAB-15/S1 seven-menu probes need CLI auth. '
  'QEMU b63 battery (48 probes, absent=40/empty=0/table=0, 0 mismatches) is '
  'applicable by hash-parity: production initrd 7872fb02 differs from QEMU '
  'initrd cf161100 only in portinfo.ko (board eth5 shim).', '')

# mirror serial analysis summary if present
sa = {}
try:
    sa = json.load(open(B + '/logs/serial_analysis_b63.json'))
except Exception:
    sa = {}
res['serial_analysis'] = sa
res['hashes'] = {'mem': mem_sha, 'init': init_sha, 'launcher': launcher_sha,
                 'provider': provider_sha, 'omcimain': omci_sha,
                 'trace': trace_sha, 'portinfo': portinfo_sha,
                 'net': net_sha, 'parser': parser_sha,
                 'loader': loader_sha, 'mproxy': mproxy_sha,
                 'libumsg': umsg_sha}
json.dump(res, open(B + '/result_b63.json', 'w'), indent=1,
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
print('RESULT', B + '/result_b63.json')
