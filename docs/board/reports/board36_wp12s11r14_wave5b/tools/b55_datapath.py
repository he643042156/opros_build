#!/usr/bin/env python3
"""Boot #55 hardware datapath battery on the #149 promo FIT.

Topology (user-confirmed 2026-12-05): only ether3 (eth1) has a live peer
(OpenWrt 192.168.70.2); lan2 (eth2) is cabled-less; lan4 is management.
Fixture: a persistent TAP (tun.ko from the promo initrd, RAM-only) is
enslaved to the official bridge br0 (RouterOS b55br) as a second port, so
real frames can be injected into and captured from the kernel bridge while
the real egress port eth1 carries every frame over the physical wire to the
peer.  Peer replies are the receiver-side proof.

Rows:
  D1 ebt filter SET -> kernel nentries=1 verdict=-2
  D2 ebt filter drop with real frames (L2 + IPv4), counters grow
  D3 ebt filter wrong-port negative (in-interface=lan2: forward, cnt 0)
  D4 ebt filter removal restores forwarding
  D5 ebt nat snat MAC rewrite positive + L2/ipv6 negatives + removal
  D6 xt_physdev in/out-bridge-port positive/negative + auto-reload parity
  D7 use-ip-firewall IPv4 on/off (iptables visibility)
  D8 use-ip-firewall IPv6 on/off
  D9 ARP forwarding + arptables sysctl no D-B
  D10 fake-rtable metrics fragments 1196/452 + peer reassembly reply
"""
import json
import os
import re
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b55_common as C

SUB = "30_datapath"
E = C.E + "/" + SUB
os.makedirs(E, exist_ok=True)
res = {"checks": {}, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                          time.gmtime())}

PEER_MAC = "a88038395436"
TEST_MAC = "025500000001"
NAT_MAC = "021122334455"
NAT6_MAC = "0266778899aa"
TEST_IP = "192.168.70.250"
PEER_IP = "192.168.70.2"
TEST_IP6 = "fe80::55:00ff:fe00:1"
PEER_IP6 = "fe80::aa80:38ff:fe39:5436"


def mac(s):
    return bytes.fromhex(s.replace(":", ""))


