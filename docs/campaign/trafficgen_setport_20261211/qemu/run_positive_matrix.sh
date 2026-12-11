#!/bin/bash
# Definitive positive matrix: traffic_gen SET_PORT grow + bounce via official CLI.
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211
Q=$W/qemu
EV=$W/evidence/qemu
TAG=pos2
LOG=$Q/console_$TAG.log
TR=$EV/cli_pos2_transcript.txt

G(){ timeout "${1:-40}" sshpass -e ssh -p 22691 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=8 -o LogLevel=ERROR admin@127.0.0.1 "$2"; }
DBG(){ DBG_HOST=127.0.0.1 DBG_PORT=22692 DBG_TIMEOUT=${1:-60} python3 /home/free/xg-ros/qemu-xg/ros_dbgsh.py "$2"; }
export SSHPASS=1

KERNEL=$Q/Image.gz-153 INITRD=$Q/initrd-setport.cpio SSH_PORT=22691 DBG_PORT=22692 WIN_PORT=22693 HTTP_PORT=22694 EXTRA=ros.flashdisk=1 \
  $Q/run_setport_qemu.sh $TAG start "$Q/initrd-setport.cpio" > "$EV/run_pos2_start.txt" 2>&1

echo "waiting for debug shell..." > "$TR"
for i in $(seq 1 120); do
  if DBG 5 'echo UP' 2>/dev/null | grep -q 'UP'; then echo "dbgsh up after ${i}0s" >> "$TR"; break; fi
  sleep 10
done
for i in $(seq 1 60); do
  if G 10 '/system identity print' 2>/dev/null | grep -q 'ax3-lab'; then echo "ssh up after ${i}0s" >> "$TR"; break; fi
  sleep 10
done

DBG 60 'mkdir -p /sys/kernel/tracing; mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; insmod /ros/skbbin_bounce_test.ko; echo INS_RC=$?; dmesg | wc -l > /tmp/n0; cd /sys/kernel/tracing; echo 0 > tracing_on; echo > trace; echo > kprobe_events; echo "p:tg tg_ioctl cmd=%x1 arg=%x2" >> kprobe_events; echo "p:skbreq skb_bin_request len=%x1" >> kprobe_events; echo 1 > events/kprobes/enable; echo 1 > tracing_on' >> "$TR" 2>&1

run_case() {
  local tag=$1 mtu=$2 size=$3
  {
    echo "==== CASE $tag mtu=$mtu packet-size=$size"
    echo "-- interface set mtu=$mtu"
    G 30 "/interface ethernet set ether1 mtu=$mtu"; echo "rc=$?"
    echo "-- stream set evs1 packet-size=$size"
    G 30 "/tool traffic-generator stream set evs1 packet-size=$size"; echo "rc=$?"
    echo "-- start"
    DBG 20 'dmesg | wc -l > /tmp/nc'
    G 40 '/tool traffic-generator start'; echo "rc=$?"
    sleep 2
    echo "-- stop"
    G 30 '/tool traffic-generator stop'; echo "rc=$?"
    sleep 1
    DBG 60 'N=$(cat /tmp/nc); echo "== dmesg delta =="; dmesg | tail -n +$((N+1)) | grep -E "traffic_gen_set_stream|skb_bin: max frame|skb_bin_update_max_len|sktest0: (STOP|OPEN|PCPU)|too big"; echo "== skbreq count =="; grep -c "skbreq:" /sys/kernel/tracing/trace; echo "== tg ioctl count =="; grep -c "tg:" /sys/kernel/tracing/trace; echo "== trace (last 12) =="; grep -E "tg:|skbreq:" /sys/kernel/tracing/trace | tail -12'
  } >> "$TR" 2>&1
}

# CASE A: frame 9408 @ mtu 9000 -> grow to class 9408, bounce, then -EINVAL
run_case A 9000 9408
# CASE B: frame 9000 @ mtu 9000 -> accepted (no new grow, within mtu+0xe)
run_case B 9000 9000
# CASE C: frame 9200 @ mtu 9200 -> second grow to class 9600 + bounce
run_case C 9200 9200

DBG 60 'dmesg' > "$EV/dmesg_pos2.txt" 2>&1
DBG 30 'cat /proc/modules; echo NET; ls /sys/class/net' > "$EV/modules_pos2.txt" 2>&1
G 30 '/tool traffic-generator stream print detail' > "$EV/cli_pos2_stream.txt" 2>&1
G 30 '/interface ethernet print detail' > "$EV/cli_pos2_iface.txt" 2>&1
cp "$LOG" "$EV/console_pos2.log"
sha256sum "$EV/dmesg_pos2.txt" "$EV/cli_pos2_transcript.txt" "$EV/console_pos2.log" > "$EV/SHA256SUMS.pos2"
$Q/run_setport_qemu.sh $TAG stop
echo matrix_done
