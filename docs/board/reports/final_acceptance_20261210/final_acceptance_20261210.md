# 终极业务级验收报告 — 官方 CLI/WinBox 业务门清零 + IGMP B2–B5 复核（Boot #75 / kernel #150）

- 日期：2026-12-10（CST）；执行窗口约 11:20–12:10 UTC
- 波次：FINAL-ACCEPTANCE（PENDING-CREDENTIALS 业务门 + IGMP B2–B5 闭环尝试）
- 项目：XG-040G-MD（Airoha EN7581），官方 RouterOS 7.26beta7 用户态 + 我方内核 6.18.60 `#150 SMP Thu Dec 10 18:27:02 CST 2026`
- 板卡：**RUNNING Boot #75**，FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e`；启动 64 模块、串口 0 crash
- 规则：R-01（REA-first/官方二进制为准）、R-03/S-1、R-05（PON R1–R10）、R-06（单飞）、R-09（不推送）、R-10（证据）、S-2、S-5、S-6、S-10
- 凭据纪律（PON R10）：凭据只存在于服务器 `~/.ros_env`（chmod 600）；`source` 与 `SSHPASS` 派生在同一 shell 进程内；全程未回显/未落盘/未截图；证据目录结构扫描 `env_file_copies=0`、`full_env_content_hits=0`，仅脚本变量引用（详见 §5.5）
- 交付语言：中文（S-2）

---

## 0. 结论摘要

| 域 | 门 | 判定 | 关键证据 |
|---|---|---|---|
| G01 | 隧道管理器（官方 CLI add/set/remove） | **PASS** | eoip/gre/ipip 全部 add 成功；MTU 1458/1476/1480；`set mtu=1400` 后 actual-mtu=1400（3 s 事件收敛）；remove 后对象与内核设备全消失；dmesg 0 crash |
| G34 | `/queue type` pcq/sfq/red | **PASS** | 三种 kind 官方 CLI add/print/remove；选项回显完整；`sch_pcq/sch_sfq/sch_red` Live |
| G15 | service-port 表 + FTP helper 实流 | **PASS（含平台发现）** | 7 类 helper 条目与端口正确；FTP 控制连接真实建立并**自动附着 ftp helper**，`/proc/net/nf_conntrack_expect` 出现 1 条期望、关闭后归零；发现 6.18 懒挂钩与启动参数缺口（§4.1） |
| G02/G10 | layer7-protocol + application-mark 规则 | **PASS（配置级）** | l7 对象/规则合法可打印；`application-mark=0` 合法；非零 mark 被 net 以空应用表判 INVALID（环境语义，§4.3）；规则全部接受/打印/删除 |
| G06–G14 | REDIRECT/NETMAP/SAME/TARPIT + connbytes/statistic/string/tls 规则 | **PASS（配置级）** | 8 条规则全部接受/打印/删除；发现 2 处官方参数约束（random 整数、tls-host 需 tcp）；INVALID 标志与 conntrack 激活时序相关（§4.2） |
| G16 | pptp-client 创建 | **PASS** | 官方 CLI add/print/remove；`/dev/pptp`、`/dev/sstp` 在；pptp/sstp 模块 Live |
| PON | 四层 CLI（mode/omci/oam/status）+ SET/回读/还原 + `config` 负例 | **PASS** | 官方 PON print detail、四层 print/detail/value-list、status 30 字段全可读；mode/omci/oam 写入经 `/ram/pon.conf` 验证并**逐字节还原**；`/interface ethernet pon config` = `bad command name config` |
| IGMP | B1 | **PASS** | bridge2 Live、`br_igmp_*` 符号在、kprobe 可注册、官方 `/nova/bin/bridge2` 随桥启动 |
| IGMP | B2–B4 | **BLOCKED-BY-ENVIRONMENT** | 空闲口与 ax3lab 不同 L2：100 广播 + 100 组播实测 0 到达、kprobe 0 命中；唯一同 L2 口为管理口 lan4（禁止入桥） |
| IGMP | B5 | **PASS（负向）** | 桥存在期间无虚假 `br_igmp_notify`/`br_igmp_add`；CPU/内存正常；无 crash |
| WinBox | PENDING-USER 可视行 | **CLOSED-BY-USER** | 用户 2026-12-10 判定“winbox验收Ok”；本波 CLI 独立复现其 Applied 值（des=1/operator-id=123） |
| 终态 | export / write-sect / 清理 / 管理面 / 凭据 | **PASS** | export 配置体 diff=0（仅 RouterOS 时间戳头不同）；write-sect 0/0；残留扫描全空；ping 3/3、管理 SSH 存活；凭据结构扫描 0 泄漏 |
| 内存 | 内核 slab 泄漏（验收期间发现） | **P0 发现 → 已 RAM-only Boot #76 清除** | SUnreclaim ~249 MB、MemAvailable ~6.5 MB 且空闲仍增长；同 FIT 重启恢复基线；根因待复现（§4.6/§5.6） |

**总判**：业务级 PENDING-CREDENTIALS 门在 Boot #75 上全部执行并给出判定；新增平台发现 2 项：① conntrack 挂钩启动参数缺口（影响官方 conntrack 数据面默认可用性，需下一 FIT 修复后复验）；② 验收期间内核 slab（SUnreclaim）泄漏（P0，已按 S-6 以同 FIT 的 RAM-only **Boot #76** 清除，板卡终态 RUNNING Boot #76、MemAvailable ~219 MB，根因待复现）。IGMP B2–B5 因实验室接线前提不成立而阻塞，已给出可复跑的判据与所需接线。

