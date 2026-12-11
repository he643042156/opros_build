#!/usr/bin/env python3
import sys, os, hashlib
sys.path.insert(0, '/home/free/xg-040g-md/fwdfast_rea/work/kernel149/qemu')
from mkinitrd_k149 import parse, emit
BASE='/tmp/b87fit/initrd-b87-grand.cpio'
BASE_SHA='80c74886ee829375400a889887eb425312e28547a36efb9bbf1672635ef245c9'
UNION='/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_b87_unified_build/en7581_fp.ko'
WANT='5166c4b349fbab53bfd1209f604ef6d0b2e593c9cb4bb2a539ee6d544a99f817'
OUT='/tmp/b87fit/initrd-b89-vlanreplay.cpio'
def sha(d): return hashlib.sha256(d).hexdigest()
u=open(UNION,'rb').read(); assert sha(u)==WANT, sha(u)
buf=open(BASE,'rb').read(); assert sha(buf)==BASE_SHA, sha(buf)
es,off=parse(buf); tail=buf[off:]; n=0
for e in es:
    if e['name']=='ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko':
        e['data']=u; n+=1
assert n==1,n
out=emit(es,tail); open(OUT,'wb').write(out)
print('wrote %s %d B sha256=%s' % (OUT,len(out),sha(out)))
es2,off2=parse(open(OUT,'rb').read())
for e in es2:
    if e['name']=='ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko':
        assert sha(e['data'])==WANT
print('verify OK entries=%d'%len(es2))
