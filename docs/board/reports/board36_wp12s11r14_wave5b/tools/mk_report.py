#!/usr/bin/env python3
"""Generate the Boot #55 deliverable report.md (server-side deliverable)."""
import sys

CONTENT = r'''# Boot #55 - Wave 5-B：内核 #149 生产晋级真机回归

- 日期：2026-12-07（服务器 ax3lab，CST 15:18-16:16）
- 板卡：XG-040G-MD（Airoha EN7581），RAM-only
- 镜像：xg-md-fwdfast-p0-boot54-k149-promo.itb
  - sha256 122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4 / 116,846,255 B
  - 成员：kernel 5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea（17,088,104 B，banner #149）、fdt 83ba0217…（24,293 B）、ramdisk 9573d4e1…（99,732,056 B）
  - 装载基址 0x87000000（tftp_bytes=116846255，0x86000000 未使用）
- 判定：BOOT #55 PROMOTION REGRESSION PASS（G1 28/28、数据面 56/56、spot 13/13、ovpn 18/18、清理 7/7；0 Oops/WARN/BUG；write-sect 0/0；结束态板卡 OFF、锁 FREE）

> 镜像哈希校正（如实记录）：准备报告 promotion_prep_20261207.md 的 kernel 全称哈希在第 51 位写作 …f3977b…（5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3977b6ee91f651ea），与本波两次独立实测（FIT dumpimage 成员、build149 Image.gz）不一致；实际为 …f3978b…。本报告以实测件为准，准备报告该字符为笔误（不影响镜像与判定）。

---

## 1. 启动与健康（G1，28/28 PASS）

| 检查 | 结果 | 证据 |
|---|---|---|
| 串口 banner Linux version 6.18.60 … #149 | PASS | 10_g1/serial_excerpt.txt |
| tftp_bytes=116846255；relay 预查询 c110… | PASS | 10_g1/boot_driver_events.txt |
| 22 个 boot 模块按序装载（15 base + 7 late） | PASS | 10_g1/proc_modules.txt |
| bridge2 在 switch 后、bridge2_netfilter 在 bridge2 后 | PASS | 同上 |
| bridge2_netfilter 首次上板，dmesg Bridge firewalling registered | PASS | 10_g1/dmesg_boot.txt |
| 27 件交付模块真实字节与清单逐一相等（含 ebtables 1592813b…、ovpn 32b82f5f…、bridge2 adfb1157…、bridge2_netfilter 630e0878…） | PASS | 10_g1/module_sha_board.txt |
| 关键视图符号链接（/ros/<name>.ko、chroot 扁平层、initramfs 根视图）解析一致 | PASS | 10_g1/module_view_sha_board.txt |
| on-demand 5 件装载：slhc→ppp_generic、mesh、ovpn、macsec、bonding | PASS | 10_g1/ondemand_load.txt、proc_modules_after_ondemand.txt |
| 启动窗串口 0 Oops/WARN/BUG；dmesg 0 crash | PASS | 10_g1/serial_crash_scan.txt、dmesg_crash_scan.txt |
| write-sect 0/0；身份/测试 MAC 正常；rootfs 容量可见 | PASS | 10_g1/cli_uname.txt、cli_eth.txt |

说明：xt_physdev/xt_misc 在官方用户态启动后按 refcount=0 被卸载（W2-D3 §6.2 已知行为）；10_g1/xt_physdev_xt_misc_refcnt0_unload_known 记录，重载 parity 在数据面 D6 行证明。

## 2. sysctl 合同 + D-B 懒注册（20_sysctl）

- 首跑（15:26，任何测试写入之前）观测官方用户态可见值 1/0/0/0/0/0（arptables=1，iptables/ip6tables=0，三个 filter/vlan=0），合同 PASS；首跑原始文件被 D-B 重载复跑覆盖，见 20_sysctl/first_run_note.txt（如实记录）。
- 模块重载后 intrinsic 默认 1/1/1/0/0/0 PASS；读 bridge-nf-call-iptables 触发 admin_enable；写 0→admin_disable、写 1→admin_enable（dmesg 逐行证据）PASS。
- 每桥 sysfs nf_call_iptables：1junk 被 kstrtoul 拒绝（JRC=1）、0/1 可写 PASS。
- 复跑 JSON 的 visible_contract 因首跑后自身写入遗留值 1 而记 FAIL（20_sysctl/sysctl_result.json），属仪器顺序伪差异，已由首跑观测与 intrinsic/写读行闭环；非平台缺陷。

## 3. 硬件数据面（30_datapath，最终 56/56 PASS）

夹具（RAM-only，已报备式记录）：官方 use-ip-firewall=yes 打开 bridge-nf（这是 out-bridge-port 规则校验与 D-B 常驻的官方开关；手工 sysctl 会被官方 net 守护进程在规则重建时改写为 0，实测多次 admin_enable/disable 竞态）。官方桥 b55br（内核 br0，端口 ether3+lan2，fast-forward=no、allow-fast-path=no、hw=no）。真机仅 ether3（eth1）有活对端（OpenWrt peer 192.168.70.2，用户 2026-12-05 拓扑确认；lan3 按用户令完全排除，lan4 管理口不做破坏性测试）。用 promo initrd 自带的 tun.ko（8f7d2815…，非交付集，仅测试仪器）建持久 TAP tap0 并从内核侧挂入官方桥作为第二端口：注入帧经真实 eth1 物理线出板，对端（OpenWrt peer）的 ARP/ICMP 回包为接收端真值；af_packet 同步在 eth1 抓 OUTGOING/ingress。所有规则经官方交互式 CLI 编程，内核真值用 /ros/iptdump2（ebtables）与 /ros/iptdump（IPv4/IPv6 filter 条目）读取。

| 行 | 断言 | 结果 | 关键证据 |
|---|---|---|---|
| D1 | /interface bridge filter add chain=forward action=drop → 内核 filter nentries=1、standard target verdict=-2 | PASS | 30_datapath/d1_ebt_add.txt、kernel_ebt_d1.txt |
| D2 | 真实帧（L2 0x88b5 + IPv4）被丢弃；计数器 bytes/packets delta=(734,4) | PASS | d2_drop_fixture.txt、stats_filter_b55-ebt-d.txt |
| D3 | 错端口负例 in-interface=lan2：帧照常转发（eth1 OUTGOING），该规则计数 0 | PASS | d3_neg_fixture.txt、kernel_ebt_d3.txt |
| D4 | 移除规则后内核表空、转发恢复 | PASS | kernel_ebt_d4.txt、d4_restore_fixture.txt |
| D5 | nat snat：内核 nat nentries=1 target=snat ethproto=0x0800；IPv4 源 MAC 改写为 02:11:22:33:44:55；L2 负例不改写；mac-protocol=ipv6 时 IPv4 不改写、IPv6 改写为 02:66:77:88:99:aa；移除恢复 | PASS | kernel_ebt_d5*.txt、d5_*_fixture.txt |
| D6 | xt_physdev：加规则自动装载（/proc/modules+ip_tables_matches）；in-bridge-port=ether3 丢弃对端 ICMP 回包且计数增长；错端口 lan2 回包转发、计数 0；out-bridge-port=ether3 丢弃出向请求、错端口转发；卸载→refcount0→重加规则自动重载→matcher 再次生效 | PASS | d6_*_fixture.txt、d6_reload_*.txt、kernel_ipt_d6_in.txt |
| D7 | use-ip-firewall IPv4：开→规则入内核（entries≥5）、转发 ICMP 丢弃、回包被拦、计数 +3；官方开关关→转发、回包可见、计数 0（不可见） | PASS | d7_*_fixture.txt、stats_ip_b55-ip4.txt |
| D8 | use-ip-firewall IPv6：开→IPv6 帧丢弃、计数 +1；关→转发、计数 0 | PASS | d8_*_fixture.txt、stats_ipv6_b55-ip6.txt |
| D9 | ARP 正常桥转发（eth1 ingress + tap 转发双证）；bridge-nf-call-arptables 读写不触发 D-B 懒注册（admin_enable 计数不变） | PASS | d9_arp_fixture.txt、d9_arptables_write.txt |
| D10 | W4-B2 硬件待证闭环：桥 MTU 1200/端口 1500、1628 B IPv4 → eth1 上恰好两片 IP total 1196（MF=1,off=0）/ 452（MF=0,off=1176）；对端重组后回 ICMP echo reply（tap 收到 1 条） | PASS | d10_mtu.txt、d10_fixture_json.json、d10_frag_fixture.txt |

## 4. 交付集 spot（40_spot，13/13 PASS）

- bridge2 硬件 FDB spot（lan2，可用口）：bridge/port 建立 → 静态 host 加 → ATU 命中 → 删 → ATU 消失（atu_before/after_add/after_remove.txt）。
- C5：ATU 3 次读 table=2048 truncated=0，seq 递增；C6 与上述静态 FDB 同行（c5_atu_*.txt、spot_result.json）。
- mesh 控制面 spot：lan2 active-port-type=ethernet-bridge（mesh_port_print.txt）。
- S-11 spot：bridge/ip firewall/ipv6 firewall 官方生命周期、/system resource print write-sect 0/0、/interface ethernet monitor lan2（s11_spot.json、cli_transcript_spot.log）。
- S-11 判据说明：spot 生命周期仅确认官方 CLI 接受/打印/删除；数据面判据已由第 3 节提供。

## 5. ovpn 快速数据面（50_ovpn，18/18 PASS）- 晋级件 ovpn.ko 32b82f5f

- 对端：按 Wave 3A 记录的 xgser LXC macvlan 192.168.50.114、同一 OpenVPN 2.4.7 静态件 9fd9353f…、同一 PKI/配置；板经 lan4 管理网连接（非破坏性；真实密文走 lan4 硬件路径）。
- PKI：dbgsh 文件命名空间推送 + 官方 /certificate import（未改 RouterOS 路由，规避 Boot #53 事故根因）。
- 行：官方 /interface ovpn-client add UDP/AES-256-GCM 亚秒；monitor status: connected + AES-256-GCM/SHA256；板→对端与对端→板 ICMP 均 5/5；隧道 /tool fetch HTTP 200、29 B marker 内容；统计 RX/TX packets=19/25；板 dmesg 0 decrypt error；对端 0 AEAD/bad packet ID/unknown IP version。
- 密文 pcap（对端 eth1，pcapcap）：72 包，其中 opcode 9 = 51，明文 marker 命中 0；隧道内 tun0 pcap：36 包、ICMP 20、marker 2（50_ovpn/sniff-b55ug.pcap、tun0-b55ug.pcap、pcap_stats.json）。
- 模块真值：板载 /ros/lib/modules/6.18.60/misc/ovpn.ko = 32b82f5f…/511,840 B 已装载（与板级已证 c7f06dab… 同源双构建，等价性上板闭环）。

## 6. 清理与出口基线（90_cleanup，7/7 PASS）

- 板卡对象归零（ovpn-client/bridge/mesh/certificate/file/IPv4/IPv6 firewall 全空）；/interface bridge settings use-ip-firewall 恢复官方默认 no；allow-fast-path 恢复默认；keymat-provider default（清证书时由官方用户态新建）已删除。
- Linux 仪器移除：tap0 删除、tun 卸载、debugfs umount。
- /export 全差分（断电前，上一会话遗漏项）：与基线 board17_wp12y/11_attrib_b28/g1/ros_export_baseline.txt（sha a6fecc31…）added=0 / removed=0；90_cleanup/export_post_cleanup.rsc、export_diff_stats.json。
- write-sect 0/0；dmesg/串口 0 crash。

## 7. 终态与纪律

- 使用 Boot #55 一次（#56 未用）；断电 relay D0 01 保持 33 s → 查询 c110…、ping 100% loss、板卡 OFF；最终串口 378,346 B sha 12f6c2ff783931a54e46440b875b16b4c546b147c45d50f25ff6e7b7dec85f29（91_g6verify/）。
- 全程 RAM-only：无 saveenv、无 flash/NAND 写入、无包安装；U-Boot bootargs 仅本次运行期 env（§8.2 精确 839 B 行，insmod 216 B/15 件、insmodlate 80 B/7 件）。
- 单飞锁 /work/cli_test_726/.lock 全程持有（外部 flock holder），结束时释放；lab 对端容器 macvlan/进程/资产已移除，恢复原状。
- 无 git 操作；台账 append-only。

## 8. 证据索引

- 会话根：$S/board55_w5b/（$S = …/staging/wp12）
- 启动/健康：10_g1/；sysctl/D-B：20_sysctl/；数据面：30_datapath/；spot：40_spot/；ovpn：50_ovpn/；清理/出口：90_cleanup/；断电/串口：91_g6verify/
- 哈希/清单：SHA256SUMS（本目录）；FIT 成员提取：00_preflight/fit_members/ 与 preflight_result.json
- 关键 JSON：g1_result.json、sysctl_result.json、datapath_result.json、spot_result.json、ovpn_result.json、cleanup_result.json

（完）
'''

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "report.md"
    with open(out, "w", encoding="utf-8") as f:
        f.write(CONTENT)
    print("wrote", out, len(CONTENT))
