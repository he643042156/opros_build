// SPDX-License-Identifier: GPL-2.0
/* UDP collector for the NETFIX SNIF wire-format smoke test. */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <sys/time.h>

int main(void)
{
	int fd, ret;
	struct sockaddr_in sa;
	struct timeval tv = { .tv_sec = 8, .tv_usec = 0 };
	unsigned char buf[2048];

	fd = socket(AF_INET, SOCK_DGRAM, 0);
	if (fd < 0) {
		printf("SNIF_RECV FAIL socket errno=%d\n", errno);
		return 1;
	}
	memset(&sa, 0, sizeof(sa));
	sa.sin_family = AF_INET;
	sa.sin_addr.s_addr = htonl(0x7f000001);
	sa.sin_port = htons(5555);
	if (bind(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) {
		printf("SNIF_RECV FAIL bind errno=%d\n", errno);
		return 1;
	}
	setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

	ret = recv(fd, buf, sizeof(buf), 0);
	if (ret < 5) {
		printf("SNIF_RECV FAIL recv ret=%d errno=%d\n", ret, errno);
		return 1;
	}
	printf("SNIF_RECV len=%d bytes=%02x %02x %02x %02x %02x\n",
	       ret, buf[0], buf[1], buf[2], buf[3], buf[4]);
	if (buf[0] == 0x01 && buf[1] == 0x00 && buf[2] == 0x00 &&
	    buf[3] == 0x01 && buf[4] == 0x01)
		printf("SNIF_RECV PASS\n");
	else
		printf("SNIF_RECV FAIL magic\n");
	return 0;
}
