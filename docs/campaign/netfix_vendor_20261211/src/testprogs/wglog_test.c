// SPDX-License-Identifier: GPL-2.0
/*
 * RouterOS wglog generic-netlink provider test:
 *  - resolve family "wglog" via CTRL_CMD_GETFAMILY, require a multicast
 *    group named "wglog";
 *  - join that group;
 *  - create/destroy a wireguard interface through rtnetlink and require the
 *    "Interface created" / "Interface deleted" multicast events.
 */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <stdint.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <linux/netlink.h>
#include <net/if.h>

#ifndef SOL_NETLINK
#define SOL_NETLINK 270
#endif

#define NETLINK_ROUTE 0
#define NETLINK_GENERIC 16
#define GENL_ID_CTRL 0x10
#define GENL_HDRLEN 4
#define CTRL_CMD_GETFAMILY 3
#define CTRL_ATTR_FAMILY_ID 1
#define CTRL_ATTR_FAMILY_NAME 2
#define CTRL_ATTR_MCAST_GROUPS 7
#define CTRL_ATTR_MCAST_GRP_NAME 1
#define CTRL_ATTR_MCAST_GRP_ID 2
#define WGLOG_A_MESSAGE 1

#define RTM_NEWLINK 16
#define RTM_DELLINK 17
#define NLM_F_REQUEST 1
#define NLM_F_ACK 4
#define NLM_F_EXCL 0x200
#define NLM_F_CREATE 0x400
#define IFLA_IFNAME 3
#define IFLA_LINKINFO 18
#define IFLA_INFO_KIND 1
#define NLMSG_ERROR 2

#define ALIGN4(x) (((x) + 3) & ~3)
#define NLA_F_NESTED 0x8000

struct genlmsghdr {
	uint8_t cmd;
	uint8_t version;
	uint16_t reserved;
};

struct ifinfomsg {
	uint8_t ifi_family;
	uint8_t pad;
	uint16_t ifi_type;
	int32_t ifi_index;
	uint32_t ifi_flags;
	uint32_t ifi_change;
};

