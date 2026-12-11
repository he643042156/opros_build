// QEMU validation driver for the packet_hook skb_bin grow bounce.
// Drives the port-reconstructed traffic_gen ioctl ABI (SET_GLOBAL,
// SET_PORT, ALL_CTL, GET_COUNTERS, GET_STATS) and changes the attach
// device MTU between SET_PORT calls:
//   (a1) mtu 9000, frame 4000  -> growth to class 9408, sktest0 bounced
//   (b)  mtu 9010, frame 9025  -> release+request 9024, no growth; the
//        final frame check rejects with -EINVAL (official behavior)
//   (a2) mtu 16000, frame 9500 -> growth to class 16448, sktest0 bounced
//   (c)  ALL_CTL 3 s stream and counters
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <fcntl.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <net/if.h>
#include <linux/sockios.h>

#define TG_IOC_SET_GLOBAL   0x400c7801UL
#define TG_IOC_SET_PORT     0x43d07802UL
#define TG_IOC_GET_STATS    0xfd407803UL
#define TG_IOC_ALL_CTL      0xc0147805UL
#define TG_IOC_GET_COUNTERS 0xc8087807UL

static int set_mtu(const char *name, int mtu)
{
	int s = socket(AF_INET, SOCK_DGRAM, 0);
	struct ifreq ifr;
	int rc;

	if (s < 0)
		return -1;
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	ifr.ifr_mtu = mtu;
	rc = ioctl(s, SIOCSIFMTU, &ifr);
	if (rc)
		fprintf(stderr, "SIOCSIFMTU %s %d: %s\n", name, mtu,
			strerror(errno));
	close(s);
	return rc;
}

static int get_index(const char *name)
{
	int s = socket(AF_INET, SOCK_DGRAM, 0);
	struct ifreq ifr;
	int rc;

	if (s < 0)
		return -1;
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
	rc = ioctl(s, SIOCGIFINDEX, &ifr);
	close(s);
	return rc ? -1 : ifr.ifr_ifindex;
}

static int set_port(int fd, uint32_t idx, uint32_t frame_len)
{
	unsigned char cfg[0x3d0];

	memset(cfg, 0, sizeof(cfg));
	*(uint32_t *)(cfg + 0) = idx;
	*(uint32_t *)(cfg + 4) = frame_len;
	*(uint16_t *)(cfg + 8) = 0x0800;
	return ioctl(fd, TG_IOC_SET_PORT, cfg);
}

int main(int argc, char **argv)
{
	const char *dev = argc > 1 ? argv[1] : "eth0";
	unsigned char cfg[0x3d0];
	unsigned char ctr[0x808];
	unsigned char st[0x3d40];
	uint64_t pkts = 0, bytes = 0;
	int fd, ifidx, rc;

	printf("SKBT-BEGIN dev=%s\n", dev);
	ifidx = get_index(dev);
	printf("IFINDEX=%d\n", ifidx);
	if (ifidx <= 0 || ifidx >= 64) {
		printf("BAD_IFINDEX\nSKBT-END\n");
		return 1;
	}

	fd = open("/dev/traffic_gen", O_RDWR);
	if (fd < 0) {
		printf("OPEN_FAIL errno=%d\nSKBT-END\n", errno);
		return 1;
	}

	memset(cfg, 0, 12);
	*(uint32_t *)(cfg + 0) = 10000;
	*(uint32_t *)(cfg + 4) = 0x1234;
	*(uint32_t *)(cfg + 8) = (uint32_t)ifidx;
	rc = ioctl(fd, TG_IOC_SET_GLOBAL, cfg);
	printf("SET_GLOBAL_RC=%d errno=%d\n", rc, rc ? errno : 0);

	/* (a1) first growth: 0x800 -> 9408, sktest0 must bounce */
	rc = set_mtu(dev, 9000);
	printf("MTU_A1_RC=%d\n", rc);
	rc = set_port(fd, (uint32_t)ifidx, 4000);
	printf("SET_PORT_A1_RC=%d errno=%d\n", rc, rc ? errno : 0);

	/* (b) release + request without growth: no bounce, frame rejected */
	rc = set_mtu(dev, 9010);
	printf("MTU_B_RC=%d\n", rc);
	rc = set_port(fd, (uint32_t)ifidx, 9025);
	printf("SET_PORT_B_RC=%d errno=%d (expect EINVAL=%d)\n",
	       rc, rc ? errno : 0, EINVAL);

	/* (a2) second growth: 9408 -> 16448, sktest0 must bounce again */
	rc = set_mtu(dev, 16000);
	printf("MTU_A2_RC=%d\n", rc);
	rc = set_port(fd, (uint32_t)ifidx, 9500);
	printf("SET_PORT_A2_RC=%d errno=%d\n", rc, rc ? errno : 0);

	/* (c) streaming round trip */
	{
		int32_t start = 1, stop = 0;

		rc = ioctl(fd, TG_IOC_ALL_CTL, &start);
		printf("START_RC=%d\n", rc);
		sleep(3);
		rc = ioctl(fd, TG_IOC_ALL_CTL, &stop);
		printf("STOP_RC=%d\n", rc);
	}

	memset(ctr, 0, sizeof(ctr));
	rc = ioctl(fd, TG_IOC_GET_COUNTERS, ctr);
	{
		uint32_t ncpu = *(uint32_t *)ctr;
		uint32_t i;

		for (i = 0; i < ncpu && 8 + i * 16 + 16 <= sizeof(ctr); i++) {
			uint64_t p = *(uint64_t *)(ctr + 8 + i * 16);
			uint64_t b = *(uint64_t *)(ctr + 16 + i * 16);

			printf("CPU%u PKTS=%llu BYTES=%llu\n", i,
			       (unsigned long long)p, (unsigned long long)b);
			pkts += p;
			bytes += b;
		}
	}
	printf("COUNTERS_RC=%d NCPU=%u PKTS=%llu BYTES=%llu\n", rc,
	       *(uint32_t *)ctr, (unsigned long long)pkts,
	       (unsigned long long)bytes);

	memset(st, 0, sizeof(st));
	rc = ioctl(fd, TG_IOC_GET_STATS, st);
	printf("STATS_RC=%d ST_PKTS=%llu ST_BYTES=%llu\n", rc,
	       (unsigned long long)*(uint64_t *)(st + 0),
	       (unsigned long long)*(uint64_t *)(st + 8));

	close(fd);
	printf("SKBT-END\n");
	return 0;
}
