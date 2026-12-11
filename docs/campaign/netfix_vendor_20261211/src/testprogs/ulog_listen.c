// SPDX-License-Identifier: GPL-2.0
/* NETLINK_NFLOG ULOG listener for the NETFIX QEMU smoke test. */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <linux/netlink.h>

#define NETLINK_NFLOG 5

int main(void)
{
	int fd, ret;
	struct sockaddr_nl sa;
	struct timeval tv = { .tv_sec = 8, .tv_usec = 0 };
	char buf[4096];
	struct nlmsghdr *nlh;
	const unsigned char *pm;

	fd = socket(AF_NETLINK, SOCK_RAW, NETLINK_NFLOG);
	if (fd < 0) {
		printf("ULOG_LISTEN FAIL socket errno=%d\n", errno);
		return 1;
	}
	memset(&sa, 0, sizeof(sa));
	sa.nl_family = AF_NETLINK;
	sa.nl_pid = getpid();
	sa.nl_groups = 1;	/* ULOG group 1 = nl_group bit 0 */
	if (bind(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) {
		printf("ULOG_LISTEN FAIL bind errno=%d\n", errno);
		return 1;
	}
	setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

	ret = recv(fd, buf, sizeof(buf), 0);
	if (ret < (int)(NLMSG_HDRLEN + 0xa8)) {
		printf("ULOG_LISTEN FAIL recv ret=%d errno=%d\n", ret, errno);
		return 1;
	}
	nlh = (struct nlmsghdr *)buf;
	pm = (const unsigned char *)NLMSG_DATA(nlh);
	printf("ULOG_LISTEN recv type=%u len=%u payload_len=%d\n",
	       nlh->nlmsg_type, nlh->nlmsg_len, ret - NLMSG_HDRLEN);
	printf("ULOG_LISTEN prefix=%.12s type_byte=%u mark=%u flags=0x%x\n",
	       pm + 0x0c, pm[0x2c],
	       *(const unsigned int *)(pm + 0x3c),
	       *(const unsigned int *)(pm + 0x40));
	if (nlh->nlmsg_type == 111 && memcmp(pm + 0x0c, "NETFIX", 6) == 0 &&
	    pm[0x2c] == 1)
		printf("ULOG_LISTEN PASS\n");
	else
		printf("ULOG_LISTEN FAIL content\n");
	return 0;
}
