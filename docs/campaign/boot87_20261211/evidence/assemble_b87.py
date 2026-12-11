#!/usr/bin/env python3
'''Boot #87 grand initrd: base = netfix_mech initrd (Boot #84 ramdisk + NETFIX
load-path members), member swaps/additions per boot87 task.'''
import sys, os, hashlib
sys.path.insert(0, '/home/free/xg-040g-md/fwdfast_rea/work/kernel149/qemu')
from mkinitrd_k149 import parse, emit

W  = '/home/free/xg-040g-md/fwdfast_rea/work'
S  = W + '/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign'
BASE = S + '/netfix_mech_20261211/initrd/initrd-netfix-k153.cpio'
BASE_SHA = '6a3c763abc58e6a9210917c2a3b47c3554b9d71b686199f48a1ad0dc94820290'
OUT = '/tmp/b87fit/initrd-b87-grand.cpio'

DEC = W + '/pon_campaign/netfix_vendor_20261211/kos'
NM  = S + '/netfix_mech_20261211/artifacts'
TG  = W + '/pon_campaign/trafficgen_setport_20261211/build/modsrc/traffic_gen/traffic_gen.ko'
INIT= W + '/pon_campaign/trafficgen_setport_20261211/build/init-new'
RC  = W + '/pon_campaign/roscompat4631_20261211/roscompat.ko'
X3  = S + '/led_naming_20261211/boot85/system.x3.xg040g'
SEED= S + '/seed_clean_20261211/seed'

def sha(d): return hashlib.sha256(d).hexdigest()
def readsha(p, want):
    d = open(p,'rb').read(); h = sha(d)
    assert h == want, (p, h, want)
    return d

def regular(e): return (int(e['hdr'][14:22],16) & 0o170000) == 0o100000
def islink(e):  return (int(e['hdr'][14:22],16) & 0o170000) == 0o120000

buf = open(BASE,'rb').read()
assert sha(buf) == BASE_SHA, sha(buf)
entries, off = parse(buf); tail = buf[off:]
names = {e['name']: e for e in entries}
maxino = max(int(e['hdr'][6:14],16) for e in entries)
nextino = [maxino+1]; added = []

def new_entry(name, mode, data, nlink=1):
    hdr = bytearray(b'070701')
    hdr += b'%08x' % nextino[0]; nextino[0]+=1
    hdr += b'%08x' % mode
    hdr += b'%08x' % 0; hdr += b'%08x' % 0; hdr += b'%08x' % nlink; hdr += b'%08x' % 0
    hdr += b'%08x' % len(data)
    for _ in range(4): hdr += b'%08x' % 0
    hdr += b'%08x' % (len(name)+1); hdr += b'%08x' % 0
    return {'hdr': bytes(hdr), 'name': name, 'data': data}

def add_dir(name):
    if name in names: return
    added.append(new_entry(name, 0o040755, b'', nlink=2)); names[name]=added[-1]
def add_file(name, data):
    assert name not in names, name
    added.append(new_entry(name, 0o100755, data)); names[name]=added[-1]
def add_link(name, target):
    assert name not in names, (name,target)
    added.append(new_entry(name, 0o120777, target.encode())); names[name]=added[-1]

def replace_file(name, data, expect_old=None):
    e = names[name]
    assert regular(e), name
    if expect_old is not None:
        assert sha(e['data']) == expect_old, (name, sha(e['data']))
    e['data'] = data

def ensure_dirs(path):
    d = os.path.dirname(path)
    while d and d != 'ros':
        add_dir(d); d = os.path.dirname(d)

# ---- member swaps ----
fp_want = '6f9c859f92d5cdc8037926d6a99c8a924a3ed79e064376a1c4e07643a70056f8'
fp = readsha(NM + '/en7581_fp.ko', fp_want)
replace_file('ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko', fp, fp_want)

wg_want = '7d3009acc9392ce0c56ed33f49e382864bc29a557849f288611bb56c6dd5f69f'
wg = readsha(W + '/pon_campaign/netfix_vendor_20261211/kos/wireguard.ko', wg_want)
replace_file('ros/lib/modules/6.18.60/kernel/drivers/net/wireguard/wireguard.ko', wg,
             '3201b831c00412fbf3eca0f9fb3b6a8fe081e9990b727dc4ff376fcdc18969f6')

tg_want = 'dba618c3279ea46973a0193a3941f813f8283f1a2e440578f197835e69046290'
tg = readsha(TG, tg_want)
replace_file('ros/lib/modules/6.18.60/misc/traffic_gen.ko', tg,
             'ec08979b245008796ba1c11eec23aee228de978ccc383ea0135038f284723f88')

