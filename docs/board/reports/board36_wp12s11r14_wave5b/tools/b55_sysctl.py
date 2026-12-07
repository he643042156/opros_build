#!/usr/bin/env python3
"""Boot #55 sysctl contract (bridge2_netfilter) on hardware.

Rows: six /proc/sys/net/bridge files + perms + values; D-B lazy admin_enable
on read; write 0 -> admin_disable, write 1 -> admin_enable (dmesg evidence);
per-bridge sysfs nf_call_iptables edge parsing (1junk rejected).
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_common as C

SUB = "20_sysctl"
res = {"checks": {}, "raw": {}, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                     time.gmtime())}


def ck(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:1500]}
    print("%-52s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def dbg(cmd, timeout=25):
    out, err = C.dbg(cmd, timeout=timeout)
    return out or "", err


def read_sysctl(name, log=None):
    out, err = dbg("cat /proc/sys/net/bridge/%s 2>&1" % name)
    if log is not None:
        log.append((name, out.strip(), err))
    m = re.findall(r"\b(\d+)\b", out)
    return int(m[-1]) if m else None


def admin_count():
    out, _ = dbg('dmesg | grep -c "admin_enable br_netfilter"')
    m = re.findall(r"\b(\d+)\b", out)
    return int(m[-1]) if m else -1


def admin_lines():
    out, _ = dbg('dmesg | grep -E "admin_(enable|disable) br_netfilter" | tail -8')
    return out or ""


def main():
    # ---- six files, perms, visible values ----
    ls, _ = dbg("ls -l /proc/sys/net/bridge/")
    C.save(SUB, "sysctl_ls.txt", ls)
    files = re.findall(r"(bridge-nf-[a-z0-9-]+)$", ls, re.M)
    C.save(SUB, "sysctl_files.txt", "\n".join(files))
    ck("six_files_present", len(files) == 6, files)

    order = ["bridge-nf-call-arptables", "bridge-nf-call-ip6tables",
             "bridge-nf-filter-vlan-tagged", "bridge-nf-filter-pppoe-tagged",
             "bridge-nf-pass-vlan-input-dev"]
    log = []
    vals = {}
    for n in order:
        vals[n] = read_sysctl(n, log)
    vals["bridge-nf-call-iptables"] = read_sysctl("bridge-nf-call-iptables", log)
    C.save(SUB, "sysctl_values.txt", json.dumps(vals, indent=1))
    res["visible_values"] = vals

    # Official 7.26 userspace-state contract (W2-D3 R1): arptables=1,
    # iptables/ip6tables=0 after userspace start, filters 0.
    ck("visible_contract_1_0_0_0_0_0",
       vals["bridge-nf-call-arptables"] == 1 and
       vals["bridge-nf-call-iptables"] == 0 and
       vals["bridge-nf-call-ip6tables"] == 0 and
       vals["bridge-nf-filter-vlan-tagged"] == 0 and
       vals["bridge-nf-filter-pppoe-tagged"] == 0 and
       vals["bridge-nf-pass-vlan-input-dev"] == 0,
       json.dumps(vals))
    ck("files_mode_0644",
       all(re.search(r"-rw-r--r--", ln) for ln in ls.splitlines()
           if ln.rstrip().endswith(tuple(files))), ls)

    # ---- D-B lazy registration: reset module state by rmmod/insmod,
    #      then intrinsic defaults + read trigger + write transitions ----
    rm_, _ = dbg("rmmod bridge2_netfilter; echo RM=$?; "
                 "ls /proc/sys/net/bridge 2>&1 | head -2")
    C.save(SUB, "reload_rmmod.txt", rm_)
    ck("bridge2_netfilter_rmmod_gone",
       "RM=0" in rm_ and "No such file" in rm_, rm_.strip())
    in_, _ = dbg("insmod /ros/bridge2_netfilter.ko; echo IN=$?; sleep 1; "
                 "dmesg | tail -4; ls /proc/sys/net/bridge | wc -l")
    C.save(SUB, "reload_insmod.txt", in_)
    ck("bridge2_netfilter_reinsmod_registered",
       "IN=0" in in_ and "Bridge firewalling registered" in in_, in_.strip())

    order2 = ["bridge-nf-call-arptables", "bridge-nf-call-ip6tables",
              "bridge-nf-filter-vlan-tagged",
              "bridge-nf-filter-pppoe-tagged",
              "bridge-nf-pass-vlan-input-dev"]
    ivals = {}
    for n in order2:
        ivals[n] = read_sysctl(n)
    before = admin_count()
    ivals["bridge-nf-call-iptables"] = read_sysctl("bridge-nf-call-iptables")
    after = admin_count()
    C.save(SUB, "sysctl_intrinsic_values.txt", json.dumps(ivals, indent=1))
    res["intrinsic_values"] = ivals
    res["admin_enable_before_read"] = before
    res["admin_enable_after_read"] = after
    ck("db_intrinsic_defaults_1_1_1_0_0_0",
       ivals["bridge-nf-call-arptables"] == 1 and
       ivals["bridge-nf-call-iptables"] == 1 and
       ivals["bridge-nf-call-ip6tables"] == 1 and
       ivals["bridge-nf-filter-vlan-tagged"] == 0 and
       ivals["bridge-nf-filter-pppoe-tagged"] == 0 and
       ivals["bridge-nf-pass-vlan-input-dev"] == 0,
       json.dumps(ivals))
    ck("db_lazy_read_trigger_enable", after == before + 1,
       "admin_enable %d -> %d" % (before, after))

    # ---- write 0 -> admin_disable, write 1 -> admin_enable ----
    out, _ = dbg("echo 0 > /proc/sys/net/bridge/bridge-nf-call-iptables; "
                 "echo W0=$?; cat /proc/sys/net/bridge/"
                 "bridge-nf-call-iptables")
    C.save(SUB, "sysctl_write0.txt", out)
    time.sleep(0.3)
    lines_d = admin_lines()
    C.save(SUB, "dmesg_admin_disable.txt", lines_d)
    ck("db_write0_admin_disable",
       "admin_disable br_netfilter" in lines_d and "W0=0" in out, out.strip())

    out, _ = dbg("echo 1 > /proc/sys/net/bridge/bridge-nf-call-iptables; "
                 "echo W1=$?; cat /proc/sys/net/bridge/"
                 "bridge-nf-call-iptables")
    C.save(SUB, "sysctl_write1.txt", out)
    time.sleep(0.3)
    lines_e = admin_lines()
    C.save(SUB, "dmesg_admin_enable_after_write1.txt", lines_e)
    ck("db_write1_admin_enable",
       "admin_enable br_netfilter" in lines_e and "W1=0" in out, out.strip())

    # ---- per-bridge sysfs ----
    p = "/sys/class/net/br0/bridge/"
    out, _ = dbg("ls %s 2>&1; echo ---; cat %snf_call_iptables 2>&1; "
                 "echo 1junk > %snf_call_iptables 2>&1; echo JRC=$?; "
                 "cat %snf_call_iptables 2>&1; "
                 "echo 0 > %snf_call_iptables; echo ZRC=$?; "
                 "cat %snf_call_iptables; "
                 "echo 1 > %snf_call_iptables; echo ORC=$?; "
                 "cat %snf_call_iptables" % (p, p, p, p, p, p, p, p))
    C.save(SUB, "sysfs_edge.txt", out)
    ck("sysfs_nf_call_iptables_present", "nf_call_iptables" in out, out[:300])
    ck("sysfs_1junk_rejected", "JRC=1" in out, out)
    ck("sysfs_0_1_writable", "ZRC=0" in out and "ORC=0" in out, out)

    # leave call-iptables=1 for downstream datapath
    dbg("echo 1 > /proc/sys/net/bridge/bridge-nf-call-iptables")

    res["ok"] = all(v["ok"] for v in res["checks"].values())
    C.saved_json(SUB, "sysctl_result.json", res)
    print("SYSCTL %s (%d/%d)" % (
        "PASS" if res["ok"] else "FAIL",
        sum(1 for v in res["checks"].values() if v["ok"]),
        len(res["checks"])))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
