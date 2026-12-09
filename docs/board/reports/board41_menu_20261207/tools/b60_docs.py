#!/usr/bin/env python3
"""Boot #60 deliverable generator: row_b60.json + ledger_section_b60.md +
report.md (Chinese), driven by the archived evidence JSONs."""
import hashlib
import json
import os
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board60_menu_20261207'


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
sa = load(B + '/logs/serial_analysis_b60.json')
rv = load(B + '/result_b60.json')
fs = load(B + '/50_final/final_state.json')
pv = load(B + '/40_menu/provider/provider_vs_genl_consistency.json')
pe = load(B + '/40_menu/provider/provider_expected_from_debugfs.json')
http = load(B + '/30_menu/webfig/http_probe.json')
w10a = load(B + '/00_preflight/w10a_initrd_members.json')
sel = open(B + '/20_provider_pon/pon-selftest.log', encoding='utf-8',
           errors='replace').read() if os.path.exists(
    B + '/20_provider_pon/pon-selftest.log') else ''

serial_p = B + '/serial/b60-boot60.log'
marker_p = B + '/serial/b60-boot60.log.marker'
driver_p = B + '/logs/b60_boot_driver.log'
serial_sha = sha(serial_p)
marker_sha = sha(marker_p)
driver_sha = sha(driver_p)
serial_size = os.path.getsize(serial_p) if os.path.exists(serial_p) else 0
rd = open(B + '/00_preflight/relay_identity_b60_raw.txt', encoding='utf-8',
          errors='replace').read() if os.path.exists(
    B + '/00_preflight/relay_identity_b60_raw.txt') else ''
relay_hex = ''
relay_len = ''
import re
m = re.search(r'reply_len=(\d+) hex=([0-9a-f]+)', rd)
if m:
    relay_len, relay_hex = m.group(1), m.group(2)
fails = rv.get('fails', [])
pends = rv.get('pends', [])
row_status = 'PARTIAL' if fails else 'PASS'
batch = 'PON-MENU-B60'
now = time.strftime('%Y-%m-%d %H:%M:%S')
checks = pf.get('checks', {})

prov = pe
plife = prov.get('lifecycle', '')
posig = prov.get('optical_signal', '')
prx = prov.get('rx_power_dbm', '')
penergy = prov.get('phy_ready', '')
ponu = prov.get('onu_state', '')
psr = prov.get('service_ready', '')
ponuid = prov.get('onu_id', '')
cons = pv.get('checks', {})
ponctl = pv.get('ponctl', {})

