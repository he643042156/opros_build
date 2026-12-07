#!/usr/bin/env python3
"""Boot #53 Wave 3A shared constants/helpers (reuses b52 helper chain)."""
import os, sys, hashlib, json, re, time
S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
sys.path.insert(0, S + "/board34_wp12c52/tools")
import b52_common as K  # noqa: E402
E = S + "/board53_wave3a"
K.E = E
K.OUT = E
SER = "/home/free/real/wp11/wp12c54-boot54.log"
LAUNCH = E + "/logs/boot54_driver_latest.log"
K.SER = SER
K.LAUNCH = LAUNCH

ITB_SHA = "7dad4eddf3b7950182e02d1c888a0afc26cc518b8cd819c163b65a5c7b0fac48"
ITB_SIZE = "131488271"
ITB_TFTP = "/srv/tftp/xg-md/xg-md-fwdfast-p0-wp12s11r13-boot53.itb"
INITRD_SHA = "4ac4d9c9886ebfeb9591b2a8d7116ed1e4dff00bd493a837959c15124bde7700"
INITRD_SIZE = "114372920"
INITRD_PATH = E + "/build/initrd-boot53-k147-mesh-ovpnw2c.cpio"
ITB_PATH = E + "/build/xg-md-fwdfast-p0-wp12s11r13-boot53.itb"
K.ITB_SHA = ITB_SHA
K.ITB_SIZE = ITB_SIZE
K.ITB_TFTP = ITB_TFTP
K.ITB_PATH = ITB_PATH
K.INITRD_SHA = INITRD_SHA
K.INITRD_SIZE = INITRD_SIZE
K.INITRD_PATH = INITRD_PATH
K.KERNEL_IMAGE_SHA = "1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5"
K.KERNEL_IMAGE_SIZE = "17089243"
K.OVPN_SHA = "c7f06dab5919f807a593888a4bb995298ea6bf74b7ecac87521dfe631f2a3b0b"
K.OVPN_SIZE = "511544"
MEM_SHA = "77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2"
MEM_SIZE = "2162712"
MESH_TOOL_SHA = "235107b1314aef11a83c39fb54f0a2e942b34bb5eea03d98b8f1e7e28b018bd3"
MESH_TOOL64_SHA = "a52e35cec08fbb1373b7850a103f10d5489519e6630da73796db1c41c865a2fe"
MESH_PROBE_SHA = "b982b92d235488dc9af143ece2fed465ff20f0dc612500dd5ca8bf6de2e9b741"
MESH_PROBE_SIZE = "59624"
KPROBE_SH_SHA = "78a36a675c10009e2bc762f03a51edf1e759f2280b64bbbaa3c7c63b61095cf9"
SW_SHA = "678f0e0d5a411cc49843566a5879099691b66d1dbcebfee0603ebe727aa9f039"
FP_SHA = "9b87d899dc4f8bf8e383cb7db14ea0dd5f8aa4edf1cc3c73599b973f1eaa6450"
PH_SHA = "315586dcec081f900657ea30405604c4345f3965ad45fe92e4719858a3899a4e"
BR2_SHA = "1937f1866a72da31bea012890a0eedaaafa2270d958717803a369b11ec5b6027"
BOND_SHA = "f684d450bb3f2853adb200fbb96e25c0836951f2f418972beafa527fbd372dac"
PPPG_SHA = "6f9851ace2f1bc3a6c1c304cbcb1c8f1e8c4cd65a20e991859981829695420cb"
MESH_SHA = "f12cb6d77b031159719c316db7a661ae95a527717f913dc310657d69a5f861b4"
MACSEC_SHA = "a985c919bcc5280a61f370a0913d2b72d4b836423618387d77fd13e7fc5943dd"

for _n in dir(K):
    if not _n.startswith("_") and _n not in globals():
        globals()[_n] = getattr(K, _n)

def save(name, text):
    os.makedirs(E + "/10_g1", exist_ok=True)
    p = E + "/10_g1/" + name
    with open(p, "w", encoding="utf-8") as f:
        f.write(text if isinstance(text, str) else str(text))
    return p

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()
