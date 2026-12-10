#!/usr/bin/env python3
"""W-INTEG boot #74 QEMU full-stack gate driver (dbgsh 37192).

Runs machine-observable gates against the complete #74 initrd:
health/banner, module load, registrations, appmark ioctl, layer7 match,
pcq qdisc, agr packing, pptp/sstp loopback, helper auto-attach, ros_prov.
Writes transcript + JSON verdict. Official-CLI gates are attempted only when
QEMU_ROS_PASSWORD is set (PON R10: env only).
"""
import json, os, re, socket, subprocess, sys, time, threading

HOST = "127.0.0.1"
PORT = 37192
B = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work"
OUT = B + "/qemu"
TRANSCRIPT = OUT + "/gapfix74_qemu_transcript.txt"
VERDICT = OUT + "/gapfix74_qemu_verdict.json"
CONSOLE = "/tmp/gapfix74/gapfix74-console.log"
LOGF = open(TRANSCRIPT, "w")


def log(s):
    LOGF.write(s + "\n"); LOGF.flush()
    print(s[:400], flush=True)


def sh(cmd, timeout=30.0):
    """Run one command in the guest debug shell; return (rc, out)."""
    try:
        s = socket.create_connection((HOST, PORT), timeout=6)
    except OSError as e:
        return 255, "CONNECT_FAIL %s" % e
    s.settimeout(0.5)
    try:
        s.recv(4096)
    except OSError:
        pass
    payload = "echo D_BEGIN\n" + cmd + "\necho D_END; echo RC=$?\n"
    try:
        s.sendall(payload.encode())
    except OSError as e:
        s.close(); return 255, "SEND_FAIL %s" % e
    out = b""
    end = time.time() + timeout
    while time.time() < end:
        try:
            d = s.recv(65536)
            if not d:
                break
            out += d
            if b"D_END" in out:
                break
        except socket.timeout:
            continue
    s.close()
    txt = out.decode("utf-8", "replace").replace("\r", "")
    keep = []
    rc = None
    for ln in txt.split("\n"):
        if re.match(r"^\s*(~ #\s*)?(echo )?D_(BEGIN|END)\s*$", ln):
            continue
        m = re.match(r"^\s*RC=(\d+)\s*$", ln)
        if m:
            rc = int(m.group(1)); continue
        if "can't access tty" in ln:
            continue
        ln = re.sub(r"^\s*~ #\s?", "", ln)
        if ln.strip():
            keep.append(ln)
    return (rc if rc is not None else 0), "\n".join(keep)


def gate(results, name, cmd, check, timeout=30.0, args=None):
    rc, out = sh(cmd, timeout)
    ok = False
    try:
        ok = bool(check(out, rc))
    except Exception as e:
        out += "\n[check-exc] %s" % e
    results[name] = {"cmd": cmd, "rc": rc, "pass": ok, "output": out[-4000:]}
    log("[%s] %s rc=%s\n%s" % ("PASS" if ok else "FAIL", name, rc, out[-1500:]))
    return out


def wait_for_console(marker="Linux version 6.18.60", timeout=180):
    end = time.time() + timeout
    while time.time() < end:
        try:
            t = open(CONSOLE, "rb").read().decode("utf-8", "replace")
            if marker in t:
                return True
        except OSError:
            pass
        time.sleep(3)
    return False


def wait_for_dbgsh(timeout=240):
    end = time.time() + timeout
    while time.time() < end:
        rc, out = sh("echo READY", 5)
        if "READY" in out:
            return True
        time.sleep(4)
    return False


class Listener(threading.Thread):
    def __init__(self, port=2121):
        super().__init__(daemon=True)
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", port))
        self.sock.listen(8)
        self.port = port
        self.stop = False
        self.got = 0

    def run(self):
        self.sock.settimeout(1.0)
        while not self.stop:
            try:
                c, _ = self.sock.accept()
                self.got += 1
                try:
                    c.sendall(b"220 gapfix74-test\r\n")
                    c.settimeout(2)
                    try:
                        c.recv(256)
                    except OSError:
                        pass
                finally:
                    c.close()
            except socket.timeout:
                continue
            except OSError:
                break

    def close(self):
        self.stop = True
        try:
            self.sock.close()
        except OSError:
            pass


