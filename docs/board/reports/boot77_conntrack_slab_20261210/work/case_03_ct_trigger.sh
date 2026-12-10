#!/bin/bash
# P0-2 触发隔离：在“挂钩已开机启用、零规则”状态下分阶段触发 conntrack，逐步采样：
#   S0 基线 -> S1 仅 FTP 控制连接(登录，无 PASV) -> S2 关闭
#   -> S3 FTP PASV(产生 helper 期望) -> S4 关闭
#   -> S5 官方 CLI connection print -> S6 connection print detail
# 每步后采样 SUnreclaim/MemAvailable；门限 avail<120MB 或 ΔSU>80MB 即停。
. "$(dirname "$0")/lib.sh" BOOT77b_ct_trigger.txt
ST="$W/misc/ct_trigger_samples.tsv"
: > "$ST"
printf 'label\tutc\tmemfree_kb\tavail_kb\tslab_kb\tsunreclaim_kb\tctcount\texpect_lines\n' >> "$ST"
SU0=""; AV0=""; GATE_STOP=0

sample() {
  local label="$1" out mf av sl su ct ex
  out=$(python3 /home/free/xg-040g-md/bin/xg_dbgsh.py --timeout 25 'grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo CT=$(cat /proc/sys/net/netfilter/nf_conntrack_count); echo EXP=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null || echo NA)')
  echo "### SAMPLE $label $(date -u +%FT%TZ)" >> "$T"
  printf '%s\n' "$out" >> "$T"
  mf=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^MemFree/{print $2}')
  av=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^MemAvailable/{print $2}')
  sl=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^Slab/{print $2}')
  su=$(printf '%s\n' "$out" | awk -F'[: ]+' '/^SUnreclaim/{print $2}')
  ct=$(printf '%s\n' "$out" | awk -F= '/^CT=/{print $2}')
  ex=$(printf '%s\n' "$out" | awk -F= '/^EXP=/{print $2}')
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$label" "$(date -u +%FT%TZ)" "${mf:-0}" "${av:-0}" "${sl:-0}" "${su:-0}" "${ct:-0}" "${ex:-NA}" >> "$ST"
  if [ -z "$SU0" ]; then SU0="$su"; AV0="$av"; fi
  if [ -n "$av" ] && [ -n "$su" ]; then
    if [ "$av" -lt 120000 ] || [ $((su - SU0)) -gt 80000 ]; then
      echo "### MEMGATE_STOP label=$label avail=$av su=$su su0=$SU0" >> "$T"
      GATE_STOP=1
    fi
  fi
}

. "$HOME/.ros_env"
export ROS_HOST ROS_USER ROS_PASSWORD

sample S0_baseline

( python3 "$W/ftp_stage_probe.py" login > "$W/misc/ftp_login.log" 2>&1 ) & P=$!
sleep 6
sample S1_ftp_login
wait $P
sleep 3
sample S2_login_closed
if [ "$GATE_STOP" = 1 ]; then exit 9; fi

( python3 "$W/ftp_stage_probe.py" pasv > "$W/misc/ftp_pasv.log" 2>&1 ) & P=$!
sleep 6
sample S3_ftp_pasv
wait $P
sleep 3
sample S4_pasv_closed
if [ "$GATE_STOP" = 1 ]; then exit 9; fi

R ':put "=== ct print (isolated) ==="; /ip firewall connection print'
sleep 2
sample S5_cli_print

R ':put "=== ct print detail (isolated) ==="; /ip firewall connection print detail'
sleep 2
sample S6_cli_print_detail

echo '### client logs:' >> "$T"
cat "$W/misc/ftp_login.log" >> "$T" 2>/dev/null
cat "$W/misc/ftp_pasv.log" >> "$T" 2>/dev/null
if [ "$GATE_STOP" = 1 ]; then exit 9; fi
exit 0
