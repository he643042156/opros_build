// SPDX-License-Identifier: GPL-2.0
/*
 * mfctest.c - QEMU probe for XG040G-MFC-VENDOR-ABI (kernel 6.18.60 #151/#152).
 *
 * Replicates the exact MRT_ADD_MFC/MRT_DEL_MFC setsockopt payloads that the
 * official RouterOS 7.26beta7 nova/bin/route emits (REA: FUN_000fd894 /
 * FUN_000fd604 / FUN_000e9444):
 *
 *   IPv4: 0x20-byte compact header + u32 olist[count]
 *         (origin u32@0x00, mcastgrp u32@0x04, parent u16@0x08,
 *          reserved 0x0A..0x1B, count u32@0x1C, olist u32[]@0x20)
 *   IPv6: 0x40-byte compact header + u32 olist[count]
 *         (sockaddr_in6 origin@0x00, sockaddr_in6 grp@0x1C,
 *          parent u16@0x38, count u32@0x3C, olist u32[]@0x40)
 *
 * Positive path: MFC add accepted, (S,G) answerable through the
 * SIOCGETSGCNT / SIOCGETSGCNT_IN6 (0x89e1) ioctl round-trip, then delete.
 * Also exercises a mainline struct mfcctl / struct mf6cctl add+delete to
 * prove the dual-accept dispatch did not regress the standard ABI.
 *
 * On the unpatched #151 kernel every compact add must fail with -EINVAL;
 * run the same initramfs with the pre-amendment Image.gz as the negative
 * control.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include <stdint.h>
#include <fcntl.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <sys/reboot.h>
#include <sys/utsname.h>
#include <net/if.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <linux/types.h>
#include <linux/mroute.h>
#include <linux/mroute6.h>

#ifndef IPPROTO_IGMP
#define IPPROTO_IGMP 2
#endif
#ifndef IPPROTO_ICMPV6
#define IPPROTO_ICMPV6 58
#endif

#define SIOCGETSGCNT_ANY 0x89e1
#define MRT_INIT_ 200
#define MRT_ADD_VIF_ 202
#define MRT_ADD_MFC_ 204
#define MRT_DEL_MFC_ 205
#define MRT6_INIT_ 200
#define MRT6_ADD_MIF_ 202
#define MRT6_ADD_MFC_ 204
#define MRT6_DEL_MFC_ 205

struct ros_mfc_v4 {
	uint32_t origin;
	uint32_t mcastgrp;
	uint16_t parent;
	uint8_t reserved[18];
	uint32_t count;
	uint32_t olist[];
} __attribute__((packed));

struct ros_mf6_v6 {
	struct sockaddr_in6 origin;
	struct sockaddr_in6 mcastgrp;
	uint16_t parent;
	uint16_t reserved;
	uint32_t count;
	uint32_t olist[];
} __attribute__((packed));

struct ros_sioc_sg_req {
	struct in_addr src;
	struct in_addr grp;
	unsigned long pktcnt;
	unsigned long bytecnt;
	unsigned long wrong_if;
};

struct ros_sioc_sg_req6 {
	struct sockaddr_in6 src;
	struct sockaddr_in6 grp;
	unsigned long pktcnt;
	unsigned long bytecnt;
	unsigned long wrong_if;
};

static int failures;
static int negative_mode;

static void console_setup(void)
{
	int fd = open("/dev/console", O_RDWR);

	if (fd >= 0) {
		dup2(fd, 0);
		dup2(fd, 1);
		dup2(fd, 2);
		if (fd > 2)
			close(fd);
	}
}

static void report(const char *tag, int rc, int expect_zero)
{
	int ok = expect_zero ? (rc == 0) : (rc != 0);

	printf("MFC %-46s rc=%d (%s) [%s]\n", tag, rc,
	       rc ? strerror(errno) : "ok", ok ? "EXPECTED" : "UNEXPECTED");
	if (!ok)
		failures++;
}

static int if_up(const char *name)
{
	struct ifreq ifr;
	int s = socket(AF_INET, SOCK_DGRAM, 0);
	int ret;

	if (s < 0)
		return -1;
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	if (ioctl(s, SIOCGIFFLAGS, &ifr) < 0) {
		close(s);
		return -1;
	}
	ifr.ifr_flags |= IFF_UP | IFF_RUNNING;
	ret = ioctl(s, SIOCSIFFLAGS, &ifr);
	close(s);
	return ret;
}

static int if_index(const char *name)
{
	struct ifreq ifr;
	int s = socket(AF_INET, SOCK_DGRAM, 0);
	int ret;

	if (s < 0)
		return -1;
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	ret = ioctl(s, SIOCGIFINDEX, &ifr);
	close(s);
	return ret < 0 ? -1 : ifr.ifr_ifindex;
}

static int add_v6_lo_addr(int ifindex)
{
	struct in6_ifreq {
		struct in6_addr ifr6_addr;
		__u32 ifr6_prefixlen;
		int ifr6_ifindex;
	} req;
	int s = socket(AF_INET6, SOCK_DGRAM, 0);

	if (s < 0)
		return -1;
	memset(&req, 0, sizeof(req));
	req.ifr6_addr.s6_addr[15] = 1;	/* ::1 */
	req.ifr6_prefixlen = 128;
	req.ifr6_ifindex = ifindex;
	if (ioctl(s, SIOCSIFADDR, &req) < 0 && errno != EEXIST) {
		close(s);
		return -1;
	}
	close(s);
	return 0;
}

