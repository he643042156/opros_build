// SPDX-License-Identifier: GPL-2.0
/*
 * QEMU smoke test for the recovered NETFIX vendor modules.
 *
 * Registration gate: xt_request_find_{match,target} for psd / ulog / ULOG /
 * SNIF / EINAT with the official 7.26 sizes (12 / 64 / 64 / 16 / 20).
 * Functional gate:
 *   - psd: craft TCP SYN packets to increasing ports, second packet must match.
 *   - ULOG: invoke the ULOG target once; a userspace NETLINK_NFLOG listener
 *     verifies the 7.26 0xa8-byte message.
 *   - SNIF: register a collector via the SNIF checkentry and invoke the target;
 *     a userspace UDP listener on 127.0.0.1:5555 verifies wire format.
 *   - EINAT: checkentry (nf_ct_netns_get + ctnetlink listener bind) must
 *     return 0, then destroy.
 * Build against kernel #152 (build151).
 */
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/string.h>
#include <linux/skbuff.h>
#include <linux/ip.h>
#include <linux/tcp.h>
#include <linux/udp.h>
#include <linux/in.h>
#include <linux/inet.h>
#include <linux/etherdevice.h>
#include <linux/netfilter.h>
#include <linux/netfilter/x_tables.h>
#include <linux/netfilter_ipv4/ip_tables.h>
#include <net/net_namespace.h>
#include <net/netfilter/nf_conntrack.h>
#include <net/netfilter/nf_conntrack_core.h>

#include "../../src/ulog/ulog.h"
#include "../../src/ipt_psd/ipt_psd.h"
#include "../../src/snif/snif.h"
#include "../../src/xt_ein/xt_ein.h"

static int pass, fail;

static void report(const char *fmt, ...)
{
	va_list ap;
	char buf[256];

	va_start(ap, fmt);
	vsnprintf(buf, sizeof(buf), fmt, ap);
	va_end(ap);
	pr_info("NETFIX_TEST %s\n", buf);
}

#define CHECK(cond, name) do { \
	if (cond) { pass++; report("PASS %s", name); } \
	else { fail++; report("FAIL %s", name); } \
} while (0)

static struct sk_buff *mk_skb(u8 proto, __be32 saddr, __be32 daddr,
			      __be16 sport, __be16 dport, u8 tcpflags)
{
	struct sk_buff *skb;
	struct iphdr *iph;
	void *l4;
	unsigned int l4len = (proto == IPPROTO_TCP) ? 20 : 8;
	unsigned int len = sizeof(*iph) + l4len + 16;

	skb = alloc_skb(len + 64, GFP_KERNEL);
	if (!skb)
		return NULL;
	memset(skb->cb, 0, sizeof(skb->cb));
	skb->protocol = htons(ETH_P_IP);
	iph = skb_put(skb, len);
	skb_reset_network_header(skb);
	skb_reset_mac_header(skb);

	memset(iph, 0, sizeof(*iph));
	iph->version = 4;
	iph->ihl = 5;
	iph->ttl = 64;
	iph->protocol = proto;
	iph->saddr = saddr;
	iph->daddr = daddr;
	iph->tot_len = htons(len);
	l4 = (u8 *)iph + sizeof(*iph);
	if (proto == IPPROTO_TCP) {
		struct tcphdr *th = l4;

		th->source = sport;
		th->dest = dport;
		th->doff = 5;
		*((u8 *)th + 13) = tcpflags;
	} else {
		struct udphdr *uh = l4;

		uh->source = sport;
		uh->dest = dport;
		uh->len = htons(l4len + 16);
	}
	return skb;
}

static void test_psd(void)
{
	struct xt_match *m;
	struct xt_action_param par;
	struct xt_mtchk_param mcp;
	struct ipt_psd_info info = {
		.weight_threshold = 3,
		.delay_threshold = 100,
		.lo_ports_weight = 3,
		.hi_ports_weight = 1,
	};
	struct sk_buff *skb;
	bool r1 = false, r2 = false;
	int crc = -999;

	m = xt_request_find_match(NFPROTO_IPV4, "psd", 0);
	if (IS_ERR(m)) {
		fail++;
		report("FAIL REG psd err=%ld", PTR_ERR(m));
		return;
	}
	pass++;
	report("PASS REG psd matchsize=%u", m->matchsize);
	CHECK(m->matchsize == sizeof(struct ipt_psd_info), "psd size 12");

	memset(&mcp, 0, sizeof(mcp));
	mcp.net = &init_net;
	mcp.table = "filter";
	mcp.match = m;
	mcp.matchinfo = &info;
	mcp.family = NFPROTO_IPV4;
	if (m->checkentry)
		crc = m->checkentry(&mcp);
	report("psd checkentry ret=%d", crc);
	CHECK(crc == 0, "psd checkentry state init");

	memset(&par, 0, sizeof(par));
	par.matchinfo = &info;

	skb = mk_skb(IPPROTO_TCP, htonl(0x0a000001), htonl(0x0a0000fe),
		     htons(40000), htons(22), 0x02);
	if (skb) {
		r1 = m->match(skb, &par);
		kfree_skb(skb);
	}
	skb = mk_skb(IPPROTO_TCP, htonl(0x0a000001), htonl(0x0a0000fe),
		     htons(40000), htons(23), 0x02);
	if (skb) {
		r2 = m->match(skb, &par);
		kfree_skb(skb);
	}
	CHECK(r1 == false && r2 == true, "psd scan match on 2nd port");
	module_put(m->me);
}

