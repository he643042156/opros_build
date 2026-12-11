#!/usr/bin/env python3
"""Emit slabinfo cache deltas for the unfixed and fixed QEMU tests."""
import sys

D = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/'
     'staging/wp12/pon_campaign/slab_rootcause_20261211')


def parse(p):
    d = {}
    for ln in open(p, errors='replace'):
        m = ln.split()
        if len(m) >= 15 and m[6] == ':' and m[11] == ':' and m[12] == 'slabdata':
            try:
                d[m[0]] = dict(act=int(m[1]), num=int(m[2]), osz=int(m[3]),
                               pps=int(m[5]), aslab=int(m[13]), nslab=int(m[14]))
            except (ValueError, IndexError):
                continue
    return d


def diff(a, b):
    rows = []
    for k in set(a) | set(b):
        x, y = a.get(k, {}), b.get(k, {})
        dn = y.get('num', 0) - x.get('num', 0)
        dact = y.get('act', 0) - x.get('act', 0)
        dslab = y.get('nslab', 0) - x.get('nslab', 0)
        osz = y.get('osz', x.get('osz', 0))
        pps = y.get('pps', x.get('pps', 0))
        dbytes = dslab * pps * 4096
        if abs(dbytes) > 8192 or abs(dn) > 64:
            rows.append((abs(dbytes), k, osz, dn, dact, dbytes))
    rows.sort(reverse=True)
    return rows


for tag, pre, post in (
        ('UNFIXED diag (82 MB TCP tx, 5 s)', 'slabpre_tcp.txt', 'slabpost_tcp.txt'),
        ('FIXED diag (70 MB TCP tx, 3 s)', 'fix_slabpre.txt', 'fix_slabpost.txt')):
    a = parse(D + '/' + pre)
    b = parse(D + '/' + post)
    print('== %s ==' % tag)
    print('%-26s %6s %12s %12s %14s' % ('cache', 'objsz', 'd_num_objs', 'd_active', 'd_slab_bytes'))
    for r in diff(a, b)[:15]:
        print('%-26s %6d %12d %12d %14d' % (r[1], r[2], r[3], r[4], r[5]))
    print()
