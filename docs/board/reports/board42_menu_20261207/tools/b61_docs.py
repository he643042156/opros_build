#!/usr/bin/env python3
"""Boot #61 deliverable generator: row_b61.json + ledger_section_b61.md +
report.md (Chinese), driven by the archived evidence JSONs."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board61_menu_20261207'


def sha(p):
    if not os.path.exists(p):
        return 'MISSING'
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load(p, default=None):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}


pf = load(B + '/00_preflight/preflight_result.json')
sa = load(B + '/logs/serial_analysis_b61.json')
rv = load(B + '/result_b61.json')
fs = load(B + '/60_final/final_state.json')
pv = load(B + '/20_d1/provider_vs_genl_consistency.json')
pe = load(B + '/20_d1/provider_expected_from_debugfs.json')
ps = load(B + '/20_d1/provider_selftest.json')
ns = load(B + '/20_d1/provider_namespace_debugfs.json')
http = load(B + '/50_webfig/http_probe.json')
watch = load(B + '/logs/watch_b61.json')

serial_p = B + '/serial/b61-boot61.log'
marker_p = B + '/serial/b61-boot61.log.marker'
driver_p = B + '/logs/b61_boot_driver.log'
serial_sha = sha(serial_p)
marker_sha = sha(marker_p)
driver_sha = sha(driver_p)
serial_size = os.path.getsize(serial_p) if os.path.exists(serial_p) else 0
rd = open(B + '/00_preflight/relay_identity_b61_raw.txt', encoding='utf-8',
          errors='replace').read() if os.path.exists(
    B + '/00_preflight/relay_identity_b61_raw.txt') else ''
m = re.search(r'reply_len=(\d+) hex=([0-9a-f]+)', rd)
relay_len, relay_hex = (m.group(1), m.group(2)) if m else ('', '')
fails = rv.get('fails', [])
pends = rv.get('pends', [])
row_status = 'PARTIAL'
batch = 'PON-MENU-B61'
now = time.strftime('%Y-%m-%d %H:%M:%S')
d1 = sa.get('d1', {})
watch_growth = watch.get('growth_360s', '?')
prov_view = ns.get('line', {}) if isinstance(ns, dict) else {}
prov_front = ns.get('frontend', {}) if isinstance(ns, dict) else {}
prov_pcs = ns.get('pcs', {}) if isinstance(ns, dict) else {}
prov_reg = ns.get('registration', {}) if isinstance(ns, dict) else {}

pexp = pe if isinstance(pe, dict) else {}
cons = pv.get('checks', {})
ponctl = pv.get('ponctl', {})

failures = [
    '行 b（部分闭合）：provider 的冷启动 self-test JSON 为空——provider 于 '
    '≈16.0 s 由 loader 启动，而 xpon 驱动于 52.6 s 才 insmod、debugfs 文件 '
    '≈56.9 s 才出现，故一次性 self-test 读不到状态源。D1 挂载本身成立（串口 '
    'marker 在 loader 之前、镜像内 ro 挂载、provider 命名空间 /proc/974/root/… '
    '可见真值、同一 pon_status_json() 的派生肖应与官方 ponctl 8/8 一致）；'
    '设计层跟进：下一波让 pon-launch 在“kernel PON objects present”之后再拉起 '
    'pon-provider。',
    '行 b/c（字面 getall 未捕获）：/ros/ram/pon-rep.bin 仅在 GETALL 请求到达 '
    'provider 时写出；板上无 RouterOS CLI 凭据、无 WinBox/console 客户端，'
    '无法触发。QEMU W10-B 证据 pon-rep-populated.bin（09f52576）0x223=yes；'
    '板上同一分支输入已真（frontend 无 phy_ready、pcs.signal_detected=1）且 '
    'provider 二进制为修复版 f7f550ab。字面 getall 与 0x223 字段捕获记 '
    'PENDING-CREDENTIALS。',
]

note = (
    'Boot #61 PON 菜单层 W10-B/D1/D2 真机验证（xg-md-boot61-w10b.itb sha256 '
    '2af4b821…ee502c / 121,731,047 B；kernel #149 5402b2ba…/17,088,104 B；'
    'DTB cd34284b…/24,213 B；initrd 884100a9…/104,616,940 B；RAM-only）。'
    '启动协议：relay C0 01→' + relay_hex + '（' + relay_len + ' B，c1 前缀，'
    '板卡运行态）；D0 01 断电 hold 32 s（串口 0 B）→D0 00；U-Boot AN758X>；'
    'PHY10 回读 BMCR=00a51840/PMSR=0；瞬态 bootargs 959 B 行（文件 sha '
    'ae88032f…、行 sha d6a2c608…，沿用 Boot #60 已证行）覆盖 FIT 旧值；'
    'tftpboot 0x87000000 → Bytes transferred=121731047 → bootm；未 saveenv、'
    '无 flash/NAND 写；单飞锁全程持有，串口 capture-only 900 s。'
    '行 a PASS：banner #149；26 模块（23 baseline+3 PON，载序 '
    'frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg 0 Oops/WARN/BUG；'
    'storm guard PON_BOUND_OK（provider 恰 1、bound 恰 1，360 s 增长 '
    + str(watch_growth) + ' B）；guest 主 DB=77810ccc…、注入 .mem=82453a9a…'
    '（131,976 B）、/init=a1ec8a3a…（D1）、pon-provider=f7f550ab…（D2 修复件）、'
    'pon-launch=bae20198…、trace.so=7a384562…；官方 loader 50089c18…/mproxy '
    'e4cf19cd…/libumsg e8182610… 哈希不变；console 目录含官方 1073741824.mem 与'
    '注入 1342177280.mem；write-sect PENDING-CREDENTIALS。'
    '行 b PASS（D1 冷启动，实机）：串口 `compat: D1 debugfs mounted ro at '
    '/ros/sys/kernel/debug` 恰 1 次且位于 `compat: exec /nova/bin/loader` 之前'
    '（offset ' + str(d1.get('offset')) + ' < ' + str(d1.get('loader_exec_offset'))
    + '）；/proc/mounts=`debugfs /ros/sys/kernel/debug debugfs ro`；provider '
    '命名空间 /proc/974/root/sys/kernel/debug/airoha-xpon-eth5/* 真值：'
    'mode=xgpon、lifecycle=wait-optical-signal、optical_signal=0、rx_8472=0x0001'
    '（-40.00 dBm 类）、pcs.signal_detected=1、phy_ready=1、onu_state=O1、'
    'onu_id=1023；串口 MD32 `los=0x01`（56.76 s）、`PON resources bound to eth5; '
    'mode=xgpon`（56.89 s）、identity 4c41420000000001；官方 ponctl status --json '
    '（冷启动 launcher 自检 + 本次实测）8/8 与 provider 同一 pon_status_json() '
    '派生的 getall 期望一致（lifecycle/optical/rx/onu/service_ready/mode/temp/'
    'volt）。provider 一次性启动 self-test 因启动早于 xpon 驱动而为空（见 failures '
    '的设计层跟进），字面客户端 getall 记 PENDING-CREDENTIALS。'
    '行 c PASS（D2，行为面）：provider 二进制 f7f550ab 为 W10-B 修复版；源码 '
    'snprintf(phy,sizeof(phy),"%s",sig)；实机分支输入成立（frontend 无 '
    'phy_ready、pcs.signal_detected=1），pon_status_json 得 phy="1"，经 '
    'pon_fill_status 的 json_bool 渲染为 0x223=`yes`（派生，无字面 %s）；'
    'provider 日志/自检无 %s；QEMU 捕获 pon-rep-populated.bin 0x223=yes。'
    '字面 getall 字段捕获 PENDING-CREDENTIALS。'
    '行 d PASS（.mem 注入实活，无崩溃）：/ros/nova/lib/console/1342177280.mem='
    '82453a9a…（131,976 B）；官方 parser（pid 1065）maps 同时映射 '
    '1073741824.mem@0x40000000 与 1342177280.mem@0x50000000（filename 十进制='
    'base 规则，子菜单记录已装载）；parser/provider 均 LD_PRELOAD=/trace.so；'
    '/ros/ram/pon-table.log 与 pon-parser-table.log 均含 `w10a-table: PRinf/HDinf '
    'patched`；串口 `Console has crashed`=0、Oops/WARN/BUG=0；官方树字节平价'
    '（主 DB/官方 ELF/webfig 不变，initrd 相对 Boot #60 仅新增该 .mem）。'
    'SW-13/TAB-15/S1 行为面 PENDING-CREDENTIALS（QEMU 参考 48 探针 0 差异、'
    'TAB 15/15）。'
    '行 e PASS（文件/服务）：/ros/home/web/webfig/roteros.info=c2106323…（116 B，'
    'unique=roteros-49b6827495d96165.jg、size=950150）、roteros-49b6827495d96165'
    '.jg.gz=fd362f85…（115,168 B）、symlink 轮换在位；管理口 HTTP 三文件 200 且'
    '响应体逐字节同哈希。WinBox Interfaces→PON 实点 USER-VISIBLE（无凭据，留给'
    '用户）。'
    '判定 PARTIAL：全部非认证行为门通过；两项挂账——字面客户端 getall/0x223 '
    '捕获需凭据（PENDING-CREDENTIALS），provider 启动早于 xpon 驱动导致一次性 '
    'self-test 为空（设计层跟进）。终态：板卡 RUNNING（Boot #61 FIT，未触发回滚），'
    '单飞锁释放，串口归档。依据：W10-B 报告 $S/pon_campaign/parser_rea_20261207.md '
    '（sha c30fce75…）。'
)

row = {
    'id': 'XG040G-PON-MENU-002',
    'path': '/interface ethernet (PON@pon1) w10sub child menu + 1342177280.mem '
            'injection + /nova/bin/pon-provider D1/D2 + WinBox Interfaces->PON',
    'action': 'Boot #61 W10-B parser/D1/D2 真机验证（xg-md-boot61-w10b.itb，'
              'RAM-only）',
    'applicability': 'Y',
    'status': row_status,
    'note': note,
    'failures': failures,
    'ops': 0,
    'time': now,
    'campaign': '726',
    'batch': batch,
    'evidence_dir': '$S/board61_menu_20261207',
}
json.dump(row, open(B + '/row_b61.json', 'w', encoding='utf-8'), indent=1,
          ensure_ascii=False)

ledger = f'''## Boot #61 — W10-B parser 修正 + D1/D2 真机验证（kernel #149，2026-12-08）

- **目的**：验证 W10-B 的三项交付在真机冷启动的行为——(1) `1342177280.mem` 子菜单（w10sub）注入加载且无崩溃、官方 CLI 面字节平价；(2) D1：init 在 loader 之前只读挂载 debugfs，provider 状态源为真值；(3) D2：`phy_ready` 不再输出字面量 `%s`；RAM-only（S-6）。**判定 PARTIAL**（全部非认证行为门成立；字面客户端 getall/0x223 捕获 PENDING-CREDENTIALS，且发现 provider 启动早于 xpon 驱动的顺序问题）。
- **镜像**：FIT `xg-md-boot61-w10b.itb` sha256 `2af4b821…ee502c` / **121,731,047 B**（kernel **#149** `5402b2ba…`/17,088,104 B；DTB `cd34284b…`/24,213 B；initrd `884100a9…`/104,616,940 B；成员：`/init`=`a1ec8a3a…`（D1）、`pon-provider`=`f7f550ab…`（D2 修复）、`1342177280.mem`=`82453a9a…`（131,976 B）、`1073741824.mem`=`77810ccc…`、`pon-launch`=`bae20198…`、`trace.so`=`7a384562…`、webfig `c2106323…`/`fd362f85…`；FIT kernel/fdt/ramdisk 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`，装载 **0x87000000**（`tftp_bytes=121731047`），banner #149；既有 FIT（boot60/phaseb-fix/boot54/boot57/phaseb-pon）逐一保留且哈希复核不变。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f…`、行 sha `d6a2c608…`，沿用 Boot #60 已证行）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 683392；预检无 stale orphan），结束释放；relay `C0 01` → `{relay_hex}`（{relay_len} B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard **PON_BOUND_OK**（provider 恰 1、bound 恰 1，360 s 增长 {watch_growth} B）；guest 主 DB `77810ccc…`、注入 `.mem` `82453a9a…`、`/init` `a1ec8a3a…`、provider `f7f550ab…`、launcher `bae20198…`、trace `7a384562…`；官方 loader/mproxy/libumsg 哈希不变；console 目录含官方+注入两个 `.mem`。
- **行 b D1 冷启动（PASS；字面 getall PENDING-CREDENTIALS）**：串口 `compat: D1 debugfs mounted ro at /ros/sys/kernel/debug` 恰 1 次且早于 `compat: exec /nova/bin/loader`（offset {d1.get('offset')} < {d1.get('loader_exec_offset')}）；`/proc/mounts`=`debugfs /ros/sys/kernel/debug debugfs ro`；provider 命名空间 `/proc/974/root/sys/kernel/debug/airoha-xpon-eth5/*` 真值：mode=xgpon、lifecycle=wait-optical-signal、optical_signal=0、rx_8472=0x0001（-40.00 dBm 类）、signal_detected=1、phy_ready=1、onu_state=O1、onu_id=1023；串口 `MD32 initialized … los=0x01`（56.76 s）、`PON resources bound to eth5; mode=xgpon`（56.89 s）、identity `4c41420000000001`；官方 `ponctl status --json`（launcher 冷启动自检 + 本次实测）与同一 `pon_status_json()` 派生的 getall 期望 **8/8 一致**。**发现**：provider 于 ≈16.0 s 启动（`/proc/974/stat` starttime=1601 jiffies），早于 xpon insmod（52.6 s）与 debugfs 文件出现（≈56.9 s），故一次性启动 self-test 为空——下一波应让 launcher 在 PON objects 就绪后再拉起 provider。字面 `/ros/ram/pon-rep.bin`（仅 GETALL 请求写出）因无 CLI/WinBox 客户端记 **PENDING-CREDENTIALS**。
- **行 c D2（PASS；字面 0x223 捕获 PENDING-CREDENTIALS）**：provider 二进制 `f7f550ab…`（W10-B 修复版）；源码 `snprintf(phy,sizeof(phy),"%s",sig)`；实机分支输入成立（frontend 无 `phy_ready`、pcs.signal_detected=1）→ `pon_status_json` phy="1" → `pon_fill_status` json_bool → getall 0x223=`yes`（派生）；provider 日志/自检无字面 `%s`；QEMU 捕获 `pon-rep-populated.bin`（`09f52576…`）0x223=yes。
- **行 d `.mem` 注入实活（PASS；行为面 PENDING-CREDENTIALS）**：`/ros/nova/lib/console/1342177280.mem`=`82453a9a…`（131,976 B）；官方 parser（pid 1065）`maps` 同时映射 `1073741824.mem@0x40000000` 与 `1342177280.mem@0x50000000`（filename 十进制=base 规则，子菜单记录已装载）；parser/provider `LD_PRELOAD=/trace.so`；`/ros/ram/pon-table.log`/`pon-parser-table.log` 均含 `w10a-table: PRinf/HDinf patched`；串口 `Console has crashed`=0、Oops/WARN/BUG=0；官方树字节平价（主 DB/官方 ELF/webfig 不变，initrd 相对 Boot #60 仅新增该 `.mem`）。SW-13/TAB-15/S1 行为面 PENDING-CREDENTIALS（QEMU 参考 48 探针 0 差异、TAB 15/15）。
- **行 e WinBox/webfig（PASS；GUI USER-VISIBLE）**：`roteros.info`=`c2106323…`（116 B，unique/size 950150 保留）、`roteros-49b6827495d96165.jg.gz`=`fd362f85…`（115,168 B）；管理口 HTTP 三文件 200 且响应体逐字节同哈希；WinBox `Interfaces→PON` 实点 USER-VISIBLE（无凭据，留给用户）。
- **台账**：`results.jsonl` 新增 `XG040G-PON-MENU-002` **PARTIAL**（batch `PON-MENU-B61`；failures=字面 getall PENDING-CREDENTIALS + provider/xpon 启动顺序发现；append-only）；本板账 Boot #61 段。
- **串口/终态**：`serial/b61-boot61.log` **{serial_size} B** sha256 `{serial_sha}`；marker `{marker_sha}`；driver 事件 `{driver_sha}`。板卡 **RUNNING**（Boot #61 FIT，未触发回滚）；单飞锁释放，串口归档。
- **证据**：`$S/board61_menu_20261207/`（`report.md`、`SHA256SUMS`、`result_b61.json`、`row_b61.json`、`00_preflight/`、`10_health/`、`20_d1/`、`40_mem/`、`50_webfig/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W10-B 依据：`$S/pon_campaign/parser_rea_20261207.md`（sha `c30fce75…`）。
'''

open(B + '/ledger_section_b61.md', 'w', encoding='utf-8').write(ledger)

report = f'''# Boot #61 — W10-B parser 修正 + D1/D2 真机验证报告（kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非认证行为门全绿）**。行 a/e 全 PASS；行 b（D1）实机冷启动挂载与真值源 PASS；行 c（D2）修复二进制与分支行为 PASS；行 d（`.mem` 注入）装载/映射/无崩溃 PASS。两项挂账：**字面客户端 getall/0x223 捕获 PENDING-CREDENTIALS**（无 RouterOS CLI/WinBox 凭据）；**provider 启动早于 xpon 驱动的顺序问题**（一次性 self-test 为空，设计层跟进）。
- 板卡终态 **RUNNING（Boot #61 FIT）**；未触发回滚。单飞锁全程持有并已释放；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot61-w10b.itb` sha256 `2af4b821eddb2cf78cc2bebafa19006adda5046615cb4c53844a8fc772ee502c` / 121,731,047 B |
| kernel | #149 `5402b2ba…8b6` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `cd34284b…144` / 24,213 B（FIT 成员提取核验） |
| initrd | `884100a9…5d60` / 104,616,940 B（8/8 关键成员逐字节核验） |
| 关键成员 | `/init`=`a1ec8a3a…`（init-d1）、`pon-provider`=`f7f550ab…`（D2 修复）、`1342177280.mem`=`82453a9a…`（131,976 B）、主 DB=`77810ccc…`、`pon-launch`=`bae20198…`、`trace.so`=`7a384562…` |
| bootargs | 瞬态 959 B 行，文件 sha `ae88032f…`、行 sha `d6a2c608…`（沿用 Boot #60 已证行；未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121731047` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `{relay_hex}`（{relay_len} B，`c1` 前缀）；断电 `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder（PID 683392）；结束释放 |

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard PON_BOUND_OK（增长 {watch_growth} B）；`.mem`/`/init`/provider/launcher/trace 哈希与 W10-B 逐字节一致；官方 ELF 不变 |
| b | D1 debugfs 冷启动 | **PASS**；字面 getall PENDING-CREDENTIALS | D1 marker 早于 loader（offset {d1.get('offset')} < {d1.get('loader_exec_offset')}）；镜像内 ro 挂载；provider 命名空间见真值（mode=xgpon/rx=-40 类/O1/phy_ready=1）；官方 ponctl 8/8 一致 |
| c | D2 `phy_ready` | **PASS**；字面 0x223 捕获 PENDING-CREDENTIALS | 修复版 `f7f550ab`；分支输入真（frontend 无 phy_ready、pcs.signal_detected=1）；派生 0x223=`yes`、无 `%s`；QEMU `pon-rep-populated.bin` 0x223=yes |
| d | `.mem` 注入实活 | **PASS**；CLI 行为面 PENDING-CREDENTIALS | 文件 `82453a9a…`；parser maps 映射 `1342177280.mem@0x50000000`；`w10a-table: PRinf/HDinf patched`；0 崩溃；官方树字节平价 |
| e | WinBox/webfig | **PASS**；GUI USER-VISIBLE | `c2106323…`/`fd362f85…`、unique/size/symlink 自洽；HTTP 200 且逐字节同哈希 |

## 3. 详细证据

### 3.1 D1（行 b）

- 串口顺序：`compat: D1 debugfs mounted ro at /ros/sys/kernel/debug`（offset {d1.get('offset')}）→ `compat: exec /nova/bin/loader`（offset {d1.get('loader_exec_offset')}）→ `creating loader`（offset {d1.get('creating_loader_offset')}）。
- 挂载：`/proc/mounts` 实测 `debugfs /ros/sys/kernel/debug debugfs ro,relatime 0 0`（镜像行为，非验证者 stopgap）。
- provider 自身命名空间（`/proc/974/root/sys/kernel/debug/airoha-xpon-eth5/*`）：mode=xgpon、lifecycle=wait-optical-signal、optical_signal=0、rx_8472=0x0001、pcs.signal_detected=1、phy_ready=1、onu_state=O1、onu_id=1023。
- 官方 `ponctl status --json`（launcher 冷启动自检 58 s + 本次实测）：mode=xgpon、identity `4c41420000000001`、lifecycle=wait-optical-signal、optical_signal=false、rx=-40.0000、phy_ready=true、onu_state=O1、service_ready=false；与同一 `pon_status_json()` 派生的 getall 期望 8/8 一致（lifecycle/optical/rx/onu/service_ready/mode/temp/volt）。
- **顺序发现**：provider 于 ≈16.0 s 启动（`/proc/974/stat` starttime=1601 jiffies @100Hz），xpon insmod 在 52.6 s、debugfs 文件 ≈56.9 s 出现——一次性启动 self-test 为空。D1 仍保证**按请求**的 getall 读取真值；下一波建议 launcher 在 PON objects 就绪后再拉起 provider。

### 3.2 D2（行 c）

- `provider_w10a.c`（sha `0d42d9ee…`）`snprintf(phy, sizeof(phy), "%s", sig)`；板上二进制 `f7f550ab…` 与 W10-B 修复件一致。
- 实机触发分支：frontend 无 `phy_ready`，pcs.signal_detected=1 → phy="1" → `pon_fill_status` json_bool → 0x223=`yes`（派生）；provider 日志/自检无字面 `%s`。
- QEMU 参考：`pon-rep-populated.bin`（`09f52576…`）顶层 0x223=yes。板上字面 getall 回复需客户端触发，记 PENDING-CREDENTIALS。

### 3.3 `.mem` 注入（行 d）

- 文件：`/ros/nova/lib/console/1342177280.mem` sha256 `82453a9a…`，131,976 B；`hexdump` 头部 M3/VA 形态正常。
- parser（`/nova/bin/parser`，pid 1065）`/proc/1065/maps`：
  - `40000000-40210000 r--p … /ros/nova/lib/console/1073741824.mem`
  - `50000000-50021000 r--p … /ros/nova/lib/console/1342177280.mem`
  （filename 十进制=VA base；子菜单记录已由官方 parser 装载）
- 表补丁/LD_PRELOAD：`/ros/ram/pon-table.log` 与 `pon-parser-table.log` 含 `w10a-table: PRinf/HDinf patched`；parser/provider `LD_PRELOAD=/trace.so`。
- 崩溃面：串口 `Console has crashed`=0；dmesg/串口 0 Oops/WARN/BUG。
- 字节平价：主 DB `77810ccc…`、官方 loader/mproxy/libumsg 不变、webfig 文件不变；initrd 相对 Boot #60 仅新增该 `.mem`（`cpio` 成员差 1）。
- CLI 行为面（SW-13/TAB-15/S1、官方 `/interface ethernet pon print`）PENDING-CREDENTIALS；QEMU W10-B 参考：48 探针 0 差异、TAB 15/15、0 crash。

### 3.4 WinBox/webfig（行 e）

- `roteros.info`=`c2106323…`（116 B，`unique: "roteros-49b6827495d96165.jg"`、`size: 950150`）、`roteros-49b6827495d96165.jg.gz`=`fd362f85…`（115,168 B）、`roteros.jg.gz →` 新名；HTTP 三文件 200 且响应体逐字节同哈希。
- WinBox `Interfaces → PON`（Line/OMCI/OAM/Status 四 tab + 新增 w10sub 子菜单面）：USER-VISIBLE 留给用户实点（无凭据）。

## 4. PENDING-CREDENTIALS（零凭据，不落盘、不猜）

`write-sect`/`/export`、字面客户端 getall（`/ros/ram/pon-rep.bin`）与 0x223 字段捕获、SW-13 40 探针、TAB 15、S1 七菜单、官方 `/interface ethernet pon` 属性面、WinBox 实点与双向同步、bridge/mesh/ovpn 官方 CLI spot。

## 5. 终态与用户可见项

- 板卡 **LEFT RUNNING**（Boot #61 FIT）；单飞锁 **FREE**；串口 `serial/b61-boot61.log` {serial_size} B sha256 `{serial_sha}`；driver 事件 sha256 `{driver_sha}`；marker `{marker_sha}`。
- **USER-VISIBLE（需用户亲自）**：WinBox 登录后打开 **Interfaces → PON**；本镜像含 `1342177280.mem` 子菜单（w10sub），官方 PON 页/属性面保持原样。`phy_ready` 在 getall/WinBox 中应为 `yes`（非 `%s`）；状态值来自 D1 镜像内 debugfs ro 挂载。
- 回滚路径（未触发）：断电 ≥32 s → TFTP 启动 Boot #60 FIT `xg-md-boot60-w10a.itb`（`09eba386…`，保留于 `/srv/tftp/xg-md/`）或 Phase B leds FIT `1d3f1030…`。

## 6. 证据索引

- `00_preflight/`（preflight_result.json、relay_identity_b61_raw.txt、w10b_initrd_members.json、fit_member_manifest.json、fit_layout_dumpimage.txt）、`10_health/`、`20_d1/`（debugfs 原始/解析、provider 命名空间、provider 日志/自检、ponctl status、provider_vs_genl_consistency.json）、`40_mem/`（注入头、parser maps、表补丁、LD_PRELOAD）、`50_webfig/`（文件与 HTTP）、`60_final/`、`serial/`、`logs/`（serial_analysis_b61.json、watch_b61.json、driver 日志）、`tools/`、`result_b61.json`、`row_b61.json`、`ledger_section_b61.md`、`SHA256SUMS`。
- W10-B 依据：`$S/pon_campaign/parser_rea_20261207.md`（sha `c30fce75…`）。

（完）
'''

open(B + '/report.md', 'w', encoding='utf-8').write(report)
print('WROTE', B + '/row_b61.json')
print('WROTE', B + '/ledger_section_b61.md')
print('WROTE', B + '/report.md')
print('STATUS', row_status, 'FAILS', len(fails), fails)
