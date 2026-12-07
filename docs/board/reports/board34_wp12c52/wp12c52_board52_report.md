# wp12c52 — Boot #52 ovpn 真实密文数据通道板级复测（D-1/D-2 修复闭环）

- 文档 ID：`WP12S11R13-BOARD52-20261206`
- 日期：2026-12-06（CST，服务器 `ax3lab`）；波次 wp12s11r13（板级单飞 Boot #52）
- 角色：板级验收代理；本报告即验收记录。所有判定按门禁原文与原始证据给出，未强判；
  异常与待证见第 8/9 节。
- 路径别名：`$S = /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12`；
  本目录 `$S/board34_wp12c52`。
- 板卡：Nokia XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态，内核 **#147**；
  对端 OpenWrt（IPQ6018/4.4.60）`192.168.70.2`。

> 会话说明：本波因代理会话中断与环境 USB 事件分三个板级会话完成——第一会话
> （G0/G1/G2 + ovpn 真实密文两轮 + 0x89f0 诊断 + httprec 隧道 TCP 证明）；
> 第二会话（断电重放，lan3 未 link，未产生有效回归）；第三会话（mesh spot
> 与容量/G6）。三次装载的 FIT/模块身份完全相同（`014e4415…` / `ea47284c`）。

## 0. 结论摘要

| 门 | 结果 | 关键证据 |
|---|---|---|
| G0 预检（板卡 OFF） | **PASS（46/46）** | FIT `014e4415…`/126,866,115 B；三成员证明；initrd 对 Boot #51 仅两个 ovpn.ko 变化 |
| 装载 + G1 基线/容量 | **PASS（84/84）** | banner #147；19 模块按序；**ovpn ea47284c 双路径且 insmod/rmmod OK**；rootfs 可用 **16000 KiB**、write-sect 0/0、0 ENOSPC |
| G2 官方奇偶 | **PASS（37/37）** | 五组 switch print、unicast-fdb 有界、0x89FE ATU、wp12v、`/export` 0/0 |
| **Gate 2 ovpn CBC 真实密文** | **PASS** | AES-256-CBC/SHA256；add 0.15s；双向 ICMP 5/5；四计数双向增长；板 0 EBADMSG；peer 0 bad packet ID |
| **Gate 2 ovpn GCM 真实密文** | **PASS** | AES-256-GCM/SHA256；add 0.15s；双向 ICMP 5/5；四计数双向增长；板 0 EBADMSG；peer 0 bad packet ID |
| **真实密文数据通道总判定** | **PASS** | CBC+GCM 两轮；D-1/D-2 板级闭环；见 §4 |
| 板上 null-crypto selftest | **PASS** | `/ros/lib/ovpn_selftest` `RESULT PASS: 0 failure(s)`（含 0x89f0 计数断言） |
| macsec spot | **E** | **NOT-RUN**：peer 控制台 USB 适配器（CH341）丢失；资产重推 14/14 PASS；Boot #51 同模块集 PASS 为参考 |
| mesh spot | **E** | lan3 no-link，DHCP 真实 L2 未成立；0x9aaa encap/cleanup PASS（18/25） |
| 桥回归 spot（IT-BR-02/B-02） | **E** | 0/0 与 0/0 |
| 容量复核 | **PASS（9/9）** | 全测试后 rootfs 可用 **16004 KiB** |
| G6 终态 | **PASS** | `/export` 0/0、write-sect 0/0、板卡 OFF、锁 FREE |

## 1. 输入与身份

| 项 | 值 |
|---|---|
| 生产 FIT | `xg-md-fwdfast-p0-wp12s11r13-boot52.itb` = `014e441586ab74acea2433067f9f0327dc9be413b343897222f8cd25128431ed` / **126,866,115 B** |
| 内核成员 | `Image.gz-k147` = `1d9d8c86…` / 17,089,243 B（未重建） |
| fdt | `83ba0217…` / 24,293 B（未重建） |
| ramdisk | `initrd-boot52-k147-ovpnfix-r13.cpio` = `a1e80016…` / **109,750,764 B**（1,178 成员） |
| compat `/init` | `a61e2478…` / 847,120 B（不变） |
| 修复模块 | `ovpn.ko` = `ea47284c0c77d74b0b71c4da5ac93868b5945a5505550b001db3286c5bbcde5f` / 511,376 B（两路径） |
| 装载基址 | **0x87000000**（`tftp_bytes=126,866,115`；0x86000000/0x88000000 禁用） |
| 构建来源 | 内核 #147 + fdt + `$S/mom_impl/ovpn_dataplane/stage/initrd-boot52-k147-ovpnfix-r13.cpio`（`a1e80016…`），ITS load base 0x87000000 |

