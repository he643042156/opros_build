#!/usr/bin/env python3
"""Append Boot #55 evidence to results.jsonl and BOARD_BOOT_LEDGER.md."""
import hashlib
import json
import os

RESULTS = "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl"
LEDGER = ("/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/"
          "BOARD_BOOT_LEDGER.md")
S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")

NOTE = (
 "Boot #55 Wave 5-B 内核 #149 生产晋级真机回归 PASS。镜像 xg-md-fwdfast-p0-boot54-"
 "k149-promo.itb sha256 122e793c…/116,846,255 B（kernel #149 "
 "5402b2ba…8b6/17,088,104 B；fdt 83ba0217…；ramdisk 9573d4e1…/99,732,056 B），"
 "0x87000000 装载 tftp_bytes=116846255、banner #149。G1 28/28：22 boot 模块按序、"
 "bridge2_netfilter 首次上板（dmesg `Bridge firewalling registered`）、27 件真实字节"
 "全配平、on-demand 5 件装载、0 Oops/WARN/BUG、write-sect 0/0。sysctl 合同首跑"
 "（测试写入前）可见值 1/0/0/0/0/0 PASS；重载后 intrinsic 1/1/1/0/0/0、读触发 "
 "admin_enable、写 0/1 双向 D-B PASS。硬件数据面 56/56（官方 "
 "use-ip-firewall=yes；promo tun.ko 建 TAP 仪器口 + 真实 ether3→OpenWrt peer 线）："
 "ebtables filter SET 内核 nentries=1/verdict=-2、真实 L2+IPv4 帧丢弃（计数 "
 "delta=(734,4)）与 in-interface=lan2 错端口负例（转发/计数 0）、nat snat 内核 "
 "target=snat ethproto=0x0800 且 IPv4→02:11:22:33:44:55 / ipv6 mac-protocol "
 "IPv6→02:66:77:88:99:aa、xt_physdev in/out-bridge-port 命中/负例与"
 "卸载→refcount0→重加规则自动重载 parity（W4-B2 硬件闭环）、IPv4/IPv6 "
 "use-ip-firewall 开/关可见性（计数 +3/0、+1/0）、ARP 转发且 arptables 无 D-B、"
 "**metrics 1196/452 两片 + 对端重组 ICMP 回包**（W4-B2 硬件待证闭环）。spot "
 "13/13：bridge2 FDB/ATU、C5 seq/table=2048、C6 静态 FDB、mesh 控制面、S-11 生命周期。"
 "ovpn 18/18：promo ovpn.ko 32b82f5f 已装载，UDP AES-256-GCM 官方 add 亚秒、双向 "
 "ping 5/5、隧道 HTTP 200 marker、密文 pcap opcode9=51 且明文 marker=0、0 EBADMSG。"
 "清理 7/7：对象/证书/文件全清、use-ip-firewall 恢复 no、allow-fast-path 恢复默认；"
 "/export 对基线 0/0（断电前采集，补上一会话遗漏）；write-sect 0/0；断电 hold 33 s "
 "→ relay c110…、ping 100% loss、板卡 OFF；串口 378,346 B sha128 "
 "12f6c2ff…；Boot #56 未用。异常/判据：准备报告 kernel 全称哈希第 51 位笔误"
 "（…f3977b… vs 实测 …f3978b…）；out-bridge-port 需官方 "
 "`/interface bridge settings use-ip-firewall=yes`（否则规则 INVALID），手工 sysctl "
 "被 net 守护进程规则重建改写（admin_enable/disable 竞态），以官方开关为准；首跑"
 "仪器缺陷保留于 logs/g1_first_run、g1_second_run、datapath_run1..3。"
)

ROW = {
    "id": "WP12S11R14-K149-PROMO",
    "path": "/interface bridge (bridge2_netfilter/ebtables/xt_physdev) + "
            "/ip|/ipv6 firewall + ovpn-client",
    "action": "Boot #55 Wave 5-B：内核 #149 生产晋级真机回归"
              "（boot54 promo FIT，RAM-only）",
    "applicability": "Y",
    "status": "PASS",
    "note": NOTE,
    "failures": [],
    "ops": 0,
    "time": "2026-12-07 16:16:00",
    "campaign": "726",
    "batch": "WP12S11R14",
    "evidence_dir": "$S/board55_w5b",
}

