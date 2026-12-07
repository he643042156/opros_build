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

## 内容统计

| 目录 | 文件数 |
|---|---:|
| `base/` | 2 |
| `build/`（含 `build_modules.sh`、`fit/gen_its.py`） | 41 |
| `docs/` | 2130 |
| `harness/`（含 `gate/run_gate.sh`） | 33 |
| 顶层（README/MANIFEST/SPLIT/.gitignore/SHA256SUMS） | 5 |
| **合计（tracked 内容 + SHA256SUMS，不含子模块工作树）** | **2212** |

- 从单仓迁入的 tracked 内容：**1828** 文件。
- 拆分支持新增：**3**（`SPLIT.md`、`build/fit/gen_its.py`、`harness/gate/run_gate.sh`）；
  `build/build_modules.sh` 由单仓 `modules/build_final.sh` 改造（同路径计数）。
- 内容字节数（2211 个内容文件，不含 `.git` 与子模块工作树）：**32,077,538 B**。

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

## 关键基线（#147）

| 项 | 值 |
|---|---|
| 内核 `Image.gz` | `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` |
| defconfig | `3751ad06a53c52f20f7953f4f01ff6eab583a14e091d52a9a4b6ff4e4e5a76d1` |
| `Module.symvers` | `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` |
| Boot #51 FIT | `e9b97f202b37f81b6f60ff51f229b8cdca4df3a24496280580cc1b2922115c18` |
| Boot #51 initrd | `b6c836f26a597af49a601e7f4e38ef2b03178f33cb7fc7286297e40bc5ecc658` |
| Boot #52 FIT | `014e441586ab74acea2433067f9f0327dc9be413b343897222f8cd25128431ed` |
| Boot #52 initrd | `a1e80016912f03b0e9bb8a080f1d5bf80939a91935428e9589b02ecbf61a0921` |
| `ovpn.ko`（修复） | `ea47284c0c77d74b0b71c4da5ac93868b5945a5505550b001db3286c5bbcde5f` / 511,376 B |
