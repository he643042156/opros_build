#!/usr/bin/env python3
"""Boot #67 serial log analysis: banner/TFTP (122025035), PON stack markers,
storm counts, crash patterns, 5-minute post-boot growth, W14-A asset mentions
(roteros-6d27f169443a12d0, fix11 explicit-id republish), loader start-wave
observation, and boot-driver marker events."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board67_pagefix_20261208'
LOG = '/home/free/real/wp11/b67.log'
MARK = LOG + '.marker'
OUT = B + '/logs'
os.makedirs(OUT, exist_ok=True)

raw = open(LOG, 'rb').read()
text = raw.decode('utf-8', 'replace')
lines = text.split('\n')
size = len(raw)
sha = hashlib.sha256(raw).hexdigest()


def count(s):
    return text.count(s)


def re_count(p):
    return len(re.findall(p, text))


def off(s):
    return text.find(s)


destuffed = re.sub(r'\[\s*\d+\.\d+\]\s*', '', text)

m_ts = re.search(r'\[\s*(\d+\.\d+)\][^\n]*PON resources bound to eth5', text)
m_md32 = re.search(r'\[\s*(\d+\.\d+)\][^\n]*MD32 initialized[^\n]*los=0x01',
                   text)
m_prov = re.search(r'\[\s*(\d+\.\d+)\][^\n]*PON data path uses the en7581_fp '
                   r'provider', text)
m_launch = re.search(r'\[\s*(\d+\.\d+)\][^\n]*pon-launch: kernel PON objects '
                     r'present after (\d+)s', text)

res = {
    'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'log': LOG, 'size': size, 'sha256': sha, 'line_count': len(lines),
    'banner_149': ('Linux version 6.18.60' in text and '#149' in text),
    'banner_line': (re.search(r'Linux version 6\.18\.60[^\r\n]*', text).group(0)
                    if 'Linux version 6.18.60' in text else ''),
    'tftp_bytes_line': (re.search(r'Bytes transferred = (\d+)', text).group(1)
                        if 'Bytes transferred = ' in text else ''),
    'd1': {
        'marker': 'compat: D1 debugfs mounted ro at /ros/sys/kernel/debug',
        'offset': off('compat: D1 debugfs mounted ro at /ros/sys/kernel/debug'),
        'count': count('compat: D1 debugfs mounted ro at /ros/sys/kernel/debug'),
        'loader_exec_offset': off('compat: exec /nova/bin/loader'),
    },
    'stack_markers': {
        'ld_preload_trace': count('compat: LD_PRELOAD=/trace.so'),
        'bundle_overlay_count': (re.search(r'compat: bundle overlay:\s*(\d+)',
                                           destuffed).group(1)
                                 if re.search(r'compat: bundle overlay:\s*(\d+)',
                                              destuffed) else ''),
        'pckg_bundle_links': (re.search(r'compat: /pckg bundle links:\s*(\d+)',
                                        destuffed).group(1)
                              if re.search(r'compat: /pckg bundle links:\s*(\d+)',
                                           destuffed) else ''),
        'portinfo_loading_eth5': count(
            "portinfo: loading (flags=0x1 extra=0x0 ifname='eth5' pon_scan=0)"),
        'portinfo_hook_magic': count(
            'portinfo: hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554'),
        'portinfo_get_drvinfo_eth5': re_count(
            r'portinfo: get_drvinfo #\d+ dev=eth5 cmd=3'),
        'portinfo_sfp_rate_masked': count('(sfp-rate masked)'),
        'md32_initialized': count('MD32 initialized'),
        'md32_los_0x01': count('los=0x01'),
        'provider_data_path': count('PON data path uses the en7581_fp provider'),
        'resources_bound': count('PON resources bound to eth5'),
        'led_triggers': count('PON LED triggers registered'),
        'omci_registered': count('OMCI raw-PDU interface omci0 registered'),
        'oam_registered': count('OAM raw-PDU interface oam0 registered'),
        'launcher_objects_present': count(
            'pon-launch: kernel PON objects present after'),
        'pb10_var_run_ready': count('P-B-10: /var/run ready'),
        'pond_started': count('airoha-pond started'),
        'selftest_done': count('pon-launch: done'),
        'default_pon_serial_warn': count('default PON serial'),
        'console_has_crashed': count('Console has crashed'),
        'parse_errors': count('parse error'),
        'extra_pkg_mentions': count('1342177280'),
        'extras_word_mentions': re_count(r'extras|ponwrt'),
        'jg_new_unique_mentions': count('roteros-6d27f169443a12d0'),
        'jg_w13a_unique_mentions': count('roteros-a9120fe72c49ccc5'),
        'jg_w12a_unique_mentions': count('roteros-a635423a1a8ed838'),
        'republish_line': count('republish on first getall'),
        'static_parser_started': count('static(parser)local(DEAD)'),
        'static_user_started': count('static(user)local(DEAD)'),
        'static_loader_started': count('static(loader)'),
        'pon_provider_peer_108': re_count(
            r'static\(pon-provider\)[^\n]*peer\(108,'),
        'webfig_old_jg_mentions': count('roteros-570de9d592'),
    },
    'timestamps': {
        'xpon_bound_s': float(m_ts.group(1)) if m_ts else None,
        'md32_s': float(m_md32.group(1)) if m_md32 else None,
        'provider_data_path_s': float(m_prov.group(1)) if m_prov else None,
        'launcher_objects_s': float(m_launch.group(1)) if m_launch else None,
        'launcher_delay_s': int(m_launch.group(2)) if m_launch else None,
        'bound_line': m_ts.group(0) if m_ts else None,
        'launcher_line': m_launch.group(0) if m_launch else None,
    },
    'crash_patterns': {
        'oops': re_count(r'Oops'),
        'warning': re_count(r'WARNING:'),
        'bug': re_count(r'BUG:'),
        'panic': re_count(r'kernel panic'),
        'call_trace': re_count(r'Call trace'),
        'segfault': re_count(r'segfault'),
    },
    'ubi': {
        'attaching_mtd3': count('ubi0: attaching mtd3'),
        'bitflip': count('fixable bit-flip detected at PEB'),
        'bad_image_seq': count('bad image sequence number'),
        'attach_failed': count('failed to attach mtd3'),
    },
}

# 5-minute post-boot serial growth (first timestamp > 300 s after banner)
idx = text.find('Linux version 6.18.60')
five_min = None
if idx >= 0:
    start = text.rfind('\n', 0, idx) + 1
    for mm in re.finditer(r'\[\s*(\d+)\.(\d+)\]', text[start:]):
        ts = int(mm.group(1)) + int(mm.group(2)) / 1_000_000.0
        if ts > 300.0:
            five_min = mm.start()
            break
res['five_min_window'] = five_min

# boot-driver marker events
events = []
if os.path.exists(MARK):
    try:
        mtxt = open(MARK, encoding='utf-8', errors='replace').read()
        mj = re.search(r'\[([\s\S]*?)\]\nlog_size=', mtxt)
        if mj:
            try:
                events = json.loads('[' + mj.group(1) + ']')
            except Exception:
                events = []
        res['marker_log_size'] = (re.search(r'log_size=(\d+)', mtxt).group(1)
                                  if 'log_size=' in mtxt else '')
    except Exception as e:
        res['marker_error'] = repr(e)
res['marker_events_n'] = len(events)
evmap = {}
for e in events:
    if len(e) >= 2:
        evmap.setdefault(str(e[1]), e[0])
res['marker_events'] = evmap
relay_hex = ''
relay_len = -1
relay_wrote = None
for k, v in evmap.items():
    mm = re.search(r'relay_C001 wrote=(\S+) reply_len=(\d+) hex=([0-9a-f]*)', k)
    if mm:
        relay_wrote = mm.group(1)
        relay_len = int(mm.group(2))
        relay_hex = mm.group(3)
res['relay'] = {'wrote': relay_wrote, 'len': relay_len, 'hex': relay_hex,
                'c1_prefix': relay_hex.startswith('c1'),
                'proper_13B': relay_len == 13 and len(relay_hex) == 26,
                'note': 'driver pre-power C0 01 result recorded as-is; the '
                        'read-only preflight C0 01 identity (two reads) plus '
                        'console channel, SSH banner and dbgsh pre-state '
                        'confirm the board'}
moff = re.search(r'power_off_hold=(\d+)s console_bytes_during_off=(\d+)',
                 ' '.join(evmap.keys()))
res['power_off'] = ({'hold_s': int(moff.group(1)),
                     'console_bytes_during_off': int(moff.group(2))}
                    if moff else {})
res['tftp_driver_bytes'] = ''
for k in evmap:
    mm = re.search(r'tftp_bytes=(\d+)', k)
    if mm:
        res['tftp_driver_bytes'] = mm.group(1)
res['prompt_ok'] = 'prompt=1' in evmap
res['phy_readback'] = {k: ('ok=1' in k, v) for k, v in evmap.items()
                       if k.startswith('phy10_readback')}

pat = re.compile(r'pon|omci|oam0|omci0|en7572|md32|bob|los|eth5|'
                 r'P-B-10|pond|D1|debugfs|1342177280|parser|portinfo|pckg|'
                 r'bundle|omcimain|roteros|webfig|extras|6d27f169|a9120fe7|'
                 r'a635423a|peer\(108|republish', re.I)
ev = [ln for ln in lines if pat.search(ln)]
with open(os.path.join(OUT, 'pon_events_b67.txt'), 'w', encoding='utf-8',
          errors='replace') as f:
    f.write('\n'.join(ev) + '\n')

json.dump(res, open(os.path.join(OUT, 'serial_analysis_b67.json'), 'w'),
          indent=1)
print(json.dumps(res, indent=1))
print('PON_EVENTS_LINES', len(ev))