static int nl_open(int proto)
{
	int fd = socket(AF_NETLINK, SOCK_RAW, proto);
	struct sockaddr_nl sa;
	struct timeval tv = { .tv_sec = 5, .tv_usec = 0 };

	if (fd < 0)
		return -1;
	memset(&sa, 0, sizeof(sa));
	sa.nl_family = AF_NETLINK;
	sa.nl_pid = getpid();
	if (bind(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) {
		close(fd);
		return -1;
	}
	setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
	return fd;
}

static int send_msg(int fd, void *buf, int len)
{
	struct sockaddr_nl sa;

	memset(&sa, 0, sizeof(sa));
	sa.nl_family = AF_NETLINK;
	return sendto(fd, buf, len, 0, (struct sockaddr *)&sa, sizeof(sa));
}

static int recv_ack(int fd)
{
	char buf[8192];
	int ret = recv(fd, buf, sizeof(buf), 0);
	struct nlmsghdr *nlh;
	struct nlmsgerr *err;

	if (ret < (int)sizeof(*nlh))
		return -1;
	nlh = (struct nlmsghdr *)buf;
	if (nlh->nlmsg_type != NLMSG_ERROR)
		return -1;
	err = (struct nlmsgerr *)NLMSG_DATA(nlh);
	return err->error;	/* 0 = ACK */
}

static void nla_put(char *buf, int *off, int type, int len, const void *data)
{
	struct nlattr *a = (struct nlattr *)(buf + *off);

	a->nla_type = type;
	a->nla_len = sizeof(*a) + len;
	if (data && len)
		memcpy((char *)a + sizeof(*a), data, len);
	if (len)
		memset((char *)a + a->nla_len, 0,
		       ALIGN4(a->nla_len) - a->nla_len);
	*off += ALIGN4(a->nla_len);
}

/* Resolve a genl family; return family id and first multicast group id. */
static int get_family(int fd, const char *name, unsigned int *fam_id,
		      unsigned int *grp_id)
{
	char buf[1024];
	struct nlmsghdr *nlh = (struct nlmsghdr *)buf;
	struct genlmsghdr *gh;
	int off, ret;
	char rbuf[8192];
	struct nlmsghdr *rnlh;
	struct genlmsghdr *rgh;
	struct nlattr *a;
	int alen;

	memset(buf, 0, sizeof(buf));
	nlh->nlmsg_len = NLMSG_HDRLEN + GENL_HDRLEN;
	nlh->nlmsg_type = GENL_ID_CTRL;
	nlh->nlmsg_flags = NLM_F_REQUEST;
	nlh->nlmsg_seq = 1;
	gh = (struct genlmsghdr *)(buf + NLMSG_HDRLEN);
	gh->cmd = CTRL_CMD_GETFAMILY;
	gh->version = 1;
	nlh->nlmsg_len += GENL_HDRLEN;
	off = NLMSG_HDRLEN + GENL_HDRLEN;
	nla_put(buf, &off, CTRL_ATTR_FAMILY_NAME, strlen(name) + 1, name);
	nlh->nlmsg_len = off;

	if (send_msg(fd, buf, nlh->nlmsg_len) < 0)
		return -1;

	ret = recv(fd, rbuf, sizeof(rbuf), 0);
	if (ret < NLMSG_HDRLEN + GENL_HDRLEN)
		return -1;
	rnlh = (struct nlmsghdr *)rbuf;
	rgh = (struct genlmsghdr *)(rbuf + NLMSG_HDRLEN);
	if (rnlh->nlmsg_type != GENL_ID_CTRL)
		return -1;
	(void)rgh;
	*fam_id = 0;
	*grp_id = 0;
	alen = rnlh->nlmsg_len - NLMSG_HDRLEN - GENL_HDRLEN;
	a = (struct nlattr *)(rbuf + NLMSG_HDRLEN + GENL_HDRLEN);
	{
		int left = alen;
		struct nlattr *cur = a;

		while (left >= (int)sizeof(*cur) && cur->nla_len >= sizeof(*cur) &&
		       cur->nla_len <= left) {
			int type = cur->nla_type & 0x3fff;
			void *data = (char *)cur + sizeof(*cur);
			int dlen = cur->nla_len - sizeof(*cur);

			printf("WGLOG_TEST attr type=0x%x len=%u\n",
			       cur->nla_type, cur->nla_len);

			if (type == CTRL_ATTR_FAMILY_ID && dlen >= 2)
				*fam_id = *(uint16_t *)data;
			else if (type == CTRL_ATTR_MCAST_GROUPS) {
				int l2 = dlen;
				struct nlattr *g = data;

				while (l2 >= (int)sizeof(*g) &&
				       g->nla_len >= sizeof(*g) &&
				       g->nla_len <= l2) {
					int gl = g->nla_len - sizeof(*g);
					struct nlattr *x =
						(struct nlattr *)((char *)g +
								  sizeof(*g));
					unsigned int gid = 0;
					char gname[64] = "";

					while (gl >= (int)sizeof(*x) &&
					       x->nla_len >= sizeof(*x) &&
					       x->nla_len <= gl) {
						int t2 = x->nla_type & 0x3fff;
						void *d2 = (char *)x +
							   sizeof(*x);
						int l3 = x->nla_len -
							 sizeof(*x);

						if (t2 == CTRL_ATTR_MCAST_GRP_NAME &&
						    l3 > 0) {
							strncpy(gname, d2,
								sizeof(gname) - 1);
						} else if (t2 ==
							   CTRL_ATTR_MCAST_GRP_ID &&
							   l3 >= 4) {
							gid = *(uint32_t *)d2;
						}
						gl -= ALIGN4(x->nla_len);
						x = (struct nlattr *)
							((char *)x +
							 ALIGN4(x->nla_len));
					}
					if (!*grp_id && gid)
						*grp_id = gid;
					printf("WGLOG_TEST group name='%s' id=%u\n",
					       gname, gid);
					l2 -= ALIGN4(g->nla_len);
					g = (struct nlattr *)((char *)g +
							      ALIGN4(g->nla_len));
				}
			}
			left -= ALIGN4(cur->nla_len);
			cur = (struct nlattr *)((char *)cur +
						ALIGN4(cur->nla_len));
		}
	}
	return *fam_id ? 0 : -1;
}

static int create_link(int fd, const char *name, int *idx)
{
	char buf[1024];
	struct nlmsghdr *nlh = (struct nlmsghdr *)buf;
	struct ifinfomsg *ifi;
	int off, ret;
	int linkinfo_off;

	memset(buf, 0, sizeof(buf));
	nlh->nlmsg_len = NLMSG_HDRLEN + sizeof(*ifi);
	nlh->nlmsg_type = RTM_NEWLINK;
	nlh->nlmsg_flags = NLM_F_REQUEST | NLM_F_ACK | NLM_F_CREATE |
			   NLM_F_EXCL;
	nlh->nlmsg_seq = 2;
	ifi = (struct ifinfomsg *)(buf + NLMSG_HDRLEN);
	ifi->ifi_family = AF_UNSPEC;
	off = NLMSG_HDRLEN + sizeof(*ifi);
	nla_put(buf, &off, IFLA_IFNAME, strlen(name) + 1, name);
	linkinfo_off = off;
	off += 4;	/* reserve nested header */
	nla_put(buf, &off, IFLA_INFO_KIND, strlen("wireguard") + 1,
		"wireguard");
	{
		struct nlattr *li = (struct nlattr *)(buf + linkinfo_off);

		li->nla_type = IFLA_LINKINFO | NLA_F_NESTED;
		li->nla_len = off - linkinfo_off;
	}
	nlh->nlmsg_len = off;
	if (send_msg(fd, buf, nlh->nlmsg_len) < 0)
		return -errno;
	ret = recv_ack(fd);
	if (ret)
		return ret;
	*idx = if_nametoindex(name);
	return *idx ? 0 : -ENODEV;
}

static int delete_link(int fd, int idx)
{
	char buf[256];
	struct nlmsghdr *nlh = (struct nlmsghdr *)buf;
	struct ifinfomsg *ifi;
	int ret;

	memset(buf, 0, sizeof(buf));
	nlh->nlmsg_len = NLMSG_HDRLEN + sizeof(*ifi);
	nlh->nlmsg_type = RTM_DELLINK;
	nlh->nlmsg_flags = NLM_F_REQUEST | NLM_F_ACK;
	nlh->nlmsg_seq = 3;
	ifi = (struct ifinfomsg *)(buf + NLMSG_HDRLEN);
	ifi->ifi_family = AF_UNSPEC;
	ifi->ifi_index = idx;
	if (send_msg(fd, buf, nlh->nlmsg_len) < 0)
		return -errno;
	ret = recv_ack(fd);
	return ret;
}

static int wait_event(int fd, unsigned int fam_id, const char *needle)
{
	char buf[8192];
	int ret;
	struct nlmsghdr *nlh;
	struct genlmsghdr *gh;
	struct nlattr *a;
	int left;

	ret = recv(fd, buf, sizeof(buf), 0);
	if (ret < (int)(NLMSG_HDRLEN + GENL_HDRLEN))
		return -1;
	nlh = (struct nlmsghdr *)buf;
	if (nlh->nlmsg_type != fam_id)
		return -1;
	gh = (struct genlmsghdr *)(buf + NLMSG_HDRLEN);
	(void)gh;
	left = nlh->nlmsg_len - NLMSG_HDRLEN - GENL_HDRLEN;
	a = (struct nlattr *)(buf + NLMSG_HDRLEN + GENL_HDRLEN);
	while (left >= (int)sizeof(*a) && a->nla_len >= sizeof(*a) &&
	       a->nla_len <= left) {
		int type = a->nla_type & 0x3fff;

		if (type == WGLOG_A_MESSAGE) {
			char *msg = (char *)a + sizeof(*a);

			printf("WGLOG_TEST event message='%s'\n", msg);
			return strstr(msg, needle) ? 0 : -1;
		}
		left -= ALIGN4(a->nla_len);
		a = (struct nlattr *)((char *)a + ALIGN4(a->nla_len));
	}
	return -1;
}

int main(void)
{
	int genl, route, ret;
	unsigned int fam = 0, grp = 0;
	int idx = 0, rc = 0;

	genl = nl_open(NETLINK_GENERIC);
	route = nl_open(NETLINK_ROUTE);
	if (genl < 0 || route < 0) {
		printf("WGLOG_TEST FAIL netlink open errno=%d\n", errno);
		return 1;
	}
	ret = get_family(genl, "wglog", &fam, &grp);
	if (ret || !fam || !grp) {
		printf("WGLOG_TEST FAIL resolve family ret=%d fam=%u grp=%u\n",
		       ret, fam, grp);
		return 1;
	}
	printf("WGLOG_TEST family id=%u group id=%u\n", fam, grp);
	ret = setsockopt(genl, SOL_NETLINK, NETLINK_ADD_MEMBERSHIP,
			 &grp, sizeof(grp));
	if (ret) {
		printf("WGLOG_TEST FAIL join group errno=%d\n", errno);
		return 1;
	}
	printf("WGLOG_TEST PASS family+multicast group\n");

	ret = create_link(route, "wgnt0", &idx);
	if (ret) {
		printf("WGLOG_TEST FAIL create wgnt0 ret=%d\n", ret);
		return 1;
	}
	printf("WGLOG_TEST wgnt0 ifindex=%d\n", idx);
	if (wait_event(genl, fam, "Interface created") == 0)
		printf("WGLOG_TEST PASS created event\n");
	else {
		printf("WGLOG_TEST FAIL created event\n");
		rc = 1;
	}

	ret = delete_link(route, idx);
	if (ret) {
		printf("WGLOG_TEST FAIL delete wgnt0 ret=%d\n", ret);
		return 1;
	}
	if (wait_event(genl, fam, "Interface deleted") == 0)
		printf("WGLOG_TEST PASS deleted event\n");
	else {
		printf("WGLOG_TEST FAIL deleted event\n");
		rc = 1;
	}
	printf("WGLOG_TEST DONE rc=%d\n", rc);
	return rc;
}