---

## 1. 环境、基线与并发状态

### 1.1 身份与基线

| 项 | 值 | 证据 |
|---|---|---|
| RouterOS | 7.26beta7，build-time 2026-11-19 12:13:35，board-name xg-040g-md | `transcripts/00_baseline_resource.txt` |
| 内核 | `Linux version 6.18.60 ... #150 SMP Thu Dec 10 18:27:02 CST 2026` | `dbgsh/99_final_identity_health.txt` |
| 启动模块 | 64（Boot #75 基线） | `gates_boot75.txt`（board74 证据） |
| write-sect | 起始 0/0；结束 0/0 | `00_baseline_resource.txt`、`transcripts/cleanup_final_scan.txt` |
| 管理地址 | lan4 `192.168.50.136`（内核 compat 侧配置；RouterOS 侧不可见于 /ip address） | `00_baseline_detail.txt`、`/proc/cmdline` `ros.ip=192.168.50.136 ros.netif=eth4` |
| 接口 | ether2/ether3/lan2/lan3/lan4/pon1/lo；lan4 为管理口 | `00_baseline_interface.txt` |
| export 基线 | sha256 见 `exports/export_body_diff_proof.txt`；含 `/ip settings`、`/ip ssh`、`/ip route`、`/system identity` 等既有配置 | `exports/export_before.rsc` |
| 终态 | **RUNNING Boot #76**（同一 FIT，RAM-only；因 §4.6 slab 泄漏按 S-6 重启清除） | 板账 Boot #76；`transcripts/BOOT76_verify.txt` |

### 1.2 并发/环境状态（如实记录）

- `user active` 显示 5 个来自 `192.168.50.181` 的 WinBox 会话（用户验收连接，登录时刻 guest 13:04:08）和用户 SSH 会话；本波开始后用户无新的 WinBox 配置事件。
- 在 11:24 与 11:50 两次读取之间，PON provider 配置被**用户 WinBox Apply** 从 `disable_enhanced_security=0 / operator_id=""` 改为 `1 / "123"`（provider 日志 `set fields` 与 pon.conf mtime 13:03 对应，日志 13:03:58 用户 WinBox 登出/13:04:08 重新登录）。本波据此把 PON 基线定为该状态，并在 SET 回合结束时**逐字节还原**（§2.7）；未与用户写操作发生实质冲突。
- 网络拓扑（关键）：ax3lab `ens18` 仅与板卡 **lan4** 同一 L2。向 lan3 临时加地址的 ping 应答 MAC 为 lan4（`02:dd:57:d4:b6:a4`）；桥内 100 广播 + 100 组播突发对 eth3 的 RX 与 `br_multicast_rcv` 均为零（`transcripts/L2_broadcast_vs_multicast.txt`）；**全端口复核**：再次 100 广播后 eth0/eth1/eth2/eth3/eth5 的 RX 包计数全部 0 增长，仅 eth4（管理口）增长（管理流量），见 `misc/allport_bcast_summary.txt` + `allport_bcast_t0/t1.txt`。结论：全部空闲口（ether2/ether3/lan2/lan3/pon1）均不在 ax3lab 的 L2 段；管理口 lan4 按硬规则不得入桥。

---

## 2.0 关闭清单（results.jsonl PENDING 行 → 逐行判定）

> 来源：`work/cli_test_726/results.jsonl`（1513 行，15 行 note 含 PENDING-CREDENTIALS/PENDING-USER 标记）。逐行判定如下；本波新增行 `XG040G-FINALACC-*` 见 §5.3。

| 台账行 id | 缺口内容 | 本波判定 | 依据/说明 |
|---|---|---|---|
| XG040G-PON-PHASEB-001 | PON Phase A/B 数据路径；note 的 CLI/LED 两处环境限制 | **CLI 部分 PASS；LED 物理绑定仍 PENDING-USER** | §2.7 四层 CLI/status 已验；LED 无 CLI 替代证据，保持用户目视项 |
| XG040G-PON-MENU-001/002/003 | PON 菜单/provider/官方 CLI 路径 | **CLOSED（CLI PASS + 用户 WinBox）** | §2.7 四层菜单可读可写；§2.9 用户判定 |
| XG040G-PON-WINBOX-001 | WinBox PON tab | **CLOSED-BY-USER** | 用户“winbox验收Ok”（§2.9） |
| XG040G-PON-EXTRAS-001 | 9 config + 30 status 字段 | **CLOSED（CLI）** | 9 字段经 mode(1)+omci(3)+oam(5) print 全读；status 30 字段全读；4 字段 SET 经 pon.conf 验证并还原 |
| XG040G-PON-WINBOXEX-001 | WinBox 增补 tab | **CLOSED-BY-USER** | §2.9 |
| XG040G-PON-WINBOXAPPLY-001 | 固定值下拉 + Apply 真 SET（provider） | **CLOSED（用户 + CLI 复现）** | 用户 Apply 值经 CLI 读回；CLI SET 回合走同一 provider 写路径并逐字节还原（§2.7） |
| XG040G-PON-PAGEFIX-001 | 页条目类型 + provider fix11 | **CLOSED-BY-USER（视觉）；provider fix13 在线** | 用户判定；`provider hasHandler0=1`（Boot #75 健康门） |
| XG040G-PON-WINBOXCLI-001 | 四层 CLI + `pon config` 删除 + 官方页 parity | **CLOSED（CLI PASS + 用户）** | §2.7 四层/负例；§2.9 |
| XG040G-BR-IGMP-001 | IGMP 0x73 B2–B5 | **未关闭：BLOCKED-BY-ENVIRONMENT** | §2.8：B1 PASS、B5 负向 PASS；B2–B4 因空闲口不在 ax3lab L2 无法产生真实 IGMP（lan4 禁入桥） |
| XG040G-GAPFIX-QEMU74 | QEMU 实例官方 CLI 隧道门 | **仍 PENDING（仅 QEMU 实例）** | 需 `QEMU_ROS_PASSWORD`；板级等价门已由 G01 关闭 |
| XG040G-GAPFIX-BOOT74 | write-sect 业务门 | **CLOSED（campaign 级）** | Boot #75 同 FIT、RAM-only，实测 write-sect 0/0 传递证明 |
| XG040G-GAPFIX-BOOT75 | write-sect + 全部官方 CLI/WinBox 业务门 | **CLOSED** | 本波全部执行（§2、§3） |
| XG040G-GAPFIX-CAMPAIGN | G01–G20 业务级收尾 | **CLOSED（IGMP 例外另列）** | 本报告 §2；IGMP 单列 BR-IGMP-001 |

