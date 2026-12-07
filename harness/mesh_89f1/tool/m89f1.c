// SPDX-License-Identifier: GPL-2.0
/*
 * m89f1.c - RouterOS mesh 0x89f1 ABI probe tool.
 *
 * Project-own test asset; not part of the product and not shipped.
 *
 * The official /nova/bin/mesh issues ioctl 0x89f1 in two shapes:
 *   (a) inline: a memset(0x20) compat ifreq whose +0x10 slot holds a small
 *       u32 (0, or localDst->seq).  The kernel interprets that slot as
 *       ifr_data, so the call fails with -EINVAL on a switch port;
 *   (b) pointer (reference parity shape): ifr_data points at an 8-byte
 *       {u32 sub, u32 arg} descriptor; the frozen switch handler reads it,
 *       replaces sub with mac->switch_index and writes it back.
 *
 * Modes:
 *   m89f1 inline <ifname> <value>
 *   m89f1 ptr    <ifname>
 *
 * Build the 32-bit ARM static flavor to exercise the compat path used by the
 * official 32-bit daemon; build the aarch64 static flavor for the native path.
 */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <net/if.h>

#define M89F1_CMD	0x89f1

static void usage(const char *prog)
{
	fprintf(stderr,
		"usage: %s inline <ifname> <value>   (inline u32 at ifreq+0x10)\n"
		"       %s ptr    <ifname>           (8-byte descriptor via ifr_data)\n",
		prog, prog);
}

int main(int argc, char **argv)
{
	const char *mode, *ifname;
	struct ifreq ifr;
	int fd, rc, saved_errno;
	unsigned int abi = (unsigned int)(sizeof(void *) * 8);

	if (argc < 3) {
		usage(argv[0]);
		return 2;
	}
	mode = argv[1];
	ifname = argv[2];
	if (strlen(ifname) >= IFNAMSIZ) {
		fprintf(stderr, "ifname too long\n");
		return 2;
	}

	fd = socket(AF_INET, SOCK_DGRAM, 0);
	if (fd < 0) {
		perror("socket");
		return 2;
	}

	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, ifname, IFNAMSIZ - 1);

	if (strcmp(mode, "inline") == 0) {
		unsigned long value;
		char *end = NULL;

		if (argc < 4) {
			usage(argv[0]);
			close(fd);
			return 2;
		}
		value = strtoul(argv[3], &end, 0);
		if (!end || *end != '\0') {
			fprintf(stderr, "bad value '%s'\n", argv[3]);
			close(fd);
			return 2;
		}
		/*
		 * ifru_ivalue is the 32-bit word at ifreq+0x10 on both ILP32
		 * and LP64; it is the same storage the kernel reads as
		 * ifr_data for SIOCDEVPRIVATE.  This mirrors the daemon's
		 * memset(0x20)+str+str at +0x10 exactly.
		 */
		ifr.ifr_ifru.ifru_ivalue = (int)value;
		errno = 0;
		rc = ioctl(fd, M89F1_CMD, &ifr);
		saved_errno = errno;
		printf("M89F1TOOL mode=inline ifname=%s value=%lu rc=%d errno=%d abi=%u ifreq_size=%zu\n",
		       ifname, value, rc, saved_errno, abi, sizeof(ifr));
	} else if (strcmp(mode, "ptr") == 0) {
		unsigned long long desc = 0;
		unsigned int out0, out1;

		ifr.ifr_data = (void *)&desc;
		errno = 0;
		rc = ioctl(fd, M89F1_CMD, &ifr);
		saved_errno = errno;
		out0 = (unsigned int)desc;
		out1 = (unsigned int)(desc >> 32);
		printf("M89F1TOOL mode=ptr ifname=%s rc=%d errno=%d out0=%u out1=%u abi=%u ifreq_size=%zu\n",
		       ifname, rc, saved_errno, out0, out1, abi, sizeof(ifr));
	} else {
		usage(argv[0]);
		close(fd);
		return 2;
	}

	close(fd);
	return 0;
}