def csum(data):
    if len(data) % 2:
        data += b"\x00"
    s = sum(struct.unpack("!%dH" % (len(data) // 2), data))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF


def eth(dst, src, etype, payload):
    return dst + src + struct.pack("!H", etype) + payload


def arp(op, sha, spa, tha, tpa):
    p = struct.pack("!HHBBH", 1, 0x0800, 6, 4, op)
    p += sha + bytes(map(int, spa.split("."))) + tha + \
        bytes(map(int, tpa.split(".")))
    return eth(tha if op == 2 else b"\xff" * 6, sha, 0x0806, p)


def ipv4(src, dst, proto, payload, ident, df=False, ttl=64):
    flags = 0x4000 if df else 0
    hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(payload), ident,
                      flags, ttl, proto, 0,
                      bytes(map(int, src.split("."))),
                      bytes(map(int, dst.split("."))))
    h = csum(hdr)
    hdr = hdr[:10] + struct.pack("!H", h) + hdr[12:]
    return hdr + payload


def icmp_echo(ident, seq, payload):
    body = struct.pack("!BBHHH", 8, 0, 0, ident, seq) + payload
    c = csum(body)
    return body[:2] + struct.pack("!H", c) + body[4:]


def icmp_reply(ident, seq, payload_len=32):
    body = struct.pack("!BBHHH", 0, 0, 0, ident, seq) + b"B55" * (payload_len // 3 + 1)
    body = body[:8 + payload_len]
    c = csum(body)
    return body[:2] + struct.pack("!H", c) + body[4:]


def ipv6(src, dst, nh, payload, hlim=64):
    def a6(s):
        import ipaddress
        return ipaddress.IPv6Address(s).packed
    hdr = struct.pack("!IHBB", 6 << 28, len(payload), nh, hlim) + \
        a6(src) + a6(dst)
    return hdr + payload


def icmp6_echo(src6, dst6, ident, seq, payload):
    import ipaddress
    body = struct.pack("!BBHHH", 128, 0, 0, ident, seq) + payload
    pseudo = ipaddress.IPv6Address(src6).packed + \
        ipaddress.IPv6Address(dst6).packed + \
        struct.pack("!I3xB", len(body), 58)
    c = csum(pseudo + body)
    body = body[:2] + struct.pack("!H", c) + body[4:]
    return body


def marker_frame(payload=b"B55MARKER-ABCDEFGH"):
    return eth(mac(PEER_MAC), mac(TEST_MAC), 0x88B5, payload)


def ipv4_icmp_frame(ident, seq, payload_len=32, df=False, dst_mac=PEER_MAC):
    ic = icmp_echo(ident, seq, (b"B55" * (payload_len // 3 + 1))[:payload_len])
    ip = ipv4(TEST_IP, PEER_IP, 1, ic, ident & 0xFFFF, df=df)
    return eth(mac(dst_mac), mac(TEST_MAC), 0x0800, ip)


def ipv6_echo_frame(ident, seq, payload_len=32):
    ic = icmp6_echo(TEST_IP6, PEER_IP6, ident, seq,
                    (b"B55" * (payload_len // 3 + 1))[:payload_len])
    ip = ipv6(TEST_IP6, PEER_IP6, 58, ic)
    return eth(mac(PEER_MAC), mac(TEST_MAC), 0x86DD, ip)


# ------------------------------------------------------------------ helpers
def ck(name, ok, detail=""):
    res["checks"][name] = {"ok": bool(ok), "detail": str(detail)[:2000]}
    print("%-56s %s" % (name, "PASS" if ok else "FAIL"), flush=True)


def save(name, text):
    p = os.path.join(E, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def q(s, cmd, timeout=30):
    try:
        out, dt, err = C.q(s, cmd, timeout)
        return out or "", err
    except Exception as ex:  # noqa: BLE001
        return "", repr(ex)


def dbg(cmd, timeout=30):
    out, err = C.dbg(cmd, timeout=timeout)
    return out or "", err


def push_text(text, rpath, tag):
    lp = os.path.join(C.E, "build", tag)
    os.makedirs(os.path.dirname(lp), exist_ok=True)
    with open(lp, "w") as f:
        f.write(text)
    up = C.board_put(lp, rpath, timeout=120)
    return up.get("ok"), up


def fixture(tag, events, secs, preroll_ms=600):
    """events: [(delay_ms_since_prev, frame_bytes)]. Runs eth1 capture and the
    TAP script concurrently; returns {'eth':[...], 'tap':[...], 'raw':...}."""
    lines = ["SLEEP %d" % preroll_ms]
    for delay, fr in events:
        lines.append("SLEEP %d" % int(delay))
        lines.append("SEND " + fr.hex())
    if not events:
        lines.append("SLEEP %d" % int(secs * 1000))
    script = "\n".join(lines) + "\n"
    ok, up = push_text(script, "/ros/ram/b55_%s.script" % tag, tag + ".script")
    capsecs = secs + 0.8
    cmd = ("rm -f /ros/ram/b55_{t}.cap /ros/ram/b55_{t}.tap; "
           "/ros/ram/b55_probe cap eth1 {cs:.2f} /ros/ram/b55_{t}.cap & C=$!; "
           "/ros/ram/b55_probe script tap0 /ros/ram/b55_{t}.tap {s:.2f} "
           "/ros/ram/b55_{t}.script; wait $C; "
           "echo B55CAPBEGIN; cat /ros/ram/b55_{t}.cap; "
           "echo B55TAPBEGIN; cat /ros/ram/b55_{t}.tap").format(
               t=tag, cs=capsecs, s=secs)
    raw, err = dbg(cmd, timeout=int(secs) + 90)
    save("%s_fixture.txt" % tag, raw)
    out = {"eth": [], "tap": [], "raw": raw, "push_ok": ok, "err": err}
    sect = None
    for ln in raw.splitlines():
        if "B55CAPBEGIN" in ln:
            sect = "eth"
            continue
        if "B55TAPBEGIN" in ln:
            sect = "tap"
            continue
        m = re.match(r"T ([0-9.]+) IF \S+ P (\w+) LEN (\d+) HEX ([0-9a-f]*)",
                     ln.strip())
        if m and sect == "eth":
            out["eth"].append({"ts": float(m.group(1)), "p": m.group(2),
                               "len": int(m.group(3)),
                               "b": bytes.fromhex(m.group(4))})
            continue
        m = re.match(r"TAP T ([0-9.]+) LEN (\d+) HEX ([0-9a-f]*)", ln.strip())
        if m and sect == "tap":
            out["tap"].append({"ts": float(m.group(1)), "len": int(m.group(2)),
                               "b": bytes.fromhex(m.group(3))})
    return out


def eth_out(fx, pred):
    return [f for f in fx["eth"] if f["p"] == "OUTGOING" and pred(f["b"])]


def tap_pred(fx, pred):
    return [f for f in fx["tap"] if pred(f["b"])]


def is_marker(b, payload=None):
    return (len(b) >= 16 and b[12:14] == b"\x88\xb5" and
            (payload is None or payload in b))


def is_ipv4_icmp(b, ident=None, typ=None):
    if len(b) < 42 or b[12:14] != b"\x08\x00":
        return False
    if b[23] != 1:
        return False
    if ident is not None and struct.unpack("!H", b[38:40])[0] != ident:
        return False
    if typ is not None and b[34] != typ:
        return False
    return True


def is_ipv6_icmp(b, ident=None):
    if len(b) < 62 or b[12:14] != b"\x86\xdd":
        return False
    if b[20] != 58:
        return False
    if ident is not None and struct.unpack("!H", b[58:60])[0] != ident:
        return False
    return True


def is_arp(b, op=None):
    if len(b) < 42 or b[12:14] != b"\x08\x06":
        return False
    if op is not None and struct.unpack("!H", b[20:22])[0] != op:
        return False
    return True


def src_mac(b):
    return b[6:12].hex()


def ipv4_totals(b):
    return struct.unpack("!H", b[16:18])[0]


def ipv4_frag(b):
    return struct.unpack("!H", b[20:22])[0]


def stats_row(text, comment):
    lines = (text or "").splitlines()
    for i, ln in enumerate(lines):
        if comment not in ln:
            continue
        seg = ln.split(comment, 1)[1]
        for cand in [seg] + lines[i + 1:i + 3]:
            nums = re.findall(r"(?<![\w.-])(\d+)(?![\w.-])", cand)
            if len(nums) >= 2:
                return int(nums[-2]), int(nums[-1])
    return None


def ebt_stats(s, table, comment):
    path = ("/interface bridge filter print stats" if table == "filter"
            else "/interface bridge nat print stats")
    txt, err = q(s, path, 30)
    save("stats_%s_%s.txt" % (table, comment.replace("/", "_")), txt)
    return stats_row(txt, comment), txt


def ipt_stats(s, family, comment):
    path = ("/ip firewall filter print stats" if family == "ip"
            else "/ipv6 firewall filter print stats")
    txt, err = q(s, path, 30)
    save("stats_%s_%s.txt" % (family, comment.replace("/", "_")), txt)
    return stats_row(txt, comment), txt


def ebt_kernel(tag="ebt"):
    out, err = dbg("/ros/iptdump2 2>&1")
    save("kernel_ebt_%s.txt" % tag, out)
    ent = re.search(r"ebt table=filter nentries=(\d+)", out)
    nat = re.search(r"ebt table=nat nentries=(\d+)", out)
    return out, (int(ent.group(1)) if ent else None), \
        (int(nat.group(1)) if nat else None)


def ipt_kernel(tag="ipt"):
    out, err = dbg("/ros/iptdump 2>&1")
    save("kernel_ipt_%s.txt" % tag, out)
    m = re.search(r"IPv4 table=filter entries=(\d+)", out)
    ent = int(m.group(1)) if m else None
    m6 = re.search(r"IPv6 table=filter entries=(\d+)", out)
    ent6 = int(m6.group(1)) if m6 else None
    return out, ent, ent6


def physdev_loaded():
    out, _ = dbg("grep -c '^xt_physdev ' /proc/modules; "
                 "grep -c '^physdev$' /proc/net/ip_tables_matches")
    nums = re.findall(r"\b(\d+)\b", out)
    return (nums[-2] == "1" if len(nums) >= 2 else False,
            nums[-1] == "1" if len(nums) >= 1 else False, out)


def set_use_ipfw(s, on):
    """Toggle the official bridge netfilter control and let the RouterOS net
    daemon settle the sysctls/hooks (D-B)."""
    q(s, '/interface bridge settings set use-ip-firewall=%s' %
      ('yes' if on else 'no'), 30)
    time.sleep(1.8)
    val, _ = dbg("echo V4=$(cat /proc/sys/net/bridge/bridge-nf-call-iptables)"
                 " V6=$(cat /proc/sys/net/bridge/bridge-nf-call-ip6tables)")
    save("use_ipfw_%s.txt" % ('on' if on else 'off'), val)


def nf_on(ipv6=False):
    """Enable bridge-nf hooks.  Hooks register lazily ONLY through a
    read/write of bridge-nf-call-iptables (D-B, official REA 0x100928), so
    always touch the iptables bit even for IPv6 rows; RouterOS rewrites it
    to 0 on rule rebuilds, hence this is called immediately before traffic."""
    dbg("echo 1 > /proc/sys/net/bridge/bridge-nf-call-iptables; "
        "echo 1 > /sys/class/net/br0/bridge/nf_call_iptables")
    if ipv6:
        dbg("echo 1 > /proc/sys/net/bridge/bridge-nf-call-ip6tables; "
            "echo 1 > /sys/class/net/br0/bridge/nf_call_ip6tables")


def nf_off(ipv6=False):
    if ipv6:
        dbg("echo 0 > /proc/sys/net/bridge/bridge-nf-call-ip6tables; "
            "echo 0 > /sys/class/net/br0/bridge/nf_call_ip6tables")
    else:
        dbg("echo 0 > /proc/sys/net/bridge/bridge-nf-call-iptables; "
            "echo 0 > /sys/class/net/br0/bridge/nf_call_iptables")


def clear_all(s):
    q(s, '/interface bridge filter remove [find where comment~"b55"]', 30)
    q(s, '/interface bridge nat remove [find where comment~"b55"]', 30)
    q(s, '/ip firewall filter remove [find where comment~"b55"]', 30)
    q(s, '/ipv6 firewall filter remove [find where comment~"b55"]', 30)
    time.sleep(0.5)


# ---------------------------------------------------------------- setup rows
def arp_prep(tag, extra=True):
    """Teach the peer 192.168.70.250 -> TEST_MAC, then confirm with an ICMP
    reply that lands on the TAP (forwarded from the real eth1 ingress)."""
    req = ipv4_icmp_frame(0x5B00, 1, 32)
    garp = arp(2, mac(TEST_MAC), TEST_IP, mac(PEER_MAC), PEER_IP)
    events = [(0, req), (350, garp), (150, garp), (250, ipv4_icmp_frame(
        0x5B01, 2, 32))]
    fx = fixture(tag, events, 3.2)
    replies = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B01, 0))
    return fx, len(replies)


def row_setup(s):
    # Official bridge-netfilter control: use-ip-firewall=yes makes the
    # RouterOS net daemon maintain bridge-nf hooks/sysctls (D-B enabled) and
    # is the prerequisite for out-bridge-port rule validation.
    q(s, '/interface bridge settings set use-ip-firewall=yes', 30)
    time.sleep(2.0)
    qtxt, _ = q(s, '/interface bridge settings print', 30)
    save("setup_bridge_settings.txt", qtxt)
    # ensure the fixture plumbing survived the setting rebuild
    out, _ = dbg("ls /sys/class/net/br0/brif/ 2>&1; "
                 "grep -c '^tun ' /proc/modules")
    if "tap0" not in out:
        dbg("insmod /ros/tun.ko 2>/dev/null; "
            "/ros/ram/b55_probe mk tap0; busybox ip link set tap0 up; "
            "busybox ip link set tap0 master br0")
    save("setup_brif.txt", out)
    nf_on()
    fx, nrep = arp_prep("arp_prep")
    ck("D0_tap_fixture_forwarding", fx["push_ok"] and bool(
        eth_out(fx, is_marker) or eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B01))),
        "eth_out_marker=%d" % len(eth_out(fx, is_marker)))
    ck("D0_peer_arp_prep_reply", nrep >= 1, "icmp_replies_on_tap=%d" % nrep)
    res["arp_prep_ok"] = nrep >= 1


# ------------------------------------------------------------------- ebtables
def row_ebt_filter(s):
    clear_all(s)
    out, _ = q(s, '/interface bridge filter add chain=forward action=drop '
                  'comment=b55-ebt-d', 30)
    time.sleep(0.8)
    save("d1_ebt_add.txt", out)
    ktxt, nf, _ = ebt_kernel("d1")
    ck("D1_filter_cli_accepted_no_error", "error" not in (out or "").lower(),
       out)
    ck("D1_kernel_filter_nentries_1", nf == 1, ktxt[:400])
    ck("D1_kernel_forward_standard_drop",
       bool(re.search(r"chain '(?:FORWARD|forward)'", ktxt)) and
       "target='standard'" in ktxt and "verdict=-2" in ktxt, ktxt[:600])
    st0, _ = ebt_stats(s, "filter", "b55-ebt-d")

    # positive: L2 marker + IPv4 frame must not leave eth1, counters grow
    fx = fixture("d2_drop", [(0, marker_frame()), (60, ipv4_icmp_frame(
        0x5B10, 1, 32))], 2.2)
    m_out = eth_out(fx, is_marker)
    ip_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B10))
    st1, _ = ebt_stats(s, "filter", "b55-ebt-d")
    delta = None
    if st0 and st1:
        delta = (st1[0] - st0[0], st1[1] - st0[1])
    ck("D2_filter_drop_l2_real_frame", len(m_out) == 0,
       "eth1_out_marker=%d" % len(m_out))
    ck("D2_filter_drop_ipv4_real_frame", len(ip_out) == 0,
       "eth1_out_ipv4=%d" % len(ip_out))
    ck("D2_filter_counters_advance", bool(delta and delta[1] >= 2),
       "bytes/packets delta=%s" % (delta,))
    ktxt2, nf2, _ = ebt_kernel("d2")
    ck("D2_kernel_rule_still_1", nf2 == 1, ktxt2[:200])

    # wrong-port negative: in-interface=lan2 never sees tap0/eth1 frames
    clear_all(s)
    q(s, '/interface bridge filter add chain=forward action=drop '
         'in-interface=lan2 comment=b55-ebt-neg', 30)
    time.sleep(0.8)
    ktxt3, nf3, _ = ebt_kernel("d3")
    save("d3_kernel.txt", ktxt3)
    ck("D3_kernel_in_eth2_installed",
       "in='eth2'" in ktxt3 and nf3 == 1, ktxt3[:500])
    stn0, _ = ebt_stats(s, "filter", "b55-ebt-neg")
    fx = fixture("d3_neg", [(0, marker_frame(b"B55NEGMARKER-1234"))], 2.0)
    m_out = eth_out(fx, lambda b: is_marker(b, b"B55NEGMARKER"))
    stn1, _ = ebt_stats(s, "filter", "b55-ebt-neg")
    ndelta = None
    if stn0 and stn1:
        ndelta = (stn1[0] - stn0[0], stn1[1] - stn0[1])
    ck("D3_wrong_port_forwards", len(m_out) >= 1,
       "eth1_out_neg_marker=%d" % len(m_out))
    ck("D3_wrong_port_counter_zero", ndelta is None or ndelta[1] == 0,
       "delta=%s" % (ndelta,))

    # removal restores forwarding and empties the kernel table
    clear_all(s)
    time.sleep(0.4)
    ktxt4, nf4, _ = ebt_kernel("d4")
    fx = fixture("d4_restore", [(0, marker_frame(b"B55RESTORE-5678"))], 2.0)
    m_out = eth_out(fx, lambda b: is_marker(b, b"B55RESTORE"))
    ck("D4_filter_removed_kernel_empty",
       nf4 == 0 or "GET_INFO" in ktxt4, ktxt4[:300])
    ck("D4_forwarding_restored", len(m_out) >= 1, "out=%d" % len(m_out))


def row_ebt_nat(s):
    clear_all(s)
    q(s, '/interface bridge nat add chain=srcnat action=src-nat '
         'to-src-mac-address=' + ":".join(NAT_MAC[i:i + 2] for i in
                                         range(0, 12, 2)) +
         ' mac-protocol=ip comment=b55-nat', 30)
    time.sleep(0.8)
    ktxt, _, natn = ebt_kernel("d5")
    ck("D5_nat_kernel_nentries_1_target_snat",
       natn == 1 and "target='snat'" in ktxt and "ethproto=0x0800" in ktxt,
       ktxt[:600])
    st0, _ = ebt_stats(s, "nat", "b55-nat")
    fx = fixture("d5_pos", [(0, ipv4_icmp_frame(0x5B20, 1, 32)),
                            (80, marker_frame(b"B55NATNEG-0001"))], 2.4)
    ip_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B20))
    mk_out = eth_out(fx, lambda b: is_marker(b, b"B55NATNEG"))
    ck("D5_nat_ipv4_src_mac_rewritten",
       bool(ip_out) and src_mac(ip_out[0]["b"]) == NAT_MAC,
       "src=%s n=%d" % (src_mac(ip_out[0]["b"]) if ip_out else "-", len(ip_out)))
    ck("D5_nat_l2_negative_untouched",
       bool(mk_out) and src_mac(mk_out[0]["b"]) == TEST_MAC,
       "src=%s" % (src_mac(mk_out[0]["b"]) if mk_out else "-"))
    st1, _ = ebt_stats(s, "nat", "b55-nat")
    delta = (st1[0] - st0[0], st1[1] - st0[1]) if st0 and st1 else None
    ck("D5_nat_counter_advances", bool(delta and delta[1] >= 1),
       "delta=%s" % (delta,))

    # ipv6 mac-protocol negative for IPv4 and positive for IPv6
    q(s, '/interface bridge nat set [find where comment=b55-nat] '
         'mac-protocol=ipv6 to-src-mac-address=' +
         ":".join(NAT6_MAC[i:i + 2] for i in range(0, 12, 2)), 30)
    time.sleep(0.8)
    ktxt2, _, natn2 = ebt_kernel("d5v6")
    ck("D5_nat_ethproto_86dd", "ethproto=0x86dd" in ktxt2 and natn2 == 1,
       ktxt2[:400])
    fx = fixture("d5v6", [(0, ipv4_icmp_frame(0x5B21, 2, 32)),
                          (100, ipv6_echo_frame(0x5B22, 3, 32))], 2.6)
    ip_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B21))
    v6_out = eth_out(fx, lambda b: is_ipv6_icmp(b, 0x5B22))
    ck("D5_nat_ipv6_negative_ipv4_untouched",
       bool(ip_out) and src_mac(ip_out[0]["b"]) == TEST_MAC,
       "src=%s" % (src_mac(ip_out[0]["b"]) if ip_out else "-"))
    ck("D5_nat_ipv6_positive_rewritten",
       bool(v6_out) and src_mac(v6_out[0]["b"]) == NAT6_MAC,
       "src=%s n=%d" % (src_mac(v6_out[0]["b"]) if v6_out else "-",
                        len(v6_out)))

    clear_all(s)
    time.sleep(0.4)
    fx = fixture("d5_remove", [(0, ipv4_icmp_frame(0x5B23, 4, 32))], 2.2)
    ip_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B23))
    ck("D5_nat_removal_no_rewrite",
       bool(ip_out) and src_mac(ip_out[0]["b"]) == TEST_MAC,
       "src=%s" % (src_mac(ip_out[0]["b"]) if ip_out else "-"))


