import json
import hashlib
import os

ROOT = '/home/free/xg-040g-md/fwdfast_rea'
WORK = ROOT + '/work/cli_test_726/results.jsonl'
GIT = ROOT + '/git/opros_build/docs/campaign/ledger/results.jsonl'
T = '2026-12-10 20:35:00'
E = 'final_acceptance_20261210_work/'

rows = [
    {
        'id': 'XG040G-FINALACC-MEMLEAK',
        'path': 'kernel slab (SUnreclaim) leak during Boot #75 acceptance; cleared by RAM-only Boot #76',
        'action': 'IT', 'applicability': 'Y', 'status': 'PARTIAL',
        'note': ('During the FINAL-ACC wave the kernel unreclaimable slab grew to SUnreclaim=248,944 kB; '
                 'MemAvailable fell to 6,512 kB and kept rising +628 kB/60 s (~10.5 kB/s) while idle. '
                 '/proc/slabinfo and /sys/kernel/slab/*/objects are unavailable (kernel config) so per-cache '
                 'attribution is impossible; dmesg shows no OOM/crash. Strongest hypothesis: vendor traffic_gen '
                 'per-netdev/per-CPU allocations retained after unregister (traffic_gen loaded at first '
                 'tunnel/export activity; ~10-12 temporary tunnel netdev register/unregister seen; bridge br0 '
                 'unregister too); 13 pond restarts secondary. Mitigated per S-6 with RAM-only Boot #76 (same FIT): '
                 'MemAvailable 219,524 kB, SUnreclaim 41,552 kB. Root cause to be confirmed next wave (REA + '
                 'fresh-boot single-device differential; memory gate before board tunnel/bridge cycles). Evidence '
                 + E + 'misc/kernel_slab_leak_evidence.txt, ' + E + 'transcripts/BOOT76_verify.txt.'),
        'failures': [], 'ops': 0, 'time': T, 'diag_absent': [],
        'soft': ['root cause unconfirmed: traffic_gen hypothesis; reproduce with REA/QEMU/board differential'],
        'cleanup': 'RAM-only Boot #76; board RUNNING Boot #76'
    },
    {
        'id': 'XG040G-FINALACC-BOOT76',
        'path': 'RAM-only Boot #76 (same FIT 0d564a52; emergency slab-leak-clear reboot)',
        'action': 'D', 'applicability': 'Y', 'status': 'PASS',
        'note': ('xg_boot.sh PASS: FIT 0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e, '
                 'serial 78,734 B sha256 06bf1325abf92247b1b5b1b763194178cc1071537f7b6d6a974821a1f35a7661, '
                 'banner #150, guest modules=64, dmesg_crash=0, PON provider/bound/pond/OMCI=1, ping 3/3, '
                 'TCP8291 OPEN; ledger after sha256 5583cf781bebc5ef5c427da3f28e3f2eb8017011751cce645ddb54e805880162. '
                 'Post-boot CLI/dbgsh: write-sect 0/0, free-memory 219.5 MiB, MemAvailable=219,524 kB, Slab=45,356 kB, '
                 'SUnreclaim=41,552 kB, modules=64, no bridge/tst residue, ping 3/3; cmdline still lacks '
                 'nf_conntrack.enable_hooks=1 (fix deferred to next FIT); /ros/ram/pon.conf is boot seed sha '
                 'a91755bb... (Boot #75 runtime user WinBox values discarded by design). Board RUNNING Boot #76. '
                 'Evidence ' + E + 'boot76/, ' + E + 'transcripts/BOOT76_verify.txt.'),
        'failures': [], 'ops': 64, 'time': T, 'diag_absent': [], 'soft': [],
        'cleanup': 'board left RUNNING (RAM-only)'
    },
]

for path in (WORK, GIT):
    rows_existing = [json.loads(l) for l in open(path) if l.strip()]
    ids = {r['id'] for r in rows_existing}
    new = [r for r in rows if r['id'] not in ids]
    with open(path, 'a') as f:
        for r in new:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    print('%s: before=%d appended=%d after=%d sha256=%s' % (
        path, len(rows_existing), len(new), len(rows_existing) + len(new), h))
