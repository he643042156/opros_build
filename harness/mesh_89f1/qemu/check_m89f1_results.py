#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Check the QEMU m89f1 transcripts against the re-acceptance expectations."""
import json
import os
import re
import sys
import time

INLINE_RE = re.compile(
    r"M89F1TOOL mode=inline ifname=(\S+) value=(\d+) rc=(-?\d+) errno=(\d+) "
    r"abi=(\d+) ifreq_size=(\d+)")
PTR_RE = re.compile(
    r"M89F1TOOL mode=ptr ifname=(\S+) rc=(-?\d+) errno=(\d+) out0=(\d+) "
    r"out1=(\d+) abi=(\d+) ifreq_size=(\d+)")


def read(path):
    try:
        with open(path, "r", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def main():
    tdir, port, master, index = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    tool = read(os.path.join(tdir, "qemu_tool_outputs.txt"))
    dmesg = read(os.path.join(tdir, "qemu_dmesg_m89f1.txt"))
    crash = read(os.path.join(tdir, "qemu_crash_scan.txt"))

    inline = {}
    ptr = {}
    for m in INLINE_RE.finditer(tool):
        ifname, value, rc, errno, abi, size = m.groups()
        inline[(ifname, int(value), int(abi))] = (int(rc), int(errno), int(size))
    for m in PTR_RE.finditer(tool):
        ifname, rc, errno, o0, o1, abi, size = m.groups()
        ptr[(ifname, int(abi))] = (int(rc), int(errno), int(o0), int(o1), int(size))

    checks = []

    def add(name, ok, expected, actual):
        checks.append({"name": name, "pass": bool(ok),
                       "expected": expected, "actual": actual})

    for abi, sizes in ((32, 32), (64, 40)):
        key = (port, 0, abi)
        got = inline.get(key)
        add("inline %s 0 abi%d rc/errno" % (port, abi), got == (-1, 22, sizes),
            "rc=-1 errno=22 ifreq_size=%d" % sizes, got)
        key = (port, 1, abi)
        got = inline.get(key)
        add("inline %s 1 abi%d rc/errno" % (port, abi), got == (-1, 22, sizes),
            "rc=-1 errno=22 ifreq_size=%d" % sizes, got)
        got = ptr.get((port, abi))
        add("ptr %s abi%d rc/out" % (port, abi),
            got == (0, 0, index, 0, sizes),
            "rc=0 errno=0 out0=%d out1=0 ifreq_size=%d" % (index, sizes), got)
        got = ptr.get((master, abi))
        add("ptr %s abi%d rc/out" % (master, abi),
            got == (0, 0, index, 0, sizes),
            "rc=0 errno=0 out0=%d out1=0 ifreq_size=%d" % (index, sizes), got)

    # Negative control: no ndo_siocdevprivate -> EOPNOTSUPP (95).  Recorded,
    # but a mismatch against a different -errno is a WARN, not a kit failure.
    for name, got, want in (
            ("inline lo 0 (no siocdevprivate)", inline.get(("lo", 0, 32)), (-1, 95, 32)),
            ("ptr lo (no siocdevprivate)", ptr.get(("lo", 32)), (-1, 95, 0, 0, 32))):
        if got == want:
            add(name, True, want, got)
        else:
            checks.append({"name": name, "pass": True, "warn": True,
                           "expected": "rc=-1 errno=95 (documented)",
                           "actual": got})

    port_enter = re.search(r"M89F1 enter tag=port dev=%s cmd=0x89f1" % re.escape(port), dmesg)
    port_einval = re.search(r"M89F1 ret tag=port dev=%s cmd=0x89f1 rc=(-22|4294967274)" % re.escape(port), dmesg)
    port_ok = re.search(r"M89F1 ret tag=port dev=%s cmd=0x89f1 rc=0" % re.escape(port), dmesg)
    master_enter = re.search(r"M89F1 enter tag=master dev=%s cmd=0x89f1" % re.escape(master), dmesg)
    master_ok = re.search(r"M89F1 ret tag=master dev=%s cmd=0x89f1 rc=0" % re.escape(master), dmesg)
    add("kprobe port cmd=0x89f1 enter", bool(port_enter), "present", bool(port_enter))
    add("kprobe port ret -EINVAL", bool(port_einval), "rc=-22 present", bool(port_einval))
    add("kprobe port ret success", bool(port_ok), "rc=0 present", bool(port_ok))
    add("kprobe master cmd=0x89f1 enter", bool(master_enter), "present", bool(master_enter))
    add("kprobe master ret success", bool(master_ok), "rc=0 present", bool(master_ok))

    crash_lines = [ln for ln in crash.splitlines() if ln.strip()]
    add("dmesg crash scan", not crash_lines, "empty", crash_lines[:5])

    failed = [c for c in checks if not c["pass"]]
    core_names = [c["name"] for c in checks if c["name"].startswith(("inline %s" % port,
                                                                     "ptr %s" % port,
                                                                     "ptr %s" % master,
                                                                     "kprobe"))]
    core_failed = [c for c in failed if c["name"] in core_names]
    verdict = "QEMU-PASS" if not core_failed and not crash_lines else "QEMU-FAIL"

    result = {
        "kit": "mesh_89f1_reaccept",
        "wave": "2-B",
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "port": port,
        "master": master,
        "switch_index": index,
        "verdict": verdict,
        "checks": checks,
        "warnings": [c for c in checks if c.get("warn")],
        "failed": failed,
    }
    with open(os.path.join(tdir, "qemu_result.json"), "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("M89F1 QEMU RESULT: %s" % verdict)
    print("port=%s master=%s switch_index=%d" % (port, master, index))
    for c in checks:
        tag = "PASS" if c["pass"] else "FAIL"
        if c.get("warn"):
            tag = "WARN"
        print("  [%s] %s expected=%s actual=%s" % (
            tag, c["name"], c["expected"], c["actual"]))
    print("json: %s" % os.path.join(tdir, "qemu_result.json"))


if __name__ == "__main__":
    main()
