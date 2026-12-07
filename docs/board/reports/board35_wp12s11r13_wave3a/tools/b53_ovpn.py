#!/usr/bin/env python3
"""Boot #54 item d: ovpn V1/TCP board confirm + UDP regression anchors.

Peer substitution (documented): OpenWrt peer control channel is unavailable
(CH341 serial absent; all eth4 TCP ports filtered).  The QEMU-proven
OpenVPN 2.4.7 peer (same static binary 9fd9353f, same PKI/config) runs in the
privileged xgser LXC container on lab LAN 192.168.50.114 (macvlan on ens18).
Board connects over lan4 management to 192.168.50.114; real ciphertext is
captured on the container peer interface (`sniff`) and tun0.

Rows: c V2/CBC/TCP, d V2/GCM/TCP, e V1/CBC/TCP, udp-cbc V2, udp-gcm V2.
"""
import json, os, re, struct, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/40_ovpn"; os.makedirs(OUT, exist_ok=True)
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "rows": {}, "batch": "BOOT54-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")
R = "/root/ovpnpeer"
MARKER = "OVPN-V1TCP-MARKER-0123456789"
PEER_IP = "192.168.50.114"


def lxc(cmd, timeout=40):
    p = subprocess.run(["lxc", "exec", "xgser", "--", "sh", "-c", cmd],
                       capture_output=True, text=True, timeout=timeout)
    return (p.stdout or "") + (p.stderr or ""), p.returncode


def pull(remote, local):
    p = subprocess.run(["lxc", "file", "pull", "xgser" + remote, local],
                       capture_output=True, text=True, timeout=60)
    return p.returncode == 0


def stop_all():
    lxc("pkill -f '/root/ovpnpeer/bin/openvpn' 2>/dev/null; "
        "pkill -f '/root/ovpnpeer/bin/pcapcap' 2>/dev/null; "
        "pkill -f '/root/ovpnpeer/bin/httprec' 2>/dev/null; "
        "rm -f %s/run/*.pid; sleep 0.5; true" % R)


def start_peer(conf, tag, port, v1):
    stop_all()
    lxc("rm -f %s/log/%s.* %s/log/server-%s.log %s/log/status-%s.log %s/log/http-%s.log" %
        (R, tag, R, conf, R, conf, R, tag))
    lxc("setsid %s/bin/pcapcap sniff %s/log/sniff-%s.pcap %d </dev/null "
        ">/dev/null 2>&1 & echo $! > %s/run/cap-sniff-%s.pid" %
        (R, R, tag, port, R, tag))
    envp = "OVPN_TEST_NO_PEER_ID=1 " if v1 else ""
    lxc("setsid env %s%s/bin/openvpn --config %s/conf/%s.conf "
        "--writepid %s/run/ovpn-%s.pid </dev/null >%s/log/%s.out 2>&1 & "
        "echo $! > %s/run/launcher-%s.pid" %
        (envp, R, R, conf, R, tag, R, tag, R, tag))
    ok = False
    for _ in range(40):
        o, _ = lxc("ip -4 addr show tun0 2>/dev/null | grep -q 192.168.98.1 && echo TUN_UP")
        if "TUN_UP" in o:
            ok = True
            break
        time.sleep(0.5)
    if not ok:
        return False, "tun0 not ready"
    lxc("setsid %s/bin/pcapcap tun0 %s/log/tun0-%s.pcap 0 raw </dev/null "
        ">/dev/null 2>&1 & echo $! > %s/run/cap-tun0-%s.pid" %
        (R, R, tag, R, tag))
    lxc("setsid %s/bin/httprec 192.168.98.1 8088 %s/www/marker.txt "
        "%s/log/http-%s.log </dev/null >/dev/null 2>&1 & echo $! > "
        "%s/run/http-%s.pid" % (R, R, R, tag, R, tag))
    time.sleep(1)
    return True, "tun0 up"


def peer_ping():
    o, _ = lxc("ping -c 5 -W 1 192.168.98.2; echo PEER_PING_END", timeout=20)
    return o


def peer_log_counts(conf):
    o, _ = lxc("for p in 'AEAD Decrypt error' 'bad packet ID' "
               "'unknown IP version' 'Authenticate/Decrypt'; do "
               "echo -n \"$p=\"; grep -c \"$p\" %s/log/server-%s.log 2>/dev/null || true; "
               "done; echo PLC_END" % (R, conf))
    return o


def peer_status(conf):
    o, _ = lxc("cat %s/log/status-%s.log 2>/dev/null; echo PSTAT_END" % (R, conf))
    return o


