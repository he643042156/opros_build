#!/usr/bin/env python3
"""Boot #57 ledger appends: results.jsonl row + BOARD_BOOT_LEDGER.md section.

Append-only; no git operations; no modification of official RouterOS files.
"""
import hashlib
import json
import time

S = ("/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/"
     "realdevice_merge/staging/wp12")
B = S + "/board57_shell_20261207"
RESULTS = "/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl"
LEDGER = ("/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/"
          "BOARD_BOOT_LEDGER.md")
NOW = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
UTCN = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


# ---- results.jsonl row ----
pre_lines = sum(1 for _ in open(RESULTS, "rb"))
pre_sha = sha(RESULTS)

row = {
    "id": "TC-SYSTEM-SHELL-PARITY",
    "path": "/system/shell (+ console .mem 1073741824)",
    "action": ("Boot #57：官方 /system/shell parity 打开 + 官方 console .mem "
               "77810ccc 恢复板级确认（W6-A）"),
    "applicability": "Y",
    "status": "PASS",
    "note": (
        "Boot #57 SHELL-PARITY 板级闭环 PASS。镜像 "
        "xg-md-fwdfast-p0-boot57-k149-shell-parity.itb sha256 "
        "db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32 / "
        "116,846,263 B（kernel #149 5402b2ba…/17,088,104 B、fdt 83ba0217…、"
        "ramdisk 266056d7…/99,732,056 B，成员级仅 init 与官方 .mem 两处变化），"
        "0x87000000 装载 tftp_bytes=116846263、banner #149。"
        "修复回归：boot54 生产 FIT 的 ramdisk 9573d4e1… 内嵌 Lever B .mem "
        "5a566ab8…（Boot #54–#56 运行态，本次 preflight 在 Boot #56 上复核确认），"
        "Boot #57 parity initrd 已恢复官方 77810ccc…f7e2，guest dbgsh 实读一致；"
        "/init 为 option 布局修复件 f659b641…。"
        "行 a 健康 27/27：banner #149；cmdline 22 模块；串口/模块 22/22 按序"
        "（switch→bridge2→bridge2_netfilter、nf_tables 先于 ebtables；/proc/modules "
        "另含 roscompat，共 23 行）；0 Oops/WARN/BUG；write-sect 0/0；串口 "
        "compat 行 `compat: /bndl/option mounted from /option` 与 "
        "`compat: /pckg/option -> /bndl/option`；serial Features 行含 option；"
        "guest /ros/bndl/option 为 bind 目录、/ros/ram/pckg/option 为符号链接、"
        "无 /ram/syscap 标记。行 b 9/9：`/system/shell cmd=\"echo BOARD_PARITY_OK; "
        "id; pwd\"` → BOARD_PARITY_OK、uid=0 gid=0、/flash/rw/pckg；`sh cmd=…` "
        "别名 → ALIAS_PARITY_OK、uid=0；交互式 /system/shell 进入 bash、"
        "echo/id/pwd 正常、exit 返回 CLI；TAB:/system/ 含 shell。"
        "行 c SW-13 PASS（判据澄清）：40 探针 absent=40（23 bad command name + "
        "17 syntax error）、empty=0/table=0、负控 bad command；TAB 基线 13 项官方 "
        "S1 全在、Music 0；额外 2 项 prbs/debug 为官方 S1 隐藏子项，其 .mem 记录"
        "分别于 +0x88/+0x58 引用 syscap 表达式对象 0x40020d58（expr 字节 "
        "0x4002fd30=0x12=feature option；REA 证据 ev_71baaa6f…），W6-A 打开 "
        "hasPackage(\"option\") 后按官方语义可见（prbs print 实执行；debug 空表）；"
        "qos/l3hw-settings 无该引用仍 absent，get 无该引用且不在 TAB"
        "（解析为空表 no such item）——属 option parity 官方结果，"
        "非 Music 泄漏；S1 七菜单与 Boot #53 官方 .mem 清洁基线结构一致"
        "（host/rule/vlan/port-isolation/reset-counters 完全相同；port 仅 lan3 "
        "R 链路标志动态差异）。行 e：终态 ping 3/3、SSH-2.0-ROSSSH、write-sect 0/0、"
        "0 crash，板卡保持 RUNNING；串口 85,367 B sha256 "
        "d91912976209aa0439317b176ad5a5f64f67efd480caded27acf9743f2889b4a。"
        "证据：$S/board57_shell_20261207/（report.md、SHA256SUMS、各 result.json、"
        "parity_shell_transcript.txt、s1_compare_vs_boot53.txt）。"
        "依据：W6-A campaign_20261207.md（sha256 1a68cdd1…）+ REA 证据 + 本 boot 转录。"
    ),
    "failures": [],
    "ops": 0,
    "time": NOW,
    "campaign": "726",
    "batch": "W6A-SHELL-PARITY",
    "evidence_dir": "$S/board57_shell_20261207",
}
with open(RESULTS, "a", encoding="utf-8") as f:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")
post_lines = sum(1 for _ in open(RESULTS, "rb"))
post_sha = sha(RESULTS)
print("RESULTS %d -> %d lines" % (pre_lines, post_lines))
print("RESULTS sha %s -> %s" % (pre_sha, post_sha))