static int v4_query(int fd, const char *src, const char *grp,
		    const char *tag)
{
	struct ros_sioc_sg_req req;
	int rc;

	memset(&req, 0, sizeof(req));
	inet_pton(AF_INET, src, &req.src);
	inet_pton(AF_INET, grp, &req.grp);
	rc = ioctl(fd, SIOCGETSGCNT_ANY, &req);
	printf("MFC v4 query %-30s rc=%d (%s) pkt=%lu byte=%lu wrong_if=%lu\n",
	       tag, rc, rc ? strerror(errno) : "ok",
	       (unsigned long)req.pktcnt, (unsigned long)req.bytecnt,
	       (unsigned long)req.wrong_if);
	if (rc && errno == ENOENT)
		return -ENOENT;
	return rc;
}

static int v6_query(int fd, const char *src, const char *grp,
		    const char *tag)
{
	struct ros_sioc_sg_req6 req;
	int rc;

	memset(&req, 0, sizeof(req));
	inet_pton(AF_INET6, src, &req.src.sin6_addr);
	inet_pton(AF_INET6, grp, &req.grp.sin6_addr);
	rc = ioctl(fd, SIOCGETSGCNT_ANY, &req);
	printf("MFC v6 query %-30s rc=%d (%s) pkt=%lu byte=%lu wrong_if=%lu\n",
	       tag, rc, rc ? strerror(errno) : "ok",
	       (unsigned long)req.pktcnt, (unsigned long)req.bytecnt,
	       (unsigned long)req.wrong_if);
	if (rc && errno == ENOENT)
		return -ENOENT;
	return rc;
}

static int v4_sock(uint32_t *table_id)
{
	int fd = socket(AF_INET, SOCK_RAW, IPPROTO_IGMP);
	int one = 1;
	int rc;

	if (fd < 0)
		return -1;
	rc = setsockopt(fd, IPPROTO_IP, MRT_INIT_, &one, sizeof(one));
	printf("MFC v4 MRT_INIT => %d (%s)\n", rc, rc ? strerror(errno) : "ok");
	if (rc)
		return -1;
	if (table_id)
		setsockopt(fd, IPPROTO_IP, MRT_TABLE, table_id, sizeof(*table_id));
	return fd;
}

static int v6_sock(void)
{
	int fd = socket(AF_INET6, SOCK_RAW, IPPROTO_ICMPV6);
	int one = 1;
	int rc;

	if (fd < 0)
		return -1;
	rc = setsockopt(fd, IPPROTO_IPV6, MRT6_INIT_, &one, sizeof(one));
	printf("MFC v6 MRT6_INIT => %d (%s)\n", rc, rc ? strerror(errno) : "ok");
	if (rc)
		return -1;
	return fd;
}

