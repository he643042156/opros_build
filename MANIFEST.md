# MANIFEST — opros_build

- 仓库角色：XG-040G-MD（Airoha EN7581）RouterOS 镜像构建环境（不含受维护源码）。
- Provenance：从 `opros_fwdfast` @ `f4effb48cfad41d19df95ddbe3e22346037aa5bc`
  拆分（2026-12-06）；完整历史保留在 `opros_fwdfast`。
- 设计：`wp12s11r6_split_design.md`（sha `cafb2db4…`）；重算见 `SPLIT.md`。

## 子模块 pin（opros_build 树中的 gitlink）

| 子模块 | URL | 固定提交 |
|---|---|---|
| `opros_dev` | `git@192.168.50.112:free/opros_dev.git` | `ab24ed6e61825ea4900b17fd157d9a813ae51d28` |
| `opros_dev/ponwrt` | `https://github.com/pbs05/ponwrt.git` | `f6977f2947eb355b106470354feae3d14868fbdd` |
| `opros_fwdfast` | `git@192.168.50.112:free/opros_fwdfast.git` | `f1cda932df07e69e41e3604a13c61bc725506947` |

镜像：`github.com:he643042156/opros_dev.git`、`github.com:he643042156/opros_fwdfast.git`
（同 SHA，已在拆分波推送）。

### 1.0 本次追加快照（Boot #52 ovpn 真实密文板级闭环，2026-12-06）

| 文件 | 变更 | sha256 |
|---|---|---|
| `docs/board/reports/board34_wp12c52/wp12c52_board52_report.md` | **新增** Boot #52 板级验收报告（ovpn 真实密文闭环） | `6f70a7144dc355af4e34738c5041aaa0b9caf568dbeb76ff62bde42664af4c23` |
| 同目录 `SHA256SUMS.board52` / 证据树 | **新增** G0/G1/G2/ovpn/macsec/mesh/regress/G6 文本证据（排除 tools 二进制） | `44765b55009125800c3fb24fe0fe0f454bf5c85181cba0d8bacaa0e87a9c0591` |
| `docs/RESEARCH-STATE.md` | Boot #52 快照点 + §5.4 + §6 模块缺口闭环 | 见 `SHA256SUMS` |
| `docs/board/BOARD_BOOT_LEDGER.md` | 追加 Boot #52 条目 | 见 `SHA256SUMS` |
| `docs/campaign/ledger/results.jsonl` | 台账副本（1489 行，batch `WP12S11R13`） | `91044c815cd237feffa24babf591b29298bd33a572078f0842d901e0589635cc` |
| 子模块 pin `opros_fwdfast` | f1cda932df07e69e41e3604a13c61bc725506947（ovpn 修复波次） | — |

### 1.1 本次追加快照（Boot #53–#55 / wp12s11r14，2026-12-07）

| 文件 | 变更 | sha256 / 说明 |
|---|---|---|
| `docs/board/reports/board35_wp12s11r13_wave3a/` | **新增** Boot #53/#54 Wave 3A 证据（SW-13 `.mem` 回退、mesh 0x89f1、ovpn V1/TCP、RA/IT-BR-01/回归） | report `02dcc55f…`、SHA256SUMS `54450eee…` |
| `docs/board/reports/board36_wp12s11r14_wave5b/` | **新增** Boot #55 内核 #149 晋级真机回归证据（G1/sysctl/数据面 56/56/spot/ovpn/清理） | report `d3c4b6ff…`、SHA256SUMS `28a12c4e…` |
| `docs/board/BOARD_BOOT_LEDGER.md` | 追加 Boot #53/#54/#55 条目（至 Boot #55） | 见 `SHA256SUMS` |
| `docs/campaign/ledger/results.jsonl` | 台账副本刷新（1494 行，batch `WP12S11R14`） | `02b0e41021af9012338ffcce36ed287ed4c20bb7db92c80c54ee8fab75549c69` |
| `docs/recovery/wp12s11r14_promotion/` | **新增** W4-B2/W5-A 晋级准备、封装、bootargs、模块清单、内核清单（6 文件） | 见 `SHA256SUMS` |
| `docs/campaign/campaign/wp12s11r14_closures_20261207/` | **新增** RA-renew REA、三小项处置、SW-13 `.mem` 回退、R-08 镜像闭合（6 文件） | 见 `SHA256SUMS` |
| `docs/exemptions/wp12s11r14_ovpn_v1tcp_exemptions.md` | **新增** ovpn V1/TCP 两条 S-1 豁免 APPLIED 记录 | `5857afd4…` |
| `harness/sw13_20261207/`、`harness/mesh_89f1/` | **新增** SW-13 `.mem` 回退工具链与 mesh 0x89f1 套件（源文件/脚本/结果；二进制/cpio/`.mem` 不入库） | 见 `SHA256SUMS` |
| 子模块 pin `opros_dev` / `opros_fwdfast` | 维持 `ab24ed6…` / `f1cda93…`；本波新提交待用户推送后再 re-pin（R-09） | — |