rc_want = '80ed13a7fb38273b1cbe73ff21da138315986f103cfeb3601c29abc83b16a203'
rc = readsha(RC, rc_want)
replace_file('roscompat.ko', rc, 'c535c7de4f981227a20db2c7d370f1d47d643c194dd24970d13785eb2f2e3353')

ini_want = '74b957681aa71eaa700ec4d71ba5735a15782fd7ed7db4d441db7b9321080dab'
ini = readsha(INIT, ini_want)
replace_file('init', ini, 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09')

x3_want = '0e4c841be93ea3629e3a1b6c977988efb78b943743351a777bcdd3d9ad4afdc8'
x3 = readsha(X3, x3_want)
replace_file('ros/nova/etc/leds/system.x3', x3,
             'e403c97ac1a86915eb31610406e362803394547b8ebb5fad5e3850a2bd958e86')

seed_want = '76a52420e3319843b0f255c8a2f9f5c791d212bdbcfdef870667cdc4aad488d5'
seed = readsha(SEED + '/cfg.0000', seed_want)
seed2 = readsha(SEED + '/cfg.0000.dt.bak', seed_want)
assert seed == seed2
replace_file('flashseed/store/cfg.0000', seed,
             'b367ad1529dc9ef3a7a0538c73688e4f02370db6602a1999ae94c0ddc58b7606')
replace_file('flashseed/store/cfg.0000.dt.bak', seed,
             'b367ad1529dc9ef3a7a0538c73688e4f02370db6602a1999ae94c0ddc58b7606')

# ---- assert retained members from the netfix/Boot84 recipe ----
checks = {
 'ros/lib/modules/6.18.60/drivers/net/packet_hook.ko':
   'f804fb0350bb7b29771e68f61c6709d47a4cc7a0a5a45712823bf15d523bc456',
 'ros/lib/modules/6.18.60/misc/ledgroup.ko':
   '2b5f404e79ad1f4a02e710802d4c1bc87fea0f618fa9fff17ed5d0ad669a3223',
 'ros/lib/modules/6.18.60/kernel/drivers/leds/leds-gpio.ko':
   '0ccbbe147b8fd20a1eb4bb2a3fc752ab4c739c3b4570dbf3eb386e80c2edf38e',
 'ros/lib/modules/6.18.60/kernel/net/sched/sch_codel.ko':
   'ed068090fd25bcd5e716f17c9f3f819e840c63ce832d7e8346119ffe82a1f298',
 'ros/lib/modules/6.18.60/kernel/net/netfilter/xt_tcpmss.ko':
   '0705b02b5edd37d64caefa53daa80a5ca12637ca5d50d318bd7f1a1b51e791b0',
 'ros/lib/modules/6.18.60/kernel/net/netfilter/xt_helper.ko':
   'bb1ef412a6e3bf064f330c49d7144f684da74d0459038025548ed2c375c8ca93',
 'ros/lib/modules/6.18.60/kernel/net/netfilter/xt_realm.ko':
   '800d28be73625feeff98997667581c7688578c896d4c809f0ae5ac2904a8fbd2',
 'ros/lib/modules/6.18.60/kernel/net/ipv6/netfilter/ip6t_NPT.ko':
   'df0833e8819a45f6edb1a4bacbd83d108b76b93561d49e54c078c3a8101d200a',
}
for n,w in checks.items():
    assert sha(names[n]['data']) == w, (n, sha(names[n]['data']))
for e in entries:
    if os.path.basename(e['name'])=='sch_rate.ko' and regular(e):
        assert sha(e['data']) == 'a7e787f4fc059c0b74c5fff8df14ddd1035bb604ad76c28ba091576a35a8a814', e['name']
assert sha(names['ros/sch_rate.ko']['data']) == 'a7e787f4fc059c0b74c5fff8df14ddd1035bb604ad76c28ba091576a35a8a814'
for rel in ('kernel/net/sched/sch_cake.ko','kernel/net/netfilter/xt_mac.ko'):
    e = names.get('ros/lib/modules/6.18.60/'+rel)
    assert e is not None and islink(e), rel
EBT = ['ebt_802_3','ebt_arp','ebt_arpreply','ebt_dnat','ebt_ip','ebt_ip6','ebt_limit',
       'ebt_mark','ebt_mark_m','ebt_pkttype','ebt_redirect','ebt_snat','ebt_stp','ebt_vlan']
for b in EBT:
    assert 'ros/lib/modules/6.18.60/kernel/net/bridge/netfilter/%s.ko' % b in names, b
    assert 'lib/modules/6.18.60/kernel/net/bridge/netfilter/%s.ko' % b in names, b

# ---- add vendor netfix family at official paths (ros namespace) + root aliases ----
VENDOR = {
 'net/netfilter/xt_ein.ko':      (DEC+'/xt_ein.ko',      'c671944669fc1b47389df1e9997a9e85c6d5c75b5dfca67c9699bec3fc351149', ''),
 'net/ipv4/netfilter/ipt_psd.ko':(DEC+'/ipt_psd.ko',     'aae5eb4581a19c3d81d9a6f1c8f263d43460ac27f94fc59009cf2038a6e57697', ''),
 'misc/ulog.ko':                 (DEC+'/ulog.ko',        '2149438f91dd95aeef974211eefbb2ccc2462f73c11187c0a526b8d1cc027252', ''),
 'net/ipv4/netfilter/ipt_ulog.ko':(DEC+'/ipt_ulog.ko',   '8163adc2edc6a31da6e1083a084d03043584624b75805cf128f3a15d220fa3d0', 'ulog'),
 'net/bridge/ebt_ulog.ko':       (DEC+'/ebt_ulog.ko',    'f8dbb79a56c3e399e407a9aa69fbd7cf74e2463701d59b22f4f34f6c3f1dbf69', 'ulog'),
 'misc/snif.ko':                 (DEC+'/snif.ko',        '0181d46ab063d22fef9d0290d34c29b29e42a0c387258b6b4fbc7fe5761817a6', ''),
 'net/ipv4/netfilter/ipt_snif.ko':(DEC+'/ipt_snif.ko',   '2ab4948b48dd5ab81ff8375fc55c6692a976aa016bba05addb0573e3cc9e78d5', 'snif'),
 'net/bridge/ebt_snif.ko':       (DEC+'/ebt_snif.ko',    'a93127a246fb0ed10a2d741ac6fedda0d716bad0f5aa41191108615f8c469bf1', 'snif'),
}
for rel,(src,want,dep) in sorted(VENDOR.items()):
    data = readsha(src, want)
    dst = 'ros/lib/modules/6.18.60/' + rel
    ensure_dirs(dst)
    add_file(dst, data)
    add_link('lib/modules/6.18.60/' + rel, '/' + dst)

# ---- informational modules.dep(.system) lines ----
n_dep = 0
for e in entries:
    if e['name'] == 'lib/modules/6.18.60/modules.dep':
        txt = e['data'].decode()
        add = ''.join('%s: %s\n' % (rel, dep) for rel,(_,_,dep) in sorted(VENDOR.items())
                      if rel not in txt)
        if add: e['data'] = (txt + add).encode(); n_dep += 1
    if e['name'] == 'ros/lib/modules/6.18.60/modules.dep.system':
        txt = e['data'].decode()
        add = ''.join('%s: %s\n' % (os.path.basename(rel)[:-3], dep) for rel,(_,_,dep) in sorted(VENDOR.items())
                      if os.path.basename(rel)[:-3] not in txt)
        if add: e['data'] = (txt + add).encode(); n_dep += 1
assert n_dep == 2, n_dep

tidx = next(i for i,e in enumerate(entries) if e['name']=='TRAILER!!!')
entries[tidx:tidx] = added
out = emit(entries, tail)
open(OUT,'wb').write(out)
print('wrote %s %d B sha256=%s entries=%d added=%d' % (OUT, len(out), sha(out), len(entries), len(added)))

es2, off2 = parse(open(OUT,'rb').read())
chk = {e['name']: sha(e['data']) for e in es2}
assert chk['ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko'] == fp_want
assert chk['roscompat.ko'] == rc_want
assert chk['init'] == ini_want
assert chk['ros/nova/etc/leds/system.x3'] == x3_want
assert chk['ros/lib/modules/6.18.60/misc/traffic_gen.ko'] == tg_want
assert chk['ros/lib/modules/6.18.60/kernel/drivers/net/wireguard/wireguard.ko'] == wg_want
assert chk['flashseed/store/cfg.0000'] == seed_want
assert chk['flashseed/store/cfg.0000.dt.bak'] == seed_want
for rel,(_,want,_) in VENDOR.items():
    assert chk['ros/lib/modules/6.18.60/'+rel] == want, rel
print('verify OK: entries=%d' % len(es2))
