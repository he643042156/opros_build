# 2026-11-18 12:13:58 by RouterOS 7.26beta7
# software id = IEMK-2YU4
#
# model = xg-040g-md
# serial number = 
/ip ssh
set host-key-type=rsa known-hosts-validation=no
/ip route
add comment=lab dst-address=0.0.0.0/0 gateway=10.0.2.2
/system identity
set name=OPROS
/system logging action
set 1 disk-file-name=flash/log
#error exporting "/tool/traffic-generator" (timeout)
/ip address
add address=10.0.2.15/24 comment=lab interface=*2 network=10.0.2.0
/system resource irq rps
add disabled=no interface=*2