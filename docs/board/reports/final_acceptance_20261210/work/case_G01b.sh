#!/bin/bash
. "$(dirname "$0")/lib.sh" G01b_mtu_probe.txt
R "/interface gre add name=tst-gre2 remote-address=192.0.2.2"
R "/interface print detail where name=tst-gre2"
D 'ls /sys/class/net | grep greip; for d in /sys/class/net/greip4-*; do echo "$d mtu=$(cat $d/mtu)"; done'
R "/interface gre set [find name=tst-gre2] mtu=1400"
R "/interface print detail where name=tst-gre2"
D 'for d in /sys/class/net/greip4-*; do echo "$d mtu=$(cat $d/mtu)"; done; dmesg | tail -5'
R "/interface gre set [find name=tst-gre2] mtu=1300"
R "/interface print detail where name=tst-gre2"
D 'for d in /sys/class/net/greip4-*; do echo "$d mtu=$(cat $d/mtu)"; done'
R "/interface gre remove [find name=tst-gre2]"
R "/interface print where name=tst-gre2"
