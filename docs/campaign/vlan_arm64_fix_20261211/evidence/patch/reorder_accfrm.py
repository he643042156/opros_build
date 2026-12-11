#!/usr/bin/env python3
import io

p = "/home/free/xg-040g-md/fwdfast_rea/git/opros_dev/modules/en7581_fp/en7581_gsw.c"
s = io.open(p, encoding="utf-8").read()

old = '''	spin_lock_irqsave(&fp->gsw_lock, lflags);
	gsw_rmw(fp, MT7530_PVC_P(port->id & 0x7), ACC_FRM_MASK,
		gsw_acc_frm(st->frame_types));
	if (arm64_vlan_autoreplay &&
	    en7581_arm64_filter_enable(port->opts, st->pvid,
				       fp->vlan_filtering,
				       gsw_vlan_cache_count)) {
		gsw_vlan_filtering_enable_locked(fp);
		pr_info_ratelimited(EN7581_FP_NAME
			": arm64 replay: filtering enabled from port%u opts=%08x cache=%d\\n",
			port->id & 0x7, port->opts, gsw_vlan_cache_count);
	}
	spin_unlock_irqrestore(&fp->gsw_lock, lflags);
'''
new = '''	spin_lock_irqsave(&fp->gsw_lock, lflags);
	/*
	 * Enter CHECK mode before re-applying this port's acceptable-frame
	 * setting: the replay helper rewrites PVC with the official aware
	 * value (ACC_ALL=0), and the per-port frame-types write must land
	 * last or a configured admit-only-* policy would be widened.
	 */
	if (arm64_vlan_autoreplay &&
	    en7581_arm64_filter_enable(port->opts, st->pvid,
				       fp->vlan_filtering,
				       gsw_vlan_cache_count)) {
		gsw_vlan_filtering_enable_locked(fp);
		pr_info_ratelimited(EN7581_FP_NAME
			": arm64 replay: filtering enabled from port%u opts=%08x cache=%d\\n",
			port->id & 0x7, port->opts, gsw_vlan_cache_count);
	}
	gsw_rmw(fp, MT7530_PVC_P(port->id & 0x7), ACC_FRM_MASK,
		gsw_acc_frm(st->frame_types));
	spin_unlock_irqrestore(&fp->gsw_lock, lflags);
'''
n = s.count(old)
if n != 1:
    raise SystemExit("anchor matched %d" % n)
io.open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
print("reorder OK")
