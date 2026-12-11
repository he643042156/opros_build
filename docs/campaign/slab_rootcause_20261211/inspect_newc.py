#!/usr/bin/env python3
"""List newc cpio entries matching a pattern: name, ino, nlink, mode, size, sha256."""
import hashlib
import sys

path = sys.argv[1]
pat = sys.argv[2] if len(sys.argv) > 2 else 'packet_hook'
f = open(path, 'rb')
while True:
    hdr = f.read(110)
    if len(hdr) < 110:
        break
    if hdr[:6] != b'070701' and hdr[:6] != b'070702':
        print('BAD MAGIC at', f.tell())
        break
    def fld(i):
        return int(hdr[6 + i * 8:14 + i * 8], 16)
    ino, mode, uid, gid, nlink, mtime, fsize = fld(0), fld(1), fld(2), fld(3), fld(4), fld(5), fld(6)
    namesize, check = fld(11), fld(12)
    name = f.read(namesize)
    pad = (4 - (110 + namesize) % 4) % 4
    f.read(pad)
    data = f.read(fsize)
    pad = (4 - fsize % 4) % 4
    f.read(pad)
    nm = name.rstrip(b'\x00').decode('utf-8', 'replace')
    if pat in nm:
        h = hashlib.sha256(data).hexdigest() if data else '-'
        print('%-52s ino=%d nlink=%d mode=%o size=%d sha=%s' % (nm, ino, nlink, mode, fsize, h[:16]))
    if nm == 'TRAILER!!!':
        break
f.close()
