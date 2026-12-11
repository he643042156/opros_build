#!/usr/bin/env python3
"""Follow-up refinements: BGP local.role, backup-cloud action, keymat hkdf, SCEP paths."""
import subprocess

CM = "/tmp/ggb1/cm"
PORT = "37284"
OUT = "/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211/evidence/followups1.txt"
lines = []


def ros(cmd, timeout=40):
    p = subprocess.run(["ssh", "-o", "ControlPath=" + CM, "-p", PORT,
                        "admin@127.0.0.1", cmd],
                       capture_output=True, text=True, timeout=timeout)
    out = p.stdout
    if out.startswith("Warning: Permanently added"):
        out = out.split("\n", 1)[1] if "\n" in out else ""
    lines.append("$ %s\n%s\n[rc=%s]\n" % (cmd, out, p.returncode))
    print(lines[-1][:1200])
    return p.returncode, out


print("== BGP local.role ==")
ros("/routing bgp instance add name=gginst as=65001 router-id=192.168.99.1")
ros('/routing bgp connection add name=ggconn instance=gginst remote.address=192.168.99.2 remote.as=65002 local.address=192.168.99.1 as=65001 local.role=ebgp')
ros("/routing bgp connection print detail")
ros("/routing bgp session print")
ros("/routing bgp connection remove [find name=ggconn]")
ros("/routing bgp instance remove [find name=gginst]")

print("== backup-cloud action values ==")
ros("/system backup save name=ggb1")
for act in ("upload", "download"):
    cmd = "/system backup cloud upload-file src-file=ggb1.backup action=%s" % act
    ros(cmd, timeout=25)
ros("/system backup cloud download-file secret-download-key=FAKESECRET dst-file=gg_dl.backup action=download", timeout=25)
ros("/file print detail where name~\"ggb1\"")
ros("/file remove [find name=ggb1.backup]")

print("== keymat hkdf / qkd numbers ==")
ros("/system keymat-provider add name=ggk type=hkdf hkdf-secret=abcdef hkdf-hash=sha256")
ros("/system keymat-provider print detail")
ros("/system keymat-provider qkd-get-key numbers=0")
ros("/system keymat-provider qkd-get-status numbers=0")
ros("/system keymat-provider remove [find name=ggk]")

print("== SCEP path/template ==")
ros("/certificate add name=ggca common-name=GG-B1-CA days=365 key-usage=key-cert-sign,crl-sign")
ros("/certificate sign ggca ca-crl-host=10.0.2.15 name=ggca")
ros("/certificate scep-server add ca-cert=ggca path=/scep/gg")
ros("/certificate scep-server print detail")
ros("/certificate add-scep name=ggscep ca-identity=ggca template=ggtemplate scep-url=http://10.0.2.2:39182/scep challenge-password=gg", timeout=30)
ros("/certificate print detail")
ros("/certificate scep-server remove [find]")
ros("/certificate remove [find name=ggscep]")
ros("/certificate remove [find name=ggca]")
ros("/export terse")

with open(OUT, "w") as f:
    f.write("\n".join(lines))
print("WROTE", OUT)
