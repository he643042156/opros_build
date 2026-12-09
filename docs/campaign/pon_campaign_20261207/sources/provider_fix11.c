/*
 * RouterOS nova provider for the native PON console menu and WinBox page.
 *
 * The loader/mproxy PRinf/HDinf patch maps program id 0x6b to /nova/bin/pon.
 * The package database menu /interface/pon (24 local string properties,
 * field ids 0x1f0..0x207, matching the top-level object fields) routes its
 * add/set/getall commands here (legacy 0xfe0100.. ids are still accepted):
 *   - add   cmd 0xfe0005
 *   - set   cmd 0xfe0003 / 0xfe0018
 *   - print cmd 0xfe0004
 *
 * The provider avoids RouterOS C++ headers: the exported C++ ABI is called
 * through asm-labeled symbols and the official nv::Handler vtable is copied
 * at runtime with only handle/handleCmd replaced.
 *
 * Configuration is stored in /etc/config/pon (or the QEMU mock path) and is
 * pushed directly to the airoha-xpon driver:
 *   - line mode: generic netlink family "xpon", SET_LINE
 *   - identity:  /sys/class/net/eth5/xpon/{serial_number,registration_id}
 * No ponctl/ros-pon/init script is executed at runtime.
 */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;

#define PON_PROGRAM_ID 0x6c
/* W14-A: one fixed object id shared by the AMap registration (cmdAddObj
 * 0xfe0006, top-level 0xfe0001) and the getall reply object (0xfe0001).
 * Official AMap::cmdAddObj (libubox 0x185c8) allocates a fresh id when
 * 0xfe0001 is absent; the client AMapMirror::notifyObj (libumsg 0x57a28)
 * keys objects only by 0xfe0001, so an allocated id != the getall id shows
 * as an extra row per registration.  mproxy's AMap id range is [1,
 * 0xffffffff] (AMap::AMap call site mproxy 0x1c35c: r3=1, stack=0xffffffff),
 * so id 0 is invalid; 0x40000108 is a stable program-tagged id far above
 * the sequential allocator. */
#define PON_OBJECT_ID 0x40000108u
#define SIGALRM 14

extern void *malloc(u32);
extern void free(void *);
extern int open(const char *, int, ...);
extern int read(int, void *, u32);
extern int write(int, const void *, u32);
extern int close(int);
extern int snprintf(char *, u32, const char *, ...);
extern u32 strlen(const char *);
extern char *strchr(const char *, int);
extern void *popen(const char *, const char *);
extern int pclose(void *);
extern char *fgets(char *, int, void *);
extern int atoi(const char *);
extern long atol(const char *);
extern int strcmp(const char *, const char *);
extern int strncmp(const char *, const char *, u32);
extern char *strstr(const char *, const char *);
extern int rename(const char *, const char *);
extern int time(int *);
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern int socket(int, int, int);
extern int bind(int, const void *, u32);
extern int sendto(int, const void *, u32, int, const void *, u32);
extern int recv(int, void *, u32, int);
extern int kill(int, int);
extern int setsockopt(int, int, int, const void *, u32);
extern void *memset(void *, int, u32);

/* RouterOS C++ ABI (7.23.8). */
extern void HandlerC1(void *) __asm__("_ZN2nv7HandlerC1Ev");
extern void LooperC2(void *, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32)
    __asm__("_ZN2nv6LooperC2Ejjjjjjjjjjjjjjjjjjjjjjjjjjj");
extern void LooperAddHandler(void *, u32, void *)
    __asm__("_ZN2nv6Looper10addHandlerEjPNS_7HandlerE");
extern void LooperRun(void *) __asm__("_ZN2nv6Looper3runEv");
extern int LooperHasHandler(void *, u32)
    __asm__("_ZN2nv6Looper10hasHandlerEj");
extern u32 handler_vtable[] __asm__("_ZTVN2nv7HandlerE");
extern void MessageC1(void *) __asm__("_ZN2nv7messageC1Ev");
extern void MessageD1(void *) __asm__("_ZN2nv7messageD1Ev");
extern void MsgInsertU32(void *, u32, u32)
    __asm__("_ZN2nv7message6insertINS_6u32_idEEERS0_T_NS_8IdTraitsIS4_E8set_typeE");
extern void MsgAppendU32Array(void *, u32, u32)
    __asm__("_ZN2nv7message6appendINS_12u32_array_idEEEvT_NS_8IdTraitsIS3_E13elem_set_typeE");
extern void MsgInsertMessageId(void *, u32, const void *)
    __asm__("_ZN2nv7message6insertINS_10message_idEEERS0_T_NS_8IdTraitsIS4_E8set_typeE");
extern void StringCtor(void *, const char *, u32)
    __asm__("_ZN6stringC1EPKcj");
extern void StringFree(void *) __asm__("_ZN6string7freeptrEv");
extern void MsgInsertStringId(void *, u32, const void *)
    __asm__("_ZN2nv7message6insertINS_9string_idEEERS0_T_NS_8IdTraitsIS4_E8set_typeE");
extern void MsgInsertMessageArray(void *, u32, const void *)
    __asm__("_ZN2nv7message6insertINS_16message_array_idEEERS0_T_NS_8IdTraitsIS4_E8set_typeE");
extern void MsgGetArr(void *, const void *, u32)
    __asm__("_ZNK2nv7message3getINS_12u32_array_idEEENS_8IdTraitsIT_E4typeES4_");
extern void MsgInsertU32Array(void *, u32, const void *)
    __asm__("_ZN2nv7message6insertINS_12u32_array_idEEERS0_T_NS_8IdTraitsIS4_E8set_typeE");
extern int GetRequestID(const void *, u32 *)
    __asm__("_ZN2nv12getRequestIDERKNS_7messageEPj");
extern void SetRequestID(void *, u32)
    __asm__("_ZN2nv12setRequestIDERNS_7messageEj");
extern void SetType(void *, u32)
    __asm__("_ZN2nv7setTypeERNS_7messageEj");
extern void MessageFlatten(const void *, void *)
    __asm__("_ZNK2nv7message7flattenER6vectorIhE");
extern int HandlerSendMessage(void *, void *)
    __asm__("_ZN2nv7Handler11sendMessageERNS_7messageE");
extern void HandlerReplyError(void *, const void *, u32, const void *)
    __asm__("_ZN2nv7Handler10replyErrorERKNS_7messageEjRK6string");
extern void LooperDispatch(void *, void *)
    __asm__("_ZN2nv6Looper15dispatchMessageERNS_7messageE");
extern void HandlerHandle(void *, void *)
    __asm__("_ZN2nv7Handler6handleERNS_7messageE");
extern int MsgHasU32(const void *, u32)
    __asm__("_ZNK2nv7message3hasINS_6u32_idEEEbT_");
extern u32 MsgGetU32(const void *, u32)
    __asm__("_ZNK2nv7message3getINS_6u32_idEEENS_8IdTraitsIT_E4typeES4_");
extern void MsgInsertBool(void *, u32, u32)
    __asm__("_ZN2nv7message6insertINS_7bool_idEEERS0_T_NS_8IdTraitsIS4_E8set_typeE");

/* W10-C startup-ordering support: the provider starts at ~16 s but the
 * airoha-xpon objects only appear after the 45 s insmodpon delay (~57 s on
 * Boot #61 hardware).  Acquire PON state lazily and from a periodic timer. */
extern int access(const char *, int);
extern void (*signal(int, void (*)(int)))(int);
extern unsigned int alarm(unsigned int);
extern int time(int *);

static int logfd = -1;

static void logmsg(const char *s)
{
    if (logfd >= 0) {
        write(logfd, s, strlen(s));
    } else {
        write(2, s, strlen(s));
    }
}

static void logkv(const char *a, u32 v)
{
    char b[160];
    int n = snprintf(b, sizeof(b), "%s0x%x\n", a, v);
    if (n > 0) {
        write(logfd >= 0 ? logfd : 2, b, (u32)n);
    }
}

static void zero(void *p, u32 n);
static void pon_refresh(const char *why);

/* ---- PON UCI config model (same keys as LuCI /etc/config/pon) ---- */
#define CFG_MAX 80
struct cfg_ent {
    char sec[24];
    char key[32];
    char val[128];
};
static struct cfg_ent cfgs[CFG_MAX];
static int cfgs_n;
static char cfg_buf[16384];
static char cfg_path[64];

static char *skip_sp(char *p)
{
    while (*p == ' ' || *p == '\t') {
        p++;
    }
    return p;
}

static int word_is(char *p, const char *w)
{
    u32 n = strlen(w);

    return strncmp(p, w, n) == 0 && (p[n] == 0 || p[n] == ' ' ||
                                     p[n] == '\t' || p[n] == '\'');
}

/* Copy a UCI token, removing ' or " quotes and \\ / \" escapes. */
static void copy_value(char *dst, u32 dsz, char *src)
{
    u32 o = 0;
    char q = 0;

    src = skip_sp(src);
    if (*src == '\'' || *src == '"') {
        q = *src++;
    }
    while (*src && o + 1 < dsz) {
        if (q) {
            if (*src == q) {
                break;
            }
        } else if (*src == ' ' || *src == '\t') {
            break;
        }
        if (*src == '\\' && src[1]) {
            src++;
        }
        dst[o++] = *src++;
    }
    dst[o] = 0;
}

static void cfg_load(void)
{
    static const char *cands[] = {
        "/ram/pon.conf",
        "/etc/config/pon",
        0
    };
    int fd = -1, n, i;
    char *p;
    char cur[24] = "";

    cfgs_n = 0;
    if (cfg_path[0]) {
        fd = open(cfg_path, 0);
    }
    for (i = 0; fd < 0 && cands[i]; i++) {
        fd = open(cands[i], 0);
        if (fd >= 0) {
            u32 k;

            for (k = 0; cands[i][k] && k + 1 < sizeof(cfg_path); k++) {
                cfg_path[k] = cands[i][k];
            }
            cfg_path[k] = 0;
            break;
        }
    }
    if (!cfg_path[0]) {
        /* Fresh OpenWrt tree: the config does not exist yet.  Choose the
         * writable real path so the first WinBox set can create it. */
        const char *def = "/ram/pon.conf";
        u32 k;

        for (k = 0; def[k] && k + 1 < sizeof(cfg_path); k++) {
            cfg_path[k] = def[k];
        }
        cfg_path[k] = 0;
        return;
    }
    if (fd < 0) {
        return;
    }
    n = read(fd, cfg_buf, sizeof(cfg_buf) - 1);
    close(fd);
    if (n <= 0) {
        return;
    }
    cfg_buf[n] = 0;

    p = cfg_buf;
    while (*p && cfgs_n < CFG_MAX) {
        char *e = p;
        char *s;

        while (*e && *e != '\n') {
            e++;
        }
        if (*e == '\n') {
            *e++ = 0;
        }
        s = skip_sp(p);
        if (word_is(s, "config")) {
            s = skip_sp(s + 6);
            while (*s && *s != ' ' && *s != '\t') {
                s++;
            }
            s = skip_sp(s);
            copy_value(cur, sizeof(cur), s);
        } else if (word_is(s, "option") && cur[0]) {
            struct cfg_ent *ce = &cfgs[cfgs_n];
            char *tok;

            s = skip_sp(s + 6);
            tok = s;
            while (*s && *s != ' ' && *s != '\t') {
                s++;
            }
            if (*s) {
                *s++ = 0;
            }
            if (strlen(tok) < sizeof(ce->key)) {
                u32 k;

                for (k = 0; tok[k] && k + 1 < sizeof(ce->key); k++) {
                    ce->key[k] = tok[k];
                }
                ce->key[k] = 0;
                for (k = 0; cur[k] && k + 1 < sizeof(ce->sec); k++) {
                    ce->sec[k] = cur[k];
                }
                ce->sec[k] = 0;
                copy_value(ce->val, sizeof(ce->val), s);
                cfgs_n++;
            }
        }
        p = e;
    }
}

