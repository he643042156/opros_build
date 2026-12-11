#!/usr/bin/env python3
"""Phase 2b: focused IPsec bidirectional diagnosis + BGP with local.role=ebgp and session dump."""
import json, os, re, subprocess, time

W = "/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211"
EV = W + "/evidence"
LINES = []
RESULTS = {}


def ros(port, cm, cmd, timeout=45):
    p = subprocess.Popen(["ssh", "-o", "ControlPath=" + cm, "-p", port,
                          "admin@127.0.0.1", cmd],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = p.communicate(timeout=timeout)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        p.kill()
        out, err = p.communicate()
        rc = 124
    out = out or ""
    if out.startswith("Warning: Permanently added"):
        out = out.split("\n", 1)[1] if "\n" in out else ""
    LINES.append("$ [%s] %s\n%s\n[rc=%s]\n" % (port, cmd, out, rc))
    print(LINES[-1][:1400])
    return rc, out


def A(c, **kw):
    return ros("37284", "/tmp/ggb1/cm", c, **kw)


def B(c, **kw):
    return ros("37384", "/tmp/ggb1/cmB", c, **kw)


def norm(t):
    return [l for l in t.splitlines() if l.strip() and not l.startswith("# 20")
            and not l.startswith("# software id") and not l.startswith('#error exporting "/tool/traffic-generator"')]


def main():
    beforeA = A("/export terse")[1]
    beforeB = B("/export terse")[1]
    A("/ip address add address=192.168.99.1/24 interface=ether3")
    B("/ip address add address=192.168.99.2/24 interface=ether2")
    time.sleep(1)
    # IPsec config
    for side, cmd in (
        ("A", "/ip ipsec peer add name=ggp address=192.168.99.2/32 exchange-mode=ike2"),
        ("A", "/ip ipsec identity add peer=ggp auth-method=pre-shared-key secret=GGb1secret"),
        ("A", "/ip ipsec policy add peer=ggp src-address=192.168.99.1/32 dst-address=192.168.99.2/32 protocol=icmp tunnel=yes action=encrypt"),
        ("B", "/ip ipsec peer add name=ggp address=192.168.99.1/32 exchange-mode=ike2"),
        ("B", "/ip ipsec identity add peer=ggp auth-method=pre-shared-key secret=GGb1secret"),
        ("B", "/ip ipsec policy add peer=ggp src-address=192.168.99.2/32 dst-address=192.168.99.1/32 protocol=icmp tunnel=yes action=encrypt"),
    ):
        (A if side == "A" else B)(cmd)
    time.sleep(3)
    A("/ping 192.168.99.2 count=3", timeout=40)
    time.sleep(3)
    A("/ip ipsec active-peers print detail")
    A("/ip ipsec installed-sa print detail")
    rc, sab = B("/ip ipsec installed-sa print detail")
    B("/ip ipsec active-peers print detail")
    A("/ip ipsec policy print detail")
    B("/ip ipsec policy print detail")
    B("/ping 192.168.99.1 count=3", timeout=40)
    time.sleep(2)
    A("/ip ipsec installed-sa print detail")
    B("/ip ipsec installed-sa print detail")
    A("/ip ipsec statistics print")
    B("/ip ipsec statistics print")
    A('/log print where topics~"ipsec"')
    B('/log print where topics~"ipsec"')
    # verdict parsing
    _, ap = A("/ip ipsec active-peers print detail")
    _, saA = A("/ip ipsec installed-sa print detail")
    _, saB = B("/ip ipsec installed-sa print detail")
    ike_ok = "state=established" in ap or "state: established" in ap
    sas = "flags" in saA.lower() or "spi=" in saA
    bytesA = [int(x) for x in re.findall(r"current-bytes[=:]\s*(\d+)", saA)]
    bytesB = [int(x) for x in re.findall(r"current-bytes[=:]\s*(\d+)", saB)]
    RESULTS["ipsec"] = {"verdict": "PASS" if (ike_ok and sas and any(b > 0 for b in bytesA + bytesB)) else "PARTIAL",
                        "note": "IKE established=%s; SAs A=%d B=%d; bytes A=%s B=%s" %
                                (ike_ok, saA.count("spi="), saB.count("spi="), bytesA, bytesB)}
    # cleanup ipsec
    for S in (A, B):
        S("/ip ipsec policy remove [find peer=ggp]")
        S("/ip ipsec identity remove [find peer=ggp]")
        S("/ip ipsec peer remove [find name=ggp]")

    # BGP
    A("/routing bgp instance add name=gbi as=65001 router-id=192.168.99.1")
    A("/routing bgp connection add name=gbc instance=gbi remote.address=192.168.99.2 remote.as=65002 local.address=192.168.99.1 as=65001 local.role=ebgp connect=yes listen=yes")
    B("/routing bgp instance add name=gbi as=65002 router-id=192.168.99.2")
    B("/routing bgp connection add name=gbc instance=gbi remote.address=192.168.99.1 remote.as=65001 local.address=192.168.99.2 as=65002 local.role=ebgp connect=yes listen=yes")
    established = False
    for i in range(12):
        time.sleep(5)
        _, sA = A("/routing bgp session print")
        LINES.append("$ [37284] bgp session poll%d\n%s\n" % (i, sA))
        if re.search(r"established|state=e", sA, re.I):
            established = True
            break
    _, sB = B("/routing bgp session print")
    A("/routing bgp session print detail")
    B("/routing bgp session print detail")
    dump_rc, dump_out = A("/routing bgp session dump-saved-advertisements numbers=0 save-to=ggbgp.txt", timeout=40)
    _, files = A('/file print detail where name~"ggbgp"')
    RESULTS["bgp"] = {"verdict": "PASS" if (established and dump_rc == 0 and "ggbgp" in files) else ("PARTIAL" if established else "FAIL"),
                      "note": "established=%s dump_rc=%s files=%r" % (established, dump_rc, files[:300])}
    A('/file remove [find name~"ggbgp"]')
    A("/routing bgp connection remove [find name=gbc]")
    A("/routing bgp instance remove [find name=gbi]")
    B("/routing bgp connection remove [find name=gbc]")
    B("/routing bgp instance remove [find name=gbi]")
    A("/ip address remove [find address=192.168.99.1/24]")
    B("/ip address remove [find address=192.168.99.2/24]")

    afterA = A("/export terse")[1]
    afterB = B("/export terse")[1]
    dA = [l for l in norm(afterA) if l not in norm(beforeA)] + [l for l in norm(beforeA) if l not in norm(afterA)]
    dB = [l for l in norm(afterB) if l not in norm(beforeB)] + [l for l in norm(beforeB) if l not in norm(afterB)]
    RESULTS["cleanup"] = {"verdict": "PASS" if not dA and not dB else "PARTIAL", "note": "diffA=%r diffB=%r" % (dA, dB)}
    with open(EV + "/phase2b.txt", "w") as f:
        f.write("# phase2b focused IPsec/BGP\ndiffA=%r\ndiffB=%r\n%s\n" % (dA, dB, "\n".join(LINES)))
    with open(EV + "/phase2b_verdicts.json", "w") as f:
        json.dump(RESULTS, f, indent=1)
    print(json.dumps(RESULTS, indent=1))


if __name__ == "__main__":
    main()
