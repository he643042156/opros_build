#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
export REA_GHIDRA_STARTUP_TIMEOUT_MS=900000
L=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/lib/libumsg.so
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
t0=$(date +%s)
rea decompile $L 0x4e7c4 --snapshot ./libumsg_snap --json > libumsg_ifreq.json 2> libumsg_ifreq.err
echo ifreq rc=$? secs=$(( $(date +%s) - t0 )) >> query_timings4.tsv
t0=$(date +%s)
rea procedure-references $L 0x4e7c4 --direction incoming --snapshot ./libumsg_snap --json > libumsg_ifreq_in.json 2> libumsg_ifreq_in.err
echo ifreq_in rc=$? secs=$(( $(date +%s) - t0 )) >> query_timings4.tsv
echo LIBUMSG-DONE
