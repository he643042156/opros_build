#!/usr/bin/env python3
# XG040G-MFC-VENDOR-ABI -- apply the dual-ABI MFC compat amendment.
# Usage: apply_mfc_abi.py <ipmr.c> <ip6mr.c>
# Idempotent: refuses to run twice (marker check).
import re
import sys

IPMR_MARK = "XG040G-MFC-VENDOR-ABI (v4)"
IP6MR_MARK = "XG040G-MFC-VENDOR-ABI (v6)"

V4_HELPERS = r'''
/*
 * XG040G-MFC-VENDOR-ABI (v4) -- RouterOS compact MFC setsockopt ABI.
 *
 * Official RouterOS 7.26beta7 ipmr is a vendor patch of the 5.6.3 tree.  Its
 * MRT_ADD_MFC / MRT_DEL_MFC / MRT_ADD_MFC_PROXY / MRT_DEL_MFC_PROXY payload
 * is a compact private layout, not struct mfcctl:
 *
 *   struct ros_mfcctl_v4 {           // 0x20-byte header
 *           __be32 origin;           // 0x00
 *           __be32 mcastgrp;         // 0x04
 *           __u16  parent;           // 0x08
 *           __u8   reserved[18];     // 0x0A..0x1B (route zeroes 0x0C..0x1B)
 *           __u32  olist_count;      // 0x1C
 *           __u32  olist[];          // 0x20, vif indices (not a bitmask)
 *   };
 *
 * REA evidence (official Image726.elf, sha256 2c79f464...):
 *   ip_mroute_setsockopt @0x6d16b4: requires optlen > 0x1F and copies 0x20
 *                                   bytes; non-proxy parent = -1, proxy
 *                                   parent = u16@0x08
 *   ipmr_mfc_add          @0x6d0838: count = u32@0x1C, parent = u16@0x08,
 *                                   olist user pointer = optval + 0x20
 *   olist parser          @0x6d29c8: copies count*4 bytes, one u32 vif per
 *                                   entry, per-entry vif lookup
 *   ipmr_mfc_delete       @0x6d13d8: lookup/delete by (origin, mcastgrp)
 *
 * The compact ABI carries no per-vif TTL threshold: an entry forwards out
 * every listed vif.  Map it onto mainline mfcc_ttls[vif] = 1, the canonical
 * mrouted threshold ("forward while TTL > 1").  Entries outside
 * [0, MAXVIFS) are ignored; an unresolved vif in the vendor olist ends up as
 * a NULL slot and has the same "no output" effect.
 *
 * The mainline struct mfcctl stays accepted.  The only length both ABIs can
 * present is sizeof(struct mfcctl) == 60 (a compact frame with 7 olist
 * entries); ros_mfc_v4_is_compact() disambiguates that case by content.
 */
#define ROS_MFC_V4_HDR_LEN	0x20
#define ROS_MFC_V4_COLLIDE_OLIST \
	((sizeof(struct mfcctl) - ROS_MFC_V4_HDR_LEN) / sizeof(__u32))

struct ros_mfcctl_v4 {
	__be32	origin;
	__be32	mcastgrp;
	__u16	parent;
	__u8	reserved[18];
	__u32	olist_count;
	__u32	olist[];
};

static bool ros_mfc_v4_is_compact(sockptr_t optval)
{
	struct ros_mfcctl_v4 h;
	__u32 olist[ROS_MFC_V4_COLLIDE_OLIST];
	bool any = false;
	int i;

	if (copy_from_sockptr(&h, optval, sizeof(h)))
		return false;
	if (h.olist_count != ROS_MFC_V4_COLLIDE_OLIST)
		return false;
	/* A mainline frame uses 0x0C..0x1B for mfcc_ttls[2..17]; RouterOS
	 * leaves that area zero. */
	for (i = 0x0C; i < ROS_MFC_V4_HDR_LEN; i++)
		if (((__u8 *)&h)[i])
			return false;
	if (copy_from_sockptr_offset(olist, optval, ROS_MFC_V4_HDR_LEN,
				     sizeof(olist)))
		return false;
	for (i = 0; i < ARRAY_SIZE(olist); i++) {
		if (olist[i] >= MAXVIFS)
			return false;
		if (olist[i])
			any = true;
	}
	/* A 7-entry compact list holds distinct vif indices, so it cannot be
	 * all zero; a mainline frame with mfcc_ttls[18] == 7 and an otherwise
	 * empty ttls[] array looks exactly like that. */
	return any;
}

static int ros_mfc_v4_add(struct net *net, struct mr_table *mrt,
			  sockptr_t optval, int mrtsock, int parent)
{
	struct ros_mfcctl_v4 h;
	struct mfcctl mfc;
	__u32 *olist = NULL;
	u32 i, count;
	int ret;

	if (copy_from_sockptr(&h, optval, sizeof(h)))
		return -EFAULT;
	count = h.olist_count;
	memset(&mfc, 0, sizeof(mfc));
	mfc.mfcc_origin.s_addr = h.origin;
	mfc.mfcc_mcastgrp.s_addr = h.mcastgrp;
	mfc.mfcc_parent = h.parent;
	if (count) {
		olist = kmalloc_array(count, sizeof(*olist), GFP_KERNEL);
		if (!olist)
			return -ENOMEM;
		if (copy_from_sockptr_offset(olist, optval, ROS_MFC_V4_HDR_LEN,
					     (size_t)count * sizeof(*olist))) {
			kfree(olist);
			return -EFAULT;
		}
		for (i = 0; i < count; i++)
			if (olist[i] < MAXVIFS)
				mfc.mfcc_ttls[olist[i]] = 1;
		kfree(olist);
	}
	ret = ipmr_mfc_add(net, mrt, &mfc, mrtsock, parent);
	return ret;
}

static int ros_mfc_v4_delete(struct mr_table *mrt, sockptr_t optval, int parent)
{
	struct ros_mfcctl_v4 h;
	struct mfcctl mfc;

	if (copy_from_sockptr(&h, optval, sizeof(h)))
		return -EFAULT;
	memset(&mfc, 0, sizeof(mfc));
	mfc.mfcc_origin.s_addr = h.origin;
	mfc.mfcc_mcastgrp.s_addr = h.mcastgrp;
	return ipmr_mfc_delete(mrt, &mfc, parent);
}

'''