**仍未闭环（如实声明）**：① XG040G-BR-IGMP-001 的 B2–B4（接线前提）；② XG040G-GAPFIX-QEMU74 的 QEMU 实例 CLI 门（凭据/QEMU）；③ XG040G-PON-PHASEB-001 的 LED 物理绑定（用户目视）；④ Boot #76 的 conntrack 启动参数修复与数据面复验（§4.1/4.2）。

---

## 2. 验收矩阵（逐门）

### 2.1 G01 隧道管理器（官方 CLI）

命令与结果（`transcripts/G01_tunnels_final.txt`）：

- `/interface eoip add name=tst-eoip remote-address=192.0.2.1 tunnel-id=1` → 成功，`actual-mtu=1458`；
- `/interface gre add name=tst-gre remote-address=192.0.2.2` → 成功，`actual-mtu=1476`；
- `/interface ipip add name=tst-ipip remote-address=192.0.2.3` → 成功，`actual-mtu=1480`；
- `/interface gre set [find name=tst-gre] mtu=1400` → `:delay 3s` 后 `mtu=1400 actual-mtu=1400`，内核 `/sys/class/net/greip4-*/mtu=1400`（立即生效）；
- 三个 remove 后：`/interface print where name~"tst-"` 为空；dbgsh `/proc/net/dev` 无 eoip/greip4/ip4ip4 设备；dmesg 0 Oops/BUG/panic；write-sect 0。

备注（非缺陷）：`actual-mtu` 由官方 net 的接口事件异步刷新，**同一批命令内立即 print 会读到上一值**；`set` 后等待约 3 s 再读即正确（runhistory 记录首次立即读到的 1476，随后收敛 1400）。G01 实现波 QEMU 已证 modify 路径；板级行为与之一致。

### 2.2 G34 队列类型（官方 CLI）

`transcripts/G34_queues.txt`：

- `/queue type add name=tst-pcq kind=pcq pcq-rate=1M pcq-limit=50` → print detail：`kind=pcq pcq-rate=1M pcq-limit=50KiB` + 默认 classifier/total-limit/burst/mask 全回显；
- `/queue type add name=tst-sfq kind=sfq sfq-perturb=5` → `kind=sfq sfq-perturb=5 sfq-allot=1514`；
- `/queue type add name=tst-red kind=red red-avg-packet=1000 red-burst=20 red-limit=60 red-max-threshold=50 red-min-threshold=10` → 全字段回显；
- 三条 remove 后 print 为空；dbgsh `sch_pcq/sch_sfq/sch_red` Live；write-sect 0。

### 2.3 G15 conntrack helpers（service-port 表 + 真实 FTP 流）

**service-port 表**（`transcripts/G15_serviceports.txt`）：ftp ports=21、tftp 69、irc 6667（默认禁用）、h323、sip 5060,5061、pptp、**rtsp ports=554（默认禁用 X）**、udplite/dccp/sctp 均存在。门要求“条目存在、rtsp ports=554”满足；rtsp 默认禁用属官方默认表状态。

**真实 FTP 控制流**：

- 第一次（`transcripts/G15_ftp_flow.txt`）：ax3lab Python ftplib 连接板卡官方 FTP（`220 ax3-lab FTP server (MikroTik 7.26beta7) ready`，登录/`PWD`/`PASV 227` 全部成功），但 `/proc/net/nf_conntrack` 无该连接、`/proc/net/nf_conntrack_expect` 0 行、`/ip firewall connection` 空。根因见 §4.1：**本 boot 未启用 conntrack 挂钩**。
- 第二次（`transcripts/G15_ftp_flow2.txt`）：先用官方 CLI 加一条使用 conntrack 的临时规则 `/ip firewall filter add chain=forward action=accept connection-bytes=0-1000000`（xt_connbytes 的 checkentry 调用 `nf_ct_netns_get`，在 6.18 懒挂钩模型下启用 conntrack），`/ip firewall connection tracking print` 变为 `active-ipv4: yes`；随后 FTP 流建立：
  - `/proc/net/nf_conntrack`：`tcp ... src=192.168.50.112 dst=192.168.50.136 sport=36120 dport=21 ... [ASSURED]`；
  - `/proc/net/nf_conntrack_expect`：**1 行** `292 l3proto = 2 proto=6 src=192.168.50.112 dst=192.168.50.136 sport=0 dport=42765 ftp` —— **R-HLP 自动附着端到端成立**；
  - 关闭控制连接后 `EXPECT_LINES=0`、控制连接从 conntrack 消失；
  - 临时规则删除后 `active-ipv4` 回到 no，service-port 的 INVALID 标志回到初始状态。