# ------------------------------------------------------------------ physdev
def physdev_row_drop(s, comment, key, field, port):
    q(s, '/ip firewall filter add chain=forward %s=%s protocol=icmp '
         'action=drop comment=%s' % (field, port, comment), 30)
    time.sleep(1.0)
    nf_on()
    return q(s, '/ip firewall filter print stats where comment=' + comment, 30)[0]


def row_physdev(s):
    clear_all(s)
    arp_prep("arp_prep_d6")
    dbg("rmmod xt_physdev 2>/dev/null; echo RM=$?")
    loaded0, match0, raw0 = physdev_loaded()
    save("d6_pre_unloaded.txt", raw0)

    # in-bridge-port positive on the real ingress port ether3
    out = physdev_row_drop(s, "b55-xpd-in", "in", "in-bridge-port", "ether3")
    loaded1, match1, raw1 = physdev_loaded()
    save("d6_autoload.txt", raw1)
    ck("D6_physdev_autoloaded_by_rule", loaded1 and match1,
       "loaded=%s match=%s" % (loaded1, match1))
    _, ent, _ = ipt_kernel("d6_in")
    ck("D6_rule_installed_kernel_entries_ge5", bool(ent and ent >= 5),
       "entries=%s" % ent)
    st0, _ = ipt_stats(s, "ip", "b55-xpd-in")
    fx = fixture("d6_in_pos", [(0, ipv4_icmp_frame(0x5B30, 1, 32))], 2.6)
    req_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B30, 8))
    rep_tap = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B30, 0))
    st1, _ = ipt_stats(s, "ip", "b55-xpd-in")
    delta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D6_in_bridge_port_ether3_request_egress", len(req_out) >= 1,
       "out=%d" % len(req_out))
    ck("D6_in_bridge_port_ether3_reply_dropped", len(rep_tap) == 0,
       "tap_replies=%d" % len(rep_tap))
    ck("D6_in_bridge_port_ether3_counter", bool(delta and delta >= 1),
       "packet_delta=%s" % delta)

    # wrong-port negative: rule on lan2, reply from ether3 must pass
    q(s, '/ip firewall filter set [find where comment=b55-xpd-in] '
         'in-bridge-port=lan2', 30)
    time.sleep(0.8)
    st0, _ = ipt_stats(s, "ip", "b55-xpd-in")
    fx = fixture("d6_in_neg", [(0, ipv4_icmp_frame(0x5B31, 2, 32))], 2.6)
    rep_tap = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B31, 0))
    st1, _ = ipt_stats(s, "ip", "b55-xpd-in")
    ndelta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D6_wrong_port_reply_forwarded", len(rep_tap) >= 1,
       "tap_replies=%d" % len(rep_tap))
    ck("D6_wrong_port_counter_zero", ndelta is None or ndelta == 0,
       "packet_delta=%s" % ndelta)

    # out-bridge-port positive/negative on the real egress port
    q(s, '/ip firewall filter remove [find where comment=b55-xpd-in]', 30)
    nf_on()
    q(s, '/ip firewall filter add chain=forward out-bridge-port=ether3 '
         'protocol=icmp action=drop comment=b55-xpd-out', 30)
    time.sleep(0.8)
    nf_on()
    outstat, _ = ipt_stats(s, "ip", "b55-xpd-out")
    save("d6_out_rule_stats.txt", str(outstat))
    ck("D6_out_rule_valid_not_invalid", "INVALID" not in str(
        q(s, '/ip firewall filter print where comment=b55-xpd-out', 30)[0]),
        str(outstat))
    st0, _ = ipt_stats(s, "ip", "b55-xpd-out")
    fx = fixture("d6_out_pos", [(0, ipv4_icmp_frame(0x5B32, 3, 32))], 2.4)
    req_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B32, 8))
    st1, _ = ipt_stats(s, "ip", "b55-xpd-out")
    delta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D6_out_bridge_port_request_dropped", len(req_out) == 0,
       "out=%d" % len(req_out))
    ck("D6_out_bridge_port_counter", bool(delta and delta >= 1),
       "packet_delta=%s" % delta)
    q(s, '/ip firewall filter set [find where comment=b55-xpd-out] '
         'out-bridge-port=lan2', 30)
    time.sleep(0.6)
    st0, _ = ipt_stats(s, "ip", "b55-xpd-out")
    fx = fixture("d6_out_neg", [(0, ipv4_icmp_frame(0x5B33, 4, 32))], 2.2)
    req_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B33, 8))
    st1, _ = ipt_stats(s, "ip", "b55-xpd-out")
    ndelta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D6_out_wrong_port_forwarded", len(req_out) >= 1,
       "out=%d" % len(req_out))
    ck("D6_out_wrong_port_counter_zero", ndelta is None or ndelta == 0,
       "packet_delta=%s" % ndelta)

    # reload parity: remove -> module unloads at refcnt 0 -> re-add reloads
    q(s, '/ip firewall filter remove [find where comment=b55-xpd-out]', 30)
    time.sleep(1.5)
    l0, m0, raw0 = physdev_loaded()
    save("d6_reload_unloaded.txt", raw0)
    q(s, '/ip firewall filter add chain=forward in-bridge-port=ether3 '
         'protocol=icmp action=drop comment=b55-xpd-reload', 30)
    time.sleep(1.2)
    l1, m1, raw1 = physdev_loaded()
    save("d6_reload_loaded.txt", raw1)
    nf_on()
    st0, _ = ipt_stats(s, "ip", "b55-xpd-reload")
    fx = fixture("d6_reload", [(0, ipv4_icmp_frame(0x5B34, 5, 32))], 2.6)
    rep_tap = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B34, 0))
    st1, _ = ipt_stats(s, "ip", "b55-xpd-reload")
    delta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D6_reload_parity_unload_at_refcnt0", not l0 or not m0,
       "loaded=%s match=%s" % (l0, m0))
    ck("D6_reload_parity_autoreload", l1 and m1,
       "loaded=%s match=%s" % (l1, m1))
    ck("D6_reload_parity_matcher_works", len(rep_tap) == 0 and
       bool(delta and delta >= 1), "tap_replies=%d delta=%s" % (
           len(rep_tap), delta))
    clear_all(s)


