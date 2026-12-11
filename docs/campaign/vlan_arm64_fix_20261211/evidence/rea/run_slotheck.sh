#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
export REA_GHIDRA_STARTUP_TIMEOUT_MS=600000
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
R=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/lib/modules/5.6.3/drivers/net
cd $D
for spec in ath8327:0x105e00 marvell_amethyst:0x105660 prestera_dx_mac:0x104000; do
  m=${spec%%:*}; a=${spec##*:}
  t0=$(date +%s)
  rea read-bytes $R/$m.ko $a --length 48 --json > slot_$m.json 2> slot_$m.err
  echo slot_$m rc=$? secs=$(( $(date +%s) - t0 )) >> query_timings5.tsv
done
echo SLOTS-DONE