- 结论：G15 机制 PASS；但需以 §4.1 的平台修复保证官方 RouterOS 在**开机默认**即具备 conntrack 数据面（与官方 5.6.3 行为一致）。

补充观察：在 conntrack 激活期间，`/ip firewall connection print detail` 曾一次挂起约 4 分钟（本地 ssh 被 kill 解除）；随后受控复测（`transcripts/G15_connection_print_probe.txt`）正常完成（连接表为空、`total-entries=7` 为残留计数），不可复现，记录为低优先级观察项（§4.5）。

### 2.4 G02/G10 layer7 + application-mark

`transcripts/G02_G10_l7_appmark.txt`：

- `/ip firewall layer7-protocol add name=tst-l7 regexp="abc"` → 成功；filter 规则 `layer7-protocol=tst-l7` **合法**（无 I 标志）且可打印；
- `/ip firewall filter add chain=forward action=accept application-mark=7` → 被接受并打印，但带 `I`（INVALID）；
- 值域探针（`transcripts/G02c_appmark_values.txt`）：`application-mark=0` **合法**；`7 / 32767 / 4294967295` 均 INVALID。官方 net 二进制含字符串 `bad application mark`，表明 mark 需在其应用表内；本环境应用表为空，故仅 0 合法。属**环境/数据语义**，非内核模块缺失（xt match `appmark` 已注册、`/dev/appmark` 在）。
- 所有对象/规则均已删除；write-sect 0。

### 2.5 G06–G14 targets/matches（官方 CLI 配置级）

`transcripts/G06_G14_targets_matches.txt`（另含首次语法纠正的历史记录 `GNF_cleanup_pre.txt`）：

- NAT：`action=redirect to-ports=80`、`action=netmap to-addresses=192.0.2.10`、`action=same to-addresses=192.0.2.11` 全部接受并打印；
- filter：`action=tarpit protocol=tcp`、`connection-bytes=0-1000000`、`random=50`、`content=abc`、`protocol=tcp tls-host=*.example.com` 全部接受并打印；
- 全部按 comment 删除，事后 print 为空；`/proc/net/ip_tables_targets` 含 TARPIT/SAME（REDIRECT/NETMAP 在规则存续期间已证，规则删除后由官方 net 动态卸载模块，见 §4.6）；matches 含 appmark/tls/connbytes/statistic/string/layer7（存续期间）。
- 官方参数约束：`random` 必须整数百分比（`50%` 报错 `invalid value 50% for percent`）；`tls-host` 必须 `protocol=tcp`（否则 `tls host matcher valid only for tcp`）。两条均为官方 net 的校验，按官方语法修正后通过。
- **判定边界**：本门为“规则可下发/可打印/可删除”的配置级验收，符合任务书口径；NAT/tarpit 的**数据面行为**未在本 boot 断言（QEMU 已在 conntrack 挂钩启用的等价运行态验证；板级数据面待 Boot #76 修复后复验，§4.2）。
- INVALID 标志观察（`transcripts/GNF_validity_probes.txt`、`GNF_validity_probe2.txt`）：同一规则在 conntrack 未激活/首次激活时有不同结果；`connection-bytes` 在 conntrack 已激活后插入会失败并使后续 filter 规则连带 I。该时序依赖与 §4.1 的启动参数缺口同源；Boot #76 复验后再定性（§4.2）。

### 2.6 G16 pptp-client

`transcripts/G16_pptp.txt`：`/interface pptp-client add name=tst-pptp user=tstuser password=tstpass connect-to=192.0.2.20 disabled=yes` 成功；print detail 显示 disabled/`connect-to=192.0.2.20`/user/profile 等；remove 后为空；`/dev/pptp`、`/dev/sstp` 存在，pptp/sstp/ppp_generic 模块 Live；write-sect 0。

### 2.7 PON 官方 CLI（四层 + SET/还原 + 负例）

**只读**（`transcripts/PON_cli_read.txt`）：

- 官方 `/interface ethernet pon print detail`：`name="pon1" loid="" vendor-id="QCOM" serial-number="57D4B6F7" ... omcc-version=v1.1-ext`；
- `pon mode print detail`：`mode="xgpon"`；`pon omci print detail`：`operator-id="123" disable-enhanced-security="1" alloc-id-timeout="30"`；`pon oam print detail`：`oam-operator="ctc" oam-model="" oam-firmware-version="" oam-chipset-id="" oam-ge-ports="1"`；
- `pon status print` / `print detail`：brief 6 列 + detail 全 30 个状态字段（line-state/optical-signal/rx-power/…/data-path-errors）；无 OLT，状态诚实（`wait-optical-signal`、`service-ready=no`）；
- `pon mode print value-list` 正常。

