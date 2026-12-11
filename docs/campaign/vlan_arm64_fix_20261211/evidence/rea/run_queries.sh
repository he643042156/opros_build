#!/bin/bash
export PATH=/home/free/xg-040g-md/fwdfast_rea/tools/node/bin:/home/free/xg-040g-md/fwdfast_rea/rea/bin:/home/free/xg-040g-md/fwdfast_rea/tools/jdk25/bin:$PATH
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
B=/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/bridge2
D=/home/free/xg-040g-md/fwdfast_rea/work/vlan_arm64_fix_20261211/rea
cd $D
run() {
  local tag=$1; shift
  local t0=$(date +%s)
  rea "$@" --snapshot ./bridge2_arm64_snap --json > $tag.json 2> $tag.err
  local rc=$?
  local t1=$(date +%s)
  echo -e "$tag\t$rc\t$((t1-t0))" >> query_timings.tsv
}
run in_5132c procedure-references $B 0x5132c --direction incoming
run xr_5132c xrefs $B 0x5132c
run in_51388 procedure-references $B 0x51388 --direction incoming
run xr_51388 xrefs $B 0x51388
run in_29078 procedure-references $B 0x29078 --direction incoming
run out_29078 procedure-references $B 0x29078 --direction outgoing
run in_2856c procedure-references $B 0x2856c --direction incoming
run in_28694 procedure-references $B 0x28694 --direction incoming
run in_28758 procedure-references $B 0x28758 --direction incoming
run in_2c1b4 procedure-references $B 0x2c1b4 --direction incoming
run out_4a928 procedure-references $B 0x4a928 --direction outgoing
run out_29054 procedure-references $B 0x29054 --direction outgoing
echo BATCH-DONE
