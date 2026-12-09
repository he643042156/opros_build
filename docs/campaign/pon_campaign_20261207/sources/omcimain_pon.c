// SPDX-License-Identifier: GPL-2.0
/*
 * omcimain_pon - RouterOS PON package userland provider for XG-040G-MD.
 *
 * The official 7.26beta7 /nova/bin/net PonTrex client (REA: FUN_00041dd0
 * creation, FUN_000e352c Proc engine, FUN_000e9228 OMCI config,
 * FUN_000e7a60 check_ready, FUN_000e7b10/FUN_000e7c48/FUN_000e7d20 queries)
 * runs /pckg/pon/nova/bin/omcimain with no argv and then speaks a text
 * "Proc" protocol over 127.0.0.1:3097 (0xc19):
 *
 *   server -> ">"            (prompt)
 *   client -> "<command>\n"
 *   server -> "<reply>> "    (reply followed by the next prompt)
 *
 * Commands observed from official net:
 *   misc check_ready                 reply must contain "is_omci_ready=<0|1>"
 *   mib attr set <me> <blk> <attr> <value>
 *   mib attr get <me> <blk> <attr>
 *   mib me <me> <attr> <n>           (Max_frame_size scan for olt-max-mtu)
 *   info omcimsg_count               (OMCI message counters)
 *
 * This provider replaces the W10-A stub.  It implements the same official
 * contract and bridges the ONU registration parameters to the PONWRT
 * kernel state:
 *   - sysfs  /sys/class/net/eth5/xpon/serial_number
 *   - debugfs presence /sys/kernel/debug/airoha-xpon-eth5/*
 *   - airoha-pond liveness via /var/run/airoha-pond.line0.sock
 * Configuration is mirrored to /ram/omci-bridge.conf (RAM-only).
 *
 * QEMU mock hooks (test only): /ram/pon-mock/omci_ready forces the ready
 * value, /ram/pon-mock/absent forces "not ready", /ram/pon-mock/serial_number
 * receives the bridged serial when the real sysfs path is absent.
 *
 * Honest no-OLT policy: is_omci_ready is 1 only when the xpon binding and
 * the airoha-pond OMCI stack are both present; without an OLT the value is
 * 0 so official net does not fabricate sync/online state.  Status and
 * olt-max-mtu remain owned by official net's PonTrex monitor.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <signal.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>

#define PROC_PORT 3097

static int logfd = -1;
static unsigned int log_lines;

static void logline(const char *s)
{
    if (logfd >= 0) {
        (void)write(logfd, s, strlen(s));
    }
}

static void logmsg(const char *fmt, ...)
{
    char out[1024];
    va_list ap;
    int n;
    int kfd;

    va_start(ap, fmt);
    n = vsnprintf(out, sizeof(out), fmt, ap);
    va_end(ap);
    if (n <= 0) {
        return;
    }
    if (n > (int)sizeof(out) - 2) {
        n = (int)sizeof(out) - 2;
    }
    out[n++] = '\n';
    if (logfd >= 0) {
        (void)write(logfd, out, n);
    }
    /* The W10-A stub logged every poll to /dev/kmsg and flooded the
     * serial console; keep kmsg useful but rate limited. */
    log_lines++;
    if (log_lines <= 30 || (log_lines % 200) == 0) {
        kfd = open("/dev/kmsg", O_WRONLY | O_CLOEXEC);
        if (kfd >= 0) {
            (void)write(kfd, out, n);
            close(kfd);
        }
    }
}

/* ---- bridged state ---------------------------------------------------- */
static char g_vendor[16] = "MKTK";
static char g_serial[24] = "00123456";
static char g_sw[24] = "v7.99";
static char g_hw[24] = "v1.1";
static char g_equip[48] = "XG-040G-MD";
static char g_loid[64] = "";
static char g_loidpwd[32] = "";
static unsigned int g_omcc = 0xB1;

