#!/usr/bin/env python3
"""Boot #59 validation rows a-e via dbgsh (credential-free observation channels)."""
import hashlib
import json
import os
import re
import socket
import subprocess
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board59_pon_20261207'
BOARD = '192.168.50.136'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}}}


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
    print('[%s] %-40s %s | %s' % (
        row, name, 'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
        str(detail)[:180]), flush=True)


def dbg(cmd, timeout=25):
    s = socket.create_connection((BOARD, 2222), timeout=5)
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


def last_num(t):
    m = re.search(r'(\d+)\s*$', (t or '').strip())
    return int(m.group(1)) if m else -1


# ================= row a =================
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
        'ebtable_nat', 'air_en8811h', 'en7581_fp', 'portinfo_eth5', 'ipip',
        'sit', 'ip6_tunnel', 'ip6_gre', 'sch_htb', 'cls_linear', 'cls_fw',
        'imq', 'roscompat']
pon = ['airoha_pon_frontend_core', 'airoha_en7572', 'airoha_xpon']
C('a', 'modules_26_live', len(names) == 26,
  'count=%d names=%s' % (len(names), names), '10_health/proc_modules.txt')
C('a', 'baseline_23_present', all(n in order for n in base),
  [n for n in base if n not in order], '10_health/proc_modules_load_order.txt')
C('a', 'pon_3_present_in_load_order',
  all(n in order for n in pon)
  and order.index(pon[0]) < order.index(pon[1]) < order.index(pon[2]),
  [n for n in pon if n in order], '10_health/proc_modules_load_order.txt')

cr = dbg('busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"')
save('10_health', 'dmesg_crash_count.txt', cr)
C('a', 'dmesg_crash_zero', last_num(cr) == 0, 'crash_lines=%s' % cr,
  '10_health/dmesg_crash_count.txt')

mem = dbg('busybox sha256sum /ros/nova/lib/console/1073741824.mem 2>&1')
save('10_health', 'dbg_mem_sha.txt', mem)
C('a', 'guest_mem_77810ccc', sha_in(mem).startswith('77810ccc'),
  sha_in(mem), '10_health/dbg_mem_sha.txt')
init = dbg('busybox sha256sum /init 2>&1')
save('10_health', 'dbg_init_sha.txt', init)
C('a', 'guest_init_343dc269', sha_in(init).startswith('343dc269'),
  sha_in(init), '10_health/dbg_init_sha.txt')

dprov = dbg('busybox dmesg | busybox grep -c "PON data path uses the '
            'en7581_fp provider"')
save('10_health', 'dmesg_provider_count.txt', dprov)
C('a', 'provider_line_exactly_once', last_num(dprov) == 1,
  'count=%s' % dprov, '10_health/dmesg_provider_count.txt')
dbnd = dbg('busybox dmesg | busybox grep -c "PON resources bound to eth5"')
save('10_health', 'dmesg_resources_bound_count.txt', dbnd)
C('a', 'resources_bound_exactly_once', last_num(dbnd) == 1,
  'count=%s' % dbnd, '10_health/dmesg_resources_bound_count.txt')

C('a', 'write_sect_0_0', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable; serial '
  'console has no interactive CLI. RAM-only + no saveenv holds.',
  '00_preflight/ssh_banner_pre.txt')

# ================= row b =================
qdm = dbg('busybox dmesg | busybox grep -c QDMA1')
save('20_provider_pon', 'dmesg_qdma_count.txt', qdm)
C('b', 'qdma1_events', last_num(qdm) >= 1, 'count=%s' % qdm,
  '20_provider_pon/dmesg_qdma_count.txt')
er = dbg('busybox dmesg | busybox grep -c "eth5 ready"')
save('20_provider_pon', 'dmesg_eth5_ready_count.txt', er)
C('b', 'eth5_ready_provider', last_num(er) >= 1, 'count=%s' % er,
  '20_provider_pon/dmesg_eth5_ready_count.txt')

xp = dbg('busybox ls -l /sys/class/net/eth5/xpon 2>&1')
save('20_provider_pon', 'eth5_xpon_link.txt', xp)
C('b', 'eth5_xpon_link', 'xpon ->' in xp, xp[:200],
  '20_provider_pon/eth5_xpon_link.txt')
attrs = dbg('busybox ls /sys/class/net/eth5/xpon/ 2>&1')
save('20_provider_pon', 'eth5_xpon_attrs.txt', attrs)
need_attrs = ['serial_number', 'active_serial_number', 'registration_id',
              'data_path', 'service_ready']
C('b', 'xpon_sysfs_attrs', all(a in attrs.split() for a in need_attrs),
  attrs.replace('\n', ' '), '20_provider_pon/eth5_xpon_attrs.txt')

