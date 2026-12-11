// SPDX-License-Identifier: GPL-2.0
/*
 * /dev/flash - RouterOS flash.ko replacement (misc 10:248).
 *
 * The original is a wrapper around the board flash driver.  The userland
 * only needs a small part of it: loader asks for the configuration size and
 * a 4-byte hardware id.  Unknown ioctls are logged so the next missing piece
 * shows up in dmesg instead of silently failing.
 */
#include <linux/module.h>
#include <linux/miscdevice.h>
#include <linux/fs.h>
#include <linux/uaccess.h>
#include <linux/slab.h>
#include <linux/string.h>
#include <linux/sched.h>

#include "roscompat.h"

#define RS_FLASH_MINOR		248
#define RS_FLASH_BUF_SIZE	4096

/*
 * Optional board seed for the RouterBOOT soft-config area (license key
 * block plus the 20-byte hardware record that keys the software-id).
 *
 * The header is generated on the build host from a donor RouterBOARD
 * dump (tools/gen_roscompat_seed.py) and is deliberately not tracked in
 * git: it carries license key material.  Without a seed the module keeps
 * the old behaviour (zeroed config, "no key installed").
 */
#if defined(__has_include)
# if __has_include("roscompat_seed.h")
#  include "roscompat_seed.h"
#  define RS_HAVE_BOARD_SEED 1
# endif
#endif

#ifndef RS_SEED_HW_ID
#define RS_SEED_HW_ID 0x4b415833	/* "KAX3" */
#endif

/* loader reads this to build its dynId; keep it stable across boots */
static unsigned int hw_id = RS_SEED_HW_ID;
module_param(hw_id, uint, 0444);
MODULE_PARM_DESC(hw_id, "4-byte hardware id returned by ioctl 0x80044604");

/* 0x4601: original returns min(soft config size, 4096) */
static unsigned int cfg_size = RS_FLASH_BUF_SIZE;
module_param(cfg_size, uint, 0444);
MODULE_PARM_DESC(cfg_size, "flash configuration size returned by ioctl 0x4601");

/* Board name read by libumsg getBoardName() through _IOR('F',5,32).  The
 * real flash.ko returns the board name string stored in the RouterBOOT
 * area; QEMU has no such area, but supplying the product name here makes
 * /system/resource report the right board-name instead of the "arm64"
 * fallback. */
static char *board_name = "openwrt-ipq6010";
module_param(board_name, charp, 0444);
MODULE_PARM_DESC(board_name, "board name returned by ioctl 0x80204605");

static u8 *rs_flash_buf;

/* RouterOS flash ABI (from flash.ko flash_ioctl disassembly) */
#define RS_FLASH_GET_CFG_SIZE	0x4601		/* _IO('F', 1) */
#define RS_FLASH_GET_HW_ID	0x80044604	/* _IOR('F', 4, 4) */
#define RS_FLASH_READ_CFG	0x90004602	/* _IOR('F', 2, 4096) */
#define RS_FLASH_WRITE_CFG	0x50004603	/* _IOW('F', 3, 4096) */
#define RS_FLASH_READ_INFO	0x8014460d	/* _IOR('F', 13, 20) */
#define RS_FLASH_READ_INFO32	0x80204605	/* _IOR('F', 5, 32) */
#define RS_FLASH_RW4		0xc0044626	/* _IOWR('F', 38, 4) */
#define RS_FLASH_CTL_2B		0x462b		/* _IO('F', 43) */
#define RS_FLASH_HARD_GET_13	0x460a		/* _IO('F', 10) */
#define RS_FLASH_SOFT_GET_0F	0x4624		/* _IO('F', 36) */
#define RS_FLASH_SOFT_GET_17	0x462f		/* _IO('F', 47) */
#define RS_FLASH_CALDATA_ID	0x4631		/* _IO('F', 49) */
#define RS_FLASH_CALDATA_VALID	0x4639		/* _IO('F', 57) */
#define RS_FLASH_LOCK_INFO	0x4638		/* _IO('F', 56) */

#define RS_FLASH_INFO_SIZE	20
#define RS_FLASH_INFO32_SIZE	32
#define RS_FLASH_SOFT_MAGIC	0x74666f53	/* "Soft" little-endian */

/* Log cmd + issuer process for every flash ioctl (0 = silent).  Used to
 * identify the official userspace consumer of a command; off by default. */
static bool debug_ioctl;
module_param(debug_ioctl, bool, 0644);
MODULE_PARM_DESC(debug_ioctl, "log every /dev/flash ioctl with the issuing task");

static int rs_zero_to_user(unsigned long arg, size_t len)
{
	u8 b[64];

	if (len > sizeof(b))
		return -EINVAL;
	memset(b, 0, len);
	if (copy_to_user((void __user *)arg, b, len))
		return -EFAULT;
	/* read-style commands return the copied length in flash.ko */
	return (int)len;
}

static int rs_sink_from_user(unsigned long arg, size_t len)
{
	u8 b[64];

	if (len > sizeof(b))
		return -EINVAL;
	return copy_from_user(b, (void __user *)arg, len) ? -EFAULT : 0;
}

