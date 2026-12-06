# SPLIT — opros_build 拆分记录

- 拆分日期：2026-12-06（服务器 `ax3lab`）
- 源仓库：`opros_fwdfast` @ `f4effb48cfad41d19df95ddbe3e22346037aa5bc`（2278 files）
- 设计：`wp12s11r6_split_design.md`（sha `cafb2db4…`）；按当前 HEAD 重算。
- 性质：新仓从干净初始结构开始，不导入单仓历史；单仓历史保留在 `opros_fwdfast`。

## 1. 归属规则（本仓相关）

| 规则 | 内容 |
|---|---|
| R-S4 | 项目治理与验收归档归 build：AGENT_RULES、板级台账/报告、campaign 台账、S-1 豁免、交接、RESEARCH-STATE、能力矩阵、顶层 MANIFEST/SHA256SUMS |
| R-S5 | 构建环境不含受维护源码：FIT/initrd/memtool/portinfo、QEMU/harness 脚本、构建编排与文档；内核测试模块源码不留在 build |
| R-S8 | 外部输入（官方 rootfs/.mem/FIT/initrd 成品、凭据、产物）不入库 |

## 2. 迁入清单（从 monolith @ f4effb4）

| 源路径 | 目标 | 文件数 |
|---|---|---:|
| `base/` | `base/` | 2 |
| `build/` | `build/` | 39 |
| `harness/`（qemu 16 + punt_race 14 + fixtures 1 + README 1） | `harness/` | 32 |
| `docs/`（board 1703 + campaign 17 + exemptions 7 + handoff 5 + notes 9 + recovery 2 + 顶层 5） | `docs/` | 1748 |
| `modules/build_final.sh` | `build/build_modules.sh`（改造为两阶段编排） | 1 |
| `modules/README.lab.md`、`modules/Makefile.lab` | `docs/archive/legacy-build/` | 2 |
| 顶层 `README.md`、`MANIFEST.md`、`SHA256SUMS`、`.gitignore` | 同名（重写/重生成） | 4 |
| **合计** | | **1828** |

### 2.1 明确不迁入

- `harness/gate/`（33）→ `opros_dev/tests/wp12merge_gate/`（D5）；本仓只留
  `harness/gate/run_gate.sh` 薄封装（新增）。
- `docs/campaign/bridge2_fidelity/`（52）→ `opros_fwdfast`（R-S6/R-S1）。
- `docs/notes/` 的内核/模块部分 → dev/fwdfast；本仓只留项目级 9 文件。
- 所有模块源码（含 `en7581_fp`、bridge2、mesh、ovpn）→ 两个代码仓。

## 3. 设计后新增内容的归属（重算说明）

设计按 `e37eceb`（1115 files）编制；本波按 `f4effb4`（2278 files）重算。新增内容中
归本仓的部分：

| 新内容 | 文件数 | 依据 |
|---|---:|---|
| `build/compat/`（compat init + ovpn 节点修复） | 3 | 构建环境（R-S5） |
| `build/fit/` Boot #50/#51 工具与 ITS | 12 | FIT 组装/校验（R-S5） |
| `build/initrd/` 裁剪约定与校验 | 3 | initrd 构建（R-S5） |
| `docs/board/reports/board31..board33`（Boot #49–#51 证据） | 1023 | 板级验收归档（R-S4） |
| `docs/recovery/` FIT 规格/重建（2） | 2 | 构建/FIT（R-S5） |
| `docs/exemptions/wp12s11r10_mesh_ovpn_deviations.md` | 1 | 治理登记（R-S4） |
| `docs/handoff/` Boot #50/#51 交接 | 2 | 项目级交接（R-S4） |

## 4. 配平

| 项 | 文件数 |
|---|---:|
| 拆分前 monolith tracked | 2278 |
| 本仓迁入 | 1828 |
| `opros_dev` | 180 |
| `opros_fwdfast`（含 bridge2-source 27 与 K1 之外的全部通用内容） | 270 |
| 校验 | 1828 + 180 + 270 = 2278 |

## 5. 新增的构建编排文件（不计入 1828）

| 文件 | 来源/作用 |
|---|---|
| `build/fit/gen_its.py` | 由成员路径生成 ITS（Boot #51 地址） |
| `harness/gate/run_gate.sh` | gate 薄 runner（源码在 opros_dev） |
| `SPLIT.md` | 本文件 |
| `README.md` / `MANIFEST.md` / `.gitignore` | 重写/重生成 |

## 6. 子模块与 pin

`opros_dev` 与 `opros_fwdfast` 以 GitLab 为主远端、GitHub 为镜像；`opros_dev/ponwrt`
固定 `f6977f2`。pin 见 `MANIFEST.md` 与 `git submodule status --recursive`。
生产构建不得使用 `git submodule update --remote`。
