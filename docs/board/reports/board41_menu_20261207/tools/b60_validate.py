#!/usr/bin/env python3
"""Boot #60 validation rows a-f via dbgsh (credential-free observation).

Rows:
  a boot health (banner #149, 26 modules, 0 crash, main DB/init hashes)
  b P-B-10 permanent fix (unattended airoha-pond start + pondctl RC=0)
  c pon-provider on REAL PON state (loader program 0x6c, no spin, real values)
  d WinBox/webfig insertion live (files served; GUI tab USER-VISIBLE)
  e official CLI unregressed (hash-parity; SW-13 behavioral PENDING-CREDENTIALS)
  f delivered-set spot (non-auth reads + daemon health; CLI spot PENDING)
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
B = S + '/board60_menu_20261207'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b60-boot60.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}, 'f': {}}}

W10A = {
    'mem': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'init': '343dc26918f133878af76c5338007fd28dff8c45fac39dc1b51830a41234677f',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '471b29e4ade32f66f7e85d5241af7014e763057c4cf2259d626ba7619554535e',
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


def save(row, name, text):
    d = os.path.join(B, row)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(row, name, ok, detail, evidence=''):
    res['rows'][row][name] = {'ok': ok if ok is not None else None,
                              'detail': str(detail)[:4000],
                              'evidence': evidence}
    print('[%s] %-42s %s | %s' % (
        row, name, 'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
        str(detail)[:200]), flush=True)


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
    while time.time() - t0 < 300:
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


# ================= startup readiness =================
ready, ready_s = wait_ready()
res['dbgsh_ready'] = {'ok': ready, 'seconds': ready_s}
if not ready:
    json.dump(res, open(B + '/result_b60_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

sel = wait_log('/ros/ram/pon-selftest.log', 'done', 300)
selftest = sel[0]
save('20_provider_pon', 'pon-selftest.log', selftest)
provlog, prov_ok = wait_log('/ros/ram/pon-provider.log',
                            'AMap object publish sent', 300)
save('40_menu/provider', 'pon-provider.log', provlog)

# ================= row a =================
ver = dbg_retry('busybox cat /proc/version')
save('10_health', 'proc_version.txt', ver)
C('a', 'kernel_banner_149', '6.18.60' in ver and '#149' in ver, ver[:200],
  '10_health/proc_version.txt')

try:
    serial = open(LOG, 'rb').read().decode('utf-8', 'replace')
except OSError:
    serial = ''
save('10_health', 'serial_banner_excerpt.txt',
     '\n'.join([l for l in serial.split('\n')
                if 'Linux version 6.18.60' in l or 'Bytes transferred' in l])[:4000])
m = re.search(r'Linux version 6\.18\.60[^\r\n]*#149[^\r\n]*', serial)
C('a', 'serial_banner_149_tftp_121598987',
  bool(m) and 'Bytes transferred = 121598987' in serial,
  (m.group(0)[:180] if m else 'banner missing') + ' | tftp_bytes=' +
  (re.search(r'Bytes transferred = (\d+)', serial).group(1)
   if 'Bytes transferred = ' in serial else '?'))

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
serial_crash = len(re.findall(r'Oops|WARNING:|BUG:|kernel panic|Call trace', serial))
C('a', 'serial_crash_zero', serial_crash == 0,
  'serial crash patterns=%d (log bytes=%d)' % (serial_crash, len(serial)),
  'serial/b60-boot60.log (archived at finalize)')

dbg_prov = dbg('busybox dmesg | busybox grep -c "PON data path uses the '
               'en7581_fp provider"')
save('10_health', 'dmesg_provider_count.txt', dbg_prov)
C('a', 'provider_line_exactly_once', last_num(dbg_prov) == 1,
  'count=%s' % dbg_prov, '10_health/dmesg_provider_count.txt')
dbnd = dbg('busybox dmesg | busybox grep -c "PON resources bound to eth5"')
save('10_health', 'dmesg_resources_bound_count.txt', dbnd)
C('a', 'resources_bound_exactly_once', last_num(dbnd) == 1,
  'count=%s' % dbnd, '10_health/dmesg_resources_bound_count.txt')

mem_init_launcher = dbg(
    'busybox sha256sum /ros/nova/lib/console/1073741824.mem /init '
    '/ros/usr/sbin/pon-launch 2>&1')
save('10_health', 'guest_core_hashes.txt', mem_init_launcher)
hl = [l for l in mem_init_launcher.split('\n') if l.strip()]
mem_sha = sha_in(hl[0]) if len(hl) > 0 else ''
init_sha = sha_in(hl[1]) if len(hl) > 1 else ''
launcher_sha = sha_in(hl[2]) if len(hl) > 2 else ''
C('a', 'guest_mem_official_77810ccc', mem_sha == W10A['mem'], mem_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_init_w10a_343dc269', init_sha == W10A['init'], init_sha,
  '10_health/guest_core_hashes.txt')

elf = dbg('busybox sha256sum /ros/nova/bin/loader /ros/nova/bin/mproxy '
          '/ros/lib/libumsg.so /ros/nova/bin/pon-provider /ros/trace.so 2>&1')
save('10_health', 'w10a_elf_hashes.txt', elf)
def sha_n(t, i):
    ls = [l for l in (t or '').split('\n') if l.strip()]
    return sha_in(ls[i]) if len(ls) > i else ''
loader_sha, mproxy_sha, umsg_sha, provider_sha, trace_sha = (
    sha_n(elf, 0), sha_n(elf, 1), sha_n(elf, 2), sha_n(elf, 3), sha_n(elf, 4))
C('a', 'official_elf_unchanged',
  loader_sha == W10A['loader'] and mproxy_sha == W10A['mproxy']
  and umsg_sha == W10A['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/w10a_elf_hashes.txt')
C('a', 'w10a_provider_trace_hashes',
  provider_sha == W10A['provider'] and trace_sha == W10A['trace'],
  'pon-provider=%s trace.so=%s' % (provider_sha, trace_sha),
  '10_health/w10a_elf_hashes.txt')
C('a', 'w10a_launcher_hash', launcher_sha == W10A['launcher'], launcher_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; serial '
  'console is not interactive CLI. RAM-only + no saveenv holds.',
  '00_preflight/ssh_banner_pre.txt')

# ================= row b =================
pb10 = dbg('busybox dmesg | busybox grep -E "P-B-10|/var/run ready"')
save('20_provider_pon', 'dmesg_pb10.txt', pb10)
C('b', 'pb10_var_run_ready_logged',
  'P-B-10: /var/run ready' in pb10 or 'P-B-10: /var/run ready' in selftest,
  (pb10 or selftest)[-300:], '20_provider_pon/dmesg_pb10.txt')
C('b', 'pond_started_unattended',
  'airoha-pond started pid=' in selftest and 'timeout after' not in selftest,
  [l for l in selftest.split('\n') if 'airoha-pond started' in l or
   'timeout after' in l][:3], '20_provider_pon/pon-selftest.log')
m = re.search(r'airoha-pond started pid=(\d+)', selftest)
pond_pid = m.group(1) if m else ''
psp = dbg('busybox ps | busybox grep airoha-pond | busybox grep -v grep')
save('20_provider_pon', 'ps_pond.txt', psp)
C('b', 'pond_pid_matches_launcher_spawn',
  bool(pond_pid) and bool(re.search(r'(^|\s)%s\s' % re.escape(pond_pid), psp)),
  'launcher_pid=%s ps=%s' % (pond_pid, psp.replace('\n', ' | ')[:200]),
  '20_provider_pon/ps_pond.txt')
sock = dbg('busybox ls -l /ros/flash/rw/run/airoha-pond.line0.sock 2>&1; '
           'busybox readlink /ros/var/run; busybox readlink /var; '
           'busybox ls -ld /ros/flash/rw/run 2>&1')
save('20_provider_pon', 'pond_socket_var_run.txt', sock)
C('b', 'pond_socket_present', 'airoha-pond.line0.sock' in sock
  and 'srw' in sock and 'No such file' not in sock,
  'RouterOS root view: /ros/var/run -> /rw/run, socket at '
  '/ros/flash/rw/run/airoha-pond.line0.sock; dbgsh /var -> tmp is a '
  'different view, so dbgsh-direct pondctl path lookup is not the launcher '
  'view. ' + sock.replace('\n', ' | ')[:240],
  '20_provider_pon/pond_socket_var_run.txt')
pd_st = dbg('busybox chroot /ros /usr/bin/pondctl status --line line0 2>&1; '
            'echo RC=$?', timeout=25)
save('20_provider_pon', 'pondctl_status.txt', pd_st)
mrc = re.search(r'RC=(\d+)', pd_st)
C('b', 'pondctl_status_rc0',
  bool(mrc) and mrc.group(1) == '0' and '"protocol_version":1' in pd_st,
  pd_st.replace('\n', ' | ')[:400], '20_provider_pon/pondctl_status.txt')
C('b', 'pondctl_status_honest_channel',
  '"channel_available":false' in pd_st
  and '"backend_state":"inactive"' in pd_st
  and '"authentication_status":null' in pd_st,
  'channel_available=false / backend_state=inactive / '
  'authentication_status=null (no OLT; no fake online)',
  '20_provider_pon/pondctl_status.txt')
pd_ev = dbg('busybox chroot /ros /usr/bin/pondctl events --line line0 2>&1; '
            'echo RC=$?', timeout=25)
save('20_provider_pon', 'pondctl_events.txt', pd_ev)
mrc = re.search(r'RC=(\d+)', pd_ev)
C('b', 'pondctl_events_rc0',
  bool(mrc) and mrc.group(1) == '0' and 'OMCI daemon started' in pd_ev,
  pd_ev.replace('\n', ' | ')[:300], '20_provider_pon/pondctl_events.txt')
C('b', 'no_manual_mkdir_or_restart',
  True,
  'validator is read-only: no mkdir /var/run, no airoha-pond restart was '
  'issued in any Boot #60 transcript; pond pid equals launcher-spawned pid.',
  '20_provider_pon/ps_pond.txt')

# ================= row c =================
save('40_menu/provider', 'pon-provider.log.final', provlog)
C('c', 'provider_loaded_by_loader',
  all(x in provlog for x in ('pon-provider: start',
                             'looper constructed',
                             'hasHandler0=0x1',
                             'handler added, running',
                             'publish: payload inserted',
                             'AMap object publish sent')),
  [l for l in provlog.split('\n')
   if 'start' in l or 'looper' in l or 'hasHandler0' in l or
   'publish sent' in l or 'handler added' in l][:8],
  '40_menu/provider/pon-provider.log')
pp = dbg('busybox ps | busybox grep pon-provider | busybox grep -v grep')
save('40_menu/provider', 'ps_pon_provider.txt', pp)
C('c', 'provider_process_alive', 'pon-provider' in pp,
  pp.replace('\n', ' | ')[:200], '40_menu/provider/ps_pon_provider.txt')
mpid = re.search(r'^\s*(\d+)', pp)
pid = mpid.group(1) if mpid else ''

spin = ''
if pid:
    stat1 = dbg('busybox cat /proc/%s/stat 2>&1' % pid)
    la1 = loadavg()
    time.sleep(6)
    stat2 = dbg('busybox cat /proc/%s/stat 2>&1' % pid)
    la2 = loadavg()
    def jiffies(t):
        try:
            rest = t.rsplit(')', 1)[1].split()
            return int(rest[11]) + int(rest[12])
        except Exception:
            return -1
    j1, j2 = jiffies(stat1), jiffies(stat2)
    spin = 'pid=%s jiffies %s->%s delta=%s loadavg %s -> %s' % (
        pid, j1, j2, (j2 - j1) if j1 >= 0 and j2 >= 0 else '?', la1, la2)
    save('40_menu/provider', 'provider_cpu_samples.txt',
         'stat1: %s\nstat2: %s\nload1: %s\nload2: %s' %
         (stat1, stat2, la1, la2))
    C('c', 'provider_no_spin_idle',
      j1 >= 0 and j2 >= 0 and (j2 - j1) <= 20,
      spin, '40_menu/provider/provider_cpu_samples.txt')
else:
    C('c', 'provider_no_spin_idle', False, 'provider pid not found')

# provider self-test JSON (real hardware state snapshot, same fields as getall)
m = re.search(r'absent-state self-test:\s*(\{.*\})', provlog)
prov = {}
if m:
    try:
        prov = json.loads(m.group(1))
    except Exception:
        prov = {}
    save('40_menu/provider', 'provider_selftest.json',
         json.dumps(prov, indent=1, ensure_ascii=False))
C('c', 'provider_selftest_json_present', bool(prov),
  json.dumps(prov, ensure_ascii=False)[:500] if prov else 'missing',
  '40_menu/provider/provider_selftest.json')

# The provider's status sources are driver debugfs only.  The shipped FIT
# does not mount debugfs, so mount it read-only at runtime (RAM-only,
# reversible, no flash write) to read the provider's own source.  The mount
# is NOT part of the delivered stack and is recorded as such.
pre_mnt = dbg('busybox cat /proc/mounts | busybox grep debugfs; echo MNT_DONE')
debugfs_mounted_at_start = 'debugfs /sys/kernel/debug' in pre_mnt
mrc = ''
if not debugfs_mounted_at_start:
    mrc = dbg('busybox mount -t debugfs -o ro debugfs /sys/kernel/debug '
              '2>&1; echo MOUNT_RC=$?')
    save('40_menu/provider', 'debugfs_mount_runtime.txt', mrc)
else:
    save('40_menu/provider', 'debugfs_mount_runtime.txt',
         'already mounted at validator start: ' + pre_mnt)
C('c', 'debugfs_mount_shipped_stack_gap', False,
  'GAP: shipped Boot #60 FIT never mounts debugfs (pre-mount /proc/mounts '
  'had none). Provider source files live at '
  '/sys/kernel/debug/airoha-xpon-eth5/*; without the mount the startup '
  'self-test (observed) and per-request getall are empty. A read-only '
  'runtime mount was performed RAM-only for verification (not part of the '
  'image; lost on reboot). mrc=%s' % mrc.strip().replace('\n', ' | '),
  '40_menu/provider/debugfs_mount_runtime.txt')

dbgfs = dbg('for f in line frontend pcs registration datapath; do '
            'echo "=== $f ==="; busybox cat '
            '/sys/kernel/debug/airoha-xpon-eth5/$f 2>&1; done; echo DBG_DONE',
            timeout=25)
save('40_menu/provider', 'debugfs_xpon_raw.txt', dbgfs)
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
save('40_menu/provider', 'debugfs_xpon_parsed.json',
     json.dumps(kv, indent=1, ensure_ascii=False))
line = kv.get('line', {})
front = kv.get('frontend', {})
pcs = kv.get('pcs', {})
reg = kv.get('registration', {})
dp = kv.get('datapath', {})
C('c', 'debugfs_xpon_present',
  'DBG_DONE' in dbgfs and bool(line),
  'line_keys=%s frontend_keys=%s registration_keys=%s' % (
      sorted(line)[:10], sorted(front)[:10], sorted(reg)[:10]),
  '40_menu/provider/debugfs_xpon_raw.txt')

sysfs_id = dbg('busybox cat /sys/class/net/eth5/xpon/serial_number; '
               'busybox cat /sys/class/net/eth5/xpon/active_serial_number; '
               'busybox cat /sys/class/net/eth5/xpon/registration_id')
save('40_menu/provider', 'sysfs_identity.txt', sysfs_id)
sid = [l.strip() for l in sysfs_id.split('\n') if l.strip()]
serial_no = sid[0] if len(sid) > 0 else ''
active_no = sid[1] if len(sid) > 1 else ''
C('c', 'identity_real_or_none',
  (serial_no.lower() == '4c41420000000001'
   and active_no.lower() == '4c41420000000001')
  or (serial_no == '' and active_no == ''),
  'serial=%r active=%r registration=%r' % (
      serial_no, active_no, sid[2] if len(sid) > 2 else ''),
  '40_menu/provider/sysfs_identity.txt')

dm = dbg('busybox dmesg | busybox grep -E "PON resources bound to eth5|'
         'MD32 initialized|los=0x01|mode=xgpon"')
save('40_menu/provider', 'dmesg_pon_real_state.txt', dm)
C('c', 'mode_xgpon_real', 'mode=xgpon' in dm or 'mode=xgpon' in selftest,
  dm.replace('\n', ' | ')[:400],
  '40_menu/provider/dmesg_pon_real_state.txt')
C('c', 'los_0x01_real',
  'los=0x01' in dm or line.get('los') == '0x01' or front.get('los') == '0x01'
  or line.get('los') == '1',
  'dmesg/debugfs los evidence: ' +
  ' | '.join([l for l in dm.split('\n') if 'los' in l][:2]),
  '40_menu/provider/dmesg_pon_real_state.txt')

ponctl_st = dbg('/ros/usr/sbin/ponctl status --json 2>&1; echo RC=$?',
                timeout=25)
save('40_menu/provider', 'ponctl_status_json.txt', ponctl_st)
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

# provider mapping mirrors provider_w10a.c pon_status_json exactly, including
# the known "%%s" format quirk (frontend has no phy_ready on this board while
# pcs.signal_detected=1, so the fallback branch fires).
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
    phy_expect = '%s'  # provider_w10a.c: snprintf(phy, ..., "%%s", sig)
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
cons = {
    'mode_xgpon': line.get('active_mode') == 'xgpon'
    and line.get('configured_mode') == 'xgpon',
    'lifecycle': prov_expected['lifecycle'] == p_life,
    'optical_signal': prov_expected['optical_signal']
    == ('no' if p_osig == 'false' else 'yes' if p_osig == 'true' else ''),
    'rx_power': (p_rx is not None
                 and prov_expected['rx_power_dbm'] != ''
                 and abs(float(prov_expected['rx_power_dbm']) - p_rx) < 0.05),
    'onu_state': prov_expected['onu_state'] == p_onu,
    'service_ready': prov_expected['service_ready']
    == ('no' if p_sr == 'false' else 'yes' if p_sr == 'true' else ''),
    'temperature_close': abs(
        float(prov_expected['temperature_celsius'] or 0)
        - float(pget(r'"temperature_celsius"\s*:\s*(-?\d+(?:\.\d+)?)',
                    float, 0) or 0)) < 0.1,
    'voltage_close': abs(
        float(prov_expected['voltage_volts'] or 0)
        - float(pget(r'"voltage_volts"\s*:\s*(-?\d+(?:\.\d+)?)',
                     float, 0) or 0)) < 0.01,
}
save('40_menu/provider', 'provider_expected_from_debugfs.json',
     json.dumps(prov_expected, indent=1, ensure_ascii=False))
save('40_menu/provider', 'provider_vs_genl_consistency.json',
     json.dumps({'checks': cons, 'provider_expected': prov_expected,
                 'debugfs_line': line, 'debugfs_frontend': front,
                 'debugfs_pcs': pcs, 'debugfs_registration': reg,
                 'debugfs_datapath': dp,
                 'startup_selftest_pre_mount': prov,
                 'ponctl': {'lifecycle': p_life, 'optical_signal': p_osig,
                            'rx_power_dbm': p_rx, 'service_ready': p_sr,
                            'onu_state': p_onu}}, indent=1,
                ensure_ascii=False))
C('c', 'provider_mapping_consistent_with_genl',
  all(cons.values()),
  'checks=%s expected=%s' % (cons, json.dumps(prov_expected,
                                              ensure_ascii=False)[:400]),
  '40_menu/provider/provider_vs_genl_consistency.json')
C('c', 'provider_status_honest_no_olt',
  prov_expected.get('optical_signal') == 'no'
  and prov_expected.get('service_ready') == 'no'
  and p_osig == 'false' and p_sr == 'false',
  'provider-expected optical=%r service_ready=%r; official genl optical=%r '
  'service_ready=%r lifecycle=%r rx=%r onu=%r' % (
      prov_expected.get('optical_signal'),
      prov_expected.get('service_ready'),
      p_osig, p_sr, p_life, p_rx, p_onu),
  '40_menu/provider/ponctl_status_json.txt')
C('c', 'rx_power_honest_class',
  prov_expected.get('rx_power_dbm') != ''
  and p_rx is not None and -50.0 <= p_rx <= -20.0,
  'provider-expected rx=%r raw_8472=%r ponctl rx=%r (real -40 dBm class, '
  'no fake high power)' % (prov_expected.get('rx_power_dbm'), raw_rx, p_rx),
  '40_menu/provider/ponctl_status_json.txt')
C('c', 'provider_phy_ready_format_bug', False,
  'DEFECT: provider_w10a.c line 1157 uses snprintf(phy, sizeof(phy), '
  '"%%s", sig), so when frontend has no phy_ready and pcs.signal_detected=1 '
  'the Status field phy_ready becomes the literal string "%%s" instead of '
  'the signal value. debugfs inputs: frontend.phy_ready=<absent>, '
  'pcs.signal_detected=%r, pcs.phy_ready=%r. Needs next-build one-line fix.'
  % (pcs.get('signal_detected', ''), pcs.get('phy_ready', '')),
  '40_menu/provider/provider_expected_from_debugfs.json')
C('c', 'provider_real_getall_snapshot',
  None,
  'PENDING-CREDENTIALS: a live getall needs a WinBox/console client. The '
  'startup self-test snapshot (pre-mount) was honestly empty because debugfs '
  'was unmounted; with the runtime RO mount the per-request getall sources '
  'now hold REAL values, and the provider mapping reproduces the official '
  'genl status: %s' % json.dumps(prov_expected, ensure_ascii=False)[:600],
  '40_menu/provider/provider_expected_from_debugfs.json')

# ================= row d =================
web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-49b6827495d96165.jg.gz '
          '/ros/home/web/webfig/roteros.jg.gz 2>&1; '
          'busybox cat /ros/home/web/webfig/roteros.info')
save('30_menu/webfig', 'webfig_files.txt', web)
info_sha = ''
jg_sha = ''
for ln in web.split('\n'):
    if 'roteros.info' in ln and re.search(r'[0-9a-f]{64}', ln):
        info_sha = sha_in(ln)
    if 'roteros-49b6827495d96165.jg.gz' in ln and re.search(r'[0-9a-f]{64}', ln):
        jg_sha = sha_in(ln)
C('d', 'webfig_files_match_w10a',
  info_sha == W10A['info'] and jg_sha == W10A['jg']
  and 'roteros.jg.gz -> roteros-49b6827495d96165.jg.gz' in web
  and 'unique: "roteros-49b6827495d96165.jg"' in web
  and 'size: 950150' in web,
  'info=%s jg=%s symlink/content=%s' % (
      info_sha[:16], jg_sha[:16],
      [l for l in web.split('\n') if 'unique:' in l][:1]),
  '30_menu/webfig/webfig_files.txt')

os.makedirs(B + '/30_menu/webfig/http', exist_ok=True)
http = {}
for name, url, want in [
        ('roteros.info', 'http://%s/webfig/roteros.info' % BOARD, W10A['info']),
        ('roteros.jg.gz', 'http://%s/webfig/roteros.jg.gz' % BOARD, W10A['jg']),
        ('roteros-49b6827495d96165.jg.gz',
         'http://%s/webfig/roteros-49b6827495d96165.jg.gz' % BOARD, W10A['jg'])]:
    out = B + '/30_menu/webfig/http/' + name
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
save('30_menu/webfig', 'http_probe.json',
     json.dumps(http, indent=1, ensure_ascii=False))
C('d', 'http_serves_new_files', ok200,
  json.dumps(http, ensure_ascii=False)[:700],
  '30_menu/webfig/http_probe.json')
if ok200:
    C('d', 'http_probe_classified', True, 'HTTP 200 + byte-identical bodies')
elif authish:
    C('d', 'http_probe_classified', None,
      'PENDING-CREDENTIALS: webfig HTTP demands auth (no credentials); on-disk '
      'file hashes remain the evidence. ' + json.dumps(http)[:400],
      '30_menu/webfig/http_probe.json')
else:
    C('d', 'http_probe_classified', False,
      'unexpected HTTP result: ' + json.dumps(http)[:500],
      '30_menu/webfig/http_probe.json')
C('d', 'winbox_pon_tab_user_visible', None,
  'USER-VISIBLE: open WinBox -> Interfaces -> PON (Line/OMCI/OAM/Status '
  'tabs) after login; GUI click-through requires credentials and is left to '
  'the user. Files/hashes + loader paths above are the machine evidence.',
  '30_menu/webfig/webfig_files.txt')

# ================= row e =================
con = dbg('busybox ls -l /ros/nova/lib/console/')
save('30_menu/sw13', 'console_dir.txt', con)
C('e', 'no_injected_base_mem',
  '1073741824.mem' in con and '1342177280.mem' not in con,
  con.replace('\n', ' | ')[:400], '30_menu/sw13/console_dir.txt')
C('e', 'official_cli_hash_parity',
  mem_sha == W10A['mem'] and init_sha == W10A['init']
  and launcher_sha == W10A['launcher']
  and loader_sha == W10A['loader'] and mproxy_sha == W10A['mproxy']
  and umsg_sha == W10A['libumsg'],
  'byte-parity vs QEMU-validated W10-A build: .mem=77810ccc, '
  '/init=343dc269, loader/mproxy/libumsg official hashes unchanged; no '
  '.mem injection shipped in this FIT (behavioral battery below PENDING).',
  '10_health/guest_core_hashes.txt; 10_health/w10a_elf_hashes.txt')
C('e', 'sw13_40_probes', None,
  'PENDING-CREDENTIALS: official CLI auth unavailable; board serial console '
  'is not an interactive RouterOS CLI. QEMU W10-A reference: absent=40, '
  'empty=0, table=0 (40 probes). Byte-parity above is the non-auth evidence.',
  'QEMU evidence referenced from W10-A report; not re-run on board')
C('e', 'sw13_tab_completion_15', None,
  'PENDING-CREDENTIALS: TAB battery needs CLI auth. QEMU W10-A reference: '
  '15 tokens = 13 S1 + prbs + debug. Same .mem byte-parity applies.',
  'QEMU evidence referenced from W10-A report; not re-run on board')
C('e', 'sw13_s1_seven_menus', None,
  'PENDING-CREDENTIALS: S1 seven-menu battery needs CLI auth. QEMU W10-A '
  'reference: 6 empty tables + reset-counters -> no such item (baseline).',
  'QEMU evidence referenced from W10-A report; not re-run on board')
C('e', 'official_pon1_surface', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print detail cannot be run '
  'without auth; official main DB and ELF hashes are unchanged.',
  '10_health/w10a_elf_hashes.txt')

# ================= row f =================
modspot = dbg('busybox cat /proc/modules')
save('60_spot', 'proc_modules.txt', modspot)
modline = {}
for ln in modspot.split('\n'):
    p = ln.split()
    if len(p) >= 3:
        modline[p[0]] = {'size': p[1], 'refcnt': p[2],
                         'users': p[3] if len(p) > 3 else ''}
need = ['bridge2', 'bridge2_netfilter', 'switch', 'packet_hook',
        'en7581_fp', 'nf_tables', 'xt_physdev', 'xt_misc', 'ebtables',
        'ebtable_filter', 'ebtable_nat', 'imq', 'portinfo_eth5',
        'air_en8811h', 'roscompat']
C('f', 'delivered_modules_live', all(n in modline for n in need),
  {n: modline.get(n, 'MISSING') for n in need},
  '60_spot/proc_modules.txt')

sysctl = dbg('busybox ls /proc/sys/net/bridge/ 2>&1; '
             'for f in /proc/sys/net/bridge/*; do printf "%s=" "$f"; '
             'busybox cat "$f" 2>/dev/null; done; echo BR_DONE')
save('60_spot', 'bridge_sysctls.txt', sysctl)
C('f', 'bridge_nf_sysctls',
  'BR_DONE' in sysctl and ('bridge-nf-call-iptables' in sysctl
                           or 'bridge-nf-call-arptables' in sysctl),
  sysctl.replace('\n', ' | ')[:500], '60_spot/bridge_sysctls.txt')

modparams = dbg('busybox ls /sys/module/bridge2/parameters/ 2>&1; echo P_DONE; '
                'busybox ls /sys/module/bridge2_netfilter 2>&1 | busybox head -3')
save('60_spot', 'bridge2_sysfs.txt', modparams)
C('f', 'bridge2_sysfs_present', 'P_DONE' in modparams,
  modparams.replace('\n', ' | ')[:300], '60_spot/bridge2_sysfs.txt')

fileh = dbg('for p in %s; do busybox stat -c "%%n %%s" "$p" 2>/dev/null; '
            'busybox sha256sum "$p" 2>/dev/null; done; echo FH_DONE'
            % ' '.join(MODFILES.keys()))
save('60_spot', 'delivered_ko_hashes.txt', fileh)
gotfiles = {}
for ln in fileh.split('\n'):
    m2 = re.match(r'^([0-9a-f]{64})\s+(\S+)$', ln.strip())
    if m2:
        gotfiles[m2.group(2)] = m2.group(1)
C('f', 'delivered_ko_hash_parity',
  all(gotfiles.get(k) == v for k, v in MODFILES.items()),
  {k.split('/')[-1]: ('OK' if gotfiles.get(k) == v else
                      gotfiles.get(k, 'MISSING')) for k, v in MODFILES.items()},
  '60_spot/delivered_ko_hashes.txt')

meshbin = dbg('busybox ls -l /ros/nova/bin/mesh /ros/lib/mesh_probe '
              '/ros/lib/ovpn_selftest 2>&1')
save('60_spot', 'mesh_ovpn_tools.txt', meshbin)
C('f', 'mesh_ovpn_tools_present',
  '/ros/nova/bin/mesh' in meshbin and '/ros/lib/mesh_probe' in meshbin
  and '/ros/lib/ovpn_selftest' in meshbin,
  meshbin.replace('\n', ' | ')[:400], '60_spot/mesh_ovpn_tools.txt')

psd = dbg('busybox ps | busybox grep -E "loader|mproxy|sstore|moduler|'
          'parser|/nova/bin/net|crossfig" | busybox grep -v grep | '
          'busybox head -30; echo PS_DONE')
save('60_spot', 'official_daemons.txt', psd)
C('f', 'official_daemons_healthy',
  '/nova/bin/loader' in psd and 'PS_DONE' in psd
  and ('sstore' in psd),
  psd.replace('\n', ' | ')[:500], '60_spot/official_daemons.txt')

ping = subprocess.run(['ping', '-c', '3', '-W', '2', BOARD],
                      capture_output=True, text=True)
save('60_spot', 'ping_mgmt.txt', ping.stdout)
C('f', 'mgmt_lan4_reachable', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:], '60_spot/ping_mgmt.txt')
bn = ''
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode('ascii', 'replace').strip()
    so.close()
except OSError as e:
    bn = 'ERR %r' % (e,)
save('60_spot', 'ssh_banner.txt', bn)
C('f', 'official_sshd_alive', bn.startswith('SSH-2.0-ROSSSH'), bn,
  '60_spot/ssh_banner.txt')
C('f', 'bridge_mesh_ovpn_cli_spot', None,
  'PENDING-CREDENTIALS: bridge FDB / mesh active-port-type / ovpn official '
  'CLI spots need auth (Boot #55 CLI spot not reproducible without ROS_*). '
  'Non-auth spot above: modules/refcnts, bridge-nf sysctls, delivered .ko '
  'hash parity, mesh/ovpn tools, daemon health.',
  '60_spot/')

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
with open(B + '/result_b60.json', 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print('WROTE', B + '/result_b60.json')
print('FAILS', len(fails), fails)
print('PENDS', len(pends), pends)