svals = {}
for a in ['serial_number', 'active_serial_number', 'registration_id',
          'data_path', 'service_ready']:
    v = dbg('busybox cat /sys/class/net/eth5/xpon/%s 2>&1' % a)
    svals[a] = v.strip()
    save('20_provider_pon', 'attr_%s.txt' % a, v)
# Kernel default is "none" at probe; pon-launch applies the lab identity from
# /pon/pon.conf before eth5 is brought up (selftest records active=none first).
sel_b = dbg('busybox cat /ros/ram/pon-selftest.log 2>&1', timeout=20)
save('20_provider_pon', 'pon-selftest-kernel-default.txt', sel_b)
C('b', 'identity_kernel_none_then_userspace_set',
  svals['serial_number'].split('\n')[-1].strip() == '4c41420000000001'
  and svals['active_serial_number'].split('\n')[-1].strip() == '4c41420000000001'
  and 'active_serial_number: none' in sel_b
  and 'serial_number: 4c41420000000001' in sel_b,
  'current serial=%r active=%r reg=%r; selftest shows pre-line active=none '
  'then userspace set (launcher ponctl-identity status=0)' % (
      svals['serial_number'][-40:], svals['active_serial_number'][-40:],
      svals['registration_id'][-40:]),
  '20_provider_pon/pon-selftest-kernel-default.txt')

ctl = dbg('busybox ls /sys/class/net | busybox grep -E "^(omci|oam)"; '
          'echo GREP_RC=$?')
save('20_provider_pon', 'control_netdevs.txt', ctl)
C('b', 'omci0_oam0_present', 'omci0' in ctl.split()
  and 'oam0' in ctl.split(), ctl.replace('\n', ' '),
  '20_provider_pon/control_netdevs.txt')
for nd in ['omci0', 'oam0']:
    o = dbg('busybox cat /sys/class/net/%s/operstate; '
            'busybox cat /sys/class/net/%s/address' % (nd, nd))
    save('20_provider_pon', '%s_state.txt' % nd, o)

leds = dbg('busybox ls /sys/class/leds')
save('20_provider_pon', 'leds_class.txt', leds)
trg = dbg('for f in /sys/class/leds/*/trigger; do printf "%s: " "$f"; '
          'busybox cat "$f"; done; echo TRIG_DONE')
save('20_provider_pon', 'leds_triggers.txt', trg)
C('b', 'led_triggers_eth5', all(x in trg for x in (
    'eth5-registration', 'eth5-los', 'eth5-online')),
  trg.replace('\n', ' | ')[:400], '20_provider_pon/leds_triggers.txt')
br = dbg('for f in /sys/class/leds/*/brightness; do printf "%s: " "$f"; '
         'busybox cat "$f"; done; echo BR_DONE')
save('20_provider_pon', 'leds_brightness_1.txt', br)
time.sleep(1.2)
br2 = dbg('for f in /sys/class/leds/*/brightness; do printf "%s: " "$f"; '
          'busybox cat "$f"; done; echo BR_DONE')
save('20_provider_pon', 'leds_brightness_2.txt', br2)
C('b', 'led_state_captured', 'BR_DONE' in br and 'BR_DONE' in br2,
  (br.replace('\n', ' | ') + ' /// ' + br2.replace('\n', ' | '))[:500],
  '20_provider_pon/leds_brightness_1.txt')

lgpio = dbg('busybox ls /sys/bus/platform/devices | busybox grep -x leds; '
            'echo DEV_RC=$?; busybox ls /sys/bus/platform/drivers | '
            'busybox grep -i led; echo DRV_RC=$?; busybox grep -i led '
            '/proc/modules; echo MOD_RC=$?')
save('20_provider_pon', 'leds_gpio_driver_state.txt', lgpio)
C('b', 'led_gpio_class_devices', None,
  'eth5-* triggers registered, but gpio-leds devices (led-1/2/3) are not '
  'instantiated: DT platform device leds exists, yet no leds-gpio driver is '
  'present in kernel #149 (drivers list empty, no module). Physical LOS '
  'illumination unverifiable; underlying state honest (MD32 los=0x01, '
  'optical_signal=false). Not caused by the PON DT fix.',
  '20_provider_pon/leds_gpio_driver_state.txt')

gl = dbg('busybox cat /proc/net/genetlink 2>&1')
save('20_provider_pon', 'genl_proc_net.txt', gl)
if 'No such file' in gl:
    gl2 = dbg('busybox cat /sys/module/airoha_xpon/refcnt 2>&1; echo ---; '
              'busybox cat /proc/net/netlink | busybox head -8')
    save('20_provider_pon', 'genl_proc_net_fallback.txt', gl2)
