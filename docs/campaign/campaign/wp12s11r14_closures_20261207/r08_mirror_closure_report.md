# R-08 镜像闭合校验报告（2026-12-07）

## 1. 总体判定

**DRIFT-FIXED（曾存在漂移，已单向修复并复验 0 残差）**

- 在范围内 39 个模块/支撑源目录、共 738 个源文件，服务端规范树与 Windows 镜像逐文件 SHA-256 完全一致；两份清单字节级相同。
- 初始漂移：哈希不同 26 项、镜像缺失 103 项（含 3 个整目录缺失）、镜像多余 8 项。
- 处置：7 个目录 tar-pipe 单向重同步；8 个镜像多余文件已移出镜像隔离（不删除、不上传服务端）；1 个目录仅清理多余文件（哈希原本全同）。
- 范围内 Windows 镜像构建产物数量 = 0（构建产物从未进入镜像）。
- 秘密扫描未发现私钥、证书、云令牌、Authorization 头或生产凭据；仅见 QEMU 本地实验口令，本报告不转述其值。
- 未执行任何 git 操作、未上板、未触碰继电器/串口/TFTP；板卡保持断电。

## 2. 范围定义与环境

- 服务端规范树 `$R` = `/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod`
- Windows 镜像 `M` = `E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod`
- 交付目录 `$S/r08_mirror_closure_20261207`，其中 `$S` = `$R/realdevice_merge/staging/wp12`
- 服务端顶层目录 42 个；Windows 镜像顶层目录 46 个（39 个共有在范围内，3 个服务端独有已确认缺失，7 个 Windows 独有工作目录）。
- 哈希算法：SHA-256；清单格式：`<sha256>  <相对路径>`（相对 `$R`/镜像根）。

纳入范围的 39 个目录：

```
airoha_binding alder_eth bridge2 cls_fw cls_linear dot1x
en7581_fp_cpumib_s11r3 en7581_fp_cpumib_wp12c48 en7581_fp_merge
en7581_fp_work_b02 en7581_fp_work_c1 en7581_fp_work_c2 en7581_fp_work_c4
en7581_fp_work_c5 en7581_fp_work_c8c3 en7581_fp_work_lag en7581_fp_work_p3
en7581_fp_work_p4 en7581_fp_work_q1 imq include kernel l2tp mesh mpls_fp
ovpn packet_hook phy_helper pppoefp romon switch_work_c6 traffic_gen unicl
vxlan2 xt_misc wp12c5_qemu wp12c19r_qemu wp12c19u_qemu wp12c40_qemu
```

排除项：

- `realdevice_merge/`：暂存/证据区，非模块源镜像目标（其内容两侧严重不对称，见 §5）。
- `switch/`、`en7581_fp/`：任务书明示的陈旧变体，排除出判定，仅记录现状（见 §5）。
- 顶层散文件与 tarball/归档：顶层无 tarball；顶层散文件非目录，不在本次清单范围（差异见 §5）。
- 构建产物文件级排除清单（两侧同规则）：`*.o`、`*.ko`、`*.mod`、`*.mod.c`、`*.cmd`、`*.d`、`*.order`、`modules.order`、`Module.symvers`、`*.symvers*`、`*.a`、`*.so`、`*.pyc`、`*.gcno`、`*.gcda`、`*.su`，目录 `.tmp_versions/`。

## 3. 逐模块判定表

