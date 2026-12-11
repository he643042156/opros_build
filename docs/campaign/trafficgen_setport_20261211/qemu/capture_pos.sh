#!/bin/bash
# Capture positive-path evidence from the running QEMU instance (tag pos).
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211
EV=$W/evidence/qemu
mkdir -p "$EV"
source "$W/qemu/env.sh"

DBG 60 'dmesg' > "$EV/dmesg_pos.txt" 2>&1
DBG 60 'cat /proc/modules' > "$EV/modules_pos.txt" 2>&1
DBG 60 'echo ROSDEV; ls -l /ros/dev; echo DEVDIR; ls -l /dev | head -60; echo MOUNT; mount | grep -E "ros/dev| dev " ' > "$EV/devnodes_pos.txt" 2>&1
DBG 60 'echo 0 > /sys/kernel/tracing/tracing_on; cat /sys/kernel/tracing/trace' > "$EV/trace_pos_kprobe.txt" 2>&1

G 30 '/tool traffic-generator packet-template print' > "$EV/cli_pos_packet_template.txt" 2>&1
G 30 '/tool traffic-generator stream print detail' > "$EV/cli_pos_stream.txt" 2>&1
G 30 '/system device-mode print' > "$EV/cli_pos_device_mode.txt" 2>&1
G 30 '/interface ethernet print detail' > "$EV/cli_pos_iface.txt" 2>&1
G 30 '/tool traffic-generator stats/port print' > "$EV/cli_pos_stats_port.txt" 2>&1

{
  echo "== grow/bounce markers =="
  grep -E 'traffic_gen_set_stream|skb_bin: max frame|skb_bin_update_max_len|sktest0: (STOP|OPEN|PCPU)' "$EV/dmesg_pos.txt" | tail -40
  echo "== 65920 count =="
  grep -c '65920' "$EV/dmesg_pos.txt" || true
  echo "== crash signature count (excluding cmdline) =="
  grep -E 'Call trace|BUG:|Oops|panic' "$EV/dmesg_pos.txt" | grep -v 'Kernel command line' | wc -l
} > "$EV/pos_summary.txt" 2>&1

cp "$W/qemu/console_pos.log" "$EV/console_pos.log"
sha256sum "$EV"/* > "$EV/SHA256SUMS.pos" 2>/dev/null
echo capture_pos_done