static int file_first(const char *path, char *out, size_t osz)
{
    int fd = open(path, 0);
    ssize_t n;

    out[0] = 0;
    if (fd < 0) {
        return -1;
    }
    n = read(fd, out, osz - 1);
    close(fd);
    if (n <= 0) {
        out[0] = 0;
        return -1;
    }
    out[n] = 0;
    {
        char *p = strchr(out, '\n');
        if (p) {
            *p = 0;
        }
    }
    return 0;
}

static int file_exists(const char *path)
{
    return access(path, 0) == 0;
}

static int unix_socket_present(const char *name)
{
    char buf[8192];
    int fd = open("/proc/net/unix", 0);
    ssize_t n;
    int found = 0;

    if (fd < 0) {
        return file_exists(name);
    }
    n = read(fd, buf, sizeof(buf) - 1);
    close(fd);
    if (n <= 0) {
        return 0;
    }
    buf[n] = 0;
    if (strstr(buf, name)) {
        found = 1;
    }
    return found;
}

static int omci_ready(void)
{
    char v[16];

    if (file_first("/ram/pon-mock/omci_ready", v, sizeof(v)) == 0) {
        return v[0] == '1';
    }
    if (file_exists("/ram/pon-mock/absent")) {
        return 0;
    }
    if (!file_exists("/sys/class/net/eth5/xpon")) {
        return 0;
    }
    if (unix_socket_present("airoha-pond.line0.sock")) {
        return 1;
    }
    return 0;
}

static void bridge_write(const char *path, const char *val)
{
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);

    if (fd < 0) {
        return;
    }
    (void)write(fd, val, strlen(val));
    (void)write(fd, "\n", 1);
    close(fd);
}

static void hexenc(const char *in, char *out, size_t osz)
{
    static const char hx[] = "0123456789abcdef";
    size_t o = 0;

    while (*in && o + 2 < osz) {
        unsigned char c = (unsigned char)*in++;
        out[o++] = hx[c >> 4];
        out[o++] = hx[c & 15];
    }
    out[o] = 0;
}

/* Write the bridged registration identity to the kernel (board) or to the
 * QEMU mock file when the real sysfs path is absent. */
static void bridge_apply(void)
{
    char serial[40];
    char hexv[32];
    char conf[512];
    int n;

    hexenc(g_vendor, hexv, sizeof(hexv));
    n = snprintf(serial, sizeof(serial), "%s%s", hexv, g_serial);
    if (n <= 0) {
        return;
    }
    if (file_exists("/sys/class/net/eth5/xpon/serial_number")) {
        bridge_write("/sys/class/net/eth5/xpon/serial_number", serial);
    } else if (file_exists("/ram/pon-mock")) {
        bridge_write("/ram/pon-mock/serial_number", serial);
    }
    n = snprintf(conf, sizeof(conf),
                 "vendor_id=%s\nserial_number=%s\nsw_version=%s\n"
                 "hw_version=%s\nequipment_id=%s\nloid=%s\n"
                 "loid_password=%s\nomcc_version=0x%x\nactive_serial=%s\n",
                 g_vendor, g_serial, g_sw, g_hw, g_equip, g_loid,
                 g_loidpwd, g_omcc, serial);
    if (n > 0) {
        bridge_write("/ram/omci-bridge.conf", conf);
    }
}

/* Parse "mib attr set <me> <blk> <attr> <rest>".  Returns 1 on success. */
static int parse_set(const char *line, int *me, int *attr, char *val,
                     size_t vsz)
{
    const char *p = strstr(line, "mib attr set ");
    int a, b;

    if (!p) {
        return 0;
    }
    p += 13;
    b = 0;
    if (sscanf(p, "%d %d %d%n", me, &a, attr, &b) < 3) {
        return 0;
    }
    p += b;
    while (*p == ' ') {
        p++;
    }
    snprintf(val, vsz, "%s", p);
    return 1;
}

