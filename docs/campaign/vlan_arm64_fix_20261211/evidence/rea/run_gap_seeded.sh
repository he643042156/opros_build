#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
export REA_GHIDRA_SEED_FILE=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea/seeds_bridge2_gap.tsv
B=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
run() { local tag=$1; shift; local t0=$(date +%s); rea "$@" --snapshot ./bridge2_arm64_gapsnap --json > $tag.json 2> $tag.err; local rc=$?; local t1=$(date +%s); echo -e "$tag\t$rc\t$((t1-t0))" >> query_timings_gapseed.tsv; }
run gs_fn_28608 function $B 0x28608
run gs_fn_286f4 function $B 0x286f4
run gs_fn_2878c function $B 0x2878c
run gs_in_28608 procedure-references $B 0x28608 --direction incoming
run gs_in_286f4 procedure-references $B 0x286f4 --direction incoming
run gs_in_2878c procedure-references $B 0x2878c --direction incoming
echo GAPSEED-DONE