static void v4_vif(int fd, int ifindex)
{
	struct vifctl vif;
	int rc;

	memset(&vif, 0, sizeof(vif));
	vif.vifc_vifi = 0;
	vif.vifc_flags = VIFF_USE_IFINDEX;
	vif.vifc_threshold = 1;
	vif.vifc_lcl_ifindex = ifindex;
	rc = setsockopt(fd, IPPROTO_IP, MRT_ADD_VIF_, &vif, sizeof(vif));
	printf("MFC v4 MRT_ADD_VIF vifi=0 ifindex=%d => %d (%s)\n",
	       ifindex, rc, rc ? strerror(errno) : "ok");
}

static void v6_mif(int fd, int ifindex)
{
	struct mif6ctl mif;
	int rc;

	memset(&mif, 0, sizeof(mif));
	mif.mif6c_mifi = 0;
	mif.mif6c_pifi = ifindex;
	rc = setsockopt(fd, IPPROTO_IPV6, MRT6_ADD_MIF_, &mif, sizeof(mif));
	printf("MFC v6 MRT6_ADD_MIF mifi=0 pifi=%d => %d (%s)\n",
	       ifindex, rc, rc ? strerror(errno) : "ok");
}

static void v4_vendor_add(int fd, const char *src, const char *grp,
			  uint16_t parent, const uint32_t *olist,
			  uint32_t count, uint8_t pad10,
			  const char *tag, int expect_zero)
{
	struct ros_mfc_v4 *m;
	size_t len = sizeof(*m) + count * sizeof(uint32_t);
	int rc;

	m = calloc(1, len);
	inet_pton(AF_INET, src, &m->origin);
	inet_pton(AF_INET, grp, &m->mcastgrp);
	m->parent = parent;
	m->reserved[0] = pad10;		/* route leaves 0x0A..0x0B uninitialized */
	m->reserved[1] = 0x5a;
	m->count = count;
	memcpy(m->olist, olist, count * sizeof(uint32_t));
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IP, MRT_ADD_MFC_, m, len);
	report(tag, rc, expect_zero);
	free(m);
}

static void v4_vendor_del(int fd, const char *src, const char *grp,
			  const char *tag, int expect_zero)
{
	struct ros_mfc_v4 m;
	int rc;

	memset(&m, 0, sizeof(m));
	inet_pton(AF_INET, src, &m.origin);
	inet_pton(AF_INET, grp, &m.mcastgrp);
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IP, MRT_DEL_MFC_, &m, sizeof(m));
	report(tag, rc, expect_zero);
}

static void v4_mainline_add(int fd, const char *src, const char *grp,
			    uint16_t parent, const char *tag)
{
	struct mfcctl m;
	int rc;

	memset(&m, 0, sizeof(m));
	inet_pton(AF_INET, src, &m.mfcc_origin);
	inet_pton(AF_INET, grp, &m.mfcc_mcastgrp);
	m.mfcc_parent = parent;
	m.mfcc_ttls[0] = 1;
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IP, MRT_ADD_MFC_, &m, sizeof(m));
	report(tag, rc, 1);
}

static void v4_mainline_del(int fd, const char *src, const char *grp,
			    const char *tag)
{
	struct mfcctl m;
	int rc;

	memset(&m, 0, sizeof(m));
	inet_pton(AF_INET, src, &m.mfcc_origin);
	inet_pton(AF_INET, grp, &m.mfcc_mcastgrp);
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IP, MRT_DEL_MFC_, &m, sizeof(m));
	report(tag, rc, 1);
}

static void v6_vendor_add(int fd, const char *src, const char *grp,
			  uint16_t parent, const uint32_t *olist,
			  uint32_t count, uint32_t words, const char *tag,
			  int expect_zero)
{
	struct ros_mf6_v6 *m;
	size_t len = sizeof(*m) + words * sizeof(uint32_t);
	int rc;

	m = calloc(1, len);
	inet_pton(AF_INET6, src, &m->origin.sin6_addr);
	inet_pton(AF_INET6, grp, &m->mcastgrp.sin6_addr);
	m->parent = parent;
	m->count = count;
	memcpy(m->olist, olist, count * sizeof(uint32_t));
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IPV6, MRT6_ADD_MFC_, m, len);
	report(tag, rc, expect_zero);
	free(m);
}

