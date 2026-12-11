import glob
import json
import os
import sys

D = sys.argv[1]
OUT = sys.argv[2]
rows = []
for f in sorted(glob.glob(os.path.join(D, '*.json'))):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        rows.append([os.path.basename(f), 'INVALID_JSON', str(e)[:80], '', ''])
        continue
    eid = d.get('evidence_id')
    if not eid:
        err = d.get('error') or d.get('code') or 'no_evidence_id'
        rows.append([os.path.basename(f), 'NO_EVIDENCE', str(err)[:120], '', ''])
        continue
    op = str(d.get('operation') or '')
    params = d.get('parameters') or {}
    subj = (d.get('subject') or {}).get('name') or ''
    proc = ''
    if isinstance(params, dict):
        proc = params.get('procedure') or params.get('pattern') or ''
    rows.append([os.path.basename(f), eid, op, str(proc), subj])

with open(OUT, 'w', encoding='utf-8', newline='\n') as w:
    w.write('file\tevidence_id\toperation\tprocedure_or_pattern\tsubject\n')
    for r in rows:
        w.write('\t'.join(r) + '\n')
print('wrote', OUT, len(rows), 'rows')
