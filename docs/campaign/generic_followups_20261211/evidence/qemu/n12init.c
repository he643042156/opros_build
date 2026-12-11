// SPDX-License-Identifier: GPL-2.0
/*
 * n12init.c - minimal aarch64 init for the N12 sch_rate wash.
 *
 * Runs as rdinit=/init in a throwaway QEMU (kernel 6.18.60 #151).
 *  1. mounts proc/sys/devtmpfs
 *  2. finit_module() the pristine official 5.6.3 sch_rate.ko (negative control)
 *  3. finit_module() the sch_rate.ko staged in the #150 initrd (b23177ef...)
 *  4. finit_module() a fresh rebuild from work/wp11/sch_rate/sch_rate.c
 *     against build151 (candidate positive path)
 *  5. exercises the "rate" qdisc through the exact RTM_NEWQDISC ABI that
 *     official nova/bin/net FUN_000943f0 uses (kind="rate", 4-byte raw
 *     TCA_OPTIONS), plus GETQDISC/GETTCLASS dump, change (expect EINVAL),
 *     delete, and an A/B UDP burst to observe shaping.
 *  6. deletes the module and powers off.
 *
 * No shell, no busybox: one static binary + the three .ko files.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <stdint.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <sys/time.h>
#include <sys/mount.h>
#include <sys/syscall.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <sys/reboot.h>
#include <sys/utsname.h>
#include <sys/stat.h>
#include <net/if.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <linux/netlink.h>
#include <linux/rtnetlink.h>
#include <linux/pkt_sched.h>
#include <linux/gen_stats.h>

#define OFFICIAL_KO "/lib/modules/sch_rate_official_563.ko"
#define STAGED_KO   "/lib/modules/sch_rate_staged_b23177ef.ko"
#define FRESH_KO    "/lib/modules/sch_rate_fresh_151.ko"
#define PATCHED_KO  "/lib/modules/sch_rate_patched_probe.ko"

static int nl_fd = -1;
static unsigned int nl_seq;

static void msg(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static void msg(const char *fmt, ...)
{
	va_list ap;

	va_start(ap, fmt);
	vprintf(fmt, ap);
	va_end(ap);
	fflush(stdout);
}

static void msleep(long ms)
{
	struct timespec ts = { ms / 1000, (ms % 1000) * 1000000L };

	nanosleep(&ts, NULL);
}

static void setup_fs(void)
{
	mkdir("/proc", 0555);
	mkdir("/sys", 0555);
	mkdir("/dev", 0755);
	mkdir("/lib", 0755);
	mkdir("/lib/modules", 0755);
	mount("proc", "/proc", "proc", 0, "");
	mount("sysfs", "/sys", "sysfs", 0, "");
	mount("devtmpfs", "/dev", "devtmpfs", 0, "");

	int fd = open("/dev/console", O_RDWR);
	if (fd >= 0) {
		dup2(fd, 0);
		dup2(fd, 1);
		dup2(fd, 2);
		if (fd > 2)
			close(fd);
	}
}

static int module_loaded(void)
{
	char buf[8192];
	int fd = open("/proc/modules", O_RDONLY | O_CLOEXEC);
	ssize_t n;

	if (fd < 0)
		return 0;
	n = read(fd, buf, sizeof(buf) - 1);
	close(fd);
	if (n <= 0)
		return 0;
	buf[n] = 0;
	return strstr(buf, "\nsch_rate ") != NULL || !strncmp(buf, "sch_rate ", 9);
}

static void module_info(const char *tag)
{
	char path[128], buf[4096];
	int fd;
	ssize_t n;

	snprintf(path, sizeof(path), "/sys/module/sch_rate/refcnt");
	fd = open(path, O_RDONLY | O_CLOEXEC);
	if (fd >= 0) {
		n = read(fd, buf, sizeof(buf) - 1);
		close(fd);
		if (n > 0) {
			buf[n] = 0;
			msg("[%s] /sys/module/sch_rate/refcnt=%s", tag, buf);
		}
	} else {
		msg("[%s] /sys/module/sch_rate absent\n", tag);
	}
}

static int insmod_ko(const char *path)
{
	int fd, ret, e;

	fd = open(path, O_RDONLY | O_CLOEXEC);
	if (fd < 0) {
		e = errno;
		msg("N12 insmod %s => open failed: %s\n", path, strerror(e));
		return -e;
	}
	ret = syscall(SYS_finit_module, fd, "", 0);
	e = errno;
	close(fd);
	msg("N12 insmod %s => ret=%d errno=%d (%s)\n", path, ret,
	    ret ? e : 0, ret ? strerror(e) : "ok");
	return ret ? -e : 0;
}

static int rmmod_ko(void)
{
	int i, ret = 0;

	for (i = 0; i < 300; i++) {
		ret = syscall(SYS_delete_module, "sch_rate", O_NONBLOCK);
		if (ret == 0) {
			msg("N12 rmmod sch_rate => ok (attempt %d)\n", i + 1);
			return 0;
		}
		if (errno != EBUSY) {
			msg("N12 rmmod sch_rate => errno=%d (%s)\n", errno,
			    strerror(errno));
			return -errno;
		}
		msleep(10);
	}
	msg("N12 rmmod sch_rate => still EBUSY after 3s\n");
	return -EBUSY;
}

static int if_index(const char *name)
{
	struct ifreq ifr;
	int s, ret;

	s = socket(AF_INET, SOCK_DGRAM, 0);
	if (s < 0)
		return -1;
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	ret = ioctl(s, SIOCGIFINDEX, &ifr);
	close(s);
	return ret < 0 ? -1 : ifr.ifr_ifindex;
}

static int if_up(const char *name)
{
	struct ifreq ifr;
	int s, ret;

	s = socket(AF_INET, SOCK_DGRAM, 0);
	if (s < 0)
		return -errno;
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	if (ioctl(s, SIOCGIFFLAGS, &ifr) < 0) {
		ret = -errno;
		close(s);
		return ret;
	}
	ifr.ifr_flags |= IFF_UP | IFF_RUNNING;
	ret = ioctl(s, SIOCSIFFLAGS, &ifr);
	ret = ret < 0 ? -errno : 0;
	close(s);
	return ret;
}

/* ---------- rtnetlink ---------- */

