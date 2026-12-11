#!/usr/bin/env python3
"""NETFIX-MECH negative control: kernel #153 + PRE-FIX Boot #84 initrd.

Shows that without the exact-path provisioning net's libumsg insmod cannot
load codel/cake/tcpmss, while the 14 ebt matches (already present in the
loader namespace) do load - confirming the seed REA root-namespace false
negative for ebt.
"""
import json, os, re, socket, subprocess, sys, time

PORT = "37584"; DBGP = 37592; CM = "/tmp/netfixneg/cm"; USER = "admin@127.0.0.1"
V = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/netfix_mech_20261211"
EV = V + "/evidence/qemu"
RESULTS = {}; CUR = {"name": None, "lines": []}


def rec(s):
    CUR["lines"].append(s); print(s[:1200])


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
    rec("$ %s\n%s\n[rc=%s]\n" % (cmd, out, rc)); return rc, out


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
        t = clean(out.decode("utf-8", "replace")); rec("$DBG %s\n%s\n" % (cmd, t)); return t
    except OSError as e:
        rec("$DBG %s\nNO DBGSH: %s\n" % (cmd, e)); return ""


def count_mod(name):
    t = dbgsh("cat /proc/modules | grep -c '^%s '" % name, timeout=8)
    m = re.search(r"(\d+)", t); return int(m.group(1)) if m else 0


def poll_mod(name, want, timeout=12):
    t0 = time.time(); last = 0
    while time.time() - t0 < timeout:
        last = count_mod(name)
        if (last > 0) == want: return last
        time.sleep(1.5)
    return last


def start(n): CUR["name"] = n; CUR["lines"] = []; print("======== %s ========" % n)


def end(v, note=""):
    open(os.path.join(EV, CUR["name"] + ".txt"), "w").write(
        "# verdict=%s\n# note=%s\n%s\n" % (v, note, "\n".join(CUR["lines"])))
    RESULTS[CUR["name"]] = {"verdict": v, "note": note}
    print("RESULT %s: %s %s" % (CUR["name"], v, note))


def connect():
    for _ in range(60):
        if not os.path.exists(CM):
            subprocess.run(["sshpass", "-p", "1", "ssh", "-o", "StrictHostKeyChecking=no",
                            "-o", "UserKnownHostsFile=/dev/null", "-o", "ControlMaster=yes",
                            "-o", "ControlPath=" + CM, "-o", "ControlPersist=600",
                            "-fN", "-p", PORT, USER], check=False)
        p = subprocess.run(["ssh", "-o", "StrictHostKeyChecking=no",
                            "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=3",
                            "-o", "ControlPath=" + CM, "-p", PORT, USER, "/system identity print"],
                           capture_output=True, text=True)
        if p.returncode == 0: return True
        time.sleep(3)
    return False


def main():
    if not connect():
        print("SSH NOT READY"); sys.exit(3)
    start("n0_boot")
    u = dbgsh("uname -a; echo U-END; sha256sum /ros/lib/modules/6.18.60/net/sched/sch_cake.ko 2>/dev/null; "
              "ls /ros/lib/modules/6.18.60/kernel/net/sched/ 2>/dev/null; echo N-END")
    end("INFO", "pre-fix initrd; kernel153=%s" % ("#153" in u))

    for tag, kind, mod in (("n1_codel", "codel", "sch_codel"), ("n2_cake", "cake", "sch_cake")):
        start(tag)
        ros("/queue simple remove [find where name~\"nfq\"]")
        ros("/queue type remove [find where name=nf-type]")
        b = count_mod(mod)
        rc1, o1 = ros("/queue type add name=nf-type kind=%s" % kind)
        rc2, o2 = ros("/queue simple add name=nfq target=10.0.2.15/32 max-limit=10M/10M queue=nf-type/nf-type")
        a = poll_mod(mod, True, 12)
        ros("/queue simple remove [find where name=nfq]")
        ros("/queue type remove [find where name=nf-type]")
        end("PASS" if (rc1 == 0 and rc2 == 0 and a == 0) else "FAIL",
            "cli accepted rc1=%s rc2=%s; module loaded=%s (expected 0 without fix)" % (rc1, rc2, a))

    start("n3_tcpmss")
    ros("/ip firewall mangle remove [find]")
    ros("/ip firewall filter remove [find]")
    b = count_mod("xt_tcpmss")
    rc1, o1 = ros("/ip firewall mangle add chain=prerouting protocol=tcp tcp-mss=1400-1500 action=accept")
    a = poll_mod("xt_tcpmss", True, 12)
    ros("/ip firewall mangle remove [find where tcp-mss=\"1400-1500\"]")
    end("PASS" if (rc1 == 0 and a == 0) else "FAIL",
        "cli_rc=%s module loaded=%s (expected 0 without fix)" % (rc1, a))

    start("n4_ebt")
    ros("/interface bridge filter remove [find where chain=input]")
    ros("/interface bridge remove [find where name=nfbrn]")
    b = count_mod("ebt_ip")
    rc1, o1 = ros("/interface bridge add name=nfbrn")
    rc2, o2 = ros("/interface bridge filter add chain=input mac-protocol=ip ip-protocol=6 action=accept")
    t0 = time.time(); n = 0
    while time.time() - t0 < 15:
        t = dbgsh("cat /proc/modules | grep '^ebt_' | wc -l", timeout=8)
        m = re.search(r"(\d+)", t); n = int(m.group(1)) if m else 0
        if n >= 14: break
        time.sleep(1.5)
    ros("/interface bridge filter remove [find where chain=input]")
    ros("/interface bridge remove [find where name=nfbrn]")
    end("PASS" if (rc2 == 0 and n >= 14) else "FAIL",
        "pre-fix ebt loaded=%d (expected 14: files already at loader-namespace official path)" % n)

    json.dump(RESULTS, open(EV + "/netfix_negctl_results.json", "w"), indent=1)
    print("==== SUMMARY ====")
    for k, v in RESULTS.items():
        print("%-12s %-6s %s" % (k, v["verdict"], v["note"][:160]))


if __name__ == "__main__":
    main()
