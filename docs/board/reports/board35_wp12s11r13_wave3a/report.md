# Wave 3A 板级会话报告 — Boot #53/#54（XG-040G-MD，RAM-only）

- 会话：2026-12-07 10:28–11:30 UTC（服务器 ax3lab）；单飞 flock 全程持有，终态释放。
- 镜像：`xg-md-fwdfast-p0-wp12s11r13-boot53.itb` sha256 **`7dad4eddf3b7950182e02d1c888a0afc26cc518b8cd819c163b65a5c7b0fac48`** / 131,488,271 B。
  - kernel `Image.gz` `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` / 17,089,243 B
  - fdt `83ba0217c931c0115f9da549663cd678ee8fff9b0731c7c9ff303ab7d76f7d08` / 24,293 B
  - ramdisk `4ac4d9c9886ebfeb9591b2a8d7116ed1e4dff00bd493a837959c15124bde7700` / 114,372,920 B
    （基座 mesh kit `9d0f3dce…`：SW-13 `.mem` `77810ccc…` + m89f1 套件；双路径 `ovpn.ko` 换为 `c7f06dab…`/511,544 B；`/init` `a61e2478…`；成员证明 `build/initrd_boot53_proof.json` `94bb438b…`）
  - ITS `2afed1a4…`；装载 **0x87000000**（`tftp_bytes=131488271`）；FIT 源区结束 `0x8ED65A0F` < fdt `0x8FC00000`，且在 Boot #50 已证区间内（`build/fit_layout_check_boot53.json` `12204ea1…`）。
- 台账：staging 副本止于 Boot #43；**权威账本为 `opros_build/docs/board/BOARD_BOOT_LEDGER.md`**（Boot #1–#52 原已在该文件）。本次已在该文件追加 Boot #53/#54（1256→1276 行，sha `4cbf00b8…`→`2a273d71…`，仅工作树、无 git 操作）；staging 账本追加续账指针（`74eecc45…`→`8e56e4de…`）。

## 0. 逐项判定

| 项 | 判定 | 关键证据 |
|---|---|---|
| a 启动健康（Boot #53/#54） | **PASS（30/30 各一次）** | 两次 `10_g1*/g1_result.json`；#147、19 模块按序、双路径模块哈希、`.mem 77810ccc`、`/init a61e2478`、5.6.3 树缺席、write-sect **0/0**、dmesg/串口 0 Oops/BUG/panic |
| b SW-13 `.mem` 回退板级确认 | **PASS** | TAB 恰 13 官方项/0 Music；40 探针 absent=40（23 bad command name + 17 syntax error）、empty=0/table=0；S1 官方菜单与 Boot #52 基线一致（六 print 为真实 switch1/lan2/lan3/lan4 官方数据，port 仅 lan3 的 R 标志随链路缺失；reset-counters numbers=0 板级空输出=成功，与 Boot #44 基线一致）；C5 ATU 3 次 `table=2048/truncated=0/seq` 递增；C6 lan2 静态 FDB 加/删 ATU 命中/消失；0 crash。`20_sw13/` |
| c mesh 0x89f1 复验 | **PASS（19/19）** | `30_mesh/result.json`；inline `eth2(=lan2)` 0/1 → rc=-1 errno=22；`ptr eth2`/`ptr switch0` → rc=0 out={0,0}；负控 `eth1(=ether3)` → errno=95；aarch64 同；kprobe `cmd=0x89f1` ret -22/0；daemon 调用未观测（runbook 允许）。台账 `WP12S11R10-MESH-SEQNUM` **PASS** |
| d ovpn V1/TCP + UDP 锚点 | **PASS（5/5 行）** | `40_ovpn/ovpn_result_final.json`；c V2/CBC/TCP、d V2/GCM/TCP、e V1/CBC/TCP、uc V2/CBC/UDP、ug V2/GCM/UDP：add 亚秒、monitor connected、双向 5/5、fetch 200+29 B marker、板 0 EBADMSG、peer 0 AEAD/bad-ID/unknown-IP；pcap c/d opcode9 43 帧、e opcode6 43 帧、uc/ug opcode9 47/48，密文无 marker；PUSH_REPLY c/d 含 `peer-id 0`、e 不含。**peer 替换见 §3**。台账 `WP12S11R13-OVPN-V1TCP` **PASS** |
| e RA-renew 重跑 | **PARTIAL** | `50_ra/`；RA `c53ra` 已建（status=requesting-ca-capabilities-failed，本波 HTTP 端非 SCEP CA），`renew numbers=0` 仍 **`no such item (4)`**，post RA 不变、requests 空；`numbers=99` → `no such item`；日志 `certificate,error ... requesting-ca-capabilities-failed`。官方同状态 parity 未建立，按处置文档转后备 REA。台账 `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` **PARTIAL** |
| f IT-BR-01 竞态夹具 | **NOT-CLOSED（本 boot 未复现/不可运行）** | `60_itbr01/`；预检 `lan3=no-link` 失败；时间盒 3 迭代 steady 臂全部仅 `inject_tx`、无 wire/punt 跳，无 hop trace。按用户令 lan3 排除，不判死、不强行关闭 |
| g 回归 spot（lan3 排除） | **PARTIAL（bridge PASS；mesh 数据面 E）** | `70_regress/`；内核无 veth（`RTNETLINK Not supported`）；代之以 lan2 单口硬件 FDB spot：bridge/port/host 加→ATU 静态命中→删→ATU 消失 **PASS**；mesh lan2 控制面 `active-port-type=ethernet-bridge` **PASS**；mesh 数据面 **E**（无 lan2↔lan3 短接可用）。Boot #51 仍为硬件数据面权威 |

