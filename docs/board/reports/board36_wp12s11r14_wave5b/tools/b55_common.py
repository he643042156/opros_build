#!/usr/bin/env python3
"""Boot #55 Wave 5-B (kernel #149 promotion regression) shared helpers.

FIT: xg-md-fwdfast-p0-boot54-k149-promo.itb
  sha256 122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4
  116,846,255 B; kernel 5402b2ba...8b6 (17,088,104), fdt 83ba0217 (24,293),
  ramdisk 9573d4e1 (99,732,056).
Load base 0x87000000 (0x86000000 forbidden).
"""
import hashlib
import json
import os
import re
import sys
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
sys.path.insert(0, S + "/board34_wp12c52/tools")
import b52_common as K  # noqa: E402
import b51_common  # noqa: E402
import b50_common  # noqa: E402
import b49_common  # noqa: E402
import b48_common  # noqa: E402

B55 = S + "/board55_w5b"
# Re-export the inherited helper surface (connect/q/dbg/peer/board_put/...).
for _n in dir(K):
    if not _n.startswith("_") and _n not in globals():
        globals()[_n] = getattr(K, _n)
E = B55
OUT = E
SER = "/home/free/real/wp11/w5b-b55-boot55.log"
LAUNCH = E + "/logs/boot_driver_latest.log"

ITB_SHA = "122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4"
ITB_SIZE = "116846255"
ITB_TFTP = "/srv/tftp/xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb"
INITRD_SHA = "9573d4e1205ff418c3d6f02ee185ba3f9afcd99af1b1680c8eb67a4405e72768"
INITRD_SIZE = "99732056"
KERNEL_IMAGE_SHA = ("5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6"
                    "ee91f651ea")
KERNEL_IMAGE_SIZE = "17088104"
OVPN_SHA = "32b82f5f3e714bf08ec73218a8c00b0aa056609767b9d66f8c54abad24cecd9e"
OVPN_SIZE = "511840"
BR2_SHA = "adfb1157956619a243652c6b86defcb1350df6f64752d671ea48454200c177ba"
BNF_SHA = "630e08786e50e69a639143a5b7b01309332c21ef0e8c80d0144119a808d9417e"
EBT_SHA = "1592813b52ba7acf0ee114cc038272ff04e37986554760a865c49c6ec833c3cc"
NFT_SHA = "82620a37c9185740dfa943fa914a1b8019bdc31533d00be255a36445cc6494a3"
XPD_SHA = "ca0ae9f88773e99d072ecea037aa8a2906c67cc0b9f59740dfa146d1d8f02573"
MESH_SHA = "10eb30b5501b28f4aa3dcc56909b4f141bfbef83b45235f128f58ebc0f49d80c"
MACSEC_SHA = "dac722de03f66112e4feee7ba7d3930fd00319541a105bbde1a27d7cc80ea822"
PPPG_SHA = "912134929a6c73fed4e577dca6b76e984c8896b30109a61d193c7ccc78195bf1"
BOND_SHA = "f063fdd3609403f8dfec722fce2abb61cd216f173ba89b0c858a5689cb27d950"
SW_SHA = "eb1b254aabbe280f2038ec618b2f78c1faacd682a1da6af2d0fc0c9c3c63be2d"
FP_SHA = "5718d9c4432f1ab9d2e3738d346962ea751f24326173ec2b5592de0d95a52091"
PH_SHA = "0a2ba9f9ca834a7282ad030a89c15ffb679fc2c23e54f918fcd8789e5cce4a21"
PKT_SHA = "10d7909bd17cda1fcb313991a52434121c80fc67341ef7b96e1f8aa86d184fd7"
TUN_SHA = "8f7d2815dea695201f2120999a2076924882dbe3993a6fc7c2959b58929e0564"