# ---- board ledger section ----
pre_l_sha = sha(LEDGER)
section = """

## Boot #57 — W6-A 官方 `/system/shell` parity 板级确认（kernel #149，2026-12-07）

- **目的**：用户指令“open the official /system/shell command”；执行 RAM-only 重启至 W6-A shell-parity FIT，验证官方 option 包布局门控、官方 console `.mem` 恢复与 SW-13 无回归；结束**保持 RUNNING**（S-6）。
- **镜像**：FIT `xg-md-fwdfast-p0-boot57-k149-shell-parity.itb` sha256 `db743ad721937c96b4e3f85a2aa76faa2b8c4f0092e70eb59a73ca4cbb802a32` / 116,846,263 B（kernel **#149** `5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea`/17,088,104 B；fdt `83ba0217…`/24,293；ramdisk `266056d7…`/99,732,056 B。相对 boot54 生产 initrd `9573d4e1…` **仅 2 个成员变化**：`/init` `f659b641…`（option 布局）与 `ros/nova/lib/console/1073741824.mem` 官方 `77810ccc…f7e2`）。装载 **0x87000000**（`tftp_bytes=116846263`；0x86000000 未使用），banner #149。
- **回归确认与修复（如实记录）**：boot54 生产 FIT（`122e793c…`）的 ramdisk `9573d4e1…` 内嵌 **Lever B `.mem` `5a566ab8…0b13`**，即 Boot #54–#56 运行态并非官方 `.mem`；本次 Boot #57 preflight 在运行中的 Boot #56 上经 dbgsh 复读 `.mem`=`5a566ab8…`、`/init`=`a61e2478…`、`/system/shell`→`bad command name shell` 确认。Boot #57 parity initrd 将该成员恢复为官方 `77810ccc…f7e2`，板级 dbgsh 实读一致；SW-13 不再回退。
- **协议/身份**：单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 479776），结束释放；relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀；查询时板卡 RUNNING，驱动内查询同值）PASS；通道映射沿用 W5-B（容器 `/dev/ttyACM1` ← host ttyUSB1 控制台；`/dev/ttyUSB0` ← host ttyUSB0 relay）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00` 上电；U-Boot `AN758X>` prompt；PHY10 workaround 回读 `BMCR=00a51840`/`PMSR=0`；瞬态 `setenv bootargs`（840 B，文件 sha `dbfa45cf6d1cf0c0fd9b563fe42db9496a30ef14a64440a9d77ff68191595f31`；22 模块行与 `$S/bridge2_netfilter/promotion_bootargs_20261207.txt`（`934ec793…`）的 ros.insmod 15 项 / ros.insmodlate 7 项 / delay 逐字一致）覆盖 FIT 旧 12 模块 FDT 值；`tftpboot 0x87000000` → `Bytes transferred = 116846263` → `bootm 0x87000000`；**未 saveenv、无 flash/NAND 写入**。
- **行 a 启动健康（27/27 PASS，`10_health/health_result.json` `8a9f40a9…`）**：banner #149；cmdline 22 模块；串口 22 条 compat insmod 精确顺序（重构后 22/22）；`/proc/modules` 22 个 boot 模块 + `roscompat`（共 23 行），载序 switch→bridge2→bridge2_netfilter、nf_tables 先于 ebtables；串口/dmesg **0 Oops/WARN/BUG**；write-sect **0/0**；guest `.mem`=`77810ccc…f7e2`、`/init`=`f659b641…`；串口 `compat: /bndl/option mounted from /option`、`compat: /pckg/option -> /bndl/option`，Features 行含 option；`/ros/bndl/option` bind 目录、`/ros/ram/pckg/option` 符号链接、`/ros/ram/syscap` 不存在；管理 IP ping 2/2、SSH `SSH-2.0-ROSSSH`。
- **行 b `/system/shell`（9/9 PASS，`20_shell/shell_result.json` `d7ddbaf6…`）**：`/system/shell cmd="echo BOARD_PARITY_OK; id; pwd"` → `BOARD_PARITY_OK`、`uid=0 gid=0`、`/flash/rw/pckg`；`sh cmd="echo ALIAS_PARITY_OK; id"` → `ALIAS_PARITY_OK`、`uid=0`；交互式 `/system/shell` 进入 option 包 bash（`/flash/rw/pckg #`），`echo INTERACTIVE_OK`/`id`/`pwd` 正常，`exit` 返回 CLI；`TAB:/system/` 含 `shell`（转录 `parity_shell_transcript.txt` `4173d2b6…`）。与 W6-A QEMU 结果一致。
- **行 c SW-13 回归（PASS，判据澄清；`30_sw13/sw13_result.json` `82a103dd…`）**：40 探针 **absent=40**（23 `bad command name` + 17 `syntax error`）、empty=0/table=0，负控 `bad command`；TAB 基线 13 项官方 S1 全在、Music **0**；额外 2 项 `prbs`/`debug` 为官方 S1 隐藏子项：`.mem` 记录 `prbs`（VA `0x4002322c`，flags `0x20004288`）于 +0x88、`debug`（VA `0x40093dd4`，flags `0x00004258`）于 +0x58 引用 syscap 表达式对象 `0x40020d58`（`{vtable 0x4020022c, expr 0x4002fd30, len 1}`，表达式字节 `0x12` = feature option；REA `ev_71baaa6f…` = `FUN_000ad504(0x12)`→`hasFeature(0x12)`）。W6-A 使 `hasPackage("option")` 成立后，按官方门控恰好这两项可见（`prbs print` 返回 4 端口；`debug print` 空表），而 `qos`/`l3hw-settings` 无该引用仍 absent，`get` 无该引用且不在 TAB（解析为空表 no such item）——属 option parity 的官方结果，非 Lever B/Music 回归；S1 七菜单与 Boot #53 官方 `.mem` 清洁基线结构一致（host/rule/vlan/port-isolation/reset-counters 完全相同；port 仅 lan3 `R` 链路标志为动态差异；reset-counters 空输出=板级基线）。
- **行 e 终态（用户要求，未断电；`40_final/final_state.json`）**：uptime 复检 **6/6 PASS**：ping 3/3（0% loss）、SSH banner `SSH-2.0-ROSSSH`、write-sect **0/0**、boot 模块在位、dmesg 0 crash；**板卡保持 RUNNING**。串口 900 s 捕获 85,367 B sha256 `d91912976209aa0439317b176ad5a5f64f67efd480caded27acf9743f2889b4a`（`$S/board57_shell_20261207/serial/b57-boot57.log`；驱动事件 `logs/driver_events_b57.txt` `6721890c…`）。
- **台账**：`results.jsonl` 1494→1495 行，新增 `TC-SYSTEM-SHELL-PARITY` **PASS**（batch `W6A-SHELL-PARITY`；append-only），sha 见行后记录。
- **证据**：`$S/board57_shell_20261207/`（`report.md`、`SHA256SUMS`、`00_preflight/`、`10_health/`、`20_shell/`、`30_sw13/`、`40_final/`、`serial/`、`logs/`、`tools/`）。
"""
with open(LEDGER, "a", encoding="utf-8") as f:
    f.write(section)
post_l_sha = sha(LEDGER)
print("LEDGER sha %s -> %s" % (pre_l_sha, post_l_sha))
print("LEDGER lines now", sum(1 for _ in open(LEDGER, "rb")))
