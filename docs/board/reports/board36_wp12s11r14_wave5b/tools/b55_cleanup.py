#!/usr/bin/env python3
"""Boot #55 cleanup: board object reset, /export diff BEFORE power-off,
write-sect 0/0, crash-free serial/dmesg.  Then power-off is a separate step.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_common as C

SUB = "90_cleanup"
E = C.E + "/" + SUB
os.makedirs(E, exist_ok=True)
BASELINE = (C.S + "/../wp11/final-export.rsc")
res = {"checks": {}, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                          time.gmtime())}


def ck(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:2000]}
    print("%-52s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def save(name, text):
    p = os.path.join(E, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def main():
    log = open(E + "/cli_cleanup.log", "w", encoding="utf-8")
    s = C.connect(log=log)
    pre = s.run("/export terse", timeout=90)
    save("export_pre_cleanup.rsc", pre)
    cmds = [
        '/interface ovpn-client remove [find where name~"b55"]',
        '/interface mesh port remove [find where mesh~"b55"]',
        '/interface mesh remove [find where name~"b55"]',
        '/interface bridge port remove [find where bridge~"b55"]',
        '/interface bridge vlan remove [find where bridge~"b55"]',
        '/interface bridge mdb remove [find where bridge~"b55"]',
        '/interface bridge host remove [find where bridge~"b55"]',
        '/interface bridge remove [find where name~"b55"]',
        '/interface vlan remove [find where name~"b55"]',
        '/ip firewall filter remove [find where comment~"b55"]',
        '/ipv6 firewall filter remove [find where comment~"b55"]',
        '/ip address remove [find where comment~"b55"]',
        '/certificate remove [find]',
        '/file remove [find]',
        '/interface bridge settings set use-ip-firewall=no',
        '/interface bridge settings set allow-fast-path=yes',
        '/system keymat-provider remove [find where name=default]',
    ]
    outs = {}
    for c in cmds:
        outs[c] = s.run(c, timeout=40)
        log.write("\n>>> %s\n%s\n" % (c, outs[c]))
        log.flush()
        time.sleep(0.4)
    save("cleanup_cmds.json", json.dumps(outs, indent=1))
    time.sleep(1.0)
    post = s.run("/export terse", timeout=90)
    save("export_post_cleanup.rsc", post)

    # ---- export diff vs the established clean baseline ----
    base = ""
    try:
        base = open(BASELINE, encoding="utf-8", errors="replace").read()
    except OSError:
        pass
    d_post = C.export_diff(post or "", base) if base else None
    d_pre = C.export_diff(post or "", pre or "")
    save("export_diff_stats.json", json.dumps(
        {"vs_baseline": d_post, "pre_to_post": d_pre}, indent=1))
    ck("export_post_vs_baseline_0_0",
       bool(d_post) and d_post["n_added"] == 0 and d_post["n_removed"] == 0,
       d_post)
    ck("export_post_no_b55_residue", "b55" not in (post or ""), (post or "")[:400])
    res["export_pre_to_post"] = d_pre

    # ---- object emptiness spot ----
    checks = {}
    for key, cmd in (
            ("ovpn_client", "/interface ovpn-client print"),
            ("bridge", "/interface bridge print"),
            ("mesh", "/interface mesh print"),
            ("certificates", "/certificate print"),
            ("files", "/file print"),
            ("ip_firewall", "/ip firewall filter print"),
            ("ipv6_firewall", "/ipv6 firewall filter print")):
        checks[key] = s.run(cmd, timeout=40)
    save("emptiness.json", json.dumps(checks, indent=1))
    ck("objects_empty_after_cleanup",
       all(not (v or "").strip() for v in checks.values()),
       {k: (v or "").strip()[:80] for k, v in checks.items()})

    resou = s.run("/system resource print", timeout=40)
    save("resource_final.txt", resou)
    ws = re.search(r"write-sect-since-reboot:\s*(\d+)", resou or "")
    wt = re.search(r"write-sect-total:\s*(\d+)", resou or "")
    ck("write_sect_final_0_0",
       bool(ws and wt and ws.group(1) == "0" and wt.group(1) == "0"),
       "since=%s total=%s" % (ws.group(1) if ws else "?",
                              wt.group(1) if wt else "?"))
    try:
        s.close()
    except Exception:
        pass
    log.close()

    # ---- Linux-side fixture removal (RAM-only) ----
    dbg = C.dbg("busybox ip link set tap0 nomaster 2>/dev/null; "
                "busybox ip link del tap0 2>/dev/null; echo TAPDEL=$?; "
                "rmmod tun 2>/dev/null; echo TUNRM=$?; "
                "umount /sys/kernel/debug 2>/dev/null; echo UMNT=$?; "
                "echo NETS:$(ls /sys/class/net/ | tr '\\n' ','); "
                "echo TUNCNT:$(grep -c '^tun ' /proc/modules)", timeout=25)[0]
    save("linux_fixture_cleanup.txt", dbg)
    mn = re.search(r"NETS:([^\n]*)", dbg or "")
    nets = mn.group(1).split(",") if mn else []
    ck("tap0_removed_tun_unloaded",
       "tap0" not in nets and "TUNCNT:0" in (dbg or ""), nets[-8:])

    dmesg = C.dbg("dmesg", timeout=25)[0] or ""
    crash = C.crash_lines(dmesg)
    save("dmesg_final_crash_scan.txt", "\n".join(crash) or "(none)")
    ck("dmesg_final_0_crash", not crash, "; ".join(crash[:5]))
    ser = C.serial_text()
    ccrash = C.crash_lines(ser)
    save("serial_final_crash_scan.txt", "\n".join(ccrash) or "(none)")
    ck("serial_final_0_crash", not ccrash, "; ".join(ccrash[:5]))

    res["ok"] = all(v["ok"] for v in res["checks"].values())
    C.saved_json(SUB, "cleanup_result.json", res)
    print("CLEANUP %s (%d/%d)" % (
        "PASS" if res["ok"] else "FAIL",
        sum(1 for v in res["checks"].values() if v["ok"]),
        len(res["checks"])))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
