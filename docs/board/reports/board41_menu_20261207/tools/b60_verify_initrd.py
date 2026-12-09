#!/usr/bin/env python3
"""Reproducible read-only extraction of the W10-A initrd: member count and
key-member hashes (expected values for Boot #60 hash-parity checks)."""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board60_menu_20261207'
OUT = B + '/00_preflight'
CPIO = (S + '/pon_campaign/menu_impl_20261207_work/build/'
        'initrd-w10a.cpio')
WANT = {
    './init': '343dc26918f133878af76c5338007fd28dff8c45fac39dc1b51830a41234677f',
    './ros/nova/lib/console/1073741824.mem':
        '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2',
    './ros/usr/sbin/pon-launch':
        'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53',
    './ros/nova/bin/pon-provider':
        '471b29e4ade32f66f7e85d5241af7014e763057c4cf2259d626ba7619554535e',
    './ros/trace.so':
        '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a',
    './ros/home/web/webfig/roteros.info':
        'c21063230f1764ae98ddb0a29253a671537d05d160303dda3098d247ddc0db6f',
    './ros/home/web/webfig/roteros-49b6827495d96165.jg.gz':
        'fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614',
}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


os.makedirs(OUT, exist_ok=True)
src_sha = sha(CPIO)
lst = subprocess.run(['cpio', '-it'], stdin=open(CPIO, 'rb'),
                     capture_output=True)
members = [x for x in lst.stdout.decode('utf-8', 'replace').split('\n') if x]
d = tempfile.mkdtemp(prefix='b60_w10a_ir_')
try:
    with open(CPIO, 'rb') as f:
        subprocess.run(['cpio', '-idm', '--quiet'], cwd=d, stdin=f, check=True)
    got = {}
    for rel in WANT:
        p = os.path.join(d, rel)
        got[rel] = sha(p) if os.path.exists(p) else 'MISSING'
finally:
    shutil.rmtree(d, ignore_errors=True)

res = {
    'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'initrd': CPIO,
    'initrd_sha256': src_sha,
    'initrd_sha_expected':
        '4c02788a85a5a88c219fc04fca339c29902bbc5f9fd10c5bc6fbb935e4f731bc',
    'cpio_index_members': len(members),
    'extracted_members': len([m for m in members if m != 'TRAILER!!!']),
    'members': {k: {'got': v, 'expected': WANT[k], 'ok': v == WANT[k]}
                for k, v in got.items()},
    'all_ok': src_sha ==
        '4c02788a85a5a88c219fc04fca339c29902bbc5f9fd10c5bc6fbb935e4f731bc'
        and all(v == WANT[k] for k, v in got.items()),
}
json.dump(res, open(OUT + '/w10a_initrd_members.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
print('VERIFY_INITRD', 'PASS' if res['all_ok'] else 'FAIL')
raise SystemExit(0 if res['all_ok'] else 1)