# ------------------------------------------------------- use-ip-firewall
def row_ip4(s):
    clear_all(s)
    arp_prep("arp_prep_d7")
    q(s, '/ip firewall filter add chain=forward action=drop comment=b55-ip4',
      30)
    time.sleep(0.8)
    nf_on()
    ent0 = ipt_kernel("d7a")[1]
    st0, _ = ipt_stats(s, "ip", "b55-ip4")
    fx = fixture("d7_on", [(0, ipv4_icmp_frame(0x5B40, 1, 32))], 2.6)
    req_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B40, 8))
    rep_tap = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B40, 0))
    st1, _ = ipt_stats(s, "ip", "b55-ip4")
    delta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D7_ipv4_enabled_visible_in_kernel", bool(ent0 and ent0 >= 5),
       "entries=%s" % ent0)
    ck("D7_ipv4_enabled_drops_forwarded", len(req_out) == 0,
       "out=%d" % len(req_out))
    ck("D7_ipv4_enabled_peer_reply_blocked", len(rep_tap) == 0,
       "tap_replies=%d" % len(rep_tap))
    ck("D7_ipv4_enabled_counter_advances", bool(delta and delta >= 1),
       "packet_delta=%s" % delta)

    # invisible when disabled: same rule, official use-ip-firewall off
    set_use_ipfw(s, False)
    st0, _ = ipt_stats(s, "ip", "b55-ip4")
    fx = fixture("d7_off", [(0, ipv4_icmp_frame(0x5B41, 2, 32))], 2.8)
    req_out = eth_out(fx, lambda b: is_ipv4_icmp(b, 0x5B41, 8))
    rep_tap = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B41, 0))
    st1, _ = ipt_stats(s, "ip", "b55-ip4")
    ndelta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D7_ipv4_disabled_forwarded", len(req_out) >= 1,
       "out=%d" % len(req_out))
    ck("D7_ipv4_disabled_peer_reply_visible", len(rep_tap) >= 1,
       "tap_replies=%d" % len(rep_tap))
    ck("D7_ipv4_disabled_counter_static", ndelta is None or ndelta == 0,
       "packet_delta=%s" % ndelta)
    set_use_ipfw(s, True)
    nf_on()
    clear_all(s)


