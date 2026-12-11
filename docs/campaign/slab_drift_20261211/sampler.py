#!/usr/bin/env python3
"""Idle SUnreclaim drift time-series sampler for XG-040G-MD Boot #82.

Read-only observation only (PON R5). Each probe takes the campaign flock
(LOCK_EX, non-blocking with polite retry), runs one dbgsh command on the
board, releases the lock immediately, parses the markers and appends a row
to samples.tsv plus the raw output to raw_samples.log.  Sleeps between
probes happen WITHOUT holding the lock (single-flight R-06).
"""
import datetime
import fcntl
import os
import re
import sys
import time

DIR = '/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/slab_drift_20261211'
LOCK = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock'
DBGSH_DIR = '/home/free/xg-040g-md/bin'
BOARD = '192.168.50.136'
PORT = 2222
CMD_FILE = os.path.join(DIR, 'board_cmd.txt')
RAW = os.path.join(DIR, 'raw_samples.log')
TSV = os.path.join(DIR, 'samples.tsv')
DONE = os.path.join(DIR, 'DONE')
N = int(os.environ.get('SLAB_N', '15'))
INTERVAL = int(os.environ.get('SLAB_INTERVAL', '300'))
DBGSH_TIMEOUT = float(os.environ.get('SLAB_DBGSH_TIMEOUT', '30'))
LOCK_WAIT_MAX = 240.0

TSV_HEADER = ['timestamp', 'uptime_s', 'SUnreclaim_kB', 'MemAvailable_kB',
              'Slab_kB', 'conntrack_lines', 'rx_bytes_total', 'tx_bytes_total',
              'modules', 'dmesg_crash']
MARKERS = ['M_UPT', 'M_CT', 'M_CTE', 'M_MODS', 'M_CRASH', 'M_CRASH2',
           'M_DEV', 'M_SOCK', 'M_PROCS', 'M_LOAD', 'M_PERDEV', 'M_END']

sys.path.insert(0, DBGSH_DIR)
import xg_dbgsh


def now_str():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def probe_once(cmd):
    """One flock-guarded dbgsh probe. Returns (out, lock_wait_s, dur_s)."""
    t0 = time.time()
    lockf = open(LOCK, 'a+')
    waited = 0.0
    while True:
        try:
            fcntl.flock(lockf.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError:
            waited = time.time() - t0
            if waited > LOCK_WAIT_MAX:
                lockf.close()
                raise RuntimeError('LOCK_TIMEOUT after %.0fs' % waited)
            time.sleep(10)
    try:
        tl = time.time()
        out = xg_dbgsh.run(cmd, BOARD, PORT, DBGSH_TIMEOUT)
    finally:
        fcntl.flock(lockf.fileno(), fcntl.LOCK_UN)
        lockf.close()
    return out, waited, time.time() - tl


def find_block(lines, tag):
    try:
        i = lines.index(tag)
    except ValueError:
        return None
    vals = []
    for ln in lines[i + 1:]:
        s = ln.strip()
        if s in MARKERS:
            break
        if s:
            vals.append(s)
    return vals


def parse(out):
    lines = [ln.rstrip() for ln in out.split('\n')]
    stripped = [ln.strip() for ln in lines]
    mem = {}
    for ln in stripped:
        m = re.match(r'^([A-Za-z_]+):\s+(\d+)\s+kB$', ln)
        if m:
            mem[m.group(1)] = int(m.group(2))
    d = {'mem': mem, 'end_ok': 'M_END' in stripped}
    ub = find_block(stripped, 'M_UPT')
    d['uptime_s'] = None
    if ub and ub[0].split():
        try:
            d['uptime_s'] = float(ub[0].split()[0])
        except ValueError:
            pass
    for key, tag in (('ct', 'M_CT'), ('cte', 'M_CTE')):
        b = find_block(stripped, tag)
        d[key] = b[0] if b else 'NA'
    for key, tag in (('mods', 'M_MODS'), ('crash', 'M_CRASH'), ('crash2', 'M_CRASH2')):
        b = find_block(stripped, tag)
        try:
            d[key] = int(b[0])
        except (TypeError, ValueError, IndexError):
            d[key] = None
    d['rx'] = d['tx'] = None
    b = find_block(stripped, 'M_DEV')
    if b:
        m = re.search(r'RX\s+(\d+)\s+TX\s+(\d+)', b[0])
        if m:
            d['rx'], d['tx'] = int(m.group(1)), int(m.group(2))
    d['sock'] = ' | '.join(find_block(stripped, 'M_SOCK') or [])
    b = find_block(stripped, 'M_PROCS')
    d['procs'] = b[0] if b else None
    b = find_block(stripped, 'M_LOAD')
    d['load'] = b[0] if b else None
    d['perdev'] = find_block(stripped, 'M_PERDEV') or []
    return d


def fmt(v):
    return 'NA' if v is None else str(v)


def main():
    with open(CMD_FILE) as f:
        cmd = f.read().strip()
    t0 = time.time()
    raw = open(RAW, 'a')
    tsv = open(TSV, 'a')
    if os.path.getsize(TSV) == 0:
        tsv.write('\t'.join(TSV_HEADER) + '\n')
        tsv.flush()
    raw.write('===== RUN START %s epoch=%.0f N=%d interval=%ds =====\n'
              % (now_str(), t0, N, INTERVAL))
    raw.flush()
    for i in range(N):
        target = t0 + i * INTERVAL
        while time.time() < target:
            time.sleep(min(5.0, target - time.time()))
        ts = now_str()
        retries = 0
        while True:
            try:
                out, waited, dur = probe_once(cmd)
            except Exception as e:  # lock timeout or socket error
                out, waited, dur = 'DBGSH_EXCEPTION: %r' % (e,), 0.0, 0.0
            d = parse(out)
            if d['end_ok'] or retries >= 1 or not out.startswith('DBGSH_EXCEPTION'):
                break
            retries += 1
            raw.write('--- sample %d RETRY @ %s (prev out: %s) ---\n'
                      % (i, now_str(), out[:200].replace('\n', ' | ')))
            raw.flush()
            time.sleep(60)
            ts = now_str()
        raw.write('--- sample %d ts=%s epoch=%.0f lock_wait=%.1fs dur=%.1fs retries=%d end_ok=%s ---\n'
                  % (i, ts, time.time(), waited, dur, retries, d['end_ok']))
        raw.write(out + '\n')
        raw.flush()
        m = d['mem']
        row = [ts,
               ('%.2f' % d['uptime_s']) if d['uptime_s'] is not None else 'NA',
               fmt(m.get('SUnreclaim')), fmt(m.get('MemAvailable')),
               fmt(m.get('Slab')), fmt(d['ct']), fmt(d['rx']), fmt(d['tx']),
               fmt(d['mods']), fmt(d['crash'])]
        tsv.write('\t'.join(row) + '\n')
        tsv.flush()
        os.fsync(tsv.fileno())
        os.fsync(raw.fileno())
        print('%d %s %s' % (i, ts, '\t'.join(row[1:])), flush=True)
    with open(DONE, 'w') as f:
        f.write('DONE %s samples=%d interval=%d\n' % (now_str(), N, INTERVAL))
    raw.write('===== RUN DONE %s =====\n' % now_str())
    raw.close()
    tsv.close()


if __name__ == '__main__':
    main()
