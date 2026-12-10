#!/bin/bash
# P0-2 slab 差分：按验收的 5 个操作族逐族 add/set/remove，族间采样 SUnreclaim/MemAvailable；
# 快照间固定 settle；含空闲控制窗（BASE0 -> BASE90）。内存门：MemAvailable<60MB 或
# SUnreclaim 相对基线 >150MB 即停止并清理（先清理后退出）。
. "$(dirname "$0")/lib.sh" BOOT77_slab_diff.txt
ST="$W/misc/slab_samples.tsv"
: > "$ST"
printf 'label\tutc\tmemfree_kb\tavail_kb\tslab_kb\tsunreclaim_kb\tmods\tctcount\n' >> "$ST"
SU0=""
GATE_STOP=0

sample() {
  local label="$1" out mf av sl su mods ct
  out=$(python3 /home/free/xg-040g-md/bin/xg_dbgsh.py --timeout 25 'grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo MODS=$(wc -l < /proc/modules); echo CT=$(cat /proc/sys/net/netfilter/nf_conntrack_count)')
  echo "### SAMPLE $label $(date -u +%FT%TZ)" >> "$T"
  printf '%s\n' "$out" >> "$T"
  mf=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^MemFree/{print $2}')
  av=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^MemAvailable/{print $2}')
  sl=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^Slab/{print $2}')
  su=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^SUnreclaim/{print $2}')
  mods=$(printf '%s\n' "$out" | awk -F= '/^MODS=/{print $2}')
  ct=$(printf '%s\n' "$out" | awk -F= '/^CT=/{print $2}')
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$label" "$(date -u +%FT%TZ)" "${mf:-0}" "${av:-0}" "${sl:-0}" "${su:-0}" "${mods:-0}" "${ct:-0}" >> "$ST"
  if [ -z "$SU0" ]; then SU0="$su"; fi
  if [ -n "$av" ] && [ -n "$su" ]; then
    if [ "$av" -lt 120000 ] || [ $((su - SU0)) -gt 80000 ]; then
      echo "### MEMGATE_STOP label=$label avail=$av su=$su su0=$SU0" >> "$T"
      GATE_STOP=1
    fi
  fi
}

settle() { sleep "$1"; }

# ---- 空闲控制窗 ----
sample BASE0
settle 90
sample BASE90

# ---- (a) bridge add / port add / remove ----
R ':put "=== A bridge add ==="; /interface bridge add name=tst-slab-br protocol-mode=none igmp-snooping=yes'
R ':put "=== A port add ==="; /interface bridge port add bridge=tst-slab-br interface=ether3'
settle 8
sample A_add
D 'echo A_DMESG; dmesg | grep -iE "traffic_gen|bridge2|br0" | tail -8'
R ':put "=== A remove ==="; /interface bridge port remove [find interface=ether3]; /interface bridge remove [find name=tst-slab-br]'
settle 20
sample A_remove
if [ "$GATE_STOP" = 1 ]; then exit 9; fi

# ---- (b) eoip/gre/ipip add / set / remove ----
R ':put "=== B tunnels add ==="; /interface eoip add name=tst-slab-eoip remote-address=192.0.2.1 tunnel-id=101; /interface gre add name=tst-slab-gre remote-address=192.0.2.2; /interface ipip add name=tst-slab-ipip remote-address=192.0.2.3'
settle 8
sample B_add
R ':put "=== B set ==="; /interface gre set [find name=tst-slab-gre] mtu=1400'
settle 3
sample B_set
D 'echo B_DMESG; dmesg | grep -iE "traffic_gen|eoip|gre|ipip" | tail -12'
R ':put "=== B remove ==="; /interface eoip remove [find name=tst-slab-eoip]; /interface gre remove [find name=tst-slab-gre]; /interface ipip remove [find name=tst-slab-ipip]'
settle 20
sample B_remove
D 'echo B_AFTER_DMESG; dmesg | grep -iE "traffic_gen" | tail -8'
if [ "$GATE_STOP" = 1 ]; then exit 9; fi

# ---- (c) queue types add / remove ----
R ':put "=== C queue types add ==="; /queue type add name=tst-slab-pcq kind=pcq pcq-rate=1M pcq-limit=50; /queue type add name=tst-slab-sfq kind=sfq sfq-perturb=5; /queue type add name=tst-slab-red kind=red red-avg-packet=1000 red-burst=20 red-limit=60 red-max-threshold=50 red-min-threshold=10'
settle 5
sample C_add
R ':put "=== C remove ==="; /queue type remove [find name~"tst-slab-"]'
settle 10
sample C_remove
if [ "$GATE_STOP" = 1 ]; then exit 9; fi

# ---- (d) pptp-client add / remove ----
R ':put "=== D pptp add ==="; /interface pptp-client add name=tst-slab-pptp user=tstuser password=tstpass connect-to=192.0.2.20 disabled=yes'
settle 5
sample D_add
R ':put "=== D remove ==="; /interface pptp-client remove [find name=tst-slab-pptp]'
settle 10
sample D_remove
if [ "$GATE_STOP" = 1 ]; then exit 9; fi

# ---- (e) firewall rules add / remove ----
R ':put "=== E fw add ==="; /ip firewall filter add chain=forward action=accept comment=tst-slab-1; /ip firewall filter add chain=forward action=accept connection-bytes=0-1000000 comment=tst-slab-2'
settle 5
sample E_add
R ':put "=== E ct tracking with rule ==="; /ip firewall connection tracking print'
R ':put "=== E remove ==="; /ip firewall filter remove [find comment~"tst-slab-"]'
settle 10
sample E_remove
R ':put "=== E ct tracking after remove ==="; /ip firewall connection tracking print'
D 'echo FINAL_MEM; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo FINAL_CRASH; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"; echo FINAL_TG; dmesg | grep -iE "traffic_gen|skb_bin" | tail -6; echo FINAL_MODS; wc -l < /proc/modules'
sample FINAL
if [ "$GATE_STOP" = 1 ]; then exit 9; fi
exit 0
