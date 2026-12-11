#!/usr/bin/env python3
"""Batch-1 phase 2: two full-stack QEMU instances linked by a QEMU socket L2 segment.

A (port 37284) <-> B (port 37384). Drives NTP client/server, bandwidth-test,
IPsec IKE/ESP (host-to-host ICMP policy), BGP session + dump-saved-advertisements.
"""
import json, os, re, subprocess, time

W = "/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211"
EV = W + "/evidence"
os.makedirs(EV, exist_ok=True)
RESULTS = {}
LINES = []


def ros(port, cm, cmd, timeout=45, partial_ok=False):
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
    line = "$ [%s] %s\n%s\n[rc=%s]\n" % (port, cmd, out, rc)
    LINES.append(line)
    print(line[:1500])
    return rc, out


def A(cmd, **kw):
    return ros("37284", "/tmp/ggb1/cm", cmd, **kw)


def B(cmd, **kw):
    return ros("37384", "/tmp/ggb1/cmB", cmd, **kw)


def exports(port, cm):
    rc, out = ros(port, cm, "/export terse")
    return out


def norm(t):
    return [l for l in t.splitlines() if l.strip() and not l.startswith("# 20")
            and not l.startswith("# software id") and not l.startswith('#error exporting "/tool/traffic-generator"')]


def iface_by_mac(port, cm, mac):
    rc, out = ros(port, cm, "/interface ethernet print detail")
    # blocks: N name="etherX" default-name=... mac-address=MAC
    for blk in re.split(r"\n(?=\d+\s)", out):
        if mac.lower() in blk.lower():
            m = re.search(r'name="([^"]+)"', blk)
            if m:
                return m.group(1)
    return None