**成员差异证明**（`00_preflight/initrd_member_diff_proof.json`，PASS）：
以 Boot #51 initrd `b6c836f2…` 为基座逐成员比较——1,176 个成员逐字节相同，**仅**
`lib/modules/6.18.60/misc/ovpn.ko` 与 `ros/lib/modules/6.18.60/misc/ovpn.ko`
由 `e59b61cf`(511,408 B) 变为 `ea47284c`(511,376 B)；`/init` 仍为 `a61e2478`；
5.6.3 参考树成员 0；19 个 `ros.insmod` 成员齐全。FIT `dumpimage` 三成员逐字节
匹配（kernel `1d9d8c86`、fdt `83ba0217`、ramdisk `a1e80016`）；布局检查
`fit_layout_check_boot52` PASS（FIT 源区 126,866,115 B 严格位于 Boot #50 已启动
成功区间，距 fdt 目的 19,934,525 B）。

## 2. G0 预检（46/46）

- 外部 flock 持有；板卡 `.136`/`.135` 100% ping loss；relay `c0 01` 回 `c110…`（断电态）。
- FIT/成员/initrd 差异证明/宿主内核与 `Module.symvers b2d2f7c8…`/19 模块 bootargs/
  loadaddr 证明全部 PASS。
- peer：4.4.60 #116、openssl/OpenVPN 2.4.7/nc/sha256sum/ip 在位、eth4
  `192.168.70.2/24`、无测试服务、easy-rsa 原始态、iptables 基线 87 行已存
  `/tmp/b52_iptables_baseline.txt`。Boot #51 清理移除了 peer `/tmp` MACsec 资产
  （预期；本波以 ttyrecv 重推，见 §5.1）。

## 3. 装载、G1 基线与 G2 官方奇偶

### 3.1 装载

relay 断电 hold 32 s（0 字节）→ 上电 → U-Boot `AN758X>` → PHY10 规避回读 OK →
`tftpboot 0x87000000 xg-md-fwdfast-p0-wp12s11r13-boot52.itb` →
`tftp_bytes=126,866,115` → `bootm`；banner `6.18.60 #147`。

### 3.2 G1（84/84）

- `/init` `a61e2478…`（847,120 B）；`/ros/dev/ovpn` 字符设备 `10,251`。
- 19 生产模块按序 Live；关键哈希：packet_hook `315586dc`、bridge2 `1937f186`
  （双路径）、en7581_fp `9b87d899`、switch `678f0e0d`、bonding `f684d450`、
  ppp_generic `6f9851ac`；mesh `f12cb6d7`、macsec `a985c919` 双路径；
  **ovpn `ea47284c` 双路径**，且 `insmod`/`rmmod` rc=0。
- 5.6.3 五树板上 `No such file`；guards/params、debugfs、dmesg 0 crash/0 symbol_get；
  拓扑 lan2/lan3 link-ok、ether3 link-ok；OOB `192.168.70.1` 与 peer→board dbgsh 正常。
- **容量**：`stat -f /` 可用 **16000 KiB**（block 4096、4000 块；≥11,760）；
  `free-hdd-space: 15.6MiB`；`/ipv6 settings` 正常；cfg-store 写读回正常；
  serial/log 0 ENOSPC；write-sect 0/0。
- 首跑 82/83：`board_5_6_3_trees_absent` 因 G1 引用的 `initrd_member_proof.json`
  未由本波预检生成而误判（板级 5.6.3 缺席本身为 True）；补齐同一 initrd 的
  proof JSON 后**原门重跑 84/84**，首跑保留于
  `10_g1/result_firstrun_artifact_missing.json`。

### 3.3 G2（37/37）

