// SPDX-License-Identifier: GPL-2.0
/*
 * m89f1_probe.c - kretprobe instrumentation for the RouterOS mesh 0x89f1
 * ioctl, following the WP12O/ppp_lifecycle module-symbol approach.
 *
 * Why this shape:
 *  - CONFIG_KALLSYMS_ALL is not set, but module kallsyms still carries every
 *    module text symbol.  This kernel's kallsyms_lookup_name() falls back to
 *    module_kallsyms_lookup_name(), so register_kretprobe() with a plain
 *    symbol_name finds functions inside switch.ko without any address
 *    hardcoding and without kallsyms_lookup_name() being exported.
 *  - The port handler switch_port_siocdevprivate(dev, ifr, data, cmd) takes
 *    cmd in the 4th argument register (x3).
 *  - The master handler switch_ioctl(dev, ifr, cmd) takes cmd in x2.  It is
 *    the frozen handler reached by the en7581 master ndo_siocdevprivate
 *    route, and it is EXPORT_SYMBOL()ed.
 *  - entry_handler() returns non-zero for non-0x89f1 commands, so the return
 *    probe is installed only for the command under investigation; the
 *    captured return value is printed with a stable M89F1 tag.
 *
 * RAM-only board use: insmod after switch.ko; rmmod when finished.  No state
 * is stored in the switch driver and no behavior is modified.
 */
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/kprobes.h>
#include <linux/ptrace.h>
#include <linux/netdevice.h>
#include <linux/if.h>
#include <linux/atomic.h>
#include <linux/string.h>

#define M89F1_CMD	0x89f1

struct m89_cap {
	char devname[IFNAMSIZ];
	const char *tag;
	u32 cmd;
	u32 cmd_arg;
	unsigned long ifr;
	unsigned long data;
};

struct m89_probe {
	struct kretprobe rp;
	const char *tag;
	int cmd_arg;
};

static struct m89_probe m89_port_probe;
static struct m89_probe m89_master_probe;
static bool m89_master_ok;

static char *port_symbol = "switch_port_siocdevprivate";
static char *master_symbol = "switch_ioctl";
module_param(port_symbol, charp, 0444);
module_param(master_symbol, charp, 0444);
MODULE_PARM_DESC(port_symbol, "port ndo_siocdevprivate symbol (default switch_port_siocdevprivate)");
MODULE_PARM_DESC(master_symbol, "master ioctl symbol (default switch_ioctl)");

static atomic64_t m89_hits = ATOMIC64_INIT(0);
static atomic64_t m89_rets = ATOMIC64_INIT(0);

/*
 * CONFIG_KRETPROBE_ON_RETHOOK=y in the #147 build: struct kretprobe_instance
 * has no back-pointer to the kretprobe, so each probe gets its own entry
 * handler wrapper that supplies its m89_probe.  The return handler only needs
 * the captured data, which carries the tag.
 */
static int m89_entry_common(struct kretprobe_instance *ri, struct pt_regs *regs,
			    struct m89_probe *p)
{
	struct m89_cap *cap = (struct m89_cap *)ri->data;
	struct net_device *nd;
	unsigned long dev, cmd;

	cmd = regs_get_kernel_argument(regs, p->cmd_arg);
	if ((u32)cmd != M89F1_CMD)
		return 1;	/* not our command: do not install a return probe */

	dev = regs_get_kernel_argument(regs, 0);
	cap->tag = p->tag;
	cap->cmd = (u32)cmd;
	cap->cmd_arg = (u32)p->cmd_arg;
	cap->ifr = regs_get_kernel_argument(regs, 1);
	cap->data = regs_get_kernel_argument(regs, 2);
	nd = (struct net_device *)dev;
	if (nd)
		strscpy(cap->devname, nd->name, IFNAMSIZ);
	else
		strscpy(cap->devname, "-", IFNAMSIZ);

	atomic64_inc(&m89_hits);
	pr_info("M89F1 enter tag=%s dev=%s cmd=%#x ifr=%#lx arg2=%#lx\n",
		p->tag, cap->devname, cap->cmd, cap->ifr, cap->data);
	return 0;
}

static int m89_entry_port(struct kretprobe_instance *ri, struct pt_regs *regs)
{
	return m89_entry_common(ri, regs, &m89_port_probe);
}

static int m89_entry_master(struct kretprobe_instance *ri, struct pt_regs *regs)
{
	return m89_entry_common(ri, regs, &m89_master_probe);
}

static int m89_ret_common(struct kretprobe_instance *ri, struct pt_regs *regs)
{
	struct m89_cap *cap = (struct m89_cap *)ri->data;
	/*
	 * Both handlers return int.  On arm64 the callee writes w0, so x0
	 * holds a zero-extended 32-bit result; cast to int to print -EINVAL
	 * as -22 rather than 4294967274.
	 */
	int rc = (int)regs_return_value(regs);

	atomic64_inc(&m89_rets);
	pr_info("M89F1 ret tag=%s dev=%s cmd=%#x rc=%d (%#x)\n",
		cap->tag, cap->devname, cap->cmd, rc, (unsigned int)rc);
	return 0;
}

static int __init m89_register_one(struct m89_probe *p, const char *sym,
				   const char *tag, int cmd_arg,
				   kretprobe_handler_t entry)
{
	int ret;

	memset(p, 0, sizeof(*p));
	p->rp.kp.symbol_name = sym;
	p->rp.entry_handler = entry;
	p->rp.handler = m89_ret_common;
	p->rp.data_size = sizeof(struct m89_cap);
	p->rp.maxactive = 64;
	p->tag = tag;
	p->cmd_arg = cmd_arg;

	ret = register_kretprobe(&p->rp);
	if (ret)
		return ret;

	pr_info("M89F1 probe tag=%s sym=%s cmd_arg=%d addr=%px\n",
		tag, sym, cmd_arg, p->rp.kp.addr);
	return 0;
}

static int __init m89_init(void)
{
	int ret;

	ret = m89_register_one(&m89_port_probe, port_symbol, "port", 3,
			       m89_entry_port);
	if (ret) {
		pr_err("M89F1 cannot register port kretprobe sym=%s ret=%d\n",
		       port_symbol, ret);
		return ret;
	}

	ret = m89_register_one(&m89_master_probe, master_symbol, "master", 2,
			       m89_entry_master);
	if (ret)
		pr_warn("M89F1 master probe unavailable sym=%s ret=%d\n",
			master_symbol, ret);
	else
		m89_master_ok = true;

	pr_info("M89F1 probe ready port=1 master=%d\n", m89_master_ok ? 1 : 0);
	return 0;
}

static void __exit m89_exit(void)
{
	if (m89_master_ok)
		unregister_kretprobe(&m89_master_probe.rp);
	unregister_kretprobe(&m89_port_probe.rp);
	pr_info("M89F1 probe exit hits=%lld rets=%lld\n",
		atomic64_read(&m89_hits), atomic64_read(&m89_rets));
}

module_init(m89_init);
module_exit(m89_exit);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("RouterOS mesh 0x89f1 kretprobe instrumentation (test asset)");
MODULE_AUTHOR("XG-040G-MD porting project");
