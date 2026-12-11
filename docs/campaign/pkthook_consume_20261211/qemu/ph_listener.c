/* NETLINK 27 listener for packet_hook UDP taps: group1 RoMON, group2 MNDP,
 * group3 DHCP. Each group gets its own socket; counts and dports are printed. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <time.h>
#include <sys/socket.h>
#include <sys/select.h>
#include <sys/time.h>
#include <linux/netlink.h>
#include <arpa/inet.h>

static int open_group(int g)
{
    int fd = socket(AF_NETLINK, SOCK_RAW, 27);
    struct sockaddr_nl sa;
    if (fd < 0) { perror("socket"); exit(1); }
    memset(&sa, 0, sizeof(sa));
    sa.nl_family = AF_NETLINK;
    sa.nl_groups = 1u << (g - 1);
    if (bind(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) {
        perror("bind"); exit(1);
    }
    return fd;
}

int main(int argc, char **argv)
{
    int secs = argc > 1 ? atoi(argv[1]) : 10;
    int fds[3], cnt[4] = {0};
    int dports[4][8]; int nd[4] = {0};
    char buf[4096];
    memset(dports, 0, sizeof(dports));
    for (int i = 0; i < 3; i++) fds[i] = open_group(i + 1);
    printf("LISTENER_READY secs=%d\n", secs); fflush(stdout);
    time_t end = time(NULL) + secs;
    while (time(NULL) < end) {
        for (int i = 0; i < 3; i++) {
            
            struct timespec ts = {0, 200000000};
            /* use select to avoid poll header */
            fd_set rf; FD_ZERO(&rf); FD_SET(fds[i], &rf);
            struct timeval tv = {0, 200000};
            if (select(fds[i] + 1, &rf, NULL, NULL, &tv) > 0) {
                int n = recv(fds[i], buf, sizeof(buf), MSG_DONTWAIT);
                if (n > 8) {
                    int g = i + 1;
                    cnt[g]++;
                    unsigned char *f = (unsigned char *)buf + 8;
                    int fl = n - 8;
                    if (fl >= 34 && f[12] == 0x08 && f[13] == 0x00) {
                        int ihl = (f[14] & 0xf) * 4;
                        if (fl >= 14 + ihl + 4 && f[14 + 9] == 17) {
                            int dp = (f[14 + ihl + 2] << 8) | f[14 + ihl + 3];
                            if (nd[g] < 8) dports[g][nd[g]++] = dp;
                        }
                    }
                }
            }
        }
    }
    printf("RESULT G1=%d G2=%d G3=%d\n", cnt[1], cnt[2], cnt[3]);
    for (int g = 1; g <= 3; g++) {
        printf("DPORTS G%d:", g);
        for (int i = 0; i < nd[g]; i++) printf(" %d", dports[g][i]);
        printf("\n");
    }
    return 0;
}