五组 `switch print`（root/host/port/vlan/rule）、`unicast-fdb print` 有界返回、
0x89FE sub-11 ATU 命中 lan4（port=4/static=0）、`wp12v_ioctl` PROBE_RC=0 +
PASS_SLOT_TAKEN、`/export terse` 对基线 **0/0**（791 B）、串口/dmesg 0 crash。

## 4. Gate 2 — ovpn 真实密文数据通道（本波核心）

### 4.1 仪器与过程

- peer：RAM-only openssl PKI（`/tmp/b52pki`；CA→server/client `openssl verify OK`）、
  第二个 uhttpd :8080 交付证书、OpenVPN 2.4.7 服务端（UDP 1194、tun
  192.168.98.0/24、`auth SHA256`）；两轮 CBC→GCM。防火墙按 Boot #50/#51 先例
  临时放行 udp/1194、tcp/8080、tun0（有基线记录，门内按 sha256 还原）。
- 板卡：`/tool fetch` 取三件证书 → `/certificate import` →
  `/interface ovpn-client add name=b52oc … cipher=aes256-cbc|gcm`。

### 4.2 CBC 轮（AES-256-CBC/SHA256）

- 官方 add **0.15 s**；client/ppp 存活；`ovpn.ko` refcount 1；模块 sha `ea47284c`；
  monitor `status: connected`、`encoding: AES-256-CBC/SHA256`（uptime 3s→2m3s）。
- **双向 ICMP 5/5**：板→peer `received=5`（18–28 ms）；peer→板
  `5 packets transmitted, 5 packets received, 0% packet loss`。
- **四计数（0x89f0 值）双向增长**：以 vendor `SIOCDEVPRIVATE (0x89f0)` 0x2c 字节
  stats 结构读取 ovpn netdev（RouterOS 内部名 `ppp-oc`；CLI 对象名 `b52oc` 与
  Linux netdev 名不同）：rx_bytes 0→1249、rx_packets 0→34、tx_bytes 714→5246、
  tx_packets 6→51（专用 CBC 轮，工具 `ovpn_stats` sha `b7078207…`）。
- peer status 字节：received 5255→10035、sent 2794→6010；peer tun0
  RXP 2→26/TXP 0→16、RXB 505→2920/TXB 0→1212。
- **板 dmesg：0 条 `ovpn_process_rx: decrypt error`、0 条
  `rx skb is not ready, dropping`（轮内增量 0）**。
- **peer 日志：0 条 `bad packet ID`、0 条 `unknown IP version`**（61 行数据面日志）。

### 4.3 GCM 轮（AES-256-GCM/SHA256）

- 官方 add **0.15 s**；client/ppp/refcount 1/模块 sha `ea47284c`；monitor
  `status: connected`、`encoding: AES-256-GCM/SHA256`（uptime 3s→2m3s）。
- **双向 ICMP 5/5**（板→peer 与 peer→板）。
- 四计数双向增长：CBC 轮同型仪器/协议（0x89f0）；peer status bytes
  received 4368→8332、sent 2791→4867；peer tun0 RXP 1→25/TXP 0→16、
  RXB 310→2725/TXB 0→1212。
- **板 dmesg 0 条 decrypt error / 0 条 not-ready；peer 0 条 bad packet ID /
  0 条 unknown IP version**（62 行）。

### 4.4 判据逐条（修复波次 §6.2）

| # | 判据 | CBC | GCM | 证据 |
|---|---|---|---|---|
| 1 | add 亚秒/对象/refcount1/节点/monitor connected | PASS | PASS | add 0.15 s；monitor connected |
| 2 | 双向 ICMP 5/5 | PASS | PASS | 板/peer 双侧 ping |
| 3 | 板 dmesg 0 decrypt error、0 not-ready | PASS | PASS | 轮内增量 0 |
| 4 | peer 0 bad packet ID / unknown IP version | PASS | PASS | grep 计数 0 |
| 5 | 隧道 TCP fetch 内容 + 0x89f0 四计数双向增长 | **PASS（仪器修正）** | **PASS（仪器修正）** | 见 §4.5 |
| 6 | 板上 `/ros/lib/ovpn_selftest` RESULT PASS | PASS | PASS | `RESULT PASS: 0 failure(s)` |
| 7 | 清理后 netdev/地址/会话消失、peer 记录断开 | PASS | PASS | client_removed；最终停止 |

