#!/usr/bin/env python3
"""Boot #53 G1: boot health, module order/identity, .mem, write-sect 0/0."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/10_g1"; os.makedirs(OUT, exist_ok=True)
res = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "checks": {}, "batch": "BOOT53-W3A"}
K.C(res, "external_lock_held", K.B.lock_is_held(), "external holder")
drv = K.B.read_file(K.LAUNCH)
K.save("boot_driver_ev.txt", drv)
K.C(res, "ev_relay_C001_pre", "relay_C001" in drv and
    "c1" in drv.split("relay_C001")[1][:120] and "power_on" in drv,
    [l for l in drv.split("\n") if "relay_C001" in l][:1])
hold = re.search(r"power_off_hold=(\d+)s console_bytes_during_off=(\d+)", drv)
K.C(res, "ev_power_off_hold_ge_32", bool(hold and int(hold.group(1))>=32
    and hold.group(2)=="0"), hold.group(0) if hold else "missing")
tftp = re.search(r"tftp_bytes=(\d+)", drv)
K.C(res, "ev_tftp_bytes_boot53", bool(tftp and tftp.group(1)==K.ITB_SIZE),
    tftp.group(1) if tftp else "missing")
K.C(res, "ev_loadaddr_0x87000000", "tftpboot 0x87000000" in drv,
    [l for l in drv.split("\n") if "tftpboot" in l][:1])
K.C(res, "ev_phy10_readback", "phy10_readback_bmcr_ok=1" in drv,
    [l for l in drv.split("\n") if "phy10" in l][:2])
ser = K.B.read_file(K.SER)
cnt = {n: len(re.findall(p, ser)) for n, p in [
    ("Oops", r"Oops"), ("BUG", r"BUG:"), ("panic", r"kernel panic"),
    ("calltrace", r"Call trace"), ("warn", r"WARNING:"),
    ("symget", r"symbol_get"), ("ebadmsg", r"EBADMSG"),
    ("enospc", r"ENOSPC")]}
res["serial_counts"] = cnt
K.C(res, "serial_no_oops_bug_panic", cnt["Oops"]==0 and cnt["BUG"]==0
    and cnt["panic"]==0, cnt)
out, err = K.dbg("busybox uname -a; echo ---; busybox cat /proc/version", timeout=20)
K.save("compat_uname.txt", "err=%s\n%s" % (err, out))
K.C(res, "kernel_147", "#147" in (out or "") and "6.18.60" in (out or ""),
    (out or "").split("\n")[0])
o, e = K.dbg("busybox sha256sum /init; echo ---; busybox sha256sum "
             "/ros/nova/lib/console/1073741824.mem; "
             "busybox ls -l /ros/nova/lib/console/1073741824.mem; echo MEM_END", timeout=20)
K.save("init_mem_identity.txt", "err=%s\n%s" % (e, o))
K.C(res, "init_sha_a61e2478", "a61e2478c6b48bb354b24723f0bb065161e6437ba7da453c04f70261e53eef20" in (o or ""), (o or "")[:500])
K.C(res, "mem_sha_77810ccc", K.MEM_SHA in (o or ""), (o or "")[:700])
mods, _ = K.dbg("busybox cat /proc/modules", timeout=20)
K.save("proc_modules.txt", mods or "")
def parse_modules(text):
    order={}; idx=0
    for ln in (text or "").split("\n"):
        ln=re.sub(r"^(\s*~ #\s*)+","",ln).strip()
        m=re.match(r"([A-Za-z0-9_]+)\s+\d+\s+\d+\s+\S+\s+Live\s",ln)
        if m: order[m.group(1)]=idx; idx+=1
    return order
order=parse_modules(mods)
INSMOD=["packet_hook","phy_helper","switch","bridge2","air_en8811h","en7581_fp","xt_misc","cls_linear","cls_fw","ebtables","ebtable_filter","ebtable_nat","portinfo","ipip","sit","ip6_tunnel","ip6_gre","sch_htb","imq"]
ALIAS={"portinfo":"portinfo_eth5"}
missing=[m for m in INSMOD if m not in order and ALIAS.get(m,m) not in order]
res["modules_live"]=sorted(order); res["modules_missing"]=missing
K.C(res,"modules_insmod_all_live",not missing,"%d live missing=%s"%(len(order),missing))
def rank(n): return order.get(n,order.get(ALIAS.get(n,n),10**6))
K.C(res,"order_packet_hook_phy_switch_bridge2",
    rank("packet_hook")>rank("phy_helper")>rank("switch")>rank("bridge2"),
    "ph=%d phy=%d sw=%d br2=%d"%(rank("packet_hook"),rank("phy_helper"),rank("switch"),rank("bridge2")))
K.C(res,"order_bridge2_before_air_fp",
    rank("bridge2")>rank("air_en8811h")>rank("en7581_fp"),
    "br2=%d air=%d fp=%d"%(rank("bridge2"),rank("air_en8811h"),rank("en7581_fp")))
crash,_ = K.dbg("dmesg | busybox grep -cE \"Oops|BUG:|kernel panic|Call trace\"; "
                "dmesg | busybox grep -E \"Oops|BUG:|kernel panic|Call trace\" | tail -n 8; "
                "dmesg | busybox grep -c symbol_get; echo CRASH_END", timeout=25)
K.save("dmesg_crash_scan.txt", crash or "")
crash_lines = [x.strip().lstrip("~# ") for x in (crash or "").splitlines()]
crash_clean = bool(crash) and "CRASH_END" in crash and crash_lines[:2] == ["0", "0"] and not any(x in crash for x in ("Oops","BUG:","kernel panic","Call trace"))
K.C(res,"dmesg_zero_crash", crash_clean, (crash or "")[:300])
ref,_ = K.dbg("ls -d /ros/lib/modules/5.6.3 /ros/bndl/ppp/lib/modules/5.6.3 "
              "/ros/bndl/security/lib/modules/5.6.3 /ros/bndl/wifi/lib/modules/5.6.3 "
              "/ros/bndl/hotspot/lib/modules/5.6.3 2>&1; echo REF_END", timeout=20)
K.save("ref_563_absent.txt", ref or "")
K.C(res,"board_5_6_3_trees_absent",(ref or "").count("No such file")==5, (ref or "")[:400])
ident,_ = K.dbg("busybox sha256sum /ros/en7581_fp.ko /ros/switch.ko /ros/bridge2.ko "
    "/ros/lib/modules/6.18.60/net/bridge/bridge2.ko /ros/packet_hook.ko "
    "/ros/lib/modules/6.18.60/drivers/net/packet_hook.ko "
    "/ros/lib/modules/6.18.60/kernel/drivers/net/bonding/bonding.ko "
    "/ros/lib/modules/6.18.60/kernel/drivers/net/ppp/ppp_generic.ko "
    "/lib/modules/6.18.60/kernel/drivers/net/ppp/ppp_generic.ko "
    "/ros/lib/modules/6.18.60/mesh.ko /lib/modules/6.18.60/mesh.ko "
    "/ros/lib/modules/6.18.60/misc/ovpn.ko /lib/modules/6.18.60/misc/ovpn.ko "
    "/ros/lib/modules/6.18.60/kernel/drivers/net/macsec.ko "
    "/lib/modules/6.18.60/kernel/drivers/net/macsec.ko /ros/macsec.ko; "
    "busybox ls -l /ros/m89f1 /ros/m89f1.aarch64 /ros/m89f1_probe.ko "
    "/ros/kprobe_tracefs_m89f1.sh; "
    "busybox sha256sum /ros/m89f1 /ros/m89f1.aarch64 /ros/m89f1_probe.ko "
    "/ros/kprobe_tracefs_m89f1.sh; echo ID_END", timeout=30)
K.save("module_identity.txt", ident or "")
K.C(res,"fp_sha",K.FP_SHA in (ident or ""), ""); K.C(res,"switch_sha",K.SW_SHA in (ident or ""),"")
K.C(res,"bridge2_both",(ident or "").count(K.BR2_SHA)==2,"")
K.C(res,"packet_hook_both",(ident or "").count(K.PH_SHA)==2,"")
K.C(res,"bonding_sha",(ident or "").count(K.BOND_SHA)==1,"")
K.C(res,"ppp_both",(ident or "").count(K.PPPG_SHA)==2,"")
K.C(res,"mesh_both",(ident or "").count(K.MESH_SHA)==2,"")
K.C(res,"ovpn_both_w2c",(ident or "").count(K.OVPN_SHA)==2,"")
K.C(res,"macsec_both",(ident or "").count(K.MACSEC_SHA)>=2,"")
K.C(res,"mesh_tool_hashes",K.MESH_TOOL_SHA in (ident or "") and K.MESH_TOOL64_SHA in (ident or "")
    and K.MESH_PROBE_SHA in (ident or "") and K.KPROBE_SH_SHA in (ident or ""),"")
sym,_ = K.dbg("busybox grep -E \"switch_port_siocdevprivate|switch_ioctl\" /proc/kallsyms | head; echo SYM_END", timeout=20)
K.save("kallsyms_switch.txt", sym or "")
K.C(res,"switch_symbols_visible","switch_port_siocdevprivate" in (sym or "") and "switch_ioctl" in (sym or ""), (sym or "")[:400])
cli={}
for name,cmd in [("resource","/system resource print"),("identity","/system identity print"),
                 ("routerboard","/system routerboard print"),
                 ("eth","/interface ethernet print detail"),
                 ("switch","/interface ethernet switch print")]:
    r=K.ssh_one(cmd,timeout=25); cli[name]=r
    K.save("cli_%s.txt"%name, (r.get("out") or "")+"\n---ERR---\n"+(r.get("err") or ""))
K.C(res,"cli_resource_rc0",cli["resource"]["rc"]==0,"")
res["write_sect_since_reboot"]=None; res["write_sect_total"]=None
m=re.search(r"write-sect-since-reboot:\s*(\d+)",cli["resource"]["out"] or "")
if m: res["write_sect_since_reboot"]=int(m.group(1))
m=re.search(r"write-sect-total:\s*(\d+)",cli["resource"]["out"] or "")
if m: res["write_sect_total"]=int(m.group(1))
K.C(res,"write_sect_0_0",res["write_sect_since_reboot"]==0 and res["write_sect_total"]==0,
    "%s/%s"%(res["write_sect_since_reboot"],res["write_sect_total"]))
K.C(res,"board_name_xg040g","xg-040g-md" in (cli["resource"]["out"] or ""),"")
res["eth_detail"]=cli["eth"]["out"]
K.C(res,"switch_s1_present","switch1" in (cli["switch"]["out"] or ""), (cli["switch"]["out"] or "")[:400])
json.dump(res,open(OUT+"/g1_result.json","w"),indent=2)
ok=sum(1 for v in res["checks"].values() if v["ok"]); tot=len(res["checks"])
print("G1_DONE %d/%d"%(ok,tot))
for k,v in res["checks"].items():
    if not v["ok"]: print("FAIL",k,v.get("detail",""))