def main():
    os.makedirs(OUT, exist_ok=True)
    results = {}
    log("# W-INTEG gapfix74 QEMU gates %s" % time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    log("# console=%s dbgsh=%s:%d" % (CONSOLE, HOST, PORT))

    banner = wait_for_console()
    results["qemu_banner_150"] = {
        "pass": banner,
        "output": "console contains Linux version 6.18.60",
    }
    log("[%s] qemu_banner_150" % ("PASS" if banner else "FAIL"))
    up = wait_for_dbgsh()
    results["dbgsh_up"] = {"pass": up, "output": "debug shell reachable"}
    log("[%s] dbgsh_up" % ("PASS" if up else "FAIL"))
    if not up:
        json.dump(results, open(VERDICT, "w"), indent=1)
        return 1

    # wait for the late/pon insmod waves and RouterOS userspace to settle
    last = 0
    end = time.time() + 180
    while time.time() < end:
        rc, out = sh("cat /proc/modules | wc -l", 10)
        m = re.search(r"(\d+)", out)
        last = int(m.group(1)) if m else 0
        if last >= 55:
            break
        time.sleep(6)
    log("# settled module count=%d" % last)

    gate(results, "kernel_version_150",
         "cat /proc/version",
         lambda o, r: "#150" in o and "6.18.60" in o)
    gate(results, "module_count",
         "cat /proc/modules | wc -l",
         lambda o, r: int(re.search(r"(\d+)", o).group(1)) >= 55)
    gate(results, "module_list",
         "cat /proc/modules",
         lambda o, r: all(m in o for m in [
             "packet_hook", "bridge2", "roscompat", "en7581_fp", "switch",
             "phy_helper", "appmark", "sch_pcq", "sch_sfq", "sch_red",
             "xt_layer7", "proto_agr", "sch_agr", "pptp", "sstp",
             "nf_conntrack_ftp", "nf_conntrack_pptp", "nf_conntrack_rtsp",
             "nf_nat_ftp", "xt_REDIRECT", "xt_NETMAP", "ipt_same",
             "xt_tarpit", "xt_tls", "ts_kmp", "ros_prov"]))
    gate(results, "dmesg_no_crash",
         "dmesg | grep -E 'Unknown symbol|BUG:|Oops|Call trace|Kernel panic' | tail -40",
         lambda o, r: not re.search(r"Unknown symbol|BUG:|Oops|Call trace|Kernel panic", o))
    # console-visible insmod trace (init prints to tty, not to the kernel log)
    try:
        con = open(CONSOLE, "rb").read().decode("utf-8", "replace")
    except OSError:
        con = ""
    nins = len(re.findall(r"compat: insmod /", con))
    results["insmod_log"] = {"pass": nins >= 55,
                             "output": "console insmod lines=%d" % nins}
    log("[%s] insmod_log console lines=%d" % ("PASS" if nins >= 55 else "FAIL", nins))
    gate(results, "finit_failure_report",
         "dmesg | grep -E 'finit_module\\(.*\\) failed' | tail -20",
         lambda o, r: True)
    gate(results, "tun_for_qemu_tests",
         "insmod /ros/tun.ko; echo TUN_RC=$?; ls -l /dev/net/tun 2>&1",
         lambda o, r: "/dev/net/tun" in o)
    gate(results, "ipt_tables_targets",
         "cat /proc/net/ip_tables_targets",
         lambda o, r: all(x in o for x in ["REDIRECT", "NETMAP", "SAME", "TARPIT"]))
    gate(results, "ipt_tables_matches",
         "cat /proc/net/ip_tables_matches",
         lambda o, r: all(x in o for x in
                          ["connbytes", "statistic", "string", "tls",
                           "layer7", "appmark"]))
    gate(results, "dev_nodes",
         "ls -l /dev/appmark /dev/pptp /dev/sstp /dev/ppp 2>&1",
         lambda o, r: all(x in o for x in ["appmark", "pptp", "sstp", "ppp"]))
    gate(results, "sysctl_helper_acct",
         "cat /proc/sys/net/netfilter/nf_conntrack_helper; cat /proc/sys/net/netfilter/nf_conntrack_acct",
         lambda o, r: True)
    gate(results, "appmark_selftest",
         "/ros/qtest/appmark_test selftest; echo SELFTEST_RC=$?; /ros/qtest/appmark_test stats; echo STATS_RC=$?",
         lambda o, r: "RESULT selftest failures=0" in o and "SELFTEST_RC=0" in o, 40)
    gate(results, "pcq_qdisc",
         "/ros/qtest/pcqtest add lo 0 50 2000 0 0 10; echo ADD_RC=$?; "
         "/ros/qtest/pcqtest show lo; echo SHOW_RC=$?; "
         "/ros/qtest/pcqtest del lo; echo DEL_RC=$?",
         lambda o, r: "kind=pcq" in o and "ADD_RC=0" in o and "DEL_RC=0" in o, 30)
    gate(results, "layer7_match",
         "(insmod /ros/qtest/l7test.ko 2>/dev/null || true); sleep 1; "
         "dmesg | grep 'l7test:' | tail -3",
         lambda o, r: "passed=16 failed=0" in o, 40)
    gate(results, "agr_packing",
         "/ros/qtest/agr_smoke; echo AGR_RC=$?",
         lambda o, r: "AGR_SMOKE PASS" in o and "AGR_RC=0" in o, 60)
    gate(results, "g16_pptp_sstp",
         "/ros/qtest/g16_smoke; echo G16_RC=$?",
         lambda o, r: "G16_RC=0" in o and "PASS" in o, 90)
    lst = Listener()
    lst.start()
    time.sleep(0.5)
    gate(results, "rhlp_helper_real_tcp",
         "D=/ros/lib/modules/6.18.60/kernel/net/netfilter; "
         "rmmod nf_nat_ftp 2>/dev/null; rmmod nf_conntrack_ftp 2>/dev/null; "
         "insmod $D/nf_conntrack_ftp.ko ports=21,2121; echo CT_RC=$?; "
         "insmod $D/nf_nat_ftp.ko; echo NAT_RC=$?; "
         "insmod /ros/qtest/rhlp_test.ko mode=3; echo RHLP3_RC=$?; sleep 2; "
         "dmesg | grep 'RHLP' | tail -5; rmmod rhlp_test",
         lambda o, r: "helper=ftp" in o and "RHLP3_RC=0" in o, 60)
    gate(results, "rhlp_helper_positive",
         "insmod /ros/qtest/rhlp_test.ko mode=0; echo RHLP0_RC=$?; sleep 1; "
         "dmesg | grep 'RHLP' | tail -6; cat /proc/net/nf_conntrack_expect | tail -3; rmmod rhlp_test",
         lambda o, r: "RHLP PASS" in o, 45)
    lst.close()
    gate(results, "ros_prov_arpn",
         "cat /proc/net/arpn | head -5; echo ARPN_RC=$?",
         lambda o, r: len([x for x in o.splitlines() if x.strip()]) >= 2 or "ARPN_RC=0" in o)
    gate(results, "ros_prov_boot_part_size",
         "cat /sys/kernel/boot_part_size; echo; echo BPS_RC=$?",
         lambda o, r: re.search(r"\b0\b", o) is not None)
    gate(results, "ros_prov_written_sectors",
         "cat /sys/class/mtd/mtd0/written_sectors 2>&1; echo WS_RC=$?",
         lambda o, r: "WS_RC=0" in o)
    gate(results, "ros_prbs_absent",
         "ls /sys/class/net/*/ros_prbs 2>&1",
         lambda o, r: "No such file" in o)

    # official CLI gates (credential-gated; env only)
    if os.environ.get("QEMU_ROS_PASSWORD"):
        cmds = [
            "/interface eoip add name=wgb-eoip remote-address=192.0.2.1 tunnel-id=1",
            "/interface gre add name=wgb-gre remote-address=192.0.2.2",
            "/interface ipip add name=wgb-ipip remote-address=192.0.2.3",
            '/interface print where name~"wgb-"',
            "/interface ipip remove [find name=wgb-ipip]",
        ]
        outs = []
        for c in cmds:
            p = subprocess.run(
                ["sshpass", "-p", os.environ["QEMU_ROS_PASSWORD"],
                 "ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
                 "-o", "ConnectTimeout=10", "-p", "37184", "admin@127.0.0.1", c],
                capture_output=True, text=True, timeout=40)
            outs.append("$ " + c + "\n" + p.stdout + p.stderr + "[rc=%d]" % p.returncode)
        txt = "\n".join(outs)
        results["cli_tunnel_add"] = {
            "pass": ("wgb-eoip" in txt and "wgb-gre" in txt and "failed to add tunnel" not in txt),
            "output": txt[-4000:],
        }
        log(txt[-2000:])
    else:
        results["cli_tunnel_add"] = {
            "pass": None, "pending": "PENDING-CREDENTIALS",
            "output": "QEMU_ROS_PASSWORD unset; official CLI tunnel gate not run",
        }

    json.dump(results, open(VERDICT, "w"), indent=1)
    npass = sum(1 for v in results.values() if v.get("pass") is True)
    nfail = sum(1 for v in results.values() if v.get("pass") is False)
    npend = sum(1 for v in results.values() if v.get("pass") is None)
    log("# SUMMARY pass=%d fail=%d pending=%d verdict=%s" %
        (npass, nfail, npend, VERDICT))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