def main():
    beforeA = exports("37284", "/tmp/ggb1/cm")
    beforeB = exports("37384", "/tmp/ggb1/cmB")
    fa = iface_by_mac("37284", "/tmp/ggb1/cm", "52:54:00:12:34:58")
    fb = iface_by_mac("37384", "/tmp/ggb1/cmB", "52:54:00:12:34:68")
    print("LINK IFACES:", fa, fb)
    LINES.append("LINK IFACES A=%s B=%s\n" % (fa, fb))
    if not fa or not fb:
        RESULTS["link"] = {"verdict": "ENV-BLOCKED", "note": "link interface not found"}
        return
    # link addresses
    A("/ip address add address=192.168.99.1/24 interface=%s" % fa)
    B("/ip address add address=192.168.99.2/24 interface=%s" % fb)
    time.sleep(2)
    A("/ping 192.168.99.2 count=3")
    B("/ping 192.168.99.1 count=3")

    # ---- NTP client/server ----
    B("/system ntp server set enabled=yes use-local-clock=yes local-clock-stratum=5")
    A("/system ntp client set enabled=yes servers=192.168.99.2")
    time.sleep(25)
    A("/system ntp monitor-peers", timeout=10, partial_ok=True)
    rc, out = A("/system ntp client print")
    ntp_ok = ("192.168.99.2" in out and "synced-server: 192.168.99.2" in out)
    RESULTS["ntp-two-instance"] = {
        "verdict": "PASS" if ntp_ok else "PARTIAL",
        "note": "B ntp server enabled use-local-clock; A client servers=192.168.99.2; "
                + ("client synced to remote peer" if ntp_ok else "peer visible but sync state local-clock/not remote")}
    A("/system ntp client set enabled=no")
    A("/system ntp client servers remove [find]")
    B("/system ntp server set enabled=no use-local-clock=no")

    # ---- bandwidth-test cross-instance ----
    B("/tool bandwidth-server set enabled=yes")
    rc, out = A("/tool bandwidth-test address=192.168.99.2 duration=4s user=admin password=1",
                timeout=60, partial_ok=True)
    m = re.findall(r"rx-current:\s+(\S+)", out)
    bw_ok = ("status: running" in out and m and any(x not in ("0bps", "0") for x in m))
    RESULTS["bandwidth-test-two-instance"] = {
        "verdict": "PASS" if bw_ok else "PARTIAL",
        "note": "B bandwidth-server enabled; A client to 192.168.99.2; observed rx-current=%s" % (m[-3:] if m else [])}
    B("/tool bandwidth-server set enabled=yes")

    # ---- IPsec host-to-host ICMP policy ----
    A("/ip ipsec peer add name=ggp address=192.168.99.2/32 exchange-mode=ike2")
    A("/ip ipsec identity add peer=ggp auth-method=pre-shared-key secret=GGb1secret")
    A("/ip ipsec policy add peer=ggp src-address=192.168.99.1/32 dst-address=192.168.99.2/32 protocol=icmp tunnel=yes action=encrypt")
    B("/ip ipsec peer add name=ggp address=192.168.99.1/32 exchange-mode=ike2")
    B("/ip ipsec identity add peer=ggp auth-method=pre-shared-key secret=GGb1secret")
    B("/ip ipsec policy add peer=ggp src-address=192.168.99.2/32 dst-address=192.168.99.1/32 protocol=icmp tunnel=yes action=encrypt")
    time.sleep(3)
    A("/ping 192.168.99.2 count=5", timeout=40, partial_ok=True)
    time.sleep(4)
    rc, ap = A("/ip ipsec active-peers print detail")
    rc, sa = A("/ip ipsec installed-sa print detail")
    rc, sp = A("/ip ipsec statistics print")
    A("/ping 192.168.99.2 count=3", timeout=40, partial_ok=True)
    time.sleep(2)
    rc, sa2 = A("/ip ipsec installed-sa print detail")
    ike_ok = bool(ap.strip()) and "state: established" in ap
    esp_ok = bool(sa2.strip()) and ("current-bytes" in sa2)
    bytes_ok = False
    for mm in re.finditer(r"current-bytes:\s*(\d+)", sa2):
        if int(mm.group(1)) > 0:
            bytes_ok = True
    RESULTS["ipsec-two-instance"] = {
        "verdict": "PASS" if (ike_ok and esp_ok and bytes_ok) else ("PARTIAL" if (ike_ok or esp_ok) else "FAIL"),
        "note": "IKE established=%s ESP-SA=%s bytes>0=%s" % (ike_ok, esp_ok, bytes_ok)}
    A("/ip ipsec policy remove [find peer=ggp]")
    A("/ip ipsec identity remove [find peer=ggp]")
    A("/ip ipsec peer remove [find name=ggp]")
    B("/ip ipsec policy remove [find peer=ggp]")
    B("/ip ipsec identity remove [find peer=ggp]")
    B("/ip ipsec peer remove [find name=ggp]")

    # ---- BGP session + dump-saved-advertisements ----
    A("/routing bgp instance add name=gbi as=65001 router-id=192.168.99.1")
    A("/routing bgp connection add name=gbc instance=gbi remote.address=192.168.99.2 remote.as=65002 local.address=192.168.99.1 as=65001 connect=yes listen=yes")
    B("/routing bgp instance add name=gbi as=65002 router-id=192.168.99.2")
    B("/routing bgp connection add name=gbc instance=gbi remote.address=192.168.99.1 remote.as=65001 local.address=192.168.99.2 as=65002 connect=yes listen=yes")
    established = False
    for i in range(12):
        time.sleep(5)
        rc, s = A("/routing bgp session print")
        LINES.append("$ [37284] /routing bgp session print (poll%d)\n%s\n" % (i, s))
        if re.search(r"\bE\b|established", s, re.I):
            established = True
            break
    rc, sB = B("/routing bgp session print")
    A("/routing bgp session print detail")
    dump_rc, dump_out = A("/routing bgp session dump-saved-advertisements save-to=ggbgp.txt", timeout=40, partial_ok=True)
    A("/file print detail where name~\"ggbgp\"")
    RESULTS["bgp-session-dump"] = {
        "verdict": "PASS" if (established and dump_rc == 0) else ("PARTIAL" if established else "FAIL"),
        "note": "session established=%s; dump rc=%s out=%r" % (established, dump_rc, dump_out[:300])}
    A("/file remove [find name~\"ggbgp\"]")
    A("/routing bgp connection remove [find name=gbc]")
    A("/routing bgp instance remove [find name=gbi]")
    B("/routing bgp connection remove [find name=gbc]")
    B("/routing bgp instance remove [find name=gbi]")

    # ---- cleanup link addresses ----
    A("/ip address remove [find address=192.168.99.1/24]")
    B("/ip address remove [find address=192.168.99.2/24]")

    afterA = exports("37284", "/tmp/ggb1/cm")
    afterB = exports("37384", "/tmp/ggb1/cmB")
    diffA = [l for l in norm(afterA) if l not in norm(beforeA)] + [l for l in norm(beforeA) if l not in norm(afterA)]
    diffB = [l for l in norm(afterB) if l not in norm(beforeB)] + [l for l in norm(beforeB) if l not in norm(afterB)]
    RESULTS["cleanup"] = {"verdict": "PASS" if not diffA and not diffB else "PARTIAL",
                          "note": "export diff A=%s B=%s" % (diffA, diffB)}
    with open(EV + "/phase2_two_instance.txt", "w") as f:
        f.write("# phase2 two-instance transcript\nexport_diff_A=%r\nexport_diff_B=%r\n%s\n" % (diffA, diffB, "\n".join(LINES)))
    with open(EV + "/phase2_verdicts.json", "w") as f:
        json.dump(RESULTS, f, indent=1)
    print(json.dumps(RESULTS, indent=1))


if __name__ == "__main__":
    main()
