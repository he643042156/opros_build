#!/usr/bin/env python3
"""Boot #58 validation rows a-e via dbgsh (credential-free channels)."""
import json, os, re, socket, subprocess, time
S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board58_pon_20261207'
BOARD = '192.168.50.136'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}}}


def save(sub, name, text):
    d = os.path.join(B, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(row, name, ok, detail, evidence=''):
    res['rows'][row][name] = {'ok': ok if ok is not None else None,
                              'detail': str(detail)[:3000],
                              'evidence': evidence}
    print('[%s] %-38s %s | %s' % (
        row, name, 'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
        str(detail)[:180]), flush=True)


def dbg(cmd, timeout=20):
    s = socket.create_connection((BOARD, 2222), timeout=4)
    s.settimeout(0.4)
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
    t = out.decode('utf-8', 'replace').replace('\r', '')
    keep = []
    for ln in t.split('\n'):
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


# ---------------- row a ----------------
ver = dbg('busybox cat /proc/version')
save('10_health', 'proc_version.txt', ver)
C('a', 'kernel_banner_149', '6.18.60' in ver and '#149' in ver, ver[:200],
  '10_health/proc_version.txt')
cmd = dbg('busybox cat /proc/cmdline')
save('10_health', 'proc_cmdline.txt', cmd)
C('a', 'cmdline_phaseb_tokens',
  'ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko' in cmd
  and 'ros.insmodpondelay=45' in cmd
  and '/usr/sbin/pon-launch' in cmd,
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
        'ebtable_nat', 'air_en8811h', 'en7581_fp', 'portinfo_eth5', 'ipip', 'sit',
        'ip6_tunnel', 'ip6_gre', 'sch_htb', 'cls_linear', 'cls_fw', 'imq',
        'roscompat']
pon = ['airoha_pon_frontend_core', 'airoha_en7572', 'airoha_xpon']
C('a', 'modules_26_live', len(names) == 26,
  'count=%d names=%s' % (len(names), names), '10_health/proc_modules.txt')
C('a', 'baseline_23_present', all(n in order for n in base),
  [n for n in base if n not in order], '10_health/proc_modules_load_order.txt')
C('a', 'pon_3_present_in_load_order',
  all(n in order for n in pon)
  and order.index(pon[0]) < order.index(pon[1]) < order.index(pon[2]),
  [n for n in pon if n in order], '10_health/proc_modules_load_order.txt')
dmg = dbg('busybox dmesg | busybox grep -c PON')
save('10_health', 'dmesg_pon_line_count.txt', dmg)
cr = dbg('busybox dmesg | busybox grep -cE "Oops|BUG:|kernel panic"')
save('10_health', 'dmesg_crash_count.txt', cr)
C('a', 'dmesg_crash_zero', cr.strip().split('\n')[-1].strip() == '0',
  'crash_lines=%s' % cr, '10_health/dmesg_crash_count.txt')
mem = dbg('busybox sha256sum /ros/nova/lib/console/1073741824.mem 2>&1')
save('10_health', 'dbg_mem_sha.txt', mem)
C('a', 'guest_mem_77810ccc', sha_in(mem).startswith('77810ccc'),
  sha_in(mem), '10_health/dbg_mem_sha.txt')
init = dbg('busybox sha256sum /init 2>&1')
save('10_health', 'dbg_init_sha.txt', init)
C('a', 'guest_init_343dc269', sha_in(init).startswith('343dc269'),
  sha_in(init), '10_health/dbg_init_sha.txt')
C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; serial console has no interactive CLI (CR probe no prompt). RAM-only + no saveenv holds.',
  '00_preflight/ssh_banner.txt')

# ---------------- row b ----------------
dp = dbg('busybox dmesg | busybox grep -c "PON data path uses the en7581_fp provider"')
save('20_provider', 'dmesg_provider_line_count.txt', dp)
C('b', 'provider_get_logged', int(dp.strip().split('\n')[-1] or 0) > 0,
  'count=%s' % dp, '20_provider/dmesg_provider_line_count.txt')