**SET/回读/还原**（`transcripts/PON_cli_set.txt`、`dbgsh`/`misc/pon_conf_*.txt`）：

| 步骤 | CLI | 回读 | `/ram/pon.conf` |
|---|---|---|---|
| mode | `pon mode set 0 mode=epon-1g` | `mode="epon-1g"` | `option mode "epon-1g"` |
| omci bool | `pon omci set 0 disable-enhanced-security=0` | `"0"` | `disable_enhanced_security "0"` |
| omci 字符串 | `pon omci set 0 operator-id=456` | `"456"` | `operator_id "456"` |
| oam 枚举 | `pon oam set 0 oam-operator=ieee` | `"ieee"` | `operator "ieee"` |
| 还原 ×4 | `mode=xgpon`、`des=1`、`operator-id=123`、`oam-operator=ctc` | 全部原值 | `cmp` 与 SET 前快照 **逐字节一致（DIFF_ZERO）** |

- 每次 Apply 触发 `pond stop/start`：provider 日志 `set fields` 计数 5→13、`pond start` 计数 5→13（本波 8 次：4 改 + 4 还原），与“Apply 重启 pond”官方语义一致（无 OLT，链路 blip 无害）。
- 还原后 `/ros/ram/pon.conf` sha256 `0083f4f2464ac392babcd5c1ae2118eddc353ff2cc78ad2cd2b0329575273d4a`；write-sect 0。

**负例**：`/interface ethernet pon config` → `bad command name config (line 1 column 85)`（rc=1）；`... config print` → `bad command name config (line 1 column 58)`；确认历史自有 `config` 命令已删除且无别名。

### 2.8 IGMP B2–B5（真实 IGMP 尝试）

前置：官方 CLI 建 `/interface bridge add name=br-igmp igmp-snooping=yes` + `bridge port add interface=lan3`（单端口，无环路；lan4 未入桥）；`protocol-mode=none` 使端口立即 forwarding；`igmp-version=3`、querier 开/关两种状态均试。官方 `/nova/bin/bridge2` 随桥启动（pid 2228）。kprobe 注册成功：`p:igmpn br_igmp_notify`、`p:igmpa br_igmp_add`、`r:igmpar br_igmp_add ret=$retval`（tracefs 瞬时挂载，未扩容缓冲）。

| 门 | 判定 | 证据/说明 |
|---|---|---|
| B1 加载/静态 | **PASS** | bridge2 Live（#150 构建）；`br_igmp_notify/br_igmp_rtnl_init/br_igmp_rtnl_uninit/br_igmp_add` 可 kprobe；dmesg 0 crash；官方 ELF/资产未改 |
| B2 发射 | **BLOCKED-BY-ENVIRONMENT** | ax3lab 侧真实 IGMPv3 join/leave（`misc/igmp_tool*.log`）发出，但桥口 eth3 RX 零增长、`br_multicast_rcv`/`br_igmp_notify` 0 命中；100 广播 + 100 组播对照同样 0 到达（`L2_broadcast_vs_multicast.txt`）；全端口 100 广播复核 eth0–eth3 均 0 增长（`misc/allport_bcast_summary.txt`）→ 全部空闲口不在 ax3lab L2 |
| B3 MDB/转发 | **BLOCKED-BY-ENVIRONMENT** | MDB 仅出现桥自身 IPv6 组（ff02::/ff05::）与 querier 临时项；无测试组 239.50.13.1 |
| B4 注入受理 / Q-USER-1 | **BLOCKED-BY-ENVIRONMENT（内核受理已被 QEMU 10/10 证明）** | 官方 bridge2 daemon 已运行；无真实报文可触发用户态 hop，`br_igmp_add` 0 命中 |
| B5 无回环/无风暴 | **PASS（负向）** | 桥存在且 ax3lab 广播/组播突发期间，`br_igmp_notify=0`、`br_igmp_add=0`（无虚假通知/注入）；CPU 空闲、无 crash；桥删除后 daemon 仍驻留但无异常 |
| B6 回归 | **PARTIAL** | 桥端口增删、协议模式切换、0 crash、write-sect 0 已证；VLAN filtering/DHCP snooping/fast-path 未在本波构造 |
| B7 回退 | **不适用/已证（历史）** | 本波未改 bridge2 源码/模块；源码级回退已在 board70 波证明 |

**阻塞结论**（B2–B5）：不是模块缺陷，也不是凭据问题，而是**实验室接线前提**：唯一与 ax3lab 同 L2 的口是管理口 lan4，按硬规则禁止入桥。B2–B5 的复跑判据已就绪（kprobe 三探针 + MDB + daemon 日志 + 期望计数），待空闲口接入真实 IGMP 源（或把测试仪/STB 接到 lan2/lan3/ether2/ether3）后即可执行。桥与端口已删除，无残留。

### 2.9 WinBox 可视行（PENDING-USER）

- 用户 2026-12-10 判定：**“winbox验收Ok”**（记录为用户验收结论）。
- 本波独立侧证：用户 WinBox Apply 写入的 PON 值（`disable_enhanced_security=1`、`operator_id="123"`）在官方 CLI 四层 print 中完整读出，且 CLI SET 回合可改写并逐字节还原——CLI↔provider↔WinBox 共用同一 `/ram/pon.conf` 对象路径，Read/Write 双向一致。
- 因此 PENDING-USER 的可视行按任务书标记 **closed-by-user-acceptance**；LED 物理绑定（PHASEB 行）仍属**用户目视项**，本波无能替代的 CLI 证据，保持 PENDING-USER。

