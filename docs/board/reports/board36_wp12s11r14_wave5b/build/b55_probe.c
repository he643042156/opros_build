/* Boot #55 Wave 5-B board-side instrumentation (RAM-only, static aarch64).
 *
 *  mk       <tapname>            create persistent TAP (IFF_TAP|IFF_NO_PI)
 *  tsend    <tapname> <hex>      write one raw Ethernet frame into TAP fd
 *  tfsend   <tapname> <file>     write raw frame bytes from file into TAP fd
 *  send     <ifname> <hex>       AF_PACKET SOCK_RAW send (one frame)
 *  framesend <ifname> <file>     AF_PACKET send raw bytes from file
 *  cap      <ifname> <secs> <out> capture AF_PACKET frames (both directions)
 *
 * Capture format, one line per frame:
 *   T <monotonic-sec>.<usec> IF <ifname> P <pkttype> LEN <len> HEX <hex>
 * pkttype: 0 HOST, 1 BROADCAST, 2 MULTICAST, 3 OTHERHOST, 4 OUTGOING.
 */
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/if_ether.h>
#include <linux/if_packet.h>
#include <linux/if_tun.h>
#include <net/if.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

static int hexval(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int parse_hex(const char *s, unsigned char *out, size_t max) {
    size_t n = 0;
    int hi = -1;
    for (const char *p = s; *p; p++) {
        int v = hexval(*p);
        if (v < 0) continue;
        if (hi < 0) { hi = v; }
        else {
            if (n >= max) return -1;
            out[n++] = (unsigned char)((hi << 4) | v);
            hi = -1;
        }
    }
    return (int)n;
}

static int tap_open(const char *name) {
    struct ifreq ifr;
    int fd = open("/dev/net/tun", O_RDWR);
    if (fd < 0) { perror("open /dev/net/tun"); return -1; }
    memset(&ifr, 0, sizeof(ifr));
    ifr.ifr_flags = IFF_TAP | IFF_NO_PI;
    strncpy(ifr.ifr_name, name, IFNAMSIZ - 1);
    if (ioctl(fd, TUNSETIFF, &ifr) < 0) {
        perror("TUNSETIFF"); close(fd); return -1;
    }
    return fd;
}

static int tap_mk(const char *name) {
    int fd = tap_open(name);
    if (fd < 0) return 1;
    if (ioctl(fd, TUNSETPERSIST, 1) < 0) { perror("TUNSETPERSIST"); close(fd); return 1; }
    printf("TAP_OK %s\n", name);
    close(fd);
    return 0;
}

static int tap_write(const char *name, const unsigned char *buf, size_t len) {
    int fd = tap_open(name);
    if (fd < 0) return 1;
    ssize_t n = write(fd, buf, len);
    if (n < 0) { perror("tap write"); close(fd); return 1; }
    printf("TAP_WROTE %zd\n", n);
    close(fd);
    return 0;
}

static int pkt_socket(const char *ifname, int promisc) {
    int fd = socket(AF_PACKET, SOCK_RAW, htons(ETH_P_ALL));
    if (fd < 0) { perror("socket AF_PACKET"); return -1; }
    struct sockaddr_ll sll;
    memset(&sll, 0, sizeof(sll));
    sll.sll_family = AF_PACKET;
    sll.sll_protocol = htons(ETH_P_ALL);
    sll.sll_ifindex = (int)if_nametoindex(ifname);
    if (sll.sll_ifindex == 0) {
        fprintf(stderr, "no such iface %s\n", ifname);
        close(fd); return -1;
    }
    if (bind(fd, (struct sockaddr *)&sll, sizeof(sll)) < 0) {
        perror("bind"); close(fd); return -1;
    }
    if (promisc) {
        struct packet_mreq mr;
        memset(&mr, 0, sizeof(mr));
        mr.mr_ifindex = sll.sll_ifindex;
        mr.mr_type = PACKET_MR_PROMISC;
        setsockopt(fd, SOL_PACKET, PACKET_ADD_MEMBERSHIP, &mr, sizeof(mr));
    }
    return fd;
}

static int pkt_send(const char *ifname, const unsigned char *buf, size_t len) {
    int fd = pkt_socket(ifname, 0);
    if (fd < 0) return 1;
    struct sockaddr_ll sll;
    memset(&sll, 0, sizeof(sll));
    sll.sll_family = AF_PACKET;
    sll.sll_ifindex = (int)if_nametoindex(ifname);
    sll.sll_halen = 6;
    memcpy(sll.sll_addr, buf, 6);
    ssize_t n = sendto(fd, buf, len, 0, (struct sockaddr *)&sll, sizeof(sll));
    if (n < 0) { perror("sendto"); close(fd); return 1; }
    printf("PKT_SENT %zd\n", n);
    close(fd);
    return 0;
}

static int read_file(const char *path, unsigned char *buf, size_t max) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); return -1; }
    size_t n = fread(buf, 1, max, f);
    fclose(f);
    return (int)n;
}

