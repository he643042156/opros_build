#!/bin/bash
# W-INTEG: rebuild every recovered module against kernel #150 (build150 modpost baseline).
set -u
R=/home/free/xg-040g-md/fwdfast_rea
KSRC=$R/work/kernel149/linux-6.18.60-150-src
KOBJ=$R/work/kernel149/build150
W=$R/work/fwdfast_kmod
B=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work
C=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
OUT=$B/modules
TOOL=/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl
export PATH=$TOOL/bin:$PATH
export STAGING_DIR=/home/free/openwrt-ppe-nss/staging_dir
mkdir -p $OUT/ko $OUT/logs
cp -f $KOBJ/Module.symvers $OUT/Module.symvers.build150
sha256sum $OUT/Module.symvers.build150 | tee $OUT/Module.symvers.build150.sha256

MAN=$OUT/manifest.tsv
: > $MAN

build() {
  local name=$1 src=$2; shift 2
  local extra=("$@")
  local log=$OUT/logs/$name.log
  make -C $KSRC O=$KOBJ M=$src ARCH=arm64 CROSS_COMPILE=aarch64-openwrt-linux-musl- "${extra[@]}" modules >"$log" 2>&1
  local rc=$?
  local ko
  ko=$(ls $src/*.ko 2>/dev/null | head -1)
  if [ $rc -eq 0 ] && [ -n "$ko" ]; then
    local base=$(basename "$ko")
    cp -f "$ko" "$OUT/ko/$base"
    local h=$(sha256sum "$ko" | awk '{print $1}')
    local sz=$(stat -c%s "$ko")
    printf '%s\t%s\t%s\t%s\t%s\n' "$name" "$base" "$h" "$sz" "$src" >> $MAN
    echo "OK   $name $h $sz"
  else
    printf '%s\tFAIL\trc=%s\t%s\n' "$name" "$rc" "$src" >> $MAN
    echo "FAIL $name rc=$rc src=$src"
    tail -5 "$log" | sed 's/^/     /'
  fi
}

X() { echo "KBUILD_EXTRA_SYMBOLS=$1"; }

build packet_hook      $W/packet_hook
build phy_helper       $W/phy_helper
build switch           $W/switch_work_c6 "$(X "$W/phy_helper/Module.symvers $W/packet_hook/Module.symvers")"
build bridge2          $W/bridge2 "$(X "$W/packet_hook/Module.symvers")"
build bridge2_netfilter $W/bridge2_netfilter "$(X "$W/packet_hook/Module.symvers $W/bridge2/Module.symvers")"
build xt_misc          $W/xt_misc "$(X "$W/packet_hook/Module.symvers")"
build cls_linear       $W/cls_linear
build cls_fw           $W/cls_fw
build imq              $W/imq "$(X "$W/cls_fw/Module.symvers $W/cls_linear/Module.symvers")"
build mesh             $W/mesh "$(X "$W/packet_hook/Module.symvers")"
build ovpn             $W/ovpn "$(X "$W/packet_hook/Module.symvers")"
build mpls_fp          $W/mpls_fp "$(X "$W/packet_hook/Module.symvers")"
build pppoefp          $W/pppoefp "$(X "$W/packet_hook/Module.symvers")"
build l2tp             $W/l2tp "$(X "$W/packet_hook/Module.symvers")"
build vxlan2           $W/vxlan2 "$(X "$W/packet_hook/Module.symvers")"
build unicl            $W/unicl "$(X "$W/packet_hook/Module.symvers")"
build traffic_gen      $W/traffic_gen "$(X "$W/packet_hook/Module.symvers")"
build dot1x            $W/dot1x "$(X "$W/packet_hook/Module.symvers")"
build romon            $W/romon "$(X "$W/packet_hook/Module.symvers")"
build en7581_fp        $W/en7581_fp_work_lag "$(X "$W/switch_work_c6/Module.symvers $W/phy_helper/Module.symvers $W/packet_hook/Module.symvers")"
build portinfo         $C/winbox_extras_20261208_work/portinfo-build/portinfo-board
build appmark          $W/appmark
build sch_pcq          $W/sch_pcq
build proto_agr        $W/proto_agr
build sch_agr          $W/sch_agr
build ipt_same         $W/ipt_same
build xt_tarpit        $W/xt_tarpit
build xt_tls           $W/xt_tls
build xt_layer7        $W/xt_layer7
build pptp             $W/pptp
build sstp             $W/sstp
build nf_conntrack_rtsp $W/nf_conntrack_rtsp
build nf_nat_rtsp      $W/nf_nat_rtsp "$(X "$W/nf_conntrack_rtsp/Module.symvers")"
build ros_prov         $C/gap_fix_20261210_work/PROV/src

echo '--- Module.symvers hygiene ---'
if cmp -s $KOBJ/Module.symvers $OUT/Module.symvers.build150; then
  echo 'KOBJ/Module.symvers unchanged (0-diff)'
else
  echo 'KOBJ/Module.symvers CHANGED -> restoring backup'
  cp -f $OUT/Module.symvers.build150 $KOBJ/Module.symvers
fi
echo '--- build summary ---'
cat $MAN
