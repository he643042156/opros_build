#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo "RESULT LOCK_BUSY"; exit 8; fi
echo "LOCK_HELD $(date -u +%FT%TZ)"
H1=$(lxc config show xgser | sha256sum | awk '{print $1}')
echo "HASH_BEFORE=$H1"
if lxc config device list xgser | grep -q owrt-serial; then echo OWRT_SERIAL_PRESENT; flock -u 9; exit 3; fi
lxc config device add xgser owrt-serial unix-char source=/dev/ttyUSB2 path=/dev/ttyUSB2
lxc file push "$W/serial/owrt_probe_mods.sh" xgser/tmp/owrt_probe_mods.sh
lxc exec xgser -- sh /tmp/owrt_probe_mods.sh; RC=$?
echo "OWRT_PROBE_RC=$RC"
lxc config device remove xgser owrt-serial
H2=$(lxc config show xgser | sha256sum | awk '{print $1}')
echo "HASH_AFTER=$H2"
echo "### ROS VXLAN vteps add probe"
timeout 30 "$RS" '/interface vxlan vteps add' 2>&1 | head -10
echo "### ROS VXLAN vteps print"
timeout 30 "$RS" '/interface vxlan vteps print' 2>&1 | head -10
echo "### PING"
ping -c 2 -W 2 -q 192.168.50.136 | tail -2
echo PROBE_DONE
flock -u 9
echo LOCK_RELEASED