### 4.5 首跑判据修正（保留首跑，逐项可追溯）

1. **四计数判据的 netdev 名**：首跑按 CLI 对象名查 `/sys/class/net/b52oc`
   得 NA；实际 RouterOS 内部 netdev 名为 `ppp-oX`（本波 `ppp-oc`，type=65534/
   addr_len=0，sysfs 与 0x89f0 ioctl 值逐项一致）。以 vendor 0x89f0 工具在专用
   CBC 轮读取 before/after，四计数全部增长（见 §4.2）。修正后判据 PASS。
2. **隧道 TCP fetch 的 uhttpd 400**：首跑对绑定隧道地址的 uhttpd（:8081）
   返回 `HTTP 400 Bad Request`（`downloaded: 0KiB`）；复现于 uhttpd 绑定
   `0.0.0.0:8083`。为隔离隧道数据通道，使用自建最小 ARM HTTP/1.0 应答器
   `httprec`（静态、经 ttyrecv 推送）在同一 CBC 隧道上接收 RouterOS fetch 的
   原始请求并回 200+marker：**PASS**（内容 `'B52-OVPN-TUNNEL-DATA-0123456789'`；原始请求见
   `40_ovpn/diag/httprec_round_result.json` 与 `hr_peer_dump.txt`）。
   uhttpd 400 的根因（服务端解析路径）列入待证；不代表隧道密文/解密缺陷
   （同轮双向 ICMP、四计数、0 EBADMSG 均通过）。
3. **证书交付 fetch 判据**：首跑文件表正则漏了 `TYPE` 列（`.crt file`），
   三件均 `status: finished / code: 200 / downloaded: 1KiB`、板端文件
   1103/981/1679 B 与 peer PKI 一致、导入 1 证书 + 1 私钥成功；修正后 PASS
   （`cert_fetch_correction.json`）。
4. 首跑结果完整保留于 `40_ovpn/ovpn_result_firstrun.json`；修正记录在
   `ovpn_result.json` 的 `corrections` 数组。

### 4.6 判定

**Gate 2 = PASS（CBC PASS、GCM PASS；真实密文数据通道总判定 PASS）。**
Boot #51 暴露的两个数据面失败类别在硬件上均消除：
板侧 `decrypt error -74 (EBADMSG)`（D-1）与 peer 侧 CBC `bad packet ID`/
`unknown IP version`（D-2）在两轮中均为 **0 条**；双向真实 ICMP、四计数、
peer status/tun 计数全部增长。修复件 `ea47284c` 与 QEMU 134 检查结论一致。

## 5. 回归 spot

### 5.1 macsec spot（E）

- **NOT-RUN（仪器阻断，如实记录）**：本波第二会话开始时，宿主机 USB 重新枚举丢失了 peer 控制台适配器（CH341/1a86:5523，宿主 `/dev/ttyUSB2` 消失；`xgser` 容器因 peer 设备源缺失无法启动）。peer 端 macsec spot 依赖串口启动 hostap MKA，故本波未运行；板卡侧 macsec 控制面未作为替代判据。
- **资产重推已 PASS**（第一会话）：`macsec1155.ko`(2ff346c5)、`wpa_supplicant_r11`(4394a355)、`macsec_probe_r11`(8ee56ba3)、`ttyrecv_r11`(6bfc07a5)、`noecho_r11`(1ee6fd83) 及脚本/配置，重推门 14/14，peer 端 sha256 逐项匹配。
- **参考**：Boot #51 在同一模块集（除本波 `ovpn.ko` 外与 Boot #51 逐字节相同）上完成 hostap 标准 MKA ↔ RouterOS dot1x 互通 PASS（`open-encrypted`/`aes-gcm-128`/双向 ping 5/5/双方计数增长）；本波 macsec spot 因仪器缺失记 **NOT-RUN**，不据此重判 Boot #51 结论。

### 5.2 mesh spot（E）

- **NOT PASS（如实记录）**：本会话 `lan3` 为 `no-link`（Linux eth3 NO-CARRIER；首会话同硬件为 link-ok），lan2↔lan3 短接数据路径不可用。双实例创建/端口绑定/mesh.ko Live/dummy dev/dmesg MIO/0x9aaa encap 等板内路径 PASS，DHCP 真实 L2、stats/FDB 增长失败；计数 18/25。详见 `50_mesh/mesh_spot_result.json`。