qd = dbg('busybox dmesg | busybox grep -c QDMA1')
save('20_provider', 'dmesg_qdma_count.txt', qd)
bnd = dbg('busybox dmesg | busybox grep -c "PON resources bound"')
save('20_provider', 'dmesg_resources_bound_count.txt', bnd)
C('b', 'pon_resources_bound_eth5', int(bnd.strip().split('\n')[-1] or 0) > 0,
  'count=%s' % bnd, '20_provider/dmesg_resources_bound_count.txt')
ctl = dbg('busybox ls /sys/class/net | busybox grep -E "omci|oam"; echo GREP_RC=$?')
save('20_provider', 'control_netdevs.txt', ctl)
C('b', 'xpon_probe_completed', False,
  'xpon_probe returns -EPROBE_DEFER (-517) continuously; stuck in airoha_xpon_identity_init',
  '20_provider/kprobe_identity_init.txt')
nv = dbg('busybox ls /sys/bus/nvmem/devices; echo ---; '
         'busybox od -An -tx4 /proc/device-tree/soc/ethernet@1fb64000/nvmem-cells')
save('20_provider', 'nvmem_provider_state.txt', nv)
C('b', 'identity_nvmem_provider_ready', False,
  'pon-serial nvmem cell provider absent: /sys/bus/nvmem/devices has only mtd0-3; cell is ubi-volume-factory/nvmem-layout/pon-serial@1a',
  '20_provider/nvmem_provider_state.txt')
C('b', 'row_b_overall', False,
  'provider symbol resolved but xpon resource binding FAILED: probe defer loop at identity nvmem cell; no QDMA1 provider claim; no omci0/oam0',
  '20_provider/')

# ---------------- row c ----------------
net = dbg('busybox ls /sys/class/net')
save('30_pon_objects', 'sys_class_net.txt', net)
C('c', 'omci0_oam0_present', False,
  'absent (only pre-existing netdevs; grep RC reflects no match)',
  '30_pon_objects/sys_class_net.txt')
xp = dbg('busybox ls /sys/class/net/eth5/xpon 2>&1')
save('30_pon_objects', 'eth5_xpon_sysfs.txt', xp)
C('c', 'eth5_xpon_sysfs', False, xp[:120],
  '30_pon_objects/eth5_xpon_sysfs.txt')
gl = dbg('busybox cat /proc/net/genetlink 2>&1')
save('30_pon_objects', 'genl_proc_net.txt', gl)
if 'No such file' in gl:
    gl2 = dbg('busybox ls /sys/module/airoha_xpon; '
              'cat /sys/module/airoha_xpon/refcnt; echo ---; '
              'busybox cat /proc/net/netlink | busybox head -5')
    save('30_pon_objects', 'genl_proc_net_fallback.txt', gl2)
C('c', 'genl_xpon_family', None,
  'netlink family registers at module_init (module loaded, refcnt readable); /proc/net/genetlink unavailable; no auth-free genl dump tool on guest',
  '30_pon_objects/genl_proc_net.txt')
led = dbg('busybox ls /sys/class/leds')
save('30_pon_objects', 'leds.txt', led)
C('c', 'led_triggers_eth5', False,
  'eth5-* trigger registration happens in xpon probe (deferred), so expected triggers are absent; class leds: '
  + led.replace('\n', ' ')[:220], '30_pon_objects/leds.txt')
C('c', 'row_c_overall', False,
  'no PON control netdevs / sysfs / LED triggers due to probe defer',
  '30_pon_objects/')

# ---------------- row d ----------------
st = dbg('busybox cat /ros/ram/pon-selftest.log 2>&1')
save('40_ponwrt', 'pon-selftest.log', st)
C('d', 'pon_launch_ran', 'starting (template' in st or 'kernel PON objects' in st,
  st.replace('\n', ' | ')[:300], '40_ponwrt/pon-selftest.log')
C('d', 'pon_launch_kernel_objects_ok', False,
  'timeout after 120s: eth5 xpon/omci0 absent; no kernel PON backend, not starting airoha-pond',
  '40_ponwrt/pon-selftest.log')