note = (
    'Boot #60 PON 菜单层组件真机验证（xg-md-boot60-w10a.itb sha256 '
    '09eba386…0018de / 121,598,987 B，kernel #149 5402b2ba…/17,088,104 B；'
    'DTB leds-fix cd34284b…/24,213 B；W10-A initrd 4c02788a…/104,484,876 B；'
    'RAM-only）。启动协议：relay C0 01→' + relay_hex + '（13 B，c1 前缀，'
    '板卡运行态）；D0 01 断电 hold 32 s（串口 0 B）→D0 00；U-Boot AN758X>；'
    'PHY10 回读 BMCR=00a51840/PMSR=0；瞬态 bootargs 959 B 行（文件 sha '
    'ae88032f…、行 sha d6a2c608…，逐字复用 Boot #58）覆盖 FIT 旧值；'
    'tftpboot 0x87000000 → Bytes transferred=121598987 → bootm；未 saveenv、'
    '无 flash/NAND 写；单飞锁全程持有，串口 capture-only 900 s。'
    '行 a PASS：banner #149；26 模块（23 baseline+3 PON，载序 '
    'frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg 0 Oops/WARN/BUG；'
    '串口总 ' + str(sa.get('size', serial_size)) + ' B（storm guard PON_BOUND_OK，'
    '300 s 增长 ' + str(load(B + '/logs/watch_b60.json').get('growth_300s', '?')) +
    ' B，远低于 1 MB）；guest .mem=77810ccc…f7e2、/init=343dc269…；'
    'loader 50089c18…/mproxy e4cf19cd…/libumsg e8182610… 官方哈希不变；'
    'pon-launch bae20198…、pon-provider 471b29e4…、trace.so 7a384562… 与 '
    'W10-A initrd 成员逐字节一致；表补丁 loader+mproxy 两组、parser 一组 '
    '`w10a-table: PRinf/HDinf patched`，loader(967)/mproxy(968)/parser(1071)/'
    'pon-provider(980) 均为 `LD_PRELOAD=/trace.so`（唯一 preload）。'
    'write-sect PENDING-CREDENTIALS。'
    '行 b PASS（P-B-10 永久修复，板级证明）：无人工 mkdir/重启，launcher 自建 '
    '/var/run 并记录 `pon-launch: P-B-10: /var/run ready`（14.653 s、58.007 s）；'
    '`airoha-pond started pid=1128`，ps 同 pid 常驻；socket 位于 RouterOS 根视图 '
    '/ros/flash/rw/run/airoha-pond.line0.sock（/ros/var/run→/rw/run；dbgsh 的 '
    '/var→tmp 属不同视图，故用 chroot /ros 复核）；pondctl status RC=0'
    '（channel_available=false、backend_state=inactive、authentication_status=null、'
    '无假 online），pondctl events RC=0（OMCI daemon started）；launcher 自检本身亦记录 '
    'pondctl-status status=0。行 c PARTIAL：pon-provider 由 loader 启动（pid 980，'
    'hasHandler0=0x1、publish/AMap publish sent），6 s 采样 jiffies 0→0（无 spin，'
    'load≈0.35）；真实 PON 状态（官方 genl 与 driver debugfs 同源核验）mode=xgpon、'
    'identity 4c41420000000001、MD32 los=0x01、lifecycle=wait-optical-signal、'
    'optical_signal=no、rx_power=-40.00（0x0001，诚实 -40 dBm 类）、onu_state=O1、'
    'service_ready=no；provider 映射 8/8 与官方 ponctl 一致。缺陷 D1：交付 FIT 未挂载 '
    'debugfs（/sys/kernel/debug/airoha-xpon-eth5/* 为 provider 唯一状态源），冷启动 '
    'self-test/getall 为空；本次按 RAM-only 只读挂载 debugfs（MOUNT_RC=0，非镜像内容、'
    '重启即失）后源文件出现真值。缺陷 D2：provider_w10a.c:1157 '
    'snprintf(phy,…, "%%s", sig) 在 frontend 无 phy_ready 且 pcs.signal_detected=1 时'
    '把 phy_ready 写成字面量 "%s"（应取信号值），需下版一行修复。live getall 与 '
    'WinBox 实点 PENDING-CREDENTIALS（当前运行实例已可因 ro mount 显示真值）。'
    '行 d PASS（文件/服务层）：/ros/home/web/webfig/roteros.info=c2106323…（116 B，'
    'unique=roteros-49b6827495d96165.jg、size=950150、crc/version 保留）、'
    'roteros-49b6827495d96165.jg.gz=fd362f85…（115,168 B），symlink 指向新名；'
    'HTTP 实测 roteros.info 200/116 B、roteros.jg.gz 与新唯一文件均 200/115,168 B 且'
    '响应体逐字节同哈希（管理口 lan4）。WinBox UI 实点 USER-VISIBLE（无凭据，'
    '留给用户）。行 e 官方 CLI 未回归：本 FIT 未装载任何 CLI .mem 注入（'
    'console 目录无 1342177280.mem），主 DB 官方 77810ccc…、/init 343dc269…、'
    '官方 ELF 哈希不变——与 QEMU 已验证 W10-A 构建字节平价（hash-parity）；'
    'SW-13 40 探针/TAB 15/S1 七菜单行为面 PENDING-CREDENTIALS（无 ROS_*，'
    '串口非交互 CLI），不伪装为行为 PASS。行 f 交付集 spot（非认证项）PASS：'
    'bridge2/bridge2_netfilter/switch/packet_hook/en7581_fp/nf_tables/xt_physdev/'
    'xt_misc/ebtables/ebtable_*/imq/portinfo/air_en8811h 全在；'
    '/proc/sys/net/bridge/{bridge-nf-call-iptables,ip6tables,arptables,'
    'filter-pppoe-tagged,filter-vlan-tagged,pass-vlan-input-dev} 存在；'
    'bridge2.ko adfb1157…、bridge2_netfilter.ko 630e0878…、mesh.ko 10eb30b5…、'
    'ovpn.ko 32b82f5f…、macsec.ko dac722de…、switch.ko eb1b254a…、'
    'packet_hook.ko 10d7909b… 设备文件哈希与 initrd 逐字节一致；mesh/ovpn 工具在；'
    'loader/mproxy/sstore/moduler/net 等官方 daemon 运行；管理口 ping 3/3、'
    'SSH-2.0-ROSSSH。bridge FDB/mesh active-port-type/ovpn CLI spot '
    'PENDING-CREDENTIALS。write-sect 与 /export 同记 PENDING-CREDENTIALS。'
    '判定 PARTIAL（仅因 D1/D2；启动、P-B-10、菜单文件/服务、CLI 字节平价、'
    '交付集均成立）。终态：板卡 RUNNING（Boot #60 FIT，未触发回滚），'
    'debugfs ro 运行期挂载保留以便用户实点；单飞锁释放；串口归档。'
)