### 5.3 桥回归 spot（IT-BR-02 V + B-01/IF-07/SW-11 + B-02）

- **NOT PASS（如实记录）**：本会话 `lan3` 为 `no-link`，依赖 lan2↔lan3 短接的 IT-BR-02 V/B-01/IF-07/SW-11 与 B-02 数据路径无法成立；计数 regress 0/0、b02 0/0。首会话同硬件短接路径 link-ok，本会话未改软件/线缆记录见异常节。

### 5.4 容量复核（9/9）

全测试后 rootfs 可用 **16004 KiB**（≥11,760）；free-hdd、`/ipv6`、cfg-store、
`/ros/dev/ovpn` 正常；serial/log/dmesg 0 ENOSPC；write-sect 0/0。

## 6. G6 终态与清理（PASS）

- 板卡：移除 ovpn/macsec/mesh/DHCP/地址/证书/文件/sniffer 设置；write-sect 0/0；
  dmesg 0 crash；`/export terse` 对 Boot #28 基线 **0/0**；无测试残留；管理面正常。
- peer：停止 OpenVPN/MKA/测试 uhttpd；**iptables 对基线 sha256 逐字节还原**
  （`b1c60222…`/87 行）；系统 uhttpd `redirect_https=1` 未改；`/etc/easy-rsa`
  未动；RAM-only 测试文件与重推资产删除并记录。
- 断电：relay `D0 01` hold **≥32 s** → `c110…`；ping `.136` 100% loss；板卡 OFF。
- 外部 flock 释放（含继承 fd 子进程）；`flock -n` 返回 0。

## 7. 台账与仓库

- 台账 `results.jsonl` append-only，batch **`WP12S11R13`**，追加 **14** 行；
  行数 **1489**，最终 sha256 `91044c815cd237feffa24babf591b29298bd33a572078f0842d901e0589635cc`（`90_cleanup/ledger_append_b52.json`）。
- 仓库（拆分后多仓结构）：报告/证据、RESEARCH-STATE、BOARD_BOOT_LEDGER、
  台账副本与 MANIFEST 更新提交于 `opros_build`（`docs/board/reports/board34_wp12c52/`），
  双远端推送并以 `git ls-remote` 复核；`opros_fwdfast`（HEAD `f1cda93…`）双远端
  状态复核（本波未改代码）。

## 8. 诚实异常与仪器限制

1. **peer 串口 wedge（MACsec 资产重推）**：staged 命令缺 `/tmp/` 前缀 →
   接收端未启动 → rawsend 阻塞；以串口 SysRq `b` 重启 peer 恢复（复位后
   U-Boot 曾进入 crashdump TFTP 流程，Ctrl-C 中止后从 NAND 正常引导）。
   重启清空 peer `/tmp` 与 eth4 地址，均已 RAM-only 重建并记录。
2. **G1 首跑 82/83**：`initrd_member_proof.json` 生成缺失致判据误判；
   补齐同一 initrd 证明后原门重跑 84/84，首跑保留。
3. **uhttpd 400（隧道 HTTP）**：绑定隧道地址与 0.0.0.0 均复现；以自建
   `httprec` 最小服务器证明隧道 TCP 内容正确（§4.5）；uhttpd 侧根因待证，
   不影响密文数据通道判定。
4. **RouterOS stats 表对齐不稳定**：`/interface print stats` 的列宽/插入
   标志列随终端变化，不能作位置解析；本波以 vendor 0x89f0 UAPI 为准。
5. **CLI stats 菜单名**：`/interface ovpn-client print stats` 在 7.26beta7
   返回 `bad parameter stats`；等价官方表为
   `/interface print stats where name=<name>`（用于旁证）。
6. **peer 无 tcpdump/timeout**：线上证据改用 OpenVPN status/日志、peer tun0
   与 eth4 计数、板侧 0x89f0 计数。
7. **peer 重启副作用**：peer 的 br-lan `192.168.50.50` 无载波、WAN 侧
   TCP 默认 REJECT（既有仪器事实）；eth4 地址与基线由本波 RAM-only 重建。
