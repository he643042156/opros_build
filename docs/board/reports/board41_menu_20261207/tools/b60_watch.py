#!/usr/bin/env python3
"""Boot #60 serial watcher / storm guard.

Modes:
  banner : wait for kernel #149 banner (max 300 s), verify TFTP byte count,
           record t0 size.
  guard  : 300 s post-banner window; abort on provider-line duplication or
           serial growth > 1 MiB (deferred-probe storm).
Exit codes: 0 ok, 2 banner missing, 3 tftp byte mismatch, 10 storm abort.
"""
import json
import os
import re
import sys
import time

LOG = '/home/free/real/wp11/b60-boot60.log'
OUT = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
       'realdevice_merge/staging/wp12/board60_menu_20261207/logs/'
       'watch_b60.json')
PROVIDER = 'PON data path uses the en7581_fp provider'
BOUND = 'PON resources bound to eth5'
LED = 'PON LED triggers registered'
OMCI = 'OMCI raw-PDU interface omci0 registered'
OAM = 'OAM raw-PDU interface oam0 registered'
STORM_BYTES = 1048576
TFTP_BYTES = '121598987'


def fsize():
    try:
        return os.path.getsize(LOG)
    except OSError:
        return 0


def text():
    try:
        with open(LOG, 'rb') as f:
            return f.read().decode('utf-8', 'replace')
    except OSError:
        return ''


def count(t, s):
    return t.count(s)


def crashes(t):
    return len(re.findall(r'Oops|WARNING:|BUG:|kernel panic|Call trace', t))


def load_state():
    try:
        with open(OUT) as f:
            return json.load(f)
    except Exception:
        return {}


def dump(state):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(state, f, indent=1)


def mode_banner():
    state = load_state()
    state.update({'mode': 'banner', 'start_utc': time.strftime(
        '%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
    t0 = time.time()
    while time.time() - t0 < 300:
        t = text()
        state['size_seen'] = len(t.encode())
        if 'Linux version 6.18.60' in t and '#149' in t:
            m = re.search(r'Linux version 6\.18\.60[^\r\n]*', t)
            state['banner'] = m.group(0)[:200] if m else 'found'
            state['t_banner_epoch'] = time.time()
            state['size_at_banner'] = len(t.encode())
            m2 = re.search(r'Bytes transferred = (\d+)', t)
            state['tftp_bytes_line'] = m2.group(1) if m2 else ''
            if state['tftp_bytes_line'] != TFTP_BYTES:
                state['status'] = 'TFTP_BYTES_MISMATCH'
                dump(state)
                print('TFTP_BYTES_MISMATCH got=%r want=%s' %
                      (state['tftp_bytes_line'], TFTP_BYTES))
                return 3
            state['status'] = 'BANNER_OK'
            dump(state)
            print('BANNER_OK size=%d tftp=%s' % (
                state['size_at_banner'], state['tftp_bytes_line']))
            return 0
        time.sleep(2)
    state['status'] = 'BANNER_MISSING'
    dump(state)
    print('BANNER_MISSING size=%d' % fsize())
    return 2


def mode_guard():
    state = load_state()
    t = text()
    size0 = state.get('size_at_banner', len(t.encode()))
    t0 = time.time()
    samples = []
    storm = False
    while time.time() - t0 < 300:
        t = text()
        sz = len(t.encode())
        pc = count(t, PROVIDER)
        bc = count(t, BOUND)
        lc = count(t, LED)
        oc = count(t, OMCI)
        am = count(t, OAM)
        cr = crashes(t)
        rec = {'t': round(time.time() - t0, 1), 'size': sz,
               'provider': pc, 'bound': bc, 'led': lc,
               'omci': oc, 'oam': am, 'crash': cr}
        samples.append(rec)
        if pc > 2 or (sz - size0) > STORM_BYTES:
            storm = True
            state.update({'status': 'STORM_ABORT', 'storm_sample': rec,
                          'provider_count': pc, 'growth': sz - size0,
                          'samples': samples})
            dump(state)
            print('STORM_ABORT provider=%d growth=%d size=%d' %
                  (pc, sz - size0, sz))
            return 10
        time.sleep(5)
    t = text()
    sz = len(t.encode())
    pc = count(t, PROVIDER)
    bc = count(t, BOUND)
    state.update({'mode': 'guard', 'end_utc': time.strftime(
        '%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'size_at_300s': sz, 'growth_300s': sz - size0,
        'provider_count': pc,
        'bound_count': bc,
        'led_count': count(t, LED),
        'omci_count': count(t, OMCI),
        'oam_count': count(t, OAM),
        'crash_count': crashes(t),
        'samples': samples})
    if storm:
        state['status'] = 'STORM_ABORT'
        dump(state)
        return 10
    if pc == 1 and bc == 1:
        state['status'] = 'PON_BOUND_OK'
        dump(state)
        print('PON_BOUND_OK size=%d growth=%d provider=%d bound=%d led=%d '
              'omci=%d oam=%d crash=%d' % (
                  sz, sz - size0, pc, bc, state['led_count'],
                  state['omci_count'], state['oam_count'],
                  state['crash_count']))
        return 0
    state['status'] = 'PON_BIND_MISSING'
    dump(state)
    print('PON_BIND_MISSING size=%d provider=%d bound=%d' % (sz, pc, bc))
    return 20


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'banner'
    if mode == 'banner':
        sys.exit(mode_banner())
    sys.exit(mode_guard())