static void v6_vendor_del(int fd, const char *src, const char *grp,
			  const char *tag, int expect_zero)
{
	struct ros_mf6_v6 m;
	int rc;

	memset(&m, 0, sizeof(m));
	inet_pton(AF_INET6, src, &m.origin.sin6_addr);
	inet_pton(AF_INET6, grp, &m.mcastgrp.sin6_addr);
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IPV6, MRT6_DEL_MFC_, &m, sizeof(m));
	report(tag, rc, expect_zero);
}

static void v6_mainline_add(int fd, const char *src, const char *grp,
			    uint16_t parent, const char *tag)
{
	struct mf6cctl m;
	int rc;

	memset(&m, 0, sizeof(m));
	inet_pton(AF_INET6, src, &m.mf6cc_origin.sin6_addr);
	inet_pton(AF_INET6, grp, &m.mf6cc_mcastgrp.sin6_addr);
	m.mf6cc_parent = parent;
	IF_SET(0, &m.mf6cc_ifset);
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IPV6, MRT6_ADD_MFC_, &m, sizeof(m));
	report(tag, rc, 1);
}

static void v6_mainline_del(int fd, const char *src, const char *grp,
			    const char *tag)
{
	struct mf6cctl m;
	int rc;

	memset(&m, 0, sizeof(m));
	inet_pton(AF_INET6, src, &m.mf6cc_origin.sin6_addr);
	inet_pton(AF_INET6, grp, &m.mf6cc_mcastgrp.sin6_addr);
	errno = 0;
	rc = setsockopt(fd, IPPROTO_IPV6, MRT6_DEL_MFC_, &m, sizeof(m));
	report(tag, rc, 1);
}

