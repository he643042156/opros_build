# MANIFEST — opros_build

- 仓库角色：XG-040G-MD（Airoha EN7581）RouterOS 镜像构建环境（不含受维护源码）。
- Provenance：从 `opros_fwdfast` @ `f4effb48cfad41d19df95ddbe3e22346037aa5bc`
  拆分（2026-12-06）；完整历史保留在 `opros_fwdfast`。
- 设计：`wp12s11r6_split_design.md`（sha `cafb2db4…`）；重算见 `SPLIT.md`。

## 子模块 pin（opros_build 树中的 gitlink）

| 子模块 | URL | 固定提交 |
|---|---|---|
| `opros_dev` | `git@192.168.50.112:free/opros_dev.git` | `a028e6025f75257bb0ded6a66589c823d2d029f7` |
| `opros_dev/ponwrt` | `https://github.com/pbs05/ponwrt.git` | `f6977f2947eb355b106470354feae3d14868fbdd` |
| `opros_fwdfast` | `git@192.168.50.112:free/opros_fwdfast.git` | `e82e82f725cd961606675579bc3411e6f6561681` |

镜像：`github.com:he643042156/opros_dev.git`、`github.com:he643042156/opros_fwdfast.git`
（同 SHA，已在拆分波推送）。

## 内容统计

| 目录 | 文件数 |
|---|---:|
| `base/` | 2 |
| `build/`（含 `build_modules.sh`、`fit/gen_its.py`） | 41 |
| `docs/`（board 1703 + campaign 17 + exemptions 7 + handoff 5 + notes 9 + recovery 2 + 顶层 5 + archive 2） | 1750 |
| `harness/`（含 `gate/run_gate.sh`） | 33 |
| 顶层（README/MANIFEST/SPLIT/.gitignore/SHA256SUMS） | 5 |
| **合计（tracked 内容 + SHA256SUMS，不含子模块工作树）** | **1831** |

- 从单仓迁入的 tracked 内容：**1828** 文件。
- 拆分支持新增：**3**（`SPLIT.md`、`build/fit/gen_its.py`、`harness/gate/run_gate.sh`）；
  `build/build_modules.sh` 由单仓 `modules/build_final.sh` 改造（同路径计数）。
- 内容字节数（1830 个内容文件，不含 `.git` 与子模块工作树）：**30,527,118 B**。

## 校验

- `SHA256SUMS`：本仓 tracked 内容（子模块 gitlink 与自身除外）。
- 补丁 dry-run（多仓 clone 冒烟）：
  - PONWRT `git apply --check` 14/14；
  - reduced 0001 `98/98 rc=0`；compact/K1/0004/bonding 按 runbook 顺序；
  - `build_modules.sh CHECK_ONLY=1` 路径解析 PASS；`run_gate.sh CHECK_ONLY=1` PASS。
- credscan：@CREDSCAN@。

## 关键基线（#147）

| 项 | 值 |
|---|---|
| 内核 `Image.gz` | `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5` |
| defconfig | `3751ad06a53c52f20f7953f4f01ff6eab583a14e091d52a9a4b6ff4e4e5a76d1` |
| `Module.symvers` | `b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b` |
| Boot #51 FIT | `e9b97f202b37f81b6f60ff51f229b8cdca4df3a24496280580cc1b2922115c18` |
| Boot #51 initrd | `b6c836f26a597af49a601e7f4e38ef2b03178f33cb7fc7286297e40bc5ecc658` |