| 模块目录 | 服务端 | 镜像初始 | 初始漂移（哈希/缺失/多余） | 处置 | 最终状态 |
|---|---:|---:|---|---|---|
| en7581_fp_work_b02 | 27 | 0 | 0/27/0（整目录缺失） | tar-pipe 同步 | 27/27，0 差异 |
| en7581_fp_cpumib_s11r3 | 27 | 0 | 0/27/0（整目录缺失） | tar-pipe 同步 | 27/27，0 差异 |
| en7581_fp_cpumib_wp12c48 | 28 | 0 | 0/28/0（整目录缺失） | tar-pipe 同步 | 28/28，0 差异 |
| en7581_fp_work_lag | 27 | 28 | 1/0/1 | 隔离 SHA256SUMS + 重同步 | 27/27，0 差异 |
| en7581_fp_work_c1 | 27 | 27 | 0/0/0 | 无需处置 | 27/27，0 差异 |
| en7581_fp_work_c2 | 61 | 61 | 0/0/0 | 无需处置 | 61/61，0 差异 |
| en7581_fp_work_c4 | 27 | 27 | 0/0/0 | 无需处置 | 27/27，0 差异 |
| en7581_fp_work_c5 | 27 | 27 | 0/0/0 | 无需处置 | 27/27，0 差异 |
| en7581_fp_work_c8c3 | 31 | 31 | 0/0/0 | 无需处置 | 31/31，0 差异 |
| en7581_fp_work_p3 | 29 | 29 | 0/0/0 | 无需处置 | 29/29，0 差异 |
| en7581_fp_work_p4 | 27 | 27 | 0/0/0 | 无需处置 | 27/27，0 差异 |
| en7581_fp_work_q1 | 27 | 27 | 0/0/0 | 无需处置 | 27/27，0 差异 |
| en7581_fp_merge | 27 | 27 | 0/0/0 | 无需处置 | 27/27，0 差异 |
| bridge2 | 42 | 27 | 22/20/5 | 隔离 5 个多余文件 + 重同步 | 42/42，0 差异 |
| switch_work_c6 | 9 | 10 | 0/0/1 | 隔离 SHA256SUMS（哈希全同，无需重同步） | 9/9，0 差异 |
| mesh | 9 | 9 | 3/0/0 | tar-pipe 重同步 | 9/9，0 差异 |
| packet_hook | 24 | 24 | 0/1/1 | 隔离多余 patch + 重同步 | 24/24，0 差异 |
| ovpn | 11 | 11 | 0/0/0 | 无需处置 | 11/11，0 差异 |
| l2tp | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| pppoefp | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| mpls_fp | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| vxlan2 | 6 | 6 | 0/0/0 | 无需处置 | 6/6，0 差异 |
| imq | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| unicl | 8 | 8 | 0/0/0 | 无需处置 | 8/8，0 差异 |
| romon | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| traffic_gen | 3 | 3 | 0/0/0 | 无需处置 | 3/3，0 差异 |
| cls_fw | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| cls_linear | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| dot1x | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| xt_misc | 2 | 2 | 0/0/0 | 无需处置 | 2/2，0 差异 |
| alder_eth | 36 | 36 | 0/0/0 | 无需处置 | 36/36，0 差异 |
| phy_helper | 21 | 21 | 0/0/0 | 无需处置 | 21/21，0 差异 |
| airoha_binding | 4 | 4 | 0/0/0 | 无需处置 | 4/4，0 差异 |
| include | 1 | 1 | 0/0/0 | 无需处置 | 1/1，0 差异 |
| kernel | 8 | 8 | 0/0/0 | 无需处置 | 8/8，0 差异 |
| wp12c5_qemu | 28 | 28 | 0/0/0 | 无需处置 | 28/28，0 差异 |
| wp12c19r_qemu | 41 | 41 | 0/0/0 | 无需处置 | 41/41，0 差异 |
| wp12c19u_qemu | 36 | 36 | 0/0/0 | 无需处置 | 36/36，0 差异 |
| wp12c40_qemu | 41 | 41 | 0/0/0 | 无需处置 | 41/41，0 差异 |

合计：服务端 738 文件 = Windows 最终 738 文件；逐文件哈希 0 差异。

## 4. 漂移与修复详情

同步配方（仅服务端→Windows；`tar` 排除规则与 §2 一致）：

```
ssh -F ... ax3lab "cd $R && tar czf - --exclude=... <dir>" | tar xzf - -C M
```

已重同步目录（7 个）：`bridge2`、`mesh`、`packet_hook`、`en7581_fp_work_lag`、`en7581_fp_work_b02`、`en7581_fp_cpumib_s11r3`、`en7581_fp_cpumib_wp12c48`。

主要漂移点：

- `bridge2`：服务端为完整 bridge 源树（含 `br_cfm*/br_mrp*/br_mst/br_stp*/br_sysfs*` 等），镜像停留在旧版 27 文件；22 个同名文件哈希不同、20 个服务端文件缺失、5 个镜像独有旧文件。已隔离旧文件并整体重同步为 42 文件。
- `mesh`：`mesh.h`、`mesh_ioctl.c`、`mesh_main.c` 哈希不同，已重同步。
- `packet_hook`：服务端 `log.c.wp12s11r5.orig` 缺失；镜像独有 `wp12s11r5_log_message_gpl_export.patch`。已隔离 patch 并重同步。
- `en7581_fp_work_lag`：`en7581_gsw.c` 哈希不同；镜像独有 `SHA256SUMS`。已隔离并重同步。
- `switch_work_c6`：仅镜像独有 `SHA256SUMS`，全部共享文件哈希一致，仅隔离该文件，未重同步。
- 三个整目录缺失（`en7581_fp_work_b02`、`en7581_fp_cpumib_s11r3`、`en7581_fp_cpumib_wp12c48`）已补齐。