C('b', 'genl_xpon_family', None,
  'netlink family registers at module_init; /proc/net/genetlink unavailable '
  'and no auth-free genl dump tool on guest (same as Boot #58)',
  '20_provider_pon/genl_proc_net.txt')

# ================= row c =================
st = dbg('busybox cat /ros/ram/pon-selftest.log 2>&1', timeout=20)
save('30_ponwrt', 'pon-selftest.log', st)
C('c', 'pon_launch_selfcheck_ok',
  'kernel PON objects present after' in st
  and 'ponctl-mode status=0' in st
  and 'ponctl-identity status=0' in st
  and 'eth5 up: ok' in st and 'omci0 up: ok' in st
  and 'timeout after' not in st,
  st.replace('\n', ' | ')[:500], '30_ponwrt/pon-selftest.log')
C('c', 'airoha_pond_started_log', 'airoha-pond started pid=' in st,
  [ln for ln in st.split('\n') if 'airoha-pond started' in ln][:1],
  '30_ponwrt/pon-selftest.log')
C('c', 'ponctl_config_status_zero',
  'ponctl-mode status=0' in st and 'ponctl-identity status=0' in st,
  [ln for ln in st.split('\n') if 'ponctl-' in ln][:4],
  '30_ponwrt/pon-selftest.log')

ps = dbg('busybox ps | busybox grep -E "airoha-pond|pon-launch" | '
         'busybox grep -v grep; echo PS_RC=$?')
save('30_ponwrt', 'ps_pond.txt', ps)
C('c', 'airoha_pond_process', 'airoha-pond' in ps,
  ps.replace('\n', ' | ')[:300], '30_ponwrt/ps_pond.txt')

tools = dbg('busybox ls -l /ros/usr/sbin/ponctl /ros/usr/bin/pondctl 2>&1')
save('30_ponwrt', 'tools_present.txt', tools)

lst = dbg('/ros/usr/sbin/ponctl list 2>&1; echo RC=$?', timeout=20)
save('30_ponwrt', 'ponctl_list.txt', lst)
C('c', 'ponctl_list_eth5', 'device=eth5' in lst, lst.replace('\n', ' | ')[:300],
  '30_ponwrt/ponctl_list.txt')

id_before = dbg('/ros/usr/sbin/ponctl --device eth5 identity 2>&1; echo RC=$?',
                timeout=20)
save('30_ponwrt', 'ponctl_identity_before.txt', id_before)

mode_set = dbg('/ros/usr/sbin/ponctl --device eth5 mode set xgpon 2>&1; '
               'echo RC=$?', timeout=20)
save('30_ponwrt', 'ponctl_mode_set.txt', mode_set)
C('c', 'ponctl_mode_set_rc0', 'RC=0' in mode_set,
  mode_set.replace('\n', ' | ')[:300], '30_ponwrt/ponctl_mode_set.txt')

id_set = dbg('/ros/usr/sbin/ponctl --device eth5 identity set --serial '
             '4C41420000000001 --registration-id default 2>&1; echo RC=$?',
             timeout=20)
save('30_ponwrt', 'ponctl_identity_set.txt', id_set)
C('c', 'ponctl_identity_set_rc0', 'RC=0' in id_set,
  id_set.replace('\n', ' | ')[:400], '30_ponwrt/ponctl_identity_set.txt')

id_after = dbg('/ros/usr/sbin/ponctl --device eth5 identity 2>&1; echo RC=$?; '
               'echo ---SYSFS---; '
               'busybox cat /sys/class/net/eth5/xpon/serial_number; '
               'busybox cat /sys/class/net/eth5/xpon/active_serial_number; '
               'busybox cat /sys/class/net/eth5/xpon/registration_id',
               timeout=20)
save('30_ponwrt', 'ponctl_identity_after.txt', id_after)
C('c', 'identity_readback',
  '4c41420000000001' in id_after.lower()
  and 'RC=0' in id_after,
  id_after.replace('\n', ' | ')[:500],
  '30_ponwrt/ponctl_identity_after.txt')

status = dbg('/ros/usr/sbin/ponctl status --json 2>&1; echo RC=$?', timeout=25)
save('30_ponwrt', 'ponctl_status_json.txt', status)
js = status
life = re.search(r'"lifecycle"\s*:\s*"([^"]+)"', js)
osig = re.search(r'"optical_signal"\s*:\s*(true|false)', js)
rxp = re.search(r'"rx_power_dbm"\s*:\s*(-?\d+(?:\.\d+)?)', js)
rst = re.search(r'"onu_state"\s*:\s*"([^"]+)"', js)
honest = (bool(life) and life.group(1) == 'wait-optical-signal'
          and bool(osig) and osig.group(1) == 'false'
          and bool(rxp) and abs(float(rxp.group(1)) + 40.0) < 6.0)