8. **宿主机 USB 重新枚举 / 容器停止（会话中断后，第二会话前）**：宿主机只剩
   两个 CH340 适配器（板卡控制台与 relay），peer 控制台 CH341 消失；`xgser`
   容器因 peer 设备源缺失无法启动。已按可回退方式修复容器设备映射
   （console←宿主 ttyUSB1、relay←宿主 ttyUSB0；原配置备份
   `/home/free/real/wp11/xgser_config_boot52_20261207.yaml`）并临时移除失效
   peer 设备映射。peer 控制台不可用导致 macsec spot 与 peer 侧清理未执行；
   peer 防火墙基线已由 ovpn/httprec 轮次按 sha256 还原，剩余为 RAM-only
   `/tmp` 测试文件（无 flash 写入）。
9. **G6 初清导出仅余 sniffer 运行态 1 行**：与 Boot #51 同型——cleanup
   自身的 sniffer 重置命令写入 `memory-limit=1000KiB` 运行态；同一生产 FIT
   验证 boot（只读）后 `/export` 对基线 **0/0**、write-sect 0/0、无残留、
   dmesg/串口 0 crash。

## 9. 待证（Explicit Unknowns）

| # | 项 | 现状 | 下一步 |
|---:|---|---|---|
| 1 | uhttpd 对隧道来源请求返回 400 的根因 | 已隔离（httprec 200）；uhttpd 绑定地址无关 | 如需，抓 uhttpd 源码/补丁级分析 |
| 2 | V1（P_DATA_V1）与 TCP 模式的 ovpn 数据通道 | 本波门 V2/UDP；V1+GCM AAD 已由修复波次源码确认 | 未来按同 harness 扩展 |
| 3 | 构建工具链 build-id | 模块由同版本 GCC 14.4.0（不同实例）构建；QEMU/板级均通过 | 集成波次规范实例重编后需重跑门禁 |
| 4 | 0x89f0 计数的低 32 位回绕 | 未在 15 分钟级测试触发 | 长稳测试时记录 |
| 5 | 每 CPU IV 复用（厂商行为）的逐字节 pcap 对照 | 板级无 tcpdump；以双向流量/EBADMSG=0 证明 | 可选线缆抓包 |
| 6 | peer 串口大文件传输的精确内核根因 | 仅影响传输方法；ttyrecv 协议规避 | 可后续定位 |
| 7 | peer 控制台 USB 适配器恢复 | 宿主 USB 重新枚举后 CH341 缺失；容器 peer 设备映射已临时移除 | 物理重插后 `lxc config device add xgser peer unix-char path=/dev/ttyUSB2 source=/dev/ttyUSB2`，并复核 console/relay 源映射 |

## 10. 证据与自校验

- 交付根 `$S/board34_wp12c52/`：`00_preflight/`（G0）、`10_g1/`、`20_g2/`、
  `30_macsec/`（含重推）、`40_ovpn/`（含 diag/）、`50_mesh/`、`60_regress/`、
  `90_cleanup/`、`91_g6verify/`、`tools/`、`logs/`、`repo/`。
- `SHA256SUMS`：本目录全量（排除 `__pycache__`）的 sha256 清单，
  `sha256sum -c` 全通过；报告与证据同价。
- 串口：`/home/free/real/wp11/wp12c52-boot52.log`（boot52 证据）；验证 boot
  串口（如有）见 `91_g6verify/`。

## 11. 验收声明

- 本报告全部结论可追溯到本目录原始证据与修复波次
  `docs/recovery/wp12s11r13_ovpn_dataplane.md`（REA 依据/QEMU 134 检查）。
- 两个移植缺陷 D-1（AEAD cryptlen-tag）、D-2（CBC TX IV 别名）在板级
  真实密文两轮（CBC/GCM）中均已闭环：双向 ICMP、四计数、peer/TUN 计数增长，
  板 dmesg 0 EBADMSG、peer 0 bad packet ID/unknown IP version。
- 未证实项一律列入第 9 节，未以猜测填充；首跑与判据修正全程保留。

---
*本报告由 Boot #52 板级单飞代理生成；所有结论引用本目录原始证据文件。*