static const char *cfg_get(const char *sec, const char *key)
{
    int i;

    for (i = 0; i < cfgs_n; i++) {
        if (strcmp(cfgs[i].sec, sec) == 0 && strcmp(cfgs[i].key, key) == 0) {
            return cfgs[i].val;
        }
    }
    return "";
}

static int line_config_name(char *line, char *name, u32 nsz)
{
    char *p = skip_sp(line);

    if (!word_is(p, "config")) {
        return 0;
    }
    p = skip_sp(p + 6);
    while (*p && *p != ' ' && *p != '\t') {
        p++;
    }
    p = skip_sp(p);
    copy_value(name, nsz, p);
    return 1;
}

static int line_option_key(char *line, char *key, u32 ksz)
{
    char *p = skip_sp(line);
    char *s;

    if (!word_is(p, "option")) {
        return 0;
    }
    p = skip_sp(p + 6);
    s = p;
    while (*p && *p != ' ' && *p != '\t') {
        p++;
    }
    {
        u32 n = (u32)(p - s), i;

        if (n >= ksz) {
            return 0;
        }
        for (i = 0; i < n; i++) {
            key[i] = s[i];
        }
        key[n] = 0;
    }
    return 1;
}

static void app_str(char *out, u32 *o, u32 osz, const char *s)
{
    while (*s && *o + 1 < osz) {
        out[(*o)++] = *s++;
    }
}

/* Emit a double-quoted UCI value; " and \ are escaped so printable
 * passwords containing quotes survive a config round trip. */
static void app_uci_val(char *out, u32 *o, u32 osz, const char *s)
{
    app_str(out, o, osz, "\"");
    while (*s && *o + 2 < osz) {
        if (*s == '"' || *s == '\\') {
            out[(*o)++] = '\\';
        }
        out[(*o)++] = *s++;
    }
    app_str(out, o, osz, "\"");
}

/* Rewrite one option in the UCI file, preserving all other lines. */
static int cfg_set_one(const char *sec, const char *key, const char *val)
{
    char buf[16384];
    char out[16384];
    char *lines[400];
    char name[32], k[40];
    char tmppath[80];
    const char *typ;
    u32 o = 0;
    int fd, n, nl = 0, i, secidx = -1, nextsec = -1, keyidx = -1;

    if (!cfg_path[0]) {
        return -1;
    }
    fd = open(cfg_path, 0);
    if (fd < 0) {
        n = 0;
    } else {
        n = read(fd, buf, sizeof(buf) - 1);
        close(fd);
        if (n < 0) {
            return -1;
        }
    }
    buf[n] = 0;

    {
        char *p = buf;

        while (*p && nl < 400) {
            lines[nl++] = p;
            while (*p && *p != '\n') {
                p++;
            }
            if (*p) {
                *p++ = 0;
            }
        }
    }

    for (i = 0; i < nl; i++) {
        if (line_config_name(lines[i], name, sizeof(name))) {
            if (strcmp(name, sec) == 0) {
                secidx = i;
            } else if (secidx >= 0) {
                nextsec = i;
                break;
            }
        }
    }
    if (secidx >= 0) {
        int end = nextsec >= 0 ? nextsec : nl;

        for (i = secidx + 1; i < end; i++) {
            if (line_option_key(lines[i], k, sizeof(k)) &&
                strcmp(k, key) == 0) {
                keyidx = i;
                break;
            }
        }
    }

    if (secidx < 0) {
        for (i = 0; i < nl; i++) {
            app_str(out, &o, sizeof(out), lines[i]);
            app_str(out, &o, sizeof(out), "\n");
        }
        typ = strcmp(sec, "line0_omci") == 0 ? "omci" :
              strcmp(sec, "line0_oam") == 0 ? "oam" : "xpon";
        app_str(out, &o, sizeof(out), "\nconfig ");
        app_str(out, &o, sizeof(out), typ);
        app_str(out, &o, sizeof(out), " '");
        app_str(out, &o, sizeof(out), sec);
        app_str(out, &o, sizeof(out), "'\n");
        if (typ[0] != 'x') {
            app_str(out, &o, sizeof(out), "\toption line 'line0'\n\toption device '");
            app_str(out, &o, sizeof(out), typ[0] == 'o' && typ[1] == 'm' ?
                    "omci0" : "oam0");
            app_str(out, &o, sizeof(out), "'\n");
        }
        app_str(out, &o, sizeof(out), "\toption ");
        app_str(out, &o, sizeof(out), key);
        app_str(out, &o, sizeof(out), " ");
        app_uci_val(out, &o, sizeof(out), val);
        app_str(out, &o, sizeof(out), "\n");
    } else {
        int end = nextsec >= 0 ? nextsec : nl;

        for (i = 0; i < nl; i++) {
            if (i == keyidx) {
                app_str(out, &o, sizeof(out), "\toption ");
                app_str(out, &o, sizeof(out), key);
                app_str(out, &o, sizeof(out), " ");
                app_uci_val(out, &o, sizeof(out), val);
                app_str(out, &o, sizeof(out), "\n");
            } else {
                if (i == end && keyidx < 0) {
                    app_str(out, &o, sizeof(out), "\toption ");
                    app_str(out, &o, sizeof(out), key);
                    app_str(out, &o, sizeof(out), " ");
                    app_uci_val(out, &o, sizeof(out), val);
                    app_str(out, &o, sizeof(out), "\n");
                }
                app_str(out, &o, sizeof(out), lines[i]);
                app_str(out, &o, sizeof(out), "\n");
            }
        }
        if (keyidx < 0 && end == nl) {
            app_str(out, &o, sizeof(out), "\toption ");
            app_str(out, &o, sizeof(out), key);
            app_str(out, &o, sizeof(out), " ");
            app_uci_val(out, &o, sizeof(out), val);
            app_str(out, &o, sizeof(out), "\n");
        }
    }

    {
        u32 pl = strlen(cfg_path);
        const char *sfx = ".pon.tmp";
        u32 j;

        if (pl + 8 >= sizeof(tmppath)) {
            return -1;
        }
        for (i = 0; i < (int)pl; i++) {
            tmppath[i] = cfg_path[i];
        }
        for (j = 0; sfx[j]; j++) {
            tmppath[pl + j] = sfx[j];
        }
        tmppath[pl + j] = 0;
    }
    fd = open(tmppath, 0x241, 0644); /* O_WRONLY|O_CREAT|O_TRUNC */
    if (fd < 0) {
        return -1;
    }
    if (write(fd, out, o) != (int)o) {
        close(fd);
        return -1;
    }
    close(fd);
    if (rename(tmppath, cfg_path) != 0) {
        return -1;
    }
    return 0;
}

/* 7.26beta7: insert<string_id> takes a RouterOS string object
 * (string::string(char const*, u32) from libuc++), not (ptr,len). */
static void MsgInsertStr(void *msg, u32 id, const char *s)
{
    unsigned char sbuf[8] __attribute__((aligned(4)));

    StringCtor(sbuf, s, strlen(s));
    MsgInsertStringId(msg, id, sbuf);
    StringFree(sbuf);
}

/* ---- direct kernel/pon driver control (no shell scripts) ----------------
 *
 * The airoha-xpon driver exposes line mode through the generic netlink
 * family "xpon" (cmd SET_LINE = 2, attrs IFINDEX = 1, MODE = 2) and the
 * identity through /sys/class/net/eth5/xpon/{serial_number,registration_id}.
 * This is exactly what airoha-ponctl does; the provider performs the same
 * operations natively so configuration reaches the driver without invoking
 * /usr/sbin/ponctl or ros-pon.sh.
 */
#define AF_NETLINK 16
#define SOCK_RAW 3
#define NETLINK_GENERIC 16
#define NLM_F_REQUEST 0x01
#define NLM_F_ACK 0x04
#define NLMSG_ERROR 0x02
#define GENL_ID_CTRL 0x10
#define CTRL_CMD_GETFAMILY 3
#define CTRL_ATTR_FAMILY_ID 1
#define CTRL_ATTR_FAMILY_NAME 2
#define XPON_CMD_SET_LINE 2
#define XPON_ATTR_IFINDEX 1
#define XPON_ATTR_MODE 2

struct nl_sa {
    u16 family;
    u16 pad;
    u32 pid;
    u32 groups;
};

struct nl_hdr {
    u32 len;
    u16 type;
    u16 flags;
    u32 seq;
    u32 pid;
};

struct nl_genl {
    u8 cmd;
    u8 version;
    u16 reserved;
};

static void put_attr(u8 *m, u32 *off, u16 type, const void *data, u16 dlen)
{
    u16 alen = (u16)(4 + dlen);
    u8 *a = m + *off;
    const u8 *d = data;
    u32 i;

    a[0] = (u8)alen;
    a[1] = (u8)(alen >> 8);
    a[2] = (u8)type;
    a[3] = (u8)(type >> 8);
    for (i = 0; i < dlen; i++) {
        a[4 + i] = d[i];
    }
    *off += (alen + 3U) & ~3U;
}

struct nl_timeval {
    long sec;
    long usec;
};

static int nl_open(void)
{
    int fd = socket(AF_NETLINK, SOCK_RAW, NETLINK_GENERIC);
    struct nl_sa sa;

    if (fd < 0) {
        return -1;
    }
    /* The driver may be absent (QEMU) or slow; never block the console
     * acknowledgement on the netlink round trip. */
    {
        struct nl_timeval tv;

        tv.sec = 0;
        tv.usec = 300000;
        setsockopt(fd, 1 /* SOL_SOCKET */, 20 /* SO_RCVTIMEO */, &tv,
                   sizeof(tv));
    }
    zero(&sa, sizeof(sa));
    sa.family = AF_NETLINK;
    if (bind(fd, &sa, sizeof(sa)) < 0) {
        close(fd);
        return -1;
    }
    return fd;
}

static int nl_send(int fd, u8 *msg, u32 len)
{
    struct nl_sa sa;

    zero(&sa, sizeof(sa));
    sa.family = AF_NETLINK;
    return sendto(fd, msg, len, 0, &sa, sizeof(sa)) == (int)len ? 0 : -1;
}

/* Send one request and return the genl payload length (attr area), or -1.
 * *err is the netlink error code if the kernel replied NLMSG_ERROR. */
