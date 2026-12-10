#!/bin/bash
# W16-B QEMU CLI matrix transcript (own instance, SSH 36984, ControlMaster).
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/winbox_impl_20261210_work
OUT=$W/evidence/cli/qemu_cli_matrix.txt
CM=/tmp/w16b/cm-sock
SSH="ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=10 -o ControlMaster=auto -o ControlPath=$CM -o ControlPersist=900 -p 36984 admin@127.0.0.1"
: > "$OUT"
echo "# W16-B QEMU CLI matrix ($(date -u '+%Y-%m-%dT%H:%M:%SZ'))" >>"$OUT"
echo "# instance: qemu pid $(cat /tmp/w16b/v16a-qemu.pid), SSH 127.0.0.1:36984, provider fix13, trace-4hd, four-menu package, JG v16" >>"$OUT"
run() {
  echo "" >>"$OUT"
  echo "\$ ssh admin@guest:'$1'" >>"$OUT"
  timeout 25 sshpass -p "$QEMU_ROS_PASSWORD" $SSH "$1" >>"$OUT" 2>&1
  echo "[rc=$?]" >>"$OUT"
  sleep 1
}
run '/interface ethernet pon print'
run '/interface ethernet pon print detail'
run '/interface ethernet pon print value-list'
run '/interface ethernet pon print terse'
run '/interface ethernet pon mode print'
run '/interface ethernet pon mode print detail'
run '/interface ethernet pon mode print value-list'
run '/interface ethernet pon mode print terse'
run '/interface ethernet pon mode set 0 mode=xgspon'
run '/interface ethernet pon mode print detail'
run '/interface ethernet pon omci print'
run '/interface ethernet pon omci print detail'
run '/interface ethernet pon omci set 0 operator-id=AB disable-enhanced-security=1 alloc-id-timeout=60'
run '/interface ethernet pon omci print detail'
run '/interface ethernet pon oam print'
run '/interface ethernet pon oam print detail'
run '/interface ethernet pon oam set 0 oam-operator=ieee oam-model=MODL oam-firmware-version=FW1 oam-chipset-id=0011223344556677 oam-ge-ports=8'
run '/interface ethernet pon oam print detail'
run '/interface ethernet pon status print'
run '/interface ethernet pon status print detail'
run '/interface ethernet pon status print value-list'
run '/interface ethernet pon status print terse'
run '/interface ethernet pon status set 0 line-state=x'
run '/interface ethernet pon config print'
run '/interface ethernet pon config set 0 mode=xgpon'
run '/interface ethernet pon mode set 0 mode=gpon'
run '/interface ethernet pon mode print detail'
run '/interface ethernet pon omci set 0 alloc-id-timeout=999999'
run '/interface ethernet pon omci set 0 operator-id=ABCDE'
run '/interface ethernet pon set 0 vendor-id=TOOLONG'
echo "" >>"$OUT"
echo "# end" >>"$OUT"
ssh -O exit -o ControlPath=$CM x 2>/dev/null || true
cat "$OUT"
