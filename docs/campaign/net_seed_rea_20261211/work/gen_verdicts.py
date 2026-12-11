#!/usr/bin/env python3
import re, os, sys
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log = open(os.path.join(V, 'work', 'cpio_resolve_boot84fit.log'), encoding='utf-8').read().splitlines()
reach = {}
for ln in log:
    m = re.match(r'^(\S+\.ko)\s+(YES|NO)\s*(.*)$', ln)
    if m:
        reach[m.group(1)] = (m.group(2), m.group(3).strip())
C = {
 'kernel/net/sched/sch_cake.ko':('qdisc','NET_SCH_CAKE','m','module present at net/sched/sch_cake.ko but no lib alias at requested path'),
 'kernel/net/sched/sch_codel.ko':('qdisc','NET_SCH_CODEL','n','no module anywhere in FIT'),
 'kernel/net/sched/sch_fq_codel.ko':('qdisc','NET_SCH_FQ_CODEL','y','built-in'),
 'kernel/net/sched/sch_htb.ko':('qdisc','NET_SCH_HTB','m',''),
 'net/sched/sch_pcq.ko':('qdisc','OOT-sch_pcq','m','OOT module'),
 'kernel/net/sched/sch_red.ko':('qdisc','NET_SCH_RED','m',''),
 'net/sched/sch_sfq.ko':('qdisc','NET_SCH_SFQ','m',''),
 'net/sched/cls_fw.ko':('qdisc','OOT-cls_fw','m','OOT module'),
 'net/sched/cls_linear.ko':('qdisc','OOT-cls_linear','m','OOT module'),
 'drivers/net/imq.ko':('qdisc','OOT-imq','m','OOT module'),
 'net/sched/sch_rate.ko':('qdisc','OOT-sch_rate','m','#152 rebuild a7e787f4; official CLI kind enum has no rate'),
 'kernel/net/netfilter/x_tables.ko':('xt','NETFILTER_XTABLES','y',''),
 'kernel/net/netfilter/xt_tcpudp.ko':('xt','NETFILTER_XTABLES','y','xt_tcpudp built with x_tables'),
 'kernel/net/ipv4/netfilter/ip_tables.ko':('xt','IP_NF_IPTABLES','y',''),
 'kernel/net/ipv6/netfilter/ip6_tables.ko':('xt','IP6_NF_IPTABLES','y',''),
 'kernel/net/netfilter/nf_nat.ko':('xt','NF_NAT','y',''),
 'kernel/net/netfilter/nfnetlink.ko':('xt','NETFILTER_NETLINK','y',''),
 'kernel/net/netfilter/nf_conntrack_netlink.ko':('xt','NF_CT_NETLINK','y',''),
 'net/netfilter/nf_conntrack_ipv4.ko':('xt','NF_CONNTRACK(IPV4)','y','nf_conntrack core built-in'),
 'net/netfilter/nf_conntrack_ipv6.ko':('xt','NF_CONNTRACK(IPV6)','y','nf_conntrack core built-in'),
 'kernel/net/ipv4/netfilter/nf_defrag_ipv4.ko':('xt','NF_DEFRAG_IPV4','y',''),
 'kernel/net/ipv6/netfilter/nf_defrag_ipv6.ko':('xt','NF_DEFRAG_IPV6','y',''),
 'kernel/net/ipv4/netfilter/nf_reject_ipv4.ko':('xt','NF_REJECT_IPV4','y',''),
 'kernel/net/ipv6/netfilter/nf_reject_ipv6.ko':('xt','NF_REJECT_IPV6','y',''),
 'kernel/net/ipv4/netfilter/iptable_filter.ko':('xt','IP_NF_FILTER','y',''),
 'kernel/net/ipv4/netfilter/iptable_mangle.ko':('xt','IP_NF_MANGLE','y',''),
 'kernel/net/ipv4/netfilter/iptable_nat.ko':('xt','IP_NF_NAT','y',''),
 'kernel/net/ipv4/netfilter/iptable_raw.ko':('xt','IP_NF_RAW','y',''),
 'kernel/net/ipv6/netfilter/ip6table_filter.ko':('xt','IP6_NF_FILTER','y',''),
 'kernel/net/ipv6/netfilter/ip6table_mangle.ko':('xt','IP6_NF_MANGLE','y',''),
 'kernel/net/ipv6/netfilter/ip6table_nat.ko':('xt','IP6_NF_NAT','y',''),
 'kernel/net/ipv6/netfilter/ip6table_raw.ko':('xt','IP6_NF_RAW','y',''),
 'kernel/net/ipv4/netfilter/ipt_REJECT.ko':('xt','IP_NF_TARGET_REJECT','y',''),
 'kernel/net/ipv6/netfilter/ip6t_REJECT.ko':('xt','IP6_NF_TARGET_REJECT','y',''),
 'kernel/net/ipv6/netfilter/ip6t_eui64.ko':('xt','IP6_NF_MATCH_EUI64','y',''),
 'kernel/net/ipv6/netfilter/ip6t_ipv6header.ko':('xt','IP6_NF_MATCH_IPV6HEADER','y',''),
 'kernel/net/ipv6/netfilter/ip6t_NPT.ko':('xt','IP6_NF_TARGET_NPT','n','no module in FIT; IPv6 NPT target unavailable'),
 'kernel/net/netfilter/xt_nat.ko':('xt','NETFILTER_XT_NAT','y','SNAT/DNAT targets built-in'),
 'kernel/net/netfilter/xt_MASQUERADE.ko':('xt','NETFILTER_XT_TARGET_MASQUERADE','y',''),
 'kernel/net/netfilter/xt_REDIRECT.ko':('xt','NETFILTER_XT_TARGET_REDIRECT','m',''),
 'kernel/net/netfilter/xt_NETMAP.ko':('xt','NETFILTER_XT_TARGET_NETMAP','m',''),
 'kernel/net/netfilter/xt_mac.ko':('xt','NETFILTER_XT_MATCH_MAC','m','module present only at net/netfilter/xt_mac.ko; requested kernel/ path has no alias'),
 'kernel/net/netfilter/xt_mark.ko':('xt','NETFILTER_XT_MARK/MATCH_MARK','y',''),
 'kernel/net/netfilter/xt_multiport.ko':('xt','NETFILTER_XT_MATCH_MULTIPORT','y',''),
 'kernel/net/netfilter/xt_conntrack.ko':('xt','NETFILTER_XT_MATCH_CONNTRACK','y',''),
 'kernel/net/netfilter/xt_connmark.ko':('xt','NETFILTER_XT_MATCH_CONNMARK','y',''),
 'kernel/net/netfilter/xt_hashlimit.ko':('xt','NETFILTER_XT_MATCH_HASHLIMIT','y',''),
 'kernel/net/netfilter/xt_dscp.ko':('xt','NETFILTER_XT_MATCH_DSCP','y',''),
 'kernel/net/netfilter/xt_length.ko':('xt','NETFILTER_XT_MATCH_LENGTH','y',''),
 'kernel/net/netfilter/xt_addrtype.ko':('xt','NETFILTER_XT_MATCH_ADDRTYPE','y',''),
 'kernel/net/netfilter/xt_policy.ko':('xt','NETFILTER_XT_MATCH_POLICY','y',''),
 'kernel/net/netfilter/xt_CT.ko':('xt','NETFILTER_XT_TARGET_CT','y',''),
 'kernel/net/netfilter/xt_TCPMSS.ko':('xt','NETFILTER_XT_TARGET_TCPMSS','y','target built-in'),
 'kernel/net/netfilter/xt_DSCP.ko':('xt','NETFILTER_XT_TARGET_DSCP','y',''),
 'kernel/net/netfilter/xt_HL.ko':('xt','NETFILTER_XT_TARGET_HL','y',''),
 'kernel/net/netfilter/xt_hl.ko':('xt','NETFILTER_XT_MATCH_HL','y',''),
 'kernel/net/netfilter/xt_tcpmss.ko':('xt','NETFILTER_XT_MATCH_TCPMSS','n','match absent; target is built-in'),
 'kernel/net/netfilter/xt_helper.ko':('xt','NETFILTER_XT_MATCH_HELPER','n','absent'),
 'kernel/net/netfilter/xt_realm.ko':('xt','NETFILTER_XT_MATCH_REALM','n','absent'),
 'net/netfilter/xt_ein.ko':('xt','OOT-xt_ein(EINAT)','n','custom vendor module absent'),
 'net/ipv4/netfilter/ipt_psd.ko':('xt','OOT-ipt_psd','n','custom vendor module absent'),
 'misc/ulog.ko':('xt','NETFILTER_XT_TARGET_ULOG','n','legacy ULOG absent'),
 'net/ipv4/netfilter/ipt_ulog.ko':('xt','NETFILTER_XT_TARGET_ULOG','n','legacy ULOG absent'),
 'net/bridge/ebt_ulog.ko':('xt','BRIDGE_EBT_ULOG','n','legacy ebt ULOG absent'),
 'misc/snif.ko':('xt','OOT-snif','n','custom sniffer target absent'),
 'net/bridge/ebt_snif.ko':('xt','OOT-ebt_snif','n','custom sniffer target absent'),
 'net/ipv4/netfilter/ipt_snif.ko':('xt','OOT-ipt_snif','n','custom sniffer target absent'),
 'net/netfilter/xt_misc.ko':('xt','OOT-xt_misc','m',''),
 'net/netfilter/xt_layer7.ko':('xt','OOT-xt_layer7','m',''),
 'net/netfilter/xt_tls.ko':('xt','OOT-xt_tls','m',''),
 'net/ipv4/netfilter/ipt_SAME.ko':('xt','OOT-ipt_SAME','m',''),
 'net/ipv4/netfilter/ipt_TARPIT.ko':('xt','OOT-xt_tarpit','m','alias to net/ipv4/netfilter/xt_tarpit.ko'),
 'kernel/lib/ts_kmp.ko':('xt','TEXTSEARCH_KMP','m',''),
 'kernel/net/netfilter/xt_connbytes.ko':('xt','NETFILTER_XT_MATCH_CONNBYTES','m',''),
 'kernel/net/netfilter/xt_string.ko':('xt','NETFILTER_XT_MATCH_STRING','m',''),
 'kernel/net/netfilter/xt_statistic.ko':('xt','NETFILTER_XT_MATCH_STATISTIC','m',''),
 'kernel/net/netfilter/xt_physdev.ko':('xt','NETFILTER_XT_MATCH_PHYSDEV','m',''),
 'misc/appmark.ko':('xt','OOT-appmark','m',''),
 'kernel/net/bridge/netfilter/ebtables.ko':('xt','OOT-ebtables','m',''),
 'kernel/net/bridge/netfilter/ebtable_filter.ko':('xt','OOT-ebtable_filter','m',''),
 'kernel/net/bridge/netfilter/ebtable_nat.ko':('xt','OOT-ebtable_nat','m',''),
 'kernel/net/bridge/netfilter/ebt_802_3.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_arp.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_arpreply.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_dnat.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_ip.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_ip6.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_limit.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_mark.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_mark_m.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_pkttype.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_redirect.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_snat.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_stp.ko':('xt','OOT-ebt','m',''),
 'kernel/net/bridge/netfilter/ebt_vlan.ko':('xt','OOT-ebt','m',''),
}
rows = []
for path, (kind, cfg, val, note) in C.items():
    r = reach.get(path, ('?', ''))
    if val == 'y':
        verdict = 'COVERED-BUILTIN'
    elif r[0] == 'YES':
        verdict = 'COVERED-MODULE'
    else:
        verdict = 'GAP'
    rows.append((kind, path, cfg, val, r[0], r[1], verdict, note))
with open(os.path.join(V, 'evidence', 'E07_qdisc_xt_verdict.tsv'), 'w', encoding='utf-8') as f:
    f.write('group\tnet_requested_path\tconfig_symbol\tconfig\tfit_reachable\tfit_resolved\tverdict\tnote\n')
    for row in sorted(rows):
        f.write('\t'.join(row) + '\n')
from collections import Counter
print(Counter(r[6] for r in rows))
for kind in ('qdisc', 'xt'):
    print('==', kind)
    for r in sorted([r for r in rows if r[0] == kind]):
        print('  %-16s %s %s' % (r[6], r[3], r[1]))
