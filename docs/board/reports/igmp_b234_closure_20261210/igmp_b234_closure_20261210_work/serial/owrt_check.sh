#!/bin/sh
# OpenWrt console prompt check (documented LXD xgser unix-char procedure)
set -u
stty -F /dev/ttyUSB2 115200 cs8 -parenb -cstopb raw -echo clocal -crtscts -hupcl
exec 3<>/dev/ttyUSB2
printf '\r' >&3
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_pre.txt 2>/dev/null
if grep -q 'root@OpenWrt' /tmp/owrt_pre.txt; then
  printf 'echo OWRT_SHELL_OK\r' >&3
  sleep 0.6
  timeout 2 cat <&3 > /tmp/owrt_check2.txt 2>/dev/null
  echo OWRT_CHECK_OK
  echo ---PRE---
  cat /tmp/owrt_pre.txt
  echo ---CHECK2---
  cat /tmp/owrt_check2.txt
  exit 0
else
  echo OWRT_CHECK_FAIL
  echo ---PRE---
  cat /tmp/owrt_pre.txt
  exit 9
fi