static int nl_xpon(int fd, u16 type, u8 cmd, int ack, const u8 *attrs,
                   u32 alen, u8 *reply, u32 rsz, int *err)
{
    u8 msg[512];
    u8 buf[1024];
    struct nl_hdr *h = (struct nl_hdr *)msg;
    struct nl_genl *g = (struct nl_genl *)(msg + 16);
    u32 off = 20;
    int n;

    zero(msg, sizeof(msg));
    if (attrs && alen) {
        u32 i;

        for (i = 0; i < alen; i++) {
            msg[20 + i] = attrs[i];
        }
        off += alen;
    }
    h->len = off;
    h->type = type;
    h->flags = NLM_F_REQUEST | (ack ? NLM_F_ACK : 0);
    h->seq = 1;
    g->cmd = cmd;
    g->version = 1;
    if (nl_send(fd, msg, off) != 0) {
        return -1;
    }
    n = recv(fd, buf, sizeof(buf), 0);
    if (n < 16) {
        return -1;
    }
    {
        struct nl_hdr *rh = (struct nl_hdr *)buf;

        if (rh->len > (u32)n || rh->len < 16) {
            return -1;
        }
        if (rh->type == NLMSG_ERROR) {
            if (rh->len < 20) {
                return -1;
            }
            if (err) {
                *err = *(int *)(buf + 16);
            }
            return 0;
        }
        if (rh->len < 20) {
            return -1;
        }
        {
            u32 plen = rh->len - 20;

            if (plen > rsz) {
                plen = rsz;
            }
            if (reply) {
                u32 i;

                for (i = 0; i < plen; i++) {
                    reply[i] = buf[20 + i];
                }
            }
            return (int)plen;
        }
    }
}

static u16 nl_xpon_family(int fd)
{
    u8 attrs[32];
    u8 reply[256];
    u32 off = 0;
    u16 name = CTRL_ATTR_FAMILY_NAME;
    const char fam[] = "xpon";
    int plen;

    (void)name;
    put_attr(attrs, &off, CTRL_ATTR_FAMILY_NAME, fam, sizeof(fam));
    plen = nl_xpon(fd, GENL_ID_CTRL, CTRL_CMD_GETFAMILY, 0, attrs, off,
                   reply, sizeof(reply), 0);
    if (plen < 0) {
        return 0;
    }
    {
        u32 p = 0;

        while (p + 4 <= (u32)plen) {
            u16 alen = (u16)(reply[p] | (reply[p + 1] << 8));
            u16 atype = (u16)(reply[p + 2] | (reply[p + 3] << 8));

            if (alen < 4 || p + alen > (u32)plen) {
                break;
            }
            if ((atype & 0x3fff) == CTRL_ATTR_FAMILY_ID && alen >= 6) {
                return (u16)(reply[p + 4] | (reply[p + 5] << 8));
            }
            p += (alen + 3U) & ~3U;
        }
    }
    return 0;
}

static int xpon_set_mode(u32 ifindex, u8 mode)
{
    int fd = nl_open();
    u16 fam;
    u8 attrs[64];
    u32 off = 0;
    u8 reply[64];
    int err = 0;
    int r;

    if (fd < 0) {
        return -1;
    }
    fam = nl_xpon_family(fd);
    if (!fam) {
        close(fd);
        return -1;
    }
    put_attr(attrs, &off, XPON_ATTR_IFINDEX, &ifindex, 4);
    put_attr(attrs, &off, XPON_ATTR_MODE, &mode, 1);
    r = nl_xpon(fd, fam, XPON_CMD_SET_LINE, 1, attrs, off,
                reply, sizeof(reply), &err);
    close(fd);
    return r < 0 || err != 0 ? -1 : 0;
}

static int read_first_line(const char *path, char *out, u32 osz)
{
    int fd = open(path, 0);
    int n;

    if (fd < 0) {
        return -1;
    }
    n = read(fd, out, osz - 1);
    close(fd);
    if (n <= 0) {
        return -1;
    }
    out[n] = 0;
    {
        int i;

        for (i = 0; i < n; i++) {
            if (out[i] == '\n' || out[i] == '\r') {
                out[i] = 0;
                break;
            }
        }
    }
    return 0;
}

static int read_text(const char *path, char *out, u32 osz)
{
    int fd = open(path, 0);
    int n;

    if (fd < 0) {
        return -1;
    }
    n = read(fd, out, osz - 1);
    close(fd);
    if (n <= 0) {
        return -1;
    }
    out[n] = 0;
    return 0;
}

static int key_is(const char *p, const char *c, const char *key)
{
    u32 n = strlen(key);

    return (u32)(c - p) == n && strncmp(p, key, n) == 0;
}

static int write_attr(const char *path, const char *val)
{
    int fd = open(path, 1 /* O_WRONLY */);
    int n;

    if (fd < 0) {
        return -1;
    }
    n = write(fd, val, strlen(val));
    close(fd);
    return n == (int)strlen(val) ? 0 : -1;
}

static u32 pon_ifindex(void)
{
    char b[32];
    u32 v = 0;
    int i;

    {
        static const char *names[] = { "eth5", "pon1", "pon0", 0 };
        char p[64];
        int k;

        b[0] = 0;
        for (k = 0; names[k]; k++) {
            snprintf(p, sizeof(p), "/sys/class/net/%s/ifindex", names[k]);
            if (read_first_line(p, b, sizeof(b)) == 0) {
                break;
            }
            b[0] = 0;
        }
        if (!b[0]) {
            return 0;
        }
    }
    for (i = 0; b[i] >= '0' && b[i] <= '9'; i++) {
        v = v * 10 + (u32)(b[i] - '0');
    }
    return v;
}

static int hexval(int c)
{
    if (c >= '0' && c <= '9') {
        return c - '0';
    }
    if (c >= 'a' && c <= 'f') {
        return c - 'a' + 10;
    }
    if (c >= 'A' && c <= 'F') {
        return c - 'A' + 10;
    }
    return -1;
}

static int all_hex(const char *s, u32 n)
{
    u32 i;

    for (i = 0; i < n; i++) {
        if (hexval((unsigned char)s[i]) < 0) {
            return 0;
        }
    }
    return 1;
}

static int all_alnum(const char *s, u32 n)
{
    u32 i;

    for (i = 0; i < n; i++) {
        int c = (unsigned char)s[i];

        if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') ||
              (c >= 'A' && c <= 'Z'))) {
            return 0;
        }
    }
    return 1;
}

static int mode_id(const char *v)
{
    if (strcmp(v, "gpon") == 0) return 1;
    if (strcmp(v, "xgpon") == 0) return 2;
    if (strcmp(v, "xgspon") == 0) return 3;
    if (strcmp(v, "epon-1g") == 0) return 4;
    if (strcmp(v, "epon-10g-1g") == 0) return 5;
    if (strcmp(v, "epon-10g-10g") == 0) return 6;
    return 0;
}

/* Same normalization as airoha-ponctl: 'default', 16 hex digits, or a
 * 4-character vendor prefix followed by 8 hex digits. */
static int norm_serial(const char *in, char *out, u32 osz)
{
    static const char hx[] = "0123456789abcdef";
    u32 n = strlen(in);
    u32 i, o = 0;

    if (!n || strcmp(in, "default") == 0) {
        if (osz < 8) return -1;
        app_str(out, &o, osz, "default");
        out[o] = 0;
        return 0;
    }
    if (n == 16 && all_hex(in, n)) {
        if (osz < 17) return -1;
        for (i = 0; i < 16; i++) {
            int c = (unsigned char)in[i];

            out[i] = (char)(c >= 'A' && c <= 'F' ? c + 32 : c);
        }
        out[16] = 0;
        return 0;
    }
    if (n == 12 && all_alnum(in, 4) && all_hex(in + 4, 8)) {
        if (osz < 17) return -1;
        for (i = 0; i < 4; i++) {
            int c = (unsigned char)in[i];

            out[o++] = hx[(c >> 4) & 15];
            out[o++] = hx[c & 15];
        }
        for (i = 4; i < 12; i++) {
            int c = (unsigned char)in[i];

            out[o++] = (char)(c >= 'A' && c <= 'F' ? c + 32 : c);
        }
        out[o] = 0;
        return 0;
    }
    return -1;
}

/* Same normalization as airoha-ponctl: raw hex (optionally hex:), or text
 * padded to 36 bytes and encoded as 72 hex digits. */
static int norm_registration(const char *in, char *out, u32 osz)
{
    static const char hx[] = "0123456789abcdef";
    const char *s = in;
    u32 n = strlen(in);
    u32 i, o = 0;

    if (!n || strcmp(in, "default") == 0) {
        if (osz < 8) return -1;
        app_str(out, &o, osz, "default");
        out[o] = 0;
        return 0;
    }
    if (n > 4 && in[0] == 'h' && in[1] == 'e' && in[2] == 'x' && in[3] == ':') {
        s = in + 4;
        n -= 4;
    } else if (n > 5 && in[0] == 't' && in[1] == 'e' && in[2] == 'x' &&
               in[3] == 't' && in[4] == ':') {
        s = in + 5;
        n -= 5;
    }
    if (n == 72 && all_hex(s, n)) {
        if (osz < 73) return -1;
        for (i = 0; i < 72; i++) {
            int c = (unsigned char)s[i];

            out[i] = (char)(c >= 'A' && c <= 'F' ? c + 32 : c);
        }
        out[72] = 0;
        return 0;
    }
    if (n > 36) {
        return -1;
    }
    if (osz < 73) return -1;
    for (i = 0; i < 36; i++) {
        u8 c = i < n ? (u8)s[i] : 0;

        out[o++] = hx[(c >> 4) & 15];
        out[o++] = hx[c & 15];
    }
    out[o] = 0;
    return 0;
}

/* Read the driver's debugfs status text (no ponctl/ros-pon, no exec).
 * Files: /sys/kernel/debug/airoha-xpon-eth5/{line,frontend,pcs,registration,
 * datapath}; format is "key: value" per line (driver diagnostics.c). */
static void txt_get(const char *buf, const char *key, char *dst, u32 dsz)
{
    const char *p = buf;
    u32 klen = strlen(key);

    dst[0] = 0;
    if (!buf || !buf[0]) {
        return;
    }
    while ((p = strstr(p, key))) {
        const char *q;
        u32 o = 0;

        if ((p != buf && p[-1] != '\n') || p[klen] != ':') {
            p += klen;
            continue;
        }
        q = p + klen + 1;
        while (*q == ' ') {
            q++;
        }
        while (q[o] && q[o] != '\n' && o + 1 < dsz) {
            dst[o] = q[o];
            o++;
        }
        dst[o] = 0;
        return;
    }
}

static long txt_long(const char *buf, const char *key, long def)
{
    char v[64];

    txt_get(buf, key, v, sizeof(v));
    if (!v[0]) {
        return def;
    }
    return atol(v);
}

static u32 txt_hex(const char *buf, const char *key)
{
    char v[64];
    char *e = v;
    u32 r = 0;

    txt_get(buf, key, v, sizeof(v));
    if (v[0] == '0' && (v[1] == 'x' || v[1] == 'X')) {
        e = v + 2;
    }
    while (*e) {
        int c = *e++;
        int d;

        if (c >= '0' && c <= '9') {
            d = c - '0';
        } else if (c >= 'a' && c <= 'f') {
            d = c - 'a' + 10;
        } else if (c >= 'A' && c <= 'F') {
            d = c - 'A' + 10;
        } else {
            continue;
        }
        r = (r << 4) | (u32)d;
    }
    return r;
}

/* SFF-8472: value = P(mW) * 10000; dBm = 10*log10(value/10000).
 * Integer-only implementation: log2(value) = e + log2(m), m in [1,2),
 * log2(m) from a 32-entry table, log10 = log2 * 0.30103. Result in
 * hundredths of a dBm. */
static int rxp_dbm_x100(u32 v)
{
    static const short l2m[32] = {
        0, 45, 90, 132, 174, 214, 254, 292, 330, 366, 402, 436, 470, 504, 536, 568, 599, 629, 659, 689, 717, 745, 773, 800, 827, 853, 879, 904, 929, 953, 977, 1001
    };
    int e = 0;
    u32 t = v, k;
    long l2;

    if (!v) {
        return -4000;
    }
    while (t >> 1) {
        t >>= 1;
        e++;
    }
    k = ((v - (1u << e)) << 5) >> e;
    if (k > 31) {
        k = 31;
    }
    l2 = (long)e * 1024 + l2m[k];
    return (int)((301L * l2) / 1024L) - 4000;
}

