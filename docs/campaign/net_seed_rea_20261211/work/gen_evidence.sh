#!/bin/sh
# Generate evidence extracts for net_seed_rea_20261211
set -e
V=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/net_seed_rea_20261211
F=/home/free/xg-040g-md/fwdfast_rea/work/pseudocode_user/nova__bin__net/functions
E=$V/evidence

# E02 module table parse (T1 + T2) from artifact bytes
python3 -I - "$V" <<'PYEOF' > "$E/E02_module_table_parse.txt"
import struct,sys,os
V=sys.argv[1]
blob=open('/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/net','rb').read()
def va2off(va):
    if 0x10000<=va<0x1d06e4: return va-0x10000
    if 0x1d1e44<=va<0x1d1e44+0x17dc: return 0x1c0e44+(va-0x1d1e44)
def rd(va): return struct.unpack_from('<I',blob,va2off(va))[0]
def cstr(va):
    o=va2off(va)
    if o is None: return None
    e=blob.find(b'\0',o,min(o+256,len(blob)))
    try:
        s=blob[o:e].decode('ascii')
        return s if len(s)>=2 and all(32<=ord(c)<127 for c in s) else None
    except: return None
print('T1 module group descriptor table @0x1d2a58, stride 0x14, terminator id=-1 @0x1d2c9c')
base=0x1d2a58; n=0
while True:
    eid=rd(base+n*0x14)
    if eid==0xffffffff: break
    ptr=rd(base+n*0x14+4); deps=[]; k=2
    while True:
        v=rd(base+n*0x14+4*k)
        if v==0xffffffff or k>4: break
        deps.append(v); k+=1
    paths=[]
    if ptr:
        j=0
        while True:
            s=rd(ptr+j*4)
            if s==0 or j>40: break
            paths.append(cstr(s)); j+=1
    print('group %2d (0x%02x): deps=%s' % (eid,eid,deps))
    for p in paths: print('    path: %s' % p)
    n+=1
print('entries=%d' % n)
print()
print('T2 path array @0x1d2cb0: non-null .ko entries (slot, VA of string, string)')
va=0x1d2cb0; i=0
while va<0x1d2f00:
    w=rd(va)
    if w:
        s=cstr(w)
        if s and s.endswith('.ko'):
            print('  slot %08x -> %08x  %s' % (va,w,s))
    va+=4; i+=1
PYEOF

# E03 queue kind switch + HTB
{
  echo '### FUN_00096a04 queue-kind switch (corpus 0x96a04.c lines 54-220)'
  sed -n '54,220p' "$F/0x96a04.c"
  echo
  echo '### FUN_00099774 addHTBNode -> group 0x15 (corpus 0x99774.c lines 30-80)'
  sed -n '30,80p' "$F/0x99774.c"
  echo
  echo '### FUN_0002d9a8 ensure-group loader (corpus 0x2d9a8.c lines 14-60)'
  sed -n '14,60p' "$F/0x2d9a8.c"
} > "$E/E03_queue_kind_switch.txt"

# E04 module manager / loadAll / main init
{
  echo '### FUN_000e7718 loadAll (corpus 0xe7718.c lines 20-80)'
  sed -n '20,80p' "$F/0xe7718.c"
  echo
  echo '### FUN_000e75fc unloadAll (corpus 0xe75fc.c lines 20-70)'
  sed -n '20,70p' "$F/0xe75fc.c"
  echo
  echo '### FUN_00024cbc main init: module table binding (corpus 0x24cbc.c lines 180-205)'
  sed -n '180,205p' "$F/0x24cbc.c"
  echo
  echo '### FUN_0002d9a8 ensure-group (corpus 0x2d9a8.c lines 14-60)'
  sed -n '14,60p' "$F/0x2d9a8.c"
} > "$E/E04_module_manager.txt"

# E06 ethtool sites
{
  for f in 0x2185c 0x410f0 0x41dd0 0x43d08 0x451d0 0x4a314 0x654e4 0x38f1c 0x392bc 0x43a28 0x3d4f4 0x4accc 0x36814; do
    echo "### corpus $f.c"
    grep -n -B6 -A2 '0x8946\|0x1a\b\|0x50\b\|0x12\b\|0x13\b\|0x4c\b\|0x37\b\|0x1d\b' "$F/$f.c" 2>/dev/null | head -40
    echo
  done
} > "$E/E06_ethtool_sites.txt"

# E08 data dump slice for T1/T2
awk '$1 >= "001d2a54" && $1 <= "001d2eb0"' "$V/work/data_dump_annotated.txt" > "$E/E08_module_chain_datadump.txt" || true
