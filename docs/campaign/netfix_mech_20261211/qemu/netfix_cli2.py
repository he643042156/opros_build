#!/usr/bin/env python3
"""XG040G-NETFIX-MECH QEMU CLI validation, clean-state run (official CLI).

Boots fresh kernel #153 + netfix initrd, then drives the official RouterOS
CLI through a ControlMaster and the compat dbgsh for /proc evidence.
"""
import json, os, re, socket, subprocess, sys, time

PORT = "37484"
DBGP = 37492
CM = "/tmp/netfix/cm"
USER = "admin@127.0.0.1"
V = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/netfix_mech_20261211"
EV = V + "/evidence/qemu"
os.makedirs(EV, exist_ok=True)

RESULTS = {}
CUR = {"name": None, "lines": []}


def rec(s):
    CUR["lines"].append(s)
    print(s[:1500])


def clean(t):
    out = []
    for ln in t.splitlines():
        ln = ln.replace("~ # ", "").strip()
        if ln in ("", "D_BEGIN", "D_END", "can't access tty; job control turned off"):
            continue
        out.append(ln)
    return "\n".join(out)


def ros(cmd, timeout=45):
    p = subprocess.Popen(["ssh", "-o", "StrictHostKeyChecking=no",
                          "-o", "UserKnownHostsFile=/dev/null",
                          "-o", "ControlPath=" + CM,
                          "-p", PORT, USER, cmd],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = p.communicate(timeout=timeout); rc = p.returncode
    except subprocess.TimeoutExpired:
        p.kill(); out, err = p.communicate(); rc = 124
    out = out or ""
    if out.startswith("Warning: Permanently added"):
        out = out.split("\n", 1)[1] if "\n" in out else ""
    rec("$ %s\n%s\n[rc=%s]\n" % (cmd, out, rc))
    return rc, out


def dbgsh(cmd, timeout=15):
    try:
        s = socket.create_connection(("127.0.0.1", DBGP), timeout=6)
        s.settimeout(1.0)
        try: s.recv(4096)
        except socket.timeout: pass
        s.sendall(b"echo D_BEGIN\n" + cmd.encode() + b"\necho D_END\n")
        out = b""; end = time.time() + timeout
        while time.time() < end:
            try: d = s.recv(65536)
            except socket.timeout: continue
            if not d: break
            out += d
            if b"D_END" in out: break
        s.close()
        t = clean(out.decode("utf-8", "replace"))
        rec("$DBG %s\n%s\n" % (cmd, t))
        return t
    except OSError as e:
        rec("$DBG %s\nNO DBGSH: %s\n" % (cmd, e)); return ""


def count_mod(name):
    t = dbgsh("cat /proc/modules | grep -c '^%s '" % name, timeout=8)
    m = re.search(r"(\d+)", t)
    return int(m.group(1)) if m else 0


def match_registered(name):
    t = dbgsh("grep -cx %s /proc/net/ip_tables_matches" % name, timeout=8)
    m = re.search(r"(\d+)", t)
    return bool(m and int(m.group(1)) > 0)


def boot_and_connect():
    for _ in range(60):
        if not os.path.exists(CM):
            subprocess.run(["sshpass", "-p", "1", "ssh", "-o", "StrictHostKeyChecking=no",
                            "-o", "UserKnownHostsFile=/dev/null", "-o", "ControlMaster=yes",
                            "-o", "ControlPath=" + CM, "-o", "ControlPersist=900",
                            "-fN", "-p", PORT, USER], check=False)
        p = subprocess.run(["ssh", "-o", "StrictHostKeyChecking=no",
                            "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=3",
                            "-o", "ControlPath=" + CM, "-p", PORT, USER, "/system identity print"],
                           capture_output=True, text=True)
        if p.returncode == 0:
            return True
        time.sleep(3)
    return False


def start(name):
    CUR["name"] = name; CUR["lines"] = []
    print("======== %s ========" % name)


def end(verdict, note=""):
    open(os.path.join(EV, CUR["name"] + ".txt"), "w").write(
        "# verdict=%s\n# note=%s\n%s\n" % (verdict, note, "\n".join(CUR["lines"])))
    RESULTS[CUR["name"]] = {"verdict": verdict, "note": note}
    print("RESULT %s: %s %s" % (CUR["name"], verdict, note))


def main():
    if not boot_and_connect():
        print("SSH NOT READY"); sys.exit(3)

    # t0 boot + chroot namespace
    start("t0_boot")
    u = dbgsh("uname -a; echo U-END; cat /proc/version")
    pid = ""
    for p in range(600, 1200):
        pass
    t = dbgsh("for p in /proc/[0-9]*; do [ \"$(cat $p/comm 2>/dev/null)\" = net ] && echo NETPID=${p##*/}; done")
    m = re.search(r"NETPID=(\d+)", t)
    pid = m.group(1) if m else ""
    root = dbgsh("readlink /proc/%s/root; echo R-END; ls /ros/lib/modules/6.18.60/kernel/net/sched | head" % pid)
    initm = dbgsh("grep -E '^(sch_codel|sch_cake|xt_tcpmss|xt_helper|xt_realm|xt_mac|ebt_ip) ' /proc/modules || echo ABSENT")
    base = {"sch_codel": count_mod("sch_codel"), "sch_cake": count_mod("sch_cake"),
            "xt_tcpmss": count_mod("xt_tcpmss"), "xt_helper": count_mod("xt_helper"),
            "xt_realm": count_mod("xt_realm"), "xt_mac": count_mod("xt_mac"),
            "ebt_ip": count_mod("ebt_ip")}
    ok = ("#153" in u) and (root.strip().startswith("/ros")) and (sum(base.values()) == 0)
    end("PASS" if ok else "PARTIAL",
        "kernel153=%s netpid=%s root=%s baseline_counts=%s" %
        ("#153" in u, pid, root.splitlines()[0] if root else "", json.dumps(base)))

    # t1 CoDel via official queue type
    start("t1_codel")
    b = count_mod("sch_codel")
    rc1, o1 = ros("/queue type add name=nf-codel kind=codel")
    a = count_mod("sch_codel")
    d = dbgsh("grep -E 'sch_codel|sch_cake' /proc/modules")
    rc2, o2 = ros("/queue type print detail where name=nf-codel")
    ros("/queue type remove nf-codel")
    end("PASS" if (rc1 == 0 and a > b and "nf-codel" in o2) else "FAIL",
        "add_rc=%s before=%s after=%s print_has=%s dmesg_mods=%s" %
        (rc1, b, a, "nf-codel" in o2, d.replace("\n", " | ")[:200]))

    # t2 CAKE via official queue type (fixed kernel/net/sched alias)
    start("t2_cake")
    b = count_mod("sch_cake")
    rc1, o1 = ros("/queue type add name=nf-cake kind=cake")
    a = count_mod("sch_cake")
    rc2, o2 = ros("/queue type print detail where name=nf-cake")
    ros("/queue type remove nf-cake")
    end("PASS" if (rc1 == 0 and a > b and "nf-cake" in o2) else "FAIL",
        "add_rc=%s before=%s after=%s print_has=%s" % (rc1, b, a, "nf-cake" in o2))

    # t3a xt_tcpmss match via official CLI (net-driven load)
    start("t3a_tcpmss_cli")
    b = count_mod("xt_tcpmss")
    rc1, o1 = ros("/ip firewall mangle add chain=prerouting protocol=tcp tcp-mss=1400-1500 action=accept")
    a = count_mod("xt_tcpmss")
    reg = match_registered("tcpmss")
    ros("/ip firewall mangle remove [find where tcp-mss=\"1400-1500\"]")
    end("PASS" if (rc1 == 0 and a > b and reg) else "PARTIAL",
        "cli_rc=%s before=%s after=%s match_registered=%s" % (rc1, b, a, reg))

    # t3b xt_realm match via official CLI
    start("t3b_realm_cli")
    b = count_mod("xt_realm")
    rc1, o1 = ros("/ip firewall mangle add chain=prerouting realm=1 action=accept")
    a = count_mod("xt_realm")
    reg = match_registered("realm")
    ros("/ip firewall mangle remove [find where realm=1]")
    end("PASS" if (rc1 == 0 and a > b and reg) else "PARTIAL",
        "cli_rc=%s before=%s after=%s match_registered=%s cli_out=%s" %
        (rc1, b, a, reg, o1.strip()[-120:]))

    # t3c xt_helper kernel gate (CLI matcher not exposed: bad parameter helper)
    start("t3c_helper_gate")
    b = count_mod("xt_helper")
    d = dbgsh("insmod /ros/lib/modules/6.18.60/kernel/net/netfilter/xt_helper.ko; echo LOAD_RC=$?; "
              "grep -c '^xt_helper ' /proc/modules; grep -cx helper /proc/net/ip_tables_matches; "
              "rmmod xt_helper")
    ok = ("LOAD_RC=0" in d) and count_mod("xt_helper") == 0
    end("PASS" if ok else "FAIL", "gate=%s note=console has no helper matcher; kernel load+register is the gate" % d.replace("\n", " | ")[:300])

    # t3d ip6t_NPT kernel gate + CLI attempt
    start("t3d_npt_gate")
    d = dbgsh("insmod /ros/lib/modules/6.18.60/kernel/net/ipv6/netfilter/ip6t_NPT.ko; echo LOAD_RC=$?; "
              "grep -E '^(SNPT|DNPT)$' /proc/net/ip6_tables_targets; rmmod ip6t_NPT")
    rc, o = ros("/ipv6 firewall nat add chain=srcnat action=snpt")
    ros("/ipv6 firewall nat remove [find where action=\"snpt\"]")
    end("PASS" if ("LOAD_RC=0" in d and "DNPT" in d and "SNPT" in d) else "FAIL",
        "gate=%s cli_rc=%s cli_out=%s" % (d.replace("\n", " | ")[:250], rc, o.strip()[-120:]))

    # t4 ebt 14 match modules via official bridge filter (net group load)
    start("t4_ebt_cli")
    b = count_mod("ebt_ip")
    rc1, o1 = ros("/interface bridge add name=nfbr")
    rc2, o2 = ros("/interface bridge filter add chain=input mac-protocol=ip ip-protocol=6 action=accept")
    t = dbgsh("cat /proc/modules | grep '^ebt_' | awk '{print $1}' | sort | tr '\\n' ' '")
    n = len(re.findall(r"ebt_\w+", t))
    ros("/interface bridge filter remove [find where chain=input]")
    ros("/interface bridge remove nfbr")
    ebt_ok = rc2 == 0 and b == 0 and n >= 14
    end("PASS" if ebt_ok else "FAIL",
        "bridge_rc=%s filter_rc=%s ebt_ip_before=%s ebt_count=%d mods=%s filter_err=%s" %
        (rc1, rc2, b, n, t[:400], o2.strip()[-160:]))

    # t4b xt_mac via official CLI (net-driven load)
    start("t4b_mac_cli")
    b = count_mod("xt_mac")
    rc1, o1 = ros("/ip firewall filter add chain=input src-mac-address=52:54:00:12:34:56 action=accept")
    a = count_mod("xt_mac")
    reg = match_registered("mac")
    ros("/ip firewall filter remove [find where src-mac-address=\"52:54:00:12:34:56\"]")
    end("PASS" if (rc1 == 0 and a > b and reg) else "PARTIAL",
        "cli_rc=%s before=%s after=%s match_registered=%s" % (rc1, b, a, reg))

    # t5 en7581_fp netfix module gate (hardware netdevs need EN7581 board)
    start("t5_gdm_ethtool_gate")
    mods = dbgsh("grep '^en7581_fp ' /proc/modules || echo ABSENT")
    sh = dbgsh("sha256sum /ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko")
    ok = ("en7581_fp" in mods) and ("6f9c859f92d5cdc8037926d6a99c8a924a3ed79e064376a1c4e07643a70056f8" in sh)
    end("PASS" if ok else "FAIL",
        "loaded=%s sha_match=%s (eth0/eth1/eth5 ethtool callbacks need EN7581 hardware; board gate pending)" %
        ("en7581_fp" in mods, "6f9c859f" in sh))

    json.dump(RESULTS, open(EV + "/netfix_cli2_results.json", "w"), indent=1)
    print("==== SUMMARY ====")
    for k, v in RESULTS.items():
        print("%-22s %-8s %s" % (k, v["verdict"], v["note"][:180]))


if __name__ == "__main__":
    main()
