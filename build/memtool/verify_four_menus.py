#!/usr/bin/env python3
"""Structural verification of the four-menu package vs the production baseline.

Checks:
  1. trailer magic/size consistency;
  2. record tree: pon -> mode/omci/oam/status, marker 0xffff006c, parent pon;
  3. per-menu schema field ids exactly as specified;
  4. status has print/get/export only (no set);
  5. no menu record named `config` anywhere;
  6. byte-level prefix discipline vs the W11-A production package
     (1342177280-probe15.mem): only pon+0x10/+0x14 differ inside the shared
     clone-chain prefix [0, 0x20384), i.e. the chain itself is preserved.
"""
import json
import struct
import sys

BASE = 0x50000000
EXPECT = {
    'mode': [0x1f0],
    'omci': [0x1f9, 0x1fb, 0x1fc],
    'oam': [0x1fd, 0x201, 0x205, 0x206, 0x207],
    'status': list(range(0x220, 0x23e)),
}


def u32(b, off):
    return struct.unpack_from('<I', b, off)[0]


def cstr(b, va):
    if not (BASE <= va < BASE + len(b)):
        return None
    o = va - BASE
    e = b.find(b'\0', o, min(o + 256, len(b)))
    if e < 0:
        return None
    return b[o:e].decode('latin1', 'replace')


def main(path, baseline=None):
    raw = open(path, 'rb').read()
    p = raw[:-24]
    tr = struct.unpack('<6I', raw[-24:])
    assert tr[0] == 0x334D and tr[1] == len(p), 'trailer mismatch'
    recs = []
    for off in range(0, len(p) - 0x78, 4):
        cls = u32(p, off)
        if cls not in (0x40200cec, 0x45810cec):
            continue
        name = cstr(p, u32(p, off + 0x0c))
        if name in ('root', 'interface', 'ethernet', 'pon', 'w10sub',
                    'mode', 'omci', 'oam', 'status', 'config'):
            recs.append({
                'va': BASE + off, 'class': cls, 'name': name,
                'kids': u32(p, off + 0x10), 'klen': u32(p, off + 0x14),
                'parent': u32(p, off + 0x18),
                'schema': u32(p, off + 0x60), 'schema_len': u32(p, off + 0x64),
                'mark': u32(p, off + 0x70),
            })
    by = {r['name']: r for r in recs}
    assert 'config' not in by, 'config menu record still present'
    assert 'pon' in by
    pon = by['pon']
    kids = [u32(p, pon['kids'] - BASE + 4 * i) for i in range(pon['klen'] // 4)]
    assert len(kids) == 4, 'pon must have exactly 4 child menus: %r' % kids
    names = []
    out = {'file': path, 'sha256': __import__('hashlib').sha256(raw).hexdigest(),
           'size': len(raw), 'records': recs, 'menus': {}}
    for kva in kids:
        off = kva - BASE
        assert u32(p, off) == 0x45810cec, 'menu class mismatch at %#x' % kva
        name = cstr(p, u32(p, off + 0x0c))
        names.append(name)
        assert u32(p, off + 0x18) == pon['va'], 'parent != pon'
        assert u32(p, off + 0x70) == 0xffff006c, 'marker'
        sch = u32(p, off + 0x60)
        npairs = u32(p, off + 0x64) // 8
        fids = []
        for i in range(npairs):
            d = u32(p, sch - BASE + 8 * i)
            assert u32(p, sch - BASE + 8 * i + 4) == 0xb
            meta = u32(p, d - BASE + 0x10)
            fids.append(u32(p, meta - BASE + 8))
        assert fids == EXPECT[name], '%s fields %r != %r' % (name, fids, EXPECT[name])
        acts = [u32(p, u32(p, off + 0x10) - BASE + 4 * i)
                for i in range(u32(p, off + 0x14) // 4)]
        if name == 'status':
            assert len(acts) == 3, 'status must have 3 actions'
        else:
            assert len(acts) == 4, '%s must have 4 actions' % name
        out['menus'][name] = {'va': kva, 'fields': fids,
                              'actions': len(acts)}
    assert names == ['mode', 'omci', 'oam', 'status'], names
    if baseline:
        braw = open(baseline, 'rb').read()
        bp = braw[:-24]
        diff = [i for i in range(0x20384) if p[i] != bp[i]]
        # 0x2016c..0x20173: pon+0x10 child-vector pointer + pon+0x14 length
        # (Rewired to the new four-slot vector; expected.)
        # 0x201e8..0x201eb: the OLD one-slot vector's first entry, which differs
        # between the two baselines already (evidence_boot61 w10sub=500200a0
        # vs probe15 config=50020384); not written by this builder.
        allowed = set(range(0x2016c, 0x20174)) | set(range(0x201e8, 0x201ec))
        bad = [i for i in diff if i not in allowed]
        assert not bad, 'unexpected prefix diffs vs baseline: %r' % bad[:16]
        out['baseline_prefix_diff'] = {
            'range': [0, 0x20384], 'diff_count': len(diff),
            'diff_offsets': sorted(diff),
            'note': 'only pon child wiring + pre-existing base difference',
        }
    json.dump(out, open(path + '.verify.json', 'w'), indent=1)
    print('OK %s sha=%s menus=%s' % (path, out['sha256'], names))
    for n in names:
        print('  %-6s fields=%s actions=%d' %
              (n, [hex(x) for x in out['menus'][n]['fields']],
               out['menus'][n]['actions']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
