#!/usr/bin/env python3
"""Inventory a newc cpio archive as name/mode/size/sha; diff two archives.
Usage: cpio_inventory.py A.cpio [B.cpio] [out.json]"""
import hashlib
import json
import sys


def parse(path):
    data = open(path, 'rb').read()
    off = 0
    recs = []
    while off + 110 <= len(data):
        hdr = data[off:off + 110]
        if hdr[:6] not in (b'070701', b'070702'):
            raise SystemExit('bad magic at %d in %s' % (off, path))
        f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        filesize = f[6]
        namesize = f[11]
        name = data[off + 110:off + 110 + namesize - 1].decode('utf-8', 'replace')
        ds = (off + 110 + namesize + 3) & ~3
        de = ds + filesize
        recs.append({'name': name, 'mode': f[1], 'size': filesize,
                     'sha': hashlib.sha256(data[ds:de]).hexdigest()})
        if name == 'TRAILER!!!':
            break
        off = (de + 3) & ~3
    return recs


def main():
    a = parse(sys.argv[1])
    out = {'a': sys.argv[1], 'a_count': len(a), 'a_sha': hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest()}
    if len(sys.argv) > 2:
        b = parse(sys.argv[2])
        am = {r['name']: r for r in a}
        bm = {r['name']: r for r in b}
        changed = []
        for name in sorted(set(am) & set(bm)):
            x, y = am[name], bm[name]
            if x != y:
                changed.append({'name': name, 'mode_a': oct(x['mode']), 'mode_b': oct(y['mode']),
                                'size_a': x['size'], 'size_b': y['size'],
                                'sha_a': x['sha'], 'sha_b': y['sha']})
        out.update({'b': sys.argv[2], 'b_count': len(b),
                    'b_sha': hashlib.sha256(open(sys.argv[2], 'rb').read()).hexdigest(),
                    'only_a': sorted(set(am) - set(bm)),
                    'only_b': sorted(set(bm) - set(am)),
                    'changed': changed, 'changed_count': len(changed)})
    else:
        out['members'] = a
    if len(sys.argv) > 3:
        json.dump(out, open(sys.argv[3], 'w'), indent=1)
    else:
        print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