static void test_ulog(void)
{
	struct xt_target *t;
	struct xt_action_param par;
	struct nf_hook_state state;
	struct ulog_info info;
	struct sk_buff *skb;
	unsigned int ret = 0;

	t = xt_request_find_target(NFPROTO_IPV4, "ULOG", 0);
	if (IS_ERR(t)) {
		fail++;
		report("FAIL REG ULOG err=%ld", PTR_ERR(t));
		return;
	}
	pass++;
	report("PASS REG ULOG targetsize=%u", t->targetsize);
	CHECK(t->targetsize == sizeof(struct ulog_info), "ULOG size 64");

	memset(&info, 0, sizeof(info));
	info.nl_group = 1;
	info.copy_range = 64;
	info.qthreshold = 1;
	strscpy(info.prefix, "NETFIX", sizeof(info.prefix));

	memset(&state, 0, sizeof(state));
	state.net = &init_net;
	state.hook = NF_INET_LOCAL_OUT;
	memset(&par, 0, sizeof(par));
	par.targinfo = &info;
	par.state = &state;

	skb = mk_skb(IPPROTO_UDP, htonl(0x0a000001), htonl(0x0a0000fe),
		     htons(40001), htons(9999), 0);
	if (skb) {
		ret = t->target(skb, &par);
		kfree_skb(skb);
	}
	report("ULOG call ret=%u", ret);
	module_put(t->me);
}

static void test_snif(void)
{
	struct xt_target *t;
	struct xt_action_param par;
	struct xt_tgchk_param cp;
	struct xt_tgdtor_param dp;
	struct snif_info si = {
		.mode = 0,
		.addr = htonl(0x7f000001),	/* 127.0.0.1 */
		.port = 5555,
		.ident = 0,
	};
	struct sk_buff *skb;
	int crc = -999;

	t = xt_request_find_target(NFPROTO_IPV4, "SNIF", 0);
	if (IS_ERR(t)) {
		fail++;
		report("FAIL REG SNIF err=%ld", PTR_ERR(t));
		return;
	}
	pass++;
	report("PASS REG SNIF targetsize=%u", t->targetsize);
	CHECK(t->targetsize == sizeof(struct snif_info), "SNIF size 16");

	memset(&cp, 0, sizeof(cp));
	cp.net = &init_net;
	cp.family = NFPROTO_IPV4;
	cp.targinfo = &si;
	if (t->checkentry)
		crc = t->checkentry(&cp);
	report("SNIF checkentry ret=%d", crc);
	CHECK(crc == 0, "SNIF checkentry");

	memset(&par, 0, sizeof(par));
	par.targinfo = &si;
	skb = mk_skb(IPPROTO_UDP, htonl(0x0a000001), htonl(0x0a0000fe),
		     htons(40002), htons(9998), 0);
	if (skb) {
		t->target(skb, &par);
		kfree_skb(skb);
	}
	memset(&dp, 0, sizeof(dp));
	dp.net = &init_net;
	dp.target = t;
	dp.targinfo = &si;
	dp.family = NFPROTO_IPV4;
	if (t->destroy)
		t->destroy(&dp);
	module_put(t->me);
}

static void test_einat(void)
{
	struct xt_target *t;
	struct xt_tgchk_param cp;
	struct xt_tgdtor_param dp;
	struct ein_tginfo ei = { .type = 1, .flags = 0 };
	int crc = -999;

	t = xt_request_find_target(NFPROTO_IPV4, "EINAT", 0);
	if (IS_ERR(t)) {
		fail++;
		report("FAIL REG EINAT err=%ld", PTR_ERR(t));
		return;
	}
	pass++;
	report("PASS REG EINAT targetsize=%u", t->targetsize);
	CHECK(t->targetsize == sizeof(struct ein_tginfo), "EINAT size 20");

	memset(&cp, 0, sizeof(cp));
	cp.net = &init_net;
	cp.family = NFPROTO_IPV4;
	cp.targinfo = &ei;
	if (t->checkentry)
		crc = t->checkentry(&cp);
	report("EINAT checkentry ret=%d", crc);
	CHECK(crc == 0, "EINAT checkentry + ctnetlink listener");

	memset(&dp, 0, sizeof(dp));
	dp.net = &init_net;
	dp.target = t;
	dp.targinfo = &ei;
	dp.family = NFPROTO_IPV4;
	if (t->destroy)
		t->destroy(&dp);
	module_put(t->me);
}

static int __init netfix_test_init(void)
{
	pass = fail = 0;
	test_psd();
	test_ulog();
	test_snif();
	test_einat();
	report("RESULT pass=%d fail=%d", pass, fail);
	return 0;
}

static void __exit netfix_test_exit(void)
{
}

module_init(netfix_test_init);
module_exit(netfix_test_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("NETFIX vendor module smoke test");