static int nl_open(void)
{
	struct sockaddr_nl sa = { .nl_family = AF_NETLINK };

	nl_fd = socket(AF_NETLINK, SOCK_RAW, NETLINK_ROUTE);
	if (nl_fd < 0)
		return -errno;
	if (bind(nl_fd, (void *)&sa, sizeof(sa)) < 0)
		return -errno;
	return 0;
}

static void addattr_l(struct nlmsghdr *n, int maxlen, int type,
		      const void *data, int len)
{
	int alen = RTA_LENGTH(len);
	int tlen = RTA_ALIGN(alen);
	struct rtattr *rta;

	if ((int)NLMSG_ALIGN(n->nlmsg_len) + tlen > maxlen)
		return;
	rta = (struct rtattr *)((char *)n + NLMSG_ALIGN(n->nlmsg_len));
	rta->rta_type = type;
	rta->rta_len = alen;
	if (len)
		memcpy(RTA_DATA(rta), data, len);
	n->nlmsg_len = NLMSG_ALIGN(n->nlmsg_len) + tlen;
}

static void parse_rtattr(struct rtattr **tb, int max, struct rtattr *rta,
			 int len)
{
	memset(tb, 0, sizeof(struct rtattr *) * (max + 1));
	while (RTA_OK(rta, len)) {
		if (rta->rta_type <= max)
			tb[rta->rta_type] = rta;
		rta = RTA_NEXT(rta, len);
	}
}

struct qreq {
	struct nlmsghdr n;
	struct tcmsg t;
	char buf[512];
};

static int nl_talk(struct qreq *req)
{
	struct sockaddr_nl sa = { .nl_family = AF_NETLINK };
	char buf[8192];

	req->n.nlmsg_seq = ++nl_seq;
	req->n.nlmsg_pid = 0;
	if (sendto(nl_fd, &req->n, req->n.nlmsg_len, 0, (void *)&sa,
		   sizeof(sa)) < 0)
		return -errno;

	for (;;) {
		ssize_t r = recv(nl_fd, buf, sizeof(buf), 0);
		struct nlmsghdr *h;
		int len;

		if (r < 0)
			return -errno;
		len = r;
		for (h = (struct nlmsghdr *)buf; NLMSG_OK(h, len);
		     h = NLMSG_NEXT(h, len)) {
			if (h->nlmsg_seq != req->n.nlmsg_seq)
				continue;
			if (h->nlmsg_type == NLMSG_ERROR) {
				struct nlmsgerr *e = NLMSG_DATA(h);

				return e->error;
			}
			if (h->nlmsg_type == NLMSG_DONE)
				return 0;
		}
	}
}

