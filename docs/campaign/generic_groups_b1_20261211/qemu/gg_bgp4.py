#!/usr/bin/env python3
"""BGP dump final: active advertised prefix + keep-sent + dump file observation."""
import json, re, subprocess, time

W = "/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211"
EV = W + "/evidence"
L = []


def ros(port, cm, cmd, timeout=45):
    p = subprocess.Popen(["ssh", "-o", "ControlPath=" + cm, "-p", port,
                          "admin@127.0.0.1", cmd], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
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
    L.append("$ [%s] %s\n%s\n[rc=%s]\n" % (port, cmd, out, rc))
    print(L[-1][:1000])
    return rc, out


def A(c, **k):
    return ros("37284", "/tmp/ggb1/cm", c, **k)


def B(c, **k):
    return ros("37384", "/tmp/ggb1/cmB", c, **k)


A("/ip address add address=192.168.99.1/24 interface=ether3")
B("/ip address add address=192.168.99.2/24 interface=ether2")
A("/ip address add address=10.99.1.1/24 interface=lo")
A("/ip address print")
A("/routing bgp instance add name=gbi as=65001 router-id=192.168.99.1")
A("/routing bgp connection add name=gbc instance=gbi remote.address=192.168.99.2 remote.as=65002 local.address=192.168.99.1 as=65001 local.role=ebgp connect=yes listen=yes output.keep-sent-attributes=yes output.network=10.99.1.0/24")
B("/routing bgp instance add name=gbi as=65002 router-id=192.168.99.2")
B("/routing bgp connection add name=gbc instance=gbi remote.address=192.168.99.1 remote.as=65001 local.address=192.168.99.2 as=65002 local.role=ebgp connect=yes listen=yes output.keep-sent-attributes=yes")
est = False
for i in range(15):
    time.sleep(5)
    _, s = A("/routing bgp session print")
    if "ESTABLISHED" in s:
        est = True
        break
time.sleep(8)
A("/routing bgp session print detail")
A("/routing bgp advertisements print")
B("/routing bgp advertisements print")
A("/routing bgp session dump-saved-advertisements numbers=0 save-to=ggbgp.txt", timeout=40)
time.sleep(5)
A("/file print detail")
A("/file print detail where name~\"ggbgp\"")
# try alternate path
A("/routing bgp session dump-saved-advertisements numbers=0 save-to=/flash/ggbgp2.txt", timeout=40)
time.sleep(5)
A("/file print detail where name~\"ggbgp\"")
verd = "PASS" if ("ggbgp" in A("/file print detail where name~\"ggbgp\"")[1]) else ("PARTIAL" if est else "FAIL")
res = {"established": est, "verdict": verd}
print(json.dumps(res))
A('/file remove [find name~"ggbgp"]')
A("/routing bgp connection remove [find name=gbc]")
A("/routing bgp instance remove [find name=gbi]")
B("/routing bgp connection remove [find name=gbc]")
B("/routing bgp instance remove [find name=gbi]")
A("/ip address remove [find address=10.99.1.1/24]")
A("/ip address remove [find address=192.168.99.1/24]")
B("/ip address remove [find address=192.168.99.2/24]")
with open(EV + "/bgp_dump3.txt", "w") as f:
    f.write("\n".join(L))
with open(EV + "/bgp_dump3_verdict.json", "w") as f:
    json.dump(res, f, indent=1)
