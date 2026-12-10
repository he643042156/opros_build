// SPDX-License-Identifier: GPL-2.0
/*
 * f1test_init.c - static aarch64 initramfs /init for the F1 QEMU harness.
 *
 * Loads /f1test_module.ko (dummy netdev with F2-parity fixed 10G/full
 * settings), then drives ETHTOOL_GLINKSETTINGS exactly like the official
 * RouterOS net binary does (single call, link_mode_masks_nwords = 3,
 * 0x54-byte v5.6.3 buffer) and like a modern ethtool does (handshake 0 ->
 * -4, then nwords = 4, 0x60-byte buffer).
 *
 * Kernel #151 (F1) must accept the 5.6 dialect; kernel #150 (negative
 * control) must show the zeroed base + nwords = -4 signature.  The modern
 * path must be identical on both.
 */
#include <errno.h>
#include <fcntl.h>
#include <net/if.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <sys/utsname.h>
#include <unistd.h>

#ifndef SIOCETHTOOL
#define SIOCETHTOOL 0x8946
#endif
#define ETHTOOL_GLINKSETTINGS 0x0000004c

#define LINUX_REBOOT_MAGIC1 0xfee1dead
#define LINUX_REBOOT_MAGIC2 672274793
#define LINUX_REBOOT_CMD_POWER_OFF 0x4321fedc

struct ks_base {
	uint32_t cmd;
	uint32_t speed;
	uint8_t duplex;
	uint8_t port;
	uint8_t phy_address;
	uint8_t autoneg;
	uint8_t mdio_support;
	uint8_t eth_tp_mdix;
	uint8_t eth_tp_mdix_ctrl;
	int8_t nwords;
	uint8_t transceiver;
	uint8_t master_slave_cfg;
	uint8_t master_slave_state;
	uint8_t rate_matching;
	uint32_t reserved[7];
};

#define BUF_SZ 0x80
#define OFF_MASKS 0x30

static int failures;
static int fd = -1;
static struct ifreq ifr;

static void logline(const char *fmt, ...)
{
	va_list ap;

	va_start(ap, fmt);
	vprintf(fmt, ap);
	va_end(ap);
	putchar('\n');
	fflush(stdout);
}

static void hexdump(const char *tag, const uint8_t *p, int n)
{
	char line[3 * 16 + 8];
	int i, j;

	for (i = 0; i < n; i += 16) {
		int off = 0;
		for (j = 0; j < 16 && i + j < n; j++)
			off += sprintf(line + off, "%02x", p[i + j]);
		logline("F1TEST HEX %s %02x %s", tag, i, line);
	}
}

static int ks_ioctl(uint8_t *buf)
{
	memset(&ifr, 0, sizeof(ifr));
	strncpy(ifr.ifr_name, "f1test0", IFNAMSIZ - 1);
	ifr.ifr_data = (void *)buf;
	return ioctl(fd, SIOCETHTOOL, &ifr);
}

static void check(int cond, const char *what)
{
	if (!cond) {
		logline("F1TEST FAILCHECK %s", what);
		failures++;
	}
}

static void poweroff(void)
{
	sync();
	syscall(__NR_reboot, LINUX_REBOOT_MAGIC1, LINUX_REBOOT_MAGIC2,
		LINUX_REBOOT_CMD_POWER_OFF, NULL);
	for (;;)
		pause();
}