static void pon_status_json(char *out, u32 osz)
{
    static char line[2048], front[2048], pcs[2048], reg[2048], dpath[2048];
    char lifecycle[64] = "unknown";
    char optical[8] = "", rxp[32] = "", txp[32] = "", temp[32] = "", volt[32] = "";
    char phy[8] = "", xgtc[32] = "", onustate[32] = "", onuid[32] = "";
    char txarmed[8] = "", dpconf[8] = "", sready[8] = "", pcsync[8] = "";
    char xgtcrx[32] = "0", bursts[32] = "0", ploamutx[32] = "0", xgemtx[32] = "0";
    char ploamdrx[32] = "0", xgemrx[32] = "0";
    u32 o = 0;
    long v;
    u32 raw;

    memset(line, 0, sizeof(line));
    memset(front, 0, sizeof(front));
    memset(pcs, 0, sizeof(pcs));
    memset(reg, 0, sizeof(reg));
    memset(dpath, 0, sizeof(dpath));
    read_text("/sys/kernel/debug/airoha-xpon-eth5/line", line, sizeof(line));
    read_text("/sys/kernel/debug/airoha-xpon-eth5/frontend", front, sizeof(front));
    read_text("/sys/kernel/debug/airoha-xpon-eth5/pcs", pcs, sizeof(pcs));
    read_text("/sys/kernel/debug/airoha-xpon-eth5/registration", reg, sizeof(reg));
    read_text("/sys/kernel/debug/airoha-xpon-eth5/datapath", dpath, sizeof(dpath));

    txt_get(line, "lifecycle", lifecycle, sizeof(lifecycle));
    v = txt_long(line, "optical_signal", -1);
    if (v == 0) {
        snprintf(optical, sizeof(optical), "no");
    } else if (v == 1) {
        snprintf(optical, sizeof(optical), "yes");
    }
    v = txt_long(line, "upstream_tx_armed", -1);
    if (v == 0) snprintf(txarmed, sizeof(txarmed), "no");
    else if (v == 1) snprintf(txarmed, sizeof(txarmed), "yes");
    v = txt_long(line, "data_path_configured", -1);
    if (v == 0) snprintf(dpconf, sizeof(dpconf), "no");
    else if (v == 1) snprintf(dpconf, sizeof(dpconf), "yes");
    v = txt_long(line, "service_ready", -1);
    if (v == 0) snprintf(sready, sizeof(sready), "no");
    else if (v == 1) snprintf(sready, sizeof(sready), "yes");
    txt_get(line, "rx_start_count", xgtcrx, sizeof(xgtcrx));

    txt_get(front, "phy_ready", phy, sizeof(phy));
    txt_get(front, "xgtc_sync", xgtc, sizeof(xgtc));
    raw = txt_hex(front, "rx_power_8472");
    if (raw) {
        int d = rxp_dbm_x100(raw);
        snprintf(rxp, sizeof(rxp), "%d.%02d", d / 100, (d < 0 ? -d : d) % 100);
    }
    raw = txt_hex(front, "tx_power_8472");
    if (raw) {
        int d = rxp_dbm_x100(raw);
        snprintf(txp, sizeof(txp), "%d.%02d", d / 100, (d < 0 ? -d : d) % 100);
    }
    raw = txt_hex(front, "temperature_8472");
    if (raw) {
        snprintf(temp, sizeof(temp), "%u.%02u", raw / 256, (raw % 256) * 100 / 256);
    }
    raw = txt_hex(front, "voltage_8472");
    if (raw) {
        snprintf(volt, sizeof(volt), "%u.%04u", raw / 10000, (raw % 10000));
    }
    txt_get(pcs, "pcs_sync", pcsync, sizeof(pcsync));
    {
        char sig[8];

        txt_get(pcs, "signal_detected", sig, sizeof(sig));
        if (sig[0] && !phy[0]) {
            snprintf(phy, sizeof(phy), "%s", sig);
        }
    }

    txt_get(reg, "onu_state", onustate, sizeof(onustate));
    txt_get(reg, "onu_id", onuid, sizeof(onuid));

    app_str(out, &o, osz, "{\"lifecycle\":\"");
    app_str(out, &o, osz, lifecycle);
    app_str(out, &o, osz, "\",\"optical_signal\":\"");
    app_str(out, &o, osz, optical);
    app_str(out, &o, osz, "\",\"rx_power_dbm\":\"");
    app_str(out, &o, osz, rxp);
    app_str(out, &o, osz, "\",\"tx_power_dbm\":\"");
    app_str(out, &o, osz, txp);
    app_str(out, &o, osz, "\",\"temperature_celsius\":\"");
    app_str(out, &o, osz, temp);
    app_str(out, &o, osz, "\",\"voltage_volts\":\"");
    app_str(out, &o, osz, volt);
    app_str(out, &o, osz, "\",\"phy_ready\":\"");
    app_str(out, &o, osz, phy);
    app_str(out, &o, osz, "\",\"xgtc_sync\":\"");
    app_str(out, &o, osz, xgtc);
    app_str(out, &o, osz, "\",\"pcs_sync\":\"");
    app_str(out, &o, osz, pcsync);
    app_str(out, &o, osz, "\",\"onu_state\":\"");
    app_str(out, &o, osz, onustate);
    app_str(out, &o, osz, "\",\"onu_id\":\"");
    app_str(out, &o, osz, onuid);
    app_str(out, &o, osz, "\",\"upstream_tx_armed\":\"");
    app_str(out, &o, osz, txarmed);
    app_str(out, &o, osz, "\",\"data_path_configured\":\"");
    app_str(out, &o, osz, dpconf);
    app_str(out, &o, osz, "\",\"service_ready\":\"");
    app_str(out, &o, osz, sready);
    app_str(out, &o, osz, "\",\"xgtc_rx\":\"");
    app_str(out, &o, osz, xgtcrx);
    app_str(out, &o, osz, "\",\"ploamd_rx\":\"");
    app_str(out, &o, osz, ploamdrx);
    app_str(out, &o, osz, "\",\"xgem_rx\":\"");
    app_str(out, &o, osz, xgemrx);
    app_str(out, &o, osz, "\",\"upstream_bursts_tx\":\"");
    app_str(out, &o, osz, bursts);
    app_str(out, &o, osz, "\",\"ploamu_tx\":\"");
    app_str(out, &o, osz, ploamutx);
    app_str(out, &o, osz, "\",\"xgem_tx\":\"");
    app_str(out, &o, osz, xgemtx);
    app_str(out, &o, osz, "\"}");
    out[o] = 0;
}

/* Push the current line/identity settings to the airoha-xpon driver. */
static void pon_driver_apply(void)
{
    const char *mode = cfg_get("line0", "mode");
    const char *serial = cfg_get("line0", "serial_number");
    const char *reg = cfg_get("line0", "registration_id");
    char norm[96];
    int id = mode_id(mode);
    u32 ifindex = pon_ifindex();

    if (ifindex && id) {
        xpon_set_mode(ifindex, (u8)id);
    }
    if (norm_serial(serial, norm, sizeof(norm)) == 0) {
        write_attr("/sys/class/net/eth5/xpon/serial_number", norm);
    }
    if (norm_registration(reg, norm, sizeof(norm)) == 0) {
        write_attr("/sys/class/net/eth5/xpon/registration_id", norm);
    }
}

static const char *json_str(const char *json, const char *key,
                            char *dst, u32 dsz)
{
    const char *p = json;
    u32 klen = strlen(key), o = 0;

    while (p && *p) {
        p = strstr(p, key);
        if (!p) {
            break;
        }
        p += klen;
        if (*p != ':') {
            continue;
        }
        p++;
        if (*p == '"') {
            p++;
            while (*p && *p != '"' && o + 1 < dsz) {
                dst[o++] = *p++;
            }
            dst[o] = 0;
            return dst;
        }
        while (*p && *p != ',' && *p != '}' && o + 1 < dsz) {
            dst[o++] = *p++;
        }
        dst[o] = 0;
        return dst;
    }
    if (dsz) {
        dst[0] = 0;
    }
    return dst;
}

/* ------------------------------------------------------------------ */
/* PON status                                                         */
/*                                                                    */
/* The OpenWrt LuCI status page runs the official ponctl/pondctl      */
/* binaries and renders their JSON.  Use the same read-only sources    */
/* here so the native console shows the same line/OMCI status fields. */
/* Configuration is still applied directly (no ponctl on apply).      */

static int run_cmd(const char *cmd, char *out, u32 osz)
{
    void *fp = popen(cmd, "r");
    char line[512];
    u32 o = 0;

    if (!fp) {
        return -1;
    }
    while (o + 1 < osz && fgets(line, sizeof(line), fp)) {
        u32 i;

        for (i = 0; line[i] && o + 1 < osz; i++) {
            out[o++] = line[i];
        }
    }
    pclose(fp);
    out[o] = 0;
    return (int)o;
}

static void trim_num(char *s)
{
    char *p = strchr(s, '.');
    char *e = s + strlen(s);

    if (!p) {
        return;
    }
    while (e > p + 1 && e[-1] == '0') {
        *--e = 0;
    }
    if (e == p + 1) {
        *--e = 0;
    }
}

static void json_bool(const char *json, const char *key, char *dst, u32 dsz)
{
    char v[32];

    json_str(json, key, v, sizeof(v));
    if (!v[0]) {
        dst[0] = 0;
    } else if (strcmp(v, "true") == 0 || strcmp(v, "1") == 0) {
        snprintf(dst, dsz, "yes");
    } else if (strcmp(v, "false") == 0 || strcmp(v, "0") == 0) {
        snprintf(dst, dsz, "no");
    } else {
        snprintf(dst, dsz, "%s", v);
    }
}

/* Join a JSON array of scalars, e.g. "vlan_ids":[15,3193,3600]. */
static void json_array_join(const char *json, const char *key,
                            char *dst, u32 dsz)
{
    const char *p = json ? strstr(json, key) : 0;
    u32 o = 0;
    int first = 1;

    dst[0] = 0;
    if (!p) {
        return;
    }
    p = strchr(p, '[');
    if (!p) {
        return;
    }
    p++;
    while (*p && *p != ']' && o + 2 < dsz) {
        while (*p == ' ' || *p == '\t') {
            p++;
        }
        if (*p == ']' || !*p) {
            break;
        }
        if (!first && o + 2 < dsz) {
            dst[o++] = ',';
            dst[o++] = ' ';
        }
        if (*p == '"') {
            p++;
        }
        while (*p && *p != ',' && *p != ']' && *p != '"' && *p != ' ' &&
               o + 1 < dsz) {
            dst[o++] = *p++;
        }
        first = 0;
        while (*p && *p != ',' && *p != ']') {
            p++;
        }
        if (*p == ',') {
            p++;
        } else {
            break;
        }
    }
    dst[o] = 0;
}

static void json_plain(const char *json, const char *key, char *dst, u32 dsz)
{
    json_str(json, key, dst, dsz);
    if (strcmp(dst, "null") == 0) {
        dst[0] = 0;
    }
}

/* Status sources: driver debugfs only.  Exec of ponctl/pondctl is forbidden
 * at runtime (ros-add-cli docs/02); missing files yield empty/unknown. */