static const char *ptype_name(int t) {
    switch (t) {
    case PACKET_HOST: return "HOST";
    case PACKET_BROADCAST: return "BROADCAST";
    case PACKET_MULTICAST: return "MULTICAST";
    case PACKET_OTHERHOST: return "OTHERHOST";
    case PACKET_OUTGOING: return "OUTGOING";
    default: return "?";
    }
}

static double mono_now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}

static int tap_hold(const char *name, double secs) {
    int fd = tap_open(name);
    if (fd < 0) return 1;
    struct timespec ts;
    ts.tv_sec = (time_t)secs;
    ts.tv_nsec = (long)((secs - (double)ts.tv_sec) * 1e9);
    nanosleep(&ts, NULL);
    close(fd);
    printf("HOLD_DONE %.3f\n", secs);
    return 0;
}

static int tap_cap(const char *name, double secs, const char *out) {
    int fd = tap_open(name);
    if (fd < 0) return 1;
    FILE *f = fopen(out, "w");
    if (!f) { perror(out); close(fd); return 1; }
    double end = mono_now() + secs;
    unsigned char buf[65536];
    int count = 0;
    while (mono_now() < end) {
        struct pollfd pfd;
        pfd.fd = fd; pfd.events = POLLIN;
        int pr = poll(&pfd, 1, 200);
        if (pr <= 0) continue;
        ssize_t n = read(fd, buf, sizeof(buf));
        if (n <= 0) continue;
        fprintf(f, "TAP T %.6f LEN %zd HEX ", mono_now(), n);
        for (ssize_t i = 0; i < n; i++) fprintf(f, "%02x", buf[i]);
        fprintf(f, "\n");
        count++;
    }
    fprintf(f, "TAPCAP_DONE %d\n", count);
    fclose(f);
    close(fd);
    printf("TAPCAP_DONE %d\n", count);
    return 0;
}

/* script <tap> <out> <secs> <scriptfile>
 * script file lines: "SLEEP <ms>" or "SEND <hex>".  The process attaches the
 * TAP (carrier on), fires frames at the scheduled offsets, and logs every
 * frame delivered to userspace. */
struct sc_event { long at_ms; int len; unsigned char data[65536]; };

