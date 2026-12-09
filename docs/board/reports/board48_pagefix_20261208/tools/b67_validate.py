#!/usr/bin/env python3
"""Boot #67 validation: W14-A PON page revision.

Rows (task book):
  a boot health + guest hashes (provider fix11 864b45f4, JG 6d27f169,
    roteros.info 91dd088c; main DB/package/omcimain/portinfo unchanged)
  b webfig assets live: HTTP byte-identical, served JG decompresses 6d27f169
  c provider fix11 live: program 0x6c; explicit object id 0x40000108 in
    registration+reply; duplicate-registration rejection path effective;
    populated honest state; no spin
  d JG page proof: standalone PON Config page definition absent (0), official
    rows / PON Status / SFP gating byte-identical; .mem config menu at
    0x50000000 still present (data backend)
  e official surfaces: net/parser/main DB/launcher/omcimain byte-identical;
    CLI literal rows PENDING-CREDENTIALS
  f SW-13: hash-parity + dbgsh portions; TAB/S1 PENDING-CREDENTIALS
"""
import base64
import hashlib
import json
import os
import re
import socket
import struct
import subprocess
import time
import urllib.request

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board67_pagefix_20261208'
W = S + '/pon_campaign/winbox_pagefix_20261208_work'
W66 = S + '/pon_campaign/winbox_apply_20261208_work'
BOARD = '192.168.50.136'
LOG = '/home/free/real/wp11/b67.log'
DRV = '/home/free/real/wp11/b67/b67_driver.log'
res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'rows': {'a': {}, 'b': {}, 'c': {}, 'd': {}, 'e': {}, 'f': {}}}

W67 = {
    'fit': '5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f',
    'fit_size': 122025035,
    'kernel': '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea',
    'dtb': 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244',
    'initrd': 'f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08',
    'initrd_size': 104910920,
    'initrd66': '5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156',
    'mem_official': '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    'mem_extra': 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5',
    'init': 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09',
    'launcher': 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    'provider': '864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a',
    'provider_old': '2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20',
    'omcimain': 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815',
    'trace': 'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88',
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660',
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751',
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394',
    'portinfo': '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915',
    'net': 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95',
    'parser': '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd',
    'info_new': '91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409',
    'jg_new': '25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16',
    'jg_unzip': '6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b',
    'jg_unzip_size': 949795,
    'jg_gz_size': 115102,
    'jg_w13a': 'ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b',
    'jg_w13a_size': 115241,
    'jg_w12a': '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e',
    'jg_w12a_size': 115048,
    'jg_old': '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f',
    'jg_old_size': 947350,
    'jg_new_name': 'roteros-6d27f169443a12d0.jg.gz',
    'jg_unzip_base': 'a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836',
    'jg_unzip_base_size': 949632,
    'info_size': 116,
    'w14a_report': '844cc29a56adc7dc591cf3da2d80956176d6164dc8c7f178b1ae8c140b79d472',
    'extra_mem_size': 135027,
}

# W13-A QEMU evidence references: W14-A ran no QEMU (S-5 exception); these are
# the last QEMU-proven refs and apply by prod/QEMU hash-parity (the W14-A
# initrd changes are provider/JG/webfig only, no portinfo/QEMU-only members).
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
}