- **凭据纪律**：Boot #53/#55 的两份 ovpn PKI 导入 JSON 含实验用 RSA 私钥
  （`pki_import_boot54.json` `6ce48eb0…`、`pki_import.json` `09b84364…`），按凭据纪律
  **不入库**；对应证据包 `SHA256SUMS` 保留哈希（hash-only provenance）。

## 内容统计

| 目录 | 文件数 |
|---|---:|
| `base/` | 2 |
| `build/`（含 `build_modules.sh`、`fit/gen_its.py`） | 41 |
| `docs/` | 2532 |
| `harness/`（含 `gate/run_gate.sh`） | 120 |
| 顶层（README/MANIFEST/SPLIT/.gitignore/SHA256SUMS） | 5 |
| **合计（tracked 内容 + SHA256SUMS，不含子模块工作树）** | **2701** |

- 从单仓迁入的 tracked 内容：**1828** 文件。
- 拆分支持新增：**3**（`SPLIT.md`、`build/fit/gen_its.py`、`harness/gate/run_gate.sh`）；
  `build/build_modules.sh` 由单仓 `modules/build_final.sh` 改造（同路径计数）。
- wp12s11r14 新增 tracked 内容：**489** 文件（Boot #53/#54 证据 173 + Boot #55 证据 216 +
  harness kit 87 + 晋级/闭合/豁免文档 13；另有两份含实验私钥的 PKI JSON 按凭据纪律排除）。
- 内容字节数（2700 个内容文件，不含 `.git` 与子模块工作树）：**35,480,434 B**。

## 校验

- `SHA256SUMS`：本仓 tracked 内容（子模块 gitlink 与自身除外）。
- 补丁 dry-run（多仓 clone 冒烟）：
  - PONWRT `git apply --check` 14/14；
  - reduced 0001 `98/98 rc=0`；在 0001 之后的临时树上 compact/K1/规范化 0004 均
    rc=0，bonding C19R/C19T dry-run rc=0；defconfig 逐字节 `3751ad06…`；
  - `build_modules.sh CHECK_ONLY=1` 路径解析 PASS；`run_gate.sh CHECK_ONLY=1` PASS。
- credscan（2026-12-06）：**PASS** —— 高信号/赋值型凭据模式无硬编码凭据。
  `build/fit/k1_merge_gate_boot50.py` 仅在进程内设置 `SSHPASS`，值来自被排除的
  `m2lib.derive_ros_password()`（派生库不随仓库提供）；`docs/NOTES_WP7_REALDEV.md`
  仅引用 `$ROS_USER`/`$ROS_PASSWORD` 环境变量。PONWRT 子模块内的 `chap-secrets`
  等为上游内容，不在本仓 tracked 集。

## 最近变更（2026-12-07 wp12s11r14 / 内核 #149 晋级）

- **Boot #53/#54（Wave 3A）**：SW-13 `.mem` 回退板级 PASS（13 官方项/0 Music）、mesh 0x89f1
  19/19 PASS、ovpn V1/TCP 5 行矩阵 PASS；RA-renew PARTIAL（转 REA 闭环）、IT-BR-01
  NOT-CLOSED（lan3 排除）；事故与替换如实记录在 board35 报告。
- **Boot #55（Wave 5-B）**：内核 **#149**（`Image.gz 5402b2ba…`、config `0e24335f…`）
  晋级真机回归 **PASS**：G1 28/28、sysctl/D-B PASS、硬件数据面 **56/56**、spot 13/13、
  ovpn 18/18、清理 7/7；`bridge2_netfilter` 首次上板；write-sect 0/0、板卡 OFF、锁 FREE。
- **RA-renew 闭环**：`/certificate/scep-server/ra/renew` 根因为参数索引空间与执行查找空间
  分属两个 store（REA）；SW-13 `.mem` 采用官方文件回退；R-08 Windows 镜像 39 目录/738 源文件
  0-diff（DRIFT-FIXED）。
- 台账：`results.jsonl` 1489 → **1494** 行（batch `WP12S11R10-MESH-SEQNUM`、
  `WP12S11R13-OVPN-V1TCP`、`WP12S11R14-K149-PROMO`，append-only）。

## 关键基线（#149 晋级 / #147 历史）

| 项 | 值 |
|---|---|
| 内核 #149 `Image.gz` | `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea` / 17,088,104 B |
| defconfig #149 | `0e24335f99e5b4e3c76962b1022ff535640b03cfb6aced24eb2f67d60090bc78` |
| 补丁 0005 / 0006 | `2ac07b9b…` / `807ab4e3…`（opros_dev） |
| Boot #55 FIT | `122e793caf3fee01f8c52a964defa2a6d8fbebf7a65781a3bf407eb1f972cfe4` / 116,846,255 B |
| Boot #55 initrd | `9573d4e1…` / 99,732,056 B |
| 内核 #147 `Image.gz`（历史） | `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` / 17,089,243 B |
| defconfig #147（历史） | `3751ad06a53c52f20f7953f4f01ff6eab583a14e091d52a9a4b6ff4e4e5a76d1` |
| `Module.symvers`（未变） | `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` |
| Boot #51 FIT（历史） | `e9b97f202b37f81b6f60ff51f229b8cdca4df3a24496280580cc1b2922115c18` |
| Boot #51 initrd（历史） | `b6c836f26a597af49a601e7f4e38ef2b03178f33cb7fc7286297e40bc5ecc658` |
| Boot #52 FIT（历史） | `014e441586ab74acea2433067f9f0327dc9be413b343897222f8cd25128431ed` |
| Boot #52 initrd（历史） | `a1e80016912f03b0e9bb8a080f1d5bf80939a91935428e9589b02ecbf61a0921` |
| `ovpn.ko` #147（历史） | `ea47284c0c77d74b0b71c4da5ac93868b5945a5505550b001db3286c5bbcde5f` / 511,376 B |

