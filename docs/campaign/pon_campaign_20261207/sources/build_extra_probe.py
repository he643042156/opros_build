#!/usr/bin/env python3
"""W11-A feasibility probe package builder.

Takes W10-B's already-merged package (nested /interface -> ethernet -> pon
chain + w10sub) and replaces the w10sub record with a clone of the official
advanced-tools /tool/netwatch menu record, renamed `extra`, with a one-field
read-only schema (field 0x220) and program marker 0xffff006c (our provider).

Everything stays in a separate package .mem at base 0x50000000; the official
main DB and bundle DBs are only read as templates.
"""
import struct
import sys

BASE = 0x50000000
ADV_BASE = 0x45800000
MAIN_BASE = 0x40000000
NETWATCH = 0x45801c44
PON_LOID_DESC = 0x40081960  # main DB descriptor template (5 dwords)


def u32(b, off):
    return struct.unpack_from('<I', b, off)[0]


def p32(b, off, v):
    struct.pack_into('<I', b, off, v)


def app(buf, data):
    while len(buf) & 3:
        buf.append(0)
    off = len(buf)
    buf.extend(data)
    return BASE + off


def appstr(buf, s):
    return app(buf, s.encode() + b'\0')


def main():
    pkg_path, adv_path, main_path, out = sys.argv[1:5]
    raw = bytearray(open(pkg_path, 'rb').read())
    payload = bytearray(raw[:-24])
    trailer = bytes(raw[-24:])
    adv = open(adv_path, 'rb').read()
    main = open(main_path, 'rb').read()

    # locate the nested chain clones by class + name
    def find_rec(name, start=0x20000):
        for off in range(start, len(payload) - 4, 4):
            if u32(payload, off) != 0x40200cec:
                continue
            nva = u32(payload, off + 0x0c)
            if not (BASE <= nva < BASE + len(payload)):
                continue
            end = payload.find(b'\0', nva - BASE)
            if end > 0 and payload[nva - BASE:end].decode('latin1') == name:
                return BASE + off
        raise SystemExit('record not found: %s' % name)

    pon = find_rec('pon')
    pon_kidvec = u32(payload, pon - BASE + 0x10)
    pon_kidlen = u32(payload, pon - BASE + 0x14)
    print('pon clone=%08x kidvec=%08x len=%d' % (pon, pon_kidvec, pon_kidlen))
    if pon_kidlen != 4:
        raise SystemExit('unexpected pon child count')

    # clone the netwatch record verbatim into the package
    nw_off = NETWATCH - ADV_BASE
    nw = bytearray(adv[nw_off:nw_off + 0x8c])
    extra = BASE + len(payload)  # app() will align; compute after append
    while len(payload) & 3:
        payload.append(0)
    extra = BASE + len(payload)
    payload.extend(nw)

    # one read-only status descriptor (clone of PON loid descriptor)
    name_va = appstr(payload, 'line-state')
    meta = app(payload, struct.pack('<IIII', 0x40203200, 0x40008, 0x220, 0x40203200))
    d_off = PON_LOID_DESC - MAIN_BASE
    desc = bytearray(main[d_off:d_off + 0x14])
    p32(desc, 4, 0x200)          # read-only status
    p32(desc, 8, 0)
    p32(desc, 0x0c, name_va)
    p32(desc, 0x10, meta)
    desc_va = app(payload, bytes(desc))
    schema_va = app(payload, struct.pack('<II', desc_va, 0xb))

    e = extra - BASE
    p32(payload, e + 0x0c, appstr(payload, 'extra'))
    p32(payload, e + 0x18, pon)          # parent = merged PON page clone
    p32(payload, e + 0x60, schema_va)
    p32(payload, e + 0x64, 8)
    p32(payload, e + 0x70, 0xffff006c)   # program 0x6c = pon-provider
    # repoint the PON clone's child vector to our record
    p32(payload, pon_kidvec - BASE, extra)

    newtr = struct.pack('<6I', 0x334D, len(payload),
                        u32(trailer, 8), u32(trailer, 12),
                        u32(trailer, 16), u32(trailer, 20))
    open(out, 'wb').write(bytes(payload) + newtr)
    print('extra=%08x desc=%08x schema=%08x size=%d' %
          (extra, desc_va, schema_va, len(payload) + 24))


if __name__ == '__main__':
    main()
