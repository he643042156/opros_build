#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
int main(int argc, char **argv) {
    const char *group = argc > 1 ? argv[1] : "239.50.13.1";
    int hold = argc > 2 ? atoi(argv[2]) : 20;
    int s = socket(AF_INET, SOCK_DGRAM, 0);
    if (s < 0) { perror("socket"); return 1; }
    struct in_addr ifa; inet_aton("192.168.50.112", &ifa);
    setsockopt(s, IPPROTO_IP, IP_MULTICAST_IF, &ifa, sizeof(ifa));
    struct ip_mreq m;
    inet_aton(group, &m.imr_multiaddr);
    m.imr_interface = ifa;
    if (setsockopt(s, IPPROTO_IP, IP_ADD_MEMBERSHIP, &m, sizeof(m)) < 0) { perror("join"); return 1; }
    printf("JOINED %s hold=%ds\n", group, hold); fflush(stdout);
    sleep(hold);
    if (setsockopt(s, IPPROTO_IP, IP_DROP_MEMBERSHIP, &m, sizeof(m)) < 0) { perror("leave"); return 1; }
    printf("LEFT %s\n", group); fflush(stdout);
    close(s);
    return 0;
}
