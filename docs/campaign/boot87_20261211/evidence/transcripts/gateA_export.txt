### /export
# 2026-11-18 12:18:14 by RouterOS 7.26beta7
# software id = IEMK-2YU4
#
# model = xg-040g-md
# serial number = 
/ip settings
set ipv4-high-fragment-thresh=32.0MiB
/ipv6 settings
set max-neighbor-entries=16384 min-neighbor-entries=4096 \
    soft-max-neighbor-entries=8192
/ip ssh
set host-key-type=rsa
/interface ethernet
set [ find default-name=ether1 ] name=ether2
set [ find default-name=ether2 ] name=ether3
/system identity
set name=OPROS
### rc=0
