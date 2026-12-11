# 台账归并记录（XG040G-BOOT83 / WRITESECT / BACKEND-SLOTS-VLAN / EN7581-MERGE）

- 日期：2026-12-11；主机：ax3lab；操作：台账归并子代理（无板卡、无 commit、无源码改动）
- 权威台账：`/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/ledger/results.jsonl`
- 本记录目录：`/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/ledger_reconcile_20261211/`

## 1. 搬迁：BOOT83 两行（旧台账 → 权威台账）

- 来源：旧台账 `work/cli_test_726/results.jsonl`（sha256 `b33da446c3cb77922e4e9a2d0099df2d8222b82135026843961114f01086be89`，1537 行），第 1536–1537 行：
  `XG040G-BOOT83`、`XG040G-BOOT83-WRITESECT`（time 均为 `2026-12-11 13:25:00`）。
- 方式：按行二进制提取（4904 B，sha256 `31641b5fc37e0352eadfb3f18977a4381d816f71a6939621187c90ae5623347f`），逐字节比对旧台账第 1536–1537 行相等后，以 `flock -x` 独占锁追加到权威台账；其余内容零改动。
- 旧台账保持只读未动（sha256 前后一致）。

## 2. 新建：BACKEND-SLOTS-VLAN / EN7581-MERGE 两行

- 来源：暂存 TSV `work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/backend_slots_vlan_20261211/ledger_append_XG040G-BACKEND-SLOTS-VLAN.tsv`（sha256 `89cf6d8bb04e8882220e4058a0c64956f49d5dd91d3852ecb38d0996d1410f0d`，git docs 副本同哈希），结合：
  - `backend_slots_vlan_20261211.md` 原波版 sha256 `47ae4c52d40d10354e949b97ecbe01bfb2084427fc2f87dfd4ea76b752c79160`（12:00:23）与终版 `d366604fa58ff9596a928f26d2829dc67d212373ee5d2bf8f0a55865502ac5e2`（含 §11 合并补记）；
  - S-11 报告 sha256 `ad7da68254518eacdc9397daa32d77bcc67d38c7ce12fe1daabcdfc7d7ea47ad`；
  - §11 合并补记：统一模块 `en7581_fp.ko` sha256 `4dc11753c2cf7891ed1fd58f9db6f22752228abeb939ce987e765b2906ac64b3`（1,644,304 B，Boot #83 唯一候选）。
- 字段结构严格按台账 12 键：`id/path/action/applicability/status/note/failures/ops/time/diag_absent/soft/cleanup`；`failures=[]`、`ops=0`、`diag_absent=[]`。
- 时间取原波完成时刻（2026-12-11）：`XG040G-BACKEND-SLOTS-VLAN` = `12:00:23`（原波报告落在 /tmp 的 mtime）；`XG040G-EN7581-MERGE` = `12:08:28`（merged harness 日志与 SHA256SUMS 最终落盘时间）。状态：前者 `IMPLEMENTED`（含 Part B official-parity negative），后者按 §11.5 记 `PLANNED-BOOT83-PENDING`（合并 DONE/unified；上板由 Boot #83 行承担）。

## 3. 校验

- 权威台账行数：前 **1553**（任务书基线 1551；执行前已由其他波并发追加 2 行 `XG040G-MFC-ABI-FIX`、`XG040G-N12-SCRATE-FIX`，位于第 1552–1553 行，**未触碰**）→ 后 **1557**（+4）。
- JSON 校验：`python3 json.loads` 逐行 1557/1557 通过，**0 invalid**。
- 前缀完整性：追加后前 1553 行的 sha256 = 追加前整文件 sha256（`adf8e87c…`），证明仅尾部追加。
- 重复 id：`XG040G-BOOT83`=1、`XG040G-BOOT83-WRITESECT`=1、`XG040G-BACKEND-SLOTS-VLAN`=1、`XG040G-EN7581-MERGE`=1（BOOT83 全台账唯一）。历史既有重复 id（如 `XG040G-GENERIC-AUDIT` 两行）为台账原有，未触碰。
- 追加块（4 行）sha256 `6e3e69b1be5bfcd6a3aa6793106cde77e75885dd0ae9ce55f995e36145f59a38`。

## 4. 权威台账哈希

| 阶段 | 行数 | sha256 |
|---|---|---|
| before | 1553 | `adf8e87c634163741a9d6b2f3e43026980b2b555a38478bf47703c0db710ce1a` |
| after | 1557 | `dbc5d3593819ba958b61021129e6de50431717200c5479498e7f5eb452e56f73` |

## 5. 本目录产物

`results.jsonl.before`、`results.jsonl.after`（台账快照）、`rows_moved_BOOT83.jsonl`（逐字节搬迁行）、`rows_created_20261211.jsonl`（TSV 转换行）、`rows_all_4.jsonl`（实际追加块）、本记录、`SHA256SUMS`。
