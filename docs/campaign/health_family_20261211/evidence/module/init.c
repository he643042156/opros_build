// SPDX-License-Identifier: GPL-2.0
/*
 * Minimal init for ledgroup.ko QEMU validation.
 * Mounts /proc,/sys,/dev, loads /ledgroup.ko, then exercises the official
 * LED-group contract: group0..3 class devices, groupX.0..7 triggers, and the
 * brightness -> trigger-slot bar graph fan-out.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <linux/reboot.h>

static int failures;

static void check(int cond, const char *what)
{
	if (cond) {
		printf("PASS: %s\n", what);
	} else {
		printf("FAIL: %s\n", what);
		failures++;
	}
}

static int read_all(const char *path, char *buf, size_t len)
{
	int fd = open(path, O_RDONLY);
	ssize_t n;

	if (fd < 0)
		return -1;
	n = read(fd, buf, len - 1);
	close(fd);
	if (n < 0)
		return -1;
	buf[n] = 0;
	return (int)n;
}

static int write_str(const char *path, const char *s)
{
	int fd = open(path, O_WRONLY);
	ssize_t n;

	if (fd < 0)
		return -1;
	n = write(fd, s, strlen(s));
	close(fd);
	return n == (ssize_t)strlen(s) ? 0 : -1;
}

static int read_int(const char *path)
{
	char buf[64];

	if (read_all(path, buf, sizeof(buf)) < 0)
		return -999999;
	return atoi(buf);
}

int main(void)
{
	char buf[4096];
	char path[128];
	char kernel[128];
	int i, fd, rc;

	mkdir("/proc", 0755);
	mkdir("/sys", 0755);
	mkdir("/dev", 0755);
	mkdir("/tmp", 0777);
	mount("proc", "/proc", "proc", 0, NULL);
	mount("sysfs", "/sys", "sysfs", 0, NULL);
	mount("devtmpfs", "/dev", "devtmpfs", 0, NULL);

	read_all("/proc/sys/kernel/osrelease", kernel, sizeof(kernel));
	printf("HEALTH-QEMU: kernel=%s\n", kernel);

	fd = open("/ledgroup.ko", O_RDONLY | O_CLOEXEC);
	if (fd < 0) {
		printf("FAIL: open ledgroup.ko errno=%d\n", errno);
		goto out;
	}
	rc = syscall(SYS_finit_module, fd, "", 0);
	close(fd);
	if (rc) {
		printf("FAIL: finit_module errno=%d (%s)\n", errno, strerror(errno));
		goto out;
	}
	printf("PASS: finit_module ledgroup.ko\n");

	for (i = 0; i < 4; i++) {
		snprintf(path, sizeof(path), "/sys/class/leds/group%d", i);
		check(access(path, F_OK) == 0, path);
	}

	rc = read_all("/sys/class/leds/group0/trigger", buf, sizeof(buf));
	check(rc > 0, "read group0/trigger");
	if (rc > 0) {
		for (i = 0; i < 8; i++) {
			char name[32];

			snprintf(name, sizeof(name), "group0.%d", i);
			check(strstr(buf, name) != NULL, name);
		}
	}

	/* Attach trigger slot group0.0 to group1 and group0.1 to group2. */
	check(write_str("/sys/class/leds/group1/trigger", "group0.0") == 0,
	      "attach group0.0 -> group1");
	check(write_str("/sys/class/leds/group2/trigger", "group0.1") == 0,
	      "attach group0.1 -> group2");

	/* One attached slot: any brightness >= 1 lights it. */
	check(write_str("/sys/class/leds/group0/brightness", "200") == 0,
	      "write group0 brightness=200");
	check(read_int("/sys/class/leds/group1/brightness") == 255,
	      "group1 brightness==255 (slot 0 on)");

	/* Two slots: threshold0=0, threshold1=127. 100 -> only slot 0. */
	check(write_str("/sys/class/leds/group0/brightness", "100") == 0,
	      "write group0 brightness=100");
	check(read_int("/sys/class/leds/group1/brightness") == 255,
	      "bar: slot0 on at 100");
	check(read_int("/sys/class/leds/group2/brightness") == 0,
	      "bar: slot1 off at 100");

	/* 200 -> both slots on. */
	check(write_str("/sys/class/leds/group0/brightness", "200") == 0,
	      "write group0 brightness=200 (2 slots)");
	check(read_int("/sys/class/leds/group1/brightness") == 255,
	      "bar: slot0 on at 200");
	check(read_int("/sys/class/leds/group2/brightness") == 255,
	      "bar: slot1 on at 200");

	/* 0 -> both off. */
	check(write_str("/sys/class/leds/group0/brightness", "0") == 0,
	      "write group0 brightness=0");
	check(read_int("/sys/class/leds/group1/brightness") == 0,
	      "bar: slot0 off at 0");
	check(read_int("/sys/class/leds/group2/brightness") == 0,
	      "bar: slot1 off at 0");

	/* Cleanup path: unload removes all classdevs, reload recreates them. */
	rc = syscall(SYS_delete_module, "ledgroup", 0);
	check(rc == 0, "delete_module ledgroup");
	check(access("/sys/class/leds/group0", F_OK) != 0,
	      "group0 removed after unload");

	fd = open("/ledgroup.ko", O_RDONLY | O_CLOEXEC);
	if (fd >= 0) {
		rc = syscall(SYS_finit_module, fd, "", 0);
		close(fd);
		check(rc == 0 && access("/sys/class/leds/group0", F_OK) == 0,
		      "reload ledgroup");
	} else {
		check(0, "reopen ledgroup.ko");
	}

out:
	printf("HEALTH-QEMU: %s (%d failures)\n",
	       failures ? "RESULT=FAIL" : "RESULT=PASS", failures);
	fflush(stdout);
	sync();
	reboot(LINUX_REBOOT_CMD_POWER_OFF);
	for (;;)
		pause();
}