def row_ip6(s):
    clear_all(s)
    q(s, '/ipv6 firewall filter add chain=forward action=drop '
         'comment=b55-ip6', 30)
    time.sleep(1.2)
    nf_on(ipv6=True)
    ent6 = ipt_kernel("d8a")[2]
    st0, _ = ipt_stats(s, "ipv6", "b55-ip6")
    fx = fixture("d8_on", [(0, ipv6_echo_frame(0x5B50, 1, 32))], 2.4)
    req_out = eth_out(fx, lambda b: is_ipv6_icmp(b, 0x5B50))
    st1, _ = ipt_stats(s, "ipv6", "b55-ip6")
    delta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D8_ipv6_enabled_visible_in_kernel", bool(ent6 and ent6 >= 5),
       "entries=%s" % ent6)
    ck("D8_ipv6_enabled_drops_forwarded", len(req_out) == 0,
       "out=%d" % len(req_out))
    ck("D8_ipv6_enabled_counter_advances", bool(delta and delta >= 1),
       "packet_delta=%s" % delta)

    set_use_ipfw(s, False)
    st0, _ = ipt_stats(s, "ipv6", "b55-ip6")
    fx = fixture("d8_off", [(0, ipv6_echo_frame(0x5B51, 2, 32))], 2.4)
    req_out = eth_out(fx, lambda b: is_ipv6_icmp(b, 0x5B51))
    st1, _ = ipt_stats(s, "ipv6", "b55-ip6")
    ndelta = (st1[1] - st0[1]) if st0 and st1 else None
    ck("D8_ipv6_disabled_forwarded", len(req_out) >= 1,
       "out=%d" % len(req_out))
    ck("D8_ipv6_disabled_counter_static", ndelta is None or ndelta == 0,
       "packet_delta=%s" % ndelta)
    set_use_ipfw(s, True)
    nf_on(ipv6=True)
    clear_all(s)


