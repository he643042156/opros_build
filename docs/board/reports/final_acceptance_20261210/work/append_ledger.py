import json
import hashlib
import os

ROOT = '/home/free/xg-040g-md/fwdfast_rea'
WORK = ROOT + '/work/cli_test_726/results.jsonl'
GIT = ROOT + '/git/opros_build/docs/campaign/ledger/results.jsonl'
T = '2026-12-10 20:20:00'

E = 'final_acceptance_20261210_work/'

rows = [
    {
        'id': 'XG040G-FINALACC-G01',
        'path': '/interface eoip/gre/ipip official CLI add/set/remove (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('Board official CLI: eoip/gre/ipip add OK; MTUs 1458/1476/1480; gre set mtu=1400 -> '
                 'actual-mtu=1400 after 3s event settle (kernel sysfs 1400 immediately); remove clean; '
                 'dmesg 0 crash; write-sect 0. Closes PENDING-CREDENTIALS business gate of '
                 'XG040G-GAPFIX-CAMPAIGN (G01) and XG040G-GAPFIX-BOOT75 CLI part. Evidence '
                 + E + 'transcripts/G01_tunnels_final.txt.'),
        'failures': [], 'ops': 7, 'time': T, 'diag_absent': [], 'soft': [],
        'cleanup': 'test tunnels removed'
    },
    {
        'id': 'XG040G-FINALACC-G34',
        'path': '/queue type pcq/sfq/red official CLI (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('pcq (pcq-rate=1M pcq-limit=50), sfq (sfq-perturb=5), red (all five thresholds) added, '
                 'printed with full option echo, removed; sch_pcq/sch_sfq/sch_red Live; write-sect 0. '
                 'Closes G03/G04 CLI business gate of XG040G-GAPFIX-CAMPAIGN. Evidence '
                 + E + 'transcripts/G34_queues.txt.'),
        'failures': [], 'ops': 6, 'time': T, 'diag_absent': [], 'soft': [],
        'cleanup': 'queue types removed'
    },
    {
        'id': 'XG040G-FINALACC-G15',
        'path': '/ip firewall service-port + real FTP helper flow (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('service-port entries correct (ftp 21, tftp 69, irc 6667, h323, sip 5060/5061, pptp, '
                 'rtsp 554 default-disabled). Real FTP control flow: first attempt had no conntrack '
                 '(board cmdline lacks nf_conntrack.enable_hooks=1); after official CLI conntrack-enabling '
                 'rule (connection-bytes) active-ipv4=yes, /proc/net/nf_conntrack_expect showed 1 ftp '
                 'expectation and 0 after close -> R-HLP auto-attach proven end-to-end. Platform finding: '
                 'add nf_conntrack.enable_hooks=1 to next FIT bootargs (Boot #76 P0). Closes G15 CLI gate of '
                 'XG040G-GAPFIX-CAMPAIGN. Evidence ' + E + 'transcripts/G15_ftp_flow2.txt, G15_serviceports.txt.'),
        'failures': [], 'ops': 5, 'time': T, 'diag_absent': [],
        'soft': ['nf_conntrack.enable_hooks=1 missing from board bootargs (Boot #76 P0)'],
        'cleanup': 'temp rule removed; expectations 0'
    },
    {
        'id': 'XG040G-FINALACC-G02G10',
        'path': '/ip firewall layer7-protocol + application-mark rules (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('layer7 object+rule accepted and valid; application-mark=0 accepted/valid; nonzero marks '
                 '(7/32767/4294967295) INVALID due to empty official application DB (net string "bad '
                 'application mark"); all objects removed; /dev/appmark present; xt matches registered. '
                 'Config-level PASS per task gate; appmark data path deferred to Boot #76. Closes G02/G10 '
                 'CLI gate. Evidence ' + E + 'transcripts/G02_G10_l7_appmark.txt, G02c_appmark_values.txt.'),
        'failures': [], 'ops': 6, 'time': T, 'diag_absent': [],
        'soft': ['application-mark nonzero invalid with empty app DB; data path Boot #76'],
        'cleanup': 'rules and l7 object removed'
    },
    {
        'id': 'XG040G-FINALACC-G06G14',
        'path': 'NAT redirect/netmap/same + filter tarpit/connbytes/random/content/tls-host (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('All 8 rules accepted, printed and removed via official CLI. Official syntax constraints '
                 'confirmed: random is integer percent; tls-host requires protocol=tcp. INVALID flags on '
                 'several rules depend on conntrack activation order in the bootargs-deficient boot state; '
                 're-verify on Boot #76, REA if persistent. Config-level PASS per task gate; data path not '
                 'claimed on this boot. Evidence ' + E + 'transcripts/G06_G14_targets_matches.txt, '
                 'GNF_validity_probes.txt, GNF_validity_probe2.txt.'),
        'failures': [], 'ops': 8, 'time': T, 'diag_absent': [],
        'soft': ['INVALID flags state-dependent; data path deferred to Boot #76'],
        'cleanup': 'all rules removed'
    },
    {
        'id': 'XG040G-FINALACC-G16',
        'path': '/interface pptp-client official CLI add/print/remove (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('pptp-client add with disabled=yes accepted; print detail shows connect-to/user/profile; '
                 'remove clean; /dev/pptp and /dev/sstp present; pptp/sstp/ppp_generic Live; write-sect 0. '
                 'Closes G16 CLI gate. Evidence ' + E + 'transcripts/G16_pptp.txt.'),
        'failures': [], 'ops': 3, 'time': T, 'diag_absent': [], 'soft': [],
        'cleanup': 'pptp-client removed'
    },
    {
        'id': 'XG040G-FINALACC-PONCLI',
        'path': '/interface ethernet pon mode|omci|oam|status CLI + set/restore + config negative (board Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('Official pon print detail OK; four submenus print/detail/value-list OK; status 30 fields '
                 'read; mode/omci/oam SETs verified by CLI and /ram/pon.conf (mode xgpon->epon-1g->xgpon, '
                 'des 1->0->1, operator-id 123->456->123, oam ctc->ieee->ctc); 8 provider pond restarts; '
                 'pon.conf restored byte-identical (sha 0083f4f2...); pon config returns "bad command name '
                 'config". Closes CLI parts of XG040G-PON-WINBOXCLI-001/EXTRAS-001/MENU-*; WinBox visual '
                 'parts closed-by-user. Evidence ' + E + 'transcripts/PON_cli_read.txt, PON_cli_set.txt.'),
        'failures': [], 'ops': 12, 'time': T, 'diag_absent': [], 'soft': [],
        'cleanup': 'pon.conf restored byte-identical; write-sect 0'
    },
    {
        'id': 'XG040G-FINALACC-WINBOX',
        'path': 'WinBox visual PENDING-USER rows (PON tab, extra tabs, Apply, pagefix)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('Closed-by-user-acceptance: user verdict 2026-12-10 "winbox验收Ok". Independent side '
                 'evidence: user WinBox Apply values (disable_enhanced_security=1, operator_id=123) read back '
                 'via official PON CLI and reproduced/restored by CLI SET round-trip through the same '
                 '/ram/pon.conf object path. LED physical binding (PHASEB row) remains user-visual '
                 'PENDING-USER. Evidence ' + E + 'transcripts/PON_cli_read.txt, PON_cli_set.txt.'),
        'failures': [], 'ops': 0, 'time': T, 'diag_absent': [],
        'soft': ['LED physical binding remains user-visual'], 'cleanup': 'n/a'
    },
    {
        'id': 'XG040G-FINALACC-IGMP',
        'path': 'IGMP 0x73 board B2-B5 real-IGMP closure attempt (Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PARTIAL',
        'note': ('B1 PASS (bridge2 Live, br_igmp symbols, kprobes registered, official /nova/bin/bridge2 daemon '
                 'started with br-igmp). B2-B4 BLOCKED-BY-ENVIRONMENT: free ports (ether2/ether3/lan2/lan3) are '
                 'not on ax3lab L2 - 100 broadcast + 100 multicast burst produced zero eth3 RX delta and zero '
                 'br_multicast_rcv hits; only same-L2 port is management lan4 (never bridge). B5 PASS-negative: '
                 'no false br_igmp_notify/br_igmp_add while bridge up. Bridge/port removed, no residue. '
                 'Re-run criteria ready; needs IGMP source wired to a free port. Updates XG040G-BR-IGMP-001. '
                 'Evidence ' + E + 'transcripts/IGMP_b2b5.txt, L2_broadcast_vs_multicast.txt.'),
        'failures': [], 'ops': 4, 'time': T, 'diag_absent': [],
        'soft': ['B2-B5 blocked-by-environment: no free port on ax3lab L2'],
        'cleanup': 'bridge and port removed'
    },
    {
        'id': 'XG040G-FINALACC-GATES',
        'path': 'final cleanup gates: export diff / write-sect / management / credentials (Boot #75)',
        'action': 'IT', 'applicability': 'Y', 'status': 'PASS',
        'note': ('Residue scan empty (interfaces/bridges/ports/addresses/filter/nat/l7/queue-type/pptp/mdb); '
                 'export config body diff 0 (full-byte diff limited to RouterOS timestamp header line); '
                 'write-sect 0/0 at start and end; management ping 3/3 and SSH alive; lan4 never in a bridge; '
                 '0 Oops/BUG/panic (single grep hit was boot string "printk: debug:"); /ros/ram/pon.conf restored; '
                 'structural credential scan 0 leaks (0 env copies, 0 full-env content). Evidence '
                 + E + 'transcripts/cleanup_final_scan.txt, exports/export_body_diff_proof.txt, '
                 'misc/credential_scan_result.txt.'),
        'failures': [], 'ops': 4, 'time': T, 'diag_absent': [],
        'soft': ['export full-byte diff limited to RouterOS-generated timestamp header'],
        'cleanup': 'empty'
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
        os.path.basename(os.path.dirname(path)) + '/' + os.path.basename(path),
        len(rows_existing), len(new), len(rows_existing) + len(new), h))
