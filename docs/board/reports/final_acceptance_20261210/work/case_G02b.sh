#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" G02b_appmark_ctactive.txt
R ':put "=== STEP1 add ct-enable rule ==="; /ip firewall filter add chain=forward action=accept connection-bytes=0-1000000 comment=tst-ct-enable; :put "=== STEP2 add application-mark rule ==="; /ip firewall filter add chain=forward action=accept application-mark=7 comment=tst-apprule; :put "=== STEP3 filter print ==="; /ip firewall filter print detail where comment~"tst-"; :put "=== STEP4 service-port print ==="; /ip firewall service-port print; :put "=== STEP5 connection tracking ==="; /ip firewall connection tracking print; :put "=== STEP6 remove ==="; /ip firewall filter remove [find comment~"tst-"]; :put "=== STEP7 after ==="; /ip firewall filter print where comment~"tst-"; :put "=== STEP8 resource ==="; /system resource print'
D 'echo -n CT_COUNT=; cat /proc/sys/net/netfilter/nf_conntrack_count'