static void handle_set(const char *line)
{
    int me = -1, attr = -1;
    char val[128];

    if (!parse_set(line, &me, &attr, val, sizeof(val))) {
        return;
    }
    logmsg("bridge: set me=%d attr=%d value=\"%s\"", me, attr, val);
    if (me == 7 && attr == 1 && val[0]) {
        snprintf(g_sw, sizeof(g_sw), "%s", val);
    } else if (me == 256 && attr == 1 && val[0]) {
        /* Vendor ID arrives as 0x<hex>; keep the textual vendor. */
        const char *q = val;
        size_t o = 0;

        if (q[0] == '0' && (q[1] == 'x' || q[1] == 'X')) {
            q += 2;
        }
        while (*q && o + 1 < sizeof(g_vendor)) {
            g_vendor[o++] = *q++;
        }
        g_vendor[o] = 0;
    } else if (me == 256 && attr == 2 && val[0]) {
        snprintf(g_hw, sizeof(g_hw), "%s", val);
    } else if (me == 256 && attr == 3 && val[0]) {
        /* REA net FUN_000e9228: "mib attr set 256 0 3 %s,0x%s" with the
         * vendor id first and the serial-number hex after "0x". */
        char *comma = strchr(val, ',');

        if (comma) {
            char *sp = comma + 1;
            *comma = 0;
            if (sp[0] == '0' && (sp[1] == 'x' || sp[1] == 'X')) {
                sp += 2;
            }
            snprintf(g_vendor, sizeof(g_vendor), "%s", val);
            snprintf(g_serial, sizeof(g_serial), "%s", sp);
        } else {
            snprintf(g_serial, sizeof(g_serial), "%s", val);
        }
    } else if (me == 256 && attr == 10 && val[0]) {
        snprintf(g_loid, sizeof(g_loid), "%s", val);
    } else if (me == 256 && attr == 11 && val[0]) {
        snprintf(g_loidpwd, sizeof(g_loidpwd), "%s", val);
    } else if (me == 257 && attr == 1 && val[0]) {
        snprintf(g_equip, sizeof(g_equip), "%s", val);
    } else if (me == 257 && attr == 2 && val[0]) {
        g_omcc = (unsigned int)strtoul(val, 0, 0);
    }
    bridge_apply();
}

/* "mib attr get <me> <blk> <attr>" replies.  Formats follow the official
 * net parser expectations captured by the W10-A stub prototype. */
static void handle_get(const char *line, char *reply, size_t rsz)
{
    const char *p = strstr(line, "mib attr get ");
    int me, blk, attr;
    char hexs[64], hexv[32];

    reply[0] = 0;
    if (!p) {
        snprintf(reply, rsz, "ok\n");
        return;
    }
    p += 13;
    if (sscanf(p, "%d %d %d", &me, &blk, &attr) != 3) {
        snprintf(reply, rsz, "ok\n");
        return;
    }
    if (me == 7 && attr == 1) {
        hexenc(g_sw, hexs, sizeof(hexs));
        snprintf(reply, rsz, "%s %s\n", g_sw, hexs);
    } else if (me == 256 && attr == 1) {
        hexenc(g_vendor, hexv, sizeof(hexv));
        snprintf(reply, rsz, "0x%s %s\n", hexv, hexv);
    } else if (me == 256 && attr == 2) {
        hexenc(g_hw, hexs, sizeof(hexs));
        snprintf(reply, rsz, "%s %s\n", g_hw, hexs);
    } else if (me == 256 && attr == 3) {
        char both[40];

        snprintf(both, sizeof(both), "%s%s", g_vendor, g_serial);
        hexenc(both, hexs, sizeof(hexs));
        hexenc(g_vendor, hexv, sizeof(hexv));
        snprintf(reply, rsz, "%s %s %s%s\n", both, hexs, hexv, g_serial);
    } else if (me == 257 && attr == 1) {
        hexenc(g_equip, hexs, sizeof(hexs));
        snprintf(reply, rsz, "%s %s\n", g_equip, hexs);
    } else if (me == 257 && attr == 2) {
        snprintf(reply, rsz, "0x%x\n", g_omcc);
    } else if (me == 2 && attr == 1) {
        snprintf(reply, rsz, "0x02\n");
    } else if (me == 256 && attr == 10) {
        snprintf(reply, rsz, "%s\n", g_loid);
    } else if (me == 256 && attr == 11) {
        snprintf(reply, rsz, "%s\n", g_loidpwd);
    } else {
        snprintf(reply, rsz, "ok\n");
    }
    logmsg("bridge: get me=%d attr=%d -> %s", me, attr, reply);
}

