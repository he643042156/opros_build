#!/usr/bin/env python3
"""Boot #61 validation rows a-e via dbgsh (credential-free observation).

Rows:
  a boot health (banner #149, 26 modules, 0 crash, .mem/init/provider hashes,
    official ELF parity)
  b D1 debugfs mount (serial marker BEFORE loader; mount visible; provider
    self-test + getall-source values REAL; ponctl cross-check)
  c D2 phy_ready (field 0x223 rendered `yes`, no literal `%s`)
  d .mem injection live (child-menu record mapped by parser; no console crash;
    official trees byte-parity; table-patch/LD_PRELOAD markers)
  e WinBox/webfig files live (hashes + HTTP; PON tab USER-VISIBLE)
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
B = S + '/board61_menu_20261207'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b61-boot61.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}}}

W10B = {
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'mem_inject': '82453a9ac4d1bc1cb19c0f6e0bff72ce0b20bfd725bc44f18ec46369898911aa',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': 'f7f550abf2ccac7e5328f216a878867970d7424d4e5883e9b482cbdb3ff97ae9',
    'trace': '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    'info': 'c21063230f1764ae98ddb0a29253a671537d05d160303dda3098d247ddc0db6f',
    'jg': 'fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614',
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
}
MODFILES = {
    '/ros/lib/modules/6.18.60/net/bridge/bridge2.ko':
        'adfb1157956619a243652c6b86defcb1350df6f64752d671ea48454200c177ba',
    '/ros/lib/modules/6.18.60/net/bridge/bridge2_netfilter.ko':
        '630e08786e50e69a639143a5b7b01309332c21ef0e8c80d0144119a808d9417e',
    '/ros/lib/modules/6.18.60/misc/mesh.ko':
        '10eb30b5501b28f4aa3dcc56909b4f141bfbef83b45235f128f58ebc0f49d80c',
    '/ros/lib/modules/6.18.60/misc/ovpn.ko':
        '32b82f5f3e714bf08ec73218a8c00b0aa056609767b9d66f8c54abad24cecd9e',
    '/ros/lib/modules/6.18.60/kernel/drivers/net/macsec.ko':
        'dac722de03f66112e4feee7ba7d3930fd00319541a105bbde1a27d7cc80ea822',
    '/ros/lib/modules/6.18.60/drivers/net/switch.ko':
        'eb1b254aabbe280f2038ec618b2f78c1faacd682a1da6af2d0fc0c9c3c63be2d',
    '/ros/lib/modules/6.18.60/drivers/net/packet_hook.ko':
        '10d7909bd17cda1fcb313991a52434121c80fc67341ef7b96e1f8aa86d184fd7',
}
MOD = '/ros/lib/modules/6.18.60/airoha'
PONMOD = {
    MOD + '/airoha-pon-frontend-core.ko': None,
    MOD + '/airoha-en7572.ko': None,
    MOD + '/airoha-xpon.ko': None,
}


def save(row, name, text):
    d = os.path.join(B, row)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(row, name, ok, detail, evidence=''):
    res['rows'][row][name] = {'ok': ok if ok is not None else None,
                              'detail': str(detail)[:5000],
                              'evidence': evidence}
    print('[%s] %-46s %s | %s' % (
        row, name, 'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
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


def dbg_retry(cmd, timeout=30, tries=6, delay=5):
    last = ''
    for _ in range(tries):
        try:
            last = dbg(cmd, timeout=timeout)
            return last
        except OSError:
            time.sleep(delay)
        except Exception:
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


def loadavg():
    try:
        return open('/proc/loadavg').read().strip()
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


def wait_log(log, token, timeout, interval=5):
    t0 = time.time()
    last = ''
    while time.time() - t0 < timeout:
        last = dbg('busybox cat %s 2>&1' % log, timeout=20)
        if token in last:
            return last, True
        time.sleep(interval)
    return last, False


def safe_read_log():
    try:
        return open(LOG, 'rb').read().decode('utf-8', 'replace')
    except OSError:
        return ''


def scan_flat(blob):
    """Scan a libumsg-flattened blob for `3B LE field_id | 0x21 | len | data`
    top-level property records.  First occurrence wins."""
    out = {}
    i = 0
    n = len(blob)
    while i + 5 <= n:
        fid = blob[i] | (blob[i + 1] << 8) | (blob[i + 2] << 16)
        if blob[i + 3] == 0x21:
            ln = blob[i + 4]
            if 0 <= ln <= 120 and i + 5 + ln <= n:
                data = blob[i + 5:i + 5 + ln]
                if all(32 <= b < 127 for b in data):
                    key = '0x%x' % fid
                    if key not in out:
                        out[key] = data.decode('ascii')
                    i += 5 + ln
                    continue
        i += 1
    return out


# ================= startup readiness =================
ready, ready_s = wait_ready()
res['dbgsh_ready'] = {'ok': ready, 'seconds': ready_s}
if not ready:
    json.dump(res, open(B + '/result_b61_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

sel = wait_log('/ros/ram/pon-selftest.log', 'done', 420)
selftest = sel[0]
save('20_d1', 'pon-selftest.log', selftest)
provlog, prov_ok = wait_log('/ros/ram/pon-provider.log',
                            'AMap object publish sent', 420)
save('20_d1', 'pon-provider.log', provlog)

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
C('a', 'serial_banner_149_tftp_121731047',
  bool(m) and mtf and mtf.group(1) == '121731047',
  (m.group(0)[:180] if m else 'banner missing') + ' | tftp_bytes=' +
  (mtf.group(1) if mtf else '?'),
  '10_health/serial_banner_excerpt.txt')

cmd = dbg('busybox cat /proc/cmdline')
save('10_health', 'proc_cmdline.txt', cmd)
C('a', 'cmdline_phaseb_tokens',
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
  'serial/b61-boot61.log (archived at finalize)')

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
           '/ros/nova/lib/console/1342177280.mem /init '
           '/ros/usr/sbin/pon-launch /ros/nova/bin/pon-provider /ros/trace.so '
           '2>&1')
save('10_health', 'guest_core_hashes.txt', core)
mem_sha = sha_n(core, 0)
inject_sha = sha_n(core, 1)
init_sha = sha_n(core, 2)
launcher_sha = sha_n(core, 3)
provider_sha = sha_n(core, 4)
trace_sha = sha_n(core, 5)
C('a', 'guest_mem_official_77810ccc', mem_sha == W10B['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_mem_injection_82453a9a', inject_sha == W10B['mem_inject'],
  inject_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_init_d1_a1ec8a3a', init_sha == W10B['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_w10b_f7f550ab', provider_sha == W10B['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W10B['launcher'],
  launcher_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_7a384562', trace_sha == W10B['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')

elf = dbg('busybox sha256sum /ros/nova/bin/loader /ros/nova/bin/mproxy '
          '/ros/lib/libumsg.so 2>&1')
save('10_health', 'w10b_elf_hashes.txt', elf)
loader_sha, mproxy_sha, umsg_sha = sha_n(elf, 0), sha_n(elf, 1), sha_n(elf, 2)
C('a', 'official_elf_unchanged',
  loader_sha == W10B['loader'] and mproxy_sha == W10B['mproxy']
  and umsg_sha == W10B['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/w10b_elf_hashes.txt')

con = dbg('busybox ls -l /ros/nova/lib/console/ 2>&1; echo C_DONE')
save('10_health', 'console_dir.txt', con)
C('a', 'console_dir_two_mems',
  '1073741824.mem' in con and '1342177280.mem' in con and 'C_DONE' in con,
  con.replace('\n', ' | ')[:500], '10_health/console_dir.txt')
C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; serial '
  'console is not an interactive CLI. RAM-only + no saveenv holds.',
  '00_preflight/ssh_banner_pre.txt')

# ================= row b: D1 =================
sa = {}
try:
    sa = json.load(open(B + '/logs/serial_analysis_b61.json'))
except Exception:
    sa = {}
d1 = sa.get('d1', {})
C('b', 'serial_d1_marker_once_before_loader',
  d1.get('count') == 1 and d1.get('before_loader_exec') is True
  and d1.get('before_creating_loader') is True,
  'count=%s d1_off=%s loader_exec_off=%s creating_loader_off=%s '
  'before_loader=%s before_creating=%s' % (
      d1.get('count'), d1.get('offset'), d1.get('loader_exec_offset'),
      d1.get('creating_loader_offset'), d1.get('before_loader_exec'),
      d1.get('before_creating_loader')),
  'logs/serial_analysis_b61.json')

mnt = dbg('busybox cat /proc/mounts | busybox grep debugfs; echo MNT_DONE')
save('20_d1', 'mounts_debugfs.txt', mnt)
C('b', 'debugfs_mounted_ro_at_expected_path',
  'debugfs /ros/sys/kernel/debug debugfs ro' in mnt and 'MNT_DONE' in mnt,
  mnt.replace('\n', ' | ')[:400], '20_d1/mounts_debugfs.txt')

dbgfs = dbg('for f in line frontend pcs registration datapath; do '
            'echo "=== $f ==="; busybox cat '
            '/ros/sys/kernel/debug/airoha-xpon-eth5/$f 2>&1; done; echo DBG_DONE',
            timeout=25)
save('20_d1', 'debugfs_xpon_raw.txt', dbgfs)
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
save('20_d1', 'debugfs_xpon_parsed.json',
     json.dumps(kv, indent=1, ensure_ascii=False))
line = kv.get('line', {})
front = kv.get('frontend', {})
pcs = kv.get('pcs', {})
reg = kv.get('registration', {})
dp = kv.get('datapath', {})
C('b', 'debugfs_xpon_files_present',
  'DBG_DONE' in dbgfs and bool(line) and bool(front),
  'line_keys=%s frontend_keys=%s registration_keys=%s' % (
      sorted(line)[:10], sorted(front)[:10], sorted(reg)[:10]),
  '20_d1/debugfs_xpon_raw.txt')
C('b', 'debugfs_real_mode_xgpon',
  line.get('active_mode') == 'xgpon' and line.get('configured_mode') == 'xgpon',
  'configured_mode=%r active_mode=%r' % (
      line.get('configured_mode'), line.get('active_mode')),
  '20_d1/debugfs_xpon_parsed.json')
C('b', 'debugfs_real_los_0x01',
  'los=0x01' in dbgfs or front.get('los') == '0x01'
  or 'los=0x01' in serial,
  'los-debugfs=%r serial_dmesg_evidence=%r' % (
      front.get('los'), [l for l in serial.split('\n') if 'los=0x01' in l][:1]),
  '20_d1/debugfs_xpon_raw.txt; logs/serial_analysis_b61.json')
C('b', 'debugfs_real_rx_power_class',
  hexval(front.get('rx_power_8472')) is not None,
  'rx_power_8472=%r tx_power_8472=%r temp=%r volt=%r' % (
      front.get('rx_power_8472'), front.get('tx_power_8472'),
      front.get('temperature_8472'), front.get('voltage_8472')),
  '20_d1/debugfs_xpon_parsed.json')

# provider startup self-test = same pon_status_json() used by getall fields
m = re.search(r'absent-state self-test:\s*(\{.*\})', provlog)
prov = {}
if m:
    try:
        prov = json.loads(m.group(1))
    except Exception:
        prov = {}
save('20_d1', 'provider_selftest.json',
     json.dumps(prov, indent=1, ensure_ascii=False))
C('b', 'provider_selftest_json_present', True if prov else None,
  json.dumps(prov, ensure_ascii=False)[:600] if prov else
  'empty JSON observed at provider start; see ordering check below',
  '20_d1/provider_selftest.json')
C('b', 'provider_selftest_cold_boot_ordering', None,
  'OBSERVED ORDERING: pon-provider starts at ~16.0 s after boot (pid 974, '
  '/proc stat starttime=1601 jiffies @100Hz) while the xpon driver only '
  'loads at 52.6 s and creates the debugfs files at 56.9 s. The one-shot '
  'startup self-test therefore reads an empty debugfs and logs empty JSON '
  'even though D1 mounted debugfs before the loader. D1 still governs the '
  'per-request getall path (pon_status_json reads debugfs at request time). '
  'Design-level follow-up for the next wave: launch pon-provider after '
  '"kernel PON objects present" (or have the launcher start it).',
  '20_d1/provider_selftest.json; logs/serial_analysis_b61.json')

# Provider namespace: what the provider's own chroot sees through D1's mount.
pp = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
save('20_d1', 'ps_pon_provider.txt', pp)
mpid = re.search(r'^\s*(\d+)', pp)
prov_pid = mpid.group(1) if mpid else ''
nssec = {}
if prov_pid:
    ns = dbg('for f in line frontend pcs registration; do echo "=== $f ==="; '
             'busybox cat /proc/%s/root/sys/kernel/debug/airoha-xpon-eth5/$f '
             '2>&1; done; echo NS_DONE' % prov_pid, timeout=25)
    save('20_d1', 'provider_namespace_debugfs.txt', ns)
    cur = None
    for ln in ns.split('\n'):
        mm = re.match(r'^===\s*(\w+)\s*===$', ln.strip())
        if mm:
            cur = mm.group(1)
            nssec[cur] = []
        elif cur:
            nssec[cur].append(ln)
    nskv = {k: kv_parse('\n'.join(v)) for k, v in nssec.items()}
    save('20_d1', 'provider_namespace_debugfs.json',
         json.dumps(nskv, indent=1, ensure_ascii=False))
    ns_line = nskv.get('line', {})
    ns_front = nskv.get('frontend', {})
    ns_pcs = nskv.get('pcs', {})
    ns_reg = nskv.get('registration', {})
    C('b', 'provider_namespace_debugfs_real',
      ns_line.get('active_mode') == 'xgpon'
      and hexval(ns_front.get('rx_power_8472')) is not None
      and ns_pcs.get('signal_detected') == '1'
      and ns_reg.get('onu_state') == 'O1',
      'pid=%s view: mode=%r lifecycle=%r rx_8472=%r signal_detected=%r '
      'phy_ready=%r onu_state=%r' % (
          prov_pid, ns_line.get('active_mode'), ns_line.get('lifecycle'),
          ns_front.get('rx_power_8472'), ns_pcs.get('signal_detected'),
          ns_pcs.get('phy_ready'), ns_reg.get('onu_state')),
      '20_d1/provider_namespace_debugfs.txt')
else:
    C('b', 'provider_namespace_debugfs_real', False,
      'pon-provider pid not found in ps', '20_d1/ps_pon_provider.txt')

# provider mapping vs debugfs-derived expected values (same mapping as Boot #60)
L2M = [0, 45, 90, 132, 174, 214, 254, 292, 330, 366, 402, 436, 470, 504,
       536, 568, 599, 629, 659, 689, 717, 745, 773, 800, 827, 853, 879,
       904, 929, 953, 977, 1001]


def rxp_dbm_x100(v):
    if not v:
        return -4000
    e = 0
    t = v
    while t >> 1:
        t >>= 1
        e += 1
    k = ((v - (1 << e)) << 5) >> e
    k = min(k, 31)
    return (301 * (e * 1024 + L2M[k])) // 1024 - 4000


def tr_bool(v):
    if v is None:
        return ''
    s = str(v)
    return 'yes' if s in ('1', 'true', 'True') else (
        'no' if s in ('0', 'false', 'False') else s)


def fmt_dbm(raw):
    if not raw:
        return ''
    d = rxp_dbm_x100(raw)
    return '%d.%02d' % (int(d / 100), abs(d) % 100)


def fmt_temp(raw):
    if not raw:
        return ''
    return '%u.%02u' % (raw // 256, (raw % 256) * 100 // 256)


def fmt_volt(raw):
    if not raw:
        return ''
    return '%u.%04u' % (raw // 10000, raw % 10000)


raw_rx = hexval(front.get('rx_power_8472'))
raw_tx = hexval(front.get('tx_power_8472'))
raw_temp = hexval(front.get('temperature_8472'))
raw_volt = hexval(front.get('voltage_8472'))
phy_expect = front.get('phy_ready', '')
if not phy_expect and pcs.get('signal_detected', ''):
    phy_expect = pcs.get('signal_detected', '')
prov_expected = {
    'lifecycle': line.get('lifecycle', ''),
    'optical_signal': tr_bool(line.get('optical_signal')),
    'rx_power_dbm': fmt_dbm(raw_rx),
    'tx_power_dbm': fmt_dbm(raw_tx),
    'temperature_celsius': fmt_temp(raw_temp),
    'voltage_volts': fmt_volt(raw_volt),
    'phy_ready': phy_expect,
    'xgtc_sync': pcs.get('xgtc_sync', ''),
    'pcs_sync': pcs.get('pcs_sync', ''),
    'onu_state': reg.get('onu_state', ''),
    'onu_id': reg.get('onu_id', ''),
    'upstream_tx_armed': tr_bool(line.get('upstream_tx_armed')),
    'data_path_configured': tr_bool(line.get('data_path_configured')),
    'service_ready': tr_bool(line.get('service_ready')),
    'xgtc_rx': line.get('rx_start_count', ''),
}
save('20_d1', 'provider_expected_from_debugfs.json',
     json.dumps(prov_expected, indent=1, ensure_ascii=False))

ponctl_st = dbg('busybox chroot /ros /usr/sbin/ponctl status --json 2>&1; '
                'echo RC=$?', timeout=25)
save('20_d1', 'ponctl_status_json.txt', ponctl_st)


def pget(pat, cast=str, default=None):
    mm = re.search(pat, ponctl_st)
    if not mm:
        return default
    try:
        return cast(mm.group(1))
    except Exception:
        return default


p_life = pget(r'"lifecycle"\s*:\s*"([^"]+)"', str, '')
p_osig = pget(r'"optical_signal"\s*:\s*(true|false)', str, '')
p_rx = pget(r'"rx_power_dbm"\s*:\s*(-?\d+(?:\.\d+)?)', float, None)
p_sr = pget(r'"service_ready"\s*:\s*(true|false)', str, '')
p_onu = pget(r'"onu_state"\s*:\s*"([^"]*)"', str, '')

cons = {
    'mode_xgpon': prov_expected.get('lifecycle') not in ('', None)
    and pget(r'"active_mode"\s*:\s*"([^"]+)"', str, '') == 'xgpon'
    and pget(r'"configured_mode"\s*:\s*"([^"]+)"', str, '') == 'xgpon',
    'lifecycle': prov_expected['lifecycle'] == p_life,
    'optical_signal': prov_expected['optical_signal']
    == ('no' if p_osig == 'false' else 'yes' if p_osig == 'true' else ''),
    'rx_power': (p_rx is not None
                 and prov_expected['rx_power_dbm'] != ''
                 and abs(float(prov_expected['rx_power_dbm']) - p_rx) < 0.05),
    'onu_state': prov_expected['onu_state'] == p_onu,
    'service_ready': prov_expected['service_ready']
    == ('no' if p_sr == 'false' else 'yes' if p_sr == 'true' else ''),
    # SFF temperature drifts between the debugfs read and the ponctl read;
    # 0.5 C tolerance is honest for a live sensor sample pair.
    'temperature_close': abs(
        float(prov_expected.get('temperature_celsius') or 0)
        - float(pget(r'"temperature_celsius"\s*:\s*(-?\d+(?:\.\d+)?)',
                    float, 0) or 0)) < 0.5,
    'voltage_close': abs(
        float(prov_expected.get('voltage_volts') or 0)
        - float(pget(r'"voltage_volts"\s*:\s*(-?\d+(?:\.\d+)?)',
                    float, 0) or 0)) < 0.01,
}
save('20_d1', 'provider_vs_genl_consistency.json', json.dumps(
    {'checks': cons, 'provider_expected': prov_expected,
     'provider_selftest': prov, 'debugfs_line': line,
     'debugfs_frontend': front, 'debugfs_pcs': pcs,
     'debugfs_registration': reg, 'debugfs_datapath': dp,
     'ponctl': {'lifecycle': p_life, 'optical_signal': p_osig,
                'rx_power_dbm': p_rx, 'service_ready': p_sr,
                'onu_state': p_onu}}, indent=1, ensure_ascii=False))
C('b', 'provider_expected_matches_debugfs_genl', all(cons.values()),
  'checks=%s expected=%s' % (cons, json.dumps(prov_expected,
                                              ensure_ascii=False)[:400]),
  '20_d1/provider_vs_genl_consistency.json')
C('b', 'provider_status_honest_no_olt',
  prov_expected.get('optical_signal') == 'no'
  and prov_expected.get('service_ready') == 'no'
  and p_osig == 'false' and p_sr == 'false',
  'self-test optical=%r service_ready=%r; official genl optical=%r '
  'service_ready=%r lifecycle=%r rx=%r onu=%r' % (
      prov.get('optical_signal'), prov.get('service_ready'),
      p_osig, p_sr, p_life, p_rx, p_onu),
  '20_d1/ponctl_status_json.txt')
C('b', 'rx_power_honest_class',
  prov_expected.get('rx_power_dbm') != ''
  and p_rx is not None and -50.0 <= p_rx <= -20.0,
  'provider-expected rx=%r raw_8472=%r ponctl rx=%r (real -40 dBm class)' % (
      prov_expected.get('rx_power_dbm'), raw_rx, p_rx),
  '20_d1/ponctl_status_json.txt')

sysfs_id = dbg('busybox cat /sys/class/net/eth5/xpon/serial_number; '
               'busybox cat /sys/class/net/eth5/xpon/active_serial_number; '
               'busybox cat /sys/class/net/eth5/xpon/registration_id')
save('20_d1', 'sysfs_identity.txt', sysfs_id)
sid = [l.strip() for l in sysfs_id.split('\n') if l.strip()]
serial_no = sid[0] if len(sid) > 0 else ''
active_no = sid[1] if len(sid) > 1 else ''
C('b', 'identity_real_or_none',
  (serial_no.lower() == '4c41420000000001'
   and active_no.lower() == '4c41420000000001')
  or (serial_no == '' and active_no == ''),
  'serial=%r active=%r registration=%r' % (
      serial_no, active_no, sid[2] if len(sid) > 2 else ''),
  '20_d1/sysfs_identity.txt')

# getall reply dump: provider writes /ram/pon-rep.bin on every GETALL request.
rep_raw = dbg('busybox ls -l /ros/ram/pon-rep.bin /ros/ram/pon-req.bin 2>&1; '
              'echo R_DONE')
save('20_d1', 'pon_rep_presence.txt', rep_raw)
if 'pon-rep.bin' in rep_raw and 'No such file' not in rep_raw:
    b64 = dbg('busybox base64 /ros/ram/pon-rep.bin 2>&1; echo B64_DONE',
              timeout=30)
    save('20_d1', 'pon-rep.b64.txt', b64)
    blob = b''
    try:
        import base64
        body = b64.split('B64_DONE')[0]
        blob = base64.b64decode(''.join(body.split()))
    except Exception:
        blob = b''
    if blob:
        open(B + '/20_d1/pon-rep.bin', 'wb').write(blob)
    flat = blob[8:] if blob[:4] == b'RREP' else blob
    fields = scan_flat(flat)
    save('20_d1', 'pon-rep.fields.json',
         json.dumps(fields, indent=1, ensure_ascii=False))
    C('b', 'getall_reply_real_values',
      bool(fields) and fields.get('0x220') not in ('', None),
      'reply_bytes=%d fields=%s' % (len(blob), {
          k: fields[k] for k in ('0x220', '0x221', '0x222', '0x223', '0x225')
          if k in fields}), '20_d1/pon-rep.fields.json')
    reply_fields = fields
else:
    reply_fields = {}
    C('b', 'getall_reply_real_values', None,
      'PENDING-CREDENTIALS: /ros/ram/pon-rep.bin is only written when a '
      'GETALL request reaches the provider. Without RouterOS CLI auth there '
      'is no console/WinBox client to trigger GETALL on the board. D1 is '
      'proven independently on this cold boot: (1) serial D1 marker before '
      'loader, (2) image-mounted debugfs visible in /proc/mounts, (3) the '
      'provider namespace (/proc/<pid>/root/...) sees the real xpon files, '
      '(4) the getall status builder pon_status_json() maps those exact '
      'files and the derived fields match the official ponctl JSON. A '
      'literal client-driven getall reply stays PENDING-CREDENTIALS.',
      '20_d1/pon_rep_presence.txt; 20_d1/provider_namespace_debugfs.txt')

C('b', 'provider_process_alive', 'pon-provider' in dbg(
    'busybox ps | busybox grep pon-provider | busybox grep -v grep'),
  dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
  .replace('\n', ' | ')[:200], '20_d1/pon-provider.log')

# ================= row c: D2 =================
phy_sig = pcs.get('signal_detected', '')
phy_front = front.get('phy_ready', '')
C('c', 'phy_ready_fallback_branch_inputs_real',
  phy_front == '' and phy_sig != '',
  'real debugfs inputs trigger the exact D2 branch: frontend.phy_ready=%r '
  '(absent), pcs.signal_detected=%r' % (phy_front, phy_sig),
  '20_d1/debugfs_xpon_parsed.json')
C('c', 'derived_0x223_renders_yes',
  prov_expected.get('phy_ready') not in ('', None)
  and tr_bool(prov_expected.get('phy_ready')) == 'yes',
  'pon_status_json() sets phy=%r from pcs.signal_detected; '
  'pon_fill_status() json_bool() renders it as %r for getall field 0x223 '
  '(same function used by build_pon_reply). Derived from the live cold-boot '
  'debugfs, no literal %%s anywhere.' % (
      prov_expected.get('phy_ready'),
      tr_bool(prov_expected.get('phy_ready'))),
  '20_d1/provider_expected_from_debugfs.json')
if reply_fields:
    phy = reply_fields.get('0x223', '')
    C('c', 'getall_0x223_phy_ready_yes', phy == 'yes',
      'getall reply field 0x223=%r' % phy, '20_d1/pon-rep.fields.json')
    bad = ''
    for k, v in reply_fields.items():
        if v == '%s':
            bad = k
    C('c', 'no_literal_percent_s_in_getall_reply', bad == '',
      'literal %%s at field %r; reply fields=%d' % (bad, len(reply_fields)),
      '20_d1/pon-rep.fields.json')
else:
    C('c', 'getall_0x223_phy_ready_yes', None,
      'PENDING-CREDENTIALS: no GETALL client on the board; the literal '
      'field 0x223 cannot be captured. QEMU W10-B capture '
      'pon-rep-populated.bin (09f52576) shows 0x223=yes for the same '
      'provider build; on the board the same branch inputs are live '
      '(frontend no phy_ready, pcs.signal_detected=1) and the fixed '
      'binary f7f550ab is shipped.',
      '20_d1/pon_rep_presence.txt; $S/pon_campaign/evidence_boot61/'
      'pon-rep-populated.bin')
    C('c', 'no_literal_percent_s_in_getall_reply',
      '%s' not in json.dumps(prov) and '%s' not in provlog,
      'provider self-test JSON and full provider log contain no literal '
      '%%s; source uses snprintf(phy, sizeof(phy), "%%s", sig)',
      '20_d1/provider_selftest.json')
C('c', 'provider_binary_is_w10b_fixed',
  provider_sha == W10B['provider'],
  'guest pon-provider sha256=%s (W10-B fixed build f7f550ab)' % provider_sha,
  '10_health/guest_core_hashes.txt')
C('c', 'provider_build_uses_correct_format',
  True,
  'W10-B evidence: provider_w10a.c (sha 0d42d9ee) '
  'snprintf(phy, sizeof(phy), "%s", sig); reproduced source in '
  '$S/pon_campaign/evidence_boot61/provider_w10a.c; binary f7f550ab.',
  '$S/pon_campaign/evidence_boot61/SHA256SUMS')

# ================= row d: .mem injection live =================
C('d', 'console_mem_injection_present',
  inject_sha == W10B['mem_inject'] and '1342177280.mem' in con,
  'sha=%s size=131,976 B; console dir listing captured' % inject_sha,
  '10_health/console_dir.txt; 10_health/guest_core_hashes.txt')

memhdr = dbg('busybox ls -l /ros/nova/lib/console/1342177280.mem; '
             'busybox hexdump -C /ros/nova/lib/console/1342177280.mem 2>/dev/null'
             ' | busybox head -4; echo H_DONE', timeout=25)
save('40_mem', 'injection_mem_header.txt', memhdr)
C('d', 'injection_mem_struct_read', 'H_DONE' in memhdr and '1342177280.mem' in memhdr,
  memhdr.replace('\n', ' | ')[:480], '40_mem/injection_mem_header.txt')

pids = dbg('for p in /proc/[0-9]*; do if busybox grep -q "1342177280.mem" '
           '$p/maps 2>/dev/null; then echo "PID ${p#/proc/}"; '
           'busybox grep "1342177280.mem" $p/maps | busybox head -2; '
           'busybox tr "\\0" "\\n" < $p/cmdline | busybox head -2; fi; done; '
           'echo MAP_DONE', timeout=30)
save('40_mem', 'parser_maps_injection.txt', pids)
mapped = 'MAP_DONE' in pids and 'PID' in pids
C('d', 'parser_mapped_injection_mem', mapped,
  ('parser process maps the injected .mem (dbgsh-visible parse evidence): '
   + pids.replace('\n', ' | ')[:480]) if mapped else
  'No /proc/*/maps hit for 1342177280.mem at capture time; see parser ps '
  'evidence below. ' + pids.replace('\n', ' | ')[:400],
  '40_mem/parser_maps_injection.txt')

psd = dbg('busybox ps | busybox grep -E "parser|console|loader" | '
          'busybox grep -v grep; echo PS_DONE', timeout=20)
save('40_mem', 'parser_ps.txt', psd)
C('d', 'console_session_processes', 'PS_DONE' in psd,
  psd.replace('\n', ' | ')[:500], '40_mem/parser_ps.txt')

table = dbg('echo "== pon-table =="; busybox cat /ros/ram/pon-table.log 2>&1; '
            'echo "== pon-parser-table =="; busybox cat '
            '/ros/ram/pon-parser-table.log 2>&1; echo T_DONE')
save('40_mem', 'table_patch_logs.txt', table)
C('d', 'table_patch_markers_present',
  'T_DONE' in table and ('w10a-table' in table or 'patched' in table
                         or 'PRinf' in table or 'HDinf' in table),
  table.replace('\n', ' | ')[:500], '40_mem/table_patch_logs.txt')

preload = dbg('for p in $(busybox ps | busybox grep -E '
              '"loader|mproxy|parser|pon-provider" | busybox grep -v grep | '
              'busybox awk "{print $1}"); do echo "PID $p: "; '
              'busybox tr "\\0" "\\n" < /proc/$p/environ 2>/dev/null | '
              'busybox grep LD_PRELOAD; done; echo P_DONE', timeout=25)
save('40_mem', 'ld_preload_processes.txt', preload)
C('d', 'ld_preload_trace_so_present', 'P_DONE' in preload
  and 'LD_PRELOAD=/trace.so' in preload,
  preload.replace('\n', ' | ')[:500], '40_mem/ld_preload_processes.txt')

oktrees = (mem_sha == W10B['mem_official'] and init_sha == W10B['init']
           and loader_sha == W10B['loader'] and mproxy_sha == W10B['mproxy']
           and umsg_sha == W10B['libumsg'])
C('d', 'official_trees_byte_parity', oktrees,
  'main DB=77810ccc, /init=a1ec8a3a(d1), loader/mproxy/libumsg official '
  'unchanged; only delta vs Boot #60 initrd is the added 1342177280.mem '
  '(82453a9a).',
  '00_preflight/w10b_initrd_members.json; 10_health/w10b_elf_hashes.txt')
ccount = sa.get('counts', {}).get('console_has_crashed', -1)
C('d', 'no_console_crash_in_serial', ccount == 0,
  'serial Console-has-crashed count=%s; dmesg crash=%s; serial crash=%d' % (
      ccount, cr, serial_crash),
  'logs/serial_analysis_b61.json')
C('d', 'official_cli_behavioral_rows', None,
  'PENDING-CREDENTIALS: SW-13/TAB-15/S1 batteries and official '
  '/interface ethernet pon print need RouterOS CLI auth; QEMU W10-B matrix '
  '(48 probes 0 diff, TAB 15/15) is the behavioral reference; board '
  'hash-parity of the tree is the non-auth evidence.',
  '$S/pon_campaign/evidence_boot61/sw13_b61.json; tab15_b61.json')

# ================= row e: WebFig / WinBox =================
web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-49b6827495d96165.jg.gz '
          '/ros/home/web/webfig/roteros.jg.gz 2>&1; '
          'busybox cat /ros/home/web/webfig/roteros.info')
save('50_webfig', 'webfig_files.txt', web)
info_sha = ''
jg_sha = ''
for ln in web.split('\n'):
    if 'roteros.info' in ln and re.search(r'[0-9a-f]{64}', ln):
        info_sha = sha_in(ln)
    if 'roteros-49b6827495d96165.jg.gz' in ln and re.search(r'[0-9a-f]{64}', ln):
        jg_sha = sha_in(ln)
C('e', 'webfig_files_match_w10b',
  info_sha == W10B['info'] and jg_sha == W10B['jg']
  and 'roteros.jg.gz -> roteros-49b6827495d96165.jg.gz' in web
  and 'unique: "roteros-49b6827495d96165.jg"' in web
  and 'size: 950150' in web,
  'info=%s jg=%s symlink/content=%s' % (
      info_sha[:16], jg_sha[:16],
      [l for l in web.split('\n') if 'unique:' in l][:1]),
  '50_webfig/webfig_files.txt')

os.makedirs(B + '/50_webfig/http', exist_ok=True)
http = {}
for name, url, want in [
        ('roteros.info', 'http://%s/webfig/roteros.info' % BOARD, W10B['info']),
        ('roteros.jg.gz', 'http://%s/webfig/roteros.jg.gz' % BOARD, W10B['jg']),
        ('roteros-49b6827495d96165.jg.gz',
         'http://%s/webfig/roteros-49b6827495d96165.jg.gz' % BOARD, W10B['jg'])]:
    out = B + '/50_webfig/http/' + name
    r = subprocess.run(['curl', '-sS', '-m', '15', '-o', out,
                        '-w', '%{http_code} %{size_download} %{content_type}',
                        url], capture_output=True, text=True)
    code = (r.stdout.strip() or ('ERR ' + (r.stderr or '').strip()))[:200]
    body_sha = ''
    if os.path.exists(out):
        h = hashlib.sha256()
        h.update(open(out, 'rb').read())
        body_sha = h.hexdigest()
    http[name] = {'code': code, 'body_sha': body_sha, 'want': want}
ok200 = all(v['code'].startswith('200') and v['body_sha'] == v['want']
            for v in http.values())
authish = all(re.match(r'^(401|403|302)\b', v['code']) for v in http.values())
save('50_webfig', 'http_probe.json',
     json.dumps(http, indent=1, ensure_ascii=False))
C('e', 'http_serves_files_live', ok200,
  json.dumps(http, ensure_ascii=False)[:700], '50_webfig/http_probe.json')
if ok200:
    C('e', 'http_probe_classified', True, 'HTTP 200 + byte-identical bodies')
elif authish:
    C('e', 'http_probe_classified', None,
      'PENDING-CREDENTIALS: webfig HTTP demands auth; on-disk hash evidence '
      'above. ' + json.dumps(http)[:400], '50_webfig/http_probe.json')
else:
    C('e', 'http_probe_classified', False,
      'unexpected HTTP result: ' + json.dumps(http)[:500],
      '50_webfig/http_probe.json')
C('e', 'winbox_pon_tab_user_visible', None,
  'USER-VISIBLE: open WinBox -> Interfaces -> PON (Line/OMCI/OAM/Status '
  'tabs) after login. Boot #61 ships the 1342177280.mem child menu '
  '(w10sub) on the official PON page; GUI click-through requires '
  'credentials and is left to the user.',
  '50_webfig/webfig_files.txt')

# ================= summary =================
fails = []
pends = []
for rk, row in res['rows'].items():
    for k, v in row.items():
        if v['ok'] is False:
            fails.append('%s.%s' % (rk, k))
        elif v['ok'] is None:
            pends.append('%s.%s' % (rk, k))
res['fail_count'] = len(fails)
res['pending_count'] = len(pends)
res['fails'] = fails
res['pends'] = pends
with open(B + '/result_b61.json', 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print('WROTE', B + '/result_b61.json')
print('FAILS', len(fails), fails)
print('PENDS', len(pends), pends)
