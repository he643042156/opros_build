#!/usr/bin/env python3
"""Follow-up 2: encrypted backup upload; keymat hkdf 32B provider + qkd-get-key/status."""
import subprocess

CM = "/tmp/ggb1/cm"
PORT = "37284"
OUT = "/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211/evidence/followups2.txt"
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


print("== backup cloud encrypted upload ==")
ros("/system backup save name=ggb1 password=ggpass1")
ros('/system backup cloud upload-file src-file=ggb1.backup action=upload', timeout=30)
ros("/file print detail where name~\"ggb1\"")
ros("/file remove [find name=ggb1.backup]")

print("== keymat hkdf 32B ==")
sec = "0123456789abcdef0123456789abcdef"
ros("/system keymat-provider add name=ggk type=hkdf hkdf-secret=%s hkdf-hash=sha256" % sec)
ros("/system keymat-provider print detail")
ros("/system keymat-provider qkd-get-key numbers=0", timeout=20)
ros("/system keymat-provider qkd-get-status numbers=0", timeout=20)
ros("/system keymat-provider remove [find name=ggk]")
ros("/export terse")

with open(OUT, "w") as f:
    f.write("\n".join(lines))
print("WROTE", OUT)
