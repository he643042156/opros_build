#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" G16_pptp.txt
R ':put "=== G16 STEP1 add pptp-client ==="; /interface pptp-client add name=tst-pptp user=tstuser password=tstpass connect-to=192.0.2.20 disabled=yes; :put "=== STEP2 print detail ==="; /interface pptp-client print detail where name=tst-pptp; :put "=== STEP3 remove ==="; /interface pptp-client remove [find name=tst-pptp]; :put "=== STEP4 after ==="; /interface pptp-client print where name=tst-pptp; :put "=== STEP5 resource ==="; /system resource print'
D 'ls -l /dev/pptp /dev/sstp 2>/dev/null; grep -E "pptp|sstp" /proc/modules'