**总判**：a/b/c/d 板级 PASS；e PARTIAL；f NOT-CLOSED；g PARTIAL（bridge PASS，mesh 数据面 E）。无内核 Oops/BUG/panic；全程 write-sect **0/0**；板卡终态 **OFF**、锁 FREE。

## 1. 启动与串口

| Boot | 目的 | 结果 | 串口日志（$B/logs/） | 大小 / sha256 | 内核崩溃 |
|---|---|---|---|---|---|
| #53 | SW-13 + mesh + ovpn 起步 | G1 30/30；SW-13 PASS；mesh PASS；ovpn PKI 阶段发生官方用户态路由事故（§4）后断电 | `serial_boot53.log` | 183,837 B / `8a018ae0136e8709ea7fc6290126027dc8d98ee98c073642c1469dae5497bd01` | 0 |
| #54 | ovpn 矩阵 + RA + IT-BR-01 + 回归 | G1 30/30；ovpn 5/5 PASS；RA PARTIAL；IT-BR-01 NOT-CLOSED；回归 PARTIAL | `serial_boot54.log` | 242,102 B / `4387019e7b5cc915eecfc5aaf79d43100ebedac921817761b8b800963cb2e9b5` | 0 |

两次均为同一 FIT、`0x87000000`、U-Boot `tftp_bytes=131488271`、banner #147；断电 hold ≥32 s；relay 身份 `c0 01`→`c110…`（断电态）、上电后 `c1 00…`。Boot #53 事故后按 R-06 断电 ≥32 s 再启。

## 2. 关键板级证据

- **SW-13**：`tab2_raw.txt`/`tab_final_completion.txt`（13 项精确匹配）；`probe_classified.json`（absent=40，23/17）；`s1_menus_final.json`；`c5_atu_dump_followup.json`（3× count/table=2048/truncated=0/seq 递增）；`c6_fdb_followup.json`（静态项加→ATU `0x04 ... 1`，删→消失）。
  - `result_final.json` 19/21：两条 FAIL 仅为 **测试残留的动态 switch host 软缓存项** `02:DD:57:38:C6:01` 造成的 S1 host 基线比对与 C6 残留检查；该 MAC 在 ATU 中不存在，`switch host remove` 为只读软缓存（不是 SW-13 `.mem` 菜单回归）。C6 的加/删/ATU 三判据均 PASS。残留项在断电后消失。
- **mesh**：Linux↔CLI 映射逐项核对：`eth2=lan2(A2)`、`eth3=lan3(A3)`、`eth4=lan4(A4)`、`eth1=ether3(F8)`、`switch0` master；工具 `out0=0`（kernel `switch_index=0`），CLI 1 基显示 `switch1`，端口/主设备一致；`tool_matrix_ptr.json`（含 `ptr switch1` 的 errno=19 名称不存在记录）；`kprobe_after_tools.txt` 同时含 `rc=0` 与 `rc=-22`。
- **ovpn**：每行 `cli_<tag>.log`、`sniff-<tag>.pcap`、`tun0-<tag>.pcap`、`server-<tag>.log`、`status-<tag>.log`；`server-c53c/d.log` PUSH_REPLY 含 `peer-id 0`，`server-c53e.log` 不含；板 dmesg `DRX_END` 前无 decrypt error；peer 日志四项计数均为 0。TCP 半包头/短读残风险未出现。
- **RA**：`cli_transcript_ra_full.log`、`ra_full_run.json`；`renew numbers=0`=`no such item (4)`，`numbers=99`=`no such item`；测试 RA/SCEP/证书对象已清理。
- **IT-BR-01**：`preflight.log`（`lan3=no-link`、`PREFLIGHT_FAIL`）；`harness_steady_n3.log`（3/3 仅 `inject_tx`）；`summary.md`。
- **回归**：`veth_create.txt`（`Not supported`）；`bridge_mesh_spot.json`（bridge/port/host/ATU）；`mesh_control_plane_retry.json`（lan2 `active-port-type=ethernet-bridge`）。

