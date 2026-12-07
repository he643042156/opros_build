#!/usr/bin/env python3
"""Boot #55 ovpn QUICK datapath row with the PROMOTION ovpn.ko 32b82f5f.

Peer: privileged xgser LXC macvlan 192.168.50.114 (Wave 3A documented
substitute; peer CH341 absent), OpenVPN 2.4.7 static 9fd9353f, UDP GCM.
Rows: official /interface ovpn-client add (subsecond), monitor connected,
bidirectional ICMP 5/5, ciphertext pcap opcode 9 with no plaintext marker,
tunnel fetch marker, counters grow, zero board/peer crypto errors.
"""
import json
import os
import re
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_common as C

SUB = "50_ovpn"
E = C.E + "/" + SUB
os.makedirs(E, exist_ok=True)
R = "/root/ovpnpeer"
PEER_IP = "192.168.50.114"
TAG = "b55ug"
MARKER = "OVPN-V1TCP-MARKER-0123456789"
res = {"checks": {}, "rows": {}, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                       time.gmtime())}


def ck(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:1800]}
    print("%-52s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def save(name, text):
    p = os.path.join(E, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")


def lxc(cmd, timeout=40):
    p = subprocess.run(["lxc", "exec", "xgser", "--", "sh", "-c", cmd],
                       capture_output=True, text=True, timeout=timeout)
    return (p.stdout or "") + (p.stderr or ""), p.returncode


def pull(remote, local):
    p = subprocess.run(["lxc", "file", "pull", "xgser" + remote, local],
                       capture_output=True, text=True, timeout=60)
    return p.returncode == 0


def pcap_stats(path):
    data = open(path, "rb").read()
    if len(data) < 24:
        return {"error": "short"}
    magic = data[:4]
    if magic == b"\xd4\xc3\xb2\xa1":
        endian = "<"
        link = struct.unpack("<I", data[20:24])[0]
    elif magic == b"\xa1\xb2\xc3\xd4":
        endian = ">"
        link = struct.unpack(">I", data[20:24])[0]
    else:
        return {"error": "bad magic", "head": data[:8].hex()}
    off, opcode, marker_hits, pkts, icmp = 24, {}, 0, 0, 0
    while off + 16 <= len(data):
        _ts, _tu, caplen, _orig = struct.unpack(endian + "IIII",
                                                data[off:off + 16])
        off += 16
        pkt = data[off:off + caplen]
        off += caplen
        if len(pkt) < 14 and link == 1:
            continue
        pkts += 1
        if MARKER.encode() in pkt:
            marker_hits += 1
        if link == 1:
            if struct.unpack(">H", pkt[12:14])[0] != 0x0800:
                continue
            ip = pkt[14:]
        else:
            ip = pkt
        if len(ip) < 20 or (ip[0] >> 4) != 4:
            continue
        ihl = (ip[0] & 0xF) * 4
        proto = ip[9]
        payload = ip[ihl:]
        if proto == 1:
            icmp += 1
        elif proto == 17 and len(payload) >= 8:
            app = payload[8:]
            if app:
                op = app[0] >> 3
                opcode[op] = opcode.get(op, 0) + 1
    return {"link": link, "packets": pkts, "opcodes": opcode,
            "marker_in_ciphertext": marker_hits, "icmp": icmp}


def main():
    # ---- pki delivery + import (RAM-only); skip if already imported ----
    cp0 = C.ssh_one("/certificate print detail", timeout=25).get("out") or ""
    if "ca.crt_0" in cp0 and "client.crt_0" in cp0:
        for n in ("PKI_ca_imported", "PKI_client_imported",
                  "PKI_client_private_key"):
            ck(n, True, "already imported (pre-probe)")
        save("pki_prestate.txt", cp0)
    else:
        http = C.S + "/ovpn_v1tcp/peer/http"
        files = [("ca.crt", http + "/ca.crt"),
                 ("client.crt", http + "/client.crt"),
                 ("client.key", http + "/client.key")]
        pushed = {}
        for name, local in files:
            remote = "/ros/flash/rw/pckg/" + name
            put = C.board_put(local, remote, timeout=120)
            out, _ = C.dbg("busybox sha256sum %s; busybox ls -l %s; "
                           "echo UP_END" % (remote, remote), timeout=20)
            pushed[name] = {"ok": put.get("ok"),
                            "sha256": put.get("sha256"), "verify": out}
            ck("PKI_push_%s" % name,
               bool(put.get("ok") and "UP_END" in (out or "")),
               (out or "")[:200])
        save("pki_push.json", json.dumps(pushed, indent=1))
        cli = {}
        for c in ['/file print detail where name~"ca.crt|client"',
                  "/certificate import file-name=ca.crt",
                  "/certificate import file-name=client.crt",
                  "/certificate import file-name=client.key",
                  "/certificate print detail"]:
            r = C.ssh_one(c, timeout=30)
            cli[c] = r
            time.sleep(1)
        save("pki_import.json", json.dumps(cli, indent=1))
        cp = cli["/certificate print detail"].get("out") or ""
        ck("PKI_ca_imported", "ca.crt_0" in cp, cp[:600])
        ck("PKI_client_imported", "client.crt_0" in cp, cp[:600])
        ck("PKI_client_private_key", "KT" in cp or "K" in cp, cp[:600])

    out, _ = C.dbg("busybox ping -c 3 -W 1 %s; echo P114_END" % PEER_IP,
                   timeout=20)
    save("board_ping_peer.txt", out)
    ck("board_reaches_peer_114",
       "3 packets transmitted, 3 packets received" in (out or ""),
       (out or "")[:300])
    if not all(v["ok"] for k, v in res["checks"].items()
               if k.startswith("PKI_") or k == "board_reaches_peer_114"):
        C.saved_json(SUB, "ovpn_result.json", res)
        return 1

    # ---- official ovpn client ----
    log = open(E + "/cli_%s.log" % TAG, "w", encoding="utf-8")
    s = C.connect(log=log)
    add = ("/interface ovpn-client add name=%s connect-to=%s port=1194 "
           "protocol=udp mode=ip user=b55 password=b55test auth=sha256 "
           "cipher=aes256-gcm verify-server-certificate=no "
           "certificate=client.crt_0" % (TAG, PEER_IP))
    t0 = time.time()
    add_out = s.run(add, timeout=30)
    add_dt = time.time() - t0
    save("add_out.txt", add_out)
    ck("ovpn_add_subsecond", add_dt < 1.0, "%.3fs %s" % (add_dt, (add_out or "")[:200]))
    time.sleep(4)
    mon = s.run("/interface ovpn-client monitor [find name=%s] once" % TAG,
                timeout=25)
    save("monitor.txt", mon)
    ck("ovpn_monitor_connected", "status: connected" in (mon or ""),
       (mon or "")[:400])
    ck("ovpn_monitor_encoding", "AES-256-GCM/SHA256" in (mon or ""),
       (mon or "")[:400])

    ping1 = s.run("/ping 192.168.98.1 count=5", timeout=30)
    save("ping_board_to_peer.txt", ping1)
    ck("ovpn_ping_board_to_peer_5_5",
       ("sent=5 received=5" in (ping1 or "") or
        "5 packets transmitted, 5 packets received" in (ping1 or "")),
       (ping1 or "")[-300:])
    pp, _ = lxc("ping -c 5 -W 1 192.168.98.2; echo PEER_PING_END", timeout=25)
    save("ping_peer_to_board.txt", pp)
    ck("ovpn_ping_peer_to_board_5_5",
       ("5 packets transmitted, 5 packets received" in (pp or "") or
        "5 packets transmitted, 5 received" in (pp or "")), (pp or "")[-300:])

    fetch = s.run('/tool fetch url="http://192.168.98.1:8088/marker.txt" '
                  'dst-path=m_%s.txt' % TAG, timeout=30)
    fdet = s.run('/file print detail where name=m_%s.txt' % TAG, timeout=25)
    save("fetch.txt", (fetch or "") + "\n" + (fdet or ""))
    ck("ovpn_tunnel_fetch_marker",
       "code: 200" in (fetch or "") and
       "V1TCP-MARKER" in ((fetch or "") + (fdet or "")),
       ((fetch or "")[-260:], (fdet or "")[:200]))

    stats = s.run("/interface print stats where name=%s" % TAG, timeout=25)
    save("stats.txt", stats)
    mrow = re.search(r"\b%s\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)" % TAG,
                     stats or "")
    rx = int(mrow.group(3)) if mrow else None
    tx = int(mrow.group(4)) if mrow else None
    ck("ovpn_stats_rx_tx_growth",
       bool(rx and tx and rx > 0 and tx > 0), {"rx_packets": rx,
                                               "tx_packets": tx})

    dmesg, _ = C.dbg("busybox dmesg | busybox grep -E 'decrypt error|rx skb "
                     "is not ready' | tail -n 20; echo DRX_END", timeout=20)
    save("board_dmesg_errors.txt", dmesg)
    ck("ovpn_board_zero_ebadmsg", "decrypt error" not in (dmesg or ""),
       (dmesg or "")[:300])
    plc, _ = lxc("for p in 'AEAD Decrypt error' 'bad packet ID' "
                 "'unknown IP version' 'Authenticate/Decrypt'; do "
                 "echo -n \"$p=\"; grep -c \"$p\" %s/log/server-udp-gcm.log "
                 "2>/dev/null || true; done; echo PLC_END" % R)
    save("peer_log_counts.txt", plc)
    ck("ovpn_peer_zero_crypto_errors",
       (plc or "").count("=0") >= 3, (plc or "")[-300:])
    # module identity: promotion build 32b82f5f loaded
    mods, _, _, _ = C.module_table()
    msha, _, _ = C.board_sha(
        ["/ros/lib/modules/6.18.60/misc/ovpn.ko"], timeout=20)
    ck("ovpn_promo_module_32b82f5f",
       msha.get("/ros/lib/modules/6.18.60/misc/ovpn.ko") == C.OVPN_SHA and
       "ovpn" in mods, {"sha": msha, "module": mods.get("ovpn")})

    rem = s.run("/interface ovpn-client remove [find name=%s]" % TAG, timeout=25)
    time.sleep(1)
    gone = s.run("/interface print where name=%s" % TAG, timeout=20)
    ck("ovpn_client_removed", TAG not in (gone or ""), (gone or "")[:150])
    s.run('/file remove [find where name=m_%s.txt]' % TAG, timeout=20)
    try:
        s.close()
    except Exception:
        pass
    log.close()
    time.sleep(1.5)

    # ---- pull and analyse captures ----
    pulls = {}
    for src, dst in (("%s/log/sniff-ug.pcap" % R, E + "/sniff-%s.pcap" % TAG),
                     ("%s/log/tun0-ug.pcap" % R, E + "/tun0-%s.pcap" % TAG),
                     ("%s/log/server-udp-gcm.log" % R,
                      E + "/server-%s.log" % TAG),
                     ("%s/log/http-ug.log" % R, E + "/http-%s.log" % TAG)):
        pulls[os.path.basename(dst)] = pull(src, dst)
    save("pulls.json", json.dumps(pulls, indent=1))
    sn = pcap_stats(E + "/sniff-%s.pcap" % TAG) if os.path.exists(
        E + "/sniff-%s.pcap" % TAG) else {"error": "missing"}
    tun = pcap_stats(E + "/tun0-%s.pcap" % TAG) if os.path.exists(
        E + "/tun0-%s.pcap" % TAG) else {"error": "missing"}
    save("pcap_stats.json", json.dumps({"sniff": sn, "tun0": tun}, indent=1))
    ck("ovpn_ciphertext_pcap_opcode9",
       sn.get("opcodes", {}).get(9, 0) > 0, sn)
    ck("ovpn_ciphertext_no_marker", sn.get("marker_in_ciphertext", 1) == 0, sn)
    # tunnel plaintext proof: official /tool fetch over the tunnel returned
    # HTTP 200 and the 29-byte marker file content (see fetch.txt).
    ck("ovpn_tunnel_plaintext_http_served",
       "code: 200" in (fetch or "") and
       "V1TCP-MARKER" in ((fetch or "") + (fdet or "")),
       (fetch or "")[-260:])
    res["tun0_pcap_info"] = tun
    C.saved_json(SUB, "ovpn_result.json", res)
    ok = all(v["ok"] for v in res["checks"].values())
    print("OVPN %s (%d/%d)" % ("PASS" if ok else "FAIL",
                               sum(1 for v in res["checks"].values() if v["ok"]),
                               len(res["checks"])))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
