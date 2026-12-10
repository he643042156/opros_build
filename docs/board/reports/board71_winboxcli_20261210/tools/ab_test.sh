#!/bin/bash
# W16-B trace.so A/B runner: boot one variant on 37xxx, capture CLI dispatch.
# Usage: QEMU_ROS_PASSWORD=<qemu-lab-pass> ./ab_test.sh <0hd|1hd|oldid>
set -u
V=$1
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
W=$S/winbox_impl_20261210_work
case "$V" in
  0hd)   TR=$W/trace/trace-0hd.so ;;
  1hd)   TR=$W/trace/trace-1hd.so ;;
  oldid) TR=$W/trace/trace-4hd-oldid.so ;;
  *) echo "unknown variant $V"; exit 2 ;;
esac
INITRD=$W/qemu/initrd-ab-$V.cpio
OUT=$W/evidence/trace/ab_$V.txt
: > "$OUT"
echo "variant=$V trace=$(sha256sum "$TR" | awk '{print $1}')" >>"$OUT"
$W/qemu/prep_qemu_w16b.sh "$TR" "$W/jg" "$W/pkg/1342177280-fourmenus.mem" "$INITRD" >/dev/null 2>&1
echo "initrd=$(sha256sum "$INITRD" | awk '{print $1}')" >>"$OUT"
$W/qemu/run_qemu_ab.sh "$INITRD" "ab$V" >>"$OUT" 2>&1
for i in $(seq 1 150); do
  if timeout 1 bash -c 'echo > /dev/tcp/127.0.0.1/37984' 2>/dev/null; then break; fi
  sleep 2
done
run() {
  echo "### $1" >>"$OUT"
  shift
  timeout 30 sshpass -p "$QEMU_ROS_PASSWORD" ssh -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 -p 37984 \
    admin@127.0.0.1 "$*" >>"$OUT" 2>&1
  echo "RC=$?" >>"$OUT"
  echo >>"$OUT"
}
for i in $(seq 1 40); do
  if timeout 20 sshpass -p "$QEMU_ROS_PASSWORD" ssh -o StrictHostKeyChecking=no \
     -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 -p 37984 \
     admin@127.0.0.1 '/interface ethernet pon print' >>"$OUT" 2>&1; then break; fi
  sleep 3
done
run 'mode print (dispatch)' '/interface ethernet pon mode print'
run 'mode set' '/interface ethernet pon mode set 0 mode=xgspon'
run 'mode print detail' '/interface ethernet pon mode print detail'
run 'omci set' '/interface ethernet pon omci set 0 operator-id=AB disable-enhanced-security=1 alloc-id-timeout=60'
run 'omci print detail' '/interface ethernet pon omci print detail'
run 'oam set' '/interface ethernet pon oam set 0 oam-operator=ieee oam-model=MODL oam-firmware-version=FW1 oam-chipset-id=0011223344556677 oam-ge-ports=8'
run 'oam print detail' '/interface ethernet pon oam print detail'
run 'status print detail' '/interface ethernet pon status print detail'
run 'status set negative' '/interface ethernet pon status set 0 line-state=x'
run 'config removed negative' '/interface ethernet pon config print'
python3 "$W/trace/trace_probe.py" 37992 >>"$OUT" 2>&1
kill "$(cat /tmp/w16b/ab$V-qemu.pid)" 2>/dev/null
sleep 2
echo "done $V" >>"$OUT"