/*
 * RouterOS soft-config value lookup (flash.ko 0x4623/0x4624/0x462e/0x462f).
 *
 * The soft-config area starts with the "Soft" magic, followed by entries
 * {u32 header: id in bits 0..15, byte length in bits 16..31} and the
 * payload words.  flash.ko advances by 1 + len/4 dwords per entry.
 *
 * roscompat exposes the RouterBOOT license block at offset 0 (keyman
 * READ_CFG); it carries no Soft magic, so every lookup answers 0 exactly
 * like an unprovisioned soft config on an official device.
 */
static u32 rs_flash_soft_get(u16 id)
{
	const u32 *p = (const u32 *)rs_flash_buf;
	unsigned int i;

	if (!rs_flash_buf || p[0] != RS_FLASH_SOFT_MAGIC)
		return 0;
	for (i = 2; i < RS_FLASH_BUF_SIZE / sizeof(u32);
	     i += 1 + (p[i] >> 18)) {
		u32 hdr = p[i];
		u16 entry = hdr & 0xffff;

		if (entry == 0)
			break;
		if (entry == id)
			return (i + 1 < RS_FLASH_BUF_SIZE / sizeof(u32)) ?
				p[i + 1] : 0;
	}
	return 0;
}

static long rs_flash_ioctl(struct file *file, unsigned int cmd, unsigned long arg)
{
	if (debug_ioctl)
		pr_info("roscompat: flash ioctl %#x comm=%s pid=%d\n",
			cmd, current->comm, task_pid_nr(current));
	switch (cmd) {
	case RS_FLASH_GET_CFG_SIZE:
		return min_t(unsigned int, cfg_size, RS_FLASH_BUF_SIZE);
	case RS_FLASH_GET_HW_ID: {
		u32 id = hw_id;

		if (copy_to_user((void __user *)arg, &id, sizeof(id)))
			return -EFAULT;
		return 0;
	}
	case RS_FLASH_READ_CFG:
		if (copy_to_user((void __user *)arg, rs_flash_buf,
				 RS_FLASH_BUF_SIZE))
			return -EFAULT;
		/* original returns the copied length */
		return RS_FLASH_BUF_SIZE;
	case RS_FLASH_WRITE_CFG:
		if (copy_from_user(rs_flash_buf, (void __user *)arg,
				   RS_FLASH_BUF_SIZE))
			return -EFAULT;
		return 0;
	case RS_FLASH_CTL_2B:
		return 0;
	/* RouterOS soft/hard config getters (flash.ko switch).  No hard
	 * config exists on this board, so 0x460a (hard id 0x13) answers 0
	 * and 0x4638 (hard id 0x24 lock info) reports -ENOENT, exactly like
	 * an official unit whose hard-config area lacks those records. */
	case RS_FLASH_HARD_GET_13:
		return 0;
	case RS_FLASH_SOFT_GET_0F:
		return (int)rs_flash_soft_get(0x0f);
	case RS_FLASH_SOFT_GET_17:
		return (int)rs_flash_soft_get(0x17);
	/* flash.ko 0x4631 returns the current caldata id only when the hard
	 * config carries radio calibration data (cr_radio_data_ptr with the
	 * "DRE" magic); without it the official handler also answers 0.
	 * XG-040G-MD has no radio, and the Board #83 dmesg shows the
	 * traffic-generator path issuing this four times per operation. */
	case RS_FLASH_CALDATA_ID:
		return 0;
	/* flash.ko 0x4639: probe_er_radio_data(id, id) != 0.  No radio data
	 * on this board, so the official answer is "invalid" (0). */
	case RS_FLASH_CALDATA_VALID:
		return 0;
	case RS_FLASH_LOCK_INFO:
		return -ENOENT;
	case RS_FLASH_READ_INFO: {
#ifdef RS_HAVE_BOARD_SEED
		if (copy_to_user((void __user *)arg, rs_seed_hwinfo,
				 RS_FLASH_INFO_SIZE))
			return -EFAULT;
#else
		u8 info[RS_FLASH_INFO_SIZE] = { 0 };

		if (copy_to_user((void __user *)arg, info, sizeof(info)))
			return -EFAULT;
#endif
		return RS_FLASH_INFO_SIZE;
	}
	case RS_FLASH_READ_INFO32: {
		u8 info[RS_FLASH_INFO32_SIZE] = { 0 };
		size_t n;

		if (board_name) {
			n = strlen(board_name);
			if (n > sizeof(info) - 1)
				n = sizeof(info) - 1;
			memcpy(info, board_name, n);
		}
		if (copy_to_user((void __user *)arg, info, sizeof(info)))
			return -EFAULT;
		return RS_FLASH_INFO32_SIZE;
	}
	case RS_FLASH_RW4: {
		/* Request: {u16 size, u16 id}; response: {u16 length} followed
		 * by the setting data at +4.  There is no RouterBOOT
		 * soft-config store behind this device, so report a
		 * zero-length setting.
		 *
		 * Do not return rs_flash_buf here: with the license seed
		 * loaded it starts with ff ff ff ff ff ff, which libumsg's
		 * isBoardMac() reads as board MAC ff:ff:ff:ff:ff:ff and MAC
		 * count 0xffffffff.  bridge2 then burns ~4.3e9
		 * compare/increment iterations (minutes of 100% CPU) on every
		 * bridge-port add and the configuration worker wedges.
		 * Before the seed the buffer was all zeros, and a
		 * zero-length answer reproduces exactly that behaviour. */
		u16 len = 0;

		if (put_user(len, (u16 __user *)arg))
			return -EFAULT;
		return 0;
	}
	case 0x80204636: {	/* _IOR('F',54,32) */
		u8 b[32] = { 0 };

		if (copy_to_user((void __user *)arg, b, sizeof(b)))
			return -EFAULT;
		return sizeof(b);
	}
	case 0x80104608: {	/* _IOR('F',8,16) */
		u8 b[16] = { 0 };

		if (copy_to_user((void __user *)arg, b, sizeof(b)))
			return -EFAULT;
		return sizeof(b);
	}
	case 0x80084606: {	/* _IOR('F',6,8) */
		u8 b[8] = { 0 };

		if (copy_to_user((void __user *)arg, b, sizeof(b)))
			return -EFAULT;
		return sizeof(b);
	}
	case 0x4627:		/* _IO('F',39) */
	case 0x462e:		/* _IO('F',46) */
		return 0;
	case 0x40084622: {	/* _IOW('F',34,8) */
		u8 b[8];

		return copy_from_user(b, (void __user *)arg, sizeof(b)) ?
			-EFAULT : 0;
	}
	/* Remaining flash.ko commands: opaque board/bootloader blobs.  The
	 * userland expects the transfer to succeed; zeros are the safe
	 * "not provisioned" value. */
	case 0x90004621:	/* _IOR('F',33,4096) */
		if (copy_to_user((void __user *)arg, rs_flash_buf,
				 RS_FLASH_BUF_SIZE))
			return -EFAULT;
		return RS_FLASH_BUF_SIZE;
	case 0x8010463a: /* returns copied length */	/* _IOR('F',58,16) */
		return rs_zero_to_user(arg, 16);
	case 0x80104630: /* returns copied length */	/* _IOR('F',48,16) */
		return rs_zero_to_user(arg, 16);
	case 0x800c4628: /* returns copied length */	/* _IOR('F',40,12) */
		return rs_zero_to_user(arg, 12);
	case 0x8008463e: /* returns copied length */	/* _IOR('F',62,8) */
		return rs_zero_to_user(arg, 8);
	case 0x80084609: /* returns copied length */	/* _IOR('F',9,8) */
		return rs_zero_to_user(arg, 8);
	case 0x8006463d: /* returns copied length */	/* _IOR('F',61,6) */
		return rs_zero_to_user(arg, 6);
	case 0x4010463c:	/* _IOW('F',60,16) */
		return rs_sink_from_user(arg, 16);
	case 0x400c460c:	/* _IOW('F',12,12) */
		return rs_sink_from_user(arg, 12);
	case 0x40084607:	/* _IOW('F',7,8) */
		return rs_sink_from_user(arg, 8);
	case 0x40044625:	/* _IOW('F',37,4) */
		return rs_sink_from_user(arg, 4);
	case 0xc010463b:	/* _IOWR('F',59,4096) */
		return rs_sink_from_user(arg, RS_FLASH_BUF_SIZE);
	case 0x4623:		/* _IO('F',35) */
		return 0;
	default:
		/* Do not fail callers on an unknown board probe; log it so the
		 * next missing command is visible in dmesg. */
		pr_info_ratelimited("roscompat: flash unknown ioctl %#x\n", cmd);
		/* original default branch returns -EINVAL */
		return -EINVAL;
	}
}