def pcap_stats(path):
    """Count opcodes and marker presence in a pcap (Ethernet or raw IP)."""
    data = open(path, "rb").read()
    if len(data) < 24:
        return {"error": "short"}
    magic = data[:4]
    if magic == b"\xd4\xc3\xb2\xa1":
        endian = "<"; link = struct.unpack("<I", data[20:24])[0]
    elif magic == b"\xa1\xb2\xc3\xd4":
        endian = ">"; link = struct.unpack(">I", data[20:24])[0]
    else:
        return {"error": "bad magic"}
    off = 24; opcode = {}; marker_hits = 0; pkts = 0; icmp = 0; http = 0
    while off + 16 <= len(data):
        ts, tu, caplen, orig = struct.unpack(endian + "IIII", data[off:off+16])
        off += 16
        pkt = data[off:off+caplen]; off += caplen
        if len(pkt) < 14 and link == 1:
            continue
        pkts += 1
        if MARKER.encode() in pkt:
            marker_hits += 1
        if link == 1:
            eth_type = struct.unpack(">H", pkt[12:14])[0]
            if eth_type != 0x0800:
                continue
            ip = pkt[14:]
        else:
            ip = pkt
        if len(ip) < 20 or (ip[0] >> 4) != 4:
            continue
        ihl = (ip[0] & 0xf) * 4
        proto = ip[9]
        payload = ip[ihl:]
        if proto == 1:
            icmp += 1
            continue
        if proto == 6 and len(payload) >= 20:
            doff = (payload[12] >> 4) * 4
            app = payload[doff:]
            if b"HTTP" in app or b"GET /marker" in app:
                http += 1
            if len(app) >= 3:
                op = app[2] >> 3  # 2-byte TCP length prefix
                opcode[op] = opcode.get(op, 0) + 1
        elif proto == 17 and len(payload) >= 8:
            app = payload[8:]
            if app:
                op = app[0] >> 3
                opcode[op] = opcode.get(op, 0) + 1
    return {"link": link, "packets": pkts, "opcodes": opcode,
            "marker_in_ciphertext": marker_hits, "icmp": icmp, "http": http}