---

## 3. 终态门（清理与可复现）

| 门 | 结果 | 证据 |
|---|---|---|
| 残留扫描 | 全部为空：接口/桥/桥端口/地址/过滤器/NAT/layer7/queue type/pptp-client/MDB 均无 `tst-` 或测试对象 | `transcripts/cleanup_final_scan.txt` |
| export 配置体 diff | **0**（`tail -n +2` 忽略 RouterOS 首行时间戳后 `cmp` 相同） | `exports/export_body_diff_proof.txt` |
| export 全字节 diff | 仅第 1 行 `# <时间戳> by RouterOS 7.26beta7` 不同（工具生成头，非配置残留） | 同上 |
| write-sect | 结束 `write-sect-since-reboot=0`、`write-sect-total=0` | `cleanup_final_scan.txt` |
| 管理面 | ax3lab→板卡 ping 3/3；SSH 全程可用；lan4 从未加入任何桥（全程无桥残留） | §1、`cleanup_final_scan.txt` |
| crash | 0 Oops/BUG/Kernel panic/Call trace（`grep -i "BUG:"` 的唯一命中是启动行 `printk: debug:` 假阳性） | `dbgsh/99_final_identity_health.txt` |
| PON 配置 | 与 SET 前快照逐字节一致，sha256 `0083f4f2…` | `misc/pon_conf_*` |
| 内存 | **发现内核 slab 泄漏（P0，§4.6）**：验收期间 `SUnreclaim` 增长至 ~248.9 MB、`MemAvailable` 降至 ~6.5 MB 且空闲仍以 ~10 KB/s 增长；已按 S-6 执行 RAM-only **Boot #76（同 FIT）** 清除，见 §5.6 | `misc/kernel_slab_leak_evidence.txt`、§4.6、§5.6 |
| 模块表 | 启动 64 → 结束 45：官方 net 动态装载/卸载（xt 扩展按规则生命周期、helper 按 conntrack 状态）。未加载 ≠ 缺陷；重启 boot insmod 表恢复 64 | `misc/module_delta_boot75_final.txt` |

> 说明：任务书“export diff = 0”按**配置体**判定为 0；RouterOS `/export` 首行时间戳必然随导出时刻变化，已在证据中显式注明，未做任何配置残留。

---

## 4. 平台发现与遗留（S-10 / REA-first）

### 4.1 【重要】板级启动参数缺 `nf_conntrack.enable_hooks=1`

- 事实：6.18 内核 `net/netfilter/nf_conntrack_standalone.c` 中 `enable_hooks` 为 module 参数、默认 false（`module_param(enable_hooks, bool, 0000)`，仅 pernet init 时按值注册 hooks，运行期不可写）。
- 板级 `/proc/cmdline` **无**该参数；QEMU #74 全回归的 cmdline **有** `nf_conntrack.enable_hooks=1`（`gapfix_integ_20261210_work/qemu/evidence/console-gapfix74-final.log` 第 28 行）。
- 后果（Boot #75 实测）：启动即 `nf_conntrack_count=0`、`/ip firewall connection tracking print` `active-ipv4: no`、service-port 全部 `I`（INVALID）；NAT/helper/appmark 数据面默认不可用。
- 反证：官方 CLI 加一条 `connection-bytes` 规则（xt_connbytes checkentry 调 `nf_ct_netns_get`）后 `active-ipv4: yes`、service-port I 标志全部消失、FTP helper 自动附着并产生期望——机制本身完好，缺的是**开机默认启用**。
- 裁决：官方 5.6.3 的 conntrack 恒开；按 R-01 对齐，下一个 FIT 必须把 `nf_conntrack.enable_hooks=1` 加入 bootargs（RAM-only bootargs 变更，不写 flash），作为 **Boot #76 的必带修复**；随后复验：`active-ipv4=yes`、service-port 无 I、NAT/helper 数据面默认可用、G06–G14 数据面与 appmark 统计。此为下一波 P0。
- 证据：`00_baseline_dbgsh.txt`、`G15_ftp_flow.txt`、`G15_ftp_flow2.txt`、`G02b_appmark_ctactive.txt`、`GNF_validity_probe2.txt`、内核源码 `nf_conntrack_standalone.c:29-31,1152,1178`、QEMU cmdline。

### 4.2 INVALID 标志的时序依赖（待 Boot #76 复验；必要时 REA）

- NAT `netmap/same`、filter `tarpit/connbytes/statistic/string/tls` 在本 boot 的批处理中显示 `I`；但单条隔离插入时 `redirect`、`tarpit`、`layer7` 可合法；`connection-bytes` 在 conntrack 已激活后插入失败并连带后续规则 I。
- 控制实验（`GNF_validity_probes.txt`、`GNF_validity_probe2.txt`）证明与 conntrack 激活时序强相关，而非静态模块缺失（模块均在 `ip_tables_targets/matches` 注册）。
- 处置：Boot #76（带 §4.1 修复）后按同一矩阵重跑；若 I 标志仍存在，按 S-10 用 REA 分析 net 的规则有效位判定逻辑后再定性。**在此之前不宣称数据面 parity，也不把 I 标志当作内核缺陷。**

