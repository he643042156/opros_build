#!/usr/bin/env python3
"""Boot #55 delivered-set spot rows on kernel #149 promo FIT.

  - bridge2 hardware FDB spot on lan2 (working port; lan3 excluded)
  - C5 switch ATU count/table/truncated/seq (3 reads)
  - C6 static FDB add -> ATU hit; remove -> ATU gone
  - mesh control-plane spot on lan2
  - S-11 spot rows (bridge / ip firewall / ipv6 firewall / resource /
    ethernet monitor)
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_common as C

SUB = "40_spot"
E = C.E + "/" + SUB
os.makedirs(E, exist_ok=True)
res = {"checks": {}, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                          time.gmtime())}
BR = "b55fdb"
MAC = "02:DD:57:38:C6:55"
MESH = "b55m"
log_path = E + "/cli_transcript_spot.log"


def ck(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:1500]}
    print("%-52s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def save(name, text):
    p = os.path.join(E, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")


def atu():
    out, _ = C.dbg("busybox cat /sys/kernel/debug/en7581_gsw/atu", timeout=30)
    return out or ""


def main():
    log = open(log_path, "w", encoding="utf-8")
    s = C.connect(log=log)

    def q(cmd, timeout=30):
        out, dt, err = C.q(s, cmd, timeout)
        log.write("\n>>> %s\n%s\n" % (cmd, out))
        log.flush()
        return out or "", err

    # ---- dismantle the datapath bridge fixture ----
    q('/interface bridge port remove [find where comment~"b55-dp"]', 30)
    q('/interface bridge remove [find where name=b55br]', 30)
    C.dbg("busybox ip link set tap0 nomaster 2>/dev/null; "
          "busybox ip link set tap0 down 2>/dev/null; true", timeout=20)
    time.sleep(1.0)

    # ---- bridge2 hardware FDB spot on lan2 ----
    out_add, _ = q('/interface bridge add name=%s protocol-mode=none '
                   'comment=b55-fdb' % BR, 30)
    out_port, _ = q('/interface bridge port add bridge=%s interface=lan2 '
                    'comment=b55-fdb' % BR, 30)
    port_print, _ = q('/interface bridge port print detail where bridge=%s'
                      % BR, 30)
    atu0 = atu()
    q('/interface bridge host add mac-address=%s bridge=%s interface=lan2 '
      'comment=b55-fdb' % (MAC, BR), 30)
    host_print, _ = q('/interface bridge host print detail where '
                      'mac-address=%s' % MAC, 30)
    atu1 = atu()
    save("atu_before.txt", atu0)
    save("atu_after_add.txt", atu1)
    macu = MAC.upper()
    ck("SPOT_bridge_port_lan2", "lan2" in (port_print or ""),
       (port_print or "")[:250])
    ck("SPOT_bridge_host_config", macu in (host_print or "").upper(),
       (host_print or "")[:250])
    ck("SPOT_bridge_atu_static_hit",
       macu in (atu1 or "").upper(), [l for l in atu1.splitlines()
                                      if macu in l.upper()][:2])
    q('/interface bridge host remove [find where mac-address=%s]' % MAC, 30)
    atu2 = atu()
    save("atu_after_remove.txt", atu2)
    ck("SPOT_bridge_atu_gone", macu not in (atu2 or "").upper(),
       [l for l in atu2.splitlines() if macu in l.upper()][:2])

    # ---- C5 ATU count/table/truncated/seq x3 ----
    seqs = []
    for i in range(3):
        a = atu()
        save("c5_atu_%d.txt" % i, a)
        m = re.search(r"count=(\d+) table=(\d+) truncated=(\d+) seq=(\d+)", a)
        if m:
            seqs.append({"count": int(m.group(1)), "table": int(m.group(2)),
                         "truncated": int(m.group(3)),
                         "seq": int(m.group(4))})
        time.sleep(0.4)
    ck("SPOT_C5_atu_table_2048_truncated_0",
       len(seqs) == 3 and all(s["table"] == 2048 and s["truncated"] == 0
                              for s in seqs), json.dumps(seqs))
    ck("SPOT_C5_atu_seq_advances",
       len(seqs) == 3 and seqs[0]["seq"] < seqs[1]["seq"] < seqs[2]["seq"],
       json.dumps([s["seq"] for s in seqs]))
    ck("SPOT_C6_static_fdb_atu", "SPOT_bridge_atu_static_hit" in res["checks"]
       and res["checks"]["SPOT_bridge_atu_static_hit"]["ok"])

    # cleanup bridge
    q('/interface bridge host remove [find where comment=b55-fdb]', 20)
    q('/interface bridge port remove [find where comment=b55-fdb]', 20)
    q('/interface bridge remove [find where name=%s]' % BR, 20)

    # ---- mesh control-plane spot on lan2 ----
    m_add, _ = q('/interface mesh add name=%s' % MESH, 30)
    m_port, _ = q('/interface mesh port add interface=lan2 mesh=%s '
                  'comment=b55-mesh' % MESH, 30)
    m_print, _ = q('/interface mesh port print detail where mesh=%s' % MESH, 30)
    m_stats, _ = q('/interface mesh print stats where name=%s' % MESH, 30)
    save("mesh_port_print.txt", m_print)
    save("mesh_stats.txt", m_stats)
    ck("SPOT_mesh_port_control_plane",
       "lan2" in (m_print or "") and
       "active-port-type=ethernet-bridge" in (m_print or ""),
       (m_print or "")[:400])
    q('/interface mesh port remove [find where comment=b55-mesh]', 20)
    q('/interface mesh remove [find where name=%s]' % MESH, 20)

    # ---- S-11 spot rows (official CLI lifecycle) ----
    s11 = {}
    s11["br_add"] = q('/interface bridge add name=b55s11 protocol-mode=none '
                      'comment=b55-s11', 30)[0]
    s11["br_print"] = q('/interface bridge print where name=b55s11', 30)[0]
    s11["br_remove"] = q('/interface bridge remove [find where name=b55s11]',
                         30)[0]
    s11["ip_add"] = q('/ip firewall filter add chain=forward action=accept '
                      'comment=b55-s11', 30)[0]
    s11["ip_print"] = q('/ip firewall filter print stats where '
                        'comment=b55-s11', 30)[0]
    s11["ip_remove"] = q('/ip firewall filter remove [find where '
                         'comment=b55-s11]', 30)[0]
    s11["ip6_add"] = q('/ipv6 firewall filter add chain=forward action=accept '
                       'comment=b55-s11', 30)[0]
    s11["ip6_print"] = q('/ipv6 firewall filter print stats where '
                         'comment=b55-s11', 30)[0]
    s11["ip6_remove"] = q('/ipv6 firewall filter remove [find where '
                          'comment=b55-s11]', 30)[0]
    s11["resource"] = q('/system resource print', 30)[0]
    s11["monitor"] = q('/interface ethernet monitor lan2 once', 30)[0]
    save("s11_spot.json", json.dumps(s11, indent=1))
    ck("SPOT_S11_bridge_lifecycle",
       "b55s11" in (s11["br_print"] or "") and
       "error" not in (s11["br_add"] or "").lower(), s11["br_print"][:200])
    ck("SPOT_S11_ip_firewall_lifecycle",
       "b55-s11" in (s11["ip_print"] or "") and
       "error" not in (s11["ip_add"] or "").lower(), s11["ip_print"][:200])
    ck("SPOT_S11_ipv6_firewall_lifecycle",
       "b55-s11" in (s11["ip6_print"] or "") and
       "error" not in (s11["ip6_add"] or "").lower(), s11["ip6_print"][:200])
    m = re.search(r"write-sect-since-reboot:\s*(\d+)", s11["resource"] or "")
    mt = re.search(r"write-sect-total:\s*(\d+)", s11["resource"] or "")
    ck("SPOT_S11_resource_write_sect_0_0",
       bool(m and mt and m.group(1) == "0" and mt.group(1) == "0"),
       "since=%s total=%s" % (m.group(1) if m else "?",
                              mt.group(1) if mt else "?"))
    ck("SPOT_S11_ethernet_monitor", "status:" in (s11["monitor"] or "") or
       "name:" in (s11["monitor"] or ""), (s11["monitor"] or "")[:250])

    q('/interface bridge print', 20)
    try:
        s.close()
    except Exception:
        pass
    log.close()
    res["ok"] = all(v["ok"] for v in res["checks"].values())
    C.saved_json(SUB, "spot_result.json", res)
    print("SPOT %s (%d/%d)" % (
        "PASS" if res["ok"] else "FAIL",
        sum(1 for v in res["checks"].values() if v["ok"]),
        len(res["checks"])))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
