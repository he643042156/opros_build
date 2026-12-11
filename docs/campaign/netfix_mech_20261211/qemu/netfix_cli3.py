#!/usr/bin/env python3
"""NETFIX-MECH round 3: official-CLI load attribution with polling.

net's module manager loads groups asynchronously and unloads them when the
consumer config disappears, so every test polls /proc/modules while the rule
or queue still exists and removes it only afterwards.
"""
import json, os, re, socket, subprocess, sys, time

PORT = "37484"; DBGP = 37492; CM = "/tmp/netfix/cm"; USER = "admin@127.0.0.1"
V = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/netfix_mech_20261211"
EV = V + "/evidence/qemu"
RESULTS = {}; CUR = {"name": None, "lines": []}


def rec(s):
    CUR["lines"].append(s); print(s[:1400])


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
                          "-o", "UserKnownHostsFile=/dev/null", "-o", "ControlPath=" + CM,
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
        s = socket.create_connection(("127.0.0.1", DBGP), timeout=6); s.settimeout(1.0)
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
        rec("$DBG %s\n%s\n" % (cmd, t)); return t
    except OSError as e:
        rec("$DBG %s\nNO DBGSH: %s\n" % (cmd, e)); return ""


def count_mod(name):
    t = dbgsh("cat /proc/modules | grep -c '^%s '" % name, timeout=8)
    m = re.search(r"(\d+)", t)
    return int(m.group(1)) if m else 0


def poll_mod(name, want, timeout=20):
    t0 = time.time(); last = 0
    while time.time() - t0 < timeout:
        last = count_mod(name)
        if (last > 0) == want:
            return last
        time.sleep(1.5)
    return last


def match_registered(name):
    t = dbgsh("grep -cx %s /proc/net/ip_tables_matches" % name, timeout=8)
    m = re.search(r"(\d+)", t)
    return bool(m and int(m.group(1)) > 0)


def start(n): CUR["name"] = n; CUR["lines"] = []; print("======== %s ========" % n)


def end(v, note=""):
    open(os.path.join(EV, CUR["name"] + ".txt"), "w").write(
        "# verdict=%s\n# note=%s\n%s\n" % (v, note, "\n".join(CUR["lines"])))
    RESULTS[CUR["name"]] = {"verdict": v, "note": note}
    print("RESULT %s: %s %s" % (CUR["name"], v, note))


def queue_test(name, kind, mod):
    start(name)
    ros("/queue simple remove [find where name~\"nfq\"]")
    ros("/queue type remove [find where name=nf-type]")
    b = count_mod(mod)
    rc1, o1 = ros("/queue type add name=nf-type kind=%s" % kind)
    rc2, o2 = ros("/queue simple add name=nfq target=10.0.2.15/32 max-limit=10M/10M queue=nf-type/nf-type")
    a = poll_mod(mod, True, 20)
    rc3, o3 = ros("/queue simple print detail where name=nfq")
    ros("/queue simple remove [find where name=nfq]")
    ros("/queue type remove [find where name=nf-type]")
    end("PASS" if (rc1 == 0 and rc2 == 0 and a > b and "nfq" in o3) else "FAIL",
        "type_rc=%s sq_rc=%s before=%s polled=%s print_has=%s sq_err=%s" %
        (rc1, rc2, b, a, "nfq" in o3, (o2 or "").strip()[-140:]))


def main():
    # clean firewall/queue consumers so net releases the module groups
    ros("/ip firewall filter remove [find]")
    ros("/ip firewall mangle remove [find]")
    ros("/ip firewall nat remove [find]")
    ros("/queue simple remove [find]")
    ros("/queue type remove [find where name=nf-type]")
    time.sleep(3)

    # t1 CoDel
    queue_test("t1b_codel_cli", "codel", "sch_codel")
    # t2 CAKE
    queue_test("t2b_cake_cli", "cake", "sch_cake")

    # t3a xt_tcpmss match via CLI, polled while the rule exists
    start("t3a2_tcpmss_cli")
    poll_mod("xt_tcpmss", False, 10)
    b = count_mod("xt_tcpmss")
    rc1, o1 = ros("/ip firewall mangle add chain=prerouting protocol=tcp tcp-mss=1400-1500 action=accept")
    a = poll_mod("xt_tcpmss", True, 20)
    reg = match_registered("tcpmss")
    ros("/ip firewall mangle remove [find where tcp-mss=\"1400-1500\"]")
    end("PASS" if (rc1 == 0 and a > b and reg) else "PARTIAL",
        "cli_rc=%s before=%s polled=%s match_registered=%s" % (rc1, b, a, reg))

    # t3b xt_realm match in postrouting (prerouting rejects routing-table match)
    start("t3b2_realm_cli")
    poll_mod("xt_realm", False, 10)
    b = count_mod("xt_realm")
    rc1, o1 = ros("/ip firewall mangle add chain=postrouting realm=1 action=accept")
    a = poll_mod("xt_realm", True, 20)
    reg = match_registered("realm")
    ros("/ip firewall mangle remove [find where realm=1]")
    end("PASS" if (rc1 == 0 and a > b and reg) else "PARTIAL",
        "cli_rc=%s before=%s polled=%s match_registered=%s cli_out=%s" %
        (rc1, b, a, reg, (o1 or "").strip()[-120:]))

    # t4b xt_mac match via CLI, polled
    start("t4b2_mac_cli")
    poll_mod("xt_mac", False, 10)
    b = count_mod("xt_mac")
    rc1, o1 = ros("/ip firewall filter add chain=input src-mac-address=52:54:00:12:34:56 action=accept")
    a = poll_mod("xt_mac", True, 20)
    reg = match_registered("mac")
    ros("/ip firewall filter remove [find where src-mac-address=\"52:54:00:12:34:56\"]")
    end("PASS" if (rc1 == 0 and a > b and reg) else "PARTIAL",
        "cli_rc=%s before=%s polled=%s match_registered=%s" % (rc1, b, a, reg))

    # t4 ebt via official bridge filter, polled (re-run in clean state)
    start("t4c_ebt_cli")
    ros("/interface bridge filter remove [find where chain=input]")
    ros("/interface bridge remove [find where name=nfbr2]")
    b = count_mod("ebt_ip")
    rc1, o1 = ros("/interface bridge add name=nfbr2")
    rc2, o2 = ros("/interface bridge filter add chain=input mac-protocol=ip ip-protocol=6 action=accept")
    t0 = time.time(); n = 0
    while time.time() - t0 < 20:
        t = dbgsh("cat /proc/modules | grep '^ebt_' | wc -l", timeout=8)
        m = re.search(r"(\d+)", t)
        n = int(m.group(1)) if m else 0
        if n >= 14: break
        time.sleep(1.5)
    mods = dbgsh("cat /proc/modules | grep '^ebt_' | awk '{print $1}' | sort | tr '\\n' ' '")
    ros("/interface bridge filter remove [find where chain=input]")
    ros("/interface bridge remove [find where name=nfbr2]")
    end("PASS" if (rc2 == 0 and b == 0 and n >= 14) else "FAIL",
        "bridge_rc=%s filter_rc=%s before=%s polled_ebt=%d mods=%s err=%s" %
        (rc1, rc2, b, n, mods.replace("\n", " ")[:400], (o2 or "").strip()[-140:]))

    json.dump(RESULTS, open(EV + "/netfix_cli3_results.json", "w"), indent=1)
    print("==== SUMMARY ====")
    for k, v in RESULTS.items():
        print("%-20s %-8s %s" % (k, v["verdict"], v["note"][:180]))


if __name__ == "__main__":
    main()
