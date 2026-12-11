#!/bin/bash
# Capture negative-path evidence from the running QEMU instance (tag neg).
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211
EV=$W/evidence/qemu
source "$W/qemu/env_neg.sh"

DBG 60 'dmesg' > "$EV/dmesg_neg.txt" 2>&1
DBG 60 'cat /proc/modules; echo NET; ls /sys/class/net' > "$EV/modules_neg.txt" 2>&1
DBG 60 'echo ROSDEV; ls -l /ros/dev/traffic_gen /dev/traffic_gen; echo MOUNT; mount | grep "ros/dev"' > "$EV/devnodes_neg.txt" 2>&1
DBG 60 'cat /sys/kernel/tracing/trace | grep -E "tg:|skbreq:"' > "$EV/trace_neg_kprobe.txt" 2>&1
DBG 60 'echo MEM32; dd if=/proc/763/mem bs=1 skip=$((0x11a22b8)) count=32 2>/dev/null | /option/bin/busybox hexdump -C; echo END' > "$EV/memdump_neg_setport.txt" 2>&1

G 30 '/tool traffic-generator packet-template print' > "$EV/cli_neg_packet_template.txt" 2>&1
G 30 '/tool traffic-generator stream print detail' > "$EV/cli_neg_stream.txt" 2>&1
G 30 '/system device-mode print' > "$EV/cli_neg_device_mode.txt" 2>&1
G 30 '/interface ethernet print detail' > "$EV/cli_neg_iface.txt" 2>&1

{
  echo "== grow/bounce markers (must be empty for the old module) =="
  grep -E 'traffic_gen_set_stream|skb_bin: max frame|skb_bin_update_max_len|sktest0: (STOP|OPEN|PCPU)' "$EV/dmesg_neg.txt" || true
  echo "== skb_bin_request events in start trace =="
  grep -c 'skbreq:' "$EV/trace_neg_kprobe.txt" || true
  echo "== tg ioctls in start trace =="
  grep -c 'tg:' "$EV/trace_neg_kprobe.txt" || true
} > "$EV/neg_summary.txt" 2>&1

cp "$W/qemu/console_neg.log" "$EV/console_neg.log"
sha256sum "$EV"/* > "$EV/SHA256SUMS.neg" 2>/dev/null
echo capture_neg_done
