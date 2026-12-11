/* XG040G-ROSCOMPAT-4631 ABI probe: exercise the roscompat /dev/flash ioctl
 * family with the official 7.26beta7 return semantics.  Build:
 *   aarch64-openwrt-linux-musl-gcc -static -O2 -o flashabi_test flashabi_test.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/ioctl.h>

static int fd;

static void raw(const char *name, unsigned int cmd, unsigned long arg, long ret)
{
	printf("%s cmd=%#x arg=%#lx ret=%ld errno=%d\n",
	       name, cmd, arg, ret, ret < 0 ? errno : 0);
}

static void noarg(const char *name, unsigned int cmd)
{
	long r;

	errno = 0;
	r = ioctl(fd, cmd, 0);
	raw(name, cmd, 0, r);
}

int main(void)
{
	unsigned char buf[128];
	long r;

	fd = open("/dev/flash", O_RDONLY);
	if (fd < 0) {
		perror("open /dev/flash");
		return 2;
	}
	printf("BEGIN flashabi_test\n");

	/* Boot #83 family: caldata id / validity / soft setting 0x0f. */
	noarg("caldata_id_4631", 0x4631);
	noarg("caldata_valid_4639_id0", 0x4639);
	errno = 0;
	r = ioctl(fd, 0x4639, 0x31);
	raw("caldata_valid_4639_id49", 0x4639, 0x31, r);
	noarg("soft_0f_4624", 0x4624);
	noarg("soft_03_4623", 0x4623);
	noarg("soft_16_462e", 0x462e);
	noarg("soft_17_462f", 0x462f);
	noarg("hard_13_460a", 0x460a);
	noarg("hard_1b_4627", 0x4627);
	noarg("hw_options_462b", 0x462b);

	/* libumsg getLockInfo(): expects a returned length or negative. */
	memset(buf, 0xaa, sizeof(buf));
	errno = 0;
	r = ioctl(fd, 0x4638, buf);
	raw("lock_info_4638", 0x4638, (unsigned long)buf, r);

	/* libumsg getBaseMAC()/getBoardSerialNumber() path. */
	memset(buf, 0xaa, 6);
	errno = 0;
	r = ioctl(fd, 0x8006463d, buf);
	raw("base_mac_8006463d", 0x8006463d, (unsigned long)buf, r);
	printf("base_mac_bytes=%02x:%02x:%02x:%02x:%02x:%02x\n",
	       buf[0], buf[1], buf[2], buf[3], buf[4], buf[5]);

	memset(buf, 0, 20);
	errno = 0;
	r = ioctl(fd, 0x8014460d, buf);
	raw("hwinfo_8014460d", 0x8014460d, (unsigned long)buf, r);

	memset(buf, 0xaa, 32);
	errno = 0;
	r = ioctl(fd, 0x80204605, buf);
	raw("boardname_80204605", 0x80204605, (unsigned long)buf, r);
	printf("boardname=%s\n", buf);

	errno = 0;
	r = ioctl(fd, 0x80044604, buf);
	raw("hwid_80044604", 0x80044604, (unsigned long)buf, r);
	printf("hwid=%02x%02x%02x%02x\n", buf[3], buf[2], buf[1], buf[0]);

	printf("END flashabi_test\n");
	close(fd);
	return 0;
}