def row_arp(s):
    clear_all(s)
    admin0 = dbg('dmesg | grep -c "admin_enable br_netfilter"')[0]
    a0 = re.findall(r"\b(\d+)\b", admin0)
    a0 = int(a0[-1]) if a0 else -1
    out, _ = dbg("echo 0 > /proc/sys/net/bridge/bridge-nf-call-arptables; "
                 "echo A0=$?; "
                 "echo 1 > /proc/sys/net/bridge/bridge-nf-call-arptables; "
                 "echo A1=$?")
    save("d9_arptables_write.txt", out)
    time.sleep(0.3)
    a1 = re.findall(r"\b(\d+)\b",
                    dbg('dmesg | grep -c "admin_enable br_netfilter"')[0])
    a1 = int(a1[-1]) if a1 else -1
    ck("D9_arptables_sysctl_no_db_lazy", a0 == a1,
       "admin_enable %s -> %s" % (a0, a1))

    fx = fixture("d9_arp", [(0, arp(1, mac(TEST_MAC), TEST_IP,
                                    b"\x00" * 6, PEER_IP))], 2.6)
    rep_tap = tap_pred(fx, lambda b: is_arp(b, 2))
    rep_eth_in = [f for f in fx["eth"] if f["p"] != "OUTGOING" and is_arp(
        f["b"], 2)]
    ck("D9_arp_reply_ingress_real_port", len(rep_eth_in) >= 1,
       "eth_in_arp_reply=%d" % len(rep_eth_in))
    ck("D9_arp_reply_forwarded_to_tap", len(rep_tap) >= 1,
       "tap_arp_reply=%d" % len(rep_tap))


