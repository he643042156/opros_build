// SPDX-License-Identifier: GPL-2.0
/*
 * pon-launch - Phase B PON userspace bootstrap for the XG-040G-MD
 * RouterOS compat root.
 *
 * Runs inside chroot("/ros") from ros.bg, after compat_init has loaded the
 * airoha-pon-* modules at the 45 s PON slot.  Responsibilities (design
 * §2.3.4(e) / WP-B7):
 *
 *   1. wait until airoha-xpon has bound eth5 and registered omci0;
 *   2. materialise /ram/pon.conf (authoritative, tmpfs) from the overlay
 *      template /pon/pon.conf when it does not exist yet, then expose it at
 *      /etc/config/pon (the path airoha-pond hardcodes);
 *   3. apply mode + identity through ponctl while eth5 is still down, so
 *      xpon latches them into the first activation epoch;
 *   4. bring up eth5 and omci0 (plus oam0 for EPON-family modes) with
 *      SIOCSIFFLAGS - no external "ip" dependency;
 *   5. fork airoha-pond for line0 and, best effort, record ponctl/pondctl
 *      status into /ram/pon-selftest.log and /dev/kmsg.
 *
 * Static musl binary: the chroot shell is an option-bundle symlink and must
 * not be required for PON bring-up.  No credentials are embedded; the lab
 * identity used below is the user-approved non-vendor value.
 */
#include <errno.h>
#include <fcntl.h>
#include <net/if.h>
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define TEMPLATE_PATH	"/pon/pon.conf"
#define RUNTIME_PATH	"/ram/pon.conf"
#define UCI_PATH	"/etc/config/pon"
#define SELFTEST_PATH	"/ram/pon-selftest.log"
#define PONCTL		"/usr/sbin/ponctl"
#define PONDCTL		"/usr/bin/pondctl"
#define POND		"/usr/sbin/airoha-pond"

#define WAIT_SECONDS	120

static int logfd = -1;

static void logmsg(const char *fmt, ...)
{
	char buf[1024];
	char kmsg[1100];
	va_list ap;
	int n;

	va_start(ap, fmt);
	n = vsnprintf(buf, sizeof(buf), fmt, ap);
	va_end(ap);
	if (n < 0)
		return;

	if (logfd >= 0) {
		dprintf(logfd, "%s\n", buf);
		fsync(logfd);
	}
	snprintf(kmsg, sizeof(kmsg), "pon-launch: %s\n", buf);
	{
		int fd = open("/dev/kmsg", O_WRONLY | O_CLOEXEC);

		if (fd >= 0) {
			(void)write(fd, kmsg, strlen(kmsg));
			close(fd);
		}
	}
}

static int file_exists(const char *path)
{
	return access(path, F_OK) == 0;
}

/* Run argv capturing stdout+stderr into out; returns wait status or -1. */
static int run_capture(char *const argv[], char *out, size_t outlen)
{
	int pipefd[2];
	pid_t pid;
	size_t used = 0;
	int status;

	if (out && outlen)
		out[0] = '\0';
	if (pipe(pipefd) < 0)
		return -1;

	pid = fork();
	if (pid < 0) {
		close(pipefd[0]);
		close(pipefd[1]);
		return -1;
	}
	if (pid == 0) {
		(void)dup2(pipefd[1], STDOUT_FILENO);
		(void)dup2(pipefd[1], STDERR_FILENO);
		close(pipefd[0]);
		close(pipefd[1]);
		execv(argv[0], argv);
		_exit(127);
	}

	close(pipefd[1]);
	while (out && used + 1 < outlen) {
		ssize_t n = read(pipefd[0], out + used, outlen - 1 - used);

		if (n <= 0)
			break;
		used += (size_t)n;
	}
	if (out)
		out[used] = '\0';
	close(pipefd[0]);
	if (waitpid(pid, &status, 0) < 0)
		return -1;
	return status;
}