static int tap_script(const char *name, const char *out, double secs,
                      const char *script) {
    static struct sc_event ev[128];
    int nev = 0;
    long t = 0;
    FILE *sf = fopen(script, "r");
    if (!sf) { perror(script); return 1; }
    char line[150000];
    while (fgets(line, sizeof(line), sf)) {
        char *p = line;
        while (*p == ' ' || *p == '\t') p++;
        if (*p == '#' || *p == '\n' || *p == 0) continue;
        if (!strncmp(p, "SLEEP", 5)) { t += atol(p + 5); continue; }
        if (!strncmp(p, "SEND", 4)) {
            char *h = p + 4;
            while (*h == ' ' || *h == '\t') h++;
            char *nl = strpbrk(h, "\r\n");
            if (nl) *nl = 0;
            if (nev >= 128) break;
            int n = parse_hex(h, ev[nev].data, sizeof(ev[nev].data));
            if (n <= 0) continue;
            ev[nev].len = n;
            ev[nev].at_ms = t;
            nev++;
            continue;
        }
    }
    fclose(sf);
    int fd = tap_open(name);
    if (fd < 0) return 1;
    FILE *f = fopen(out, "w");
    if (!f) { perror(out); close(fd); return 1; }
    double start = mono_now();
    double end = start + secs;
    int next = 0, count = 0;
    unsigned char buf[65536];
    for (;;) {
        double now = mono_now();
        if (now >= end) break;
        while (next < nev && (now - start) * 1000.0 >= ev[next].at_ms) {
            ssize_t n = write(fd, ev[next].data, (size_t)ev[next].len);
            printf("TAP_WROTE %zd AT %ld\n", n, ev[next].at_ms);
            fflush(stdout);
            next++;
        }
        int wait_ms = 100;
        if (next < nev) {
            long rem = ev[next].at_ms - (long)((now - start) * 1000.0);
            if (rem >= 0 && rem < wait_ms) wait_ms = (int)rem;
        }
        struct pollfd pfd;
        pfd.fd = fd; pfd.events = POLLIN;
        int pr = poll(&pfd, 1, wait_ms);
        if (pr <= 0) continue;
        ssize_t n = read(fd, buf, sizeof(buf));
        if (n <= 0) continue;
        fprintf(f, "TAP T %.6f LEN %zd HEX ", mono_now(), n);
        for (ssize_t i = 0; i < n; i++) fprintf(f, "%02x", buf[i]);
        fprintf(f, "\n");
        count++;
    }
    /* fire any events still due at the boundary */
    while (next < nev && (mono_now() - start) * 1000.0 >= ev[next].at_ms) {
        ssize_t n = write(fd, ev[next].data, (size_t)ev[next].len);
        printf("TAP_WROTE %zd AT %ld\n", n, ev[next].at_ms);
        next++;
    }
    fprintf(f, "TAPRUN_DONE %d\n", count);
    fclose(f);
    close(fd);
    printf("TAPRUN_DONE %d\n", count);
    return 0;
}

/* One-process TAP fixture: attach (carrier on), wait pre_ms, optionally
 * write one frame, then read frames delivered to userspace for secs. */
static int tap_run(const char *name, const char *out, double secs,
                   int pre_ms, const unsigned char *frame, size_t flen) {
    int fd = tap_open(name);
    if (fd < 0) return 1;
    if (pre_ms > 0) {
        struct timespec ts;
        ts.tv_sec = pre_ms / 1000;
        ts.tv_nsec = (long)(pre_ms % 1000) * 1000000L;
        nanosleep(&ts, NULL);
    }
    FILE *f = fopen(out, "w");
    if (!f) { perror(out); close(fd); return 1; }
    if (flen) {
        ssize_t n = write(fd, frame, flen);
        if (n < 0) { perror("tap write"); fclose(f); close(fd); return 1; }
        printf("TAP_WROTE %zd\n", n);
        fflush(stdout);
    }
    double end = mono_now() + secs;
    unsigned char buf[65536];
    int count = 0;
    while (mono_now() < end) {
        struct pollfd pfd;
        pfd.fd = fd; pfd.events = POLLIN;
        int pr = poll(&pfd, 1, 200);
        if (pr <= 0) continue;
        ssize_t n = read(fd, buf, sizeof(buf));
        if (n <= 0) continue;
        fprintf(f, "TAP T %.6f LEN %zd HEX ", mono_now(), n);
        for (ssize_t i = 0; i < n; i++) fprintf(f, "%02x", buf[i]);
        fprintf(f, "\n");
        count++;
    }
    fprintf(f, "TAPRUN_DONE %d\n", count);
    fclose(f);
    close(fd);
    printf("TAPRUN_DONE %d\n", count);
    return 0;
}

