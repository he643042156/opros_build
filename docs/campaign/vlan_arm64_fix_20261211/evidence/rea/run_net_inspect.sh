#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
N=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/net
cd $D
t0=$(date +%s)
rea inspect-native-instruction $N 0x1af1a0 --json > net_inspect_1af1a0.json 2> net_inspect_1af1a0.err
echo inspect_1af1a0 rc=$? secs=$(( $(date +%s) - t0 )) >> query_timings3.tsv
t0=$(date +%s)
rea inspect-native-instruction $N 0x1af1a4 --json > net_inspect_1af1a4.json 2> net_inspect_1af1a4.err
echo inspect_1af1a4 rc=$? secs=$(( $(date +%s) - t0 )) >> query_timings3.tsv
echo NET-INSPECT-DONE