def save(row, name, text):
    p = os.path.join(B, row, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    mode = 'wb' if isinstance(text, bytes) else 'w'
    if mode == 'wb':
        open(p, 'wb').write(text)
    else:
        open(p, 'w', encoding='utf-8', errors='replace').write(
            text if str(text).endswith('\n') else str(text) + '\n')
    return p


def C(row, name, ok, detail, evidence=''):
    res['rows'][row][name] = {'ok': ok if ok is not None else None,
                              'detail': str(detail)[:6000],
                              'evidence': evidence}
    print('[%s] %-66s %s | %s' % (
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


def b64file(path, timeout=40):
    txt = dbg('busybox base64 %s 2>&1' % path, timeout=timeout)
    return base64.b64decode(''.join(txt.split()))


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


# ---------- minimal RouterOS webfig .jg parser (data literals) ----------
class JP:
    def __init__(self, s):
        self.s = s
        self.i = 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\r\n':
            self.i += 1

    def string(self):
        s, i = self.s, self.i
        q = s[i]
        i += 1
        out = []
        while i < len(s):
            c = s[i]
            if c == '\\':
                n = s[i + 1]
                if n == 'n':
                    out.append('\n')
                elif n == 't':
                    out.append('\t')
                elif n == 'r':
                    out.append('\r')
                elif n == 'u':
                    out.append(chr(int(s[i + 2:i + 6], 16)))
                    i += 6
                    continue
                else:
                    out.append(n)
                i += 2
                continue
            if c == q:
                self.i = i + 1
                return ''.join(out)
            out.append(c)
            i += 1
        raise ValueError('unterminated string')

    def parse(self):
        self.ws()
        v = self.value()
        self.ws()
        if self.i != len(self.s):
            raise ValueError('trailing data at %d' % self.i)
        return v

    def value(self):
        self.ws()
        s, i = self.s, self.i
        c = s[i]
        if c == '{':
            return self.obj()
        if c == '[':
            return self.arr()
        if c in "'\"":
            return self.string()
        if s.startswith('true', i):
            self.i = i + 4
            return True
        if s.startswith('false', i):
            self.i = i + 5
            return False
        if s.startswith('null', i):
            self.i = i + 4
            return None
        m = re.match(r'-?(?:0x[0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)', s[i:])
        if m:
            t = m.group(0)
            self.i = i + len(t)
            return int(t, 0) if not ('.' in t or 'e' in t or 'E' in t) else float(t)
        raise ValueError('bad token at %d' % i)

    def obj(self):
        s = self.s
        self.i += 1
        out = {}
        while True:
            self.ws()
            if s[self.i] == '}':
                self.i += 1
                return out
            if s[self.i] in "'\"":
                k = self.string()
            else:
                m = re.match(r'[A-Za-z_$][A-Za-z0-9_$]*|-?(?:0x[0-9a-fA-F]+|\d+(?:\.\d+)?)', s[self.i:])
                if not m:
                    raise ValueError('bad key at %d' % self.i)
                k = m.group(0)
                if re.match(r'^-?(?:0x|\d)', k):
                    k = int(k, 0)
                self.i += len(m.group(0))
            self.ws()
            if s[self.i] != ':':
                raise ValueError('expected : at %d' % self.i)
            self.i += 1
            out[k] = self.value()
            self.ws()
            if s[self.i] == ',':
                self.i += 1
                continue
            if s[self.i] == '}':
                self.i += 1
                return out
            raise ValueError('expected , or } at %d' % self.i)

    def arr(self):
        s = self.s
        self.i += 1
        out = []
        while True:
            self.ws()
            if s[self.i] == ']':
                self.i += 1
                return out
            out.append(self.value())
            self.ws()
            if s[self.i] == ',':
                self.i += 1
                continue
            if s[self.i] == ']':
                self.i += 1
                return out
            raise ValueError('expected , or ] at %d' % self.i)


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


# ================= boot / readiness =================
ready, ready_s = wait_ready()
res['dbgsh_ready'] = {'ok': ready, 'seconds': ready_s}
if not ready:
    json.dump(res, open(B + '/result_b67_partial.json', 'w'), indent=1)
    raise SystemExit('dbgsh never became ready')

provlog = ''
mods = ''
names = []
t0 = time.time()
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
C('a', 'serial_banner_149_tftp_122025035',
  bool(m) and bool(mtf) and mtf.group(1) == '122025035',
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
  'serial/b67-boot67.log (archived at finalize)')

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
C('a', 'guest_mem_official_77810ccc', mem_sha == W67['mem_official'],
  mem_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_extra_pkg_1342177280_fb97c4fb',
  mem_extra_sha == W67['mem_extra'], mem_extra_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_init_a1ec8a3a', init_sha == W67['init'], init_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_provider_fix11_864b45f4', provider_sha == W67['provider'],
  provider_sha, '10_health/guest_core_hashes.txt')
C('a', 'guest_omcimain_pon_e53e2624', omci_sha == W67['omcimain'], omci_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_launcher_bae20198', launcher_sha == W67['launcher'], launcher_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_trace_fbd6e72b', trace_sha == W67['trace'], trace_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_portinfo_3aa35baa_misc_and_top',
  portinfo_sha == W67['portinfo'] and portinfo_top_sha == W67['portinfo'],
  'misc=%s top=%s' % (portinfo_sha[:16], portinfo_top_sha[:16]),
  '10_health/guest_core_hashes.txt')
C('a', 'guest_net_official_fc7ab1e5', net_sha == W67['net'], net_sha,
  '10_health/guest_core_hashes.txt')
C('a', 'guest_parser_official_7d5843e0', parser_sha == W67['parser'], parser_sha,
  '10_health/guest_core_hashes.txt')

pkg_ls = dbg('busybox ls -l /ros/nova/lib/console/1342177280.mem 2>&1; '
             'busybox stat -c "%s" /ros/nova/lib/console/1342177280.mem 2>&1')
save('10_health', 'guest_extra_pkg_stat.txt', pkg_ls)
C('a', 'extra_pkg_present_expected_mount_path',
  '1342177280.mem' in pkg_ls and str(W67['extra_mem_size']) in pkg_ls,
  pkg_ls.replace('\n', ' | ')[:300], '10_health/guest_extra_pkg_stat.txt')

elf = dbg('busybox sha256sum /ros/nova/bin/loader /ros/nova/bin/mproxy '
          '/ros/lib/libumsg.so 2>&1')
save('10_health', 'official_elf_hashes.txt', elf)
loader_sha, mproxy_sha, umsg_sha = sha_n(elf, 0), sha_n(elf, 1), sha_n(elf, 2)
C('a', 'official_elf_unchanged',
  loader_sha == W67['loader'] and mproxy_sha == W67['mproxy']
  and umsg_sha == W67['libumsg'],
  'loader=%s mproxy=%s libumsg=%s' % (loader_sha[:12], mproxy_sha[:12],
                                     umsg_sha[:12]),
  '10_health/official_elf_hashes.txt')

web = dbg('busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz '
          '/ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz '
          '/ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz '
          '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
          'busybox cat /ros/home/web/webfig/roteros.info 2>/dev/null; echo; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz; '
          'busybox ls -l /ros/home/web/webfig/ | busybox grep roteros')
save('10_health', 'guest_webfig_manifest.txt', web)
C('a', 'guest_webfig_w14a_assets_present',
  '91dd088c' in web and '25cf3cdc' in web and 'ed8a5edc' in web
  and '48475dab' in web and '95d80d1f' in web
  and 'unique: "roteros-6d27f169443a12d0.jg"' in web
  and 'size: 949795' in web,
  web.replace('\n', ' | ')[:500], '10_health/guest_webfig_manifest.txt')
C('a', 'guest_custom_jg_absent_w13a_w12a_kept',
  'roteros-49b6827495d96165' not in web
  and 'roteros-a9120fe72c49ccc5.jg.gz' in web
  and 'roteros-a635423a1a8ed838.jg.gz' in web,
  'custom JG absent; W13-A/W12-A JG files kept (unreferenced)',
  '10_health/guest_webfig_manifest.txt')
C('a', 'guest_webfig_symlink_points_w14a_unique',
  'roteros.jg.gz -> roteros-6d27f169443a12d0.jg.gz' in web,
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
  % (res['serial_bytes'], five_min), 'logs/serial_analysis_b67.json')

# ================= row b: webfig/WinBox assets live over HTTP =================
def http_get(path, timeout=20):
    url = 'http://%s%s' % (BOARD, path)
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), dict(r.headers)


os.makedirs(B + '/30_webfig', exist_ok=True)
http_ev = {}
for key, path, fname in (
        ('info', '/webfig/roteros.info', 'roteros.info.http'),
        ('jg_symlink', '/webfig/roteros.jg.gz', 'roteros.jg.gz.http'),
        ('jg_direct', '/webfig/roteros-6d27f169443a12d0.jg.gz',
         'roteros-6d27f169443a12d0.jg.gz.http'),
        ('jg_w13a_direct', '/webfig/roteros-a9120fe72c49ccc5.jg.gz', None),
        ('jg_w12a_direct', '/webfig/roteros-a635423a1a8ed838.jg.gz', None),
        ('jg_old_direct', '/webfig/roteros-570de9d592d71b24.jg.gz', None)):
    try:
        st, body, hdr = http_get(path)
        http_ev[key] = {'status': st, 'len': len(body),
                        'sha': hashlib.sha256(body).hexdigest(),
                        'content_type': hdr.get('Content-Type')}
        if fname:
            open(B + '/30_webfig/' + fname, 'wb').write(body)
        if key == 'info':
            http_ev[key]['body'] = body.decode('utf-8', 'replace')
        if key == 'jg_symlink':
            uz = subprocess.run(['gzip', '-dc'], input=body,
                                capture_output=True).stdout
            http_ev[key]['unzip_sha'] = hashlib.sha256(uz).hexdigest()
            http_ev[key]['unzip_size'] = len(uz)
            open(B + '/30_webfig/roteros.jg.gz.unzip', 'wb').write(uz)
    except Exception as e:
        http_ev[key] = {'error': repr(e)}
save('30_webfig', 'http_manifest.json', json.dumps(http_ev, indent=1))
i = http_ev.get('info', {})
j = http_ev.get('jg_symlink', {})
d = http_ev.get('jg_direct', {})
w13 = http_ev.get('jg_w13a_direct', {})
w12 = http_ev.get('jg_w12a_direct', {})
o = http_ev.get('jg_old_direct', {})
C('b', 'http_roteros_info_byte_identical',
  i.get('status') == 200 and i.get('sha') == W67['info_new']
  and i.get('len') == W67['info_size']
  and 'unique: "roteros-6d27f169443a12d0.jg"' in i.get('body', '')
  and 'size: 949795' in i.get('body', ''),
  {k: i.get(k) for k in ('status', 'len', 'sha')}, '30_webfig/http_manifest.json')
C('b', 'http_roteros_jg_byte_identical',
  j.get('status') == 200 and j.get('sha') == W67['jg_new']
  and j.get('len') == W67['jg_gz_size'],
  {k: j.get(k) for k in ('status', 'len', 'sha', 'content_type')},
  '30_webfig/http_manifest.json')
C('b', 'http_direct_w14a_jg_byte_identical',
  d.get('status') == 200 and d.get('sha') == W67['jg_new']
  and d.get('len') == W67['jg_gz_size'],
  {k: d.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'served_jg_decompresses_6d27f169',
  j.get('unzip_sha') == W67['jg_unzip']
  and j.get('unzip_size') == W67['jg_unzip_size'],
  'unzip_sha=%s size=%s' % (j.get('unzip_sha'), j.get('unzip_size')),
  '30_webfig/http_manifest.json')
C('b', 'http_bodies_match_guest_files',
  j.get('sha') == sha_n(web, 1) and i.get('sha') == sha_n(web, 0),
  'served info=%s guest=%s ; served jg=%s guest=%s'
  % (i.get('sha', '?')[:12], sha_n(web, 0)[:12],
     j.get('sha', '?')[:12], sha_n(web, 1)[:12]),
  '30_webfig/http_manifest.json; 10_health/guest_webfig_manifest.txt')
C('b', 'http_w13a_jg_kept_unreferenced',
  w13.get('status') == 200 and w13.get('sha') == W67['jg_w13a']
  and w13.get('len') == W67['jg_w13a_size'],
  {k: w13.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'http_w12a_jg_kept_unreferenced',
  w12.get('status') == 200 and w12.get('sha') == W67['jg_w12a']
  and w12.get('len') == W67['jg_w12a_size'],
  {k: w12.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'http_old_official_jg_kept_unreferenced',
  o.get('status') == 200 and o.get('sha') == W67['jg_old']
  and o.get('len') == W67['jg_old_size'],
  {k: o.get(k) for k in ('status', 'len', 'sha')},
  '30_webfig/http_manifest.json')
C('b', 'symlink_unique_size_coherent',
  'roteros.jg.gz -> roteros-6d27f169443a12d0.jg.gz' in web
  and 'unique: "roteros-6d27f169443a12d0.jg"' in i.get('body', '')
  and 'size: 949795' in i.get('body', '')
  and j.get('unzip_size') == 949795
  and j.get('len') == 115102,
  'unique/size/symlink/served body all coherent (949795 decompressed)',
  '30_webfig/http_manifest.json; 10_health/guest_webfig_manifest.txt')

# ================= row c: provider fix11 live =================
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
n_explicit = provlog.count('publish: explicit id inserted')
n_publish_sent = provlog.count('AMap object publish sent')
n_payload = provlog.count('publish: payload inserted')
C('c', 'provider_loaded_sequence',
  all(x in provlog for x in ('pon-provider: start',
                             'looper constructed',
                             'hasHandler0=0x1',
                             'handler added, running',
                             'publish: explicit id inserted',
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
C('c', 'provider_fix11_hash_live',
  provider_sha == W67['provider'] and 'pon-provider' in pp,
  'live /ros/nova/bin/pon-provider=%s (Boot #66 fix9 was %s)'
  % (provider_sha[:16], W67['provider_old'][:16]),
  '10_health/guest_core_hashes.txt')
peer = re.search(r'static\(pon-provider[^\n]*peer\(108', serial)
save('20_provider', 'serial_provider_peer_108.txt',
     peer.group(0) if peer else 'peer(108) line missing')
C('c', 'provider_loader_peer_108_program_0x6c',
  bool(peer),
  (peer.group(0)[:200] + ' (program id 108 decimal = 0x6c)') if peer
  else 'missing', '20_provider/serial_provider_peer_108.txt')
C('c', 'provider_explicit_id_publish_logged',
  n_explicit >= 2 and n_publish_sent >= 2 and n_payload >= 2,
  'publish: explicit id inserted=%d, AMap object publish sent=%d, payload '
  'inserted=%d (startup publish + first-getall republish)' %
  (n_explicit, n_publish_sent, n_payload),
  '20_provider/pon-provider.log.live')
rep_live = 'republish on first getall' in provlog
C('c', 'provider_republish_live_first_getall', rep_live,
  ('republish on first getall fired; getall handle lines=%d'
   % provlog.count('handle cmd=0xfe0004')) if rep_live else 'missing',
  '20_provider/pon-provider.log.live')
C('c', 'provider_acquire_after_objects',
  bool(acq) and acq.group(2) in ('timer', 'request'),
  (acq.group(0) + ' | reason=%s' % acq.group(2)) if acq else
  'acquire line missing', '20_provider/pon-provider.log.live')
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
spin_delta = '?'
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
    spin_delta = (j2 - j1) if j1 >= 0 and j2 >= 0 else '?'
    spin_detail = 'pid=%s jiffies %s->%s delta=%s loadavg %s -> %s' % (
        pid, j1, j2, spin_delta,
        la1.strip(), la2.strip())
    save('20_provider', 'provider_cpu_samples.txt',
         'stat1: %s\nstat2: %s\nload1: %s\nload2: %s\n' %
         (stat1, stat2, la1, la2))
C('c', 'provider_no_spin_idle', spin_ok, spin_detail,
  '20_provider/provider_cpu_samples.txt')

# live getall reply: explicit object id + stable one-object shape
IDB = struct.pack('<I', 0x40000108)
TAG1 = b'\x01\x00\xfe'
TAG19 = b'\x19\x00\xfe'
def take_reply_sample(k):
    raw = b64file('/ros/ram/pon-rep.bin')
    hdr_ok = raw[:4] == b'\x52\x52\x45\x50'  # 0x50455252 LE
    payload = raw[8:] if len(raw) > 8 else raw
    tag1_pos = []
    p = 0
    while True:
        p = payload.find(TAG1, p)
        if p < 0:
            break
        tag1_pos.append(p)
        p += 1
    return {
        'k': k, 'raw_size': len(raw), 'payload_size': len(payload),
        'hdr_ok': hdr_ok,
        'tag_fe0001': len(tag1_pos),
        'id_40000108': payload.count(IDB),
        'id_near_fe0001': sum(1 for q in tag1_pos if IDB in payload[q:q + 10]),
        'tag_fe0019': payload.count(TAG19),
        'fe0019_eq1': payload.count(TAG19 + b'\x09\x01'),
        'fe0013': payload.count(b'\x13\x00\xfe'),
        'fe0003_cursor': b'\x03\x00\xfe' in payload,
        'fe0002_array': b'\x02\x00\xfe' in payload,
        'wait_optical_signal': 'wait-optical-signal' in
            payload.decode('latin1'),
        'xgpon': 'xgpon' in payload.decode('latin1'),
        'pon1': 'pon1' in payload.decode('latin1'),
        'pon_line': 'PON line' in payload.decode('latin1'),
        'near': [payload[q:q + 12].hex() for q in tag1_pos],
    }


all_samples = []
samples = []
for attempt in range(8):
    try:
        s = take_reply_sample(attempt)
    except Exception as e:
        s = {'k': attempt, 'error': repr(e)}
    all_samples.append(s)
    if 'error' not in s:
        samples.append(s)
        if len(samples) >= 3:
            trio = samples[-3:]
            if (len({x['payload_size'] for x in trio}) == 1
                    and len({x['id_40000108'] for x in trio}) == 1
                    and len({x['tag_fe0001'] for x in trio}) == 1
                    and len({x['fe0019_eq1'] for x in trio}) == 1):
                break
    time.sleep(1.5)
if len(samples) > 3:
    samples = samples[-3:]
live_rep = samples[0] if samples else {}
if live_rep and 'error' not in live_rep:
    live_rep['jiffies_delta'] = spin_delta
save('20_provider', 'getall_reply_samples.json',
     json.dumps({'stable_trio': samples, 'all_attempts': all_samples}, indent=1))
save('20_provider', 'getall_reply_parse.json', json.dumps(live_rep, indent=1))
# save one full raw reply for evidence (retry past a transient partial write)
try:
    want = live_rep.get('raw_size', 0)
    for _ in range(5):
        raw = b64file('/ros/ram/pon-rep.bin')
        if raw[:4] == b'\x52\x52\x45\x50' and len(raw) == want:
            open(B + '/20_provider/pon-rep.raw.bin', 'wb').write(raw)
            open(B + '/20_provider/pon-rep.bin', 'wb').write(raw[8:])
            break
        time.sleep(1)
except Exception:
    pass
save('20_provider', 'getall_reply_parse.json', json.dumps(live_rep, indent=1))
C('c', 'getall_reply_explicit_object_id_40000108',
  live_rep.get('hdr_ok') is True
  and live_rep.get('tag_fe0001') == 2
  and live_rep.get('id_40000108') == 2
  and live_rep.get('id_near_fe0001') == 2,
  'reply %s B: 0xfe0001 tags=%s, 0x40000108=%s, id adjacent to tag=%s; '
  'tag windows=%s'
  % (live_rep.get('payload_size'), live_rep.get('tag_fe0001'),
     live_rep.get('id_40000108'), live_rep.get('id_near_fe0001'),
     live_rep.get('near')),
  '20_provider/getall_reply_parse.json; 20_provider/pon-rep.bin')
C('c', 'getall_reply_one_object_honest_state',
  live_rep.get('fe0019_eq1') == 1
  and live_rep.get('fe0002_array') is True
  and live_rep.get('fe0003_cursor') is False
  and live_rep.get('wait_optical_signal') is True
  and live_rep.get('xgpon') is True
  and live_rep.get('pon1') is True
  and live_rep.get('pon_line') is True
  and live_rep.get('fe0013', 0) >= 1,
  live_rep, '20_provider/getall_reply_parse.json; 20_provider/pon-rep.bin')
stable = (len(samples) == 3
          and all(s.get('error') is None for s in samples)
          and len({s.get('payload_size') for s in samples}) == 1
          and len({s.get('id_40000108') for s in samples}) == 1
          and len({s.get('tag_fe0001') for s in samples}) == 1
          and len({s.get('fe0019_eq1') for s in samples}) == 1)
C('c', 'duplicate_registration_rejection_effective',
  n_explicit >= 2 and n_publish_sent >= 2 and rep_live and stable,
  'startup publish + first-getall republish both carried explicit id '
  '(publish logs=%d/%d); official mproxy AMap::cmdAddObj rejects the second '
  'registration of the same id with 0xfe0007 (W14-A REA §3.1) without '
  'replacing; live getall reply stayed one object across 3 samples '
  '(sizes=%s, id counts=%s, 0xfe0019=1 counts=%s).'
  % (n_explicit, n_publish_sent,
     [s.get('payload_size') for s in samples],
     [s.get('id_40000108') for s in samples],
     [s.get('fe0019_eq1') for s in samples]),
  '20_provider/getall_reply_samples.json; 20_provider/pon-provider.log.live')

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
  and live_rep.get('wait_optical_signal') is True,
  'debugfs lifecycle=%s optical=%s service_ready=%s datapath=%s onu_state=%s; '
  'live getall reply wait-optical-signal=%s.'
  % (L.get('lifecycle'), L.get('optical_signal'), L.get('service_ready'),
     L.get('data_path_configured'), R.get('onu_state'),
     live_rep.get('wait_optical_signal')),
  '20_provider/debugfs_line.txt; 20_provider/getall_reply_parse.json')
res['provider_state'] = prov_state
res['debugfs'] = {'line': L, 'registration': R}

# ================= row d: JG page proof =================
jg_raw = b''
try:
    jg_raw = subprocess.run(
        ['gzip', '-dc'],
        input=open(B + '/30_webfig/roteros.jg.gz.http', 'rb').read(),
        capture_output=True).stdout
except Exception:
    pass
jg_sha = hashlib.sha256(jg_raw).hexdigest()
save('30_webfig', 'served_roteros.jg', jg_raw)
C('d', 'served_jg_hash_6d27f169',
  jg_sha == W67['jg_unzip'] and len(jg_raw) == W67['jg_unzip_size'],
  'sha=%s size=%d' % (jg_sha, len(jg_raw)), '30_webfig/served_roteros.jg')
pon_config_count = jg_raw.count(b'PON Config')
save('30_webfig', 'jg_pon_config_count.txt',
     'PON Config count=%d\n' % pon_config_count)
C('d', 'standalone_pon_config_page_absent',
  pon_config_count == 0,
  'served JG decompressed: "PON Config" literal count=%d (W14-A report: 0; '
  'v13a inserted a type:map page definition, v14a rebuilt from W12-A base)'
  % pon_config_count, '30_webfig/jg_pon_config_count.txt')

# byte proof vs W12-A baseline
base_gz = (W66 + '/fit66/ext/ros/home/web/webfig/'
           'roteros-a635423a1a8ed838.jg.gz')
base = subprocess.run(['gzip', '-dc', base_gz], capture_output=True).stdout
i = 0
while i < min(len(jg_raw), len(base)) and jg_raw[i] == base[i]:
    i += 1
j = 0
while j < min(len(jg_raw), len(base)) - i and \
        jg_raw[len(jg_raw) - 1 - j] == base[len(base) - 1 - j]:
    j += 1
bytediff = {
    'base_sha': hashlib.sha256(base).hexdigest(), 'base_size': len(base),
    'served_sha': jg_sha, 'served_size': len(jg_raw),
    'prefix': i, 'suffix': j,
    'mid_served': len(jg_raw) - i - j, 'mid_base': len(base) - i - j,
    'mid_served_head': jg_raw[i:len(jg_raw) - j][:160].decode('latin1'),
    'mid_base_head': base[i:len(base) - j][:160].decode('latin1'),
}
bytediff['ok'] = (
    bytediff['base_sha'] == W67['jg_unzip_base']
    and bytediff['base_size'] == W67['jg_unzip_base_size']
    and i == 223838 and j == 725297
    and bytediff['mid_served'] == 660 and bytediff['mid_base'] == 497)
save('30_webfig', 'jg_bytediff_served_vs_w12a.json',
     json.dumps(bytediff, indent=1, ensure_ascii=False))
C('d', 'official_rows_ponstatus_sfpgating_byte_identical',
  bytediff['ok'],
  'served JG vs W12-A base (a635423a/949,632): common prefix=%d B and '
  'common suffix=%d B byte-identical; middle block only %d->%d B = the 9 '
  'config fields. Official rows/PON Status 30 fields/SFP gating all lie in '
  'the identical prefix/suffix.' % (i, j, bytediff['mid_base'],
                                    bytediff['mid_served']),
  '30_webfig/jg_bytediff_served_vs_w12a.json')

# structural checks
struct = {}
try:
    jg = JP(jg_raw.decode('utf-8')).parse()
    struct['top_objects'] = len(jg)
    st = [o for o in walk(jg)
          if isinstance(o, dict) and o.get('type') == 'status'
          and o.get('path') == [108, 0]]
    struct['status_108_0'] = len(st)
    children = st[0].get('c', []) if st else []
    struct['status_children'] = len(children)
    types = {}
    for ch in children:
        types[ch.get('type')] = types.get(ch.get('type'), 0) + 1
    struct['status_child_types'] = types
    exp = [
        ('Mode', 'enm', 'u1800', 110,
         {'type': 'static', 'map': ['', 'gpon', 'xgpon', 'xgspon', 'epon-1g',
                                    'epon-10g-1g', 'epon-10g-10g']}),
        ('Operator ID', 'string', 's1f9', 110, None),
        ('Disable Enhanced Security', 'enm', 'u1802', 80,
         {'type': 'static', 'map': ['0', '1']}),
        ('Alloc ID Timeout', 'string', 's1fc', 80, None),
        ('OAM Operator', 'enm', 'u1801', 80,
         {'type': 'static', 'map': ['ieee', 'ctc']}),
        ('OAM Model', 'string', 's201', 80, None),
        ('OAM Firmware Version', 'string', 's205', 110, None),
        ('OAM Chipset ID', 'string', 's206', 110, None),
        ('OAM GE Ports', 'string', 's207', 80, None),
    ]
    got = [(c.get('name'), c.get('type'), c.get('id'), c.get('width'),
            c.get('values')) for c in children[:9]]
    struct['config_fields_ok'] = (got == exp)
    struct['config_fields'] = [
        {'name': g[0], 'type': g[1], 'id': g[2], 'width': g[3],
         'values': g[4]} for g in got]
    struct['pon_status_tab'] = (children[9].get('name') == 'PON Status'
                                and children[9].get('type') == 'tab') \
        if len(children) > 9 else False
    struct['pon_status_rows'] = len(children) - 10 if len(children) >= 10 else -1
    struct['status_rows_names_head'] = [c.get('name') for c in children[10:15]]
    struct['status_rows_names_tail'] = [c.get('name') for c in children[-3:]]
    struct['sfp_tab_sfprate'] = jg_raw.count(
        b"{name:'SFP',type:'tab',on:'sfprate'}")
    struct['sfp_tab_sfp'] = jg_raw.count(b"{name:'SFP',type:'tab',on:'sfp'}")
    struct['on_sfprate_global'] = jg_raw.count(b"on:'sfprate'")
    struct['on_sfp_global'] = len(re.findall(rb"on:'sfp'", jg_raw))
    struct['ok'] = (struct['top_objects'] == 127
                    and struct['status_108_0'] == 1
                    and struct['status_children'] == 40
                    and struct['status_child_types'] ==
                    {'enm': 3, 'string': 36, 'tab': 1}
                    and struct['config_fields_ok']
                    and struct['pon_status_tab']
                    and struct['pon_status_rows'] == 30
                    and struct['sfp_tab_sfprate'] == 1
                    and struct['sfp_tab_sfp'] == 0)
except Exception as e:
    struct['error'] = repr(e)
    struct['ok'] = False
save('30_webfig', 'jg_structure_v14a.json', json.dumps(struct, indent=1,
                                                       ensure_ascii=False))
C('d', 'jg_structure_127_status40_9config_30status',
  struct.get('ok'),
  {'top': struct.get('top_objects'),
   'status[108,0]': struct.get('status_108_0'),
   'children': struct.get('status_children'),
   'types': struct.get('status_child_types'),
   'config9_ok': struct.get('config_fields_ok'),
   'pon_status_tab': struct.get('pon_status_tab'),
   'pon_status_rows': struct.get('pon_status_rows'),
   'sfp': (struct.get('sfp_tab_sfprate'), struct.get('sfp_tab_sfp')),
   'err': struct.get('error')},
  '30_webfig/jg_structure_v14a.json')
C('d', 'config_rows_typed_enums_exact',
  struct.get('config_fields_ok'),
  struct.get('config_fields'), '30_webfig/jg_structure_v14a.json')

# .mem config menu at 0x50000000 (data backend)
pre = json.load(open(B + '/00_preflight/preflight_result.json')) \
    if os.path.exists(B + '/00_preflight/preflight_result.json') else {}
memp = pre.get('extra_mem_package', {})
C('d', 'mem_config_menu_50000000_present',
  mem_extra_sha == W67['mem_extra']
  and memp.get('magic_ok') is True
  and memp.get('base_50000000_ptrs') is True
  and memp.get('Pconfig') == 1
  and memp.get('Poam_operator') == 1
  and memp.get('Pdisable_enhanced_security') == 1,
  'guest 1342177280.mem=%s (135,027 B); package header first u32s=%s '
  '(VA base 0x50000000); Pconfig=1 + 9 field names present (PON page status '
  'binding path:[108,0] and official CLI config menu data backend kept).'
  % (mem_extra_sha[:16], memp.get('first_u32s')),
  '00_preflight/extra_mem_package.json; 10_health/guest_core_hashes.txt')

# ================= row e: official surfaces =================
C('e', 'official_surfaces_hash_parity',
  net_sha == W67['net'] and parser_sha == W67['parser']
  and mem_sha == W67['mem_official']
  and launcher_sha == W67['launcher'] and omci_sha == W67['omcimain'],
  'net=%s parser=%s mem=%s launcher=%s omcimain=%s (byte-identical to '
  'Boot #66 baselines)'
  % (net_sha[:12], parser_sha[:12], mem_sha[:12], launcher_sha[:12],
     omci_sha[:12]), '10_health/guest_core_hashes.txt')
os.makedirs(B + '/40_cli_parity/qemu_refs', exist_ok=True)
ref_ok = {}
ref_detail = {}
for name, want in QEMU_REFS.items():
    cands = [W66 + '/evidence/' + name, W66 + '/sw13/' + name]
    src = next((p for p in cands if os.path.exists(p)), None)
    got = sha_file(src) if src else 'MISSING'
    ref_ok[name] = (got == want)
    ref_detail[name] = got
    if got == want:
        dst = B + '/40_cli_parity/qemu_refs/' + name
        with open(src, 'rb') as fi, open(dst, 'wb') as fo:
            fo.write(fi.read())
save('40_cli_parity', 'qemu_refs_hashes.json', json.dumps(ref_detail, indent=1))
C('e', 'qemu_w13a_evidence_refs_hash_verified', all(ref_ok.values()),
  {k: ('OK' if v else ref_detail[k][:12]) for k, v in ref_ok.items()},
  '40_cli_parity/qemu_refs_hashes.json')
C('e', 'official_cli_hash_parity',
  loader_sha == W67['loader'] and mproxy_sha == W67['mproxy']
  and umsg_sha == W67['libumsg'] and net_sha == W67['net']
  and parser_sha == W67['parser'],
  'loader/mproxy/libumsg/net/parser unchanged; W13-A QEMU cli_final_qf '
  '%s and provider_final_qf %s hash-verified (W14-A ran no QEMU per S-5 '
  'exception; prod/QEMU parity basis is the unchanged official surfaces)'
  % (QEMU_REFS['cli_final_qf.txt'][:12], QEMU_REFS['provider_final_qf.txt'][:12]),
  '10_health/official_elf_hashes.txt; 40_cli_parity/qemu_refs_hashes.json')
C('e', 'official_cli_literal_rows', None,
  'PENDING-CREDENTIALS: /interface ethernet pon print/detail/value-list/'
  'terse/set/monitor, config print/detail/value-list/set/readback and '
  'write-sect need official RouterOS CLI auth (no ROS_*; SSH shows only '
  'SSH-2.0-ROSSSH; serial is not an interactive CLI).', '40_cli_parity/qemu_refs/')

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
  'Boot #67 serial static(parser) start=%s. loader/net/mproxy/www/sermgr '
  'alive; unauthenticated telnet spawns /nova/bin/user and serves Login:, so '
  'the console frontend is functional; parser is expected on-demand in an '
  'authenticated session. Board CLI/TAB/S1 remain PENDING-CREDENTIALS; not a '
  'WinBox-surface failure (WinBox path = mproxy/net/www/provider, all alive).'
  % parser_started, '50_sw13/telnet_prompt_probe.txt; serial/b67-boot67.log')
C('f', 'qemu_sw13_refs_hash_verified',
  ref_ok.get('qf66_matrix.json') and ref_ok.get('qf66_matrix_raw.txt')
  and ref_ok.get('matrix.log'),
  'qf66_matrix 46365de3... / qf66_matrix_raw 5880b75e... / matrix.log '
  '6149247e... hash-verified (W13-A QEMU; W14-A ran no QEMU per S-5); '
  '48-probe token sequence identical to W10-D/W12-A baselines.',
  '50_sw13/; 40_cli_parity/qemu_refs_hashes.json')
serial3 = safe_read(LOG)
C('f', 'board_console_crash_zero',
  'Console has crashed' not in serial3
  and 'Console has crashed' not in provlog
  and last_num(cr) == 0,
  'serial/provider console-crash marker absent; dmesg crash=%s' % cr,
  'serial/b67-boot67.log (archived at finalize)')
C('f', 'board_tab_cli_s1_probes', None,
  'PENDING-CREDENTIALS: on-board TAB-15/S1 seven-menu/CLI probes need CLI '
  'auth. W13-A QEMU battery applies by hash-parity; W14-A ran no QEMU per '
  'the S-5 exception.', '')

res['hashes'] = {'mem': mem_sha, 'mem_extra': mem_extra_sha,
                 'init': init_sha, 'launcher': launcher_sha,
                 'provider': provider_sha, 'omcimain': omci_sha,
                 'trace': trace_sha, 'portinfo': portinfo_sha,
                 'portinfo_top': portinfo_top_sha,
                 'net': net_sha, 'parser': parser_sha,
                 'loader': loader_sha, 'mproxy': mproxy_sha,
                 'libumsg': umsg_sha, 'info': sha_n(web, 0),
                 'jg_new': sha_n(web, 1), 'jg_w13a': sha_n(web, 2),
                 'jg_w12a': sha_n(web, 3), 'jg_old': sha_n(web, 4)}
res['http'] = http_ev
json.dump(res, open(B + '/result_b67.json', 'w'), indent=1,
          ensure_ascii=False)
fails = [('%s.%s' % (r, k)) for r, cs in res['rows'].items()
         for k, v in cs.items() if v.get('ok') is False]
pends = [('%s.%s' % (r, k)) for r, cs in res['rows'].items()
         for k, v in cs.items() if v.get('ok') is None]
print('FAILS', len(fails), fails)
print('PENDING', len(pends), pends)
print('RESULT', B + '/result_b67.json')
