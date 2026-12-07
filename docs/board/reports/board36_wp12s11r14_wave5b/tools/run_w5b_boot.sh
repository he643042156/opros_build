#!/bin/sh
# Boot #55 Wave 5-B: promotion regression on kernel #149 promo FIT
# (xg-md-fwdfast-p0-boot54-k149-promo.itb = 122e793c...).
# RAM-only: transient U-Boot env only; no saveenv / no flash/NAND writes.
# Load base 0x87000000 (0x86000000 forbidden). Serial capture kept 4 h.
set -u
exec env WP12I_LOG=/home/free/real/wp11/w5b-b55-boot55.log \
  WP12I_MARK=/home/free/real/wp11/w5b-b55-boot55.log.marker \
  WP12I_ITB=xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb \
  WP12I_BOOTARGS=/home/free/real/wp11/wp12a_bootargs_w5b_b55.txt \
  WP12I_LOADADDR=0x87000000 \
  WP12I_POWER_OFF=32 WP12I_POST=14400 WP12I_DRAIN_CR=0 \
  perl /home/free/real/wp11/wp12y_boot49.pl