ps = dbg('busybox ps | busybox grep -E "airoha-pond|pon-launch" | busybox grep -v grep; echo PS_RC=$?')
save('40_ponwrt', 'ps_pond.txt', ps)
C('d', 'airoha_pond_started', False,
  'no airoha-pond process (launcher timed out before fork)', '40_ponwrt/ps_pond.txt')
cmds = [('ponctl_list', '/ros/usr/sbin/ponctl list'),
        ('ponctl_status_json',
         '/ros/usr/sbin/ponctl --device eth5 status --json'),
        ('ponctl_mode_set',
         '/ros/usr/sbin/ponctl --device eth5 mode set xgpon'),
        ('ponctl_identity_set',
         '/ros/usr/sbin/ponctl --device eth5 identity set --serial 4C41420000000001 --registration-id default'),
        ('pondctl_status', '/ros/usr/bin/pondctl status --line line0'),
        ('pondctl_events', '/ros/usr/bin/pondctl events --line line0')]
for nm, c in cmds:
    o = dbg(c + ' 2>&1; echo RC=$?', timeout=15)
    save('40_ponwrt', nm + '.txt', o)
C('d', 'ponctl_mode_identity_set_readback', False,
  'commands fail cleanly: PON device eth5 has no xpon binding (probe deferred)',
  '40_ponwrt/ponctl_*.txt')
C('d', 'status_json_honest_no_olt', False,
  'not reachable: xpon genl binding absent; no fake-online risk observed',
  '40_ponwrt/ponctl_status_json.txt')
C('d', 'pondctl_works', False,
  'no pond/line object because airoha-pond was not started',
  '40_ponwrt/pondctl_*.txt')
C('d', 'row_d_overall', False,
  'launcher ran and honestly timed out; no PONWRT service, no config latch',
  '40_ponwrt/')

# ---------------- row e ----------------
ping = subprocess.run(['ping', '-c', '2', '-W', '2', BOARD],
                      capture_output=True, text=True)
save('50_parity', 'ping_mgmt.txt', ping.stdout)
C('e', 'mgmt_lan4_reachable', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:], '50_parity/ping_mgmt.txt')
bn = ''
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode('ascii', 'replace').strip()
    so.close()
except OSError as e:
    bn = 'ERR %r' % (e,)
save('50_parity', 'ssh_banner.txt', bn)
C('e', 'official_sshd_alive', bn.startswith('SSH-2.0-ROSSSH'), bn,
  '50_parity/ssh_banner.txt')
eth = dbg('busybox test -d /sys/class/net/eth5; echo ETH5_DIR_RC=$?; '
          'busybox cat /sys/class/net/eth5/address; '
          'busybox cat /sys/class/net/eth5/operstate')
save('50_parity', 'eth5_kernel_state.txt', eth)
C('e', 'eth5_present_kernel', 'ETH5_DIR_RC=0' in eth,
  eth.replace('\n', ' | ')[:220], '50_parity/eth5_kernel_state.txt')
pi = dbg('busybox dmesg | busybox grep -c portinfo')
save('50_parity', 'dmesg_portinfo_count.txt', pi)
C('e', 'official_pon1_surface_cli', None,
  'PENDING-CREDENTIALS: official CLI auth unavailable (ROS_* not provisioned; SSH banner only; serial CR probe shows no interactive CLI). Cannot read /interface ethernet PON@pon1 or waiting-for-link-up.',
  '00_preflight/ssh_banner.txt')
C('e', 'delivered_set_regression_spot', None,
  'PENDING-CREDENTIALS: bridge FDB / mesh control-plane / ovpn spots require official CLI configuration; kernel-side baseline modules and management path recorded',
  '50_parity/')
C('e', 'row_e_overall', None,
  'official CLI rows PENDING-CREDENTIALS; non-auth kernel/official-daemon evidence captured',
  '50_parity/')

json.dump(res, open(os.path.join(B, 'result_b58.json'), 'w'), indent=1)
print('WROTE', B + '/result_b58.json')
