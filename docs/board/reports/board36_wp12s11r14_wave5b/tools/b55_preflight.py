#!/usr/bin/env python3
"""Boot #55 Wave 5-B preflight: FIT + initrd promotion-set proof.

Verifies, entirely on the final bytes:
  * TFTP FIT sha256/size (122e793c... / 116,846,255)
  * dumpimage members: kernel 5402b2ba (17,088,104), fdt 83ba0217 (24,293),
    ramdisk 9573d4e1 (99,732,056)
  * promo initrd member graph: for each of the 27 promotion modules the real
    copy at ros/lib/modules/6.18.60/<relpath> matches the manifest hash and
    every boot/flat view resolves to it; /ros/tun.ko recorded.
"""
import hashlib
import json
import os
import subprocess

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
B = S + "/board55_w5b"
PRE = B + "/00_preflight"
ITB = "/srv/tftp/xg-md/xg-md-fwdfast-p0-boot54-k149-promo.itb"
ITB_SHA = "122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4"
ITB_SIZE = 116846255
INITRD = ("/home/free/xg-040g-md/fwdfast_rea/work/kernel149/w5a/initrd/"
          "initrd-w5a-promo.cpio")
INITRD_SHA = "9573d4e1205ff418c3d6f02ee185ba3f9afcd99af1b1680c8eb67a4405e72768"
INITRD_SIZE = 99732056
K_SHA = "5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea"
K_SIZE = 17088104
F_SHA = "83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08"
F_SIZE = 24293
# name, group, relpath, sha256, size
MODS = [
 ("packet_hook","base","drivers/net/packet_hook.ko","10d7909bd17cda1fcb313991a52434121c80fc67341ef7b96e1f8aa86d184fd7",1309512),
 ("phy_helper","base","drivers/net/phy_helper.ko","0a2ba9f9ca834a7282ad030a89c15ffb679fc2c23e54f918fcd8789e5cce4a21",744856),
 ("switch","base","drivers/net/switch.ko","eb1b254aabbe280f2038ec618b2f78c1faacd682a1da6af2d0fc0c9c3c63be2d",549736),
 ("bridge2","base","net/bridge/bridge2.ko","adfb1157956619a243652c6b86defcb1350df6f64752d671ea48454200c177ba",3282392),
 ("bridge2_netfilter","base","net/bridge/bridge2_netfilter.ko","630e08786e50e69a639143a5b7b01309332c21ef0e8c80d0144119a808d9417e",250736),
 ("nf_tables","base","kernel/net/netfilter/nf_tables.ko","82620a37c9185740dfa943fa914a1b8019bdc31533d00be255a36445cc6494a3",2915096),
 ("xt_physdev","base","kernel/net/netfilter/xt_physdev.ko","ca0ae9f88773e99d072ecea037aa8a2906c67cc0b9f59740dfa146d1d8f02573",52128),
 ("xt_misc","base","net/netfilter/xt_misc.ko","d19049e7d84176912608fad9d9fb7ca5b76f56681e6de15aee1419e01c5646ff",147168),
 ("ebtables","base","kernel/net/bridge/netfilter/ebtables.ko","1592813b52ba7acf0ee114cc038272ff04e37986554760a865c49c6ec833c3cc",326832),
 ("ebtable_filter","base","kernel/net/bridge/netfilter/ebtable_filter.ko","719b5f83c6a00ecb1e0d377f3ed6e456ac4072f431c0aab7de6494e09296be35",47768),
 ("ebtable_nat","base","kernel/net/bridge/netfilter/ebtable_nat.ko","1da822e66f03513ec00472e9c07e4b0a8f8d504d62652fd4f2ae8b0c480d3f5d",47664),
 ("air_en8811h","base","kernel/drivers/net/phy/air_en8811h.ko","40d6485cf9ab3770391307e538d9865bb9147731cdf87f0793aceb7526145ca7",110720),
 ("en7581_fp","base","drivers/net/en7581_fp.ko","5718d9c4432f1ab9d2e3738d346962ea751f24326173ec2b5592de0d95a52091",1360416),
 ("portinfo","base","misc/portinfo.ko","ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f",101968),
 ("ipip","base","kernel/net/ipv4/ipip.ko","3467c6a54b6e47557ce1463aeab05a259871787cd6ef1939425ac86ea20cc0bf",119296),
 ("sit","late","kernel/net/ipv6/sit.ko","c251425e1f92cf5aa112447dc9075186984c48dfdadfd4a3184ac4248bb12a3c",268096),
 ("ip6_tunnel","late","kernel/net/ipv6/ip6_tunnel.ko","ab4590b78b2de6598412b43c12f5fdcc8539ba140287b7666172ee13394a1814",360600),
 ("ip6_gre","late","kernel/net/ipv6/ip6_gre.ko","09f3de3c78b16131c8e876b2dd389ee01d2903792eadb7dbbe0c78301d5457eb",312504),
 ("sch_htb","late","kernel/net/sched/sch_htb.ko","90b9bd423fd28dca8e81750227ceee4f9b94a1de72472c13bc49ed69ba313f78",244120),
 ("cls_linear","late","net/sched/cls_linear.ko","36a69be9c70e4fc69c1fad305870589290834735724fbb36846398097b93b2e1",132688),
 ("cls_fw","late","net/sched/cls_fw.ko","1c089aba74e93b971966364a6d9ebb55196ec8d307c18da34000820e4aa1bba8",117696),
 ("imq","late","drivers/net/imq.ko","033a58c3d7b473f98373b46b9f50dd1b8daac68cd470099f258800e95d7a3b60",104304),
 ("mesh","on-demand","misc/mesh.ko","10eb30b5501b28f4aa3dcc56909b4f141bfbef83b45235f128f58ebc0f49d80c",321248),
 ("ovpn","on-demand","misc/ovpn.ko","32b82f5f3e714bf08ec73218a8c00b0aa056609767b9d66f8c54abad24cecd9e",511840),
 ("macsec","on-demand","kernel/drivers/net/macsec.ko","dac722de03f66112e4feee7ba7d3930fd00319541a105bbde1a27d7cc80ea822",455920),
 ("ppp_generic","on-demand","kernel/drivers/net/ppp/ppp_generic.ko","912134929a6c73fed4e577dca6b76e984c8896b30109a61d193c7ccc78195bf1",558360),
 ("bonding","on-demand","kernel/drivers/net/bonding/bonding.ko","f063fdd3609403f8dfec722fce2abb61cd216f173ba89b0c858a5689cb27d950",1282456),
]
TUN_SHA = "8f7d2815dea695201f2120999a2076924882dbe3993a6fc7c2959b58929e0564"