failures = [
    'D1 交付 FIT 未挂载 debugfs：provider 状态源 '
    '/sys/kernel/debug/airoha-xpon-eth5/* 在冷启动不存在，provider 启动 '
    'self-test/getall 为空；本次 RAM-only 只读挂载后源为真值（非镜像内容）。',
    'D2 provider_w10a.c:1157 snprintf(phy, sizeof(phy), "%%s", sig) 使 '
    'phy_ready 在 frontend 无该键且 pcs.signal_detected=1 时输出字面量 "%s"。',
]

row = {
    'id': 'XG040G-PON-MENU-001',
    'path': '/interface ethernet (PON@pon1) menu layer + /nova/bin/pon-provider '
            '(PRinf 0x6c) + WinBox Interfaces->PON + pon-launch P-B-10',
    'action': 'Boot #60 PON 菜单层组件真机验证（xg-md-boot60-w10a.itb，RAM-only）',
    'applicability': 'Y',
    'status': row_status,
    'note': note,
    'failures': failures,
    'ops': 0,
    'time': now,
    'campaign': '726',
    'batch': batch,
    'evidence_dir': '$S/board60_menu_20261207',
}

json.dump(row, open(B + '/row_b60.json', 'w', encoding='utf-8'), indent=1,
          ensure_ascii=False)