static void trim(char *s)
{
	char *end;

	while (*s == ' ' || *s == '\t' || *s == '\r' || *s == '\n')
		memmove(s, s + 1, strlen(s));
	end = s + strlen(s);
	while (end > s && (end[-1] == ' ' || end[-1] == '\t' ||
			   end[-1] == '\r' || end[-1] == '\n'))
		*--end = '\0';
}

/* Extract "option <key> '<value>'" from the xpon 'line0' section. */
static int config_get(const char *path, const char *key, char *out, size_t n)
{
	FILE *f = fopen(path, "re");
	char line[512];
	int in_line0 = 0;

	out[0] = '\0';
	if (!f)
		return -1;

	while (fgets(line, sizeof(line), f)) {
		char *p = line;

		trim(p);
		if (!strncmp(p, "config ", 7)) {
			char *name = strchr(p, '\'');

			if (!name)
				name = strchr(p, '"');
			in_line0 = name && !strncmp(name + 1, "line0", 5);
			continue;
		}
		if (!in_line0 || strncmp(p, "option ", 7))
			continue;
		p += 7;
		if (strncmp(p, key, strlen(key)))
			continue;
		p += strlen(key);
		if (*p != ' ' && *p != '\t')
			continue;
		trim(p);
		if (*p == '\'' || *p == '"') {
			char quote = *p++;
			char *end = strrchr(p, quote);

			if (end)
				*end = '\0';
		}
		snprintf(out, n, "%s", p);
		fclose(f);
		return 0;
	}

	fclose(f);
	return -1;
}

static int set_if_up(const char *name)
{
	struct ifreq ifr;
	int fd, ret;

	fd = socket(AF_INET, SOCK_DGRAM, 0);
	if (fd < 0)
		return -1;
	memset(&ifr, 0, sizeof(ifr));
	snprintf(ifr.ifr_name, sizeof(ifr.ifr_name), "%s", name);
	if (ioctl(fd, SIOCGIFFLAGS, &ifr) < 0) {
		close(fd);
		return -1;
	}
	ifr.ifr_flags |= IFF_UP;
	ret = ioctl(fd, SIOCSIFFLAGS, &ifr);
	close(fd);
	return ret;
}

static void log_status(const char *tag, char *const argv[])
{
	char out[4096];
	int status = run_capture(argv, out, sizeof(out));

	logmsg("%s status=%d", tag, status);
	if (logfd >= 0 && out[0])
		dprintf(logfd, "----- %s -----\n%s\n", tag, out);
}