def sha_path(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def parse_cpio(path):
    buf = open(path, "rb").read()
    off, members = 0, {}
    while off + 110 <= len(buf):
        if buf[off:off + 6] != b"070701":
            break
        hdr = buf[off:off + 110]

        def h(i):
            return int(hdr[6 + i * 8:6 + i * 8 + 8], 16)

        mode, size, namesize = h(1), h(6), h(11)
        name = buf[off + 110:off + 110 + namesize].split(b"\x00", 1)[0]
        name = name.decode("utf-8", "replace")
        data_off = (off + 110 + namesize + 3) & ~3
        data = buf[data_off:data_off + size]
        members[name] = {"mode": mode, "size": size,
                         "sha256": hashlib.sha256(data).hexdigest(),
                         "link": data.decode("utf-8", "replace")
                         if (mode & 0o170000) == 0o120000 else None}
        off = (data_off + size + 3) & ~3
    return members


def normalize(base_dir, target):
    if target.startswith("/"):
        parts = target.strip("/").split("/")
    else:
        parts = (base_dir + "/" + target).split("/")
    out = []
    for p in parts:
        if p in ("", "."):
            continue
        if p == "..":
            if out:
                out.pop()
        else:
            out.append(p)
    return "/".join(out)


def resolve(members, path, limit=8):
    cur = path.strip("/")
    for _ in range(limit):
        m = members.get(cur)
        if m is None:
            return None, "missing:" + cur
        if m["link"] is None:
            return cur, None
        cur = normalize(os.path.dirname(cur), m["link"])
    return None, "loop:" + path


def main():
    os.makedirs(PRE, exist_ok=True)
    res = {"itb": ITB, "errors": []}
    res["itb_sha"] = sha_path(ITB)
    res["itb_size"] = os.path.getsize(ITB)
    if res["itb_sha"] != ITB_SHA or res["itb_size"] != ITB_SIZE:
        res["errors"].append("FIT identity mismatch")

    memdir = PRE + "/fit_members"
    os.makedirs(memdir, exist_ok=True)
    res["fit_members"] = {}
    for name, idx, want, wsize in (("kernel", 0, K_SHA, K_SIZE),
                                   ("fdt", 1, F_SHA, F_SIZE),
                                   ("ramdisk", 2, INITRD_SHA, INITRD_SIZE)):
        out = memdir + "/" + name + ".bin"
        r = subprocess.run(["dumpimage", "-T", "flat_dt", "-p", str(idx),
                            "-o", out, ITB], capture_output=True, text=True)
        if r.returncode != 0:
            res["errors"].append("dumpimage %s: %s" % (name, r.stderr.strip()))
            continue
        got, size = sha_path(out), os.path.getsize(out)
        ok = got == want and size == wsize
        res["fit_members"][name] = {"sha256": got, "size": size, "ok": ok}
        if not ok:
            res["errors"].append("FIT member mismatch: " + name)
    res["initrd"] = {"path": INITRD, "sha256": sha_path(INITRD),
                     "size": os.path.getsize(INITRD)}
    if (res["initrd"]["sha256"] != INITRD_SHA or
            res["initrd"]["size"] != INITRD_SIZE):
        res["errors"].append("initrd identity mismatch")

    members = parse_cpio(INITRD)
    res["initrd_members"] = len([k for k in members if k != "TRAILER!!!"])
    mods = {}
    for name, group, rel, want, wsize in MODS:
        real = "ros/lib/modules/6.18.60/" + rel
        m = members.get(real)
        e = {"group": group, "real": real,
             "real_ok": bool(m and m["sha256"] == want and m["size"] == wsize),
             "views": {}}
        if m:
            e["real_sha256"] = m["sha256"]
            e["real_size"] = m["size"]
        for view in ("ros/%s.ko" % name,
                     "ros/lib/modules/6.18.60/%s.ko" % name,
                     "lib/modules/6.18.60/" + rel,
                     "lib/modules/6.18.60/%s.ko" % name):
            dest, err = resolve(members, view)
            if dest is None:
                e["views"][view] = {"present": False, "error": err}
            else:
                e["views"][view] = {
                    "present": True, "resolves_to": dest,
                    "sha256": members[dest]["sha256"],
                    "ok": members[dest]["sha256"] == want}
        if not e["real_ok"]:
            res["errors"].append("module real mismatch: " + name)
        mods[name] = e
    res["modules"] = mods
    dest, err = resolve(members, "ros/tun.ko")
    res["tun"] = {"resolves_to": dest,
                  "sha256": members[dest]["sha256"] if dest else None,
                  "ok": bool(dest and members[dest]["sha256"] == TUN_SHA)}
    if not res["tun"]["ok"]:
        res["errors"].append("ros/tun.ko mismatch: %s" % err)

    with open(PRE + "/preflight_result.json", "w") as f:
        json.dump(res, f, indent=1)
    lines = ["FIT %s %d" % (res["itb_sha"], res["itb_size"]),
             "initrd %s %d members=%d" % (res["initrd"]["sha256"],
                                          res["initrd"]["size"],
                                          res["initrd_members"]),
             "tun %s" % res["tun"]["sha256"]]
    for name, _, _, want, _ in MODS:
        e = mods[name]
        lines.append("%-18s %s real=%s views_ok=%d/%d" % (
            name, (e.get("real_sha256") or "-")[:16], e["real_ok"],
            sum(1 for v in e["views"].values() if v.get("ok")),
            len(e["views"])))
    lines.append("ERRORS: %s" % (res["errors"] or "none"))
    open(PRE + "/preflight_summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if not res["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
