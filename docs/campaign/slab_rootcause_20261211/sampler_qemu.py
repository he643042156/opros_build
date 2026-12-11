#!/usr/bin/env python3
"""Idle SUnreclaim drift sampler for the full-stack QEMU instance (gapfix74).

Same probe payload as the board campaign (board_cmd.txt), delivered over the
QEMU dbgsh TCP forward 127.0.0.1:37192.  One row per sample appended to
samples_qemu.tsv; raw output to raw_qemu.log.
"""
import datetime
import os
import re
import socket
import sys
import time

DIR = '/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/slab_rootcause_20261211'
HOST = '127.0.0.1'
PORT = int(os.environ.get('QEMU_DBGSH_PORT', '37192'))
RAW = os.path.join(DIR, 'raw_qemu.log')
TSV = os.path.join(DIR, 'samples_qemu.tsv')
DONE = os.path.join(DIR, 'DONE_QEMU')
N = int(os.environ.get('SLAB_N', '90'))
INTERVAL = int(os.environ.get('SLAB_INTERVAL', '120'))
TIMEOUT = float(os.environ.get('SLAB_DBGSH_TIMEOUT', '30'))

CMD = ('grep -E "^(MemTotal|MemFree|MemAvailable|Buffers|Cached|Slab|SReclaimable|SUnreclaim|KernelStack|PageTables|VmallocUsed|Percpu|Shmem|Dirty|Writeback):" /proc/meminfo; '
       'echo M_UPT; cat /proc/uptime; '
       'echo M_CT; if [ -r /proc/net/nf_conntrack ]; then wc -l < /proc/net/nf_conntrack; else echo NA; fi; '
       'echo M_CTE; if [ -r /proc/net/nf_conntrack_expect ]; then wc -l < /proc/net/nf_conntrack_expect; else echo NA; fi; '
       'echo M_MODS; wc -l < /proc/modules; '
       'echo M_CRASH; dmesg | grep -c -E "Oops|BUG|panic"; '
       'echo M_CRASH2; dmesg | grep -E "Oops|BUG|panic" | grep -v "Kernel command line" | wc -l; '
       'echo M_DEV; awk -F"[: ]+" \'NR>2{rx+=$3; tx+=$11} END{printf "RX %d TX %d\\n", rx, tx}\' /proc/net/dev; '
       'echo M_SOCK; cat /proc/net/sockstat; '
       'echo M_PROCS; ps | wc -l; '
       'echo M_LOAD; cat /proc/loadavg; '
       'echo M_END')

TSV_HEADER = ['timestamp', 'uptime_s', 'SUnreclaim_kB', 'MemAvailable_kB',
              'Slab_kB', 'conntrack_lines', 'rx_bytes_total', 'tx_bytes_total',
              'modules', 'dmesg_crash']
MARKERS = ['M_UPT', 'M_CT', 'M_CTE', 'M_MODS', 'M_CRASH', 'M_CRASH2',
           'M_DEV', 'M_SOCK', 'M_PROCS', 'M_LOAD', 'M_END']


def now_str():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def sh(cmd, timeout=TIMEOUT):
    s = socket.create_connection((HOST, PORT), timeout=6)
    s.settimeout(0.5)
    try:
        s.recv(65536)
    except OSError:
        pass
    payload = 'echo D_BEGIN\n' + cmd + '\necho D_END; echo RC=$?\n'
    s.sendall(payload.encode())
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
    lines = [l.strip() for l in out.split('\n')]
    lines = [l for l in lines if l and not l.startswith('echo ') and l not in ('D_BEGIN', 'D_END')]
    lines = [re.sub(r'^\s*~ #\s?', '', l).strip() for l in lines]

    def block(tag):
        try:
            i = lines.index(tag)
        except ValueError:
            return []
        vals = []
        for ln in lines[i + 1:]:
            if ln in MARKERS:
                break
            if ln:
                vals.append(ln)
        return vals

    row = {'timestamp': now_str()}
    # meminfo lines appear before the first marker
    mem = {}
    for ln in lines:
        m = re.match(r'^(\w+):\s+(\d+) kB$', ln)
        if m:
            mem[m.group(1)] = int(m.group(2))
        if ln in MARKERS:
            break
    row['SUnreclaim_kB'] = mem.get('SUnreclaim', '')
    row['MemAvailable_kB'] = mem.get('MemAvailable', '')
    row['Slab_kB'] = mem.get('Slab', '')
    upt = block('M_UPT')
    row['uptime_s'] = upt[0].split()[0] if upt else ''
    ct = block('M_CT')
    row['conntrack_lines'] = ct[0].strip() if ct else ''
    mods = block('M_MODS')
    row['modules'] = mods[0].strip() if mods else ''
    crash = block('M_CRASH')
    row['dmesg_crash'] = crash[0].strip() if crash else ''
    dev = block('M_DEV')
    rx = tx = ''
    if dev:
        m = re.search(r'RX\s+(\d+)\s+TX\s+(\d+)', dev[0])
        if m:
            rx, tx = m.group(1), m.group(2)
    row['rx_bytes_total'] = rx
    row['tx_bytes_total'] = tx
    return row


def main():
    first = not os.path.exists(TSV)
    with open(TSV, 'a') as tsv:
        if first:
            tsv.write('\t'.join(TSV_HEADER) + '\n')
        for i in range(N):
            t0 = time.time()
            try:
                out = sh(CMD)
            except OSError as e:
                out = 'CONNECT_FAIL %s' % e
            with open(RAW, 'a') as raw:
                raw.write('===== %s sample %d =====\n%s\n' % (now_str(), i, out))
            row = parse(out)
            vals = [str(row.get(k, '')) for k in TSV_HEADER]
            with open(TSV, 'a') as tsv2:
                tsv2.write('\t'.join(vals) + '\n')
            print(' '.join(vals), flush=True)
            if i + 1 < N:
                dt = INTERVAL - (time.time() - t0)
                if dt > 0:
                    time.sleep(dt)
    open(DONE, 'a').close()


if __name__ == '__main__':
    main()