int main(void)
{
	char mode[64] = "xgpon";
	char serial[128] = "";
	char registration[256] = "";
	char *mode_argv[] = { PONCTL, "--device", "eth5", "mode", "set",
			      mode, NULL };
	char *id_argv[] = { PONCTL, "--device", "eth5", "identity", "set",
			    "--serial", serial, "--registration-id",
			    registration, NULL };
	int waited = 0, ret;

	logfd = open(SELFTEST_PATH, O_WRONLY | O_CREAT | O_TRUNC, 0600);
	logmsg("starting (template %s, runtime %s)", TEMPLATE_PATH,
	       RUNTIME_PATH);

	/* Wait for the kernel PON objects: eth5 xpon sysfs + omci0. */
	while (waited < WAIT_SECONDS) {
		if (file_exists("/sys/class/net/eth5/xpon/serial_number") &&
		    file_exists("/sys/class/net/omci0"))
			break;
		sleep(1);
		waited++;
	}
	if (waited >= WAIT_SECONDS) {
		logmsg("timeout after %ds: eth5 xpon/omci0 absent; no kernel PON backend, not starting airoha-pond",
		       WAIT_SECONDS);
		return 1;
	}
	logmsg("kernel PON objects present after %ds", waited);

	if (!file_exists("/dev/urandom"))
		logmsg("warning: /dev/urandom absent; OMCI enhanced security may fail");

	/* Seed /ram/pon.conf from the overlay template on first boot. */
	if (!file_exists(RUNTIME_PATH)) {
		FILE *in = fopen(TEMPLATE_PATH, "re");
		FILE *dst;

		if (!in) {
			logmsg("warning: template %s missing; using built-in defaults",
			       TEMPLATE_PATH);
		} else {
			char buf[4096];
			size_t n;

			dst = fopen(RUNTIME_PATH, "we");
			if (!dst) {
				logmsg("error: cannot create %s: %s",
				       RUNTIME_PATH, strerror(errno));
				fclose(in);
				return 1;
			}
			while ((n = fread(buf, 1, sizeof(buf), in)) > 0)
				(void)fwrite(buf, 1, n, dst);
			fclose(in);
			fclose(dst);
			(void)chmod(RUNTIME_PATH, 0600);
			logmsg("seeded %s from %s", RUNTIME_PATH,
			       TEMPLATE_PATH);
		}
	}

	/* Materialise the UCI path airoha-pond reads, from the runtime copy. */
	(void)mkdir("/etc", 0755);
	(void)mkdir("/etc/config", 0755);
	{
		FILE *in = fopen(RUNTIME_PATH, "re");
		FILE *dst;

		if (in) {
			char buf[4096];
			size_t n;

			dst = fopen(UCI_PATH, "we");
			if (dst) {
				while ((n = fread(buf, 1, sizeof(buf), in)) > 0)
					(void)fwrite(buf, 1, n, dst);
				fclose(dst);
				(void)chmod(UCI_PATH, 0600);
				logmsg("materialised %s", UCI_PATH);
			} else {
				logmsg("error: cannot write %s: %s", UCI_PATH,
				       strerror(errno));
			}
			fclose(in);
		} else {
			logmsg("warning: %s missing; airoha-pond will use defaults",
			       RUNTIME_PATH);
		}
	}

	(void)config_get(RUNTIME_PATH, "mode", mode, sizeof(mode));
	(void)config_get(RUNTIME_PATH, "serial_number", serial,
			 sizeof(serial));
	(void)config_get(RUNTIME_PATH, "registration_id", registration,
			 sizeof(registration));
	if (!mode[0])
		snprintf(mode, sizeof(mode), "xgpon");
	if (!serial[0])
		snprintf(serial, sizeof(serial), "4C41420000000001");
	if (!registration[0])
		snprintf(registration, sizeof(registration), "default");
	logmsg("config: mode=%s serial=%s registration_id=%s", mode, serial,
	       registration);

	/* Configure the line before the first ndo_open latches the epoch. */
	if (file_exists(PONCTL)) {
		log_status("ponctl-mode", mode_argv);
		log_status("ponctl-identity", id_argv);
	} else {
		logmsg("warning: %s missing; cannot apply mode/identity",
		       PONCTL);
	}

	/* Bring the interfaces up (design order: eth5, omci0, oam0 for EPON). */
	ret = set_if_up("eth5");
	logmsg("eth5 up: %s", ret ? strerror(errno) : "ok");
	ret = set_if_up("omci0");
	logmsg("omci0 up: %s", ret ? strerror(errno) : "ok");
	if (strstr(mode, "epon")) {
		ret = set_if_up("oam0");
		logmsg("oam0 up: %s", ret ? strerror(errno) : "ok");
	}

	/* Best-effort honest state snapshot (no OLT => LOS / wait state). */
	if (file_exists(PONCTL)) {
		char *st_argv[] = { PONCTL, "status", "--json", NULL };

		log_status("ponctl-status", st_argv);
	}

	/* Start the protocol agent.  It reads /etc/config/pon. */
	if (file_exists(POND)) {
		pid_t pid = fork();

		if (pid == 0) {
			(void)setsid();
			execl(POND, "airoha-pond", "--line", "line0",
			      (char *)NULL);
			_exit(127);
		} else if (pid > 0) {
			logmsg("airoha-pond started pid=%d", (int)pid);
			sleep(2);
			if (file_exists(PONDCTL)) {
				char *pd_argv[] = { PONDCTL, "status",
						    "--line", "line0", NULL };

				log_status("pondctl-status", pd_argv);
			}
		} else {
			logmsg("error: fork airoha-pond: %s", strerror(errno));
		}
	} else {
		logmsg("warning: %s missing; PON protocol agent not started",
		       POND);
	}

	logmsg("done");
	return 0;
}
