# docs/ — 项目级文档索引（opros_build）

本目录是**项目治理/验收归档**，不含模块实现笔记（拆分后随代码仓）或原始二进制。
三仓文档分工：

| 仓 | 文档 |
|---|---|
| `opros_build`（本目录） | AGENT_RULES、RESEARCH-STATE、能力矩阵、板级台账/报告、campaign 治理、S-1 豁免登记、交接、QEMU/验收计划、构建/`.mem` 说明 |
| `opros_dev` | 内核/平台笔记（`docs/notes/` 52）、macsec 恢复、补丁/配置说明（`kernel/PATCHES.md`） |
| `opros_fwdfast` | switch/PPP/分类器/IMQ 笔记（27）、bridge2 campaign/证据（52）、mesh/ovpn 恢复（3） |

## 顶层

| 文件 | 内容 |
|---|---|
| `AGENT_RULES.md` | 项目代理规则（R-01 REA-first、R-03 冻结、R-10 证据纪律、S-1 对齐等） |
| `NOTES_WP7_REALDEV.md` | realdev 长跑记录（WP1–WP12 主线） |
| `SWITCH_OFFLOAD_CAPABILITY_MATRIX.md` | 交换机卸载能力矩阵（2026-12-04 最终，`a58abb4e…`） |
| `RESEARCH-STATE.md` | 状态快照（随波次更新；当前含 Boot #49–#51 / 内核 #147） |
| `README.md` | 本索引 |

## `board/` — 板级记录

- `BOARD_BOOT_LEDGER.md`：Boot 总账（含 Boot #49–#51 条目）；
- `reports/board1..board33/`：各波次板级报告与证据包；board30–board33 为 Boot #48–#51
  全量文本/JSON/log 证据（设计 D9 全量保留）；
- `entries/`：总账条目快照。

## `campaign/` — 战役治理

- `campaign/`：`pre_wp12m/pre_wp12x/wp12s10_partial_closure` 等战役档案与改判登记；
- `ledger/`：验收台账 append-only 快照；
- `punt_race/`：IT-BR-01 CPU-punt harness 交付报告（脚本在 `harness/punt_race/`）。

> bridge2 语义/模块化/官方奇偶与证据已随代码迁至
> `opros_fwdfast/docs/campaign/bridge2_fidelity/`（R-S1/R-S6）。

## `exemptions/` — S-1 / 基线豁免登记

- `wp12e_baseline_exemptions.md`（正式登记册 B.7-1…）；
- `wp12ai_classb_s1_design.md`；
- `wp12c43_ppp_generic_k1_exemption.md`（K1 `SIOCGPPPSTATS` 44 B）；
- `wp12s11r3_bridge2_frametypes_s1.md`、`wp12s11r4_b02_module_sentinel_s1.md`、
  `wp12s11r5_fpba_gpl_export_s1.md`；
- `wp12s11r10_mesh_ovpn_deviations.md`（mesh/ovpn 恢复偏差）。

## `handoff/` — 交接

- `HANDOFF_20261203_0735.md`、`AGENT_RULES_20261203.md`、`wp12_docmerge_report.md`；
- `wp12s11r10_integration.md`（Boot #50 mesh/ovpn/macsec 集成）；
- `wp12s11r12_boot51_stage.md`（Boot #51 装载规格与判据）。

## `notes/`（项目级 9 文件）

- `wp12e_baseline_exemptions.md`（根）；
- `acceptance/wp12s11_acceptance_plan.md`；
- `qemu/`（5）：QEMU harness/CHR 差分/官方 diff 笔记；
- `switch/wp12t_console_mem_structure.md`、`switch/wp12w_music_handler_gate_and_mem_mount.md`：
  `.mem` 容器/挂载（与 `build/memtool/` 同名文件逐字节相同，只保留一份于 build）。

## `recovery/`（项目级 2 文件）

- `wp12s11r9_boot50_fit_spec.md`（Boot #50 FIT/MACsec 成员规格）；
- `wp12s11r12_fit_rebuild.md`（Boot #51 FIT 重建：ovpn compat + 5.6.3 裁剪 + 0x87000000）。

> mesh/ovpn 源码恢复 dossier 在 `opros_fwdfast/docs/recovery/`；macsec 实现记录在
> `opros_dev/docs/recovery/`。

## `archive/legacy-build/`

单仓时代的 `README.lab.md`、`Makefile.lab` 归档（引用旧目录名，仅供审计，不参与构建）。

## 排除说明

- 原始串口/控制台日志、`evidence/`/`logs/` 运行目录：除已入库的 board30–33 证据包外
  不随仓库提供；
- 官方 RouterOS 二进制、`.mem` 原件、FIT/initrd：红线禁止；
- 文档中的绝对路径（`/home/free/...`）保留为实验环境出处，不构成仓库依赖。
