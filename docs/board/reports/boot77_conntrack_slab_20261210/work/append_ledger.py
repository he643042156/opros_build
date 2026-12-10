import json, hashlib
ROOT = "/home/free/xg-040g-md/fwdfast_rea"
WORK = ROOT + "/work/cli_test_726/results.jsonl"
GIT = ROOT + "/git/opros_build/docs/campaign/ledger/results.jsonl"
T = "2026-12-10 21:55:00"
E = "boot77_conntrack_slab_20261210_work/"

rows = [
    {
        "id": "XG040G-BOOT77-P01",
        "path": "/ip firewall connection tracking boot-active + zero-rule FTP helper (board Boot #77)",
        "action": "IT", "applicability": "Y", "status": "PASS",
        "note": ("REA verdict on official 7.26beta7 vmlinux (Image726.elf sha256 2c79f464...): the nf_conntrack.enable_hooks "
                 "module parameter exists in the official kernel (strings 0x856da8/0x928f8d/0x928fb5, same bool type and "
                 "Always enable conntrack hooks description), its .data default is 0xa0eba4 = 0x00 (false), "
                 "nf_conntrack_pernet_init FUN_00667584 registers NFPROTO_INET hooks only when DAT_00a0eba4&1, and the "
                 "standalone init FUN_0072171c contains no unconditional nf_ct_netns_get. The acceptance premise that the "
                 "official 5.6.3 conntrack is always-on at boot is therefore corrected: the official model is consumer-"
                 "driven. Chosen official-parity system fix: the official kernel built-in module parameter "
                 "nf_conntrack.enable_hooks=1 via transient bootargs (zero kernel change, RAM-only, fully reversible; "
                 "bootargs_boot77.txt 921 B file / 920 B line, sha256 c56d42dd.../7c947e3b...). Boot #77 verified with zero "
                 "firewall rules: cmdline carries the parameter; nf_conntrack_count 38-40 and /proc/net/nf_conntrack 18-24 "
                 "entries; a real FTP control flow immediately produced 1 ftp expectation in /proc/net/nf_conntrack_expect "
                 "and expect_create=1 (R-HLP auto-attach); write-sect 0/0; 64 modules; 0 crash. IMPORTANT semantic "
                 "correction: the RouterOS CLI still reports active-ipv4:no and service-port flags I because those reflect "
                 "official net config-side conntrack state, not the kernel hook state. Evidence: " + E +
                 "transcripts/BOOT77_verify.txt, BOOT77_conntrack_ftp.txt; rea/search_enable_hooks.json, "
                 "read_bytes_a0eba4.json, decomp_pernet_init.json, decomp_standalone_init.json."),
        "failures": [], "ops": 8, "time": T, "diag_absent": [],
        "soft": ["official binary default enable_hooks=0; the bootarg is a deliberate system-level enablement per the acceptance requirement",
                 "RouterOS active-ipv4/service-port I flags remain config-side state even with kernel hooks active"],
        "cleanup": "verification used zero firewall rules; no test objects"
    },
    {
        "id": "XG040G-BOOT77-P02",
        "path": "P0-2 kernel slab differential + traffic_gen skb_bin root cause (Boot #78/#79)",
        "action": "IT", "applicability": "Y", "status": "PASS",
        "note": ("Root cause found and proven. The ported traffic_gen calls skb_bin_request(TG_NAME, 65536) unconditionally "
                 "in tg_init; this raises the global packet_hook skb_bin max frame length from 2112 to 65920 B (128 KiB "
                 "kmalloc class). The en7581_fp QDMA RX refill then replaces RX ring buffers with 128 KiB allocations as "
                 "packets arrive: ring0 (1024 descriptors) alone costs ~1024 x 126 KiB = 129 MiB of unreclaimable slab, and "
                 "all 2400 RX descriptors worst-case ~302 MiB (OOM risk on the 512 MB board). Official traffic_gen.ko "
                 "(sha256 432fc542...) init_module 0x1024f8 has NO skb_bin_request; REA of 0x101430 shows the vendor grows "
                 "bins only in the stream-config path, under rtnl_lock, only when the configured frame size grows, with "
                 "skb_bin_release first. Controlled causality on a clean boot (TG not loaded): one /export loaded "
                 "traffic_gen (dmesg 574.57 s skb_bin 65920 + traffic_gen loaded; /export itself writes an error line for "
                 "/tool/traffic-generator timeout) and SUnreclaim went 44,824 -> 181,372 kB (+136.5 MB plateau, matching "
                 "Boot #78 +132.7 MB). Family differential on Boot #79 with traffic_gen never loaded: idle drift 9.5 KB/s; "
                 "bridge, eoip/gre/ipip tunnels, pcq/sfq/red, pptp-client and firewall rule families all cleaned and each "
                 "net delta after drift subtraction <= 0.4 MB -> none of the five acceptance families leaks. Fix proposal "
                 "(S-1, NOT implemented in this wave): remove the unconditional request and implement the official on-demand "
                 "rtnl-protected grow/release path; residual fidelity gap (packet_hook skb_bin_release is a no-op vs the "
                 "vendor drain) documented for a follow-up. Memory gate for board tests: stop at SUnreclaim delta > 32 MB or "
                 "MemAvailable < 96 MB; after any traffic_gen load expect +129 MB/ring0 and gate at MemAvailable < 160 MB. "
                 "Evidence: " + E + "misc/slab_samples.tsv, misc/export_trigger_boot79.txt, "
                 "misc/boot78_traffic_gen_load_evidence.txt, transcripts/BOOT77_slab_diff.txt, "
                 "rea/official_traffic_gen_init_0x1024f8.c, rea/official_traffic_gen_ioctl_0x101430.c."),
        "failures": [], "ops": 20, "time": T, "diag_absent": [],
        "soft": ["root cause is a port deviation from the official binary; the S-1 fix is proposed only, implementation awaits a later ruling",
                 "residual idle drift ~9.5 KB/s remains above zero but is 2 orders of magnitude below the traffic_gen mechanism"],
        "cleanup": "all family test objects removed; export body diff 0"
    },
    {
        "id": "XG040G-BOOT77-GATES",
        "path": "Boot #79 cleanup/terminal gates: export diff / write-sect / residue / management; terminal Boot #80",
        "action": "IT", "applicability": "Y", "status": "PASS",
        "note": ("Boot #79 cleanup: residue scan empty (interfaces/bridge/queue/firewall/pptp); export config body diff 0 "
                 "(before/after 26 lines 803 B each, bodies 758 B byte-identical; sha before 4fb01f53..., after 4debcfd0...); "
                 "write-sect 0/0; management ping 3/3; 0 crash (the single grep hit is the boot line printk: debug: "
                 "false positive). Terminal Boot #80 RAM-only clean reboot (same FIT/bootargs) PASS: MemAvailable 219,820 kB, "
                 "SUnreclaim 41,388 kB, 64 modules, traffic_gen not loaded, cmdline enable_hooks=1, nf_conntrack_count 35, "
                 "write-sect 0/0, CRASH_REAL 0, ping 3/3. Evidence: " + E + "transcripts/BOOT77_cleanup.txt, "
                 "BOOT80_terminal.txt, exports/, board ledger Boot #77-#80."),
        "failures": [], "ops": 6, "time": T, "diag_absent": [],
        "soft": ["export full-byte diff limited to the RouterOS-generated timestamp header"],
        "cleanup": "empty; terminal RUNNING Boot #80"
    },
]

for path in (WORK, GIT):
    rows_existing = [json.loads(l) for l in open(path) if l.strip()]
    ids = {r["id"] for r in rows_existing}
    new = [r for r in rows if r["id"] not in ids]
    with open(path, "a") as f:
        for r in new:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("%s: before=%d appended=%d after=%d sha256=%s" % (path, len(rows_existing), len(new), len(rows_existing)+len(new), h))