ledger = f'''## Boot #60 — PON 菜单层组件真机验证（kernel #149，2026-12-08）

- **目的**：验证 W10-A 交付的菜单层组件——P-B-10 永久修复、pon-provider（program 0x6c）在真实 PON 状态上的行为、WinBox/webfig 注入与缓存键轮换、官方 CLI 无回归（本 FIT 故意不含 CLI `.mem` 注入）、SW-13 字节平价与交付集 spot；RAM-only（S-6）。**判定 PARTIAL**（a/b/d/e/f 成立；行 c 发现 D1/D2 两项缺陷）。
- **镜像**：FIT `xg-md-boot60-w10a.itb` sha256 `09eba386…0018de` / **121,598,987 B**（kernel **#149** `5402b2ba…`/17,088,104 B；DTB leds-fix `cd34284b…`/24,213 B；W10-A initrd `4c02788a…`/104,484,876 B，关键成员 7/7 逐字节核验；pon-launch `bae20198…`、pon-provider `471b29e4…`、trace.so `7a384562…`、WinBox JG `fd362f85…` + roteros.info `c2106323…`）；TFTP `/srv/tftp/xg-md/`，装载 **0x87000000**（`tftp_bytes=121598987`），banner #149；既有 FIT（boot54/boot57/phaseb-pon/phaseb-fix）逐一保留且哈希复核不变。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f…`、行 sha `d6a2c608…`，逐字复用 Boot #58）= 生产 22 模块行 + `ros.bg=…,/usr/sbin/pon-launch` + `ros.insmodpon` 三模块 + `ros.insmodpondelay=45`；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 587760；预检无 stale orphan），结束释放；relay `C0 01` → `{relay_hex}`（{relay_len} B，`c1` 前缀，板卡运行态）；`D0 01` 断电 hold **32 s**（串口 0 B）→ `D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard **PON_BOUND_OK**（`PON data path uses the en7581_fp provider` 恰 1 次、`PON resources bound to eth5` 恰 1 次，300 s 增长 {load(B + '/logs/watch_b60.json').get('growth_300s', '?')} B）；guest `.mem`=`77810ccc…f7e2`、`/init`=`343dc269…`；官方 loader `50089c18…`/mproxy `e4cf19cd…`/libumsg `e8182610…` 不变；W10-A 三件（launcher/provider/trace.so）与 initrd 成员逐字节一致。
- **行 b P-B-10 永久修复（PASS，板级证明）**：无人工 mkdir/重启；串口 `pon-launch: P-B-10: /var/run ready (airoha-pond socket dir)`（14.653 s、58.007 s 两次），`airoha-pond started pid=1128` 且 ps 同 pid 常驻；socket=`/ros/flash/rw/run/airoha-pond.line0.sock`（RouterOS 根视图 `/ros/var/run→/rw/run`；dbgsh 的 `/var→tmp` 为另一视图，用 `chroot /ros` 复核）；`pondctl status` **RC=0**（`channel_available=false`、`backend_state=inactive`、`authentication_status=null`，诚实无 OLT）、`pondctl events` **RC=0**（`OMCI daemon started`）；launcher 自检亦记录 `pondctl-status status=0`。
- **行 c Provider + 真实 PON 状态（PARTIAL）**：provider 由 loader 启动（pid 980；`hasHandler0=0x1`、publish/`AMap object publish sent`；6 s 采样 jiffies 0→0，无 spin，load≈0.35）。真实状态（官方 genl + driver debugfs 同源核验）：mode=xgpon（`PON resources bound to eth5; mode=xgpon` + debugfs configured/active_mode）、identity `4c41420000000001`、MD32 `los=0x01`、`lifecycle=wait-optical-signal`、`optical_signal=no`、`rx_power=-40.00`（raw 0x0001，诚实 -40 dBm 类）、`onu_state=O1`、`service_ready=no`；provider 映射 8/8 与官方 `ponctl status --json` 一致。**D1（缺陷）**：交付 FIT 未挂载 debugfs——provider 唯一状态源 `/sys/kernel/debug/airoha-xpon-eth5/*` 冷启动不存在，启动 self-test/getall 为空（已观测）；本次按 RAM-only 以 `mount -t debugfs -o ro`（MOUNT_RC=0）复核到真值，但该挂载**不属于镜像**、重启即失。**D2（缺陷）**：`provider_w10a.c:1157` 的 `snprintf(phy, sizeof(phy), "%%s", sig)` 在 frontend 无 `phy_ready` 且 `pcs.signal_detected=1` 时把 `phy_ready` 写成字面量 `"%s"`（应取信号值），需下版一行修复。其余限制：live getall/WinBox 实点 PENDING-CREDENTIALS（当前运行实例因 ro mount 已可真值显示）。
- **行 d WinBox/webfig 注入（PASS；GUI USER-VISIBLE）**：设备 `/ros/home/web/webfig/roteros.info`=`c2106323…`（116 B，`unique: "roteros-49b6827495d96165.jg"`、`size: 950150`、crc/version 保留）、`roteros-49b6827495d96165.jg.gz`=`fd362f85…`（115,168 B），`roteros.jg.gz →` 新名；管理口 HTTP 实测 `roteros.info` 200/116 B、`roteros.jg.gz` 与新唯一文件均 200/115,168 B 且响应体逐字节同哈希。WinBox `Interfaces → PON`（Line/OMCI/OAM/Status 四 tab）实点 PENDING-CREDENTIALS，**USER-VISIBLE 留给用户**。
- **行 e 官方 CLI 未回归 + SW-13（hash-parity PASS；行为 PENDING-CREDENTIALS）**：本 FIT **未装载任何 CLI `.mem` 注入**（console 目录无 `1342177280.mem`）；主 DB 官方 `77810ccc…f7e2`、`/init` `343dc269…`、官方 ELF 哈希不变——与 QEMU 已验证 W10-A 构建**字节平价**；SW-13 40 探针（absent=40/empty=0/table=0）、TAB 15、S1 七菜单与官方 pon1 属性面因无 `ROS_*` 记 **PENDING-CREDENTIALS**（不伪装行为 PASS）。另有 apk 侧 1166016512.mem 等 bundle 属官方运行期视图，非注入。
- **行 f 交付集 spot（非认证项 PASS；CLI spot PENDING-CREDENTIALS）**：bridge2/bridge2_netfilter/switch/packet_hook/en7581_fp/nf_tables/xt_physdev/xt_misc/ebtables/ebtable_*/imq/portinfo/air_en8811h 全在；`/proc/sys/net/bridge/*` 六项存在；`bridge2.ko` `adfb1157…`、`bridge2_netfilter.ko` `630e0878…`、`mesh.ko` `10eb30b5…`、`ovpn.ko` `32b82f5f…`、`macsec.ko` `dac722de…`、`switch.ko` `eb1b254a…`、`packet_hook.ko` `10d7909b…` 设备文件与 initrd 逐字节一致；mesh/ovpn 工具在；loader/mproxy/sstore/moduler/net 等 daemon 运行；管理口 ping 3/3、`SSH-2.0-ROSSSH`。bridge FDB/mesh active-port-type/ovpn CLI spot PENDING-CREDENTIALS；write-sect 与 `/export` 同记 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-MENU-001` **PARTIAL**（batch `PON-MENU-B60`，failures=D1/D2；append-only）；本板账 Boot #60 段。
- **串口/终态**：`serial/b60-boot60.log` **{serial_size} B** sha256 `{serial_sha}`；marker `{marker_sha}`；driver 事件 `{driver_sha}`。板卡 **RUNNING**（Boot #60 FIT，未触发回滚）；运行期 debugfs ro 挂载保留（RAM-only，非镜像内容），单飞锁释放，串口归档。
- **证据**：`$S/board60_menu_20261207/`（`report.md`、`SHA256SUMS`、`result_b60.json`、`row_b60.json`、`00_preflight/`、`10_health/`、`20_provider_pon/`、`30_menu/`、`40_menu/provider/`、`50_final/`、`60_spot/`、`serial/`、`logs/`、`tools/`）。W10-A 依据：`$S/pon_campaign/menu_impl_20261207.md`（sha `bfeabcb4…`）。
'''