static void req_init(struct qreq *req, int type, int flags, int ifindex,
		     uint32_t handle, uint32_t parent)
{
	memset(req, 0, sizeof(*req));
	req->n.nlmsg_len = NLMSG_LENGTH(sizeof(struct tcmsg));
	req->n.nlmsg_type = type;
	req->n.nlmsg_flags = flags;
	req->t.tcm_family = AF_UNSPEC;
	req->t.tcm_ifindex = ifindex;
	req->t.tcm_handle = handle;
	req->t.tcm_parent = parent;
}

static int qdisc_msg(int type, int flags, int ifindex, uint32_t handle,
		     uint32_t parent, const char *kind, const void *opt,
		     int optlen)
{
	struct qreq req;

	req_init(&req, type, flags, ifindex, handle, parent);
	if (kind)
		addattr_l(&req.n, sizeof(req), TCA_KIND, kind, strlen(kind) + 1);
	if (opt)
		addattr_l(&req.n, sizeof(req), TCA_OPTIONS, opt, optlen);
	return nl_talk(&req);
}

static void print_qdisc_msg(struct nlmsghdr *h)
{
	struct tcmsg *t = NLMSG_DATA(h);
	int len = h->nlmsg_len - NLMSG_LENGTH(sizeof(*t));
	struct rtattr *tb[TCA_MAX + 1];
	struct rtattr *st[TCA_STATS_MAX + 1];
	const char *kind = "?";

	parse_rtattr(tb, TCA_MAX,
		     (struct rtattr *)((char *)t + NLMSG_ALIGN(sizeof(*t))),
		     len);
	if (tb[TCA_KIND])
		kind = (char *)RTA_DATA(tb[TCA_KIND]);

	msg("N12 qdisc kind=%s handle=%08x parent=%08x", kind,
	    t->tcm_handle, t->tcm_parent);
	if (tb[TCA_STATS2]) {
		int slen = RTA_PAYLOAD(tb[TCA_STATS2]);

		parse_rtattr(st, TCA_STATS_MAX, RTA_DATA(tb[TCA_STATS2]), slen);
		if (st[TCA_STATS_BASIC]) {
			struct gnet_stats_basic *b = RTA_DATA(st[TCA_STATS_BASIC]);

			msg(" bytes=%llu packets=%u",
			    (unsigned long long)b->bytes, b->packets);
		}
		if (st[TCA_STATS_QUEUE]) {
			struct gnet_stats_queue *q =
				RTA_DATA(st[TCA_STATS_QUEUE]);

			msg(" qlen=%u backlog=%u drops=%u overlimits=%u",
			    q->qlen, q->backlog, q->drops, q->overlimits);
		}
	}
	msg("\n");
}

static void qdisc_dump(int type, int ifindex, const char *tag)
{
	struct qreq req;
	struct sockaddr_nl sa = { .nl_family = AF_NETLINK };
	char buf[16384];
	int count = 0;

	req_init(&req, type, NLM_F_REQUEST | NLM_F_DUMP, ifindex, 0, 0);
	req.n.nlmsg_seq = ++nl_seq;
	if (sendto(nl_fd, &req.n, req.n.nlmsg_len, 0, (void *)&sa,
		   sizeof(sa)) < 0) {
		msg("[%s] dump send failed: %s\n", tag, strerror(errno));
		return;
	}
	msg("[%s] %s dump:\n", tag,
	    type == RTM_GETQDISC ? "qdisc" : "class");
	for (;;) {
		ssize_t r = recv(nl_fd, buf, sizeof(buf), 0);
		struct nlmsghdr *h;
		int len;

		if (r < 0) {
			msg("[%s] dump recv failed: %s\n", tag,
			    strerror(errno));
			break;
		}
		len = r;
		for (h = (struct nlmsghdr *)buf; NLMSG_OK(h, len);
		     h = NLMSG_NEXT(h, len)) {
			if (h->nlmsg_seq != req.n.nlmsg_seq)
				continue;
			if (h->nlmsg_type == NLMSG_DONE) {
				msg("[%s] dump done, %d object(s)\n", tag,
				    count);
				return;
			}
			if (h->nlmsg_type == NLMSG_ERROR) {
				struct nlmsgerr *e = NLMSG_DATA(h);

				msg("[%s] dump error=%d\n", tag, e->error);
				return;
			}
			if (h->nlmsg_type == RTM_NEWQDISC && type == RTM_GETQDISC) {
				print_qdisc_msg(h);
				count++;
			} else if (h->nlmsg_type == RTM_NEWTCLASS &&
				   type == RTM_GETTCLASS) {
				struct tcmsg *t = NLMSG_DATA(h);

				msg("N12 class handle=%08x parent=%08x info=%08x\n",
				    t->tcm_handle, t->tcm_parent, t->tcm_info);
				count++;
			}
		}
	}
}

