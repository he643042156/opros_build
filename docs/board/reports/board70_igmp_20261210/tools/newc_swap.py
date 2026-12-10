#!/usr/bin/env python3
"""Replace exactly one member in a newc (070701/070702) cpio archive,
preserving every other record byte-for-byte. Usage:
  newc_swap.py BASE.cpio OUT.cpio MEMBER_NAME NEWFILE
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
        ino, mode, uid, gid, nlink, mtime, filesize, dmaj, dmin, rmaj, rmin, namesize, check = f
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


def main():
    base, out, member, newfile = sys.argv[1:5]
    data = open(base, 'rb').read()
    recs = parse(data)
    target = member.encode()
    hits = [i for i, r in enumerate(recs) if r['name'] == target]
    if len(hits) != 1:
        raise SystemExit('member %r hits=%d (need exactly 1)' % (member, len(hits)))
    ti = hits[0]
    tr = recs[ti]
    if (tr['f'][1] & 0o170000) != 0o100000:
        raise SystemExit('target is not a regular file (mode=%o)' % tr['f'][1])
    newdata = open(newfile, 'rb').read()
    if not newdata:
        raise SystemExit('new file empty')
    o = bytearray()
    for i, r in enumerate(recs):
        if i == ti:
            hdr = bytearray(r['hdr'])
            # filesize field: offset 6 + 8*6 = 54 .. 62
            hdr[54:62] = b'%08X' % len(newdata)
            o += hdr
            namelen = r['namesize']
            o += r['name'] + b'\x00'
            o += b'\x00' * ((4 - (110 + namelen) % 4) % 4)
            o += newdata
            o += b'\x00' * ((4 - len(newdata) % 4) % 4)
        elif r['name'] == b'TRAILER!!!':
            o += data[r['off']:]  # trailer record + any tail padding
        else:
            nxt = recs[i + 1]['off'] if i + 1 < len(recs) else recs[i]['data_end']
            o += data[r['off']:nxt]
    open(out, 'wb').write(bytes(o))
    print('records=%d target=%s old_size=%d old_sha=%s new_size=%d new_sha=%s'
          % (len(recs), member, tr['filesize'], tr['sha'], len(newdata),
             hashlib.sha256(newdata).hexdigest()))
    print('out=%s size=%d sha=%s' % (out, len(o), hashlib.sha256(bytes(o)).hexdigest()))


if __name__ == '__main__':
    main()