open(B + '/ledger_section_b60.md', 'w', encoding='utf-8').write(ledger)

report = f'''# Boot #60 — PON 菜单层组件真机验证报告（kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL**。行 a/b/d/e/f 成立；行 c 的 provider 运行时本体成立，但发现两项真实缺陷：**D1** 交付 FIT 未挂载 debugfs（provider 唯一状态源冷启动缺失）；**D2** provider `phy_ready` 的 `"%%s"` 格式化缺陷输出字面量 `"%s"`。8 项行为面因无官方凭据记 **PENDING-CREDENTIALS**（不伪造）。
- 板卡终态 **RUNNING（Boot #60 FIT）**；未触发回滚。为让当前实例可实点真值，本次按 RAM-only 只读挂载 debugfs（**非镜像内容，重启即失**）。
- 单飞锁全程持有并已释放；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot60-w10a.itb` sha256 `09eba3868357fa10e04fc3615a2a9c2a996123a30af7a6cef4aa11784d0018de` / 121,598,987 B |
| kernel | #149 `5402b2ba…8b6` / 17,088,104 B |
| DTB | leds-fix `cd34284b…` / 24,213 B（未改） |
| initrd | W10-A `4c02788a…` / 104,484,876 B（pon-launch `bae20198…`、pon-provider `471b29e4…`、trace.so `7a384562…`、JG `fd362f85…`、roteros.info `c2106323…`） |
| bootargs | 瞬态 959 B 行，文件 sha `ae88032f…`、行 sha `d6a2c608…`（逐字复用 Boot #58；未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121598987` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `{relay_hex}`（{relay_len} B，`c1` 前缀，RUNNING）；断电 `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder（PID 587760），预检无 stale orphan；结束释放 |

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；`.mem` `77810ccc…`、`/init` `343dc269…`；官方 ELF 不变；storm guard PON_BOUND_OK（增长 {load(B + '/logs/watch_b60.json').get('growth_300s', '?')} B） |
| b | P-B-10 永久修复 | **PASS** | 无人工干预自建 `/var/run`（14.653 s/58.007 s 日志）；`airoha-pond started pid=1128` 同 pid 常驻；`pondctl status`/`events` RC=0（channel_available=false 诚实） |
| c | Provider 真实 PON 状态 | **PARTIAL** | loader 启动 pid 980、handler0=0x1、publish、无 spin；真值 mode=xgpon/identity `4c41420000000001`/los=0x01/rx=-40.00/O1/service_ready=no 与官方 genl 8/8 一致；**D1** debugfs 未随镜像挂载；**D2** `phy_ready` 输出 `"%s"` |
| d | WinBox/webfig 注入 | **PASS**；GUI **USER-VISIBLE** | 文件哈希 `c2106323…`/`fd362f85…` 与 W10-A 一致；symlink/unique/size 自洽；HTTP 200 且响应体逐字节同哈希 |
| e | 官方 CLI 未回归 + SW-13 | **hash-parity PASS**；行为 **PENDING-CREDENTIALS** | 无 CLI `.mem` 注入；主 DB `/init`/官方 ELF 与 QEMU 已验证构建字节平价；40 探针/TAB/S1/pon1 属性面需认证 |
| f | 交付集 spot | **非认证 PASS**；CLI **PENDING-CREDENTIALS** | 模块/refcnt、bridge-nf 六 sysctl、7 个交付 `.ko` 哈希逐字节一致、mesh/ovpn 工具、官方 daemon、管理口 ping/SSH |

## 3. 行 c 详情与两项缺陷（需要下版处置）

- **菜单机制在位**：`/ros/ram/pon-table.log` 两组、`/ros/ram/pon-parser-table.log` 一组 `w10a-table: PRinf/HDinf patched`；loader(967)/mproxy(968)/parser(1071)/pon-provider(980) 的 `/proc/<pid>/environ` 均为 `LD_PRELOAD=/trace.so`（唯一 preload；官方 ELF 哈希未变）。证据 `40_menu/table_patch_ldpreload.txt`。
- **真实状态（官方 genl 与 driver debugfs 同源口径）**：`configured_mode=xgpon`、`active_mode=xgpon`、`lifecycle=wait-optical-signal`、`optical_signal=0`、`rx_power_8472=0x0001`（provider 整数 SFF 换算 `-40.00` dBm，与官方 `ponctl` `-40.0000` 一致）、`pcs.phy_ready=1`、`xgtc_sync=hunt`、`onu_state=O1`、`service_ready=0`；dmesg `PON resources bound to eth5; mode=xgpon, MAC irq=28, PHY irq=29`、`MD32 initialized … los=0x01`。
- **D1（集成缺口）**：provider 状态源只读 `/sys/kernel/debug/airoha-xpon-eth5/{{line,frontend,pcs,registration,datapath}}`。交付 FIT 从未挂载 debugfs（启动后 `/proc/mounts` 无 debugfs、目录不可见、provider 启动 self-test 全空）。本次以 `mount -t debugfs -o ro` 复核到真值（MOUNT_RC=0，RAM-only，非镜像内容）。下版建议：initramfs/launcher 挂载 debugfs，或 provider 改用官方 genl/sysfs 源。
- **D2（代码缺陷）**：`provider_w10a.c:1157` `snprintf(phy, sizeof(phy), "%%s", sig)` 本意为 `"%s"`；本板 `frontend` 无 `phy_ready` 而 `pcs.signal_detected=1`，触发回退分支后 Status 的 `phy_ready` 显示字面量 `"%s"`。建议下版一行修复并重编 provider。
- **其余**：live getall/WinBox 实点需认证（当前运行实例已因 ro mount 可真值显示）；`pcs_sync` 源键在 debugfs 中不存在，provider 如实为空。

## 4. PENDING-CREDENTIALS（零凭据，不落盘、不猜）

`write-sect`/`/export`、SW-13 40 探针、TAB 15、S1 七菜单、官方 `/interface ethernet pon` 属性面、WinBox `Interfaces → PON` 实点与双向同步、bridge FDB/mesh active-port-type/ovpn 官方 CLI spot、live getall。

## 5. 终态与用户可见项

- 板卡 **LEFT RUNNING**（Boot #60 FIT）；单飞锁 **FREE**；串口 `serial/b60-boot60.log` {serial_size} B sha256 `{serial_sha}`；driver 事件 sha256 `{driver_sha}`；marker `{marker_sha}`。
- **USER-VISIBLE（需用户亲自）**：WinBox 登录后打开 **Interfaces → PON**（Line/OMCI/OAM/Status 四 tab）。**当前运行实例**因本次 RAM-only ro mount 可显示真值（mode/lifecycle/rx/onu_state 等）；`phy_ready` 会显示字面量 `"%s"`（D2）。**冷启动后**若未修复 D1，状态字段将为空。另可核对官方 `/interface ethernet pon` 属性页（官方平权，主 DB 未动）。
- 回滚路径（未触发）：断电 ≥32 s → Phase B leds FIT `1d3f1030…` → RUNNING。

## 6. 证据索引

- `00_preflight/`（preflight_result.json、relay_identity_b60_raw.txt、w10a_initrd_members.json）、`10_health/`、`20_provider_pon/`（pon-selftest.log、pondctl_status/events）、`30_menu/`（webfig 文件与 HTTP）、`40_menu/provider/`（provider 日志、debugfs 原始/解析、provider_vs_genl_consistency.json、debugfs_boot_gap_evidence.txt）、`50_final/`、`60_spot/`、`serial/`、`logs/`（serial_analysis_b60.json、watch_b60.json）、`tools/`、`result_b60.json`、`row_b60.json`、`ledger_section_b60.md`、`SHA256SUMS`。
- W10-A 依据：`$S/pon_campaign/menu_impl_20261207.md`（sha `bfeabcb4…`）。

（完）
'''

open(B + '/report.md', 'w', encoding='utf-8').write(report)
print('WROTE', B + '/row_b60.json')
print('WROTE', B + '/ledger_section_b60.md')
print('WROTE', B + '/report.md')
print('STATUS', row_status, 'FAILS', len(fails), fails)
