#!/usr/bin/env python3
"""Offline triage of ELF data pointer tables for nova/bin/net (ARM32 ET_EXEC).
Bytes read directly from the shipped artifact; cited ranges are confirmed via
REA read-bytes. This script only locates candidate tables; verdicts use REA xrefs
and decompiled consumers."""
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
if e_shoff and e_shnum:
    shstr_off = struct.unpack_from('<I', blob, e_shoff + e_shstrndx * e_shentsize + 0x10)[0]
    def shname(n):
        end = blob.find(b'\x00', shstr_off + n)
        return blob[shstr_off + n:end].decode('latin1')
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        name, typ, flags, addr, offset, size, link, info, align, entsize = struct.unpack_from('<IIIIIIIIII', blob, off)
        sections.append(dict(name=shname(name), type=typ, flags=flags, addr=addr, off=offset, size=size, entsize=entsize))

def va_to_off(va):
    for s in segs:
        if s['va'] <= va < s['va'] + s['filesz']:
            return s['off'] + (va - s['va'])
    return None

def in_exec(va):
    return any(s['va'] <= va < s['va'] + s['filesz'] and (s['flags'] & 1) for s in segs)

def cstr(va):
    o = va_to_off(va)
    if o is None:
        return None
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
    if all(32 <= ord(ch) < 127 for ch in t):
        return t
    return None

idx = json.load(open(index_path, encoding='utf-8'))
fn_names = {}
for e in idx.get('functions', []):
    try:
        a = int(e['address'], 16)
    except Exception:
        continue
    fn_names[a] = e.get('name') or ''

def fname(va):
    return fn_names.get(va, '')

# ---- string inventory of allocated non-exec PROGBITS sections ----
strings = []
for s in sections:
    if s['type'] != 1 or not (s['flags'] & 2) or (s['flags'] & 4):
        continue  # SHT_PROGBITS, SHF_ALLOC, not SHF_EXECINSTR
    base, off, size = s['addr'], s['off'], s['size']
    p = off
    end = off + size
    while p < end:
        q = blob.find(b'\x00', p, end)
        if q < 0:
            break
        raw = blob[p:q]
        if 3 <= len(raw) <= 200:
            try:
                t = raw.decode('ascii')
                if all(32 <= ord(ch) < 127 for ch in t):
                    strings.append(dict(va=base + (p - off), s=t, sec=s['name']))
            except Exception:
                pass
        p = q + 1
strings_path = os.path.join(outdir, 'strings.tsv')
with open(strings_path, 'w', encoding='utf-8') as f:
    for x in strings:
        f.write('%s\t%s\t%s\n' % (hex(x['va']), x['sec'], x['s']))

# ---- scan data sections for pointer tables ----
def scan_section(s):
    base, off, size = s['addr'], s['off'], s['size']
    words = []
    n = size // 4
    for i in range(n):
        va = base + i * 4
        w = struct.unpack_from('<I', blob, off + i * 4)[0]
        cls = 'exec' if in_exec(w) else ('string' if cstr(w) is not None else 'other')
        words.append((va, w, cls))
    cand = []
    i = 0
    while i < n:
        if words[i][2] == 'exec':
            j = i
            while j < n and words[j][2] == 'exec':
                j += 1
            if j - i >= 4:
                cand.append(dict(kind='code-ptrs', sec=s['name'], va=words[i][0], slots=j - i,
                                 entries=[dict(slot=words[k][0], target=words[k][1], fn=fname(words[k][1])) for k in range(i, j)]))
            i = j
        else:
            i += 1
    i = 0
    while i < n:
        if words[i][2] == 'string':
            j = i
            while j < n and words[j][2] == 'string':
                j += 1
            if j - i >= 2:
                cand.append(dict(kind='string-ptrs', sec=s['name'], va=words[i][0], slots=j - i,
                                 entries=[dict(slot=words[k][0], target=words[k][1], s=cstr(words[k][1])) for k in range(i, j)]))
            i = j
        else:
            i += 1
    # strided records containing at least one string pointer
    for stride in (8, 0xc, 0x10, 0x14, 0x18, 0x1c, 0x20, 0x24, 0x2c):
        i = 0
        while i + stride // 4 * 3 <= n:
            recs = []
            k = i
            while k * 4 + stride <= size:
                fields = words[k:k + stride // 4]
                if any(f[2] == 'string' for f in fields):
                    recs.append(k)
                    k += stride // 4
                else:
                    break
            if len(recs) >= 3:
                entries = []
                for r in recs:
                    fields = words[r:r + stride // 4]
                    entries.append(dict(slot=fields[0][0], fields=[dict(v=hex(f[1]), cls=f[2], s=(cstr(f[1]) if f[2] == 'string' else None), fn=(fname(f[1]) if f[2] == 'exec' else None)) for f in fields]))
                cand.append(dict(kind='strided-0x%x' % stride, sec=s['name'], va=words[i][0], slots=len(recs), entries=entries))
                i = k
            else:
                i += 1
    return cand

cands = []
for s in sections:
    if s['type'] == 1 and (s['flags'] & 2) and not (s['flags'] & 4) and s['size'] >= 16:
        cands.extend(scan_section(s))

out = dict(path=path, segments=segs, sections=sections, string_count=len(strings), candidates=cands)
with open(os.path.join(outdir, 'tables.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# summary
print('segments:')
for s in segs:
    print('  va=%08x off=%08x filesz=%08x memsz=%08x flags=%d' % (s['va'], s['off'], s['filesz'], s['memsz'], s['flags']))
print('sections:')
for s in sections:
    print('  %-16s addr=%08x off=%08x size=%08x flags=%x' % (s['name'], s['addr'], s['off'], s['size'], s['flags']))
print('strings=%d candidates=%d' % (len(strings), len(cands)))
big = [c for c in cands if c['slots'] >= 4]
print('candidates with >=4 slots: %d' % len(big))
for c in sorted(big, key=lambda x: -x['slots'])[:80]:
    first = c['entries'][0]
    hint = first.get('s') or first.get('fn') or ''
    print('  %-12s %-10s va=%08x slots=%3d first=%s' % (c['kind'], c['sec'], c['va'], c['slots'], hint))