static void handle(int c)
{
    char buf[4096];
    size_t used = 0;
    ssize_t n;

    logmsg("client connected");
    (void)write(c, "> ", 2);
    for (;;) {
        n = read(c, buf + used, sizeof(buf) - used - 1);
        if (n < 0) {
            if (errno == EINTR) {
                continue;
            }
            break;
        }
        if (n == 0) {
            break;
        }
        used += (size_t)n;
        while (memchr(buf, '\n', used)) {
            char *nl = memchr(buf, '\n', used);
            size_t len = (size_t)(nl - buf);
            char line[1024];
            char reply[1536];
            int rn = 0;

            if (len >= sizeof(line)) {
                len = sizeof(line) - 1;
            }
            memcpy(line, buf, len);
            line[len] = 0;
            while (len && (line[len - 1] == '\r' || line[len - 1] == ' ')) {
                line[--len] = 0;
            }
            logmsg("cmd \"%s\"", line);
            if (strstr(line, "misc check_ready")) {
                rn = snprintf(reply, sizeof(reply), "is_omci_ready=%d\n",
                              omci_ready());
            } else if (strstr(line, "mib attr set ")) {
                handle_set(line);
                rn = snprintf(reply, sizeof(reply), "ok\n");
            } else if (strstr(line, "mib attr get ")) {
                handle_get(line, reply, sizeof(reply));
                rn = (int)strlen(reply);
            } else if (strstr(line, "info omcimsg_count")) {
                /* No OLT -> no OMCI message exchange.  Official net parses
                 * "0x..(N)" lines; an empty counter line is honest. */
                rn = snprintf(reply, sizeof(reply), "omcimsg_count=0\n");
            } else if (strstr(line, "mib me ")) {
                /* Max_frame_size is OLT-reported; absent without an OLT. */
                rn = snprintf(reply, sizeof(reply), "ok\n");
            } else {
                rn = snprintf(reply, sizeof(reply), "ok\n");
            }
            if (rn > 0) {
                (void)write(c, reply, rn);
            }
            (void)write(c, "> ", 2);
            memmove(buf, nl + 1, used - (size_t)(nl + 1 - buf));
            used -= (size_t)(nl + 1 - buf);
        }
    }
    close(c);
}

int main(int argc, char **argv)
{
    int ls, one = 1;
    struct sockaddr_in sa;

    (void)argc;
    (void)argv;
    signal(SIGPIPE, SIG_IGN);
    logfd = open("/ram/omcimain.log",
                 O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0644);
    logmsg("start pid=%d (official Proc contract; xpon bridge)", (int)getpid());

    ls = socket(AF_INET, SOCK_STREAM, 0);
    if (ls < 0) {
        return 1;
    }
    setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    memset(&sa, 0, sizeof(sa));
    sa.sin_family = AF_INET;
    sa.sin_port = htons(PROC_PORT);
    sa.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(ls, (struct sockaddr *)&sa, sizeof(sa)) < 0) {
        logmsg("bind 3097 failed: %s", strerror(errno));
        return 1;
    }
    if (listen(ls, 8) < 0) {
        return 1;
    }
    logmsg("listening on 127.0.0.1:3097");
    for (;;) {
        int c = accept(ls, NULL, NULL);

        if (c < 0) {
            if (errno == EINTR) {
                continue;
            }
            usleep(100000);
            continue;
        }
        if (fork() == 0) {
            close(ls);
            handle(c);
            _exit(0);
        }
        close(c);
    }
    return 0;
}
