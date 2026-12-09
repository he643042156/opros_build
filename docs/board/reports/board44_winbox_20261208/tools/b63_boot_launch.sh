#!/bin/sh
# Boot #63 launcher: background boot driver inside LXD xgser.
# Usage: b63_boot_launch.sh TAG ITB BOOTARGS_FILE POST_SECONDS
set -u
BE=/home/free/real/wp11
mkdir -p "$BE/b63"
TAG=${1:-b63}
ITB=${2:-xg-md/xg-md-boot63-w10d.itb}
BA=${3:-$BE/b63_bootargs_pon.txt}
POST=${4:-900}
setsid nohup lxc exec xgser -- env \
  WP12I_LOG=$BE/$TAG.log \
  WP12I_MARK=$BE/$TAG.log.marker \
  WP12I_ITB=$ITB \
  WP12I_BOOTARGS=$BA \
  WP12I_LOADADDR=0x87000000 \
  WP12I_POWER_OFF=32 WP12I_POST=$POST WP12I_DRAIN_CR=0 \
  perl /home/free/real/wp11/wp12y_boot49.pl \
  >> $BE/b63/${TAG}_driver.log 2>&1 < /dev/null &
pid=$!
echo $pid > $BE/b63/${TAG}_driver.pid
echo "LAUNCHED pid=$pid tag=$TAG itb=$ITB bootargs=$BA post=$POST"