/* ---------- shaping A/B ---------- */

struct burst_res {
	int sent, send_err;
	int at_50ms, at_200ms, at_1000ms, at_2000ms, at_5000ms;
	int total;
	long total_ms;
};

static void udp_burst(struct burst_res *r, int n, int payload,
		      long timeout_ms)
{
	struct sockaddr_in addr;
	socklen_t alen = sizeof(addr);
	struct timeval tv;
	char pkt[2048];
	int rfd, sfd, i, buf = 1 << 20;
	long t0, elapsed;
	int recvd = 0;

	memset(r, 0, sizeof(*r));
	memset(pkt, 0x41, sizeof(pkt));
	if (payload > (int)sizeof(pkt))
		payload = sizeof(pkt);

	rfd = socket(AF_INET, SOCK_DGRAM | SOCK_NONBLOCK, 0);
	setsockopt(rfd, SOL_SOCKET, SO_RCVBUF, &buf, sizeof(buf));
	memset(&addr, 0, sizeof(addr));
	addr.sin_family = AF_INET;
	addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
	addr.sin_port = 0;
	bind(rfd, (void *)&addr, sizeof(addr));
	getsockname(rfd, (void *)&addr, &alen);

	sfd = socket(AF_INET, SOCK_DGRAM, 0);
	for (i = 0; i < n; i++) {
		if (sendto(sfd, pkt, payload, 0, (void *)&addr,
			   sizeof(addr)) < 0)
			r->send_err++;
		else
			r->sent++;
	}
	gettimeofday(&tv, NULL);
	t0 = tv.tv_sec * 1000L + tv.tv_usec / 1000L;
	for (;;) {
		for (;;) {
			ssize_t got = recv(rfd, pkt, sizeof(pkt), 0);

			if (got < 0)
				break;
			recvd++;
		}
		gettimeofday(&tv, NULL);
		elapsed = tv.tv_sec * 1000L + tv.tv_usec / 1000L - t0;
		if (!r->at_50ms && elapsed >= 50)
			r->at_50ms = recvd;
		if (!r->at_200ms && elapsed >= 200)
			r->at_200ms = recvd;
		if (!r->at_1000ms && elapsed >= 1000)
			r->at_1000ms = recvd;
		if (!r->at_2000ms && elapsed >= 2000)
			r->at_2000ms = recvd;
		if (!r->at_5000ms && elapsed >= 5000)
			r->at_5000ms = recvd;
		if (recvd >= n || elapsed >= timeout_ms)
			break;
		msleep(1);
	}
	r->total = recvd;
	r->total_ms = elapsed;
	close(sfd);
	close(rfd);
}

static void print_burst(const char *tag, const struct burst_res *r)
{
	msg("N12 burst[%s] sent=%d send_err=%d recv=%d total_ms=%ld "
	    "recv@50ms=%d @200ms=%d @1s=%d @2s=%d @5s=%d\n",
	    tag, r->sent, r->send_err, r->total, r->total_ms, r->at_50ms,
	    r->at_200ms, r->at_1000ms, r->at_2000ms, r->at_5000ms);
}

