#!/usr/bin/env python3
"""W11-A official console-DB corpus enumeration (read-only).

Dumps every record of the main DB + all official bndl package DBs with
class/flags/mark/child names, validates candidate schema tables at
record+0x60/+0x64, and decodes data descriptors to field ids.

Outputs JSON to the path given as argv[1]; a summary goes to stdout.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE))
sys.path.insert(0, '/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
                   'realdevice_merge/staging/wp12/board2x_tools')
from memtool import MemFile  # noqa: E402

ROOT = '/home/free/xg-040g-md/fwdfast_rea/work/rootfs'
MAIN = ROOT + '/nova/lib/console/1073741824.mem'
BUNDLES = sorted(glob.glob(ROOT + '/bndl/*/nova/lib/console/*.mem'))


def in_payload(m, va):
    return m.base <= va < m.base + m.load_size


def cstr(m, va):
    if not in_payload(m, va):
        return None
    try:
        return m.cstr(va)
    except Exception:
        return None


def printable(s):
    return s is not None and s != '' and all(32 <= ord(c) < 127 for c in s)


def desc_valid(m, d):
    if d == 0:
        return True
    if not in_payload(m, d) or d % 4 or d + 0x14 > m.base + m.load_size:
        return False
    try:
        w = [m.u32(d + 4 * i) for i in range(5)]
    except Exception:
        return False
    nm = cstr(m, w[3])
    if not printable(nm) or len(nm) > 48:
        return False
    return True


def schema_at(m, sva, slen):
    """Validate an 8-byte {descriptor, type} pair table. Return list or None."""
    if not slen or slen % 8 or slen > 0x8000 or not in_payload(m, sva):
        return None
    n = slen // 8
    out = []
    named = 0
    for i in range(n):
        d = m.u32(sva + 8 * i)
        t = m.u32(sva + 8 * i + 4)
        if t > 0x40 or not desc_valid(m, d):
            return None
        if d:
            w3 = m.u32(d + 0xc)
            if printable(cstr(m, w3)):
                named += 1
        out.append((d, t))
    # all-zero / no printable descriptor name => not a schema table
    if named == 0:
        return None
    return out


def decode_desc(m, d):
    if d == 0:
        return None
    try:
        w = [m.u32(d + 4 * i) for i in range(8)]
    except Exception:
        return {'va': d, 'error': 'oob'}
    name = cstr(m, w[3])
    meta = w[4]
    fid = None
    if in_payload(m, meta):
        try:
            fid = m.u32(meta + 8)
        except Exception:
            fid = None
    return {'va': d, 'vt': w[0], 'flags': w[1], 'w2': w[2],
            'name': name, 'meta': meta, 'field_id': fid,
            'w5': w[5], 'w6': w[6], 'w7': w[7]}


def vec(m, va, ln, limit=64):
    """Decode a u32 vector; return dict with words and record hits."""
    if not va or not ln or ln % 4 or ln > 0x4000 or not in_payload(m, va):
        return None
    n = min(ln // 4, limit)
    words = [m.u32(va + 4 * i) for i in range(n)]
    hits = []
    for v in words:
        s = cstr(m, v)
        if printable(s):
            hits.append(s)
    return {'va': va, 'len': ln, 'words': words, 'strings': hits}


def dump_record(m, va):
    r = m.record(va)
    out = {k: r[k] for k in ('va', 'file_offset', 'class', 'flags', 'name',
                             'name_va', 'kids_va', 'kids_len', 'parent',
                             'mark')}
    kids = []
    for c in m.children(va):
        if m.looks_like_record(c):
            kids.append({'va': c, 'name': m.record(c)['name']})
    out['kids'] = kids
    raw = {}
    for off in range(0x18, 0x80, 4):
        raw['%02x' % off] = m.u32(va + off)
    out['raw18_7c'] = raw
    # candidate schema
    sva = m.u32(va + 0x60)
    slen = m.u32(va + 0x64)
    sch = schema_at(m, sva, slen)
    if sch is not None:
        out['schema'] = {'va': sva, 'len': slen, 'pairs': len(sch),
                         'fields': []}
        for d, t in sch:
            dd = decode_desc(m, d)
            if dd is not None:
                dd['type'] = t
            out['schema']['fields'].append(dd)
    else:
        out['schema'] = None
        out['text60'] = cstr(m, sva)
        out['raw60'] = [sva, slen]
    # side vectors commonly used by menu/action records
    for label, (off, lenoff) in {
            'v18': (0x18, 0x1c), 'v20': (0x20, 0x24),
            'v28': (0x28, 0x2c), 'v30': (0x30, 0x34),
            'v38': (0x38, 0x3c), 'v44': (0x44, 0x48),
            'v4c': (0x4c, 0x50), 'v58': (0x58, 0x5c),
            'v68': (0x68, 0x6c), 'v74': (0x74, 0x78)}.items():
        v = vec(m, m.u32(va + off), m.u32(va + lenoff))
        if v:
            out[label] = v
    return out


def main():
    out_path = sys.argv[1]
    dbs = [('MAIN', MAIN)] + [(os.path.basename(os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(f))))), f)
        for f in BUNDLES]
    res = {'main': MAIN, 'bundles': {}, 'records': {}}
    for tag, f in dbs:
        m = MemFile(f)
        tag = 'MAIN' if tag == 'MAIN' else f.split('/bndl/')[1].split('/')[0]
        res['bundles'][tag] = {'path': f, 'sha256': None, 'base': m.base,
                               'size': m.size, 'vtoff': m.vtoff,
                               'vtsize': m.vtsize}
        recs = []
        for va, depth, path in m.walk():
            rec = dump_record(m, va)
            rec['path'] = path
            rec['depth'] = depth
            recs.append(rec)
        res['records'][tag] = recs
        print('%-15s base=%08x records=%d schemas=%d' %
              (tag, m.base, len(recs), sum(1 for r in recs if r['schema'])))
    json.dump(res, open(out_path, 'w'), indent=0, default=str)
    print('wrote', out_path)


if __name__ == '__main__':
    main()
