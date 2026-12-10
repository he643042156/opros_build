#!/bin/bash
. "$(dirname "$0")/lib.sh" G01_tunnels_final.txt
D 'cat /proc/net/dev | grep -E "^ *(eoip|greip4|ip4ip4)" || echo NONE'
R ':put "=== STEP1 add eoip/gre/ipip ==="; /interface eoip add name=tst-eoip remote-address=192.0.2.1 tunnel-id=1; /interface gre add name=tst-gre remote-address=192.0.2.2; /interface ipip add name=tst-ipip remote-address=192.0.2.3; :put "=== STEP2 print detail ==="; /interface print detail where name~"tst-"; :put "=== STEP3 set gre mtu=1400 ==="; /interface gre set [find name=tst-gre] mtu=1400; :delay 3s; /interface print detail where name=tst-gre; :put "=== STEP4 remove all ==="; /interface eoip remove [find name=tst-eoip]; /interface gre remove [find name=tst-gre]; /interface ipip remove [find name=tst-ipip]; :put "=== STEP5 print after remove ==="; /interface print where name~"tst-"; :put "=== STEP6 resource ==="; /system resource print'
D 'for d in /sys/class/net/greip4-* /sys/class/net/eoip* /sys/class/net/ip4ip4-*; do [ -e "$d" ] && echo "$d present"; done; echo AFTER_DONE'
D 'cat /proc/net/dev | grep -E "^ *(eoip|greip4|ip4ip4)" || echo NONE'