# real relpaths under /ros/lib/modules/6.18.60/
REL = {
    "packet_hook": "drivers/net/packet_hook.ko",
    "phy_helper": "drivers/net/phy_helper.ko",
    "switch": "drivers/net/switch.ko",
    "bridge2": "net/bridge/bridge2.ko",
    "bridge2_netfilter": "net/bridge/bridge2_netfilter.ko",
    "nf_tables": "kernel/net/netfilter/nf_tables.ko",
    "xt_physdev": "kernel/net/netfilter/xt_physdev.ko",
    "xt_misc": "net/netfilter/xt_misc.ko",
    "ebtables": "kernel/net/bridge/netfilter/ebtables.ko",
    "ebtable_filter": "kernel/net/bridge/netfilter/ebtable_filter.ko",
    "ebtable_nat": "kernel/net/bridge/netfilter/ebtable_nat.ko",
    "air_en8811h": "kernel/drivers/net/phy/air_en8811h.ko",
    "en7581_fp": "drivers/net/en7581_fp.ko",
    "portinfo": "misc/portinfo.ko",
    "ipip": "kernel/net/ipv4/ipip.ko",
    "sit": "kernel/net/ipv6/sit.ko",
    "ip6_tunnel": "kernel/net/ipv6/ip6_tunnel.ko",
    "ip6_gre": "kernel/net/ipv6/ip6_gre.ko",
    "sch_htb": "kernel/net/sched/sch_htb.ko",
    "cls_linear": "net/sched/cls_linear.ko",
    "cls_fw": "net/sched/cls_fw.ko",
    "imq": "drivers/net/imq.ko",
    "mesh": "misc/mesh.ko",
    "ovpn": "misc/ovpn.ko",
    "macsec": "kernel/drivers/net/macsec.ko",
    "ppp_generic": "kernel/drivers/net/ppp/ppp_generic.ko",
    "bonding": "kernel/drivers/net/bonding/bonding.ko",
}
HASH = {
    "packet_hook": PKT_SHA, "phy_helper": PH_SHA, "switch": SW_SHA,
    "bridge2": BR2_SHA, "bridge2_netfilter": BNF_SHA, "nf_tables": NFT_SHA,
    "xt_physdev": XPD_SHA,
    "xt_misc": "d19049e7d84176912608fad9d9fb7ca5b76f56681e6de15aee1419e01c5646ff",
    "ebtables": EBT_SHA,
    "ebtable_filter": "719b5f83c6a00ecb1e0d377f3ed6e456ac4072f431c0aab7de6494e09296be35",
    "ebtable_nat": "1da822e66f03513ec00472e9c07e4b0a8f8d504d62652fd4f2ae8b0c480d3f5d",
    "air_en8811h": "40d6485cf9ab3770391307e538d9865bb9147731cdf87f0793aceb7526145ca7",
    "en7581_fp": FP_SHA,
    "portinfo": "ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f",
    "ipip": "3467c6a54b6e47557ce1463aeab05a259871787cd6ef1939425ac86ea20cc0bf",
    "sit": "c251425e1f92cf5aa112447dc9075186984c48dfdadfd4a3184ac4248bb12a3c",
    "ip6_tunnel": "ab4590b78b2de6598412b43c12f5fdcc8539ba140287b7666172ee13394a1814",
    "ip6_gre": "09f3de3c78b16131c8e876b2dd389ee01d2903792eadb7dbbe0c78301d5457eb",
    "sch_htb": "90b9bd423fd28dca8e81750227ceee4f9b94a1de72472c13bc49ed69ba313f78",
    "cls_linear": "36a69be9c70e4fc69c1fad305870589290834735724fbb36846398097b93b2e1",
    "cls_fw": "1c089aba74e93b971966364a6d9ebb55196ec8d307c18da34000820e4aa1bba8",
    "imq": "033a58c3d7b473f98373b46b9f50dd1b8daac68cd470099f258800e95d7a3b60",
    "mesh": MESH_SHA, "ovpn": OVPN_SHA, "macsec": MACSEC_SHA,
    "ppp_generic": PPPG_SHA, "bonding": BOND_SHA,
}
# module name as it appears in /proc/modules
MODNAME = {n: n for n in REL}
MODNAME["portinfo"] = "portinfo_eth5"
BOOT_ORDER = [
    "packet_hook", "phy_helper", "switch", "bridge2", "bridge2_netfilter",
    "nf_tables", "xt_physdev", "xt_misc", "ebtables", "ebtable_filter",
    "ebtable_nat", "air_en8811h", "en7581_fp", "portinfo", "ipip",
    "sit", "ip6_tunnel", "ip6_gre", "sch_htb", "cls_linear", "cls_fw", "imq",
]
ONDEMAND = ["mesh", "ovpn", "macsec", "ppp_generic", "bonding"]


