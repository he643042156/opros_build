#!/usr/bin/env python3
"""Boot #62 serial log analysis: banner/TFTP, W10-C markers, package/portinfo
mechanism, ordering-adjacent launcher line, storm counts, crash patterns,
5-minute post-boot growth."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board62_pon_20261207'
LOG = '/home/free/real/wp11/b62.log'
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


# de-interleave kernel printk timestamps for console lines that got mixed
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
        'creating_loader_offset': off('creating loader'),
    },
    'w10c_markers': {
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

pat = re.compile(r'pon|omci|oam0|omci0|en7572|md32|bob|los|eth5|'
                 r'P-B-10|pond|D1|debugfs|1342177280|parser|portinfo|pckg|'
                 r'bundle|omcimain', re.I)
ev = [ln for ln in lines if pat.search(ln)]
with open(os.path.join(OUT, 'pon_events_b62.txt'), 'w', encoding='utf-8',
          errors='replace') as f:
    f.write('\n'.join(ev) + '\n')

json.dump(res, open(os.path.join(OUT, 'serial_analysis_b62.json'), 'w'),
          indent=1)
print(json.dumps(res, indent=1))
print('PON_EVENTS_LINES', len(ev))
