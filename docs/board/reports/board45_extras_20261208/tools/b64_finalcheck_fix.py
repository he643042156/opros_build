#!/usr/bin/env python3
"""Boot #64 final-check correction (transparent, non-destructive).

The first b64_finalize.py run used a webfig command without `ls -l`, so its
symlink-text assertion could not match and final_webfig_official was recorded
False (a check-command defect, not a device change). This script re-checks the
webfig assets with the corrected command, preserves the original check result
under an explicit name, and writes the corrected check + note into
final_state.json. It does not touch the serial archive or lock evidence.
"""
import json
import re
import socket
import time

B = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12/board64_extras_20261208')
BOARD = '192.168.50.136'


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


web = dbg('busybox ls -l /ros/home/web/webfig/ | busybox grep roteros; '
          'busybox sha256sum /ros/home/web/webfig/roteros.info '
          '/ros/home/web/webfig/roteros-570de9d592d71b24.jg.gz 2>&1; '
          'busybox readlink /ros/home/web/webfig/roteros.jg.gz')
open(B + '/60_final/final_webfig_recheck.txt', 'w', encoding='utf-8').write(
    web + '\n')
ok = ('75dd8dae' in web and '95d80d1f' in web
      and ('roteros.jg.gz -> roteros-570de9d592d71b24.jg.gz' in web
           or web.strip().split('\n')[-1].strip() ==
           'roteros-570de9d592d71b24.jg.gz')
      and 'roteros-49b6827495d96165' not in web)

p = B + '/60_final/final_state.json'
d = json.load(open(p, encoding='utf-8'))
orig = d.get('checks', {}).pop('final_webfig_official', {})
d.setdefault('checks', {})['final_webfig_official_original_command_result'] = orig
d['checks']['final_webfig_official'] = {
    'ok': bool(ok),
    'detail': web.replace('\n', ' | ')[:4000],
    'evidence': '60_final/final_webfig_recheck.txt',
}
d['final_check_correction'] = {
    'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'reason': 'first finalize webfig command omitted `ls -l`, so the '
              '"roteros.jg.gz -> ..." symlink text assertion could not match; '
              'corrected re-check adds ls -l + sha256sum + readlink.',
    'original_ok': orig.get('ok'),
    'corrected_ok': bool(ok),
    'device_changed': False,
}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('CORRECTED_OK', ok)
print(web)
