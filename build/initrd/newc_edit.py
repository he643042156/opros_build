#!/usr/bin/env python3
"""Record-level newc cpio edits (W16-B FIT #71), preserving other records.

Modes:
  swap BASE OUT MEMBER NEWFILE   replace regular file data OR symlink target
  add  BASE OUT MEMBER NEWFILE   append a new regular record before TRAILER
All unchanged records are copied byte-for-byte.
"""
import hashlib
import sys


def parse(data):
    off = 0
    recs = []
    n = len(data)
    while off + 110 <= n:
        hdr = data[off:off + 110]
        if hdr[:6] not in (b'070701', b'070702'):
            raise SystemExit('bad magic at offset %d: %r' % (off, hdr[:6]))
        f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        ino, mode, uid, gid, nlink, mtime, filesize = f[:7]
        namesize = f[11]
        name_start = off + 110
        name = data[name_start:name_start + namesize - 1]
        data_start = (name_start + namesize + 3) & ~3
        data_end = data_start + filesize
        if data_end > n:
            raise SystemExit('truncated record %r at %d' % (name, off))
        recs.append({'off': off, 'hdr': hdr, 'f': f, 'name': name,
                     'namesize': namesize, 'data_start': data_start,
                     'data_end': data_end, 'filesize': filesize,
                     'sha': hashlib.sha256(data[data_start:data_end]).hexdigest()})
        if name == b'TRAILER!!!':
            return recs
        off = (data_end + 3) & ~3
    raise SystemExit('no TRAILER!!! found')


def emit(f, name, payload):
    hdr = bytearray(110)
    hdr[:6] = b'070701'
    vals = list(f)
    vals[6] = len(payload)
    for i, v in enumerate(vals):
        hdr[6 + 8 * i:14 + 8 * i] = b'%08X' % v
    out = bytearray(hdr)
    out += name + b'\x00'
    out += b'\x00' * ((4 - (110 + len(name) + 1) % 4) % 4)
    out += payload
    out += b'\x00' * ((4 - len(payload) % 4) % 4)
    return bytes(out)


def main():
    mode, base, out, member, newfile = sys.argv[1:6]
    data = open(base, 'rb').read()
    recs = parse(data)
    target = member.encode()
    hits = [i for i, r in enumerate(recs) if r['name'] == target]
    newdata = open(newfile, 'rb').read() if mode != 'delsym' else b''
    o = bytearray()
    if mode == 'add':
        if hits:
            raise SystemExit('member already exists: %r' % member)
        tr = recs[-1]
        # copy everything up to TRAILER, then insert, then TRAILER tail
        o += data[:tr['off']]
        f = [0, 0o100644, 0, 0, 1, 0, len(newdata), 0, 0, 0, 0,
             len(member) + 1, 0]
        o += emit(f, target, newdata)
        o += data[tr['off']:]
        print('add member=%s size=%d sha=%s' %
              (member, len(newdata), hashlib.sha256(newdata).hexdigest()))
    elif mode == 'swap':
        if len(hits) != 1:
            raise SystemExit('member %r hits=%d (need exactly 1)' % (member, len(hits)))
        ti = hits[0]
        tr = recs[ti]
        typ = tr['f'][1] & 0o170000
        if typ not in (0o100000, 0o120000):
            raise SystemExit('target is not a file/symlink (mode=%o)' % tr['f'][1])
        for i, r in enumerate(recs):
            if i == ti:
                if typ == 0o120000:
                    f = list(r['f'])
                    f[6] = len(newdata)
                    hdr = bytearray(r['hdr'])
                    hdr[54:62] = b'%08X' % len(newdata)
                    o += hdr
                    o += r['name'] + b'\x00'
                    o += b'\x00' * ((4 - (110 + r['namesize']) % 4) % 4)
                    o += newdata
                    o += b'\x00' * ((4 - len(newdata) % 4) % 4)
                else:
                    hdr = bytearray(r['hdr'])
                    hdr[54:62] = b'%08X' % len(newdata)
                    o += hdr
                    o += r['name'] + b'\x00'
                    o += b'\x00' * ((4 - (110 + r['namesize']) % 4) % 4)
                    o += newdata
                    o += b'\x00' * ((4 - len(newdata) % 4) % 4)
            elif r['name'] == b'TRAILER!!!':
                o += data[r['off']:]
            else:
                nxt = recs[i + 1]['off'] if i + 1 < len(recs) else r['data_end']
                o += data[r['off']:nxt]
        print('swap member=%s old_size=%d old_sha=%s new_size=%d new_sha=%s type=%s'
              % (member, tr['filesize'], tr['sha'], len(newdata),
                 hashlib.sha256(newdata).hexdigest(),
                 'symlink' if typ == 0o120000 else 'file'))
    else:
        raise SystemExit('unknown mode ' + mode)
    open(out, 'wb').write(bytes(o))
    print('out=%s size=%d sha=%s' % (out, len(o), hashlib.sha256(bytes(o)).hexdigest()))


if __name__ == '__main__':
    main()
