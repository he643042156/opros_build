#!/bin/bash
export GHIDRA_INSTALL_DIR=/home/free/xg-040g-md/fwdfast_rea/tools/ghidra_tmp/ghidra_12.2_PUBLIC
export JAVA_HOME=/home/free/xg-040g-md/fwdfast_rea/tools/jdk25
export PATH=$JAVA_HOME/bin:$PATH
W=/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211
/home/free/xg-040g-md/fwdfast_rea/tools/node/bin/node /home/free/xg-040g-md/fwdfast_rea/rea/lib/node_modules/rea-agents/scripts/rea.mjs search /home/free/xg-040g-md/fwdfast_rea/work/kernel726/Image726.elf 'devtmpfs: mounted' --json --snapshot $W/rea/kernel2.snap > $W/rea/kernel_search_mounted.json 2> $W/rea/kernel_search_mounted.err
echo RC=$? >> $W/rea/kernel_search_mounted.err
