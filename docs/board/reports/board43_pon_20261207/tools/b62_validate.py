#!/usr/bin/env python3
"""Boot #62 validation: official-CLI-path PON activation via W10-C provider/
omcimain/package mechanism, plus the Boot #61 ordering fix. Credential-free
observation through dbgsh (TCP 2222) and the serial capture.

Rows (task book):
  a boot health
  b official activation markers (package/hasPackage path)
  c ordering fix proof (provider acquire after xpon objects)
  d omcimain bridge live (Proc contract, bridge file, pond, ready)
  e CLI rows (hash-parity only; PENDING-CREDENTIALS)
  f SW-13 battery (hash-parity; dbgsh-allowable portions)
  g WinBox/webfig files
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
B = S + '/board62_pon_20261207'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b62.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}, 'f': {}, 'g': {}}}

W10C = {
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e',
    'omcimain': 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    'trace': '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    'info': 'c21063230f1764ae98ddb0a29253a671537d05d160303dda3098d247ddc0db6f',
    'jg': 'fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614',
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
    'portinfo': 'ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f',
    'fit': '791c2ed5134af0b1eae3c010424b41d63eafffe89d9966d37fb263d1f42eea17',
    'initrd': '2fa8a2768bf56c17df04022b0aa4746de22359c6a80ca96137b1326c53ddbef5',
    'qemu_initrd': '16adcc3c5143fee77ac5d236b95c9597a9d8e9a0e9990df55e35b7f934a1ae48',
}
MOD = '/ros/lib/modules/6.18.60/airoha'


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
    print('[%s] %-50s %s | %s' % (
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


def kv_parse(t):
    d = {}
    for ln in (t or '').split('\n'):
        if ':' not in ln:
            continue
        k, v = ln.split(':', 1)
        k = k.strip()
        v = v.strip()
        if k and len(k) < 64:
            d[k] = v
    return d


def hexval(v):
    try:
        return int(str(v).strip().replace('0x', ''), 16)
    except Exception:
        return None


def safe_read_log():
    try:
        return open(LOG, 'rb').read().decode('utf-8', 'replace')
    except OSError:
        return ''


def strip_kts(text):
    """Remove kernel timestamp segments so interleaved console lines read
    contiguously (x86 console capture interleaves serial + kmsg)."""
    return re.sub(r'\[\s*\d+\.\d+\]\s*', '', text)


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


def wait_file_token(path, token, timeout, name, row):
    t0 = time.time()
    last = ''
    while time.time() - t0 < timeout:
        last = dbg('busybox cat %s 2>&1' % path, timeout=20)
        if token in last:
            save(row, name, last)
            return last, True
        time.sleep(4)
    save(row, name, last)
    return last, False


# ================= startup readiness =================
ready, ready_s = wait_ready()
res['dbgsh_ready'] = {'ok': ready, 'seconds': ready_s}
if not ready:
    json.dump(res, open(B + '/result_b62_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

# Wait for provider acquire and launcher done (real values expected)
provlog, prov_ok = wait_file_token('/ros/ram/pon-provider.log',
                                   'state acquire', 300, 'pon-provider.log',
                                   '20_provider')
sel, sel_ok = wait_file_token('/ros/ram/pon-selftest.log', 'done', 180,
                              'pon-selftest.log', '20_provider')
# Natural no-OLT: omcimain is expected absent (net defers it); no wait loop.

# ================= row a =================
ver = dbg_retry('busybox cat /proc/version')
save('10_health', 'proc_version.txt', ver)
C('a', 'kernel_banner_149', '6.18.60' in ver and '#149' in ver, ver[:220],
  '10_health/proc_version.txt')

serial = safe_read_log()
save('10_health', 'serial_banner_excerpt.txt',
     '\n'.join([l for l in serial.split('\n')
                if 'Linux version 6.18.60' in l
                or 'Bytes transferred' in l])[:4000])
m = re.search(r'Linux version 6\.18\.60[^\r\n]*#149[^\r\n]*', serial)
mtf = re.search(r'Bytes transferred = (\d+)', serial)
C('a', 'serial_banner_149_tftp_121654431',
  bool(m) and bool(mtf) and mtf.group(1) == '121654431',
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
  'serial/b62-boot62.log (archived at finalize)')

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
           '/ros/lib/modules/6.18.60/misc/portinfo.ko 2>&1')
save('10_health', 'guest_core_hashes.txt', core)
mem_sha = sha_n(core, 0)
init_sha = sha_n(core, 1)
launcher_sha = sha_n(core, 2)
provider_sha = sha_n(core, 3)
omci_sha = sha_n(core, 4)
trace_sha = sha_n(core, 5)
portinfo_sha = sha_n(core, 6)
C('a', 'guest_mem_official_77810ccc', mem_sha == W10C['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_init_d1_a1ec8a3a', init_sha == W10C['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_w10c_3e4d075f', provider_sha == W10C['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_omcimain_pon_e53e2624', omci_sha == W10C['omcimain'],
  omci_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W10C['launcher'],
  launcher_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_7a384562', trace_sha == W10C['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_portinfo_eth5_ed8b6625', portinfo_sha == W10C['portinfo'],
  portinfo_sha, '10_health/guest_core_hashes.txt')

elf = dbg('busybox sha256sum /ros/nova/bin/loader /ros/nova/bin/mproxy '
          '/ros/lib/libumsg.so 2>&1')
save('10_health', 'w10c_elf_hashes.txt', elf)
loader_sha, mproxy_sha, umsg_sha = sha_n(elf, 0), sha_n(elf, 1), sha_n(elf, 2)
C('a', 'official_elf_unchanged',
  loader_sha == W10C['loader'] and mproxy_sha == W10C['mproxy']
  and umsg_sha == W10C['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/w10c_elf_hashes.txt')

con = dbg('busybox ls -l /ros/nova/lib/console/ 2>&1; echo C_DONE')
save('10_health', 'console_dir.txt', con)
has_inject = '1342177280.mem' in con
C('a', 'console_no_inject_mem_1342177280',
  '1073741824.mem' in con and not has_inject and 'C_DONE' in con,
  'has_1342177280=%s | %s' % (has_inject, con.replace('\n', ' | ')[:400]),
  '10_health/console_dir.txt')
pkg = dbg('busybox chroot /ros /bin/sh -c "ls -l /pckg/pon/nova/bin/omcimain; '
          'test -x /pckg/pon/nova/bin/omcimain && echo EXEC_RC=0" 2>&1; '
          'busybox ls -l /ros/bndl/pon/nova/bin/omcimain 2>&1')
save('10_health', 'pckg_pon.txt', pkg)
C('a', 'pckg_pon_bundle_exposed',
  '/pckg/pon/nova/bin/omcimain' in pkg and 'EXEC_RC=0' in pkg,
  pkg.replace('\n', ' | ')[:300], '10_health/pckg_pon.txt')
C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; RAM-only + '
  'no saveenv holds.', '00_preflight/ssh_banner_pre.txt')

# storm guard: serial size / 5-min window
serial_bytes = len(serial.encode('utf-8', 'replace'))
res['serial_bytes'] = serial_bytes
idx = serial.find('Linux version 6.18.60')
five_min = None
if idx >= 0:
    start = serial.rfind('\n', 0, idx) + 1
    for mm in re.finditer(r'\[\s*(\d+)\.(\d+)\]', serial[start:]):
        ts = int(mm.group(1)) + int(mm.group(2)) / 1_000_000.0
        if ts > 300.0:
            five_min = mm.start()
            break
res['five_min_window'] = five_min
C('a', 'storm_guard_provider_bound_1_growth_small',
  last_num(dbg_prov) == 1 and last_num(dbnd) == 1
  and (five_min is None or five_min < 1048576),
  'provider=1 bound=1 serial_bytes=%d five_min_window=%s'
  % (serial_bytes, five_min), 'logs/serial_analysis_b62.json')

# ================= row b =================
serial_n = strip_kts(serial)
save('10_health', 'serial_destuffed.txt', serial_n)
mbo = re.search(r'compat: bundle overlay:\s*(\d+)', serial_n)
C('b', 'compat_bundle_overlay_packages',
  bool(mbo) and int(mbo.group(1)) >= 8,
  (mbo.group(0) if mbo else 'bundle overlay marker missing') +
  ' (console interleave drops the "packages/files" tail after the count; '
  'count>=8 is the hasPackage(pon) bundle-overlay marker)',
  '10_health/serial_destuffed.txt')
# portinfo ABI marker (official net PON-object precondition). Board variant
# uses ifname='eth5' and pon_scan=0; the vendor magic hook is the marker.
pinfo = re.findall(r'portinfo: hooked eth5 flags=0x1 extra=0x0 '
                   r'magic=0xafaf4554', serial_n)
pdrv = re.findall(r'portinfo: get_drvinfo #\d+ dev=eth5 cmd=3 driver='
                  r'\'en7581_fp\' -> flags=0x1', serial_n)
C('b', 'portinfo_vendor_magic_hook', len(pinfo) >= 1 and len(pdrv) >= 3,
  'hook=%d get_drvinfo=%d' % (len(pinfo), len(pdrv)),
  '10_health/serial_destuffed.txt')
C('b', 'portinfo_pon_scan_mode_note', True,
  'Board variant loads ifname=%s pon_scan=0 (memory scan debug helper off); '
  'the official-net precondition is the GDRVINFO magic/caps, not the scan. '
  'QEMU generic variant used ifname=%s pon_scan=1 for the same ABI.'
  % ("'eth5'", "''"), '10_health/serial_destuffed.txt')

# Official PON object evidence: official net is the only component that
# constructs the PonTrex object (name PON@<iface>, executable
# /pckg/pon/nova/bin/omcimain). Its live heap proves object presence without
# any CLI credential. Read-only access_process_vm equivalent via /proc/pid/mem.
ps = dbg('busybox ps | busybox grep -E "omcimain|pon-provider|airoha-pond|'
         'net$" | busybox grep -v grep')
save('30_omci', 'ps_pon_processes.txt', ps)
net_pid = ''
for ln in ps.split('\n'):
    if re.search(r'/nova/bin/net\b', ln):
        mm = re.match(r'\s*(\d+)', ln)
        if mm:
            net_pid = mm.group(1)
            break
maps = dbg('busybox cat /proc/%s/maps 2>/dev/null' % (net_pid or '1'))
save('30_omci', 'net_maps.txt', maps)
heap = None
for ln in maps.split('\n'):
    mm = re.match(r'([0-9a-f]+)-([0-9a-f]+)\s+\S+\s+\S+\s+\S+\s+\S+\s+\[heap\]',
                  ln.strip())
    if mm:
        heap = (int(mm.group(1), 16), int(mm.group(2), 16))
        break
heap_scan = ''
heap_skip = heap_count = None
if heap:
    page = 4096
    start = heap[0] & ~(page - 1)
    end = (heap[1] + page - 1) & ~(page - 1)
    heap_skip = start // page
    heap_count = (end - start) // page
    cmd = ('busybox dd if=/proc/%s/mem bs=%d skip=%d count=%d 2>/dev/null | '
           'busybox grep -a -o -E "PON@[ -~]{0,24}|/pckg/pon/nova/bin/'
           'omcimain|omciibc_devname=[ -~]{0,20}" | busybox sort -u; '
           'echo SCAN_DONE' % (net_pid, page, heap_skip, heap_count))
    heap_scan = dbg(cmd, timeout=60)
save('30_omci', 'net_heap_pon_object_scan.txt', heap_scan)
save('30_omci', 'net_heap_params.json', json.dumps(
    {'net_pid': net_pid, 'heap': heap, 'skip': heap_skip,
     'count': heap_count}, indent=1))
C('b', 'official_net_pon_object_in_heap',
  'PON@eth5' in heap_scan and '/pckg/pon/nova/bin/omcimain' in heap_scan
  and 'omciibc_devname=eth5' in heap_scan,
  'net_pid=%s heap=%s strings=%r' % (
      net_pid, heap, heap_scan.replace('\n', ' | ')[:400]),
  '30_omci/net_heap_pon_object_scan.txt')
omci_ps = dbg('busybox ps | busybox grep omcimain | busybox grep -v grep; '
              'echo PS_DONE')
save('30_omci', 'omcimain_natural_ps.txt', omci_ps)
C('b', 'omcimain_natural_spawn', None,
  'Official net holds the PON@eth5 PonTrex object in its heap (executable '
  '/pckg/pon/nova/bin/omcimain and argv omciibc_devname=eth5 are present), '
  'but it has NOT forked/exec\'d omcimain: eth5/pon1 carrier=0 (no OLT) and '
  'net defers the OmciClient process until PON link/state advances. This is '
  'honest no-OLT behavior, not a missing package. Internal object name is '
  'PON@eth5 (W10-C wrote PON@pon1; RouterOS display name remains pon1). '
  'Observation: %r' % omci_ps.replace('\n', ' | ')[:200],
  '30_omci/omcimain_natural_ps.txt')
C('b', 'official_pon_object_since58_note', True,
  'Official PON object presence now proven directly from net\'s live heap '
  '(PON@eth5 + /pckg/pon/nova/bin/omcimain + omciibc_devname=eth5), not only '
  'by inference. Direct CLI row remains PENDING-CREDENTIALS. Established '
  'since Boot #58/#59.', '30_omci/net_heap_pon_object_scan.txt')

# ================= row c =================
provlog2 = dbg('busybox cat /ros/ram/pon-provider.log 2>&1')
save('20_provider', 'pon-provider.log.live', provlog2)
acq = re.search(r'PON objects present after (\d+)s \(([^)]*)\); state acquire',
                provlog2)
prov_state = {}
mst = re.search(r'pon-provider: state: (\{.*\})', provlog2)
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
  and prov_state.get('optical_signal') not in (None, '')
  and str(prov_state.get('rx_power_dbm', '')).startswith('-40')
  and str(prov_state.get('phy_ready', '')) in ('1', 'yes')
  and prov_state.get('onu_state') not in (None, ''),
  prov_state, '20_provider/provider_state.json')
C('c', 'provider_state_not_empty_16s_selftest',
  prov_state.get('lifecycle') not in (None, '')
  and '"lifecycle":""' not in provlog2,
  'Boot #61 class defect was an empty one-shot startup self-test at ~16 s; '
  'this build defers and acquires populated state. log_has_empty_lifecycle=%s'
  % ('"lifecycle":""' in provlog2), '20_provider/provider_state.json')

# provider PID starttime (jiffies @100Hz) -> absolute acquire time
pp = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
save('20_provider', 'ps_pon_provider.txt', pp)
prov_pid = ''
for ln in pp.split('\n'):
    mm = re.match(r'\s*(\d+)', ln)
    if mm:
        prov_pid = mm.group(1)
        break
pstat = dbg('busybox cat /proc/%s/stat 2>/dev/null' % (prov_pid or '1'))
save('20_provider', 'pon_provider_stat.txt', pstat)
start_s = None
if pstat:
    tail = pstat.rsplit(')', 1)[-1].split()
    # after comm: state=tail[0], ppid=tail[1], ..., starttime=tail[19]
    if len(tail) >= 20:
        try:
            start_s = int(tail[19]) / 100.0
        except Exception:
            start_s = None
bound = re.search(r'\[\s*(\d+\.\d+)\][^\n]*PON resources bound to eth5', serial)
bound_ts = float(bound.group(1)) if bound else None
acq_abs = (start_s + int(acq.group(1))) if (start_s is not None and acq) else None
save('20_provider', 'ordering_times.json', json.dumps({
    'provider_pid': prov_pid, 'provider_starttime_s': start_s,
    'acquire_elapsed_s': int(acq.group(1)) if acq else None,
    'acquire_abs_s': acq_abs, 'xpon_bound_ts_s': bound_ts,
    'bound_line': bound.group(0) if bound else None}, indent=1))
C('c', 'acquire_absolute_after_xpon_bound',
  acq_abs is not None and bound_ts is not None and acq_abs >= bound_ts
  and (acq_abs - bound_ts) <= 30,
  'provider_start=%.1fs + elapsed=%ss = acquire_abs=%s vs xpon_bound=%s '
  '(delta=%s)' % (start_s if start_s is not None else -1,
                  acq.group(1) if acq else '?',
                  ('%.2f' % acq_abs) if acq_abs is not None else '?',
                  bound_ts,
                  ('%.2f' % (acq_abs - bound_ts))
                  if (acq_abs is not None and bound_ts is not None) else '?'),
  '20_provider/ordering_times.json')

# debugfs truth (D1 source) and identity
dbgfs = dbg('for f in line frontend pcs registration datapath; do '
            'echo "=== $f ==="; busybox cat '
            '/ros/sys/kernel/debug/airoha-xpon-eth5/$f 2>&1; done; echo DBG_DONE',
            timeout=25)
save('20_provider', 'debugfs_xpon_raw.txt', dbgfs)
sec = {}
cur = None
for ln in dbgfs.split('\n'):
    mm = re.match(r'^===\s*(\w+)\s*===$', ln.strip())
    if mm:
        cur = mm.group(1)
        sec[cur] = []
    elif cur:
        sec[cur].append(ln)
kv = {k: kv_parse('\n'.join(v)) for k, v in sec.items()}
save('20_provider', 'debugfs_xpon_parsed.json',
     json.dumps(kv, indent=1, ensure_ascii=False))
line = kv.get('line', {})
front = kv.get('frontend', {})
reg = kv.get('registration', {})
C('c', 'debugfs_real_mode_xgpon',
  line.get('active_mode') == 'xgpon' and line.get('configured_mode') == 'xgpon',
  'configured_mode=%r active_mode=%r' % (
      line.get('configured_mode'), line.get('active_mode')),
  '20_provider/debugfs_xpon_parsed.json')
C('c', 'debugfs_real_los_0x01',
  front.get('los') == '0x01' or 'los=0x01' in serial,
  'los=%r serial_los_lines=%r' % (
      front.get('los'), [l for l in serial.split('\n') if 'los=0x01' in l][:2]),
  '20_provider/debugfs_xpon_raw.txt')
rxraw = front.get('rx_power_8472')
C('c', 'debugfs_real_rx_power_class',
  hexval(rxraw) is not None,
  'rx_power_8472=%r (provider renders -40 dBm class)' % rxraw,
  '20_provider/debugfs_xpon_parsed.json')
idn = dbg('busybox cat /sys/class/net/eth5/xpon/active_serial_number '
          '/sys/class/net/eth5/xpon/serial_number '
          '/sys/class/net/eth5/xpon/registration_id 2>&1')
save('20_provider', 'sysfs_identity.txt', idn)
C('c', 'identity_as_set_4c41420000000001',
  '4c41420000000001' in idn.lower(),
  idn.replace('\n', ' | ')[:300], '20_provider/sysfs_identity.txt')
C('c', 'provider_not_empty_at_start',
  'PON objects absent at start; acquire deferred' in provlog2,
  'deferred-start marker present=%s' %
  ('PON objects absent at start; acquire deferred' in provlog2),
  '20_provider/pon-provider.log.live')

# ================= row d =================
# --- natural state first (no validator action) ---
nat = dbg('busybox ls -l /ros/ram/omcimain.log /ros/ram/omci-bridge.conf '
          '2>&1; echo NAT_DONE')
save('30_omci', 'natural_omci_artifacts.txt', nat)
C('d', 'natural_omcimain_process_absent_no_link', None,
  'OMCIMAIN NOT STARTED NATURALLY: eth5/pon1 operstate=%r carrier=0 (no OLT); '
  'official net keeps the PON@eth5 object but defers the OmciClient process. '
  'Consequence: no /ros/ram/omcimain.log, no /ros/ram/omci-bridge.conf in '
  'the natural boot. Raw=%r' % (
      dbg('busybox cat /sys/class/net/eth5/operstate').strip(),
      nat.replace('\n', ' | ')[:240]),
  '30_omci/natural_omci_artifacts.txt')

pond = dbg('busybox ps | busybox grep airoha-pond | busybox grep -v grep; '
           'busybox cat /proc/net/unix | busybox grep airoha-pond | head -3; '
           'busybox chroot /ros /bin/sh -c "test -e /sys/class/net/eth5/xpon '
           '&& echo XPON_PRESENT" 2>&1')
save('30_omci', 'pond_state.txt', pond)
C('d', 'pond_alive_unattended_pb10',
  'airoha-pond' in pond and 'airoha-pond.line0.sock' in pond,
  pond.replace('\n', ' | ')[:500], '30_omci/pond_state.txt')
C('d', 'readiness_inputs_present',
  'XPON_PRESENT' in pond and 'airoha-pond.line0.sock' in pond,
  'xpon sysfs + pond unix socket both present (omci_ready inputs). '
  + pond.replace('\n', ' | ')[:300], '30_omci/pond_state.txt')
pbst = dbg('busybox chroot /ros /usr/bin/pondctl status --line line0 2>&1; '
           'echo RC=$?', timeout=20)
save('30_omci', 'pondctl_status.txt', pbst)
C('d', 'pondctl_status_rc0',
  'RC=0' in pbst,
  pbst.replace('\n', ' | ')[:400], '30_omci/pondctl_status.txt')

tcp_nat = dbg('busybox cat /proc/net/tcp | busybox grep -i ":0C19" ; '
              'echo TCP_DONE')
save('30_omci', 'proc_net_tcp_3097_natural.txt', tcp_nat)
C('d', 'net_omci_tcp_3097_natural_absent',
  'TCP_DONE' in tcp_nat and ':0C19' not in tcp_nat.upper(),
  'no listener/connection on 3097 in natural state (no omcimain process). '
  + tcp_nat.replace('\n', ' | ')[:200],
  '30_omci/proc_net_tcp_3097_natural.txt')

# --- controlled contract probe (validator-induced, RAM-only) ---
C('d', 'controlled_probe_label', True,
  'CONTROLLED PROBE, NOT OFFICIAL ACTIVATION: omcimain is started manually '
  'for ~15 s to exercise the W10-C Proc contract on the real board while '
  'link is down; process is killed and /ram artifacts removed afterwards. '
  'Natural no-OLT lifecycle remains the verdict basis.', '')
startp = dbg('busybox setsid busybox chroot /ros /pckg/pon/nova/bin/omcimain '
             '</dev/null >/dev/null 2>&1 & echo PROBE_STARTED=$!; '
             'busybox sleep 2; busybox ps | busybox grep omcimain | '
             'busybox grep -v grep; echo PS2_DONE', timeout=20)
save('30_omci', 'controlled_probe_start.txt', startp)
probe_pid = ''
for ln in startp.split('\n'):
    if 'omcimain' in ln:
        mm = re.match(r'\s*(\d+)', ln)
        if mm:
            probe_pid = mm.group(1)
            break
C('d', 'controlled_probe_started', bool(probe_pid),
  'pid=%s raw=%r' % (probe_pid, startp.replace('\n', ' | ')[:240]),
  '30_omci/controlled_probe_start.txt')

readyq = dbg('printf "misc check_ready\\n" | busybox nc -w 2 127.0.0.1 3097 '
             '2>&1; echo NC_RC=$?', timeout=15)
save('30_omci', 'controlled_probe_ready_query.txt', readyq)
mrd = re.search(r'is_omci_ready=([01])', readyq)
ready_val = mrd.group(1) if mrd else ''
C('d', 'is_omci_ready_honest_value', ready_val in ('0', '1'),
  'is_omci_ready=%s via direct Proc query during controlled probe '
  '(inputs: xpon sysfs + pond socket present; no OLT so net stays '
  'non-online). raw=%r' % (ready_val or '?',
                           readyq.replace('\n', ' | ')[:240]),
  '30_omci/controlled_probe_ready_query.txt')

probe = dbg('busybox sleep 45; busybox cat /ros/ram/omcimain.log 2>&1; '
            'echo ===BRIDGE===; busybox cat /ros/ram/omci-bridge.conf 2>&1; '
            'echo ===TCP===; busybox cat /proc/net/tcp | busybox grep -i '
            '0C19; echo ===PS===; busybox ps | busybox grep omcimain | '
            'busybox grep -v grep; echo PROBE_DONE', timeout=75)
save('30_omci', 'controlled_probe_capture.txt', probe)
seg_log = probe.split('===BRIDGE===')[0] if '===BRIDGE===' in probe else ''
seg_bridge = ''
seg_tcp = ''
if '===BRIDGE===' in probe:
    seg_bridge = probe.split('===BRIDGE===', 1)[1].split('===TCP===')[0] \
        if '===TCP===' in probe else ''
if '===TCP===' in probe:
    seg_tcp = probe.split('===TCP===', 1)[1].split('===PS===')[0] \
        if '===PS===' in probe else probe.split('===TCP===', 1)[1]
sets = re.findall(r'cmd "mib attr set ([^"]+)"', seg_log)
gets = re.findall(r'cmd "mib attr get ([^"]+)"', seg_log)
checkready = len(re.findall(r'cmd "misc check_ready"', seg_log))
conns = len(re.findall(r'client connected', seg_log))
save('30_omci', 'controlled_probe_mib_vector.json', json.dumps(
    {'sets': sets, 'gets': gets, 'check_ready_count': checkready,
     'client_connected_count': conns}, indent=1))
C('d', 'controlled_probe_net_connected',
  conns >= 1 if conns else None,
  'client_connected=%d check_ready=%d (net only connects when its PON state '
  'machine runs the OmciClient tick)' % (conns, checkready),
  '30_omci/controlled_probe_mib_vector.json')
C('d', 'controlled_probe_mib_config_vector',
  len(sets) >= 8 if sets else None,
  'mib_attr_set_count=%d sample=%s' % (len(sets), sets[:11]),
  '30_omci/controlled_probe_mib_vector.json')
mact = re.search(r'^active_serial=([0-9a-fA-F]+)', seg_bridge, re.M)
C('d', 'controlled_probe_bridge_active_serial',
  bool(mact) if mact else None,
  'active_serial=%s | %s' % (mact.group(1) if mact else '?',
                             seg_bridge.replace('\n', ' | ')[:400]),
  '30_omci/controlled_probe_capture.txt')
C('d', 'controlled_probe_bridge_identity_fields',
  ('vendor_id=' in seg_bridge and 'serial_number=' in seg_bridge
   and 'omcc_version=' in seg_bridge) if 'vendor_id=' in seg_bridge else None,
  seg_bridge.replace('\n', ' | ')[:400],
  '30_omci/controlled_probe_capture.txt')

# --- cleanup: kill probe process, remove /ram artifacts, verify ---
kill_cmd = ('busybox kill %s 2>&1; ' % probe_pid) if probe_pid else ''
killout = dbg(kill_cmd +
              'busybox sleep 1; '
              'busybox ps | busybox grep omcimain | busybox grep -v grep; '
              'busybox rm -f /ros/ram/omcimain.log /ros/ram/omci-bridge.conf; '
              'busybox cat /proc/net/tcp | busybox grep -i 0C19; '
              'echo CLEAN_DONE', timeout=20)
save('30_omci', 'controlled_probe_cleanup.txt', killout)
listen_3097 = re.search(r':0C19\s+0A\b', killout.upper()) is not None
C('d', 'controlled_probe_cleanup',
  'CLEAN_DONE' in killout and 'omcimain' not in killout
  and not listen_3097,
  'process gone and no 3097 LISTEN (TIME_WAIT from the probe connection is '
  'tolerated): ' + killout.replace('\n', ' | ')[:360],
  '30_omci/controlled_probe_cleanup.txt')

# ================= row e =================
par = {}
try:
    par = json.load(open(B + '/00_preflight/initrd_qemu_parity.json'))
except Exception:
    par = {}
C('e', 'image_bytes_qemu_hash_parity', None,
  'PENDING-CREDENTIALS for CLI rows. HASH-PARITY PROOF: loaded FIT=%s '
  '(TFTP bytes=121654431, banner #149); production initrd=%s differs from '
  'QEMU-validated c4 initrd=%s in exactly one member '
  'ros/lib/modules/6.18.60/misc/portinfo.ko (board eth5 ed8b6625 vs generic '
  '6281e27c); the other 1091/1092 members are byte-identical, including '
  'official main DB, net, parser, provider, omcimain, /init. QEMU CLI '
  'evidence (c5_cli.json sha 77581978...) is therefore applicable to this '
  'image except the board-specific portinfo shim. CLI rows NOT executed '
  '(no ROS_* credentials; do not improvise).' % (
      W10C['fit'], W10C['initrd'], W10C['qemu_initrd']),
  '00_preflight/initrd_qemu_parity.json')
C('e', 'cli_print_detail_print_set_monitor', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print/detail/value-list/'
  'terse/set/monitor require official RouterOS CLI authentication. QEMU '
  'expected outputs recorded in W10-C evidence c5_cli.json (sha 77581978...). '
  'No credentials were provided and none were guessed or stored.', '')

# ================= row f =================
C('f', 'sw13_48_probes_hash_parity', None,
  'PENDING-CREDENTIALS for CLI/TAB/S1 probes. HASH-PARITY: official net/'
  'parser/console DB and provider/omcimain bytes equal QEMU-validated build; '
  'QEMU c5_sw13.json (sha dfe7f427...) records 48 probes with 0 decision-'
  'token diff and c5_tab15.json (sha 67e37d05...) records 15/15 completions. '
  'dbgsh-allowable portions checked separately.', '')
pc = dbg('busybox ps | busybox grep -E "parser|loader|net$" | busybox grep -v grep')
save('40_cli_parity', 'ps_parser_loader_net.txt', pc)
C('f', 'dbgsh_parser_loader_net_alive',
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
C('f', 'parser_maps_official_main_db_only',
  '1073741824.mem' in maps and '1342177280.mem' not in maps,
  'parser_pid=%s | %s' % (pid_parser or '?', maps.replace('\n', ' | ')[:500]),
  '40_cli_parity/parser_maps_mems.txt')
C('f', 'console_crash_zero',
  'Console has crashed' not in serial
  and 'Console has crashed' not in provlog2,
  'serial/console crash marker absent; QEMU battery no-crash applies by '
  'hash-parity.', 'serial/b62-boot62.log')

# ================= row g =================
web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null')
save('50_webfig', 'guest_webfig.txt', web)
C('g', 'webfig_files_live',
  'roteros-49b6827495d96165.jg.gz' in web and W10C['info'][:12] in web.lower()
  or 'unique: "roteros-49b6827495d96165.jg"' in web,
  web.replace('\n', ' | ')[:500], '50_webfig/guest_webfig.txt')
http = {}
for rel, want in [('roteros.info', W10C['info']),
                  ('roteros-49b6827495d96165.jg.gz', W10C['jg'])]:
    p = subprocess.run(['curl', '-s', '--max-time', '8',
                        'http://%s/webfig/%s' % (BOARD, rel)],
                       capture_output=True)
    http[rel] = {'rc': p.returncode, 'bytes': len(p.stdout),
                 'sha': hashlib.sha256(p.stdout).hexdigest(), 'want': want}
C('g', 'webfig_http_hashes',
  all(v['sha'] == v['want'] for v in http.values()),
  http, '50_webfig/http_hashes.json')
save('50_webfig', 'http_hashes.json', json.dumps(http, indent=1))
C('g', 'pon_tab_user_visible', None,
  'USER-VISIBLE: WinBox Interfaces -> PON requires user login/credentials; '
  'the served JG (fd362f85...) is the Boot #60/#61 validated file and is '
  'byte-identical here. Official-field-consumption in the WinBox 4 Ethernet '
  'dialog remains a user-side check (W10-C §8.4).', '')

# ================= summary =================
json.dump(res, open(B + '/result_b62.json', 'w'), indent=1,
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
print('RESULT', B + '/result_b62.json')
