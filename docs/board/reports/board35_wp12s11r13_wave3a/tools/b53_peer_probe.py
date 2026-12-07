#!/usr/bin/env python3
"""Boot #53 peer reachability/service probe, executed from the board dbgsh."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/40_ovpn"; os.makedirs(OUT, exist_ok=True)
res = {}
# port probe
cmds = []
for p in (22, 23, 80, 443, 2222, 8080, 1194, 1195):
    cmds.append('echo "PROBE %d"; busybox nc -w 2 192.168.70.2 %d </dev/null; echo "RC%d=$?"' % (p, p, p))
cmds.append("echo PROBE_END")
o, e = K.dbg("\n".join(cmds), timeout=70)
open(OUT + "/peer_ports.txt", "w").write(o or "")
res["port_probe_raw"] = o or ""
# SSH banner
o2, e2 = K.dbg("busybox nc -w 3 192.168.70.2 22 </dev/null; echo SSH_RC=$?; echo SSH_END", timeout=20)
open(OUT + "/peer_ssh_banner.txt", "w").write(o2 or "")
res["ssh_banner"] = o2 or ""
# telnet banner/newline
o3, e3 = K.dbg("printf '\\r\\n' | busybox nc -w 3 192.168.70.2 23; echo TELNET_RC=$?; echo TEL_END", timeout=20)
open(OUT + "/peer_telnet_banner.txt", "w").write(o3 or "")
res["telnet"] = o3 or ""
# HTTP banner
o4, e4 = K.dbg("printf 'GET / HTTP/1.0\\r\\nHost: 192.168.70.2\\r\\n\\r\\n' | busybox nc -w 3 192.168.70.2 80; echo HTTP_RC=$?; echo HTTP_END", timeout=20)
open(OUT + "/peer_http_banner.txt", "w").write(o4 or "")
res["http"] = o4 or ""
json.dump(res, open(OUT + "/peer_probe.json", "w"), indent=2)
print("PEER_PROBE_DONE")
print("---- ports ----"); print(res["port_probe_raw"])
print("---- ssh ----"); print(res["ssh_banner"])
print("---- telnet ----"); print(res["telnet"])
print("---- http ----"); print(res["http"][:800])