static void pon_status_sources(char *pon, u32 psz, char *omci, u32 osz)
{
    pon_status_json(pon, psz);
    omci[0] = 0;   /* OMCI/OAM runtime counters are not bridged in this wave */
}

/* Insert the line/OMCI status fields (top-level object ids 0x220..0x23d)
 * plus the original WinBox Status-tab ids 0x208..0x211. */
static void pon_fill_status(void *sub)
{
    static char pon[4096];
    static char omci[4096];
    char lifecycle[64], optical[8], rxp[32], txp[32], temp[32], volt[32];
    char phy[8], xgtc[32], onustate[32], onuid[32], txarmed[8];
    char dpconf[8], sready[8], xgtcrx[32], ploamdrx[32], xgemrx[32];
    char bursts[32], ploamutx[32], xgemtx[32];
    char channel[8], auth[64], omcirx[32], omcitx[32], parseerr[32];
    char tcont[32], gemp[32], gemiw[32], vlanrule[32], vlanids[160];
    char backend[48], alloc[32], gemid[32], dperr[64], dp[96];

    pon_status_sources(pon, sizeof(pon), omci, sizeof(omci));

    json_str(pon, "\"lifecycle\"", lifecycle, sizeof(lifecycle));
    json_bool(pon, "\"optical_signal\"", optical, sizeof(optical));
    json_str(pon, "\"rx_power_dbm\"", rxp, sizeof(rxp));
    trim_num(rxp);
    json_str(pon, "\"tx_power_dbm\"", txp, sizeof(txp));
    trim_num(txp);
    json_str(pon, "\"temperature_celsius\"", temp, sizeof(temp));
    trim_num(temp);
    json_str(pon, "\"voltage_volts\"", volt, sizeof(volt));
    trim_num(volt);
    json_bool(pon, "\"phy_ready\"", phy, sizeof(phy));
    json_str(pon, "\"xgtc_sync\"", xgtc, sizeof(xgtc));
    json_str(pon, "\"onu_state\"", onustate, sizeof(onustate));
    json_str(pon, "\"onu_id\"", onuid, sizeof(onuid));
    json_bool(pon, "\"upstream_tx_armed\"", txarmed, sizeof(txarmed));
    json_bool(pon, "\"data_path_configured\"", dpconf, sizeof(dpconf));
    json_bool(pon, "\"service_ready\"", sready, sizeof(sready));
    json_str(pon, "\"xgtc_rx\"", xgtcrx, sizeof(xgtcrx));
    json_str(pon, "\"ploamd_rx\"", ploamdrx, sizeof(ploamdrx));
    json_str(pon, "\"xgem_rx\"", xgemrx, sizeof(xgemrx));
    json_str(pon, "\"upstream_bursts_tx\"", bursts, sizeof(bursts));
    json_str(pon, "\"ploamu_tx\"", ploamutx, sizeof(ploamutx));
    json_str(pon, "\"xgem_tx\"", xgemtx, sizeof(xgemtx));

    json_bool(omci, "\"channel_available\"", channel, sizeof(channel));
    json_plain(omci, "\"authentication_meaning\"", auth, sizeof(auth));
    json_str(omci, "\"rx_messages\"", omcirx, sizeof(omcirx));
    json_str(omci, "\"tx_messages\"", omcitx, sizeof(omcitx));
    json_str(omci, "\"parse_errors\"", parseerr, sizeof(parseerr));
    json_str(omci, "\"tcont_count\"", tcont, sizeof(tcont));
    json_str(omci, "\"gem_port_count\"", gemp, sizeof(gemp));
    json_str(omci, "\"gem_iwtp_count\"", gemiw, sizeof(gemiw));
    json_str(omci, "\"vlan_rule_count\"", vlanrule, sizeof(vlanrule));
    json_array_join(omci, "\"vlan_ids\"", vlanids, sizeof(vlanids));
    json_plain(omci, "\"backend_state\"", backend, sizeof(backend));
    json_plain(omci, "\"active_alloc_id\"", alloc, sizeof(alloc));
    json_plain(omci, "\"active_gem_id\"", gemid, sizeof(gemid));
    json_plain(omci, "\"backend_error\"", dperr, sizeof(dperr));

    MsgInsertStr(sub, 0x220, lifecycle);
    MsgInsertStr(sub, 0x221, optical);
    MsgInsertStr(sub, 0x222, rxp);
    MsgInsertStr(sub, 0x223, phy);
    MsgInsertStr(sub, 0x224, xgtc);
    MsgInsertStr(sub, 0x225, onustate);
    MsgInsertStr(sub, 0x226, onuid);
    MsgInsertStr(sub, 0x227, txarmed);
    MsgInsertStr(sub, 0x228, dpconf);
    MsgInsertStr(sub, 0x229, sready);
    MsgInsertStr(sub, 0x22a, xgtcrx);
    MsgInsertStr(sub, 0x22b, ploamdrx);
    MsgInsertStr(sub, 0x22c, xgemrx);
    MsgInsertStr(sub, 0x22d, bursts);
    MsgInsertStr(sub, 0x22e, ploamutx);
    MsgInsertStr(sub, 0x22f, xgemtx);
    MsgInsertStr(sub, 0x230, channel);
    MsgInsertStr(sub, 0x231, auth);
    MsgInsertStr(sub, 0x232, omcirx);
    MsgInsertStr(sub, 0x233, omcitx);
    MsgInsertStr(sub, 0x234, parseerr);
    MsgInsertStr(sub, 0x235, tcont);
    MsgInsertStr(sub, 0x236, gemp);
    MsgInsertStr(sub, 0x237, gemiw);
    MsgInsertStr(sub, 0x238, vlanrule);
    MsgInsertStr(sub, 0x239, vlanids);
    MsgInsertStr(sub, 0x23a, backend);
    MsgInsertStr(sub, 0x23b, alloc);
    MsgInsertStr(sub, 0x23c, gemid);
    MsgInsertStr(sub, 0x23d, dperr);

    /* Original WinBox Status-tab representation. */
    MsgInsertStr(sub, 0x208, lifecycle[0] ? lifecycle : "unknown");
    MsgInsertStr(sub, 0x209, onustate);
    dp[0] = 0;
    {
        u32 o = 0;

        app_str(dp, &o, sizeof(dp), "gem=");
        app_str(dp, &o, sizeof(dp), gemp[0] ? gemp : "?");
        app_str(dp, &o, sizeof(dp), " alloc=");
        app_str(dp, &o, sizeof(dp), alloc[0] ? alloc : "?");
        dp[o] = 0;
    }
    MsgInsertStr(sub, 0x20a, dp);
    MsgInsertStr(sub, 0x20b, rxp);
    MsgInsertStr(sub, 0x20c, txp);
    MsgInsertStr(sub, 0x20d, temp);
    MsgInsertStr(sub, 0x20e, volt);
    MsgInsertStr(sub, 0x20f, xgtcrx);
    MsgInsertStr(sub, 0x210, bursts);
    MsgInsertStr(sub, 0x211, parseerr);
}

/* WinBox/mproxy message entry point: log the command and run the official
 * Handler dispatcher (which reaches pon_handle_cmd). */
static void pon_handle(void *self, void *msg)
{
    logkv("pon-provider: handle cmd=", MsgHasU32(msg, 0xff0007)
          ? MsgGetU32(msg, 0xff0007) : 0xdeadbeef);
    HandlerHandle(self, msg);
}

static const struct pon_field {
    u32 id;
    const char *sec;
    const char *key;
} pon_map[] = {
    { 0x1f0, "line0", "mode" },
    { 0x1f1, "line0", "serial_number" },
    { 0x1f2, "line0", "registration_id" },
    { 0x1f3, "line0_omci", "loid" },
    { 0x1f4, "line0_omci", "loid_password" },
    { 0x1f5, "line0_omci", "vendor_id" },
    { 0x1f6, "line0_omci", "equipment_id" },
    { 0x1f7, "line0_omci", "hardware_version" },
    { 0x1f8, "line0_omci", "software_version" },
    { 0x1f9, "line0_omci", "operator_id" },
    { 0x1fa, "line0_omci", "omcc_version" },
    { 0x1fb, "line0_omci", "disable_enhanced_security" },
    { 0x1fc, "line0_omci", "alloc_id_timeout" },
    { 0x1fd, "line0_oam", "operator" },
    { 0x1fe, "line0_oam", "loid" },
    { 0x1ff, "line0_oam", "loid_password" },
    { 0x200, "line0_oam", "vendor_id" },
    { 0x201, "line0_oam", "model" },
    { 0x202, "line0_oam", "equipment_id" },
    { 0x203, "line0_oam", "hardware_version" },
    { 0x204, "line0_oam", "software_version" },
    { 0x205, "line0_oam", "firmware_version" },
    { 0x206, "line0_oam", "chipset_id" },
    { 0x207, "line0_oam", "ge_ports" },
    { 0, 0, 0 }
};

/* Official 7.26 PON property contract (REA: net FUN_0003f3e8 getall,
 * FUN_0004052c set, FUN_000e7470 monitor):
 *   0x1388 exists(bool) 0x1389 status(string) 0x138a olt-max-mtu(u32)
 *   0x13ec..0x13f4 config strings   0x13f5 OMCC version (u32)
 * These are exactly the ids of the official main-DB PON menu schema. */
static const struct pon_field official_map[] = {
    { 0x13ec, "line0", "registration_id" },   /* ploam-password */
    { 0x13ed, "line0_omci", "loid" },
    { 0x13ee, "line0_omci", "loid_password" },
    { 0x13ef, "line0_omci", "vendor_id" },
    { 0x13f0, "line0", "serial_number" },
    { 0x13f1, "line0_omci", "equipment_id" },
    { 0x13f2, "line0_omci", "registration_id" },
    { 0x13f3, "line0_omci", "software_version" },
    { 0x13f4, "line0_omci", "hardware_version" },
    { 0, 0, 0 }
};
/* WP13-A: numeric enum aliases for the fixed-value WinBox controls.
 * Official WinBox enum widgets bind u-prefixed numeric fields; the provider
 * keeps its official string contract and mirrors the same values through
 * these aliases in both directions (getall alias + set alias). */
static const struct pon_alias {
    u32 id;
    const char *sec;
    const char *key;
    const char *vals[8];
} alias_map[] = {
    { 0x1800, "line0", "mode",
      { "", "gpon", "xgpon", "xgspon", "epon-1g", "epon-10g-1g",
        "epon-10g-10g", 0 } },
    { 0x1801, "line0_oam", "operator", { "ieee", "ctc", 0 } },
    { 0x1802, "line0_omci", "disable_enhanced_security", { "0", "1", 0 } },
    { 0, 0, 0, { 0 } }
};

static int alias_code(const struct pon_alias *a, const char *v)
{
    u32 i;
    for (i = 0; a->vals[i]; i++) {
        if (v && strcmp(v, a->vals[i]) == 0) {
            return (int)i;
        }
    }
    return -1;
}

static void insert_aliases(void *msg)
{
    u32 i;
    for (i = 0; alias_map[i].id; i++) {
        const char *v = cfg_get(alias_map[i].sec, alias_map[i].key);
        int c = alias_code(&alias_map[i], v);
        if (c >= 0) {
            MsgInsertU32(msg, alias_map[i].id, (u32)c);
        }
    }
}

/* The WinBox enum SET carries the index as a one-byte value (flat type
 * 0x09); accept 0x25 (u32) as well. */
