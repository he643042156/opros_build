#!/usr/bin/env python3
"""Boot #59 ledger appender: results.jsonl (latest-by-id, append-only) + board ledger."""
import argparse
import hashlib
import json
import os
import shutil
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board59_pon_20261207'
RESULTS = ('/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/'
           'results.jsonl')
BOARD_LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/'
                'board/BOARD_BOOT_LEDGER.md')
OUT = B + '/90_ledger'
os.makedirs(OUT, exist_ok=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument('--row', required=True)
ap.add_argument('--md', required=True)
ap.add_argument('--ts', default='')
a = ap.parse_args()

row = json.load(open(a.row, encoding='utf-8'))
md = open(a.md, encoding='utf-8').read()
line = json.dumps(row, ensure_ascii=False, separators=(',', ':'))

# ---- results.jsonl ----
before_sha = sha(RESULTS)
with open(RESULTS, 'rb') as f:
    data = f.read()
n_before = data.count(b'\n')
if data and not data.endswith(b'\n'):
    data += b'\n'
with open(RESULTS, 'ab') as f:
    f.write((line + '\n').encode('utf-8'))
after_sha = sha(RESULTS)
with open(RESULTS, 'rb') as f:
    n_after = f.read().count(b'\n')
log = ['results_jsonl_append',
       'time=%s' % (a.ts or time.strftime('%Y-%m-%d %H:%M:%S')),
       'before_lines=%d before_sha=%s' % (n_before, before_sha),
       'after_lines=%d after_sha=%s' % (n_after, after_sha),
       'row=' + line]
open(os.path.join(OUT, 'results_jsonl_append.log'), 'w',
     encoding='utf-8').write('\n'.join(log) + '\n')
print('RESULTS %d->%d %s->%s' % (n_before, n_after, before_sha[:16],
                                 after_sha[:16]))

# ---- board ledger ----
led_before_sha = sha(BOARD_LEDGER)
led_before_size = os.path.getsize(BOARD_LEDGER)
txt = open(BOARD_LEDGER, encoding='utf-8').read()
if '## Boot #59' in txt:
    raise SystemExit('Boot #59 already present in board ledger; refusing dup')
if not txt.endswith('\n'):
    txt += '\n'
txt += '\n' + md.rstrip('\n') + '\n'
open(BOARD_LEDGER, 'w', encoding='utf-8').write(txt)
led_after_sha = sha(BOARD_LEDGER)
with open(os.path.join(OUT, 'board_ledger_append.log'), 'w',
          encoding='utf-8') as f:
    f.write('board_ledger_append\n')
    f.write('path=%s\n' % BOARD_LEDGER)
    f.write('before_sha=%s after_sha=%s\n' % (led_before_sha, led_after_sha))
    f.write('bytes_added=%d\n' %
            (os.path.getsize(BOARD_LEDGER) - led_before_size))
print('BOARD_LEDGER %s->%s' % (led_before_sha[:16], led_after_sha[:16]))