int main(int argc, char **argv)
{
	struct utsname uts;
	uint32_t one_if[7] = { 0, 1, 2, 3, 4, 5, 6 };
	uint32_t eight_if[8] = { 0, 1, 2, 3, 4, 5, 6, 7 };
	uint32_t zero_if[1] = { 0 };
	uint32_t table = 254;
	int lo, fd4, fd6;

	negative_mode = argc > 1 && !strcmp(argv[1], "negative");
	console_setup();
	setvbuf(stdout, NULL, _IONBF, 0);
	uname(&uts);
	printf("\nMFC-TEST-BEGIN uname=%s release=%s version=%s mode=%s\n",
	       uts.sysname, uts.release, uts.version,
	       negative_mode ? "negative" : "positive");

	lo = if_index("lo");
	if_up("lo");
	add_v6_lo_addr(lo);
	printf("MFC lo ifindex=%d\n", lo);

	/* ---------------- IPv4 ---------------- */
	fd4 = v4_sock(&table);
	if (fd4 < 0) {
		printf("MFC v4 socket setup failed\n");
	} else {
		v4_vif(fd4, lo);

		v4_vendor_add(fd4, "10.0.0.1", "239.1.1.1", 0, zero_if, 1,
			      0, "v4 add vendor n=1 (0x24)", !negative_mode);
		v4_query(fd4, "10.0.0.1", "239.1.1.1", "vendor n=1");
		v4_vendor_del(fd4, "10.0.0.1", "239.1.1.1",
			      "v4 del vendor n=1 (0x20)", !negative_mode);
		v4_query(fd4, "10.0.0.1", "239.1.1.1", "after del");

		v4_vendor_add(fd4, "10.0.0.2", "239.1.1.2", 0, one_if, 7,
			      0xaa, "v4 add vendor n=7 (0x3c collide)", !negative_mode);
		v4_query(fd4, "10.0.0.2", "239.1.1.2", "vendor n=7");
		v4_vendor_del(fd4, "10.0.0.2", "239.1.1.2",
			      "v4 del vendor n=7", !negative_mode);

		v4_vendor_add(fd4, "10.0.0.3", "239.1.1.3", 0, NULL, 0,
			      0, "v4 add vendor n=0 (0x20)", !negative_mode);
		v4_query(fd4, "10.0.0.3", "239.1.1.3", "vendor n=0");
		v4_vendor_del(fd4, "10.0.0.3", "239.1.1.3",
			      "v4 del vendor n=0", !negative_mode);

		v4_mainline_add(fd4, "10.0.0.4", "239.1.1.4", 0,
				"v4 add mainline 60B");
		v4_query(fd4, "10.0.0.4", "239.1.1.4", "mainline 60B");
		v4_mainline_del(fd4, "10.0.0.4", "239.1.1.4",
				"v4 del mainline 60B");
		close(fd4);
	}

	/* ---------------- IPv6 ---------------- */
	fd6 = v6_sock();
	if (fd6 < 0) {
		printf("MFC v6 socket setup failed\n");
	} else {
		v6_mif(fd6, lo);

		v6_vendor_add(fd6, "2001:db8::1", "ff0e::1", 0, zero_if, 1, 1,
			      "v6 add vendor n=1 (0x44)", !negative_mode);
		v6_query(fd6, "2001:db8::1", "ff0e::1", "vendor n=1");
		v6_vendor_del(fd6, "2001:db8::1", "ff0e::1",
			      "v6 del vendor (0x40)", !negative_mode);
		v6_query(fd6, "2001:db8::1", "ff0e::1", "after del");

		v6_vendor_add(fd6, "2001:db8::2", "ff0e::2", 0, one_if, 7, 7,
			      "v6 add vendor n=7 (0x5c collide)", !negative_mode);
		v6_query(fd6, "2001:db8::2", "ff0e::2", "vendor n=7");
		v6_vendor_del(fd6, "2001:db8::2", "ff0e::2",
			      "v6 del vendor n=7", !negative_mode);

		v6_vendor_add(fd6, "2001:db8::3", "ff0e::3", 0, NULL, 0, 0,
			      "v6 add vendor n=0 (0x40)", !negative_mode);
		v6_query(fd6, "2001:db8::3", "ff0e::3", "vendor n=0");
		v6_vendor_del(fd6, "2001:db8::3", "ff0e::3",
			      "v6 del vendor n=0", !negative_mode);

		/* Route's usual v6 length is 0x40 + 4*N with N = #interfaces and
		 * count = N - 1 (upstream iface in the list): count=6, optlen=92.
		 */
		v6_vendor_add(fd6, "2001:db8::5", "ff0e::5", 0, one_if, 6, 7,
			      "v6 add vendor n=6/N=7 (0x5c route-shape)",
			      !negative_mode);
		v6_query(fd6, "2001:db8::5", "ff0e::5", "vendor n=6/N=7");
		v6_vendor_del(fd6, "2001:db8::5", "ff0e::5",
			      "v6 del vendor n=6/N=7", !negative_mode);

		v6_vendor_add(fd6, "2001:db8::6", "ff0e::6", 0, eight_if, 8, 8,
			      "v6 add vendor n=8/N=8 (0x60)", !negative_mode);
		v6_query(fd6, "2001:db8::6", "ff0e::6", "vendor n=8/N=8");
		v6_vendor_del(fd6, "2001:db8::6", "ff0e::6",
			      "v6 del vendor n=8/N=8", !negative_mode);

		v6_mainline_add(fd6, "2001:db8::4", "ff0e::4", 0,
				"v6 add mainline 92B");
		v6_query(fd6, "2001:db8::4", "ff0e::4", "mainline 92B");
		v6_mainline_del(fd6, "2001:db8::4", "ff0e::4",
				"v6 del mainline 92B");
		close(fd6);
	}

	printf("MFC-TEST-DONE unexpected=%d\n", failures);
	printf("MFC-POWEROFF\n");
	sync();
	reboot(RB_POWER_OFF);
	for (;;)
		pause();
	return 0;
}
