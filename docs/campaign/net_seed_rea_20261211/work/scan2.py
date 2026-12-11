#!/usr/bin/env python3
"""Dispatch-table inventory for nova/bin/net (ARM32 ET_EXEC).
Section-aware classification: function pointers must target executable sections,
string pointers must target .rodata and decode as printable ASCII.
Bytes from the shipped artifact; REA read-bytes confirms cited ranges."""
import json, struct, sys, os

path, outdir, index_path = sys.argv[1], sys.argv[2], sys.argv[3]
blob = open(path, 'rb').read()
assert blob[:4] == b'\x7fELF' and blob[4] == 1 and blob[5] == 1
e_phoff = struct.unpack_from('<I', blob, 0x1c)[0]
e_shoff = struct.unpack_from('<I', blob, 0x20)[0]
e_phentsize = struct.unpack_from('<H', blob, 0x2a)[0]
e_phnum = struct.unpack_from('<H', blob, 0x2c)[0]
e_shentsize = struct.unpack_from('<H', blob, 0x2e)[0]
e_shnum = struct.unpack_from('<H', blob, 0x30)[0]
e_shstrndx = struct.unpack_from('<H', blob, 0x32)[0]

segs = []
for i in range(e_phnum):
    off = e_phoff + i * e_phentsize
    p_type, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from('<IIIIIIII', blob, off)
    if p_type == 1:
        segs.append(dict(off=p_offset, va=p_vaddr, filesz=p_filesz, memsz=p_memsz, flags=p_flags))

sections = []
shstr_off = struct.unpack_from('<I', blob, e_shoff + e_shstrndx * e_shentsize + 0x10)[0]
def shname(n):
    end = blob.find(b'\x00', shstr_off + n)
    return blob[shstr_off + n:end].decode('latin1')
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    name, typ, flags, addr, offset, size, link, info, align, entsize = struct.unpack_from('<IIIIIIIIII', blob, off)
    sections.append(dict(name=shname(name), type=typ, flags=flags, addr=addr, off=offset, size=size, entsize=entsize))
secmap = {s['name']: s for s in sections}
EXEC = [s for s in sections if (s['flags'] & 4) and (s['flags'] & 2) and s['size'] > 0]
RO = [s for s in sections if s['name'] in ('.rodata',)]

def va_to_off(va):
    for s in segs:
        if s['va'] <= va < s['va'] + s['filesz']:
            return s['off'] + (va - s['va'])
    return None

def in_exec(va):
    return any(s['addr'] <= va < s['addr'] + s['size'] for s in EXEC)

def in_ro(va):
    return any(s['addr'] <= va < s['addr'] + s['size'] for s in RO)

def cstr(va):
    if not in_ro(va):
        return None
    o = va_to_off(va)
    e = blob.find(b'\x00', o, min(o + 256, len(blob)))
    if e < 0:
        return None
    raw = blob[o:e]
    if len(raw) < 2:
        return None
    try:
        t = raw.decode('ascii')
    except Exception:
        return None
    return t if all(32 <= ord(ch) < 127 for ch in t) else None

idx = json.load(open(index_path, encoding='utf-8'))
fn_names = {}
for e in idx.get('functions', []):
    try:
        fn_names[int(e['address'], 16)] = e.get('name') or ''
    except Exception:
        pass

tables = []
datasecs = [s for s in sections if s['type'] == 1 and (s['flags'] & 2) and not (s['flags'] & 4) and s['size'] >= 16]
for s in datasecs:
    base, off, size = s['addr'], s['off'], s['size']
    n = size // 4
    words = []
    for i in range(n):
        va = base + i * 4
        w = struct.unpack_from('<I', blob, off + i * 4)[0]
        cls = 'code' if in_exec(w) else ('str' if cstr(w) is not None else 'int')
        words.append((va, w, cls))
    # maximal runs of code pointers
    i = 0
    while i < n:
        if words[i][2] == 'code':
            j = i
            while j < n and words[j][2] == 'code':
                j += 1
            if j - i >= 3:
                tables.append(dict(kind='code-array', sec=s['name'], va=words[i][0], slots=j - i,
                                   targets=[words[k][1] for k in range(i, j)],
                                   names=[fn_names.get(words[k][1], '') for k in range(i, j)]))
            i = j
        else:
            i += 1
    # maximal runs of string pointers
    i = 0
    while i < n:
        if words[i][2] == 'str':
            j = i
            while j < n and words[j][2] in ('str', 'int'):
                # allow single NULL/int gaps inside string arrays
                if words[j][2] == 'int' and words[j][1] != 0:
                    break
                j += 1
            strs = [words[k] for k in range(i, j) if words[k][2] == 'str']
            if len(strs) >= 2 and j - i == len(strs) + sum(1 for k in range(i, j) if words[k][2] == 'int'):
                tables.append(dict(kind='string-array', sec=s['name'], va=words[i][0], slots=j - i,
                                   strings=[cstr(w[1]) for w in strs]))
                i = j
            else:
                i += 1
        else:
            i += 1
    # strided records with a string at a constant field and code/int elsewhere
    for stride in (8, 0xc, 0x10, 0x14, 0x18, 0x1c, 0x20):
        step = stride // 4
        i = 0
        while i + step * 2 <= n:
            recs = []
            k = i
            while k + step <= n:
                fields = words[k:k + step]
                if any(f[2] == 'str' for f in fields) and any(f[2] in ('code', 'int') for f in fields):
                    recs.append(k)
                    k += step
                else:
                    break
            if len(recs) >= 3:
                tables.append(dict(kind='struct-0x%x' % stride, sec=s['name'], va=words[i][0], slots=len(recs),
                                   records=[[dict(cls=f[2], val=f[1], s=(cstr(f[1]) if f[2] == 'str' else None),
                                                  fn=(fn_names.get(f[1], '') if f[2] == 'code' else None)) for f in words[r:r + step]]
                                            for r in recs]))
                i = k
            else:
                i += 1

out = dict(segments=segs, sections=[{k: s[k] for k in ('name', 'addr', 'off', 'size', 'flags')} for s in sections],
           function_count=len(fn_names), tables=tables)
json.dump(out, open(os.path.join(outdir, 'dispatch_tables.json'), 'w', encoding='utf-8'), indent=1)

from collections import Counter
c = Counter(t['kind'] for t in tables)
print('table counts:', dict(c))
print('total detected:', len(tables))
for t in sorted(tables, key=lambda x: -x['slots'])[:60]:
    hint = ''
    if t['kind'] == 'code-array':
        hint = t['names'][0] if t['names'] else hex(t['targets'][0])
    elif t['kind'] == 'string-array':
        hint = t['strings'][0]
    else:
        rec = t['records'][0]
        hint = ' | '.join((f.get('s') or f.get('fn') or hex(f['val'])) for f in rec)
    print('%-11s %-9s %08x slots=%3d %s' % (t['kind'], t['sec'], t['va'], t['slots'], hint))
