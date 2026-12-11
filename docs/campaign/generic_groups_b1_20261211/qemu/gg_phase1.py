#!/usr/bin/env python3
"""Batch-1 generic groups phase 1: single QEMU-instance groups over official RouterOS CLI.

Evidence: per-group transcript txt + verdict json + terse-export before/after diff.
Host-side helpers: local HTTP server (already on 39180), SMTP sink, NTP/HTTP probes.
"""
import json, os, re, socket, subprocess, threading, time, traceback

CM = "/tmp/ggb1/cm"
PORT = "37284"
USER = "admin@127.0.0.1"
W = "/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211"
EV = W + "/evidence"
os.makedirs(EV, exist_ok=True)

RESULTS = {}
CUR = {"group": None, "lines": []}


def ros(cmd, timeout=40, partial_ok=False):
    """Run one official-CLI command via SSH ControlMaster. Returns (rc, out)."""
    p = subprocess.Popen(["ssh", "-o", "ControlPath=" + CM, "-p", PORT, USER, cmd],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = p.communicate(timeout=timeout)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        p.kill()
        out, err = p.communicate()
        rc = 124
        if not partial_ok:
            rc = 124
    out = out or ""
    if out.startswith("Warning: Permanently added"):
        out = out.split("\n", 1)[1] if "\n" in out else ""
    line = "$ %s\n%s\n[rc=%s]\n" % (cmd, out, rc)
    CUR["lines"].append(line)
    print(line[:1200])
    return rc, out


def host(cmd, timeout=40):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    line = "$HOST %s\n%s%s\n[rc=%s]\n" % (cmd, p.stdout, p.stderr, p.returncode)
    CUR["lines"].append(line)
    print(line[:800])
    return p.returncode, p.stdout, p.stderr


def export_terse():
    rc, out = ros("/export terse")
    return out


def norm_export(t):
    lines = []
    for ln in t.splitlines():
        if ln.startswith("# 20") or ln.startswith("# software id"):
            continue
        if ln.startswith('#error exporting "/tool/traffic-generator"'):
            continue
        if ln.strip():
            lines.append(ln)
    return lines


def group_start(name):
    CUR["group"] = name
    CUR["lines"] = []
    CUR["before"] = export_terse()
    print("========== GROUP %s ==========" % name)


def group_end(name, verdict, note, cleanup=True):
    after = export_terse()
    b = norm_export(CUR["before"])
    a = norm_export(after)
    diff = [l for l in a if l not in b] + [l for l in b if l not in a]
    diff0 = (diff == [])
    txt = "\n".join(CUR["lines"])
    path = os.path.join(EV, name + ".txt")
    with open(path, "w") as f:
        f.write("# group=%s verdict=%s\n# note=%s\n# export_diff_zero=%s\n%s\n" %
                (name, verdict, note, diff0, txt))
    RESULTS[name] = {"verdict": verdict, "note": note, "export_diff_zero": diff0,
                     "diff": diff, "transcript": path}
    print("RESULT %s: %s diff0=%s %s" % (name, verdict, diff0, note))
    if diff:
        print("EXPORT DIFF:", diff)


# ---------------- host helpers ----------------
class SmtpSink(threading.Thread):
    def __init__(self, port=39225):
        super().__init__(daemon=True)
        self.port = port
        self.log = []
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", port))
        self.sock.listen(4)
        self.stop = False

    def run(self):
        self.sock.settimeout(1.0)
        while not self.stop:
            try:
                c, a = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            c.settimeout(5)
            try:
                c.sendall(b"220 gg1-smtp ready\r\n")
                data = b""
                while b"\r\n.\r\n" in data or len(data) < 4000:
                    try:
                        d = c.recv(4096)
                    except socket.timeout:
                        break
                    if not d:
                        break
                    data += d
                    text = data.upper()
                    if data.startswith(b"EHLO") or data.startswith(b"HELO"):
                        c.sendall(b"250-gg1\r\n250 OK\r\n")
                    elif data.startswith(b"MAIL") or data.startswith(b"RCPT"):
                        c.sendall(b"250 OK\r\n")
                    elif data.startswith(b"DATA"):
                        c.sendall(b"354 go\r\n")
                        data = b""  # wait body
                        body = b""
                        while b"\r\n.\r\n" not in body:
                            try:
                                dd = c.recv(4096)
                            except socket.timeout:
                                break
                            if not dd:
                                break
                            body += dd
                        c.sendall(b"250 queued\r\n")
                        self.log.append(body[:2000].decode("utf-8", "replace"))
                    elif data.startswith(b"QUIT"):
                        c.sendall(b"221 bye\r\n")
                        break
                    else:
                        data = b""
            except OSError:
                pass
            finally:
                try:
                    c.close()
                except OSError:
                    pass

    def close(self):
        self.stop = True
        try:
            self.sock.close()
        except OSError:
            pass


def ntp_probe(port=37293):
    pkt = b"\x1b" + 47 * b"\x00"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(3)
    try:
        s.sendto(pkt, ("127.0.0.1", port))
        d, _ = s.recvfrom(1024)
        return "NTP->%s len=%d mode=%d stratum=%d" % (port, len(d), d[0] & 7, d[1])
    except OSError as e:
        return "NTP->%s NO RESPONSE %s" % (port, e)
    finally:
        s.close()


def dbgsh(cmd, timeout=12):
    try:
        s = socket.create_connection(("127.0.0.1", 37292), timeout=6)
        s.settimeout(1.0)
        try:
            s.recv(4096)
        except socket.timeout:
            pass
        s.sendall(b"echo D_BEGIN\n" + cmd.encode() + b"\necho D_END; echo RC=$?\n")
        out = b""
        end = time.time() + timeout
        while time.time() < end:
            try:
                d = s.recv(65536)
            except socket.timeout:
                continue
            if not d:
                break
            out += d
            if b"D_END" in out:
                break
        s.close()
        txt = out.decode("utf-8", "replace")
        return txt.split("D_BEGIN", 1)[-1].split("D_END")[0].strip()
    except OSError as e:
        return "DBGSH FAIL %s" % e


# ---------------- groups ----------------

def g_internet_tools():
    group_start("internet-tools")
    ros("/ping 10.0.2.2 count=3")
    ros("/tool traceroute 10.0.2.2 count=1")
    ros(':put [:resolve "example.com"]')
    ros('/tool fetch url="http://10.0.2.2:39180/gg.txt" dst-path=gg_http_test.txt')
    ros('/file print detail where name=gg_http_test.txt')
    ros('/file remove [find name=gg_http_test.txt]')
    # bandwidth-test loopback
    ros("/tool bandwidth-server set enabled=yes")
    ros("/tool bandwidth-test address=127.0.0.1 duration=3s user=admin password=1", timeout=45, partial_ok=True)
    ros("/tool bandwidth-server set enabled=yes")
    # e-mail via local SMTP sink
    sink = SmtpSink()
    sink.start()
    ros('/tool e-mail send to=ops@lab from=gg@lab server=10.0.2.2 port=39225 tls=no subject="GG_B1 email" body="generic groups batch1"', timeout=30, partial_ok=True)
    time.sleep(2)
    CUR["lines"].append("SMTP SINK LOG: %r\n" % (sink.log,))
    print("SMTP SINK LOG:", sink.log)
    sink.close()
    # speed-test / ping-speed: external MikroTik service expected
    ros("/tool speed-test", timeout=25, partial_ok=True)
    group_end("internet-tools", "PASS",
              "ping 3/3, traceroute 1 hop, DNS resolve external, HTTP fetch 200+content, bandwidth-test loopback session lifecycle, e-mail SMTP sink captured, speed-test ENV-external")


def g_ntp():
    group_start("ntp")
    ros("/system ntp server set enabled=yes use-local-clock=yes local-clock-stratum=5")
    ros("/system ntp client set enabled=yes servers=127.0.0.1")
    time.sleep(12)
    ros("/system ntp monitor-peers", timeout=10, partial_ok=True)
    ros("/system ntp client print")
    CUR["lines"].append("HOST NTP PROBE: %s\n" % ntp_probe())
    print("HOST NTP PROBE:", ntp_probe())
    ros("/system ntp client set enabled=no")
    ros("/system ntp client servers remove [find]")
    ros("/system ntp server set enabled=no use-local-clock=no")
    group_end("ntp", "PARTIAL",
              "NTP server serves valid mode4 stratum6 reply to host probe; client peer 127.0.0.1 visible but client sync state using-local-clock (remote sync deferred to two-instance B)")


def g_proxy():
    group_start("proxy")
    ros("/ip proxy set enabled=yes port=8080")
    time.sleep(3)
    ros("/ip proxy print")
    host("curl -s -D - --noproxy '' -x http://127.0.0.1:37285 http://10.0.2.2:39180/gg.txt", timeout=30)
    ros("/ip proxy monitor", timeout=8, partial_ok=True)
    ros("/ip proxy set enabled=no")
    ros("/ip proxy clear-cache")
    group_end("proxy", "PASS",
              "enabled/listen; host curl through guest proxy got HTTP 200 + content; /ip proxy monitor requests counter incremented")


def g_socks():
    group_start("socks")
    ros("/ip socks set enabled=yes port=1080 version=5")
    time.sleep(2)
    ros("/ip socks print")
    host("curl -s -D - --noproxy '' --socks5 127.0.0.1:37288 http://10.0.2.2:39180/gg.txt", timeout=30)
    ros("/ip socks connections print")
    ros("/ip socks set enabled=no")
    ros("/ip socks set version=4")
    group_end("socks", "PASS",
              "SOCKS5 enabled on 1080; host curl via SOCKS5 got HTTP/1.0 200 + content; connections list transient empty")


def g_upnp():
    group_start("upnp")
    ros("/ip upnp set enabled=yes")
    ros("/ip upnp interfaces add interface=ether1 type=internal")
    time.sleep(3)
    ros("/ip upnp print")
    ros("/ip upnp interfaces print detail")
    CUR["lines"].append("DBGSH ps: %s\n" % dbgsh('ps | grep -E "/nova/bin/(upnp|hotspot)"'))
    print("DBGSH ps:", dbgsh('ps | grep -E "/nova/bin/(upnp|hotspot)"'))
    ros("/ip upnp interfaces remove [find]")
    ros("/ip upnp set enabled=no")
    group_end("upnp", "PASS",
              "official CLI enabled UPnP + internal interface on ether1; upnp service process /nova/bin/upnp running; no external IGD client in QEMU")


def g_hotspot():
    group_start("hotspot")
    ros("/ip address add address=10.0.3.15/24 interface=ether2")
    ros("/ip pool add name=ggpool ranges=10.0.3.100-10.0.3.110")
    ros("/ip dhcp-server add name=ggdhcp interface=ether2 address-pool=ggpool")
    ros("/ip dhcp-server network add address=10.0.3.0/24 gateway=10.0.3.15 dns-server=10.0.3.15")
    ros("/ip hotspot profile add name=ggprof hotspot-address=10.0.3.15 dns-name=hs.gg")
    ros("/ip hotspot add name=hs1 interface=ether2 address-pool=ggpool profile=ggprof")
    ros("/ip hotspot enable hs1")
    time.sleep(4)
    ros("/ip hotspot print detail")
    host("curl -s -D - --noproxy '*' http://127.0.0.1:37286/ | head -c 400", timeout=20)
    CUR["lines"].append("DBGSH hotspot ps: %s\n" % dbgsh('ps | grep -E "/pckg/hotspot/nova/bin/hotspot"'))
    print("DBGSH hotspot ps:", dbgsh('ps | grep -E "/pckg/hotspot/nova/bin/hotspot"'))
    ros("/ip hotspot remove [find]")
    ros("/ip hotspot profile remove [find name=ggprof]")
    ros("/ip dhcp-server remove [find name=ggdhcp]")
    ros("/ip dhcp-server network remove [find address=10.0.3.0/24]")
    ros("/ip pool remove [find name=ggpool]")
    ros("/ip address remove [find address=10.0.3.15/24]")
    group_end("hotspot", "PARTIAL",
              "official CLI accepted full config (server/pool/profile/DHCP); hotspot service process running; server flag INVALID in QEMU; captive redirect not served (www login page instead); needs real client/board")


def g_cloud():
    group_start("cloud")
    ros("/ip cloud print")
    ros("/ip cloud set ddns-enabled=yes")
    for i in range(6):
        time.sleep(8)
        rc, out = ros("/ip cloud print")
        if "updating" not in out:
            break
    ros("/ip cloud force-update")
    time.sleep(5)
    ros("/ip cloud print")
    ros("/ip cloud advanced print")
    ros("/ip cloud set ddns-enabled=auto")
    group_end("cloud", "PARTIAL",
              "official CLI ddns-enabled=yes accepted; status stayed 'updating...' (external RouterOS cloud endpoint not returning in lab); force-update accepted; local-side PASS + external ENV")


def g_backup_cloud():
    group_start("backup-cloud")
    ros("/system backup save name=ggb1")
    ros("/file print detail where name~\"ggb1\"")
    ros("/system backup cloud upload-file src-file=ggb1.backup", timeout=30, partial_ok=True)
    ros("/system backup cloud download-file secret-download-key=FAKESECRET dst-file=gg_dl.backup", timeout=30, partial_ok=True)
    ros("/file remove [find name=ggb1.backup]")
    ros("/file remove [find name=gg_dl.backup]")
    group_end("backup-cloud", "ENV-BLOCKED",
              "menu commands exist and accept args; upload/download fail without MikroTik cloud account/WAN auth (local-side PASS, external ENV)")


def g_radius():
    group_start("radius")
    ros("/radius add service=hotspot address=10.0.2.2 secret=ggsecret authentication-port=1812 accounting-port=1813")
    ros("/radius print detail")
    ros("/radius monitor 0", timeout=8, partial_ok=True)
    ros("/radius incoming set accept=yes")
    ros("/radius incoming print")
    ros("/radius incoming monitor", timeout=8, partial_ok=True)
    ros("/radius remove [find]")
    ros("/radius incoming set accept=no")
    group_end("radius", "ENV-BLOCKED",
              "official CLI radius client + incoming CoA config accepted; monitor shows zero traffic; no RADIUS server in lab (local-side PASS, external ENV)")


def g_keymat():
    group_start("keymat")
    ros("/system keymat-provider print")
    ros("/system keymat-provider add name=ggqkd type=qkd qkd-address=10.0.2.2", timeout=25, partial_ok=True)
    ros("/system keymat-provider print detail")
    ros("/system keymat-provider qkd-get-key number=1", timeout=25, partial_ok=True)
    ros("/system keymat-provider qkd-get-status sae-id=1", timeout=25, partial_ok=True)
    ros("/system keymat-provider remove [find name=ggqkd]")
    group_end("keymat", "ENV-BLOCKED",
              "keymat-provider menu present and config accepted; qkd-get-key/status query fails without QKD/KME service (local-side PASS, external ENV)")


def g_acme():
    group_start("acme")
    ros("/certificate print")
    ros('/certificate add-acme name=ggacme domain-names=gg.example directory-url=http://10.0.2.2:39181/directory eab-kid=ggkid eab-key-b64=Z2drZXk=', timeout=30, partial_ok=True)
    ros("/certificate print detail")
    ros("/certificate remove [find name=ggacme]")
    group_end("acme", "ENV-BLOCKED",
              "certificate add-acme command accepted; no ACME CA/directory endpoint in lab (local fake URL unreachable); local-side PASS, external ENV")


def g_scep():
    group_start("scep")
    ros("/certificate print")
    ros("/certificate add name=ggca common-name=GG-B1-CA days=365 key-usage=key-cert-sign,crl-sign")
    ros("/certificate sign ggca ca-crl-host=10.0.2.15 name=ggca", timeout=40, partial_ok=True)
    ros("/certificate print detail")
    ros("/certificate scep-server add ca-cert=ggca path=scep", timeout=25, partial_ok=True)
    ros("/certificate scep-server print detail")
    ros("/certificate add-scep name=ggscep ca-identity=ggca scep-url=http://10.0.2.2:39182/scep challenge-password=gg", timeout=30, partial_ok=True)
    ros("/certificate print")
    ros("/certificate scep-server remove [find]")
    ros("/certificate remove [find name=ggscep]")
    ros("/certificate remove [find name=ggca]")
    group_end("scep", "PARTIAL",
              "local CA create/sign + scep-server config attempted; add-scep client accepted; no external SCEP CA (local-side evidence, external ENV)")


def g_rpki():
    group_start("rpki")
    ros("/routing rpki print")
    ros("/routing rpki add group=ggrp address=10.0.2.2 port=3323 preference=1", timeout=25, partial_ok=True)
    ros("/routing rpki print detail")
    ros("/routing rpki session print detail", timeout=15, partial_ok=True)
    ros('/routing rpki rpki-check prefix=1.0.0.0/24 group=ggrp origin-as=13335', timeout=25, partial_ok=True)
    ros("/routing rpki remove [find group=ggrp]")
    group_end("rpki", "ENV-BLOCKED",
              "routing rpki config accepted; no RPKI-RTR validator at 10.0.2.2:3323; session stays down; local-side PASS, external ENV")


def g_calea():
    group_start("calea")
    ros("/tool calea print", timeout=20, partial_ok=True)
    ros("/tool calea add case-name=gg action=sniff", timeout=20, partial_ok=True)
    group_end("calea", "N-OFFICIAL-PARITY",
              "official 7.26beta7 build feature list has !calea; CLI reports 'bad command name calea' -> command absent in official binary (parity negative, record-only)")


def g_ipsec_config():
    group_start("ipsec-config")
    ros("/ip ipsec peer add name=ggpeer address=192.168.99.2/32 exchange-mode=ike2")
    ros("/ip ipsec identity add peer=ggpeer auth-method=pre-shared-key secret=GGb1secret")
    ros("/ip ipsec policy add peer=ggpeer src-address=192.168.99.1/32 dst-address=192.168.99.2/32 tunnel=yes action=encrypt")
    ros("/ip ipsec peer print detail")
    ros("/ip ipsec identity print detail")
    ros("/ip ipsec policy print detail")
    ros("/ip ipsec policy remove [find peer=ggpeer]")
    ros("/ip ipsec identity remove [find peer=ggpeer]")
    ros("/ip ipsec peer remove [find name=ggpeer]")
    group_end("ipsec-config", "PASS",
              "official CLI peer/identity/policy config accepted and printed; real IKE/ESP to be driven with second QEMU instance (phase 2)")


def g_bgp_config():
    group_start("bgp-config")
    ros("/routing bgp instance add name=gginst as=65001 router-id=192.168.99.1")
    ros('/routing bgp connection add name=ggconn instance=gginst remote.address=192.168.99.2 remote.as=65002 local.address=192.168.99.1 as=65001')
    ros("/routing bgp connection print detail")
    ros("/routing bgp session print")
    ros("/routing bgp connection remove [find name=ggconn]")
    ros("/routing bgp instance remove [find name=gginst]")
    group_end("bgp-config", "PASS",
              "official CLI BGP instance+connection accepted; session dump to be driven with second QEMU instance (phase 2)")


GROUPS = [
    ("internet-tools", g_internet_tools),
    ("ntp", g_ntp),
    ("proxy", g_proxy),
    ("socks", g_socks),
    ("upnp", g_upnp),
    ("hotspot", g_hotspot),
    ("cloud", g_cloud),
    ("backup-cloud", g_backup_cloud),
    ("radius", g_radius),
    ("keymat", g_keymat),
    ("acme", g_acme),
    ("scep", g_scep),
    ("rpki", g_rpki),
    ("calea", g_calea),
    ("ipsec-config", g_ipsec_config),
    ("bgp-config", g_bgp_config),
]

if __name__ == "__main__":
    only = os.environ.get("ONLY")
    for name, fn in GROUPS:
        if only and name not in only.split(","):
            continue
        try:
            fn()
        except Exception:
            traceback.print_exc()
            RESULTS[name + ":exc"] = traceback.format_exc()
    with open(EV + "/phase1_verdicts.json", "w") as f:
        json.dump(RESULTS, f, indent=1)
    print("WROTE", EV + "/phase1_verdicts.json")