## 3. 替换与偏差（全部按用户令记录）

1. **lan3 完全排除**（物理 NO-CARRIER，用户令不测试/不调试）：mesh 0x89f1 核心判据不依赖链路；IT-BR-01 夹具与 Boot #51 的 lan2↔lan3 数据面无法运行；mesh 数据面记 E。
2. **ovpn peer 替换**：OpenWrt peer 控制通道不可用——CH341 串口缺失；板→peer `192.168.70.2` 的 TCP 22/23/80/443/2222/8080 全部被过滤/拒绝（`40_ovpn/peer_ports.txt`），无法在 peer 上启动 OpenVPN。改用**同一 OpenVPN 2.4.7 静态二进制 `9fd9353f…`、同一 PKI 与配置**的特权 LXC `xgser`（lab LAN `192.168.50.114`，macvlan），板经 lan4 管理网连接；真实密文仍经板 lan4 硬件路径。容器设备与进程已在收尾移除。
3. **回归替代**：内核未编 veth（`RTNETLINK Not supported`），无法用内部 veth 对替代短接；改用 lan2 单口硬件 FDB spot（bridge2 软件路径 + 交换机 ATU）。
4. **export 复核限制**：终态 `/export terse` 长度 791 B（与 Boot #52 基线同长），但完整字节 diff 未在断电前二次采集；已保存终态资源/空菜单/文件/证书证据（`90_cleanup/final_state_capture.json`，注明采集来源与限制）。终态 `/file`、`/certificate`、bridge/mesh/ovpn 菜单均空。
5. **switch host 软缓存残留**：`02:DD:57:38:C6:02`（lan2，timeout=4m15s，ATU 无该 MAC）；C6 硬证成立，残留随断电清除。

## 4. Boot #53 事故（官方用户态，非内核/模块）

- 操作：为 ovpn PKI 交付尝试 `/tool fetch`，先 `/ip address add 192.168.50.136/24 interface=lan4`，随后 `/ip route add dst-address=192.168.50.112/32 gateway=192.168.50.1`。
- 现象：route 写入后串口出现 `r5/routing/route:-2147483646 wr 64`，随后 user/sshd/parser/bridge2/led/mtget/fileman 级联 TRYTERM→DEAD，管理面失联；**内核 0 Oops/BUG/panic**。
- 处置：保留串口与证据，停止驱动、`D0 01` 断电 ≥32 s，Boot #54 以同一 FIT 继续；此后证书改用 dbgsh 文件命名空间推送，**不再修改 RouterOS 路由**，Boot #54 未复现。
- 结论：属官方 RouterOS 用户态在 compat 环境下对特定 route 写入的崩溃（配置诱发），不是内核模块/验收项缺陷；列为后续 REA/平台语义待证项。

## 5. 台账

- `results.jsonl`：1489 行 sha `91044c81…` → **1492 行 sha `912f26fc…`**；追加：
  - `WP12S11R10-MESH-SEQNUM` **PASS**（Boot #53；中间态 1490 行 `ed329424…`）
  - `WP12S11R13-OVPN-V1TCP` **PASS**（Boot #54）
  - `TC-CERTIFICATE-SCEP-SERVER-RA-RENEW` **PARTIAL**（Boot #54）
- 权威板级账本：`opros_build/docs/board/BOARD_BOOT_LEDGER.md` 追加 Boot #53/#54（1256→1276 行，`4cbf00b8…`→`2a273d71…`）；staging 账本仅加续账指针。
- 汇总：`90_cleanup/ledger_rows_appended.json`。

## 6. 终态与交付

- 板卡：**OFF**（`D0 01`，hold 33 s；`C0 01`→`c1100000000100000000000000`；ping 100% loss）；write-sect **0/0**（两次 boot 全程）；`/file`/`/certificate`/bridge/mesh/ovpn 空；debugfs 已卸载；0 kernel crash。
- 单飞锁：内容 `boot54`，**FREE**（holder 及其继承 fd 的 sleep 已清理）。
- TFTP：`/srv/tftp/xg-md/xg-md-fwdfast-p0-wp12s11r13-boot53.itb` 仍保留（sha `7dad4edd…`）。
- 容器：`sniff` 设备已移除（恢复原 device 集合），OpenVPN/pcap/httprec 已停止；宿主 PKI HTTP（:18085）已停止。
- 证据树：`$B/{build,tools,logs,10_g1,10_g1_boot53,20_sw13,30_mesh,40_ovpn,50_ra,60_itbr01,70_regress,90_cleanup}`；`SHA256SUMS` 覆盖本树全部产物。
- 未做：git 操作、官方文件修改、flash/NAND/U-Boot env 写入、handoff 文档。

（完）
