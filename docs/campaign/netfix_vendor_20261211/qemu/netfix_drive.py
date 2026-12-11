#!/usr/bin/env python3
import socket, sys, time
HOST="127.0.0.1"; PORT=int(sys.argv[1]); OUT=sys.argv[2]
CMDS=[
 "uname -a",
 "cat /proc/sys/kernel/tainted",
 "ls /nf",
 "insmod /nf/ulog.ko; echo ULOG_RC=$?",
 "insmod /nf/ipt_ulog.ko; echo IPTULOG_RC=$?",
 "insmod /nf/ebt_ulog.ko; echo EBTULOG_RC=$?",
 "insmod /nf/ipt_psd.ko; echo PSD_RC=$?",
 "insmod /nf/snif.ko; echo SNIF_RC=$?",
 "insmod /nf/ipt_snif.ko; echo IPTSNIF_RC=$?",
 "insmod /nf/ebt_snif.ko; echo EBTSNIF_RC=$?",
 "insmod /nf/xt_ein.ko; echo EIN_RC=$?",
 "cat /proc/modules | grep -E 'ulog|psd|snif|xt_ein'",
 "/nf/ulog_listen > /tmp/ulog.out 2>&1 &",
 "/nf/snif_recv > /tmp/snif.out 2>&1 &",
 "sleep 1; insmod /nf/netfix_test.ko; echo TEST_RC=$?",
 "sleep 2; echo ==ULOGOUT; cat /tmp/ulog.out; echo ==SNIFOUT; cat /tmp/snif.out",
 "dmesg | grep NETFIX | tail -40",
 "rmmod wireguard 2>/dev/null; insmod /nf/wireguard.ko; echo WG_RC=$?",
 "sleep 1; /nf/wglog_test; echo WGLOG_RC=$?",
 "dmesg | grep -E 'wglog|WireGuard' | tail -10",
 "insmod /nf/l2mtu_test.ko; echo L2_RC=$?",
 "sleep 1; /nf/l2mtu_ioctl; /nf/l2mtu_ioctl32",
 "dmesg | grep L2MTU_TEST | tail -20",
 "rmmod l2mtu_test; echo L2RM_RC=$?",
 "/nf/l2mtu_ioctl; /nf/l2mtu_ioctl32",
 "dmesg | tail -25",
 "echo NETFIX_SMOKE_DONE",
]
def connect():
    deadline=time.time()+420
    while time.time()<deadline:
        try:
            s=socket.create_connection((HOST,PORT),timeout=5); s.settimeout(0.5); return s
        except OSError: time.sleep(2)
    raise SystemExit("dbgsh port never opened")
def recv_for(s,quiet,maxwait):
    buf=b""; end=time.time()+maxwait; last=time.time()
    while time.time()<end:
        try:
            d=s.recv(65536)
            if not d: break
            buf+=d; last=time.time()
        except socket.timeout:
            if time.time()-last>quiet: break
    return buf
def main():
    s=connect(); out=open(OUT,"wb")
    out.write(recv_for(s,1.0,30)); out.flush()
    for c in CMDS:
        s.sendall(c.encode()+b"\n"); time.sleep(0.4)
        d=recv_for(s,1.2,90)
        out.write(b"\n=== CMD: "+c.encode()+b"\n"+d); out.flush()
        if c.startswith("echo NETFIX_SMOKE_DONE"): break
    time.sleep(1); out.write(b"\n=== END\n"); out.close(); s.close()
main()
