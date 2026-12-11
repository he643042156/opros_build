#!/bin/bash
# QEMU-only test build: copy packet_hook source, add consume_skb() to
# packet_hook_rx (the ETH_P_IP packet_type handler), build against the
# SLUB_DEBUG diagnostic kernel. Canonical sources are not modified.
set -eu
R=/home/free/xg-040g-md/fwdfast_rea
W=$R/work/fwdfast_kmod
KSRC=$R/work/kernel149/linux-6.18.60-150-src
KOBJ=$R/work/kernel149/build150
D=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/slab_rootcause_20261211
T=$D/fixtest
rm -rf "$T"
mkdir -p "$T"
cp -a "$W/packet_hook" "$T/packet_hook"
cp -a "$W/include" "$T/include"
python3 - "$T/packet_hook/main.c" <<'PY'
import sys
p = sys.argv[1]
s = open(p).read()
old = """\tfp_packet_hook_udp_tap(skb);\n\treturn 0;\n}\n\nvoid custom_packet_hook_rx"""
new = """\tfp_packet_hook_udp_tap(skb);\n\t/* QEMU fixtest: the ptype was called via deliver_skb() with a\n\t * reference for this handler; consume it or ip_rcv_core sees a\n\t * shared skb and leaks the original via skb_share_check(). */\n\tconsume_skb(skb);\n\treturn 0;\n}\n\nvoid custom_packet_hook_rx"""
assert old in s, "pattern not found"
s = s.replace(old, new, 1)
open(p, 'w').write(s)
print("patched packet_hook_rx")
PY
export PATH=/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin:$PATH
export STAGING_DIR=/home/free/openwrt-ppe-nss/staging_dir
cp -f "$KOBJ/Module.symvers" "$D/Module.symvers.diag.bak"
make -C "$KSRC" O="$KOBJ" M="$T/packet_hook" ARCH=arm64 CROSS_COMPILE=aarch64-openwrt-linux-musl- modules
cp -f "$D/Module.symvers.diag.bak" "$KOBJ/Module.symvers"
sha256sum "$KOBJ/Module.symvers" "$D/Module.symvers.diag.bak"
ls -la "$T/packet_hook/packet_hook.ko"
sha256sum "$T/packet_hook/packet_hook.ko"
modinfo "$T/packet_hook/packet_hook.ko" | grep -E 'vermagic|name'
