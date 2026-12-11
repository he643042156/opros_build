#!/usr/bin/env python3
"""RosSession with an explicit SSH port (QEMU hostfwd). Credentials from env only."""
import os, pty, fcntl, termios, struct, sys
sys.path.insert(0, "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/tools")
import ros_pty
from ros_pty import RosSession, RosError, PROMPT_RE, clean

class QRos(RosSession):
    def __init__(self, port=22, **kw):
        self.port = int(port)
        super().__init__(**kw)
    def connect(self, timeout=45.0):
        env = dict(os.environ)
        if not env.get("SSHPASS"):
            env["SSHPASS"] = env.get("ROS_PASSWORD", "")
        if not env.get("SSHPASS"):
            raise RosError("no SSHPASS/ROS_PASSWORD in environment")
        args = ["sshpass", "-e", "ssh", "-tt", "-p", str(self.port),
                "-o", "StrictHostKeyChecking=no",
                "-o", "UserKnownHostsFile=/dev/null",
                "-o", "ConnectTimeout=8",
                "-o", "ServerAliveInterval=15",
                "-o", "LogLevel=ERROR",
                "-o", "PubkeyAuthentication=no",
                "-o", "PreferredAuthentications=password,keyboard-interactive",
                "%s@%s" % (self.user, self.host)]
        pid, fd = pty.fork()
        if pid == 0:
            try:
                os.execvpe(args[0], args, env)
            except Exception:
                os._exit(127)
        self.pid, self.fd = pid, fd
        try:
            fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", self.height, self.width, 0, 0))
        except Exception:
            pass
        start = len(self.buf)
        if not self._wait_for(PROMPT_RE, timeout=timeout, start=start):
            tail = clean(self.buf[-500:]).decode("utf-8", "replace")
            self.close()
            raise RosError("no CLI prompt after login: %r" % tail)
        return self