static const struct file_operations rs_flash_fops = {
	.owner		= THIS_MODULE,
	.unlocked_ioctl	= rs_flash_ioctl,
	.compat_ioctl	= rs_flash_ioctl,
	.llseek		= default_llseek,
};

static struct miscdevice rs_flash_dev = {
	.minor	= RS_FLASH_MINOR,
	.name	= "flash",
	.fops	= &rs_flash_fops,
	.mode	= 0600,
};

int rs_flash_init(void)
{
	int err;

	rs_flash_buf = kzalloc(RS_FLASH_BUF_SIZE, GFP_KERNEL);
	if (!rs_flash_buf)
		return -ENOMEM;
#ifdef RS_HAVE_BOARD_SEED
	/* RouterBOOT soft-config area, offset 0: the license state block.
	 * keyman reads it through READ_CFG and parses the key at +0x10. */
	memcpy(rs_flash_buf, rs_seed_cfg,
	       min_t(size_t, sizeof(rs_seed_cfg), RS_FLASH_BUF_SIZE));
	pr_info("roscompat: flash license seed loaded\n");
#endif
	err = misc_register(&rs_flash_dev);
	if (err) {
		kfree(rs_flash_buf);
		rs_flash_buf = NULL;
		return err;
	}
	return 0;
}

void rs_flash_exit(void)
{
	misc_deregister(&rs_flash_dev);
	kfree(rs_flash_buf);
	rs_flash_buf = NULL;
}
