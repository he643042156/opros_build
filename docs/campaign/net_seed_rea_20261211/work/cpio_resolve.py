import gzip,sys,os,posixpath
cpio, netstrings, out = sys.argv[1], sys.argv[2], sys.argv[3]
data=open(cpio,'rb').read()
if data[:2]==b'\x1f\x8b': data=gzip.decompress(data)
p=0; files={}; links={}
while p+110<=len(data) and data[p:p+6]==b'070701':
    hdr=data[p:p+110]
    f=[int(hdr[6+i*8:14+i*8],16) for i in range(13)]
    mode=f[1]; fsize=f[6]; namesize=f[11]
    name=data[p+110:p+110+namesize-1].decode('latin1')
    body_off=(p+110+namesize+3)&~3
    body=data[body_off:body_off+fsize]
    typ=mode & 0o170000
    if typ==0o120000:
        links[name]=body.decode('latin1')
    elif typ==0o100000:
        files[name]=len(body)
    elif typ==0o040000:
        files[name.rstrip('/')+'/']=0
    p=(body_off+fsize+3)&~3

def resolve(path, depth=0):
    if depth>20: return None
    path=posixpath.normpath(path).lstrip('/')
    if path in files: return ('file',path)
    if path in links:
        tgt=links[path]
        if not tgt.startswith('/'):
            tgt=posixpath.join(posixpath.dirname(path),tgt)
        return resolve(tgt, depth+1)
    return None

# also resolve intermediate directory symlinks: build alias check by trying each prefix
def exists(path):
    path=posixpath.normpath(path).lstrip('/')
    r=resolve(path)
    if r: return r
    # try resolving parent symlinks
    parts=path.split('/')
    for i in range(len(parts)-1,0,-1):
        pref='/'.join(parts[:i])
        r=resolve(pref)
        if r and r[0]=='file':
            # parent resolved to file? cannot
            return None
        if r and r[0]=='file' and r[1].endswith('/'):
            rest='/'.join(parts[i:])
            return resolve(r[1].rstrip('/')+'/'+rest)
    return None

netkos=[]
for line in open(netstrings,encoding='utf-8'):
    va,sec,s=line.rstrip('\n').split('\t',2)
    if s.endswith('.ko') and not s.startswith('%'):
        netkos.append((va,s))
print('net ko strings',len(netkos))
print('%-46s %-8s %s'%('request','reachable','resolved'))
miss=[]
for va,s in netkos:
    full='/lib/modules/6.18.60/'+s
    r=resolve(full)
    if r is None:
        # try intermediate dir symlink resolution
        parts=full.split('/')
        r=None
        for i in range(1,len(parts)):
            pref='/'.join(parts[:i])
            rr=resolve(pref)
            if rr:
                cand='/'.join([rr[1].rstrip('/')]+parts[i:])
                r=resolve(cand)
                if r: break
    if r is None and ('/' in s):
        miss.append((s,full))
    print('%-46s %-8s %s'%(s, 'YES' if r else 'NO', r[1] if r else ''))
print('unreachable:',len(miss))
open(out,'w').write('\n'.join(s for s,_ in miss))
