#!/usr/bin/env python3
"""Boot #55 G1: promotion boot health on hardware (kernel #149 promo FIT).

Checks: banner #149, tftp bytes, 22-module boot order, 27 delivery modules
present with manifest hashes, on-demand 5 loaded, bridge2_netfilter first
hardware load, dmesg/serial crash scan, write-sect 0/0, capacity, identity.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_common as C

SUB = "10_g1"
res = {"checks": {}, "errors": [], "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                       time.gmtime())}


def ck(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:2000]}
    print("%-52s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def q(s, cmd, timeout=30):
    try:
        out, dt, err = C.q(s, cmd, timeout)
        return out or "", err
    except Exception as ex:  # noqa: BLE001
        return "", repr(ex)


def main():
    t0 = time.time()
    up, dt = C.wait_board(240)
    ck("board_ssh_reachable", up, "after %.0fs" % dt)
    if not up:
        C.saved_json(SUB, "g1_result.json", res)
        return 1

    ser = C.serial_text()
    C.save(SUB, "serial_excerpt.txt", ser[-200000:])
    drv = C.driver_log_text()
    C.save(SUB, "boot_driver_events.txt", drv)
    m = re.search(r"Linux version 6\.18\.60[^\n]*#149", ser)
    ck("serial_banner_kernel_149", bool(m), m.group(0) if m else "no banner")
    m2 = re.search(r"tftp_bytes=(\d+)", drv)
    ck("tftp_bytes_116846255", bool(m2 and m2.group(1) == "116846255"),
       m2.group(1) if m2 else "missing")
    m3 = re.search(r"relay_C001[^\n]*hex=([0-9a-f]+)", drv)
    ck("relay_identity_pre_c110", bool(m3 and
       m3.group(1).startswith("c110")), m3.group(1) if m3 else "missing")

    # crash scan must be done on the boot-window serial before user log noise
    ser_crash = C.crash_lines(ser)
    C.save(SUB, "serial_crash_scan.txt", "\n".join(ser_crash) or "(none)")
    ck("serial_boot_0_oops_warn_bug", not ser_crash,
       "; ".join(ser_crash[:5]))

    s = C.connect()
    try:
        # ---- official CLI baseline ----
        outs = {}
        for name, cmd, to in (
                ("uname", "/system resource print", 40),
                ("identity", "/system identity print", 30),
                ("routerboard", "/system routerboard print", 30),
                ("eth", "/interface ethernet print detail", 40),
                ("monitor", "/interface ethernet monitor once", 45),
                ("interfaces", "/interface print", 40),
                ("bridge_settings", "/interface bridge settings print", 30)):
            out, err = q(s, cmd, to)
            outs[name] = out
            C.save(SUB, "cli_%s.txt" % name, out)
        C.save(SUB, "cli_all.txt", "\n\n".join(
            "##### %s\n%s" % (k, v) for k, v in outs.items()))

        ws = re.search(r"write-sect-since-reboot:\s*(\d+)",
                       outs.get("uname", ""))
        wt = re.search(r"write-sect-total:\s*(\d+)", outs.get("uname", ""))
        ck("write_sect_0_0", bool(ws and wt and ws.group(1) == "0" and
                                  wt.group(1) == "0"),
           "since=%s total=%s" % (ws.group(1) if ws else "?",
                                  wt.group(1) if wt else "?"))
        free = re.search(r"free-hdd-space:\s*([0-9.]+)([KMG]iB)",
                         outs.get("uname", ""))
        ck("rootfs_capacity_visible", bool(free),
           free.group(0) if free else "no free-hdd-space")
        ck("identity_boardname", "xg-040g-md" in
           (outs.get("identity", "") + ser), "")
        m_eth = re.search(r"name=\"ether3\".*?mac-address=([0-9A-F:]+)",
                          outs.get("eth", ""), re.S)
        ck("ether3_mac_identity", bool(m_eth and
           m_eth.group(1).upper() == "02:DD:57:D4:B6:F8"),
           m_eth.group(1) if m_eth else "missing")

        # ---- kernel/compat side ----
        d_uname, _ = C.dbg("busybox uname -a", timeout=15)
        C.save(SUB, "compat_uname.txt", d_uname)
        ck("uname_6_18_60_149", "6.18.60" in d_uname and "#149" in d_uname,
           d_uname.strip()[:160])

        mods, order, raw_mods, _ = C.module_table()
        C.save(SUB, "proc_modules.txt", raw_mods)
        # Official userspace unloads unused xt_physdev/xt_misc after the
        # refcnt-0 window (W2-D3 §6.2); the reload-parity row re-loads them.
        UNLOADED_KNOWN = {"xt_physdev", "xt_misc"}
        missing_boot = [m for m in C.BOOT_ORDER
                        if C.MODNAME.get(m, m) not in mods]
        missing_unexpected = [m for m in missing_boot
                              if m not in UNLOADED_KNOWN]
        ck("boot_modules_22_loaded_or_known_unload", not missing_unexpected,
           "present=%d missing=%s known_unload=%s" % (
               22 - len(missing_boot), missing_unexpected,
               [m for m in missing_boot if m in UNLOADED_KNOWN]))
        by_name = {C.MODNAME.get(m, m): m for m in C.BOOT_ORDER}
        order_now = [by_name[n] for n in order if n in by_name]
        expect_now = [m for m in C.BOOT_ORDER if m not in UNLOADED_KNOWN]
        ck("boot_order_subsequence_exact",
           order_now[:len(expect_now)] == expect_now,
           "got=%s" % ",".join(order_now))
        ck("xt_physdev_xt_misc_refcnt0_unload_known",
           all(m in missing_boot for m in UNLOADED_KNOWN),
           "known official unload after boot; reload parity in 30_datapath")
        ck("bridge2_before_bridge2_netfilter",
           "bridge2" in order and "bridge2_netfilter" in order and
           order.index("bridge2") < order.index("bridge2_netfilter"),
           "idx b2=%s bnf=%s" % (order.index("bridge2") if "bridge2" in order
                                 else -1,
                                 order.index("bridge2_netfilter")
                                 if "bridge2_netfilter" in order else -1))
        ck("switch_before_bridge2",
           "switch" in order and order.index("switch") < order.index("bridge2")
           if "bridge2" in order else False)
        ck("nf_tables_loaded_early", "nf_tables" in mods,
           mods.get("nf_tables", {}))

        # dmesg: bridge firewalling registered (first time on hardware)
        dmesg, _ = C.dbg("dmesg", timeout=25)
        C.save(SUB, "dmesg_boot.txt", dmesg)
        ck("bridge_firewalling_registered",
           "Bridge firewalling registered" in dmesg,
           "found" if "Bridge firewalling registered" in dmesg else "absent")
        crash = C.crash_lines(dmesg)
        C.save(SUB, "dmesg_crash_scan.txt", "\n".join(crash) or "(none)")
        ck("dmesg_boot_0_oops_warn_bug", not crash, "; ".join(crash[:5]))

        # ---- 27 module bytes on board ----
        paths = ["/ros/lib/modules/6.18.60/" + C.REL[n] for n in C.REL]
        shas, raw_sha, _ = C.board_sha(paths)
        C.save(SUB, "module_sha_board.txt", raw_sha)
        bad = [n for n in C.REL if shas.get(
            "/ros/lib/modules/6.18.60/" + C.REL[n]) != C.HASH.get(n)]
        # modules without a HASH entry (bridge2_netfilter etc. all present)
        missing = [n for n in C.REL if (
            "/ros/lib/modules/6.18.60/" + C.REL[n]) not in shas]
        ck("modules_27_real_bytes_match", len(missing) == 0 and len(bad) == 0,
           "missing=%s mismatched=%s" % (missing, bad))
        # view spot: flat + chroot-flat for the four critical modules
        vpaths = []
        for n in ("bridge2", "bridge2_netfilter", "ebtables", "ovpn",
                  "xt_physdev", "nf_tables"):
            vp = ["/ros/lib/modules/6.18.60/%s.ko" % n,
                  "/lib/modules/6.18.60/" + C.REL[n],
                  "/lib/modules/6.18.60/%s.ko" % n]
            if n not in C.ONDEMAND:
                vp.insert(0, "/ros/%s.ko" % n)
            vpaths += vp
        vshas, vraw, _ = C.board_sha(vpaths)
        C.save(SUB, "module_view_sha_board.txt", vraw)
        vbad = [p for p in vpaths if vshas.get(p) !=
                C.HASH.get(p.split("/")[-1].replace(".ko", ""))]
        ck("critical_view_symlinks_ok", not vbad, "bad=%s" % vbad[:6])

        # tun.ko identity (ram-only datapath fixture; not in 27 set)
        tsha, traw, _ = C.board_sha(["/ros/tun.ko"])
        C.save(SUB, "tun_identity.txt", traw)
        ck("tun_ko_identity", tsha.get("/ros/tun.ko") == C.TUN_SHA,
           tsha.get("/ros/tun.ko"))

        # ---- on-demand 5 load on hardware ----
        slhc_path = ("/ros/lib/modules/6.18.60/"
                     "kernel/drivers/net/slip/slhc.ko")
        loads = []
        if "slhc" not in mods:
            out, _ = C.dbg("insmod %s; echo RC=$?" % slhc_path, timeout=20)
            loads.append(("slhc", out))
        for n in ("ppp_generic", "mesh", "ovpn", "macsec", "bonding"):
            rp = "/ros/lib/modules/6.18.60/" + C.REL[n]
            out, _ = C.dbg("insmod %s; echo RC=$?" % rp, timeout=25)
            loads.append((n, out))
        C.save(SUB, "ondemand_load.txt", "\n\n".join(
            "%s: %s" % (a, b) for a, b in loads))
        mods2, order2, raw2, _ = C.module_table()
        C.save(SUB, "proc_modules_after_ondemand.txt", raw2)
        missing2 = [n for n in C.ONDEMAND if n not in mods2]
        ck("ondemand_5_loaded", not missing2, "missing=%s" % missing2)
        ck("ppp_generic_dep_slhc", "slhc" in mods2,
           "slhc=%s" % mods2.get("slhc", {}))
        ck("ovpn_module_sha32b82f5f_loaded",
           mods2.get("ovpn", {}).get("size") is not None,
           mods2.get("ovpn", {}))
        # ppp_generic must resolve its dependency and stay Live
        ck("ppp_generic_state_live",
           mods2.get("ppp_generic", {}).get("state") == "Live",
           mods2.get("ppp_generic", {}))

        dmesg2, _ = C.dbg("dmesg", timeout=25)
        crash2 = C.crash_lines(dmesg2)
        C.save(SUB, "dmesg_after_ondemand.txt", dmesg2)
        ck("dmesg_after_loads_clean", not crash2, "; ".join(crash2[:5]))

        # nf_tables functional pre-check: official rule add accepted and the
        # native dumps show the ebt tables; IPv4 entry truth is proven in the
        # datapath rows via official counters + /ros/iptdump.
        out, err = q(s, "/ip firewall filter add chain=forward "
                        "action=accept comment=b55-g1-nft", 30)
        stats, _ = q(s, "/ip firewall filter print stats "
                        "where comment=b55-g1-nft", 30)
        C.save(SUB, "nft_first_rule.txt",
               out + "\nSTATS:\n" + stats + "\nERR=" + str(err))
        time.sleep(0.7)
        nft, _ = C.dbg("/ros/iptdump 2>&1 | head -40; "
                       "echo ---; /ros/iptdump2 2>&1 | head -30",
                       timeout=25)
        C.save(SUB, "nft_iptdump.txt", nft)
        q(s, "/ip firewall filter remove [find where comment=b55-g1-nft]", 30)
        ck("nf_tables_rule_add_accepted",
           "error" not in (out or "").lower() and "b55-g1-nft" in (stats or ""),
           (stats or out or "")[:300])
        ck("ebt_tables_present_in_kernel",
           "ebt table=filter" in (nft or ""), (nft or "")[:300])

        res["module_order"] = order2
        res["mods"] = mods2
    finally:
        try:
            s.close()
        except Exception:
            pass

    res["duration_s"] = round(time.time() - t0, 1)
    res["ok"] = all(v["ok"] for v in res["checks"].values())
    C.saved_json(SUB, "g1_result.json", res)
    print("G1 %s (%d/%d)" % ("PASS" if res["ok"] else "FAIL",
                             sum(1 for v in res["checks"].values() if v["ok"]),
                             len(res["checks"])))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
