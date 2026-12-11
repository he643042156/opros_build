#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
B=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
run() { local tag=$1; shift; local t0=$(date +%s); rea "$@" --snapshot ./bridge2_arm64_snap --json > $tag.json 2> $tag.err; local rc=$?; local t1=$(date +%s); echo -e "$tag\t$rc\t$((t1-t0))" >> query_timings2.tsv; }
run xr_553d0 xrefs $B 0x553d0
run xr_54af0 xrefs $B 0x54af0
run xr_553cc xrefs $B 0x553cc
run xr_54aec xrefs $B 0x54aec
run in_51388b procedure-references $B 0x2878c --direction incoming
run in_2878c procedure-references $B 0x2878c --direction outgoing
run in_5132c2 procedure-references $B 0x5132c --direction outgoing
echo BATCH2-DONE