def row_metrics(s):
    clear_all(s)
    q(s, '/interface bridge set [find where name=b55br] mtu=1200', 30)
    time.sleep(0.6)
    mtu, _ = dbg("cat /sys/class/net/br0/mtu")
    nf_on()
    # refresh peer ARP cache for TEST_IP, then send 1628B ICMP (DF=0)
    req_big1 = ipv4_icmp_frame(0x5B60, 1, 1600, df=False)
    req_big2 = ipv4_icmp_frame(0x5B61, 2, 1600, df=False)
    garp = arp(2, mac(TEST_MAC), TEST_IP, mac(PEER_MAC), PEER_IP)
    fx = fixture("d10_frag", [(0, req_big1), (450, garp), (150, garp),
                              (350, req_big2)], 3.8)
    save("d10_mtu.txt", "br0 mtu=%s" % (mtu or "").strip())
    save("d10_fixture_json.json", json.dumps(
        {"eth": [{"p": f["p"], "len": f["len"], "hex": f["b"].hex()}
                 for f in fx["eth"]],
         "tap": [{"len": f["len"], "hex": f["b"].hex()} for f in fx["tap"]]},
        indent=1))
    frags = []
    for f in fx["eth"]:
        if f["p"] != "OUTGOING" or len(f["b"]) < 34:
            continue
        if f["b"][12:14] != b"\x08\x00":
            continue
        tot = ipv4_totals(f["b"])
        ff = ipv4_frag(f["b"])
        if tot in (1196, 452) or ff & 0x1FFF == 0:
            frags.append((tot, ff & 0x2000 != 0, (ff & 0x1FFF) * 8,
                          f["b"][23]))
    got1196 = [x for x in frags if x[0] == 1196 and x[1] and x[3] == 1]
    got452 = [x for x in frags if x[0] == 452 and not x[1] and
              x[2] == 1176 and x[3] == 1]
    replies = tap_pred(fx, lambda b: is_ipv4_icmp(b, 0x5B61, 0))
    ck("D10_bridge_mtu_1200_active", "1200" in (mtu or ""), mtu)
    ck("D10_fragment_1196_mf1_off0", bool(got1196), str(got1196))
    ck("D10_fragment_452_mf0_off1176", bool(got452), str(got452))
    ck("D10_peer_reassembled_and_replied", len(replies) >= 1,
       "tap_replies=%d" % len(replies))
    q(s, '/interface bridge set [find where name=b55br] mtu=auto', 30)


# --------------------------------------------------------------------- main
def main():
    s = C.connect()
    try:
        row_setup(s)
        row_ebt_filter(s)
        row_ebt_nat(s)
        row_physdev(s)
        row_ip4(s)
        row_ip6(s)
        row_arp(s)
        row_metrics(s)
    finally:
        try:
            clear_all(s)
            q(s, '/interface bridge set [find where name=b55br] mtu=auto', 30)
            q(s, '/interface bridge settings set use-ip-firewall=no', 30)
        except Exception:
            pass
        try:
            s.close()
        except Exception:
            pass
    res["ok"] = all(v["ok"] for v in res["checks"].values())
    C.saved_json(SUB, "datapath_result.json", res)
    print("DATAPATH %s (%d/%d)" % (
        "PASS" if res["ok"] else "FAIL",
        sum(1 for v in res["checks"].values() if v["ok"]),
        len(res["checks"])))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