LEDGER_ENTRY = """

## Boot #55 — Wave 5-B：内核 #149 生产晋级真机回归（2026-12-07）

- **镜像**：FIT `xg-md-fwdfast-p0-boot54-k149-promo.itb` sha256 `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；fdt `83ba0217…`/24,293；ramdisk `9573d4e1…`/99,732,056）；装载 **0x87000000**（`tftp_bytes=116846255`），banner #149。
- **G1 28/28**：22 boot 模块按序（15 base+7 late）、`bridge2_netfilter` 首次上板（`Bridge firewalling registered`）、27 件真实字节与清单全配平、on-demand 5 件（slhc→ppp_generic/mesh/ovpn/macsec/bonding）装载、串口/dmesg 0 Oops/WARN/BUG、write-sect **0/0**。
- **sysctl/D-B**：首跑（测试写入前）官方用户态可见值 **1/0/0/0/0/0 PASS**；重载后 intrinsic **1/1/1/0/0/0**、读 `bridge-nf-call-iptables` 触发 `admin_enable`、写 0→`admin_disable`/写 1→`admin_enable` PASS；每桥 sysfs `1junk` 拒绝、0/1 可写。
- **硬件数据面 56/56**（官方 `use-ip-firewall=yes`；promo `tun.ko` 建 TAP 仪器口 + 真实 `ether3`→OpenWrt peer 线，官方交互式 CLI 编程 + `/ros/iptdump2`/`/ros/iptdump` 内核真值）：ebtables filter 内核 `nentries=1/verdict=-2`、真实 L2+IPv4 帧丢弃（delta=(734,4)）与错端口负例（转发/计数 0）；nat snat `target=snat ethproto=0x0800`，IPv4 源 MAC→`02:11:22:33:44:55`、`mac-protocol=ipv6` 时 IPv6→`02:66:77:88:99:aa`；xt_physdev in/out-bridge-port 命中/负例 + **卸载→refcount0→重加规则自动重载 parity**；IPv4/IPv6 use-ip-firewall 开/关可见性；ARP 转发且 arptables 无 D-B；**metrics 1200/1500 → 分片 1196/452 + 对端重组回包（W4-B2 硬件待证闭环）**。
- **spot 13/13**：bridge2 FDB/ATU、C5 `table=2048 truncated=0 seq` 递增、C6 静态 FDB、mesh 控制面 `ethernet-bridge`、S-11 生命周期。
- **ovpn 18/18**：晋级件 `ovpn.ko 32b82f5f…` 已装载；UDP AES-256-GCM 官方 add 亚秒、monitor connected、双向 ICMP 5/5、隧道 HTTP 200 marker、密文 pcap opcode9=51 且明文 marker=0、板/对端 0 解密错误。
- **清理/终态**：对象/证书/文件全清、`use-ip-firewall` 恢复 `no`、`allow-fast-path` 恢复默认、`keymat-provider default`（清证书时官方新建）删除；**/export 对基线 `board17_wp12y/11_attrib_b28/g1/ros_export_baseline.txt`（`a6fecc31…`）added=0/removed=0（断电前采集，补上一会话遗漏）**；write-sect 0/0；断电 hold 33 s → relay `c110…`、ping 100% loss、**板卡 OFF**；最终串口 378,346 B sha256 `12f6c2ff783931a54e46440b875b16b4c546b147c45d50f25ff6e7b7dec85f29`；Boot #56 **未用**；单飞锁释放；lab 对端容器 macvlan/进程/资产已移除。
- **异常/判据修正（如实）**：① 准备报告 kernel 全称哈希第 51 位笔误（`…f3977b…` vs 实测 `…f3978b…`），以实测件为准；② `out-bridge-port` 规则必须官方 `/interface bridge settings set use-ip-firewall=yes` 才有效，手工写 `bridge-nf-call-iptables` 会被官方 net 守护进程在规则重建时改写（实测多次 admin_enable/disable 竞态），本波以官方开关为准；③ 首跑仪器缺陷（marker 过滤、stats/ping 解析、sysctl 复跑遗留值）保留于 `logs/g1_first_run.log`、`logs/g1_second_run.log`、`logs/datapath_run1..3`。
- **证据**：`$S/board55_w5b/`（`report.md`、`SHA256SUMS`（216 件，`2ff0f81b…`）、`10_g1/`、`20_sysctl/`、`30_datapath/`、`40_spot/`、`50_ovpn/`、`90_cleanup/`、`91_g6verify/`）。

### 台账核对（Boot #55）

- `results.jsonl` 新行 **`WP12S11R14-K149-PROMO` PASS**（batch `WP12S11R14`；append-only）。
- 判定面板：G1 28/28、数据面 56/56、spot 13/13、ovpn 18/18、清理 7/7，均 PASS；无 FAIL/PARTIAL 终态行。
"""


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    pre_lines = sum(1 for _ in open(RESULTS, "rb"))
    pre_sha = sha(RESULTS)
    with open(RESULTS, "a", encoding="utf-8") as f:
        f.write(json.dumps(ROW, ensure_ascii=False) + "\n")
    post_lines = sum(1 for _ in open(RESULTS, "rb"))
    post_sha = sha(RESULTS)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(LEDGER_ENTRY)
    print(json.dumps({"results_pre": [pre_lines, pre_sha],
                      "results_post": [post_lines, post_sha],
                      "ledger_sha_after": sha(LEDGER),
                      "ledger_bytes": os.path.getsize(LEDGER)},
                     indent=1))


if __name__ == "__main__":
    main()
