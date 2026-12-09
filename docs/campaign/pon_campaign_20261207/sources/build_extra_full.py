#!/usr/bin/env python3
"""W11-A full extras package builder (official package mechanism, RAM-only).

Template chain (from W10-B's package): package DB at 0x50000000 with clones of
the official /interface -> ethernet -> pon records; a unique `extra` child is
attached under the merged PON menu via the parser's same-name subtree union.

The `extra` menu is a netwatch-class list record carrying:
  - 9 settable config fields (legacy ids 0x1f0/0x1f9/0x1fb/0x1fc/0x1fd/0x201/
    0x205/0x206/0x207, already served by pon-provider)
  - 30 read-only status fields 0x220..0x23d
  - print action with a custom brief column vector
  - set action whose argument table is the 9 config descriptors + numbers
  - marker 0xffff006c (program 0x6c = pon-provider)
All cross-image pointers to main/advanced-tools DBs are valid at runtime
because the parser maps every console DB in the same address space, main
first, bundles by ascending base.
"""
import struct
import sys

BASE = 0x50000000
ADV_BASE = 0x45800000
MAIN_BASE = 0x40000000

NETWATCH = 0x45801c44
MAIN_PRINT = 0x40031654
MAIN_SET = 0x400316d0
MAIN_GET = 0x40081778
MAIN_EXPORT = 0x40019a60
MAIN_NUMBERS = 0x40031778
MAIN_LOID_DESC = 0x40081960
MAIN_PRESETS = [0x40113ae0 + 0x1c * i for i in range(6)]
MAIN_ACTIONVEC = 0x400818a0  # 6 action records brief..ptf
MAIN_VALUENAME = 0x400818b8  # 1 pointer

CONFIG = [
    (0x1f0, 'mode', 0x40),
    (0x1f9, 'operator-id', 0x40),
    (0x1fb, 'disable-enhanced-security', 0x20),
    (0x1fc, 'alloc-id-timeout', 0x20),
    (0x1fd, 'oam-operator', 0x20),
    (0x201, 'oam-model', 0x20),
    (0x205, 'oam-firmware-version', 0x100),
    (0x206, 'oam-chipset-id', 0x40),
    (0x207, 'oam-ge-ports', 0x20),
]
STATUS = [
    (0x220, 'line-state'), (0x221, 'optical-signal'), (0x222, 'rx-power'),
    (0x223, 'phy-status'), (0x224, 'xgtc-state'), (0x225, 'onu-state'),
    (0x226, 'onu-id'), (0x227, 'upstream-tx-armed'),
    (0x228, 'data-path-configured'), (0x229, 'service-ready'),
    (0x22a, 'xgtc-rx'), (0x22b, 'ploamd-rx'), (0x22c, 'xgem-rx'),
    (0x22d, 'upstream-bursts-tx'), (0x22e, 'ploamu-tx'), (0x22f, 'xgem-tx'),
    (0x230, 'omci-channel-online'), (0x231, 'loid-auth'),
    (0x232, 'omci-rx-messages'), (0x233, 'omci-tx-messages'),
    (0x234, 'omci-parse-errors'), (0x235, 'tcont-count'),
    (0x236, 'gem-port-count'), (0x237, 'gem-iwtp-count'),
    (0x238, 'vlan-rule-count'), (0x239, 'vlan-ids'),
    (0x23a, 'data-path-state'), (0x23b, 'active-alloc-id'),
    (0x23c, 'active-gem-id'), (0x23d, 'data-path-errors'),
]
BRIEF = [0x220, 0x221, 0x222, 0x225, 0x229, 0x22a, 0x230, 0x23a]


def u32(b, off):
    return struct.unpack_from('<I', b, off)[0]


def p32(b, off, v):
    struct.pack_into('<I', b, off, v)