def set_views():
    for mod in (K, b51_common, b50_common, b49_common, b48_common):
        for attr, val in (("E", E), ("OUT", OUT), ("SER", SER),
                          ("LAUNCH", LAUNCH)):
            if hasattr(mod, attr) or mod is K:
                setattr(mod, attr, val)
    K.ITB_SHA = ITB_SHA
    K.ITB_SIZE = ITB_SIZE
    K.ITB_TFTP = ITB_TFTP
    K.INITRD_SHA = INITRD_SHA
    K.INITRD_SIZE = INITRD_SIZE
    K.KERNEL_IMAGE_SHA = KERNEL_IMAGE_SHA
    K.KERNEL_IMAGE_SIZE = KERNEL_IMAGE_SIZE
    K.OVPN_SHA = OVPN_SHA
    K.OVPN_SIZE = OVPN_SIZE
    K.ATU_RPATH = "/ros/ram/b55_atu"
    K.LEARN_RPATH = "/ros/ram/b55_learn"
    K.WP12V_RPATH = "/ros/ram/b55_wp12v"
    K.PROBE_RPATH = "/ros/ram/b55_probe"


set_views()


def save(sub, name, text):
    d = os.path.join(E, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text if str(text).endswith("\n") else str(text) + "\n")
    return p


def saved_json(sub, name, obj):
    d = os.path.join(E, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "w") as f:
        json.dump(obj, f, indent=1)
    return p


def sha_path(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def board_sha(paths, timeout=90):
    """sha256sum a list of board paths in one dbgsh call; returns dict."""
    cmd = "; ".join("busybox sha256sum %s 2>/dev/null" % p for p in paths)
    out, err = K.dbg(cmd, timeout=timeout)
    d = {}
    for ln in (out or "").split("\n"):
        m = re.search(r"([0-9a-f]{64})\s+(\S+)", ln)
        if m:
            d[m.group(2)] = m.group(1)
    return d, out, err


def serial_text():
    try:
        with open(SER, "rb") as f:
            return f.read().decode("utf-8", "replace")
    except OSError:
        return ""


def marker_text():
    try:
        with open(SER + ".marker", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def crash_lines(text):
    pat = re.compile(
        r"\bOops\b|kernel BUG|BUG:|Unable to handle kernel|Kernel panic|"
        r"Call trace|WARNING:|Unknown symbol|exported twice|"
        r"failing symbol_get|general protection fault|watchdog: BUG")
    out = []
    for ln in (text or "").split("\n"):
        if not pat.search(ln):
            continue
        if "Kernel command line" in ln or "setenv bootargs" in ln:
            continue
        # deliberate harness ordering artifact: ppp_generic loaded before
        # slhc; not a kernel fault (retried correctly after slhc).
        if re.search(r"ppp_generic: Unknown symbol slhc_", ln):
            continue
        out.append(ln)
    return out


def module_table():
    out, err = K.dbg("busybox cat /proc/modules", timeout=20)
    mods = {}
    order = []
    for ln in (out or "").split("\n"):
        m = re.search(r"(?:^|\s|#\s)([A-Za-z0-9_]+)\s+(\d+)\s+(\d+)\s+"
                      r"(\S+)\s+(Live|Loading|Unloading)\b(.*)$", ln)
        if not m:
            continue
        name, size, refcnt, users, state, tail = m.groups()
        if name in ("busybox", "cat"):
            continue
        mods[name] = {"size": size, "refcnt": refcnt, "users": users,
                      "state": state, "tail": tail.strip()}
        order.append(name)
    # /proc/modules lists newest first -> load order is the reverse
    return mods, list(reversed(order)), out, err


def driver_log_text():
    try:
        with open(LAUNCH, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""