V4_CASE = r'''	case MRT_ADD_MFC:
	case MRT_DEL_MFC:
		parent = -1;
		fallthrough;
	case MRT_ADD_MFC_PROXY:
	case MRT_DEL_MFC_PROXY:
		/* XG040G-MFC-VENDOR-ABI: dual-accept the mainline struct
		 * mfcctl and the RouterOS compact MFC layout (helpers above).
		 * optlen == sizeof(struct mfcctl) is the only length the two
		 * ABIs share; the helper tells a 7-entry compact frame from a
		 * mainline frame.
		 */
		if (optlen == sizeof(mfc) && !ros_mfc_v4_is_compact(optval)) {
			if (copy_from_sockptr(&mfc, optval, sizeof(mfc))) {
				ret = -EFAULT;
				break;
			}
			if (parent == 0)
				parent = mfc.mfcc_parent;
			if (optname == MRT_DEL_MFC ||
			    optname == MRT_DEL_MFC_PROXY)
				ret = ipmr_mfc_delete(mrt, &mfc, parent);
			else
				ret = ipmr_mfc_add(net, mrt, &mfc,
						   sk == rtnl_dereference(mrt->mroute_sk),
						   parent);
			break;
		}
		if (optlen < ROS_MFC_V4_HDR_LEN) {
			ret = -EINVAL;
			break;
		}
		{
			struct ros_mfcctl_v4 vh;
			int vparent;

			if (copy_from_sockptr(&vh, optval, sizeof(vh))) {
				ret = -EFAULT;
				break;
			}
			vparent = (parent == 0) ? (int)vh.parent : -1;
			if (optname == MRT_DEL_MFC ||
			    optname == MRT_DEL_MFC_PROXY)
				ret = ros_mfc_v4_delete(mrt, optval, vparent);
			else
				ret = ros_mfc_v4_add(net, mrt, optval,
						     sk == rtnl_dereference(mrt->mroute_sk),
						     vparent);
		}
		break;
'''