fake = re.search(r'"service_ready"\s*:\s*true', js) is not None
C('c', 'status_json_honest_no_olt', honest and not fake,
  'lifecycle=%s optical_signal=%s rx_power=%s onu_state=%s service_ready_true=%s'
  % (life.group(1) if life else '?', osig.group(1) if osig else '?',
     rxp.group(1) if rxp else '?', rst.group(1) if rst else '?', fake),
  '30_ponwrt/ponctl_status_json.txt')

pd_st = dbg('/ros/usr/bin/pondctl status --line line0 2>&1; echo RC=$?',
            timeout=20)
save('30_ponwrt', 'pondctl_status.txt', pd_st)
pd_ev = dbg('/ros/usr/bin/pondctl events --line line0 2>&1; echo RC=$?',
            timeout=20)
save('30_ponwrt', 'pondctl_events.txt', pd_ev)
C('c', 'pondctl_available', 'RC=0' in pd_st and '"protocol_version":1' in pd_st,
  pd_st.replace('\n', ' | ')[:300], '30_ponwrt/pondctl_status.txt')
C('c', 'pondctl_events_available',
  'RC=0' in pd_ev and 'OMCI daemon started' in pd_ev,
  pd_ev.replace('\n', ' | ')[:300], '30_ponwrt/pondctl_events.txt')
C('c', 'pond_honest_no_olt',
  '"channel_available":false' in pd_st and '"backend_state":"inactive"' in pd_st
  and '"authentication_status":null' in pd_st,
  'channel_available/backend/authentication parsed from pondctl JSON',
  '30_ponwrt/pondctl_status.txt')
C('c', 'pond_runtime_repair_note', None,
  'Phase B runtime gap: initramfs /var/run resolves to /rw/run -> /flash/rw/run '
  '(absent), so the launcher-forked airoha-pond exited at UnixListener bind '
  '(ENOENT) and pondctl-status logged status=256. RAM-only environment repair '
  'applied for validation: mkdir /var/run in compat namespace + copy '
  'authoritative /ros/etc/config/pon + restart /ros/usr/sbin/airoha-pond. '
  'Initrd/launcher must create /var/run in the next build (P-B-10).',
  '30_ponwrt/ps_pond.txt')

# ================= row d =================
ping = subprocess.run(['ping', '-c', '2', '-W', '2', BOARD],
                      capture_output=True, text=True)
save('40_parity', 'ping_mgmt.txt', ping.stdout)
C('d', 'mgmt_lan4_reachable', ping.returncode == 0,
  ping.stdout.strip().splitlines()[-2:], '40_parity/ping_mgmt.txt')
bn = ''
try:
    so = socket.create_connection((BOARD, 22), timeout=4)
    so.settimeout(3)
    bn = so.recv(128).decode('ascii', 'replace').strip()
    so.close()
except OSError as e:
    bn = 'ERR %r' % (e,)
save('40_parity', 'ssh_banner.txt', bn)
C('d', 'official_sshd_alive', bn.startswith('SSH-2.0-ROSSSH'), bn,
  '40_parity/ssh_banner.txt')

eth = dbg('busybox cat /sys/class/net/eth5/address; '
          'busybox cat /sys/class/net/eth5/operstate; '
          'busybox cat /sys/class/net/eth5/carrier')
save('40_parity', 'eth5_kernel_state.txt', eth)
pi = dbg('busybox dmesg | busybox grep -c portinfo')
save('40_parity', 'dmesg_portinfo_count.txt', pi)
C('d', 'eth5_kernel_present', '02:dd:57:d4:b6:f7' in eth.lower(),
  eth.replace('\n', ' | '), '40_parity/eth5_kernel_state.txt')

psd = dbg('busybox ps | busybox grep -E "loader|/nova/bin/net|bridge2|sstore|'
          'moduler|parser" | busybox grep -v grep | busybox head -20; '
          'echo PS_RC=$?')
save('40_parity', 'official_daemons.txt', psd)
C('d', 'official_daemons_running', 'loader' in psd,
  psd.replace('\n', ' | ')[:400], '40_parity/official_daemons.txt')

C('d', 'official_pon1_surface_cli', None,
  'PENDING-CREDENTIALS: official RouterOS CLI auth unavailable (ROS_* not '
  'provisioned; SSH banner only; serial console is not interactive CLI). '
  'Cannot read PON@pon1 / waiting-for-link-up.', '00_preflight/ssh_banner_pre.txt')
C('d', 'delivered_set_regression_spot', None,
  'PENDING-CREDENTIALS: bridge FDB / mesh / ovpn official CLI spots require '
  'auth; kernel-side baseline modules and management path captured.',
  '40_parity/')

json.dump(res, open(os.path.join(B, 'result_b59.json'), 'w'), indent=1)
print('WROTE', B + '/result_b59.json')