class Builder:
    def __init__(self, pkg_path, main_path, adv_path):
        raw = open(pkg_path, 'rb').read()
        self.payload = bytearray(raw[:-24])
        self.trailer = raw[-24:]
        self.main = open(main_path, 'rb').read()
        self.adv = open(adv_path, 'rb').read()

    def app(self, data):
        while len(self.payload) & 3:
            self.payload.append(0)
        off = len(self.payload)
        self.payload.extend(data)
        return BASE + off

    def appstr(self, s):
        return self.app(s.encode() + b'\0')

    def appvec(self, vals):
        return self.app(b''.join(struct.pack('<I', v) for v in vals))

    def find_rec(self, name):
        for off in range(0x20000, len(self.payload) - 4, 4):
            if u32(self.payload, off) != 0x40200cec:
                continue
            nva = u32(self.payload, off + 0x0c)
            if not (BASE <= nva < BASE + len(self.payload)):
                continue
            end = self.payload.find(b'\0', nva - BASE)
            if end > 0 and self.payload[nva - BASE:end].decode('latin1') == name:
                return BASE + off
        raise SystemExit('record not found: ' + name)

    def desc(self, name, fid, flags, maxlen):
        name_va = self.appstr(name)
        meta = self.app(struct.pack('<IIII', 0x4020064c, 0x40008, fid, 0x4020064c))
        d = bytearray(self.main[MAIN_LOID_DESC - MAIN_BASE:
                               MAIN_LOID_DESC - MAIN_BASE + 0x18])
        p32(d, 4, flags)
        p32(d, 8, maxlen)
        p32(d, 0x0c, name_va)
        p32(d, 0x10, meta)
        p32(d, 0x14, self.help_va)
        return self.app(bytes(d))

    def run(self, out, menu_name='config', print_mode='custom', fields_mode='all'):
        self.menu_name = menu_name
        self.print_mode = print_mode
        self.fields_mode = fields_mode
        self.help_va = self.appstr('PONWRT extra field')
        pon = self.find_rec('pon')
        pon_kidvec = u32(self.payload, pon - BASE + 0x10)
        # --- extra record (netwatch class clone) ---
        while len(self.payload) & 3:
            self.payload.append(0)
        extra = BASE + len(self.payload)
        self.payload.extend(self.adv[NETWATCH - ADV_BASE:NETWATCH - ADV_BASE + 0x8c])

        # --- descriptors ---
        dmap = {}
        schema_pairs = []
        cfg_fields = CONFIG if self.fields_mode in ('all', 'all214') else []
        st_fields = STATUS if self.fields_mode in ('all', 'all214') else ([x for x in STATUS if x[0] == 0x220] if self.fields_mode == 'one' else [])
        if self.fields_mode == 'pon':
            schema = 0x400317f8
            npairs = 20
        elif self.fields_mode == 'offdesc':
            # schema table lives in our package but points at an official
            # PON loid descriptor (0x40081960)
            schema = self.app(struct.pack('<II', 0x40081960, 0xb))
            npairs = 1
        else:
            for fid, nm, ln in cfg_fields:
                d = self.desc(nm, fid, 0x214, ln)
                dmap[fid] = d
                schema_pairs.append((d, 0xb))
            for fid, nm in st_fields:
                d = self.desc(nm, fid, 0x200 if self.fields_mode != 'all214' else 0x214,
                             0 if self.fields_mode != 'all214' else 0x100)
                dmap[fid] = d
                schema_pairs.append((d, 0xb))
            schema = self.app(b''.join(struct.pack('<II', d, t) for d, t in schema_pairs))
            npairs = len(schema_pairs)

        if self.print_mode == 'pon':
            # reuse the official PON print action verbatim (presets/value-names)
            pr_va = MAIN_PRINT
        else:
            # --- custom brief columns ---
            # print preset vector entries are POINTERS to {descriptor, colflags}
            col_pairs = [self.app(struct.pack('<II', dmap[f], 0x00200000))
                         for f in BRIEF]
            cols = self.appvec(col_pairs)
            preset_ptrs = []
            for i, pva in enumerate(MAIN_PRESETS):
                st = bytearray(self.main[pva - MAIN_BASE:pva - MAIN_BASE + 0x1c])
                if i == 0:
                    p32(st, 0x0c, cols)
                    p32(st, 0x10, len(BRIEF) * 4)
                preset_ptrs.append(self.app(bytes(st)))
            preset_vec = self.appvec(preset_ptrs)

            # --- print action clone ---
            pr = bytearray(self.main[MAIN_PRINT - MAIN_BASE:
                                    MAIN_PRINT - MAIN_BASE + 0x78])
            pr_va = self.app(bytes(pr))
            p32(self.payload, pr_va - BASE + 0x28, preset_vec)
            p32(self.payload, pr_va - BASE + 0x2c, len(preset_ptrs) * 4)

        # --- set action clone with our argument table ---
        st = bytearray(self.main[MAIN_SET - MAIN_BASE:
                                MAIN_SET - MAIN_BASE + 0x78])
        st_va = self.app(bytes(st))
        args = [MAIN_NUMBERS] + [dmap[f] for f, _, _ in cfg_fields]
        argv = self.appvec(args)
        p32(self.payload, st_va - BASE + 0x18, argv)
        p32(self.payload, st_va - BASE + 0x1c, len(args) * 4)
        p32(self.payload, st_va - BASE + 0x44, extra)  # parent-ish slot

        # --- get / export action clones ---
        ge = bytearray(self.main[MAIN_GET - MAIN_BASE:MAIN_GET - MAIN_BASE + 0x78])
        ge_va = self.app(bytes(ge))
        ex = bytearray(self.main[MAIN_EXPORT - MAIN_BASE:
                                 MAIN_EXPORT - MAIN_BASE + 0x78])
        ex_va = self.app(bytes(ex))

        # --- wire the extra record ---
        kidvec = self.appvec([pr_va, ge_va, ex_va, st_va])
        e = extra - BASE
        p32(self.payload, e + 0x0c, self.appstr(self.menu_name))
        p32(self.payload, e + 0x10, kidvec)
        p32(self.payload, e + 0x14, 16)
        p32(self.payload, e + 0x18, pon)
        p32(self.payload, e + 0x1c, pr_va)
        p32(self.payload, e + 0x60, schema)
        p32(self.payload, e + 0x64, npairs * 8)
        p32(self.payload, e + 0x70, 0xffff006c)
        # pon -> extra
        p32(self.payload, pon_kidvec - BASE, extra)

        trw = struct.unpack('<6I', self.trailer)
        tr = struct.pack('<6I', 0x334D, len(self.payload),
                         trw[2], trw[3], trw[4], trw[5])
        open(out, 'wb').write(bytes(self.payload) + tr)
        print('extra=%08x schema=%08x pairs=%d size=%d' %
              (extra, schema, npairs, len(self.payload) + 24))


if __name__ == '__main__':
    Builder(*sys.argv[1:4]).run(sys.argv[4], sys.argv[5] if len(sys.argv)>5 else 'config', sys.argv[6] if len(sys.argv)>6 else 'custom', sys.argv[7] if len(sys.argv)>7 else 'all')