V6_HELPERS = r'''
/*
 * XG040G-MFC-VENDOR-ABI (v6) -- RouterOS compact MFC setsockopt ABI.
 *
 * Official RouterOS 7.26beta7 ip6mr uses the same private compact scheme:
 *
 *   struct ros_mf6cctl_v6 {          // 0x40-byte header
 *           struct sockaddr_in6 origin;    // 0x00, in6_addr @0x08
 *           struct sockaddr_in6 mcastgrp;  // 0x1C, in6_addr @0x24
 *           __u16 parent;                  // 0x38
 *           __u16 reserved;                // 0x3A
 *           __u32 olist_count;             // 0x3C
 *           __u32 olist[];                 // 0x40, vif indices
 *   };
 *
 * REA evidence (official Image726.elf, sha256 2c79f464...):
 *   ip6_mroute_setsockopt @0x724830: requires optlen >= 0x40, copies 0x40
 *                                    bytes, olist user pointer = optval+0x40,
 *                                    parent = u16@0x38 for proxy requests
 *   ip6mr_mfc_add         @0x723c64: compact olist -> output vif set
 *   ip6mr_mfc_delete      @0x7241c4: lookup/delete with parent (-1 = any)
 *
 * Map the compact olist onto mainline struct mf6cctl's if_set bitmap (the
 * kernel's ip6mr_mfc_add already turns each set bit into threshold 1).
 * Entries outside [0, MAXMIFS) are ignored, matching an unresolved vendor
 * vif (NULL slot).  The mainline 92-byte struct stays accepted; the only
 * ambiguous input is a compact frame whose 0x40+4*count length is >= 92
 * (count 6..7 for a 0x40+4*7 = 92-byte route frame).  The detector rejects
 * the mainline shape (all-zero trailing if_set words).
 */
#define ROS_MF6C_HDR_LEN	0x40

struct ros_mf6cctl_v6 {
	struct sockaddr_in6	origin;
	struct sockaddr_in6	mcastgrp;
	__u16			parent;
	__u16			reserved;
	__u32			olist_count;
	__u32			olist[];
};

static bool ros_mf6_is_compact(sockptr_t optval, unsigned int optlen)
{
	__u32 olist[MAXMIFS];
	__u32 count;
	unsigned int avail, i;
	bool any = false;

	if (optlen < ROS_MF6C_HDR_LEN)
		return false;
	avail = (optlen - ROS_MF6C_HDR_LEN) / sizeof(__u32);
	if (!avail)
		return false;
	if (copy_from_sockptr_offset(&count, optval, 0x3C, sizeof(count)))
		return false;
	/* route sends 0x40 + 4 * #interfaces; count is #oifs minus parent */
	if (!count || count > avail || count > MAXMIFS)
		return false;
	if (copy_from_sockptr_offset(olist, optval, ROS_MF6C_HDR_LEN,
				     (size_t)count * sizeof(*olist)))
		return false;
	for (i = 0; i < count; i++) {
		if (olist[i] >= MAXMIFS)
			return false;
		if (olist[i])
			any = true;
	}
	/* A compact list holds distinct vif indices; an all-zero list is the
	 * mainline shape (if_set bits >= 32 unused, trailing bytes zero). */
	return any;
}

static int ros_mf6_add(struct net *net, struct mr_table *mrt,
		       sockptr_t optval, int mrtsock, int parent)
{
	struct ros_mf6cctl_v6 h;
	struct mf6cctl mfc;
	__u32 *olist = NULL;
	u32 i, count;
	int ret;

	if (copy_from_sockptr(&h, optval, sizeof(h)))
		return -EFAULT;
	count = h.olist_count;
	memset(&mfc, 0, sizeof(mfc));
	mfc.mf6cc_origin = h.origin;
	mfc.mf6cc_mcastgrp = h.mcastgrp;
	mfc.mf6cc_parent = h.parent;
	if (count) {
		olist = kmalloc_array(count, sizeof(*olist), GFP_KERNEL);
		if (!olist)
			return -ENOMEM;
		if (copy_from_sockptr_offset(olist, optval, ROS_MF6C_HDR_LEN,
					     (size_t)count * sizeof(*olist))) {
			kfree(olist);
			return -EFAULT;
		}
		for (i = 0; i < count; i++)
			if (olist[i] < MAXMIFS)
				IF_SET(olist[i], &mfc.mf6cc_ifset);
		kfree(olist);
	}
	ret = ip6mr_mfc_add(net, mrt, &mfc, mrtsock, parent);
	return ret;
}

static int ros_mf6_delete(struct mr_table *mrt, sockptr_t optval, int parent)
{
	struct ros_mf6cctl_v6 h;
	struct mf6cctl mfc;

	if (copy_from_sockptr(&h, optval, sizeof(h)))
		return -EFAULT;
	memset(&mfc, 0, sizeof(mfc));
	mfc.mf6cc_origin = h.origin;
	mfc.mf6cc_mcastgrp = h.mcastgrp;
	return ip6mr_mfc_delete(mrt, &mfc, parent);
}

'''

