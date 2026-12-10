// QEMU validation driver for the traffic_gen skb_bin fix.
// Drives the port-reconstructed ioctl ABI: SET_GLOBAL, SET_PORT,
// ALL_CTL, GET_COUNTERS, GET_STATS; changes the attach device MTU with
// SIOCSIFMTU between SET_PORT calls.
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

int main(int argc, char **argv)
{
	const char *dev = argc > 1 ? argv[1] : "eth0";
	unsigned char cfg[0x3d0];
	unsigned char ctr[0x808];
	unsigned char st[0x3d40];
	uint32_t idx, ncpu, i;
	uint64_t pkts = 0, bytes = 0;
	int fd, ifidx, rc;

	printf("TGQ-BEGIN dev=%s\n", dev);
	ifidx = get_index(dev);
	printf("IFINDEX=%d\n", ifidx);
	if (ifidx <= 0 || ifidx >= 64) {
		printf("BAD_IFINDEX\nTGQ-END\n");
		return 1;
	}

	fd = open("/dev/traffic_gen", O_RDWR);
	if (fd < 0) {
		printf("OPEN_FAIL errno=%d\nTGQ-END\n", errno);
		return 1;
	}

	/* SET_GLOBAL: 10 ms interval, key 0x1234, attach dev */
	memset(cfg, 0, 12);
	*(uint32_t *)(cfg + 0) = 10000;
	*(uint32_t *)(cfg + 4) = 0x1234;
	*(uint32_t *)(cfg + 8) = (uint32_t)ifidx;
	rc = ioctl(fd, TG_IOC_SET_GLOBAL, cfg);
	printf("SET_GLOBAL_RC=%d errno=%d\n", rc, rc ? errno : 0);

	/* step 1: MTU 9000, 4000-byte stream */
	rc = set_mtu(dev, 9000);
	printf("MTU1_RC=%d\n", rc);
	memset(cfg, 0, sizeof(cfg));
	*(uint32_t *)(cfg + 0) = (uint32_t)ifidx;	/* idx (port ABI) */
	*(uint32_t *)(cfg + 4) = 4000;			/* frame_len */
	*(uint16_t *)(cfg + 8) = 0x0800;		/* ethertype */
	rc = ioctl(fd, TG_IOC_SET_PORT, cfg);
	printf("SET_PORT1_RC=%d errno=%d\n", rc, rc ? errno : 0);

	/* step 2: MTU 16000, 9500-byte stream (forces release+request) */
	rc = set_mtu(dev, 16000);
	printf("MTU2_RC=%d\n", rc);
	memset(cfg, 0, sizeof(cfg));
	*(uint32_t *)(cfg + 0) = (uint32_t)ifidx;
	*(uint32_t *)(cfg + 4) = 9500;
	*(uint16_t *)(cfg + 8) = 0x0800;
	rc = ioctl(fd, TG_IOC_SET_PORT, cfg);
	printf("SET_PORT2_RC=%d errno=%d\n", rc, rc ? errno : 0);

	/* streaming round trip: start all CPUs, run 3 s, stop */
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
	ncpu = *(uint32_t *)ctr;
	for (i = 0; i < ncpu && 8 + i * 16 + 16 <= sizeof(ctr); i++) {
		pkts += *(uint64_t *)(ctr + 8 + i * 16);
		bytes += *(uint64_t *)(ctr + 16 + i * 16);
	}
	printf("GET_COUNTERS_RC=%d NCPU=%u PKTS=%llu BYTES=%llu\n", rc, ncpu,
	       (unsigned long long)pkts, (unsigned long long)bytes);

	memset(st, 0, sizeof(st));
	rc = ioctl(fd, TG_IOC_GET_STATS, st);
	printf("GET_STATS_RC=%d ST_PKTS=%llu ST_BYTES=%llu\n", rc,
	       (unsigned long long)*(uint64_t *)(st + 0),
	       (unsigned long long)*(uint64_t *)(st + 8));

	close(fd);
	printf("TGQ-END\n");
	return 0;
}
