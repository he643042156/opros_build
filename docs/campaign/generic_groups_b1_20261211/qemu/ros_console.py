#!/usr/bin/env python3
"""Official RouterOS CLI over the QEMU serial console socket (batch-1 generic groups).

unix socket -> QEMU serial. Login admin/<pw>, answer vt102 CPR (ESC[6n),
run commands, delimit with :put markers. Captures raw bytes per command.
"""
import os, re, socket, sys, time

SOCK = os.environ.get("GG_CONSOLE", "/tmp/gb1a/gb1a-console.sock")
PASSWORD = os.environ.get("GG_ROS_PASSWORD", "1")
LOG = os.environ.get("GG_LOG", "/tmp/gb1a/console_drv.log")

logf = open(LOG, "ab")


def tob(b):
    return b.decode("utf-8", "replace")


class Console:
    def __init__(self):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(SOCK)
        self.s.settimeout(0.25)

    def send(self, b):
        logf.write(b"OUT>> " + b + b"\n"); logf.flush()
        self.s.sendall(b)

    def _recv(self, d):
        logf.write(b"IN<< " + d.replace(b"\x1b", b"<ESC>") + b"\n"); logf.flush()

    def pump(self, seconds):
        out = b""
        end = time.time() + seconds
        while time.time() < end:
            try:
                d = self.s.recv(65536)
            except socket.timeout:
                continue
            if not d:
                break
            out += d
            self._recv(d)
        return out

    def answer_cpr(self, data):
        if b"\x1b[6n" in data:
            self.send(b"\x1b[1;1R")

    def wait_for(self, needles, timeout=8.0, answer=True):
        out = b""
        end = time.time() + timeout
        while time.time() < end:
            try:
                d = self.s.recv(65536)
            except socket.timeout:
                continue
            if not d:
                break
            out += d
            self._recv(d)
            if answer:
                self.answer_cpr(d)
            if any(n in out for n in needles):
                return out
        return out

    def login(self, user="admin", timeout=25.0):
        out = b""
        self.send(b"\r")
        out += self.pump(1.2)
        if re.search(rb"\[[^\]]*@[^\]]*\]\s*>", out):
            return out
        out += self.wait_for([b"Login:"], 3.0)
        if b"Login:" not in out:
            raise RuntimeError("no login prompt: %r" % out[-300:])
        for ch in user.encode() + b"\r":
            self.send(bytes([ch])); time.sleep(0.05)
        out += self.wait_for([b"Password:"], 8.0)
        if b"Password:" not in out:
            raise RuntimeError("no password prompt: %r" % out[-300:])
        for ch in PASSWORD.encode() + b"\r":
            self.send(bytes([ch])); time.sleep(0.08)
        out += self.wait_for([b"Login failed", b"\x1b[6n", b">"], 10.0)
        for _ in range(12):
            more = self.pump(0.4)
            out += more
            if re.search(rb"\[[^\]]*@[^\]]*\]\s*>", out):
                break
        if b"Login failed" in out:
            raise RuntimeError("login failed")
        m = re.search(rb"\[[^\]]*@[^\]]*\]\s*>", out)
        if not m:
            self.send(b"\r")
            out += self.wait_for([b">"], 5.0)
            m = re.search(rb"\[[^\]]*@[^\]]*\]\s*>", out)
        if not m:
            raise RuntimeError("no CLI prompt: %r" % out[-500:])
        return out

    def cmd(self, command, timeout=30.0):
        tok = "GGM%06d" % (int(time.time() * 1000) % 1000000)
        self.send(command.encode() + b"\r")
        blob = self.wait_for([], 0.7, answer=True)
        self.send((':put "%s"\r' % tok).encode())
        end = time.time() + timeout
        while time.time() < end:
            try:
                d = self.s.recv(65536)
            except socket.timeout:
                continue
            if not d:
                break
            blob += d
            self._recv(d)
            self.answer_cpr(d)
            # pagination: answer "-- more --" with space
            if b"more" in d.lower() and b"--" in d:
                self.send(b" ")
            if tob(blob).count(tok) >= 1:
                # allow a short drain for trailing bytes
                blob += self.pump(0.15)
                break
        return blob, tok


def clean(blob, tok=None):
    t = tob(blob).replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", t)
    t = re.sub(r"\x1b[>=Z]", "", t)
    out = []
    for ln in t.split("\n"):
        if ln.startswith(("static(", "dynamic(")):
            continue
        if any(x in ln for x in ("READY_CONFIRM", "flushing queue", "entering RUNNING",
                                 "request to reply with error", "read failed (EOF)",
                                 "could not find destination", "queuing error message")):
            continue
        if tok and tok in ln and ln.strip() == tok:
            continue
        out.append(ln)
    return "\n".join(out).strip()


def run(cmds, echo=True):
    c = Console()
    c.login()
    transcripts = []
    for cmd in cmds:
        blob, tok = c.cmd(cmd)
        text = clean(blob, tok)
        transcripts.append((cmd, text))
        if echo:
            print("$ " + cmd)
            print(text)
            print()
    return transcripts


if __name__ == "__main__":
    cmds = sys.argv[1:] or ["/system identity print"]
    run(cmds)