static int flat_find_small(const unsigned char *b, u32 n, u32 id, u32 *out)
{
    u8 i0 = (u8)id, i1 = (u8)(id >> 8), i2 = (u8)(id >> 16);
    u32 p;
    for (p = 0; p + 8 <= n; p++) {
        if (b[p] != i0 || b[p + 1] != i1 || b[p + 2] != i2) {
            continue;
        }
        if (b[p + 3] == 0x09) {
            *out = b[p + 4];
            return 1;
        }
        if (b[p + 3] == 0x25) {
            *out = (u32)b[p + 4] | ((u32)b[p + 5] << 8) |
                   ((u32)b[p + 6] << 16) | ((u32)b[p + 7] << 24);
            return 1;
        }
    }
    return 0;
}


/* Map an official config id to the legacy id with identical validation. */
static u32 official_legacy_id(u32 id)
{
    switch (id) {
    case 0x13ec: return 0x1f2;
    case 0x13ed: return 0x1f3;
    case 0x13ee: return 0x1f4;
    case 0x13ef: return 0x1f5;
    case 0x13f0: return 0x1f1;
    case 0x13f1: return 0x1f6;
    case 0x13f2: return 0x1f2;
    case 0x13f3: return 0x1f8;
    case 0x13f4: return 0x1f7;
    default: return id;
    }
}

/* OMCC version storage code: official enum values 0x80-0x86 / 0xB0-0xB5.
 * Accept a numeric string (decimal or 0x..); default v1.0 (0x80). */
static u32 omcc_code(const char *v)
{
    u32 n = 0;

    if (!v || !*v) {
        return 0x80;
    }
    if (v[0] == '0' && (v[1] == 'x' || v[1] == 'X')) {
        const char *p = v + 2;

        while (*p) {
            u32 d;

            if (*p >= '0' && *p <= '9') {
                d = (u32)(*p - '0');
            } else if (*p >= 'a' && *p <= 'f') {
                d = (u32)(*p - 'a' + 10);
            } else if (*p >= 'A' && *p <= 'F') {
                d = (u32)(*p - 'A' + 10);
            } else {
                break;
            }
            n = n * 16 + d;
            p++;
        }
        return n ? n : 0x80;
    }
    if (v[0] >= '0' && v[0] <= '9') {
        n = (u32)atoi(v);
        return n ? n : 0x80;
    }
    return 0x80;
}

/* Honest official-vocabulary status for the PON object (the CLI monitor
 * row itself is produced by official net; this is our provider/WinBox
 * mirror).  Kernel lifecycle strings map onto net's state vocabulary. */
static const char *official_status(void)
{
    static char j[4096];
    static char lc[64];
    static char sr[8];

    pon_status_json(j, sizeof(j));
    json_str(j, "\"lifecycle\"", lc, sizeof(lc));
    json_bool(j, "\"service_ready\"", sr, sizeof(sr));
    if (strcmp(sr, "yes") == 0) {
        return "online";
    }
    if (strstr(lc, "wait") || strstr(lc, "optical") || strstr(lc, "sync") ||
        lc[0] == 0) {
        return "waiting-for-link-up";
    }
    if (strstr(lc, "ready")) {
        return "online";
    }
    return lc;
}

/* Last flattened property block from build_pon_reply(), reused by the
 * CMD_GETOBJ reply.  The console always issues GETALL before per-object
 * fetches; if it ever fetches first, send_obj_reply() builds it once. */
static void *g_pon_props;
static u32 g_pon_props_vec[3];

static void *build_pon_reply(int empty_page)
{
    void *rep = malloc(0x800);
    void *sub;
    void *props;
    u32 vec[3] = { 0, 0, 0 };
    u32 pvec[3] = { 0, 0, 0 };

    if (!rep) {
        return 0;
    }
    zero(rep, 0x800);
    MessageC1(rep);
    if (empty_page) {
        /* Pagination continuation: a valid but empty STD_OBJS array, no
         * 0xfe0003 cursor (REA ASecMap::cmdGetAll 0x62910 + parser 0x59400). */
        u32 ep[2] = { 0, 0 };
        u32 evp[2] = { (u32)(unsigned long)ep, (u32)(unsigned long)ep };
        MsgInsertMessageArray(rep, 0xfe0002, evp);
        MsgInsertU32(rep, 0xfe0019, 1);
        return rep;
    }

    sub = malloc(0x800);
    props = malloc(0x800);
    if (!sub || !props) {
        return rep;
    }
    zero(sub, 0x800);
    MessageC1(sub);
    zero(props, 0x800);
    MessageC1(props);
    /* W10-D REA: AMapMirror::notify reads 0xfe0013 and treats non-zero as
     * DEAD; a missing field defaults to -1.  Mark both payload copies alive. */
    MsgInsertU32(sub, 0xfe0013, 0);
    MsgInsertU32(props, 0xfe0013, 0);
    MsgInsertU32(sub, 0xfe0001, PON_OBJECT_ID); /* W14-A: must equal the
                                         * AMap-registered object id. */
    MsgInsertU32(sub, 0xff001e, 0);   /* WP13-A: menu object type = JG path[1] */   /* object type */
    MsgInsertStr(sub, 0xfe0010, "pon1"); /* STD_NAME */
    MsgInsertStr(sub, 0xfe0009, "PON line"); /* STD_DESCR */
    {
        u32 i;

        cfg_load();
        for (i = 0; pon_map[i].id; i++) {
            const char *val = cfg_get(pon_map[i].sec, pon_map[i].key);

            /* WinBox page fields (top level, AMap object). */
            MsgInsertStr(sub, pon_map[i].id, val);
            /* Console get path: the parser reads an object's properties
             * from the nested 0x0a payload, so mirror the same ids there. */
            MsgInsertStr(props, pon_map[i].id, val);
            MsgInsertStr(props, 0xfe0100 + i, val);
        }
        insert_aliases(sub);
        insert_aliases(props);

        pon_fill_status(sub);
        pon_fill_status(props);
        {
            const char *v;
            u32 k;

            /* Official field contract: 5000 exists, 5100-5109 config,
             * 5001 status / 5002 olt-max-mtu (REA net FUN_0003f3e8 and
             * FUN_000e7470).  Values come from the same config store. */
            MsgInsertBool(sub, 0x1388, 1);
            MsgInsertBool(props, 0x1388, 1);
            for (k = 0; official_map[k].id; k++) {
                v = cfg_get(official_map[k].sec, official_map[k].key);
                MsgInsertStr(sub, official_map[k].id, v);
                MsgInsertStr(props, official_map[k].id, v);
            }
            v = cfg_get("line0_omci", "omcc_version");
            MsgInsertU32(sub, 0x13f5, omcc_code(v));
            MsgInsertU32(props, 0x13f5, omcc_code(v));
            v = official_status();
            MsgInsertStr(sub, 0x1389, v);
            MsgInsertStr(props, 0x1389, v);
            /* OLT Max_frame_size is OLT-reported; none without an OLT. */
            MsgInsertU32(sub, 0x138a, 0);
            MsgInsertU32(props, 0x138a, 0);
            MsgInsertStr(sub, 0x10006, "pon1");
            MsgInsertStr(props, 0x10006, "pon1");
            /* STD_NAME / STD_DESCR: the print row's name column and the
             * menu item label both come from these standard fields. */
            MsgInsertStr(sub, 0xfe0010, "pon1");
            MsgInsertStr(props, 0xfe0010, "pon1");
            MsgInsertStr(sub, 0xfe0009, "PON line");
            MsgInsertStr(props, 0xfe0009, "PON line");
        }
    }
    /* Console item protocol (REA: parser FUN_00054be4 / FUN_00054d38):
     * the parser's item constructor reads an object's property block from
     * the nested message_id field 0xfe0028.  The WinBox AMap mirror reads
     * the nested 0x0a payload instead; publish both so the two clients
     * share one reply. */
    /* W12-A: flat top-level view for the official JG status element.
     * The status binding reads scalar fields from the reply top level;
     * the AMap object array (0xfe0002) and CLI payloads are unchanged. */
    {
        u32 i2;

        for (i2 = 0; pon_map[i2].id; i2++) {
            MsgInsertStr(rep, pon_map[i2].id,
                         cfg_get(pon_map[i2].sec, pon_map[i2].key));
        }
        insert_aliases(rep);
        pon_fill_status(rep);
        MsgInsertBool(rep, 0x1388, 1);
        {
            u32 k2;
            const char *v2;

            for (k2 = 0; official_map[k2].id; k2++) {
                v2 = cfg_get(official_map[k2].sec, official_map[k2].key);
                MsgInsertStr(rep, official_map[k2].id, v2);
            }
            v2 = cfg_get("line0_omci", "omcc_version");
            MsgInsertU32(rep, 0x13f5, omcc_code(v2));
            v2 = official_status();
            MsgInsertStr(rep, 0x1389, v2);
            MsgInsertU32(rep, 0x138a, 0);
            MsgInsertStr(rep, 0x10006, "pon1");
        }
    }
    MessageFlatten(props, pvec);
    g_pon_props = props;
    g_pon_props_vec[0] = pvec[0];
    g_pon_props_vec[1] = pvec[1];
    g_pon_props_vec[2] = 0;
    MsgInsertMessageId(sub, 0xfe0028, pvec);
    MsgInsertMessageId(sub, 0xfe0026, pvec);
    MsgInsertMessageId(sub, 0xfe001d, pvec);
    MsgInsertMessageId(sub, 0x0a, pvec);
    MessageFlatten(sub, vec);
    /* ASecMap::cmdGetAll (REA 0x62910) inserts 0xfe001d when the filter bit
     * 0x20000000 is set; parser FUN_0002dc90 merges that message into each
     * item.  Provide the object payload at the reply top level as well. */
    MsgInsertMessageId(rep, 0xfe001d, vec);
    {
        u32 elem[2];                   /* {begin,end} of flattened object */
        u32 vecpair[2];                /* vector<8-byte element> {begin,end} */

        elem[0] = vec[0];
        elem[1] = vec[1];
        vecpair[0] = (u32)(unsigned long)elem;
        vecpair[1] = (u32)(unsigned long)(elem + 2);
        MsgInsertMessageArray(rep, 0xfe0002, vecpair);
    }
    /* W12-A: omit 0xfe0003.  AMapMirror::onGetObjs @0x59558 treats a
     * present 0xfe0003 as a pagination cursor and posts a continuation;
     * the continuation page then runs cleanupDead(), dropping the objects
     * notified by the first page.  A single-page reply must leave the
     * cursor absent (-1) so notify()+cleanupDead() keep the objects. */
    /* getAll reply tail: 7.26beta7's libumsg names 0xfe0019
     * STD_OBJ_COUNT and Handler::handleCmd fills it from the handler's
     * getCount(); report the one object.  (7.23.8 used this slot as the
     * pagination last-id, hence the historical 0.) */
    MsgInsertU32(rep, 0xfe0019, 1);
    return rep;
}

static int str_in(const char *v, const char *a, const char *b, const char *c)
{
    return strcmp(v, a) == 0 || (b && strcmp(v, b) == 0) ||
           (c && strcmp(v, c) == 0);
}

static int str_len_between(const char *v, u32 lo, u32 hi)
{
    u32 n = strlen(v);
    u32 i;

    if (!n) {
        return 1;
    }
    if (n < lo || n > hi) {
        return 0;
    }
    for (i = 0; i < n; i++) {
        if ((unsigned char)v[i] < 0x20 || (unsigned char)v[i] > 0x7e) {
            return 0;
        }
    }
    return 1;
}