### 4.3 application-mark 非零值 INVALID（环境语义）

- 官方 net 含 `bad application mark` 校验字符串；本环境应用表为空，仅 `application-mark=0` 合法，非零 mark（7/32767/4294967295）一律 INVALID。
- 与内核无关（xt match `appmark` 已注册、checkentry 恒 0、`/dev/appmark` 在）。若后续需要非零应用规则，需确认官方 apptraffic 应用库/数据源；本波不改。

### 4.4 IGMP B2–B5 接线阻塞（复跑就绪）

- 需要：把 IGMP 源（ax3lab 另一网口、测试仪或 STB）接到 **lan2/lan3/ether2/ether3** 之一，且该口与源同 L2；不得使用 lan4。
- 复跑步骤/判据已固化在本报告 §2.8 与 `igmp_impl_20261210.md` §4：建桥（单端口、protocol-mode=none）→ kprobe `br_igmp_notify/br_igmp_add(+retval)/br_multicast_rcv` → 真实 IGMPv2/v3 join/leave → MDB 出现/老化 → `br_igmp_notify` 与报文 1:1 → `br_igmp_add` 返回 0 且注入不再次触发通知 → 官方 bridge2 日志无 `[ERR] inject igmp`/`tx nl:`。
- 判定：**BLOCKED-BY-ENVIRONMENT**，不判 FAIL；不伪造 PASS。

### 4.5 其他观察

- `connection print detail` 挂起一次（conntrack 激活期间），受控复测正常，不可复现；记录待观察。
- 模块表 64→45：官方 net 动态生命周期；`traffic_gen` 因隧道测试加载；重启恢复。
- 用户 WinBox 会话（5 个，.181）为验收连接，非本波残留；本波未干扰其会话。

### 4.6 【P0 发现】内核 slab（SUnreclaim）泄漏与 Boot #76 清除

- **现象**：Boot #75 验收期间内核不可回收 slab 持续增长，`MemAvailable` 从 11:31Z 的 ~43 MB 降至 12:24Z 的 6.5 MB；**空闲 60 s（无任何板卡交互）仍增长 628 KB（~10.5 KB/s）**。12:24Z `Slab=250,708 kB`、`SUnreclaim=248,944 kB`。
- **归因限制**：本内核未提供 `/proc/slabinfo`，`/sys/kernel/slab/*/objects` 也不存在（无 SLUB sysfs 统计），无法按 cache 定量归因；dmesg 无 OOM/分配失败、无 crash。
- **时间线**（`misc/kernel_slab_leak_evidence.txt`）：11:24 195.6 MiB free → 11:31 44 MB → 11:53 32 MB → 12:04 23.9 MB → 12:16 MemAvailable 10.0 MB / SUnreclaim 244.2 MB → 12:24 6.5 MB / 248.9 MB。
- **相关性**：`traffic_gen` 在 uptime 2576 s（约 11:25Z，首次 `/export`/隧道活动）动态加载（dmesg `skb_bin: max frame length 65920`、`traffic_gen: loaded (4 CPUs)`）；本波创建/销毁约 10–12 个临时隧道设备，dmesg 有逐设备 register/unregister；IGMP 桥创建/删除亦触发 `traffic_gen: unregister device: br0`。**最强假设**为 vendor `traffic_gen` 的 per-netdev/per-CPU 分配在 unregister 后未释放；pond 13 次重启为次因候选。**未确认**，需下一波 REA + 新 boot 下单设备差分复现（S-10）。
- **处置**：验收完成后按 S-6 执行 **RAM-only Boot #76（同一 FIT `0d564a52…`）** 清除泄漏、恢复管理面与内存基线；不写 flash。结果见 §5.6。
- **建议**：① 下一波在修复 conntrack 启动参数的新 FIT 启动后，先做单隧道 create/destroy 差分（MemAvailable/SUnreclaim 采样），确认 `traffic_gen` 泄漏路径；② 板级重复隧道/桥测试前设内存门（SUnreclaim 超阈值即停并留证）；③ 同类多设备循环优先 QEMU（S-5）。

---

## 5. 证据、哈希与提交

### 5.1 证据目录

`work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/`

- `transcripts/`：逐用例 CLI transcript（含命令与 rc；批处理以 `:put` 标记分步）
- `exports/`：`export_before.rsc`、`export_after.rsc`、`export_body_diff_proof.txt`
- `dbgsh/`：只读基线、内存、最终身份/健康、模块表、凭据扫描
- `misc/`：PON 配置快照/还原、FTP/IGMP 工具日志、L2 对照、模块差、凭据结构扫描
- 脚本：`roscli.sh`（凭据仅进程内派生）、`lib.sh`、`case_*.sh`、`ftp_client_probe.py`、`mcast_join.c`、`cred_scan.py`
- `SHA256SUMS`：对上述全部文件与本报告生成

### 5.2 关键哈希（详见 SHA256SUMS）

| 对象 | sha256 |
|---|---|
| FIT #75 | `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` |
| kernel #150 | `d1c0de6a76169e263e39bed5274f6f51be3a19871992af4b5c14b2c79d61e8cf`（Image.gz） |
| export_before.rsc | 见 `exports/export_body_diff_proof.txt` |
| export_after.rsc | 同上 |
| /ros/ram/pon.conf（还原后） | `0083f4f2464ac392babcd5c1ae2118eddc353ff2cc78ad2cd2b0329575273d4a` |
| bridge2.ko（板上） | `eeddd25c…`（#150 构建，64 模块启动时加载） |
| 官方 /nova/bin/bridge2 | `38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0`（未改） |

