#!/bin/bash
# Boot #59 fix QEMU harness (own instance; same scope as Phase B):
# packaging / module loading / clean userspace failure only.
set -u
F=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/phaseb_fix_20261207
Q=$F/qemu
KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build149/arch/arm64/boot/Image.gz
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
INITRD=$F/fit/initrd-phaseb-pon.cpio
KERNEL_SHA=5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
INITRD_SHA=ecc92144849e4e14063c605136bf068a11778eeb6614bcbd7e47d5c1e4a59cf2
INSTMODS=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko
LATEMODS=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko
PONMODS=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.norename=1 ros.ueventinject=1 ros.dbgsh=27992 panic=0 panic_on_warn=0 ros.insmod=$INSTMODS ros.insmodlate=$LATEMODS ros.insmoddelay=1 ros.insmodpon=$PONMODS ros.insmodpondelay=45"
LOG=$Q/console.log
SOCK=/tmp/pbfix9-console.sock
MON=/tmp/pbfix9-monitor.sock
PID=$Q/qemu.pid
DBG_PORT=27992
ident() { local what=$1 path=$2 want=$3 got; [ -f "$path" ] || { echo MISSING $what; return 1; }; got=$(sha256sum "$path"|awk "{print \$1}"); [ "$got" = "$want" ] || { echo "IDENTITY MISMATCH $what: $got"; return 1; }; echo "id ok: $what $(stat -c %s "$path") B $got"; }
mkdir -p "$Q"; rm -f "$LOG" "$SOCK" "$MON" "$PID"
ident kernel "$KERNEL" "$KERNEL_SHA" || exit 1
ident dtb "$DTB" "$DTB_SHA" || exit 1
ident initrd "$INITRD" "$INITRD_SHA" || exit 1
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 \
  -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
  -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
  -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
  -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:27990-10.0.2.15:8291,hostfwd=tcp:127.0.0.1:27991-10.0.2.15:23,hostfwd=tcp:127.0.0.1:27993-10.0.2.15:80,hostfwd=tcp:127.0.0.1:27994-10.0.2.15:22,hostfwd=tcp:127.0.0.1:27992-10.0.2.15:27992" \
  -device virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:77 \
  -display none -no-reboot -daemonize -pidfile "$PID"
echo "started pid=$(cat $PID)"
for i in $(seq 1 100); do
  if grep -q "pon-launch: timeout after 120s" "$LOG" 2>/dev/null; then echo "launcher_timeout_seen t=${i}x2s"; break; fi
  sleep 2
done
sleep 5
python3 "$Q/dbg_run.py" "$DBG_PORT" "$Q/guest_checks.txt" \
  "cat /proc/modules | wc -l" \
  "ls /sys/module | grep -E 'airoha|en7581_fp|packet_hook|switch'" \
  "dmesg | grep -c -E 'Oops|WARNING:|BUG:|Call trace'" \
  "sha256sum /ros/nova/lib/console/1073741824.mem /init" \
  "ls /sys/class/net" \
  "cat /ram/pon-selftest.log 2>&1" || true
kill $(cat "$PID") 2>/dev/null
sleep 2
echo "qemu_stopped"
grep -c "PON data path uses" "$LOG" > "$Q/count_provider_lines.txt" 2>/dev/null || echo 0 > "$Q/count_provider_lines.txt"
grep -c "nvmem" "$LOG" > "$Q/count_nvmem_lines.txt" 2>/dev/null || echo 0 > "$Q/count_nvmem_lines.txt"
grep -c -E "Oops|WARNING:|BUG:|Call trace" "$LOG" > "$Q/count_crash_lines.txt" 2>/dev/null || echo 0 > "$Q/count_crash_lines.txt"
sha256sum "$LOG" > "$Q/console.log.sha256"
cat "$Q/count_provider_lines.txt" "$Q/count_nvmem_lines.txt" "$Q/count_crash_lines.txt"
