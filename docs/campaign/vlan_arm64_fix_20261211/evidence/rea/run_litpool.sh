#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
B=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
run() { local tag=$1; local pat=$2; local t0=$(date +%s); rea search-bytes $B $pat --json > $tag.json 2> $tag.err; local rc=$?; local t1=$(date +%s); echo -e "$tag\t$rc\t$((t1-t0))" >> query_timings6.tsv; }
run sb_54ae4 'e44a0500'
run sb_553cc 'cc530500'
run sb_553d0 'd0530500'
run sb_54780 '80470500'
echo LITPOOL-DONE
