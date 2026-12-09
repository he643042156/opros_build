#!/usr/bin/env python3
"""Read-only corpus analyzer for RouterOS console .mem databases (7.26beta7).

Uses memtool.MemFile for container/trailer handling. Adds record/schema/
descriptor/vector decoding used by the W11-A official-package corpus study.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'board2x_tools'))
sys.path.insert(0, '/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
                   'realdevice_merge/staging/wp12/board2x_tools')
from memtool import MemFile  # noqa: E402

F_NAME = 0x0C
F_KIDS = 0x10
F_KLEN = 0x14
F_PARENT = 0x18
F_60 = 0x60
F_64 = 0x64
F_70 = 0x70


def is_va(m, va):
    return m.base <= va < m.base + m.load_size


def annot(m, v):
    if not is_va(m, v):
        return ''
    try:
        s = m.cstr(v)
    except Exception:
        s = None
    if s and 0 < len(s) < 60 and all(32 <= ord(c) < 127 for c in s):
        return '-> %r' % s
    try:
        if m.looks_like_record(v):
            r = m.record(v)
            return 'REC %r flags=%08x mark=%08x' % (r['name'], r['flags'], r['mark'])
    except Exception:
        pass
    return ''


def show(m, va, n, base_label=''):
    print('%s @%08x (%d words):' % (base_label, va, n))
    for i in range(n):
        v = m.u32(va + 4 * i)
        print('  +%03x %08x %s' % (4 * i, v, annot(m, v)))


def rec_words(m, va, count=0x80):
    print('record VA %08x fileoff %#x' % (va, va - m.base))
    for off in range(0, count, 4):
        try:
            v = m.u32(va + off)
        except Exception:
            break
        print('  +%02x %08x %s' % (off, v, annot(m, v)))


def schema(m, va):
    """Decode a schema table: {descriptor VA, type} pairs of 8 bytes."""
    n = m.u32(va + F_64) if va >= m.base + 0x100 else 0
    # caller passes record VA; schema is at +0x60, length +0x64
    sva = m.u32(va + F_60)
    slen = m.u32(va + F_64)
    print('schema record=%08x schema_va=%08x len=%#x pairs=%d' % (va, sva, slen, slen // 8))
    for i in range(min(slen // 8, 400)):
        d = m.u32(sva + 8 * i)
        t = m.u32(sva + 8 * i + 4)
        line = '  [%3d] desc=%08x type=%#x' % (i, d, t)
        if is_va(m, d):
            try:
                w = [m.u32(d + 4 * k) for k in range(5)]
                nm = m.cstr(w[3]) if is_va(m, w[3]) else None
                meta = m.u32(w[4] + 8) if is_va(m, w[4]) else None
                line += '  {vt=%08x fl=%08x w2=%08x name=%r meta+8=%s}' % (
                    w[0], w[1], w[2], nm,
                    ('%08x' % meta) if meta is not None else '?')
            except Exception as e:
                line += '  (desc err %s)' % e
        print(line)


def emit_json(m, out):
    order = m.walk()
    recs = []
    for va, depth, path in order:
        r = m.record(va)
        r['path'] = path
        r['depth'] = depth
        r['kids'] = m.children(va)
        r['schema_va'] = m.u32(va + F_60) if va + F_64 + 4 <= m.base + m.load_size else 0
        r['schema_len'] = m.u32(va + F_64) if va + F_64 + 4 <= m.base + m.load_size else 0
        recs.append(r)
    json.dump({'file': m.path, 'base': m.base, 'size': m.size,
               'trailer': {'vtoff': m.vtoff, 'vtsize': m.vtsize},
               'records': recs}, open(out, 'w'), indent=0)


def main():
    cmd = sys.argv[1]
    if cmd == 'dump':
        m = MemFile(sys.argv[2])
        va = int(sys.argv[3], 0)
        n = int(sys.argv[4], 0) if len(sys.argv) > 4 else 16
        show(m, va, n)
    elif cmd == 'rec':
        m = MemFile(sys.argv[2])
        va = int(sys.argv[3], 0)
        rec_words(m, va)
    elif cmd == 'schema':
        m = MemFile(sys.argv[2])
        vas = m.resolve(sys.argv[3])
        print('matches:', ['%08x' % v for v in vas])
        for va in vas:
            schema(m, va)
    elif cmd == 'json':
        m = MemFile(sys.argv[2])
        emit_json(m, sys.argv[3])
    else:
        print('unknown cmd', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
