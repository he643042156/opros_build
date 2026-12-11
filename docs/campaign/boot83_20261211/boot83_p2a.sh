#!/bin/bash
# Boot #83 phase 2a: traffic_gen grow-path probe.
# Load traffic_gen via official CLI, add a 4000-byte stream, snapshot dmesg;
# if the stream needs the attached device mtu raised, raise ether3 mtu and
# re-apply.  Cleanup is done by phase 2b after evidence review.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
BD=$S/boot83_20261211
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"

ros() {
	timeout 60 sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
		-o ConnectTimeout=10 -o LogLevel=ERROR \
		-o PreferredAuthentications=password -o PubkeyAuthentication=no \
		-o NumberOfPasswordPrompts=1 "$ROS_USER@$ROS_HOST" "$@"
}
ros_r() {
	local cmd=$1 out=
	for i in 1 2 3 4 5 6; do
		sleep 2
		out=$(ros "$cmd" 2>&1)
		if ! printf '%s' "$out" | grep -q "Permission denied"; then
			printf '%s\n' "$out"
			return 0
		fi
		echo "# retry $i: auth hiccup" >&2
	done
	printf '%s\n' "$out"
	return 1
}
cap() {
	local name=$1; shift
	{
		echo "### $*"
		ros_r "$@"
		echo "### rc=$?"
	} > "$BD/transcripts/$name.txt" 2>&1
	echo "captured $name rc-tail=$(tail -1 "$BD/transcripts/$name.txt")"
}
dbg() {
	local name=$1 cmd=$2
	python3 /home/free/xg-040g-md/bin/xg_dbgsh.py --timeout 25 "$cmd" > "$BD/transcripts/$name.txt" 2>&1
	echo "dbg $name rc=$?"
}

echo "== phase 2a: traffic_gen grow probe $(date -u +%FT%TZ) =="
cap p2_tg_pre '/tool traffic-generator stream print detail'
cap p2_mtu_pre '/interface ethernet get ether3 mtu'
cap p2_l2mtu_pre '/interface ethernet get ether3 l2mtu'
dbg p2_skbbin_pre 'dmesg | grep -E "skb_bin|traffic_gen" | tail -30'

# --- add a large-frame stream through the official CLI ---
cap p2_tg_add '/tool traffic-generator stream add name=b83s interface=ether3 packet-size=4000 tx-size=10'
sleep 2
cap p2_tg_print1 '/tool traffic-generator stream print detail'
dbg p2_skbbin_add 'dmesg | grep -E "skb_bin|traffic_gen" | tail -40'

# --- if the attached device mtu gates the frame, raise the TEST port mtu ---
cap p2_mtu_set '/interface ethernet set ether3 mtu=9000'
sleep 2
cap p2_mtu_after '/interface ethernet get ether3 mtu'
cap p2_l2mtu_after '/interface ethernet get ether3 l2mtu'
cap p2_tg_set '/tool traffic-generator stream set [find name=b83s] packet-size=4000'
sleep 2
cap p2_tg_print2 '/tool traffic-generator stream print detail'
dbg p2_skbbin_set 'dmesg | grep -E "skb_bin|traffic_gen" | tail -40'

echo "== phase 2a done $(date -u +%FT%TZ) =="