static void qdisc_wash(const char *tag, int lo, int do_baseline)
{
	struct burst_res base, shaped;
	uint32_t rate = 10000, rate2 = 20000;
	int r;

	msg("N12 ---------------- qdisc wash [%s] ----------------\n", tag);

	if (do_baseline) {
		udp_burst(&base, 50, 1000, 3000);
		print_burst("baseline-no-qdisc", &base);
	}

	r = qdisc_msg(RTM_NEWQDISC, NLM_F_REQUEST | NLM_F_ACK | NLM_F_CREATE |
		      NLM_F_EXCL, lo, 0x00010000, TC_H_ROOT, "rate", &rate, 4);
	msg("N12 [%s] qdisc add kind=rate rate=%u (4-byte raw TCA_OPTIONS) => %d (%s)\n",
	    tag, rate, r, r ? strerror(-r) : "ok");
	if (r)
		return;

	qdisc_dump(RTM_GETQDISC, lo, "after-add");
	qdisc_dump(RTM_GETTCLASS, lo, "after-add");

	r = qdisc_msg(RTM_NEWQDISC, NLM_F_REQUEST | NLM_F_ACK, lo, 0x00010000,
		      TC_H_ROOT, "rate", &rate2, 4);
	msg("N12 [%s] qdisc change rate=%u => %d (%s) [expect -22 EINVAL]\n",
	    tag, rate2, r, r ? strerror(-r) : "ok");

	udp_burst(&shaped, 50, 1000, 12000);
	print_burst(tag, &shaped);

	qdisc_dump(RTM_GETQDISC, lo, "after-burst");

	r = qdisc_msg(RTM_DELQDISC, NLM_F_REQUEST | NLM_F_ACK, lo, 0x00010000,
		      TC_H_ROOT, NULL, NULL, 0);
	msg("N12 [%s] qdisc del => %d (%s)\n", tag, r,
	    r ? strerror(-r) : "ok");

	qdisc_dump(RTM_GETQDISC, lo, "after-del");

	{
		const char *verdict;

		if (shaped.total == 50 && shaped.total_ms > 1000)
			verdict = "SHAPED";
		else if (shaped.total == 0)
			verdict = "BLACKHOLE(no packet delivered)";
		else if (shaped.total == 50 && shaped.total_ms < 200)
			verdict = "FLAT(no pacing)";
		else
			verdict = "INCONCLUSIVE";
		msg("N12 [%s] SHAPE-VERDICT recv=%d total_ms=%ld at_50ms=%d "
		    "=> %s\n", tag, shaped.total, shaped.total_ms,
		    shaped.at_50ms, verdict);
	}
}

int main(void)
{
	struct utsname uts;
	int off_ret, staged_ret, patched_ret, fresh_ret, lo, ret = 0;

	setup_fs();
	uname(&uts);
	msg("\nN12-TEST-BEGIN uname=%s %s %s\n", uts.sysname, uts.release,
	    uts.version);
	msg("N12 kernel 6.18.60 build151 minimal initramfs\n");
	ret = nl_open();
	msg("N12 rtnetlink socket => %d (%s)\n", ret,
	    ret ? strerror(-ret) : "ok");
	lo = if_index("lo");
	msg("N12 lo ifindex=%d if_up=%d (%s)\n", lo,
	    lo >= 0 ? if_up("lo") : -1, lo >= 0 ? "done" : "no lo");

	/* Negative control: pristine official binary built for 5.6.3. */
	off_ret = insmod_ko(OFFICIAL_KO);
	msg("N12 official-5.6.3 loaded=%d (expect 0 = clean rejection)\n",
	    module_loaded());
	if (module_loaded())
		rmmod_ko();

	/* The exact module staged in the #150 initrd at
	 * /lib/modules/6.18.60/net/sched/sch_rate.ko (sha b23177ef...).
	 */
	staged_ret = insmod_ko(STAGED_KO);
	if (staged_ret == 0) {
		module_info("staged");
		if (ret == 0 && lo >= 0)
			qdisc_wash("staged-b23177ef", lo, 1);
		rmmod_ko();
	}

	/* Candidate fix probe: same reconstruction with the
	 * nla_len() >= sizeof(u32) condition the official binary implements.
	 */
	patched_ret = insmod_ko(PATCHED_KO);
	if (patched_ret == 0) {
		module_info("patched");
		if (ret == 0 && lo >= 0)
			qdisc_wash("patched-probe", lo, 1);
		rmmod_ko();
	}

	/* Fresh unpatched rebuild against #151 (same source as staged). */
	fresh_ret = insmod_ko(FRESH_KO);
	if (fresh_ret == 0) {
		module_info("fresh");
		if (ret == 0 && lo >= 0)
			qdisc_wash("fresh-unpatched", lo, 0);
		rmmod_ko();
	}

	if (module_loaded())
		rmmod_ko();

	msg("N12-TEST-DONE off=%d staged=%d patched=%d fresh=%d lo=%d\n",
	    off_ret, staged_ret, patched_ret, fresh_ret, lo);
	msg("N12-POWEROFF\n");
	fflush(stdout);
	sync();
	reboot(RB_POWER_OFF);
	for (;;)
		msleep(1000);
	return 0;
}
