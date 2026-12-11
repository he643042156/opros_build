#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
export REA_GHIDRA_SEED_FILE=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea/seeds_bridge2_vtA.tsv
B=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
run() { local tag=$1; shift; local t0=$(date +%s); rea "$@" --snapshot ./bridge2_arm64_vtAsnap --json > $tag.json 2> $tag.err; local rc=$?; local t1=$(date +%s); echo -e "$tag\t$rc\t$((t1-t0))" >> query_timings_vtA.tsv; }
run va_fn_28640 function $B 0x28640
run va_fn_287b8 function $B 0x287b8
run va_fn_2c860 function $B 0x2c860
run va_fn_2c8e8 function $B 0x2c8e8
run va_fn_2c948 function $B 0x2c948
run va_fn_2f680 function $B 0x2f680
echo VTA-DONE
