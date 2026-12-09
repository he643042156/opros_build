/*
 * W10-A RouterOS 7.26beta7 loader/mproxy/parser table patch for the PON
 * provider.  RAM only; official files on disk are unchanged.
 *
 * Constants recovered from the shipped 7.26beta7 libumsg.so via REA:
 *   _ZTVN2nv7HandlerE        static VA 0x8ba34
 *   nv::handler_info::each(PRinf)  base 0x863dc, stride 0x1c, 137 entries
 *   nv::handler_info::each(HDinf)  base 0x872d8, stride 0x38, 298 entries
 * (REA decompile-index: libumsg 0x6f478 / 0x6f4c8; the Ghidra listing shows
 * these table addresses +0x10000 due to its ET_DYN image base; the file and
 * therefore the runtime VAs are the values above.)
 *
 * Slot choices (safe, verified against PRinf/HDinf dumps and main-DB marks):
 *   PRinf[126] 'ssltest' pid 0xa2  - binary absent, pid unused by any menu
 *   HDinf[70]  'gasprofile'       - not in PRinf, path NULL, dead entry
 * The provider gets program id 0x6c (unused in PRinf) and local handler 0.
 */
typedef unsigned int u32;
typedef unsigned long ulong;

extern void *dlopen(const char *path, int mode);
extern void *dlsym(void *handle, const char *name);
extern int mprotect(void *addr, ulong len, int prot);
extern int getpagesize(void);
extern int open(const char *path, int flags, ...);
extern int read(int fd, void *buf, u32 len);
extern int close(int fd);
extern int write(int fd, const void *buf, u32 len);
extern u32 strlen(const char *s);

#define RTLD_NOW 2
#define PROT_READ 1
#define PROT_WRITE 2

#define LIBUMSG_VTABLE_HANDLER 0x8ba34UL
#define PRINF_BASE 0x863dcUL
#define PRINF_STRIDE 0x1cUL
#define PRINF_COUNT 137UL
#define PRINF_SLOT 126UL
#define HDINF_BASE 0x872d8UL
#define HDINF_STRIDE 0x38
#define HDINF_COUNT 298UL
#define HDINF_COUNT 298UL
#define HDINF_SLOT 70UL
#define PON_PROGRAM_ID 0x6cUL

static const char pon_prog_name[] = "pon-provider";
static const char pon_cli_path[] = "/interface/ethernet/pon/config";

static int logfd = -1;

static void logmsg(const char *s)
{
    if (logfd >= 0) {
        write(logfd, s, strlen(s));
    }
}

static int is_target(void)
{
    char b[32];
    int fd = open("/proc/self/comm", 0);
    int n;

    if (fd < 0) {
        return 0;
    }
    n = read(fd, b, sizeof(b) - 1);
    close(fd);
    if (n <= 0) {
        return 0;
    }
    b[n] = 0;
    if (n && b[n - 1] == '\n') {
        b[n - 1] = 0;
    }
    if (b[0] == 'l' && b[1] == 'o' && b[2] == 'a' && b[3] == 'd' &&
        b[4] == 'e' && b[5] == 'r' && b[6] == 0) {
        return 1;
    }
    if (b[0] == 'm' && b[1] == 'p' && b[2] == 'r' && b[3] == 'o' &&
        b[4] == 'x' && b[5] == 'y' && b[6] == 0) {
        return 2;
    }
    if (b[0] == 'p' && b[1] == 'a' && b[2] == 'r' && b[3] == 's' &&
        b[4] == 'e' && b[5] == 'r' && b[6] == 0) {
        return 3;
    }
    return 0;
}

__attribute__((constructor))
static void pon_table_init(void)
{
    void *h;
    void *vt;
    char *base;
    ulong page, start, end;
    u32 *pr;
    u32 *pe;
    u32 *hd;
    u32 *net = 0;
    u32 *mp = 0;
    u32 i;
    int role = is_target();

    if (!role) {
        return;
    }
    logfd = open(role == 3 ? "/ram/pon-parser-table.log"
                           : "/ram/pon-table.log",
                 0x441 /* WRONLY|CREAT|APPEND */, 0644);
    logmsg("w10a-table: start\n");

    h = dlopen("libumsg.so", RTLD_NOW);
    if (!h) {
        h = dlopen("/lib/libumsg.so", RTLD_NOW);
    }
    if (!h) {
        logmsg("w10a-table: dlopen failed\n");
        return;
    }
    vt = dlsym(h, "_ZTVN2nv7HandlerE");
    if (!vt) {
        logmsg("w10a-table: vtable not found\n");
        return;
    }
    base = (char *)vt - LIBUMSG_VTABLE_HANDLER;

    page = (ulong)getpagesize();
    start = ((ulong)(base + PRINF_BASE)) & ~(page - 1);
    end = ((ulong)(base + HDINF_BASE + HDINF_STRIDE * HDINF_COUNT) + page - 1) & ~(page - 1);
    if (mprotect((void *)start, end - start, PROT_READ | PROT_WRITE) != 0) {
        logmsg("w10a-table: mprotect failed\n");
        return;
    }

    pr = (u32 *)(base + PRINF_BASE);
    for (i = 0; i < PRINF_COUNT; i++) {
        u32 *p = pr + i * (PRINF_STRIDE / 4);
        const char *s = (const char *)p[0];
        u32 len = p[1];

        if (!s) {
            continue;
        }
        if (len == 3 && s[0] == 'n' && s[1] == 'e' && s[2] == 't') {
            net = p;
        }
        if (len == 6 && s[0] == 'm' && s[1] == 'p' && s[2] == 'r' &&
            s[3] == 'o' && s[4] == 'x' && s[5] == 'y') {
            mp = p;
        }
    }
    if (!net || !mp) {
        logmsg("w10a-table: net/mproxy not found\n");
        return;
    }

    pe = pr + PRINF_SLOT * (PRINF_STRIDE / 4);
    pe[0] = (u32)(ulong)pon_prog_name;
    pe[1] = 12;
    pe[2] = PON_PROGRAM_ID;
    pe[3] = net[3];   /* enabled licence feature pointer */
    pe[4] = mp[4];    /* scheduler flags */
    pe[5] = mp[5];

    hd = (u32 *)(base + HDINF_BASE + HDINF_SLOT * HDINF_STRIDE);
    hd[0] = (u32)(ulong)pe;
    hd[1] = (u32)(ulong)pon_prog_name;
    hd[2] = 12;
    hd[3] = (u32)(ulong)pon_cli_path;
    hd[4] = (u32)strlen(pon_cli_path);
    /* 64-bit handler id {lo,hi}: hi = ((program+1)<<8) | object 0 */
    hd[0x20 / 4] = 0;
    hd[0x24 / 4] = (u32)(((PON_PROGRAM_ID + 1) << 8) | 0);

    logmsg("w10a-table: PRinf/HDinf patched\n");
}
