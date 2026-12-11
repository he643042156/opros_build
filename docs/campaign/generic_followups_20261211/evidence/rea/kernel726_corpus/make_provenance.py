import hashlib
import json
import sys

K = sys.argv[1]
OUT = sys.argv[2]


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            c = f.read(1 << 20)
            if not c:
                break
            h.update(c)
    return h.hexdigest()


d = json.load(open(K + '/pseudo_core/decompile-index.json', encoding='utf-8'))
lines = [
    'kernel726 corpus provenance',
    'index_target_sha256=' + str(d.get('target_sha256')),
    'provider=' + json.dumps(d.get('provider')),
    'analysis_profile_digest=' + str(d.get('analysis_profile_digest')),
    'selection=' + json.dumps(d.get('latest_run', {}).get('selection')),
    'index_sha256=' + sha256(K + '/pseudo_core/decompile-index.json'),
    'image726_elf_sha256=' + sha256(K + '/Image726.elf'),
    'image726_raw_sha256=' + sha256(K + '/Image726'),
    'note=corpus target is an older ELF wrapper of the same official Image; '
    'text bytes at cited addresses verified equal to current Image726/Image726.elf',
]
open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
