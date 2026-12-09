#!/usr/bin/env python3
"""Boot #61 serial log analysis: banner, TFTP bytes, D1 ordering, storm
counts, PON events, crash patterns, 5-minute growth."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board61_menu_20261207'
LOG = '/home/free/real/wp11/b61-boot61.log'
OUT = B + '/logs'
os.makedirs(OUT, exist_ok=True)

raw = open(LOG, 'rb').read()
text = raw.decode('utf-8', 'replace')
lines = text.split('\n')
size = len(raw)
sha = hashlib.sha256(raw).hexdigest()

D1 = 'compat: D1 debugfs mounted ro at /ros/sys/kernel/debug'
LOADER_EXEC = 'compat: exec /nova/bin/loader'
CREATING = 'creating loader'


def count(s):
    return text.count(s)


def re_count(p):
    return len(re.findall(p, text))


def off(s):
    return text.find(s)


res = {
    'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'log': LOG, 'size': size, 'sha256': sha, 'line_count': len(lines),
    'banner_149': ('Linux version 6.18.60' in text and '#149' in text),
    'banner_line': (re.search(r'Linux version 6\.18\.60[^\r\n]*', text).group(0)
                    if 'Linux version 6.18.60' in text else ''),
    'tftp_bytes_line': (re.search(r'Bytes transferred = (\d+)', text).group(1)
                        if 'Bytes transferred = ' in text else ''),
    'd1': {
        'marker': D1,
        'offset': off(D1),
        'count': count(D1),
        'loader_exec_offset': off(LOADER_EXEC),
        'creating_loader_offset': off(CREATING),
        'before_loader_exec': (off(D1) >= 0 and off(LOADER_EXEC) >= 0
                               and off(D1) < off(LOADER_EXEC)),
        'before_creating_loader': (off(D1) >= 0 and off(CREATING) >= 0
                                   and off(D1) < off(CREATING)),
    },
    'counts': {
        'provider': count('PON data path uses the en7581_fp provider'),
        'resources_bound': count('PON resources bound to eth5'),
        'led_triggers': count('PON LED triggers registered'),
        'omci_registered': count('OMCI raw-PDU interface omci0 registered'),
        'oam_registered': count('OAM raw-PDU interface oam0 registered'),
        'calibration_unavailable': count(
            'PON calibration NVMEM is unavailable'),
        'bob_erased_fallback': count('BOB using erased fallback'),
        'md32_started': count('MD32 started'),
        'md32_initialized': count('MD32 initialized'),
        'default_pon_serial_warn': count('default PON serial'),
        'launcher_timeout': count('timeout after'),
        'pond_started': count('airoha-pond started'),
        'selftest_done': count('pon-launch: done'),
        'pb10_var_run_ready': count('P-B-10: /var/run ready'),
        'compat_pon_insmod_now': count('compat: pon insmod now'),
        'compat_pon_insmod_deferred': count('compat: pon insmod deferred'),
        'pon_provider_ldpreload': count('/trace.so'),
        'console_has_crashed': count('Console has crashed'),
    },
    'crash_patterns': {
        'oops': re_count(r'Oops'),
        'warning': re_count(r'WARNING:'),
        'bug': re_count(r'BUG:'),
        'panic': re_count(r'kernel panic'),
        'call_trace': re_count(r'Call trace'),
    },
    'ubi': {
        'attaching_mtd3': count('ubi0: attaching mtd3'),
        'bitflip': count('fixable bit-flip detected at PEB'),
        'bad_image_seq': count('bad image sequence number'),
        'attach_failed': count('failed to attach mtd3'),
    },
}

# 5-minute post-boot serial growth (kernel-timestamp anchored)
idx = text.find('Linux version 6.18.60')
five_min = None
if idx >= 0:
    start = text.rfind('\n', 0, idx) + 1
    t0 = start
    pos = start
    end5 = size
    ts_re = re.compile(r'^\[\s*(\d+)\.(\d+)\]')
    while pos < size:
        nl = text.find('\n', pos)
        if nl < 0:
            nl = size
        m = ts_re.match(text[pos:pos + 40])
        if m:
            ts = int(m.group(1)) + int(m.group(2)) / 1_000_000.0
            if ts > 300.0:
                end5 = pos
                break
        pos = nl + 1
    five_min = end5 - t0
    res['five_min_window'] = {
        'start_offset': t0, 'end_offset': end5, 'bytes': five_min}

pat = re.compile(r'pon|omci|oam0|omci0|en7572|md32|bob|los|eth5|'
                 r'P-B-10|pond|D1|debugfs|1342177280|parser', re.I)
ev = [ln for ln in lines if pat.search(ln)]
with open(os.path.join(OUT, 'pon_events_b61.txt'), 'w', encoding='utf-8',
          errors='replace') as f:
    f.write('\n'.join(ev) + '\n')

json.dump(res, open(os.path.join(OUT, 'serial_analysis_b61.json'), 'w'),
          indent=1)
print(json.dumps(res, indent=1))
print('PON_EVENTS_LINES', len(ev))
