#!/usr/bin/env python3
"""Replace the data of one newc cpio entry (by exact name) with a new file.

usage: replace_newc_entry.py <in.cpio> <out.cpio> <entry-name> <new-file>
Preserves every other entry byte-for-byte (headers and data).  The replaced
entry keeps its inode/mode/uid/gid/mtime; only filesize changes.
"""
import sys

src, dst, target, newfile = sys.argv[1:5]
newdata = open(newfile, 'rb').read()
newsha_size = len(newdata)
f = open(src, 'rb')
o = open(dst, 'wb')
replaced = 0
while True:
    hdr = f.read(110)
    if len(hdr) < 110:
        break
    if hdr[:6] not in (b'070701', b'070702'):
        raise SystemExit('bad magic at %d' % (f.tell() - 110))
    fields = [int(hdr[6 + i * 8:14 + i * 8], 16) for i in range(13)]
    ino, mode, uid, gid, nlink, mtime, fsize = fields[0], fields[1], fields[2], fields[3], fields[4], fields[5], fields[6]
    devmajor, devminor, rdevmajor, rdevminor, namesize, check = fields[7], fields[8], fields[9], fields[10], fields[11], fields[12]
    name = f.read(namesize)
    pad = (4 - (110 + namesize) % 4) % 4
    f.read(pad)
    data = f.read(fsize)
    pad = (4 - fsize % 4) % 4
    f.read(pad)
    nm = name.rstrip(b'\x00').decode('utf-8', 'replace')
    if nm == target:
        data = newdata
        fsize = newsha_size
        replaced += 1
        check = 0
        # write a fresh header with the new size
        h = '070701'
        for v in (ino, mode, uid, gid, nlink, mtime, fsize, devmajor, devminor,
                  rdevmajor, rdevminor, namesize, check):
            h += '%08X' % v
        o.write(h.encode('ascii'))
        o.write(name)
        o.write(b'\x00' * ((4 - (110 + namesize) % 4) % 4))
        o.write(data)
        o.write(b'\x00' * ((4 - fsize % 4) % 4))
    else:
        o.write(hdr)
        o.write(name)
        # newc padding is zero bytes
        o.write(b'\x00' * ((4 - (110 + namesize) % 4) % 4))
        o.write(data)
        o.write(b'\x00' * ((4 - fsize % 4) % 4))
    if nm == 'TRAILER!!!':
        break
f.close()
o.close()
print('replaced %d entr%s %s -> %s (%d bytes)' % (replaced, 'y' if replaced == 1 else 'ies', target, newfile, newsha_size))
if replaced != 1:
    raise SystemExit('expected exactly one replacement')