int main(void)
{
	struct utsname u;
	uint8_t buf[BUF_SZ];
	struct ks_base *b = (struct ks_base *)buf;
	uint32_t *m = (uint32_t *)(buf + OFF_MASKS);
	int ret, new_kernel = 0, i, sentinel_ok;
	int lfd, len;
	uint8_t *mod;
	long fsize;

	setvbuf(stdout, NULL, _IONBF, 0);
	memset(&u, 0, sizeof(u));
	if (uname(&u) < 0) {
		strcpy(u.release, "unknown");
		strcpy(u.version, "unknown");
	}
	new_kernel = strstr(u.version, "#151") != NULL;
	logline("F1TEST START kernel=%s version=%s expected=%s", u.release,
		u.version, new_kernel ? "NEW-#151" : "OLD-negative-control");

	lfd = open("/f1test_module.ko", O_RDONLY);
	if (lfd < 0) {
		logline("F1TEST RESULT FAIL cannot-open-module errno=%d", errno);
		poweroff();
	}
	fsize = lseek(lfd, 0, SEEK_END);
	if (fsize <= 0)
		fsize = 8 * 1024 * 1024;
	lseek(lfd, 0, SEEK_SET);
	mod = malloc(fsize);
	len = read(lfd, mod, fsize);
	close(lfd);
	if (len <= 0) {
		logline("F1TEST RESULT FAIL cannot-read-module errno=%d", errno);
		poweroff();
	}
	ret = syscall(__NR_init_module, mod, (unsigned long)len, "");
	logline("F1TEST module load ret=%d errno=%d size=%d", ret, errno, len);
	free(mod);

	fd = socket(AF_INET, SOCK_DGRAM, 0);
	if (fd < 0) {
		logline("F1TEST RESULT FAIL socket errno=%d", errno);
		poweroff();
	}

	/* ---- (1) v5.6.3 dialect: single call, nwords = 3, 0x54 buffer ---- */
	memset(buf, 0xaa, sizeof(buf));
	b->cmd = ETHTOOL_GLINKSETTINGS;
	b->nwords = 3;
	ret = ks_ioctl(buf);
	logline("F1TEST compat ret=%d errno=%d nwords=%d cmd=0x%x speed=%u "
		"duplex=%u port=%u autoneg=%u sup0=0x%08x sup2=0x%08x "
		"adv0=0x%08x lp0=0x%08x",
		ret, errno, b->nwords, b->cmd, b->speed, b->duplex, b->port,
		b->autoneg, m[0], m[2], m[3], m[6]);
	hexdump("compat", buf, 0x60);
	sentinel_ok = 1;
	for (i = 0x54; i < BUF_SZ; i++)
		if (buf[i] != 0xaa)
			sentinel_ok = 0;
	logline("F1TEST compat sentinel_0x54=%s", sentinel_ok ? "OK" : "DIRTY");

	if (new_kernel) {
		check(ret == 0, "compat-ioctl-ret");
		check(b->nwords == 3, "compat-nwords-3");
		check(b->cmd == ETHTOOL_GLINKSETTINGS, "compat-cmd");
		check(b->speed == 10000, "compat-speed-10000");
		check(b->duplex == 1, "compat-duplex-full");
		check(b->autoneg == 0, "compat-autoneg-off");
		check(b->port == 2, "compat-port-mii");
		check(m[0] & (1u << 12), "compat-supported-bit12");
		check(!(m[2] & (1u << 10)), "compat-bit74-masked");
		check(m[2] == 0, "compat-sup2-zero");
		check(m[3] & (1u << 5), "compat-advertising-bit5");
		check(m[6] & (1u << 12), "compat-lp-bit12");
		check(sentinel_ok, "compat-sentinel");
	} else {
		/* Pre-patch signature: zeroed base, nwords = -4, masks untouched */
		check(ret == 0, "old-ioctl-ret");
		check(b->nwords == -4, "old-nwords-negative-4");
		check(b->cmd == ETHTOOL_GLINKSETTINGS, "old-cmd");
		check(b->speed == 0, "old-speed-zero");
		check(b->duplex == 0, "old-duplex-zero");
		check(sentinel_ok, "old-sentinel");
	}
	/* F2-parity fixed settings visible through this dialect */
	logline("F1TEST F2SEM dialect=5.6 speed=%u duplex=%u autoneg=%u port=%u",
		b->speed, b->duplex, b->autoneg, b->port);

	/* ---- (2) modern handshake: nwords = 0 -> negative required words ---- */
	memset(buf, 0xaa, sizeof(buf));
	b->cmd = ETHTOOL_GLINKSETTINGS;
	b->nwords = 0;
	ret = ks_ioctl(buf);
	logline("F1TEST modern_handshake ret=%d errno=%d nwords=%d speed=%u",
		ret, errno, b->nwords, b->speed);
	check(ret == 0, "handshake-ret");
	check(b->nwords == -4, "handshake-nwords-negative-4");
	check(b->speed == 0, "handshake-speed-zero");

	/* ---- (3) modern 4-word dialect: 0x60 buffer ---- */
	memset(buf, 0xaa, sizeof(buf));
	b->cmd = ETHTOOL_GLINKSETTINGS;
	b->nwords = 4;
	ret = ks_ioctl(buf);
	logline("F1TEST modern ret=%d errno=%d nwords=%d cmd=0x%x speed=%u "
		"duplex=%u port=%u autoneg=%u sup0=0x%08x sup2=0x%08x "
		"adv0=0x%08x lp0=0x%08x",
		ret, errno, b->nwords, b->cmd, b->speed, b->duplex, b->port,
		b->autoneg, m[0], m[2], m[4], m[8]);
	sentinel_ok = 1;
	for (i = 0x60; i < BUF_SZ; i++)
		if (buf[i] != 0xaa)
			sentinel_ok = 0;
	logline("F1TEST modern sentinel_0x60=%s", sentinel_ok ? "OK" : "DIRTY");
	check(ret == 0, "modern-ioctl-ret");
	check(b->nwords == 4, "modern-nwords-4");
	check(b->cmd == ETHTOOL_GLINKSETTINGS, "modern-cmd");
	check(b->speed == 10000, "modern-speed-10000");
	check(b->duplex == 1, "modern-duplex-full");
	check(m[0] & (1u << 12), "modern-supported-bit12");
	check(m[2] & (1u << 10), "modern-bit74-present");
	check(m[4] & (1u << 5), "modern-advertising-bit5");
	check(m[8] & (1u << 12), "modern-lp-bit12");
	check(sentinel_ok, "modern-sentinel");

	if (failures) {
		logline("F1TEST RESULT FAIL count=%d kernel=%s", failures,
			u.release);
		poweroff();
	}
	if (new_kernel)
		logline("F1TEST RESULT PASS new-kernel-5.6-dialect-accepted modern-unchanged");
	else
		logline("F1TEST RESULT PASS old-kernel-zeroed-base-reproduced modern-unchanged");
	poweroff();
	return 0;
}
