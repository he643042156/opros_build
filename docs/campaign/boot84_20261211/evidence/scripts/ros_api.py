#!/usr/bin/env python3
"""Minimal RouterOS API (8728) command executor with JSON capture.

Credentials come from the environment (ROS_HOST/ROS_USER/ROS_PASSWORD) and are
never written to the capture.  Each --cmd is a '|'-separated sentence:
  '/interface/bridge/set|numbers=b84vl|vlan-filtering=yes'
Leading '=' is added to attribute words automatically.
"""
import argparse
import json
import os
import socket
import sys
import time


def enc_len(n):
    if n < 0x80:
        return bytes([n])
    if n < 0x4000:
        return (n | 0x8000).to_bytes(2, "big")
    if n < 0x200000:
        return (n | 0xC00000).to_bytes(3, "big")
    if n < 0x10000000:
        return (n | 0xE0000000).to_bytes(4, "big")
    return b"\xf0" + n.to_bytes(4, "big")


def enc_word(w):
    b = w.encode() if isinstance(w, str) else w
    return enc_len(len(b)) + b


def send_sentence(sock, words):
    sock.sendall(b"".join(enc_word(w) for w in words) + b"\x00")


def recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        d = sock.recv(n - len(buf))
        if not d:
            raise EOFError("socket closed")
        buf += d
    return buf


def recv_word(sock):
    b0 = recv_exact(sock, 1)[0]
    if b0 < 0x80:
        return recv_exact(sock, b0)
    if b0 < 0xC0:
        b1 = recv_exact(sock, 1)[0]
        return recv_exact(sock, ((b0 & 0x3F) << 8) | b1)
    if b0 < 0xE0:
        b = recv_exact(sock, 2)
        return recv_exact(sock, ((b0 & 0x1F) << 16) | (b[0] << 8) | b[1])
    if b0 < 0xF0:
        b = recv_exact(sock, 3)
        return recv_exact(sock, ((b0 & 0x0F) << 24) | (b[0] << 16) |
                          (b[1] << 8) | b[2])
    if b0 == 0xF0:
        return recv_exact(sock, int.from_bytes(recv_exact(sock, 4), "big"))
    raise ValueError("bad length prefix 0x%02x" % b0)


def recv_sentence(sock):
    words = []
    while True:
        w = recv_word(sock)
        if not w:
            return words
        words.append(w.decode("utf-8", "replace"))


def transact(sock, words):
    send_sentence(sock, words)
    out = []
    while True:
        s = recv_sentence(sock)
        out.append(s)
        if s and s[0] in ("!done", "!trap", "!fatal"):
            return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cmd", action="append", default=[])
    ap.add_argument("--host", default=os.environ.get("ROS_HOST"))
    ap.add_argument("--user", default=os.environ.get("ROS_USER"))
    ap.add_argument("--port", type=int, default=8728)
    ap.add_argument("--timeout", type=float, default=15.0)
    args = ap.parse_args()
    if not args.host or not args.user:
        sys.exit("ROS_HOST/ROS_USER not set")
    pw = os.environ.get("ROS_PASSWORD", "")

    capture = {"host": args.host, "port": args.port, "exchanges": []}
    s = socket.create_connection((args.host, args.port), timeout=8)
    s.settimeout(args.timeout)
    login = transact(s, ["/login", "=name=" + args.user, "=password=" + pw])
    capture["exchanges"].append({"request": "/login (redacted)", "reply": login})
    if not any(x and x[0] == "!done" for x in login):
        print("LOGIN-FAILED", file=sys.stderr)
        json.dump(capture, open(args.out, "w"), indent=1)
        return 2

    for cmd in args.cmd:
        parts = cmd.split("|")
        words = [parts[0]]
        for p in parts[1:]:
            words.append(p if p.startswith("=") else "=" + p)
        try:
            rep = transact(s, words)
        except Exception as e:
            rep = [["!exception", str(e)]]
        capture["exchanges"].append({"request": words, "reply": rep})
        time.sleep(0.4)

    try:
        transact(s, ["/quit"])
    except Exception:
        pass
    s.close()
    json.dump(capture, open(args.out, "w"), indent=1)
    print("captured", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