### 5.3 台账

`results.jsonl` 追加本波行（工作副本 `work/cli_test_726/results.jsonl` 与 `git/opros_build/docs/campaign/ledger/results.jsonl` 同步）：`XG040G-FINALACC-G01/G34/G15/G02G10/G06G14/G16/PONCLI/WINBOX/IGMP/GATES`。

### 5.4 提交

- `opros_build` 主提交 `a49d778`：报告 + 全量证据 + 10 条台账行（81 files, +4272）；
- `opros_build` 终检追加 `90b68df`：最终板卡检查 transcript + SHA256SUMS 刷新；
- `opros_build` 报告修订 `445aad2`：§2.0 关闭清单 + 提交哈希；
- `opros_build` 报告修订 `e9b1e42`：全端口 L2 复核证据 + §1.2/§2.8 更新；
- 本版报告（§4.6 slab 泄漏 + §5.6 Boot #76 证据）为终态独立追加提交。
- 全部**未 push**（R-09）；分支 `main` 领先 `github/main`，工作树干净。

### 5.5 凭据纪律证明

- 凭据仅从 `~/.ros_env`（600）在同一进程内 `source` 并派生 `SSHPASS`；未执行 `set -x`。
- 证据目录结构扫描：`env_file_copies=0`、`full_env_content_hits=0`、`files_referencing_ROS_PASSWORD` 仅 5 个脚本且均为变量引用（`SSHPASS="$ROS_PASSWORD"`、`os.environ['ROS_PASSWORD']`）；无值回显。
- 值扫描在进程内执行；因实验室口令为低熵单字节值，字节级扫描结果不具判别力（几乎所有文件都会命中），故以结构扫描为准；详见 `misc/credential_scan_result.txt`（不含任何口令值）。
- 提交前将对 opros_build 新增文件重做同一结构扫描。

### 5.6 内存泄漏处置：Boot #76（同一 FIT，RAM-only）

- **触发**：Boot #75 验收结束后 `SUnreclaim=248,944 kB`、`MemAvailable=6,512 kB`，且无交互空闲 60 s 仍 +628 kB（~10.5 KB/s），OOM 风险迫近（§4.6）。
- **执行**：`xg_boot.sh boot --fit xg-md-boot74-gapfix.itb --purpose "emergency RAM-only reboot: clear kernel SUnreclaim slab leak (~249MB, MemAvailable ~6.5MB, active ~10KB/s) after FINAL-ACC wave; same FIT; conntrack enable_hooks fix deferred to next FIT" --expect-modules 64`（S-6 授权；单飞锁；relay C0 01 行为级身份验证；断电 32 s；瞬态 setenv，未 saveenv；未写 flash）。
- **结果**：**Boot #76 PASS**（脚本判定）：串口 78,734 B sha256 `06bf1325abf92247b1b5b1b763194178cc1071537f7b6d6a974821a1f35a7661`；banner `#150`；guest **64 模块**；串口/dmesg 0 crash；PON provider/bound/pond/OMCI 标记全 1；ping 3/3、TCP 8291 OPEN；板账 after sha256 `5583cf781bebc5ef5c427da3f28e3f2eb8017011751cce645ddb54e805880162`。
- **启动后复验**（`transcripts/BOOT76_verify.txt`）：`free-memory 219.5 MiB`、`MemAvailable=219,524 kB`、`Slab=45,356 kB`、`SUnreclaim=41,552 kB`（**泄漏已清除**）；`write-sect 0/0`；模块 64；无桥/无 `tst-` 残留；管理 ping 3/3；`/proc/cmdline` 仍缺 `nf_conntrack.enable_hooks=1`（§4.1 修复留给下一 FIT）；`/ros/ram/pon.conf` 为新 boot 的 initrd 种子（sha256 `a91755bb…`；Boot #75 运行期用户 WinBox 值已被重启按设计丢弃）。
- **结论**：板卡恢复健康基线，**RUNNING Boot #76**；泄漏根因（traffic_gen 假设）待下一波按 §4.6 建议复现与定性。

---

## 6. 规则符合性

- R-01/S-10：conntrack 挂钩缺口、INVALID 时序、appmark 值域均由内核源码/官方二进制证据/受控实验定性；未知项明确列为待 Boot #76/REA，未猜测实现。
- R-05：全程官方 CLI（SSH）+ dbgsh 只读观测；REST/API 未用作验收；未用 `ip/bridge/tc/ethtool -s` 配置；每次用例清理并留 transcript；write-sect=0；官方资产零改动；管理口 lan4 未入桥。
- R-06：验收期间板卡单飞（用户 WinBox 会话为环境观察，未并发写配置）；验收后因 §4.6 内存泄漏按 S-6 执行 **一次 RAM-only Boot #76**（relay 身份验证、断电 32 s、瞬态 setenv、未 saveenv、无 flash 写），已入板账并复验。
- R-09：仅 commit 不 push。
- R-10：失败/负结果全部保留（G15 首次无 conntrack、IGMP 0 命中、INVALID 探针、语法错误历史、connection print 挂起）。
- S-2：本报告中文；Agent 简报英文。

---

（完）
