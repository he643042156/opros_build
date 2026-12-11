#!/usr/bin/env python3
"""Idle sampler for the SLUB_DEBUG diagnostic QEMU instance (dbgsh 37292).

Captures /proc/meminfo, /proc/net/dev (per-interface), and a full
/proc/slabinfo snapshot each interval.
"""
import datetime
import os
import re
import socket
import time

DIR = '/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/slab_rootcause_20261211'
HOST = '127.0.0.1'
PORT = int(os.environ.get('DIAG_DBGSH_PORT', '37292'))
RAW = os.path.join(DIR, 'raw_diag.log')
TSV = os.path.join(DIR, 'samples_diag.tsv')
SLABDIR = os.path.join(DIR, 'slabinfo')
DONE = os.path.join(DIR, 'DONE_DIAG')
N = int(os.environ.get('SLAB_N', '90'))
INTERVAL = int(os.environ.get('SLAB_INTERVAL', '120'))
TIMEOUT = float(os.environ.get('SLAB_DBGSH_TIMEOUT', '40'))

CMD = ('grep -E "^(MemTotal|MemFree|MemAvailable|Buffers|Cached|Slab|SReclaimable|SUnreclaim|KernelStack|PageTables|VmallocUsed|Percpu|Shmem|Dirty|Writeback):" /proc/meminfo; '
       'echo M_UPT; cat /proc/uptime; '
       'echo M_MODS; wc -l < /proc/modules; '
       'echo M_DEVPKT; cat /proc/net/dev; '
       'echo M_SLAB; cat /proc/slabinfo; '
       'echo M_END')

TSV_HEADER = ['timestamp', 'uptime_s', 'SUnreclaim_kB', 'MemAvailable_kB', 'Slab_kB', 'modules', 'rx_bytes', 'rx_pkts', 'tx_bytes', 'tx_pkts']
MARKERS = ['M_UPT', 'M_MODS', 'M_DEVPKT', 'M_SLAB', 'M_END']


def now_str():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def sh(cmd, timeout=TIMEOUT):
    s = socket.create_connection((HOST, PORT), timeout=6)
    s.settimeout(0.5)
    try:
        s.recv(65536)
    except OSError:
        pass
    s.sendall(('echo D_BEGIN\n' + cmd + '\necho D_END; echo RC=$?\n').encode())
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
    return out.decode('utf-8', 'replace').replace('\r', '')


def parse(out):
    lines = [re.sub(r'^\s*~ #\s?', '', l).strip() for l in out.split('\n')]
    row = {'timestamp': now_str()}
    mem = {}
    for ln in lines:
        m = re.match(r'^(\w+):\s+(\d+) kB$', ln)
        if m:
            mem[m.group(1)] = int(m.group(2))
    row['SUnreclaim_kB'] = mem.get('SUnreclaim', '')
    row['MemAvailable_kB'] = mem.get('MemAvailable', '')
    row['Slab_kB'] = mem.get('Slab', '')
    upt = None
    if 'M_UPT' in lines:
        i = lines.index('M_UPT')
        if i + 1 < len(lines):
            upt = lines[i + 1].split()[0]
    row['uptime_s'] = upt or ''
    mods = None
    if 'M_MODS' in lines:
        i = lines.index('M_MODS')
        if i + 1 < len(lines):
            mods = lines[i + 1]
    row['modules'] = mods or ''
    rx = rxp = tx = txp = 0
    if 'M_DEVPKT' in lines:
        i = lines.index('M_DEVPKT')
        for ln in lines[i + 1:]:
            if ln in MARKERS:
                break
            m = re.match(r'^([A-Za-z0-9_.-]+):\s*(\d+)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+(\d+)\s+(\d+)', ln)
            if m:
                rx += int(m.group(2)); rxp += int(m.group(3))
                tx += int(m.group(4)); txp += int(m.group(5))
    row.update(rx_bytes=rx, rx_pkts=rxp, tx_bytes=tx, tx_pkts=txp)
    slab = []
    if 'M_SLAB' in lines:
        i = lines.index('M_SLAB')
        for ln in lines[i + 1:]:
            if ln in MARKERS:
                break
            slab.append(ln)
    return row, slab


def main():
    os.makedirs(SLABDIR, exist_ok=True)
    first = not os.path.exists(TSV)
    with open(TSV, 'a') as f:
        if first:
            f.write('\t'.join(TSV_HEADER) + '\n')
    for i in range(N):
        t0 = time.time()
        try:
            out = sh(CMD)
        except OSError as e:
            out = 'CONNECT_FAIL %s' % e
        with open(RAW, 'a') as raw:
            raw.write('===== %s sample %d =====\n%s\n' % (now_str(), i, out))
        row, slab = parse(out)
        with open(os.path.join(SLABDIR, 'slabinfo_%03d.txt' % i), 'w') as sf:
            sf.write('# %s uptime=%s SUnreclaim=%s\n' % (now_str(), row.get('uptime_s'), row.get('SUnreclaim_kB')))
            sf.write('\n'.join(slab) + '\n')
        with open(TSV, 'a') as f:
            f.write('\t'.join(str(row.get(k, '')) for k in TSV_HEADER) + '\n')
        print(' '.join(str(row.get(k, '')) for k in TSV_HEADER), flush=True)
        if i + 1 < N:
            dt = INTERVAL - (time.time() - t0)
            if dt > 0:
                time.sleep(dt)
    open(DONE, 'a').close()


if __name__ == '__main__':
    main()
