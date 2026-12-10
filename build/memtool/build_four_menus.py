#!/usr/bin/env python3
"""W16-B four-menu console package builder (S-8, RAM-only data container).

Baseline data container: evidence_boot61/1342177280.mem (82453a9a...), the
official-package-mechanism chain root->interface->ethernet->pon (same-name
subtree union), identical baseline used by W11-A's config package.

New container 1342177280.mem:
  pon (clone) -> mode / omci / oam / status  (four sibling menu records)
Each record is a netwatch-class (0x45810cec) clone with its own schema and
action vector; marker 0xffff006c routes every level to pon-provider (program
0x6c, handler 0, object 0).  `config` is not emitted at all (user ruling:
removed entirely, no alias, no migration).

Field ids (CLI contract): mode 0x1f0; omci 0x1f9/0x1fb/0x1fc;
oam 0x1fd/0x201/0x205/0x206/0x207; status 0x220..0x23d (read-only, no set
action and flags 0x200).
"""
import json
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

MENUS = [
    {
        'name': 'mode',
        'fields': [(0x1f0, 'mode', 0x40, 0x214)],
        'brief': [0x1f0],
        'writable': True,
    },
    {
        'name': 'omci',
        'fields': [(0x1f9, 'operator-id', 0x40, 0x214),
                   (0x1fb, 'disable-enhanced-security', 0x20, 0x214),
                   (0x1fc, 'alloc-id-timeout', 0x20, 0x214)],
        'brief': [0x1f9, 0x1fb, 0x1fc],
        'writable': True,
    },
    {
        'name': 'oam',
        'fields': [(0x1fd, 'oam-operator', 0x20, 0x214),
                   (0x201, 'oam-model', 0x20, 0x214),
                   (0x205, 'oam-firmware-version', 0x100, 0x214),
                   (0x206, 'oam-chipset-id', 0x40, 0x214),
                   (0x207, 'oam-ge-ports', 0x20, 0x214)],
        'brief': [0x1fd, 0x201, 0x207],
        'writable': True,
    },
    {
        'name': 'status',
        'fields': [(fid, nm, 0, 0x200) for fid, nm in STATUS],
        'brief': [0x220, 0x221, 0x222, 0x225, 0x229, 0x22a, 0x230, 0x23a],
        'writable': False,
    },
]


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

    def build_menu(self, menu):
        # netwatch-class record clone (0x8c bytes)
        while len(self.payload) & 3:
            self.payload.append(0)
        rec = BASE + len(self.payload)
        self.payload.extend(self.adv[NETWATCH - ADV_BASE:NETWATCH - ADV_BASE + 0x8c])
        # descriptors + schema
        dmap = {}
        pairs = []
        for fid, nm, ln, flags in menu['fields']:
            d = self.desc(nm, fid, flags, ln)
            dmap[fid] = d
            pairs.append((d, 0xb))
        schema = self.app(b''.join(struct.pack('<II', d, t) for d, t in pairs))
        # custom print brief columns (official preset vector mechanism)
        col_pairs = [self.app(struct.pack('<II', dmap[f], 0x00200000))
                     for f in menu['brief']]
        cols = self.appvec(col_pairs)
        preset_ptrs = []
        for i, pva in enumerate(MAIN_PRESETS):
            st = bytearray(self.main[pva - MAIN_BASE:pva - MAIN_BASE + 0x1c])
            if i == 0:
                p32(st, 0x0c, cols)
                p32(st, 0x10, len(menu['brief']) * 4)
            preset_ptrs.append(self.app(bytes(st)))
        preset_vec = self.appvec(preset_ptrs)
        pr = bytearray(self.main[MAIN_PRINT - MAIN_BASE:
                                MAIN_PRINT - MAIN_BASE + 0x78])
        pr_va = self.app(bytes(pr))
        p32(self.payload, pr_va - BASE + 0x28, preset_vec)
        p32(self.payload, pr_va - BASE + 0x2c, len(preset_ptrs) * 4)
        # set action (writable menus only)
        st_va = 0
        if menu['writable']:
            st = bytearray(self.main[MAIN_SET - MAIN_BASE:
                                    MAIN_SET - MAIN_BASE + 0x78])
            st_va = self.app(bytes(st))
            args = [MAIN_NUMBERS] + [dmap[f] for f, _, _, _ in menu['fields']]
            argv = self.appvec(args)
            p32(self.payload, st_va - BASE + 0x18, argv)
            p32(self.payload, st_va - BASE + 0x1c, len(args) * 4)
            p32(self.payload, st_va - BASE + 0x44, rec)  # parent-ish slot
        # get / export clones
        ge = bytearray(self.main[MAIN_GET - MAIN_BASE:MAIN_GET - MAIN_BASE + 0x78])
        ge_va = self.app(bytes(ge))
        ex = bytearray(self.main[MAIN_EXPORT - MAIN_BASE:
                                 MAIN_EXPORT - MAIN_BASE + 0x78])
        ex_va = self.app(bytes(ex))
        # action vector
        acts = [pr_va, ge_va, ex_va]
        if menu['writable']:
            acts.append(st_va)
        kidvec = self.appvec(acts)
        # record wiring
        e = rec - BASE
        p32(self.payload, e + 0x0c, self.appstr(menu['name']))
        p32(self.payload, e + 0x10, kidvec)
        p32(self.payload, e + 0x14, len(acts) * 4)
        p32(self.payload, e + 0x18, self.pon)
        p32(self.payload, e + 0x1c, pr_va)
        p32(self.payload, e + 0x60, schema)
        p32(self.payload, e + 0x64, len(pairs) * 8)
        p32(self.payload, e + 0x70, 0xffff006c)
        return {
            'name': menu['name'],
            'record_va': rec,
            'fields': [f[0] for f in menu['fields']],
            'schema_va': schema,
            'n_pairs': len(pairs),
            'print_va': pr_va,
            'get_va': ge_va,
            'export_va': ex_va,
            'set_va': st_va,
            'child_vector_va': kidvec,
            'actions': len(acts),
        }

    def run(self, out):
        self.help_va = self.appstr('PONWRT extra field')
        self.pon = self.find_rec('pon')
        recs = [self.build_menu(m) for m in MENUS]
        # new 4-slot child vector on pon (old one-slot vector left dead)
        vec = self.appvec([r['record_va'] for r in recs])
        p32(self.payload, self.pon - BASE + 0x10, vec)
        p32(self.payload, self.pon - BASE + 0x14, 4 * 4)
        trw = struct.unpack('<6I', self.trailer)
        tr = struct.pack('<6I', 0x334D, len(self.payload),
                         trw[2], trw[3], trw[4], trw[5])
        open(out, 'wb').write(bytes(self.payload) + tr)
        summary = {
            'baseline': 'evidence_boot61/1342177280.mem 82453a9a',
            'pon_record_va': self.pon,
            'pon_child_vector_va': vec,
            'menus': recs,
            'payload_len': len(self.payload),
            'total': len(self.payload) + 24,
        }
        json.dump(summary, open(out + '.summary.json', 'w'), indent=1)
        print('payload=%d total=%d menus=%s' %
              (len(self.payload), len(self.payload) + 24,
               ','.join(r['name'] for r in recs)))
        return 0


if __name__ == '__main__':
    Builder(sys.argv[1], sys.argv[2], sys.argv[3]).run(sys.argv[4])
