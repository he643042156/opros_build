#!/usr/bin/env python3
"""Minimal fake ACME directory endpoint on 127.0.0.1:39181, logs requests, then CLI add-acme."""
import http.server
import json
import socket
import socketserver
import subprocess
import threading
import time

LOG = []


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _log(self, body=b""):
        LOG.append("%s %s %r" % (self.command, self.path, body[:200]))
        print(LOG[-1], flush=True)

    def do_GET(self):
        self._log()
        if self.path.startswith("/directory"):
            d = {
                "newNonce": "http://10.0.2.2:39181/new-nonce",
                "newAccount": "http://10.0.2.2:39181/new-account",
                "newOrder": "http://10.0.2.2:39181/new-order",
                "revokeCert": "http://10.0.2.2:39181/revoke",
                "keyChange": "http://10.0.2.2:39181/key-change",
                "meta": {"termsOfService": "http://10.0.2.2:39181/tos"},
            }
            b = json.dumps(d).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Replay-Nonce", "Z2ctbm9uY2U")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        elif self.path.startswith("/new-nonce"):
            self.send_response(200)
            self.send_header("Replay-Nonce", "Z2ctbm9uY2U")
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

    def do_HEAD(self):
        self._log()
        self.send_response(200)
        self.send_header("Replay-Nonce", "Z2ctbm9uY2U")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(n) if n else b""
        self._log(body)
        self.send_response(400)
        self.send_header("Content-Type", "application/problem+json")
        self.send_header("Replay-Nonce", "Z2ctbm9uY2U")
        b = b'{"type":"urn:ietf:params:acme:error:serverInternal","detail":"gg fake"}'
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


srv = Srv(("127.0.0.1", 39181), H)
th = threading.Thread(target=srv.serve_forever, daemon=True)
th.start()

CMDS = [
    '/certificate add-acme name=ggacme domain-names=gg.example directory-url="http://10.0.2.2:39181/directory"',
    "/certificate print detail",
    "/certificate remove [find name=ggacme]",
]
for c in CMDS:
    print("$", c, flush=True)
    try:
        p = subprocess.run(["ssh", "-o", "ControlPath=/tmp/ggb1/cm", "-p", "37284",
                            "admin@127.0.0.1", c],
                           capture_output=True, text=True, timeout=60)
        print(p.stdout, p.stderr, "[rc=%s]" % p.returncode, flush=True)
    except subprocess.TimeoutExpired as e:
        print("TIMEOUT", e, flush=True)
    time.sleep(2)
time.sleep(1)
srv.shutdown()
with open("/home/free/xg-040g-md/fwdfast_rea/work/generic_groups_b1_20261211/evidence/acme_fake_requests.txt", "w") as f:
    f.write("\n".join(LOG) + "\n")
print("REQUESTS:", LOG, flush=True)
