#!/usr/bin/env python3
"""Boot #70 IGMP 0x73 gate evidence collector (read-only guest observation).

Runs on ax3lab after Boot #70 is up and while an external flock holds the board
single-flight lock. Collects B1 (load/static) evidence, baseline bridge/IGMP
state for B2-B5 feasibility, and tracefs kprobe counters for br_igmp_notify /
br_igmp_add. Mounts tracefs only transiently and unmounts it afterwards; no
buffer resize (Boot #23 OOM lesson).
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board70_igmp_20261210'
H = B + '/10_health'
G = B + '/20_gates'
D = '/home/free/xg-040g-md/bin/xg_dbgsh.py'
BOARD = '192.168.50.136'
os.makedirs(H, exist_ok=True)
os.makedirs(G, exist_ok=True)


def q(cmd, timeout=30):
    r = subprocess.run(['python3', D, '--timeout', str(timeout), cmd],
                       capture_output=True, text=True)
    return (r.stdout or '').strip('\n'), r.returncode


def save(path, text):
    with open(path, 'w', encoding='utf-8', errors='replace') as f:
        f.write(text if text.endswith('\n') else text + '\n')
    return path


def count_lines_matching(text, pat):
    return len([l for l in text.split('\n') if re.search(pat, l)])


res = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'artifacts': {}, 'checks': {}}


def C(name, ok, detail, evidence):
    res['checks'][name] = {'ok': ok, 'detail': str(detail)[:2000],
                           'evidence': evidence}
    print('%-52s %s | %s' % (name,
                             'PASS' if ok else ('PENDING' if ok is None else 'FAIL'),
                             str(detail)[:180]), flush=True)


def run_save(name, cmd, timeout=30, subdir=H):
    out, rc = q(cmd, timeout)
    p = save(os.path.join(subdir, name), out)
    res['artifacts'][name] = p
    return out, rc


# ---------------- health / B1 static evidence ----------------
ver, _ = run_save('proc_version.txt', 'busybox cat /proc/version')
cmdline, _ = run_save('proc_cmdline.txt', 'busybox cat /proc/cmdline')
mods, _ = run_save('proc_modules.txt', 'busybox cat /proc/modules')
save(H + '/proc_modules_load_order.txt', '\n'.join(
    l.split()[0] for l in mods.split('\n') if l.strip()))
modcnt = len([l for l in mods.split('\n') if l.strip()])
b2line = '\n'.join(l for l in mods.split('\n') if l.startswith('bridge2 '))
save(H + '/bridge2_module_line.txt', b2line)
save(H + '/module_count.txt', str(modcnt))
C('b1_module_count_26', modcnt == 26, 'modules=%d' % modcnt, H + '/module_count.txt')
C('b1_bridge2_loaded', ('bridge2 ' in mods and 'Live' in b2line), b2line.strip(),
  H + '/bridge2_module_line.txt')

ks, _ = run_save(
    'kallsyms_igmp.txt',
    'busybox grep -iE "br_igmp|br_multicast_rcv|br_multicast_ipv4_rcv" '
    '/proc/kallsyms | busybox head -40')
name_ok = ('br_igmp_notify' in ks and 'br_igmp_rtnl_init' in ks)
C('b1_kallsyms_br_igmp_notify_init', name_ok, ks.replace('\n', ' | ')[:400],
  H + '/kallsyms_igmp.txt')
C('b1_kallsyms_br_igmp_add_static', 'br_igmp_add' in ks,
  'br_igmp_add ' + ('present' if 'br_igmp_add' in ks
                    else 'ABSENT (static not in kallsyms)'),
  H + '/kallsyms_igmp.txt')

dmesg, _ = run_save('dmesg_full.txt', 'busybox dmesg', 45)
crash = count_lines_matching(dmesg, r'Oops|BUG:|Kernel panic|WARNING:|Call trace')
save(H + '/dmesg_crash_count.txt', str(crash))
save(H + '/dmesg_unknown_symbol_count.txt',
     str(count_lines_matching(dmesg, r'Unknown symbol')))
b2d = '\n'.join(l for l in dmesg.split('\n')
                if re.search(r'bridge2|br_igmp|br_multicast|rtmsgindex', l, re.I))
save(H + '/dmesg_bridge_igmp.txt', b2d)
C('b1_dmesg_crash_0', crash == 0, 'crash lines=%d' % crash,
  H + '/dmesg_crash_count.txt')
C('b1_dmesg_unknown_symbol_0',
  count_lines_matching(dmesg, r'Unknown symbol') == 0,
  'unknown-symbol lines=%d' % count_lines_matching(dmesg, r'Unknown symbol'),
  H + '/dmesg_unknown_symbol_count.txt')

modfile, _ = run_save(
    'bridge2_module_file_hash.txt',
    'busybox sha256sum /ros/lib/modules/6.18.60/net/bridge/bridge2.ko')
C('b1_module_file_sha_de5f646f',
  'de5f646f7401f1573f0365b90380886883c17f5d1e9c74b765171a1c4b9e53a3' in modfile,
  modfile.strip(), H + '/bridge2_module_file_hash.txt')

off, _ = run_save(
    'official_elf_hashes.txt',
    'busybox sha256sum /ros/nova/bin/net /ros/nova/bin/loader '
    '/ros/nova/bin/mproxy /ros/lib/libumsg.so /ros/nova/bin/bridge2 '
    '/ros/nova/lib/console/1073741824.mem 2>&1', 35)
offok = {
    'net': 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95' in off,
    'loader': '50089c18cb8b32bf9ba8dcf43bf0cdfa319197e2a886321ad2a2a56944b81660' in off,
    'mproxy': 'e4cf19cdba48ac663a0de4e26bca4c06314e23d83e2790c14231cf9df8771751' in off,
    'libumsg': 'e8182610977e056e1328df4811cf35da2a3ad6e4b841c82069103cd919de5394' in off,
    'bridge2_userspace':
        '38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0' in off,
    'console_mem':
        '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2' in off,
}
C('b1_official_binaries_unchanged', all(offok.values()), offok,
  H + '/official_elf_hashes.txt')

smi, _ = run_save(
    'sys_module_bridge2.txt',
    'for f in initstate refcnt coresize taint; do echo -n "$f="; '
    'busybox cat /sys/module/bridge2/$f 2>&1; done; '
    'busybox ls /sys/module/bridge2/sections 2>&1 | busybox wc -l')
C('b1_sys_module_bridge2_live', 'initstate=live' in smi,
  smi.replace('\n', ' | ')[:300], H + '/sys_module_bridge2.txt')

# ---------------- baseline bridge / IGMP state (B2-B5 feasibility) ----------
net, _ = run_save('sys_class_net.txt', 'busybox ls /sys/class/net', subdir=G)
bridges, _ = run_save(
    'bridge_netdevs.txt',
    'for i in /sys/class/net/*; do [ -d "$i/bridge" ] && busybox basename "$i"; done; echo END',
    subdir=G)
nb = [x for x in bridges.split('\n') if x and x != 'END']
C('b2_ros_bridge_present', None if not nb else True,
  'bridge netdevs=%s; no ROS bridge -> official CLI bridge creation '
  'unavailable (PENDING-CREDENTIALS)' % (nb or 'none'),
  G + '/bridge_netdevs.txt')

ps, _ = run_save(
    'ps_official.txt',
    'busybox ps | busybox grep -E "nova/bin/(bridge2|net|loader|console)|pon-provider" '
    '| busybox grep -v grep', subdir=G)
C('b2_official_bridge2_daemon_running', ('/nova/bin/bridge2' in ps),
  'official bridge2 daemon ' + ('RUNNING' if '/nova/bin/bridge2' in ps
                                else 'not running (no bridge object)'),
  G + '/ps_official.txt')

ig, _ = run_save('proc_net_igmp.txt',
                 'busybox cat /proc/net/igmp | busybox head -40', subdir=G)
dev, _ = run_save('proc_net_dev.txt', 'busybox cat /proc/net/dev', subdir=G)

# ---------------- tracefs kprobes (transient) ----------------
mount_out, _ = run_save(
    'tracefs_mount.txt',
    'mount -t tracefs nodev /sys/kernel/tracing 2>&1; '
    'busybox ls -l /sys/kernel/tracing/kprobe_events 2>&1', subdir=G)
kp_setup, _ = run_save(
    'kprobe_setup.txt',
    'echo 0 > /sys/kernel/tracing/tracing_on; '
    'echo > /sys/kernel/tracing/kprobe_events; '
    'echo "p:b70n br_igmp_notify" >> /sys/kernel/tracing/kprobe_events 2>&1 || '
    'echo "p:b70n bridge2:br_igmp_notify" >> /sys/kernel/tracing/kprobe_events 2>&1; '
    'echo "p:b70a br_igmp_add" >> /sys/kernel/tracing/kprobe_events 2>&1 || '
    'echo "p:b70a bridge2:br_igmp_add" >> /sys/kernel/tracing/kprobe_events 2>&1; '
    'busybox cat /sys/kernel/tracing/kprobe_events', subdir=G)
time.sleep(20)
trace, _ = run_save(
    'kprobe_trace_20s.txt',
    'echo 0 > /sys/kernel/tracing/tracing_on; '
    'busybox cat /sys/kernel/tracing/trace | busybox tail -80; '
    'echo "NOTIFY_COUNT=$(busybox grep -c b70n /sys/kernel/tracing/trace 2>/dev/null)"; '
    'echo "ADD_COUNT=$(busybox grep -c b70a /sys/kernel/tracing/trace 2>/dev/null)"; '
    'echo > /sys/kernel/tracing/kprobe_events; '
    'busybox umount /sys/kernel/tracing 2>&1; echo KPROBE_CLEAN_DONE', subdir=G)
mn = re.search(r'NOTIFY_COUNT=(\d+)', trace)
ma = re.search(r'ADD_COUNT=(\d+)', trace)
res['kprobe'] = {'notify': int(mn.group(1)) if mn else None,
                 'add': int(ma.group(1)) if ma else None}
C('b5_baseline_notify_count_0', (res['kprobe']['notify'] == 0),
  'br_igmp_notify hits in 20s baseline=%s (no bridge/no IGMP mirror expected)'
  % res['kprobe']['notify'], G + '/kprobe_trace_20s.txt')

# ---------------- CPU / softirq baseline ----------------
st1, _ = q('busybox cat /proc/stat | busybox head -12')
time.sleep(10)
st2, _ = run_save('proc_stat_10s.txt',
                  'busybox cat /proc/stat | busybox head -12; busybox cat /proc/loadavg',
                  subdir=G)
save(G + '/proc_stat_t0.txt', st1)
C('b5_cpu_baseline_captured', bool(st1 and st2),
  'two /proc/stat samples 10s apart', G + '/proc_stat_10s.txt')

with open(G + '/gate_collect.json', 'w') as f:
    json.dump(res, f, indent=1)
print('COLLECT_DONE', json.dumps(
    {'checks': {k: v['ok'] for k, v in res['checks'].items()}},
    ensure_ascii=False))
