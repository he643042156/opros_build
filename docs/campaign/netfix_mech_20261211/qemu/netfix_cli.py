#!/usr/bin/env python3
"""XG040G-NETFIX-MECH QEMU CLI validation over the official RouterOS CLI.

Instance: run_netfix_qemu.sh (SSH 37484, dbgsh 37492).  Evidence: one
transcript per test under evidence/qemu/, plus a machine-readable result json.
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


def ros(cmd, timeout=40):
    p = subprocess.Popen(["ssh", "-o", "StrictHostKeyChecking=no",
                          "-o", "UserKnownHostsFile=/dev/null",
                          "-o", "ControlPath=" + CM,
                          "-p", PORT, USER, cmd],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = p.communicate(timeout=timeout)
        rc = p.returncode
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
        out = b""
        end = time.time() + timeout
        while time.time() < end:
            try: d = s.recv(65536)
            except socket.timeout: continue
            if not d: break
            out += d
            if b"D_END" in out: break
        s.close()
        t = out.decode("utf-8", "replace")
        if "D_BEGIN" in t:
            t = t.split("D_BEGIN", 1)[1]
        rec("$DBG %s\n%s\n" % (cmd, t[:3000]))
        return t
    except OSError as e:
        rec("$DBG %s\nNO DBGSH: %s\n" % (cmd, e))
        return ""


def wait_port(port, tries=90):
    for _ in range(tries):
        try:
            s = socket.create_connection(("127.0.0.1", port), timeout=2)
            s.close()
            return True
        except OSError:
            time.sleep(2)
    return False


def wait_ssh(tries=40):
    for _ in range(tries):
        p = subprocess.run(["ssh", "-o", "StrictHostKeyChecking=no",
                            "-o", "UserKnownHostsFile=/dev/null",
                            "-o", "ConnectTimeout=3", "-o", "ControlPath=" + CM,
                            "-p", PORT, USER, "/system identity print"],
                           capture_output=True, text=True)
        if p.returncode == 0:
            return True
        time.sleep(3)
    return False


def start(name, note=""):
    CUR["name"] = name; CUR["lines"] = []; CUR["note"] = note
    print("======== %s ========" % name)


def end(verdict, note=""):
    txt = "\n".join(CUR["lines"])
    path = os.path.join(EV, CUR["name"] + ".txt")
    open(path, "w").write("# verdict=%s\n# note=%s\n%s\n" % (verdict, note, txt))
    RESULTS[CUR["name"]] = {"verdict": verdict, "note": note, "transcript": path}
    print("RESULT %s: %s %s" % (CUR["name"], verdict, note))


def modules():
    return dbgsh("cat /proc/modules | awk '{print $1}' | sort | tr '\\n' ' '", timeout=8)


def grep_mod(name):
    return dbgsh("grep -c '^%s ' /proc/modules 2>/dev/null || true" % name, timeout=8)


def main():
    os.makedirs("/tmp/netfix", exist_ok=True)
    if not wait_port(int(PORT)):
        print("SSH PORT NOT READY"); sys.exit(3)
    # ControlMaster bootstrap (QEMU-domain credentials admin/1; not persisted)
    for _ in range(10):
        subprocess.run(["sshpass", "-p", "1", "ssh", "-o", "StrictHostKeyChecking=no",
                        "-o", "UserKnownHostsFile=/dev/null", "-o", "ControlMaster=yes",
                        "-o", "ControlPath=" + CM, "-o", "ControlPersist=600",
                        "-fN", "-p", PORT, USER], check=False)
        if wait_ssh(tries=5):
            break
    else:
        print("SSH NOT READY"); sys.exit(3)

    # ---------- T0 boot / namespace evidence ----------
    start("t0_boot")
    d = dbgsh("uname -a; echo ---; cat /proc/version; echo ---; grep -E ' (net|loader) ' /proc/modules | head -2")
    rec("boot evidence captured\n")
    pid = ""
    t = dbgsh("for p in /proc/[0-9]*; do [ \"$(cat $p/comm 2>/dev/null)\" = \"net\" ] && echo ${p##*/} && break; done")
    m = re.search(r"\n(\d+)\n", t)
    if m: pid = m.group(1)
    rootlink = dbgsh("ls -l /proc/%s/root 2>&1; echo ---; readlink /proc/%s/root 2>&1" % (pid, pid))
    rec("net pid=%s root=%s\n" % (pid, rootlink))
    rc, _ = ros("/system identity print")
    ul = dbgsh("ls /lib/modules 2>&1; echo ---; ls /ros/lib/modules 2>&1")
    chroot_ok = ("/ros" in rootlink) and ("6.18.60" in ul)
    end("PASS" if (rc == 0 and chroot_ok and "#153" in d) else "PARTIAL",
        "kernel#153=%s net.pid=%s chroot(/ros)=%s modules_view=%s" %
        ("#153" in d, pid, "/ros" in rootlink, "6.18.60" in ul))

    # ---------- T1 codel ----------
    start("t1_codel")
    before = grep_mod("sch_codel")
    rc1, out1 = ros("/queue type add name=nf-codel kind=codel")
    loaded = grep_mod("sch_codel")
    rc2, out2 = ros("/queue type print detail where name=nf-codel")
    ros("/queue type remove nf-codel")
    ok = rc1 == 0 and loaded.strip() not in ("", "0") and "nf-codel" in out2
    end("PASS" if ok else "FAIL",
        "add_rc=%s loaded=%s print_has=%s rc2=%s before=%s" %
        (rc1, loaded.strip(), "nf-codel" in out2, rc2, before.strip()))

    # ---------- T2 cake ----------
    start("t2_cake")
    before = grep_mod("sch_cake")
    rc1, out1 = ros("/queue type add name=nf-cake kind=cake")
    loaded = grep_mod("sch_cake")
    rc2, out2 = ros("/queue type print detail where name=nf-cake")
    ros("/queue type remove nf-cake")
    ok = rc1 == 0 and loaded.strip() not in ("", "0") and "nf-cake" in out2
    end("PASS" if ok else "FAIL",
        "add_rc=%s loaded=%s print_has=%s before=%s" %
        (rc1, loaded.strip(), "nf-cake" in out2, before.strip()))

    # ---------- T3 xt absent modules ----------
    start("t3_xt")
    gates = {}
    for mod, path, probe in [
        ("xt_tcpmss", "kernel/net/netfilter/xt_tcpmss.ko",
         "cat /proc/net/ip_tables_matches"),
        ("xt_helper", "kernel/net/netfilter/xt_helper.ko",
         "cat /proc/net/ip_tables_matches"),
        ("xt_realm", "kernel/net/netfilter/xt_realm.ko",
         "cat /proc/net/ip_tables_matches"),
    ]:
        before = grep_mod(mod)
        dbgsh("insmod /ros/lib/modules/6.18.60/%s 2>&1; echo rc=$?" % path)
        loaded = grep_mod(mod)
        reg = dbgsh(probe + " | grep -x %s || true" % mod, timeout=8)
        gates[mod] = {"before": before.strip(), "loaded": loaded.strip(),
                      "registered": mod in reg}
    # ip6t_NPT target
    before = grep_mod("ip6t_NPT")
    dbgsh("insmod /ros/lib/modules/6.18.60/kernel/net/ipv6/netfilter/ip6t_NPT.ko 2>&1; echo rc=$?")
    loaded = grep_mod("ip6t_NPT")
    reg = dbgsh("cat /proc/net/ip6_tables_targets 2>/dev/null | grep -E '^(SNPT|DNPT)$' || true", timeout=8)
    gates["ip6t_NPT"] = {"before": before.strip(), "loaded": loaded.strip(),
                         "registered": ("SNPT" in reg or "DNPT" in reg)}
    # official-CLI attempts where the console exposes the attribute
    cli = {}
    rc, out = ros("/ip firewall mangle add chain=prerouting protocol=tcp tcp-mss=1400-1500 action=accept")
    cli["tcp-mss"] = (rc, out.strip()[-160:])
    ros("/ip firewall mangle remove [find where chain=prerouting and tcp-mss=\"1400-1500\"]")
    rc, out = ros("/ip firewall filter add chain=input helper=ftp action=accept")
    cli["helper"] = (rc, out.strip()[-160:])
    ros("/ip firewall filter remove [find where helper=\"ftp\"]")
    rc, out = ros("/ip firewall mangle add chain=prerouting realm=1/1 action=accept")
    cli["realm"] = (rc, out.strip()[-160:])
    ros("/ip firewall mangle remove [find where chain=prerouting and realm=\"1/1\"]")
    allok = all(g["loaded"] not in ("", "0") and g["registered"] for g in gates.values())
    end("PASS" if allok else "PARTIAL",
        "kernel_gates=%s cli=%s" % (json.dumps(gates), json.dumps(cli)))

    # ---------- T4 ebt 14 + xt_mac ----------
    start("t4_ebt_mac")
    before = dbgsh("lsmod 2>/dev/null | grep -c '^ebt_' || true")
    rc1, o1 = ros("/interface bridge add name=nfbr")
    rc2, o2 = ros("/interface bridge filter add chain=input ip-protocol=6 action=accept")
    ebtl = dbgsh("cat /proc/modules | grep '^ebt_' | awk '{print $1}' | sort | tr '\\n' ' '", timeout=8)
    n_ebt = len(re.findall(r"ebt_[0-9a-z_]+", ebtl))
    rc3, o3 = ros("/ip firewall filter add chain=input src-mac-address=52:54:00:12:34:56 action=accept")
    macl = grep_mod("xt_mac")
    ros("/ip firewall filter remove [find where src-mac-address=\"52:54:00:12:34:56\"]")
    ros("/interface bridge filter remove [find where chain=input]")
    ros("/interface bridge remove nfbr")
    ok = n_ebt >= 14 and macl.strip() not in ("", "0")
    end("PASS" if ok else "FAIL",
        "bridge_add_rc=%s filter_rc=%s ebt_count=%d ebt_mods=%s mac_rule_rc=%s xt_mac=%s" %
        (rc1, rc2, n_ebt, ebtl.strip(), rc3, macl.strip()))

    # ---------- T5 en7581_fp netfix module gate ----------
    start("t5_gdm_ethtool")
    mods = dbgsh("grep '^en7581_fp ' /proc/modules || echo ABSENT", timeout=8)
    sh = dbgsh("sha256sum /ros/lib/modules/6.18.60/drivers/net/en7581_fp.ko 2>&1", timeout=8)
    ver = dbgsh("cat /proc/sys/kernel/tainted 2>/dev/null; echo ---; dmesg | grep -i 'en7581_fp' | tail -5", timeout=8)
    ok = ("en7581_fp" in mods) and ("6f9c859f92d5cdc8037926d6a99c8a924a3ed79e064376a1c4e07643a70056f8" in sh)
    end("PASS" if ok else "FAIL",
        "loaded=%s initrd_sha_match=%s (netdev eth0/eth1/eth5 need EN7581 hardware; board gate pending)" %
        ("en7581_fp" in mods, "6f9c859f" in sh))

    json.dump(RESULTS, open(EV + "/netfix_cli_results.json", "w"), indent=1)
    print("==== SUMMARY ====")
    for k, v in RESULTS.items():
        print(k, v["verdict"], v["note"][:200])


if __name__ == "__main__":
    main()