被移出镜像的 8 个多余文件（隔离保留，未删除、未上传服务端），位于
`E:\project\ipq_router\XG-040G-MD\fwdfast\r08_quarantine_20261207\`：

```
bridge2/bridge_fastpath.c
bridge2/bridge_multicast.h
bridge2/bridge_multicast_br_fields.h
bridge2/bridge2.h
bridge2/strings_dump.txt
en7581_fp_work_lag/SHA256SUMS
packet_hook/wp12s11r5_log_message_gpl_export.patch
switch_work_c6/SHA256SUMS
```

重同步后复验：两侧清单行数均 738，`awk` 逐路径比对输出 0 行，`diff` 字节级一致。

## 5. R-08 违规与范围外观察（均未改动）

范围内构建产物：**0**。39 个模块目录中未发现任何 `.o/.ko/.mod/.cmd/.d/.order/Module.symvers/*.a/*.so` 等；镜像历次同步均只带源码/脚本/文档。

范围外但需记录：

1. `realdevice_merge/`（暂存区，非镜像目标）：服务端 17848 文件 vs Windows 10244 文件，严重不对称；Windows 侧存在 2 个 `.ko`：
   - `realdevice_merge/staging/wp12/wp12c19r/bonding.ko`
   - `realdevice_merge/staging/wp12/wp12c19r/wp12merge_gate_keep.ko`
   另有少量 `__pycache__` 目录（暂存区与 Windows 独有 `board16_wp12n/tools/`）。这两项属 R-08 关注点，但不在本任务范围内，未处置，待主 agent 裁定。
2. 顶层散文件（非目录，不在本次清单范围）：
   - `Makefile`：服务端 `131bd32d74e452f45516d7baa6d23d8f222fa7ebe601d820fcdff85b6fa86c43` vs 镜像 `23c5f7c81ff93e9c62a60d20c6fc7a5930984583cfc5efc208c4c6db57041ebc`（不同）
   - `build_all.sh`：服务端 `bf0debf665aa8e483bec6f9e13b74f3c966e799d2eb89085fcefe649934d2177` vs 镜像 `9e2792e2ad6c493690691d40a2be291b999265d80c9b36b67cf0c92f73697247`（不同）
   - `verify.sh`、`README.md`、`INTEGRATION_TODO.md`、`verify_en7581_final15_20261128.txt`、`verify_kernelC1C4_20261127.txt`：两侧哈希一致。
   - 镜像独有：`SYNC_20261203.md`、`SYNC_20261204.md`。
3. 陈旧变体目录（任务书要求排除出判定）：
   - `switch/`：两侧非产物清单各 9 文件，逐文件哈希一致。
   - `en7581_fp/`：服务端 27 文件 vs 镜像 33 文件；共享 27 文件哈希一致，镜像独有 `en7581_fp/patches/` 下 6 个补丁（`wp12c1_port_mirror`、`wp12c2_port_rate_limit`、`wp12c3_mib_counters`、`wp12c4_mdb_offload`、`wp12c8_probe_tool`、`wp12merge_all`），服务端无对应文件。
4. Windows 独有顶层工作目录（服务端不存在，未改动）：`_sync`(4 文件)、`board16_wp12n`(280)、`board17_wp12y`(311)、`board19_wp12merge_tools`(21)、`campaign`(8)、`ppp`(47)、`qemu`(895)。

## 6. 秘密扫描

方法：对镜像全树（含隐藏文件与被忽略文件，`rg --hidden --no-ignore`）扫描私钥 armor、AWS `AKIA*`、GitHub `ghp_/gho_/ghs_`、Slack `xox[baprs]-`、Google `AIza*`、`Bearer/Basic` 认证头，以及 `password/passwd/pwd/secret/api_key/token` 赋值形态；另用 `find` 检查 `id_rsa*/id_ed25519*/*.pem/*.key/*.p12/*.pfx/.netrc/credentials/*.env/*.secret/*.kdbx`。

结果：

- 私钥/证书/密钥文件：0。
- 云令牌、GitHub/Slack/Google token、Authorization 头：0。
- `alder_eth/*.c` 中 16 处 `token =`：MDIO 驱动代码变量赋值，非凭据。
- `qemu/m3b/` 下脚本与 PAP/PPP 证据日志含本地实验用 CHR 引导口令与 PAP 测试口令（仅本地 QEMU 实验环境；脚本通过 `verify_no_secrets.py` 脱敏，真实测试凭据从镜像外 `/home/free/real/wp12e/ppp_test_secret.env` 读取）。本报告不转述任何值。
- `SYNC_20261204.md:192` 为既往审计结论行（记录“password= 形态明文值：0”），非泄露。

判定：镜像内未发现生产级密钥或凭据；本地实验口令属已知实验资产，未新增记录。

## 7. 证据与交付物

- `$S/r08_mirror_closure_20261207/mirror_manifest_server.txt`
  sha256 = `b52c316aa5e63beb867830faaaa822b24aeddc38832e56e4787b2bf05974e321`（738 行）
- `$S/r08_mirror_closure_20261207/mirror_manifest_windows.txt`
  sha256 = `b52c316aa5e63beb867830faaaa822b24aeddc38832e56e4787b2bf05974e321`（738 行，与上者字节级相同）
- `$S/r08_mirror_closure_20261207/report.md`（本文件）
- 隔离区（Windows 本地）：`E:\project\ipq_router\XG-040G-MD\fwdfast\r08_quarantine_20261207\`（8 文件）

## 8. 遗留与待证

- 顶层 `Makefile`、`build_all.sh` 两侧不同（§5.2）：不在本次“模块源目录”范围，未同步；是否为镜像应跟踪项待主 agent 裁定。**待证/待裁定**
- `realdevice_merge/` 暂存区不对称且含 2 个 Windows 侧 `.ko`（§5.1）：范围外，待主 agent 裁定是否清理。**待证/待裁定**
- `en7581_fp/patches/` 6 个 Windows 独有补丁（§5.3）：陈旧变体，范围外，未处置。**待证/待裁定**
- 本次未验证文件权限/mtime，仅验证内容哈希；R-08 以内容一致性为准。**范围说明**
