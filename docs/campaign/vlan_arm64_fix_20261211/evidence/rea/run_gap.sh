#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
B=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
run() { local tag=$1; shift; local t0=$(date +%s); rea "$@" --snapshot ./bridge2_arm64_snap --json > $tag.json 2> $tag.err; local rc=$?; local t1=$(date +%s); echo -e "$tag\t$rc\t$((t1-t0))" >> query_timings_gap.tsv; }
run fn_28608 function $B 0x28608
run fn_286f4 function $B 0x286f4
run fn_2878c function $B 0x2878c
run in_28608 procedure-references $B 0x28608 --direction incoming
run in_286f4 procedure-references $B 0x286f4 --direction incoming
run in_2878c2 procedure-references $B 0x2878c --direction incoming
echo GAP-DONE