static int digits_between(const char *v, u32 lo, u32 hi)
{
    u32 n = strlen(v), i, val = 0;

    if (!n) {
        return 1;
    }
    for (i = 0; i < n; i++) {
        if (v[i] < '0' || v[i] > '9') {
            return 0;
        }
        val = val * 10 + (u32)(v[i] - '0');
    }
    return val >= lo && val <= hi;
}

static int validate_pon_field(u32 id, const char *v)
{
    switch (id) {
    case 0x1f0: /* mode: the six airoha-xpon LineMode values */
        return str_in(v, "gpon", "xgpon", "xgspon") ||
               str_in(v, "epon-1g", "epon-10g-1g", "epon-10g-10g");
    case 0x1f1: /* serial-number */
        {
            u32 n = strlen(v);

            return n == 0 || n == 12 || n == 16;
        }
    case 0x1f2: return str_len_between(v, 1, 36);
    case 0x1f3: case 0x1fe: return str_len_between(v, 1, 24);
    case 0x1f4: case 0x1ff: return str_len_between(v, 1, 12);
    case 0x1f5: case 0x200: return str_len_between(v, 4, 4);
    case 0x1f6: case 0x202: return str_len_between(v, 1, 20);
    case 0x1f7: return str_len_between(v, 1, 14);
    case 0x1f8: return str_len_between(v, 1, 14);
    case 0x1f9: return str_len_between(v, 1, 4);
    case 0x1fa: return str_in(v, "", "0xb0", "0x86");
    case 0x1fb: return str_in(v, "", "0", "1");
    case 0x1fc: return digits_between(v, 0, 86400);
    case 0x1fd: return str_in(v, "", "ieee", "ctc");
    case 0x201: return str_len_between(v, 4, 4);
    case 0x203: return str_len_between(v, 1, 8);
    case 0x204: return str_len_between(v, 1, 16);
    case 0x205: return str_len_between(v, 1, 127);
    case 0x206:
        {
            u32 n = strlen(v), i;

            if (!n) {
                return 1;
            }
            if (n != 16) {
                return 0;
            }
            for (i = 0; i < n; i++) {
                char c = v[i];

                if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') ||
                      (c >= 'A' && c <= 'F'))) {
                    return 0;
                }
            }
            return 1;
        }
    case 0x207: return digits_between(v, 1, 64);
    default: return 1;
    }
}

static void reply_prepare(void *rep, const void *req)
{
    u32 reqid = 0;
    u32 fromv[3] = { 0, 0, 0 };

    if (GetRequestID(req, &reqid)) {
        SetRequestID(rep, reqid);
        SetType(rep, 2);
    }
    MsgGetArr(&fromv, req, 0xff0002);
    logkv("pon-provider: fromv0=", fromv[0]);
    logkv("pon-provider: fromv1=", fromv[1]);
    logkv("pon-provider: fromv2=", fromv[2]);
    if (fromv[0] && fromv[1] > fromv[0]) {
        MsgInsertU32Array(rep, 0xff0001, &fromv);
    }
}

static void send_pon_reply(void *self, const void *req)
{
    void *rep;
    u32 rv[3] = { 0, 0, 0 };
    u32 reqid = 0;
    int hasid;

    MessageFlatten(req, rv);
    {
        int fd = open("/ram/pon-req.bin", 0x241, 0644);
        if (fd >= 0) {
            u32 hdr[2] = { 0x574f4252, rv[1] - rv[0] };
            write(fd, hdr, sizeof(hdr));
            write(fd, (void *)(unsigned long)rv[0], rv[1] - rv[0]);
            close(fd);
        }
    }
    hasid = GetRequestID(req, &reqid);
    logkv("pon-provider: reply reqid=", reqid);
    logkv("pon-provider: reply hasid=", (u32)hasid);
    {
        /* CMD_GETALL pagination: first page has no 0xfe0003 (from=0xffffffff),
         * continuation carries the last object id (0); only the first page
         * returns the single PON object, so the second page must be empty or
         * the client loops forever. */
        u32 from = 0xffffffff;
        int cont = 0;

        if (MsgHasU32(req, 0xfe0003)) {
            from = MsgGetU32(req, 0xfe0003);
            cont = (from != 0xffffffff);
        }
        logkv("pon-provider: getall from=", from);
        rep = build_pon_reply(cont);
    }
    if (!rep) {
        return;
    }
    reply_prepare(rep, req);
    {
        u32 fv[3] = { 0, 0, 0 };
        int fd;

        MessageFlatten(rep, fv);
        fd = open("/ram/pon-rep.bin", 0x241, 0644);
        if (fd >= 0) {
            u32 hdr[2] = { 0x50455252, fv[1] - fv[0] };

            write(fd, hdr, sizeof(hdr));
            write(fd, (void *)(unsigned long)fv[0], fv[1] - fv[0]);
            close(fd);
        }
    }
    {
        int sret = HandlerSendMessage(self, rep);

        logkv("pon-provider: sendret=", (u32)sret);
    }
    logmsg("pon-provider: reply sent\n");
}

/* add/set acknowledge: the console parser only needs the request id/type
 * and the FROM path copied to TO.  Returning the AMap id fields here makes
 * the parser wait for an object that single-object PON never returns. */
static void send_empty_reply(void *self, const void *req)
{
    void *rep = malloc(0x800);

    if (!rep) {
        return;
    }
    zero(rep, 0x800);
    MessageC1(rep);
    reply_prepare(rep, req);
    HandlerSendMessage(self, rep);
}

/* Per-object fetch (CMD_GETOBJ 0xfe0002).  REA of libubox AMap::cmdGetObj
 * and parser FUN_00054d38/FUN_00054be4 shows that the console reads the
 * fetched object's property block from nested message field 0xfe0028.
 * Echo the requested object id (STD_ID) plus the program type. */
static void send_obj_reply(void *self, const void *req)
{
    void *rep;
    u32 id = 0;

    if (!g_pon_props) {
        void *tmp = build_pon_reply(0);   /* fills g_pon_props_vec */

        (void)tmp;
    }
    rep = malloc(0x800);
    if (!rep) {
        return;
    }
    zero(rep, 0x800);
    MessageC1(rep);
    if (MsgHasU32(req, 0xfe0001)) {
        id = MsgGetU32(req, 0xfe0001);
    }
    MsgInsertU32(rep, 0xfe0001, id);
    MsgInsertU32(rep, 0xff001e, 0);
    MsgInsertU32(rep, 0xfe0013, 0);
    if (g_pon_props) {
        MsgInsertMessageId(rep, 0xfe0028, g_pon_props_vec);
        MsgInsertMessageId(rep, 0xfe0026, g_pon_props_vec);
        MsgInsertMessageId(rep, 0xfe001d, g_pon_props_vec);
    }
    reply_prepare(rep, req);
    HandlerSendMessage(self, rep);
    logmsg("pon-provider: getobj reply sent\n");
}

/* CMD_GETCOUNT 0xfe0015: official Handler::cmdGetCount (libumsg 0x34a6c)
 * replies with STD_OBJ_COUNT = handler->getCount(); libubox's AMap
 * getter (libubox 0x7bb8) returns this+0xa8.  Single-object PON page. */
static void send_count_reply(void *self, const void *req)
{
    void *rep = malloc(0x800);

    if (!rep) {
        return;
    }
    zero(rep, 0x800);
    MessageC1(rep);
    MsgInsertU32(rep, 0xfe0019, 1);
    reply_prepare(rep, req);
    HandlerSendMessage(self, rep);
    logmsg("pon-provider: getcount reply sent\n");
}

/* Scan a flattened nova message for a string field.
 *
 * A flat field is: 3-byte little-endian id, one type byte, then the value
 * (type 0x21 = string, one length byte; type 0x29 = nested flattened
 * message, also one length byte).  Console add/set sends PON properties at
 * the top level for settable descriptors; other menu classes nest them in
 * field 0x0a, so recurse into that payload. */
static int flat_find_str(const unsigned char *b, u32 n, u32 id, char *out,
                         u32 osz, int depth)
{
    u8 i0 = (u8)id, i1 = (u8)(id >> 8), i2 = (u8)(id >> 16);
    u32 p;

    (void)depth;
    /* The flat container interleaves many value types (string arrays,
     * u32, nested messages), so a sequential walk needs the full type
     * table.  PON fields are plain strings: find the exact 4-byte
     * {id, 0x21} pattern and decode its one-byte length. */
    for (p = 0; p + 5 <= n; p++) {
        u32 len, k;

        if (b[p] != i0 || b[p + 1] != i1 || b[p + 2] != i2 ||
            b[p + 3] != 0x21) {
            continue;
        }
        len = b[p + 4];
        if (p + 5 + len > n) {
            continue;
        }
        if (len >= osz) {
            len = osz - 1;
        }
        for (k = 0; k < len; k++) {
            out[k] = (char)b[p + 5 + k];
        }
        out[len] = 0;
        return 1;
    }
    return 0;
}

/* Locate a flattened u32 field.  u32_id values appear as the 3-byte id
 * followed by a type byte and four little-endian bytes; both the plain
 * 0x25 form and a 0x29/length-4 nested form are accepted. */
static int flat_find_u32(const unsigned char *b, u32 n, u32 id, u32 *out)
{
    u8 i0 = (u8)id, i1 = (u8)(id >> 8), i2 = (u8)(id >> 16);
    u32 p;

    for (p = 0; p + 8 <= n; p++) {
        if (b[p] != i0 || b[p + 1] != i1 || b[p + 2] != i2) {
            continue;
        }
        if (b[p + 3] == 0x25) {
            *out = (u32)b[p + 4] | ((u32)b[p + 5] << 8) |
                   ((u32)b[p + 6] << 16) | ((u32)b[p + 7] << 24);
            return 1;
        }
        if (b[p + 3] == 0x29 && b[p + 4] == 4 && p + 9 <= n) {
            *out = (u32)b[p + 5] | ((u32)b[p + 6] << 8) |
                   ((u32)b[p + 7] << 16) | ((u32)b[p + 8] << 24);
            return 1;
        }
    }
    return 0;
}

/* Apply the 24 console properties.  Console add/set and WinBox both carry
 * the 0x1f0.. ids at the top level; the old private 0xfe0100.. ids are
 * still accepted as a fallback for older package databases. */