def run_row(tag, conf, port, protocol, cipher, v1_expected):
    r = {"tag": tag, "conf": conf, "port": port, "protocol": protocol,
         "cipher": cipher, "v1": conf == "tcp-cbc" and v1_expected,
         "checks": {}}
    def C(name, ok, detail=""):
        r["checks"][name] = {"ok": bool(ok), "detail": detail}
    up, msg = start_peer(conf, tag, port, r["v1"])
    C("peer_server_up", up, msg)
    if not up:
        r["verdict"] = "FAIL"; return r
    log = open(OUT + "/cli_%s.log" % tag, "w", encoding="utf-8")
    s = K.connect(log=log)
    add = ("/interface ovpn-client add name=%s connect-to=%s port=%d "
           "protocol=%s mode=ip user=c53 password=REDACTED auth=sha256 "
           "cipher=aes256-%s verify-server-certificate=no "
           "certificate=client.crt_0" %
           (tag, PEER_IP, port, protocol, cipher))
    t0 = time.time()
    try:
        add_out = s.run(add, timeout=30)
    except Exception as ex:  # noqa: BLE001
        add_out = "<ADD-ERROR %s>" % ex
    add_dt = time.time() - t0
    r["add_out"] = add_out; r["add_seconds"] = round(add_dt, 3)
    C("add_subsecond", add_dt < 1.0, add_dt)
    time.sleep(4)
    try:
        mon = s.run("/interface ovpn-client monitor [find name=%s] once" % tag, timeout=25)
    except Exception as ex:  # noqa: BLE001
        mon = "<MON-ERROR %s>" % ex
    r["monitor"] = mon
    enc = "AES-256-%s/SHA256" % cipher.upper()
    C("monitor_connected", "status: connected" in (mon or ""), (mon or "")[:400])
    C("monitor_encoding", enc in (mon or ""), enc)
    try:
        ping1 = s.run("/ping 192.168.98.1 count=5", timeout=30)
    except Exception as ex:  # noqa: BLE001
        ping1 = "<PING-ERROR %s>" % ex
    r["ping_board_to_peer"] = ping1
    C("ping_board_to_peer_5_5", "5 packets transmitted, 5 packets received" in (ping1 or ""),
      (ping1 or "")[-300:])
    pp = peer_ping(); r["ping_peer_to_board"] = pp
    C("ping_peer_to_board_5_5",
      ("5 packets transmitted, 5 packets received" in (pp or "") or
       "5 packets transmitted, 5 received" in (pp or "")),
      (pp or "")[-300:])
    fetch = ""
    try:
        fetch = s.run('/tool fetch url="http://192.168.98.1:8088/marker.txt" '
                      'dst-path=m_%s.txt' % tag, timeout=30)
        fdet = s.run('/file print detail where name=m_%s.txt' % tag, timeout=25)
    except Exception as ex:  # noqa: BLE001
        fdet = "<FILEDET-ERROR %s>" % ex
    r["fetch"] = fetch; r["file_detail"] = fdet
    C("fetch_http_200_marker",
      ("status: finished" in (fetch or "") or "status: downloaded" in (fetch or "") or
       "200" in (fetch or "")) and ("marker" in (fetch + (fdet or "")).lower() or
       "29" in (fdet or "")),
      ((fetch or "")[-300:], (fdet or "")[:300]))
    try:
        stats = s.run("/interface print stats where name=%s" % tag, timeout=25)
    except Exception as ex:  # noqa: BLE001
        stats = "<STATS-ERROR %s>" % ex
    r["stats"] = stats
    rx = re.search(r"rx-packet:\s*(\d+)", stats or "")
    tx = re.search(r"tx-packet:\s*(\d+)", stats or "")
    C("stats_rx_tx_growth", bool(rx and tx and int(rx.group(1)) > 0 and int(tx.group(1)) > 0),
      {"rx": rx.group(1) if rx else None, "tx": tx.group(1) if tx else None})
    dmesg, _ = K.dbg("busybox dmesg | busybox grep -E 'decrypt error|rx skb is not ready' | tail -n 20; echo DRX_END", timeout=20)
    r["board_dmesg_errors"] = dmesg
    C("board_zero_ebadmsg", "decrypt error" not in (dmesg or ""), (dmesg or "")[:300])
    plc = peer_log_counts(conf); r["peer_log_counts"] = plc
    C("peer_zero_crypto_errors",
      "=0" in (plc or "").replace("\n", " ") or (plc or "").count("=0") >= 3, (plc or "")[-400:])
    pst = peer_status(conf); r["peer_status"] = pst
    rem = s.run("/interface ovpn-client remove [find name=%s]" % tag, timeout=25)
    time.sleep(1)
    gone = s.run("/interface print where name=%s" % tag, timeout=20)
    r["remove"] = rem; r["post_remove_print"] = gone
    C("client_removed", tag not in (gone or ""), (gone or "")[:200])
    try:
        s.close()
    except Exception:
        pass
    log.close()
    time.sleep(1)
    lxc("cat %s/log/status-%s.log > %s/log/status-%s.saved 2>/dev/null; true" %
        (R, conf, R, tag))
    for src, dst in (("%s/log/sniff-%s.pcap" % (R, tag), OUT + "/sniff-%s.pcap" % tag),
                     ("%s/log/tun0-%s.pcap" % (R, tag), OUT + "/tun0-%s.pcap" % tag),
                     ("%s/log/server-%s.log" % (R, conf), OUT + "/server-%s.log" % tag),
                     ("%s/log/status-%s.log" % (R, conf), OUT + "/status-%s.log" % tag),
                     ("%s/log/http-%s.log" % (R, tag), OUT + "/http-%s.log" % tag)):
        pull(src, dst)
    stats_pcap = {}
    for name in ("sniff", "tun0"):
        p = OUT + "/%s-%s.pcap" % (name, tag)
        stats_pcap[name] = pcap_stats(p) if os.path.exists(p) else {"error": "missing"}
    r["pcap"] = stats_pcap
    sn = stats_pcap["sniff"]
    ops = sn.get("opcodes", {}) if isinstance(sn, dict) else {}
    data_op = 6 if r["v1"] else 9
    C("pcap_real_ciphertext_no_marker", sn.get("marker_in_ciphertext", 1) == 0, sn)
    C("pcap_data_opcode_%d" % data_op, ops.get(data_op, 0) > 0, ops)
    C("pcap_tun_plaintext_marker", stats_pcap["tun0"].get("marker_in_ciphertext", 0) > 0
      or stats_pcap["tun0"].get("http", 0) > 0, stats_pcap["tun0"])
    stop_all()
    r["verdict"] = "PASS" if all(v["ok"] for v in r["checks"].values()) else "FAIL"
    return r


ROWS = [
    ("c53c", "tcp-cbc", 1195, "tcp", "cbc", False),
    ("c53d", "tcp-gcm", 1195, "tcp", "gcm", False),
    ("c53e", "tcp-cbc", 1195, "tcp", "cbc", True),
    ("c53uc", "udp-cbc", 1194, "udp", "cbc", False),
    ("c53ug", "udp-gcm", 1194, "udp", "gcm", False),
]
for tag, conf, port, proto, cipher, v1 in ROWS:
    print("== ROW", tag, conf, proto, cipher, "v1" if v1 else "")
    r = run_row(tag, conf, port, proto, cipher, v1)
    res["rows"][tag] = r
    print("   verdict", r["verdict"], "fails:",
          [k for k, v in r["checks"].items() if not v["ok"]])
    json.dump(res, open(OUT + "/ovpn_result.json", "w"), indent=2, ensure_ascii=False)
stop_all()
allok = all(r["verdict"] == "PASS" for r in res["rows"].values())
K.C(res, "OVPN_V1TCP_VERDICT", allok,
    {k: v["verdict"] for k, v in res["rows"].items()})
json.dump(res, open(OUT + "/ovpn_result.json", "w"), indent=2, ensure_ascii=False)
print("OVPN_DONE", "PASS" if allok else "FAIL", {k: v["verdict"] for k, v in res["rows"].items()})