static int cap(const char *ifname, double secs, const char *out) {
    int fd = pkt_socket(ifname, 1);
    if (fd < 0) return 1;
    FILE *f = fopen(out, "w");
    if (!f) { perror(out); close(fd); return 1; }
    double end = mono_now() + secs;
    unsigned char buf[65536];
    int count = 0;
    while (mono_now() < end) {
        struct pollfd pfd;
        pfd.fd = fd; pfd.events = POLLIN;
        int pr = poll(&pfd, 1, 200);
        if (pr <= 0) continue;
        struct sockaddr_ll sll;
        socklen_t sl = sizeof(sll);
        ssize_t n = recvfrom(fd, buf, sizeof(buf), 0, (struct sockaddr *)&sll, &sl);
        if (n <= 0) continue;
        fprintf(f, "T %.6f IF %s P %s LEN %zd HEX ", mono_now(), ifname,
                ptype_name(sll.sll_pkttype), n);
        for (ssize_t i = 0; i < n; i++) fprintf(f, "%02x", buf[i]);
        fprintf(f, "\n");
        count++;
    }
    fprintf(f, "CAP_DONE %d\n", count);
    fclose(f);
    close(fd);
    printf("CAP_DONE %d\n", count);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s mk|tsend|tfsend|send|framesend|cap ...\n", argv[0]);
        return 2;
    }
    const char *cmd = argv[1];
    unsigned char buf[65536];
    if (!strcmp(cmd, "mk")) return tap_mk(argv[2]);
    if (!strcmp(cmd, "hold")) {
        if (argc < 4) return 2;
        return tap_hold(argv[2], atof(argv[3]));
    }
    if (!strcmp(cmd, "script")) {
        if (argc < 6) return 2;
        return tap_script(argv[2], argv[3], atof(argv[4]), argv[5]);
    }
    if (!strcmp(cmd, "run")) {
        /* run <tap> <out> <secs> <pre_ms> <hex|-> */
        if (argc < 7) return 2;
        unsigned char fr[65536];
        int fn = 0;
        if (strcmp(argv[6], "-")) {
            fn = parse_hex(argv[6], fr, sizeof(fr));
            if (fn <= 0) return 2;
        }
        return tap_run(argv[2], argv[3], atof(argv[4]), atoi(argv[5]),
                       fn ? fr : NULL, (size_t)fn);
    }
    if (!strcmp(cmd, "tapcap")) {
        if (argc < 5) return 2;
        return tap_cap(argv[2], atof(argv[3]), argv[4]);
    }
    if (!strcmp(cmd, "tsend")) {
        if (argc < 4) return 2;
        int n = parse_hex(argv[3], buf, sizeof(buf));
        if (n <= 0) return 2;
        return tap_write(argv[2], buf, (size_t)n);
    }
    if (!strcmp(cmd, "tfsend")) {
        if (argc < 4) return 2;
        int n = read_file(argv[3], buf, sizeof(buf));
        if (n <= 0) return 2;
        return tap_write(argv[2], buf, (size_t)n);
    }
    if (!strcmp(cmd, "send")) {
        if (argc < 4) return 2;
        int n = parse_hex(argv[3], buf, sizeof(buf));
        if (n <= 0) return 2;
        return pkt_send(argv[2], buf, (size_t)n);
    }
    if (!strcmp(cmd, "framesend")) {
        if (argc < 4) return 2;
        int n = read_file(argv[3], buf, sizeof(buf));
        if (n <= 0) return 2;
        return pkt_send(argv[2], buf, (size_t)n);
    }
    if (!strcmp(cmd, "cap")) {
        if (argc < 5) return 2;
        return cap(argv[2], atof(argv[3]), argv[4]);
    }
    fprintf(stderr, "unknown command %s\n", cmd);
    return 2;
}