## 最近变更（2026-12-09 PON 战役 W6–W14 + Boot #56–#68 归档）

| 项 | 变更 | 说明 |
|---|---|---|
| `docs/board/reports/board37..board49_*` | **新增** | staging `board56..board68` 板级证据归档（Boot #56–#68）；排除 itb/cpio/gz/dtb/ko/o/bin 等构建产物；日志经 `.gitignore` 白名单跟踪 |
| `docs/board/BOARD_BOOT_LEDGER.md` | **追加** | Boot #56–#68（append-only，未改写既有条目） |
| `docs/campaign/ledger/results.jsonl` | **刷新** | 1494 → **1505** 行，sha256 `2bb591e2816979b360182e90e590763b6cd52d47457f65ecad1e87f953c20c20` |
| `docs/campaign/pon_campaign_20261207/` | **新增** | PON 战役归档：15 份 PON 报告 + W6-A shell 报告、S-1/S-8 豁免、provider/omcimain/pon-launch 源、phaseb/DT 补丁、JG W12/W13/W14 解压源 + `roteros.info`、W12/W13/W14 证据、W14 REA 伪代码 |
| `docs/handoff/` | **新增** | `HANDOFF_20261207_0848/1655`、`HANDOFF_20261208_1359`、`HANDOFF_20261209_0834`、`AGENT_RULES_20261209.md`（sha `327ed0dc…`） |
| `build/portinfo/portinfo.c` | **修改** | W12-A：`ROS_CAP_SFP_RATE_SELECT (0x20)` 从 get_drvinfo caps 中屏蔽（pon1 无 SFP 页） |
| `harness/board/xg_boot.sh` | **新增** | Boot 自动化脚本副本（canonical `/home/free/xg-040g-md/bin/xg_boot.sh`，`dc3190d3…`；canonical 路径保留） |
| 子模块 pin | 维持 | `opros_dev ab24ed6…` / `opros_fwdfast f1cda93…`；新提交推送后再 re-pin |

- **凭据纪律（PON R10）**：新增内容凭据扫描 0 命中；未推送 `cdfd328` 中两份测试 PKI
  导入 JSON 的 RSA 私钥已通过未推送历史重写清除（内容除该两文件外逐字节不变；
  本地备份 ref 永不推送）。

## 最近变更（2026-12-10 Boot #70 IGMP 0x73 真机复核）

| 项 | 变更 | 说明 |
|---|---|---|
| `docs/board/reports/board70_igmp_20261210/` | **新增** | Boot #70 板级证据：FIT 构建记录/成员 diff、Boot 健康、B1–B7 门证据、kprobe、串口 77,019 B、回退离线证据；排除 itb/cpio/gz/dtb/ko 构建产物 |
| `docs/board/BOARD_BOOT_LEDGER.md` | **追加** | Boot #69（用户请求启动）与 Boot #70（IGMP 0x73 复核）两段；#70 after sha256 `cedfa494…`；append-only |
| `docs/campaign/ledger/results.jsonl` | **追加** | `XG040G-BR-IGMP-001` PARTIAL；1505 → **1506** 行，sha256 `2bb591e2…` → `7a97b08f…` |
| `docs/campaign/pon_campaign_20261207/reports/` | **新增** | `igmp_impl_20261210.md`（`924e394a…`）、`igmp_abi_contract_20261210.md`（`f611c2fc…`）、`igmp_board_20261210.md`（`5e9a3656…`）、artifacts sha256 |
| `docs/campaign/pon_campaign_20261207/exemptions/` | **新增** | `igmp_impl_20261210_exemptions.yaml`（S-1 `IGMP-ABI-20261210`，`2560250b…`） |
| `opros_fwdfast` 子模块 pin | 维持 | 不作为随附提交 re-pin；源码提交 `0ff9795` 待推送后按惯例 re-pin |
| 凭据纪律 | PASS | 新内容凭据扫描 0 命中；无 token/私钥/口令值 |

- **判定**：Boot #70 PASS；B1 PASS；B2/B3/B4 PENDING-CREDENTIALS（板上无 ROS 桥、官方 bridge2 daemon 未运行、无 ROS_*）；B5/B6/B7 PARTIAL；Q-USER-1 PENDING-USER；官方二进制零改动；总体 PARTIAL。
