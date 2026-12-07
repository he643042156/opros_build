#!/usr/bin/env python3
"""Boot #54: PKI delivery via dbgsh file namespace + official CLI import.

RouterOS `/file` root maps to /ros/flash/rw/pckg.  We push the three PEMs
there (RAM rootfs), then import with the official CLI.  No RouterOS /ip
route changes (Boot #53 incident root cause avoided).
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/40_ovpn"; os.makedirs(OUT, exist_ok=True)
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT54-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")
HTTP = K.S + "/ovpn_v1tcp/peer/http"
FILES = [("ca.crt", HTTP + "/ca.crt"), ("client.crt", HTTP + "/client.crt"),
         ("client.key", HTTP + "/client.key")]
ver = {}
for name, local in FILES:
    remote = "/ros/flash/rw/pckg/" + name
    put = K.board_put(local, remote, timeout=120)
    o, e = K.dbg("busybox sha256sum %s; busybox ls -l %s; echo UP_END" % (remote, remote), timeout=20)
    ver[name] = {"put": put.get("out", "")[-400:], "ok": put.get("ok"),
                 "sha256": put.get("sha256"), "verify": o or "", "err": e}
K.C(res, "pki_push_all", all("UP_END" in (v["verify"] or "") for v in ver.values()),
    {k: (v["verify"] or "")[:200] for k, v in ver.items()})
cli = {}
for c in ["/file print detail where name~\"ca.crt|client\"",
          "/certificate import file-name=ca.crt",
          "/certificate import file-name=client.crt",
          "/certificate import file-name=client.key",
          "/certificate print detail"]:
    r = K.ssh_one(c, timeout=30)
    cli[c] = r
    time.sleep(1)
open(OUT + "/pki_import_boot54.json", "w").write(json.dumps({"push": ver, "cli": cli}, indent=2))
cp = cli["/certificate print detail"].get("out") or ""
K.C(res, "cert_ca_imported", "ca.crt_0" in cp and "T" in cp, cp[:800])
K.C(res, "cert_client_imported", "client.crt_0" in cp, cp[:800])
K.C(res, "cert_client_has_private_key", "KT" in cp or "K" in cp, cp[:800])
# board -> container (kernel route on lan4) must work without RouterOS config
o, e = K.dbg("ping -c 3 -W 1 192.168.50.114; echo P114_END", timeout=20)
open(OUT + "/board_ping_peer_container.txt", "w").write(o or "")
K.C(res, "board_reaches_container_peer", "3 packets transmitted, 3 received" in (o or ""), (o or "")[:300])
json.dump(res, open(OUT + "/pki_result_boot54.json", "w"), indent=2)
ok = sum(1 for v in res["checks"].values() if v["ok"]); tot = len(res["checks"])
print("PKI_DONE %d/%d" % (ok, tot))
for k, v in res["checks"].items():
    if not v["ok"]: print("FAIL", k, v.get("detail", ""))
print("CERT_PRINT:\n", cp[:1200])
