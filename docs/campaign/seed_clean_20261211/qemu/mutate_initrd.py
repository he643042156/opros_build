#!/usr/bin/env python3
"""Lossless newc-cpio member replace/delete by exact member name.
Ops: del=<member>  put=<member>:<local file>
Parse/emit logic identical to kernel149/qemu/mkinitrd_k149.py (byte-preserving
except the touched members)."""
import sys, os, hashlib

def parse(buf):
    entries=[]; off=0
    while True:
        hdr=buf[off:off+110]
        if len(hdr)<110: raise SystemExit('truncated header at %d'%off)
        if hdr[:6] not in (b'070701',b'070702'): raise SystemExit('bad magic at %d: %r'%(off,hdr[:6]))
        namesize=int(hdr[94:102],16)
        fsize=int(hdr[54:62],16)
        name=buf[off+110:off+110+namesize-1].decode('utf-8','surrogateescape')
        namepad=(4-((110+namesize)%4))%4
        dataoff=off+110+namesize+namepad
        data=buf[dataoff:dataoff+fsize]
        end=dataoff+fsize+((4-(fsize%4))%4)
        entries.append({'hdr':hdr,'name':name,'data':data})
        off=end
        if name=='TRAILER!!!': break
    return entries, off

def emit(entries, tail):
    out=bytearray()
    for e in entries:
        data=e['data']; hdr=bytearray(e['hdr'])
        if len(data)!=int(bytes(hdr[54:62]),16):
            hdr[54:62]=('%08x'%len(data)).encode()
        name=e['name'].encode('utf-8','surrogateescape')+b'\0'
        out+=hdr+name+b'\0'*((4-((110+len(name))%4))%4)
        out+=data+b'\0'*((4-(len(data)%4))%4)
    return bytes(out)+tail

def main():
    base, outpath = sys.argv[1], sys.argv[2]
    dels=set(); puts={}
    for op in sys.argv[3:]:
        if op.startswith('del='): dels.add(op[4:])
        elif op.startswith('put='):
            name, path = op[4:].rsplit(':',1)
            puts[name]=path
        else: raise SystemExit('bad op %r'%op)
    buf=open(base,'rb').read()
    entries, off=parse(buf); tail=buf[off:]
    ndel=0; nput=0; seen=set()
    out=[]
    for e in entries:
        if e['name'] in dels:
            ndel+=1; continue
        if e['name'] in puts:
            e['data']=open(puts[e['name']],'rb').read(); nput+=1; seen.add(e['name'])
        out.append(e)
    missing=set(puts)-seen
    if missing: print('WARN put member not found: %s'%sorted(missing), file=sys.stderr)
    data=emit(out, tail)
    open(outpath,'wb').write(data)
    print('wrote %s %d B sha256=%s deleted=%d replaced=%d'%(outpath,len(data),hashlib.sha256(data).hexdigest(),ndel,nput))

if __name__=='__main__': main()