static int pon_apply_flat(const unsigned char *flat, u32 len)
{
    u32 i;
    int changed = 0;

    if (!flat || !len) {
        return 0;
    }
    /* Resolve /etc/config/pon (or the mock path) before the first write;
     * cfg_load is otherwise only called from the getAll reply path. */
    cfg_load();
    for (i = 0; pon_map[i].id; i++) {
        char v[160];
        u32 cid = 0xfe0100 + i;
        int found;

        /* WP13-A: the set message carries the changed top-level fields
         * plus the nested props mirror from the last getall.  The legacy
         * 0xfe01xx ids inside that mirror can be stale (pre-edit); prefer
         * the real WinBox/CLI field id first. */
        found = flat_find_str(flat, len, pon_map[i].id, v, sizeof(v), 0);
        if (!found) {
            found = flat_find_str(flat, len, cid, v, sizeof(v), 0);
        }
        if (!found) {
            continue;
        }
        if (!validate_pon_field(pon_map[i].id, v)) {
            logkv("pon-provider: rejected field=", cid);
            logmsg("pon-provider: rejected value=");
            logmsg(v);
            logmsg("\n");
            continue;
        }
        if (cfg_set_one(pon_map[i].sec, pon_map[i].key, v) == 0) {
            changed++;
        }
    }
    /* Official PON property ids (identical validation to the legacy ids). */
    for (i = 0; official_map[i].id; i++) {
        char v[160];

        if (!flat_find_str(flat, len, official_map[i].id, v, sizeof(v), 0)) {
            continue;
        }
        if (!validate_pon_field(official_legacy_id(official_map[i].id), v)) {
            logkv("pon-provider: rejected official field=", official_map[i].id);
            continue;
        }
        if (cfg_set_one(official_map[i].sec, official_map[i].key, v) == 0) {
            changed++;
        }
    }
    {
        u32 val;

        if (flat_find_u32(flat, len, 0x13f5, &val)) {
            char v[24];
            int n = snprintf(v, sizeof(v), "%u", val);

            if (n > 0 && cfg_set_one("line0_omci", "omcc_version", v) == 0) {
                changed++;
            }
        }
    }
    for (i = 0; alias_map[i].id; i++) {
        u32 code;
        if (!flat_find_small(flat, len, alias_map[i].id, &code)) {
            continue;
        }
        if (code < 8 && alias_map[i].vals[code]) {
            if (cfg_set_one(alias_map[i].sec, alias_map[i].key,
                            alias_map[i].vals[code]) == 0) {
                changed++;
            }
        }
    }
    if (changed) {
        cfg_load();
        logkv("pon-provider: set fields=", (u32)changed);
    }
    return changed;
}

/*
 * Handle commands ourselves instead of the base Handler::handleCmd:
 * replyMessage on a bare nv::Handler loops in this RouterOS build.  The
 * wire reply is small and its shape is known: set the request id/type,
 * copy the request FROM path into TO, and send it.
 */
static void send_test_error(void *self, const void *req)
{
    unsigned char sb[8] __attribute__((aligned(4)));

    StringCtor(sb, "W10REPLYTEST", 12);
    HandlerReplyError(self, req, 0xfe0009, sb);
    StringFree(sb);
}

static void publish_pon_object(void *handler, u32 pid);

static int pon_handle_cmd(void *self, const void *msg, u32 cmd)
{
    static int republished;

    logkv("pon-provider: cmd=", cmd);
    if (!republished && cmd == 0xfe0004) {
        /* WP13-A probe: re-publish the AMap object once the client is
         * definitely connected, in case the startup publish was dropped by
         * a not-yet-ready mproxy. */
        republished = 1;
        logmsg("pon-provider: republish on first getall");
        publish_pon_object(self, PON_PROGRAM_ID);
    }
    pon_refresh("request");
    if (cmd == 0xfe0004) {               /* getall / get objects */
        send_pon_reply(self, msg);
    } else if (cmd == 0xfe0002) {        /* getobj: one object */
        send_obj_reply(self, msg);
    } else if (cmd == 0xfe0015) {        /* getcount */
        send_count_reply(self, msg);
    } else if (cmd == 0xfe0018) {        /* stop-getall: empty ack */
        send_empty_reply(self, msg);
    } else if (cmd == 0xfe0005 || cmd == 0xfe0003) {
        u32 flat[3] = { 0, 0, 0 };
        int changed;

        MessageFlatten((const void *)msg, flat);
        {
            int dfd = open("/ram/pon-set.bin", 0x241, 0644);
            if (dfd >= 0) {
                write(dfd, (const void *)(unsigned long)flat[0],
                      flat[1] - flat[0]);
                close(dfd);
            }
        }
        changed = pon_apply_flat(
            (const unsigned char *)(unsigned long)flat[0],
            flat[1] - flat[0]);
        /* Acknowledge first: the driver round trip must not delay the
         * console parser (netlink has a 300 ms receive timeout). */
        send_empty_reply(self, msg);
        if (changed) {
            logmsg("pon-provider: apply (direct driver)\n");
            pon_driver_apply();
        }
    }
    return 0;
}

/* Publish object (type=0, id=PON_OBJECT_ID) into mproxy's AMap.
 *
 * Field ids are from libubox/AMap::cmdAddObj and Handler::handle:
 *   0xff0007 command (0xfe0006 = add object)
 *   0xff001e object type
 *   0xfe0001 object id (W14-A: explicit, same id as the getall object)
 *   0xfe0026 object payload message
 *   0xff0001 destination handler list ([2] = mproxy)
 *
 * W14-A lifecycle fix: official AMap::cmdAddObj allocates a fresh id when
 * 0xfe0001 is absent (libubox 0x185c8; the id literal 0xfe0001 is read at
 * 0x189e4), and AMapMirror::notifyObj dedups only by 0xfe0001 (libumsg
 * 0x57a28).  A second registration with the same explicit id is rejected
 * with 0xfe0007 without creating an object, so the startup publish plus
 * the first-getall republish stay at exactly one AMap object and the
 * client mirror shows one row.
 */
static void zero(void *p, u32 n);

static void publish_pon_object(void *handler, u32 pid)
{
    void *msg = malloc(0x800);
    void *rep;

    if (!msg) {
        logmsg("pon-provider: publish malloc failed\n");
        return;
    }
    zero(msg, 0x800);
    MessageC1(msg);
    logmsg("pon-provider: publish: message constructed\n");
    MsgInsertU32(msg, 0xff0007, 0xfe0006); /* add object */
    (void)pid;
    MsgInsertU32(msg, 0xff001e, 0);       /* menu object type 0 */
    MsgInsertU32(msg, 0xfe0001, PON_OBJECT_ID); /* explicit object id */
    logmsg("pon-provider: publish: explicit id inserted\n");
    /* Official message_id payload: reuse the getall object's property
     * block (real config/status values) instead of the old placeholder
     * u32 fields, so a client that sees the AMap object before the first
     * getall still renders valid values.  build_pon_reply(0) fills
     * g_pon_props_vec. */
    rep = build_pon_reply(0);
    (void)rep;
    if (g_pon_props) {
        MsgInsertMessageId(msg, 0xfe0026, g_pon_props_vec);
        logmsg("pon-provider: publish: payload inserted\n");
    }
    logmsg("pon-provider: publish: insert dest\n");
    MsgAppendU32Array(msg, 0xff0001, 2);   /* destination: mproxy */
    logmsg("pon-provider: publish: fields inserted, sending\n");
    HandlerSendMessage(handler, msg);
    logmsg("pon-provider: AMap object publish sent\n");
    /* Leak msg/rep: ownership of a sent message is not documented, and
     * destroying it immediately may double-free (existing P0 behavior). */
}



static void zero(void *p, u32 n)
{
    unsigned char *b = p;
    while (n--) {
        *b++ = 0;
    }
}

/* ---- W10-C PON-state acquisition ordering ------------------------------
 * Boot #61 finding: the provider starts at ~16 s from the loader PRinf
 * entry, while airoha-xpon (ros.insmodpon, 45 s delay) creates the PON
 * objects at ~57 s.  A one-shot startup read is therefore empty.  Acquire
 * lazily on the first request and from a 5 s timer until the objects
 * appear; every getAll still reads the live debugfs state. */
static u32 g_pon_seen;
static u32 g_elapsed;
static u32 g_retries;

static int pon_objects_present(void)
{
    return access("/sys/kernel/debug/airoha-xpon-eth5/line", 0) == 0 ||
           access("/sys/class/net/eth5/xpon", 0) == 0 ||
           access("/ram/pon-mock/line", 0) == 0;
}

static void log_u32(const char *a, u32 v, const char *b)
{
    char x[16];
    char out[192];
    u32 n = 0, i = 0;

    do {
        x[i++] = (char)('0' + v % 10);
        v /= 10;
    } while (v && i < sizeof(x));
    while (a[n] && n < sizeof(out) - 1) {
        out[n] = a[n];
        n++;
    }
    while (i && n < sizeof(out) - 1) {
        out[n++] = x[--i];
    }
    for (i = 0; b[i] && n < sizeof(out) - 1; i++) {
        out[n++] = b[i];
    }
    out[n] = 0;
    if (logfd >= 0) {
        write(logfd, out, n);
    }
}

static void pon_acquire(const char *why)
{
    static char st[2048];

    if (g_pon_seen) {
        return;
    }
    g_pon_seen = 1;
    logmsg("pon-provider: PON objects present after ");
    log_u32("", g_elapsed, "s (");
    logmsg(why);
    logmsg("); state acquire\n");
    cfg_load();
    pon_status_json(st, sizeof(st));
    logmsg("pon-provider: state: ");
    logmsg(st);
    logmsg("\n");
}

static void pon_refresh(const char *why)
{
    if (g_pon_seen) {
        return;
    }
    if (pon_objects_present()) {
        pon_acquire(why);
    } else if ((++g_retries % 5) == 1) {
        logmsg("pon-provider: PON objects still absent (t=");
        log_u32("", g_elapsed, "s)\n");
    }
}

static void pon_alarm(int sig)
{
    (void)sig;
    g_elapsed += 5;
    pon_refresh("timer");
    alarm(5);
}

int main(int argc, char **argv)
{
    void *looper;
    void *handler;
    u32 *vt;
    u32 i;
    u32 pid = PON_PROGRAM_ID;

    if (argc > 1) {
        pid = (u32)atoi(argv[1]);
    }

    logfd = open("/ram/pon-provider.log", 0x241 /* O_WRONLY|O_CREAT|O_APPEND */, 0644);
    logmsg("pon-provider: start\n");

    looper = malloc(0x800);
    if (!looper) {
        logmsg("pon-provider: looper malloc failed\n");
        return 1;
    }
    zero(looper, 0x800);
    /* a1 = 0: create the loader socket; a2..a27: handler ids to register
     * with the loader.  PON's program id must be in this list. */
    LooperC2(looper, 0, pid, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    logmsg("pon-provider: looper constructed\n");

    handler = malloc(0x200);
    if (!handler) {
        logmsg("pon-provider: handler malloc failed\n");
        return 1;
    }
    zero(handler, 0x200);
    HandlerC1(handler);

    /* Copy the official vtable and replace three slots.  The object vptr
     * points at the first virtual slot (symbol + 8). */
    vt = (u32 *)malloc(64 * sizeof(u32));
    if (!vt) {
        logmsg("pon-provider: vtable malloc failed\n");
        return 1;
    }
    for (i = 0; i < 43; i++) {
        vt[i] = handler_vtable[i];
    }
    vt[6] = (u32)(unsigned long)pon_handle;        /* +0x18 handle */
    vt[9] = (u32)(unsigned long)pon_handle_cmd;    /* +0x24 handleCmd */
    *(u32 **)handler = &vt[2];

    /* Loader strips the program/peer id from the path before forwarding; the
     * remaining first element is the local handler id.  The PON page's object
     * id is 0, so the main handler must be registered as 0. */
    LooperAddHandler(looper, 0, handler);
    logkv("pon-provider: hasHandler0=",
          (u32)LooperHasHandler(looper, 0));
    logmsg("pon-provider: handler added, running\n");
    g_elapsed = 0;
    if (pon_objects_present()) {
        pon_acquire("startup");
    } else {
        logmsg("pon-provider: PON objects absent at start; acquire deferred\n");
        signal(SIGALRM, pon_alarm);
        alarm(5);
    }
    publish_pon_object(handler, pid);
    /* Diagnostic self-dispatch disabled: with the real loader the handler
     * receives live traffic, and injecting a synthetic getall into the
     * official state machine can leave it spinning. */
    LooperRun(looper);
    logmsg("pon-provider: looper returned\n");
    return 0;
}