V6_CASE = r'''	case MRT6_ADD_MFC:
	case MRT6_DEL_MFC:
		parent = -1;
		fallthrough;
	case MRT6_ADD_MFC_PROXY:
	case MRT6_DEL_MFC_PROXY:
		/* XG040G-MFC-VENDOR-ABI: dual-accept the mainline struct
		 * mf6cctl and the RouterOS compact MFC layout (helpers above).
		 */
		if (optlen >= sizeof(mfc) &&
		    !ros_mf6_is_compact(optval, optlen)) {
			if (copy_from_sockptr(&mfc, optval, sizeof(mfc)))
				return -EFAULT;
			if (parent == 0)
				parent = mfc.mf6cc_parent;
			rtnl_lock();
			if (optname == MRT6_DEL_MFC ||
			    optname == MRT6_DEL_MFC_PROXY)
				ret = ip6mr_mfc_delete(mrt, &mfc, parent);
			else
				ret = ip6mr_mfc_add(net, mrt, &mfc,
						    sk == rtnl_dereference(mrt->mroute_sk),
						    parent);
			rtnl_unlock();
			return ret;
		}
		if (optlen < ROS_MF6C_HDR_LEN)
			return -EINVAL;
		{
			struct ros_mf6cctl_v6 vh;
			int vparent;

			if (copy_from_sockptr(&vh, optval, sizeof(vh)))
				return -EFAULT;
			vparent = (parent == 0) ? (int)vh.parent : -1;
			rtnl_lock();
			if (optname == MRT6_DEL_MFC ||
			    optname == MRT6_DEL_MFC_PROXY)
				ret = ros_mf6_delete(mrt, optval, vparent);
			else
				ret = ros_mf6_add(net, mrt, optval,
						  sk == rtnl_dereference(mrt->mroute_sk),
						  vparent);
			rtnl_unlock();
			return ret;
		}
'''


def patch_ipmr(path):
    src = open(path).read()
    if IPMR_MARK in src:
        raise SystemExit("ipmr.c already amended")
    marker = "/* Socket options and virtual interface manipulation. The whole"
    if src.count(marker) != 1:
        raise SystemExit("ipmr marker not unique: %d" % src.count(marker))
    src = src.replace(marker, V4_HELPERS + marker, 1)
    pat = re.compile(
        r"\tcase MRT_ADD_MFC:\n\tcase MRT_DEL_MFC:\n\t\tparent = -1;\n"
        r"\t\tfallthrough;\n\tcase MRT_ADD_MFC_PROXY:\n"
        r"\tcase MRT_DEL_MFC_PROXY:\n(?:.*?\n)*?\t\tbreak;\n")
    src, n = pat.subn(V4_CASE, src, count=1)
    if n != 1:
        raise SystemExit("ipmr case block not replaced: n=%d" % n)
    open(path, "w").write(src)


def patch_ip6mr(path):
    src = open(path).read()
    if IP6MR_MARK in src:
        raise SystemExit("ip6mr.c already amended")
    marker = ("/*\n *\tSocket options and virtual interface manipulation. "
              "The whole")
    if src.count(marker) != 1:
        raise SystemExit("ip6mr marker not unique: %d" % src.count(marker))
    src = src.replace(marker, V6_HELPERS + marker, 1)
    pat = re.compile(
        r"\tcase MRT6_ADD_MFC:\n\tcase MRT6_DEL_MFC:\n\t\tparent = -1;\n"
        r"\t\tfallthrough;\n\tcase MRT6_ADD_MFC_PROXY:\n"
        r"\tcase MRT6_DEL_MFC_PROXY:\n(?:.*?\n)*?\t\treturn ret;\n")
    src, n = pat.subn(V6_CASE, src, count=1)
    if n != 1:
        raise SystemExit("ip6mr case block not replaced: n=%d" % n)
    open(path, "w").write(src)


if __name__ == "__main__":
    patch_ipmr(sys.argv[1])
    patch_ip6mr(sys.argv[2])
    print("patched", sys.argv[1], sys.argv[2])
