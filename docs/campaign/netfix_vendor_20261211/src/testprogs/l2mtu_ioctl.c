// SPDX-License-Identifier: GPL-2.0
/*
 * SIOCSIFL2MTU (0x894d) ioctl probe.
 * On the patched kernel: device with a l2mtu handler -> rc 0;
 * nonexistent device -> -1/ENODEV; no handler -> -1/EOPNOTSUPP.
 */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <sys/socket.h>
#include <net/if.h>
#include <sys/ioctl.h>

#define SIOCSIFL2MTU 0x894D

static int probe(const char *name, int mtu, int *err)
{
	int fd = socket(AF_INET, SOCK_DGRAM, 0);
	struct ifreq ifr;
	int ret;

	if (fd < 0) {
		*err = errno;
		return -1000;
	}
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	ifr.ifr_mtu = mtu;
	ret = ioctl(fd, SIOCSIFL2MTU, &ifr);
	*err = errno;
	close(fd);
	return ret;
}

int main(void)
{
	int err = 0, ret;

	ret = probe("lo", 1400, &err);
	printf("L2MTU_IOCTL lo ret=%d errno=%d (%s)\n", ret, err,
	       ret == 0 ? "OK" : strerror(err));
	ret = probe("doesnotexist0", 1400, &err);
	printf("L2MTU_IOCTL missing ret=%d errno=%d (%s)\n", ret, err,
	       ret == -1 && err == ENODEV ? "EXPECTED-ENODEV" : "UNEXPECTED");
	printf("L2MTU_IOCTL DONE\n");
	return 0;
}
