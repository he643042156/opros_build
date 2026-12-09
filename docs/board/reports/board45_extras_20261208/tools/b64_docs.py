#!/usr/bin/env python3
"""Boot #64 deliverables: row JSON, results.jsonl append (append-only),
board ledger append, Chinese report, ledger notes."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board64_extras_20261208'
R = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/'
          'BOARD_BOOT_LEDGER.md')
REPORT = S + '/pon_campaign/extra_fields_20261207.md'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return {}


pre = load(B + '/00_preflight/preflight_result.json')
val = load(B + '/result_b64.json')
fin = load(B + '/60_final/final_state.json')
sa = load(B + '/logs/serial_analysis_b64.json')
lockrel = load(B + '/60_final/lock_release.txt')

fit_sha = 'e57a8f0f84b8e26318284904fc478e6831483e3890b731399af10102c8dd51fb'
fit_size = 121674275
kernel_sha = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
dtb_sha = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
initrd_sha = 'c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393'
qemu_sha = '9504c46c7bbc0350ed73910c910f5d6c7885324f0dc2a979f0a12fb73b3124ed'
initrd63_sha = '7872fb02553ad8bc3e28b81844a9105ff2294308429b6fabffde0e089cbfe4fa'
mem_sha = '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2'
extra_sha = 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5'
prov_sha = '3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c'
prov63_sha = '3e4d075fbd629c999fff69ceb9a0324c6e005aa77a8b6db567c5ad8d094e507e'
ba_sha = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
ba_line_sha = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
w11a_sha = 'c62f6a7f0496e3f53f5841c5d5b9a5b69a3f0fcc90f631bf09c8a6e0ef80f328'

serial_size = sa.get('size', 0)
serial_sha = sa.get('sha256', '')
marker = B + '/serial/b64-boot64.log.marker'
marker_sha = sha(marker) if os.path.exists(marker) else ''
crash = sa.get('crash_patterns', {})
cpio = pre.get('cpio_member_counts', {})
delta = pre.get('boot63_to_boot64_delta', {})
parity = pre.get('initrd_qemu_parity', {})
relay = sa.get('relay', {})
poff = sa.get('power_off', {})
prov_state = val.get('provider_state', {})
dbgfs = val.get('debugfs', {})
line = dbgfs.get('line', {})
reg = dbgfs.get('registration', {})
pcs = dbgfs.get('pcs', {})
sysfs = val.get('sysfs', {})
rows = val.get('rows', {})

maps_txt = ''
p = B + '/40_cli_parity/parser_maps_mems.txt'
if os.path.exists(p):
    maps_txt = open(p, encoding='utf-8', errors='replace').read()
extra_map = ''
for l in maps_txt.split('\n'):
    if '1342177280.mem' in l:
        extra_map = l.strip()
        break
pon_conf_txt = ''
p = B + '/20_provider/pon_conf_runtime.txt'
if os.path.exists(p):
    pon_conf_txt = open(p, encoding='utf-8', errors='replace').read().split('---')[0]
pon_conf_keys = [l.strip() for l in pon_conf_txt.split('\n')
                 if l.strip().startswith('option ')]


def row_ok(r, k):
    v = rows.get(r, {}).get(k, {})
    return v.get('ok')


def detail(r, k):
    return rows.get(r, {}).get(k, {}).get('detail', '')


fails = []
pends = []
for r, checks in rows.items():
    for k, v in checks.items():
        if v.get('ok') is False:
            fails.append('%s.%s' % (r, k))
        elif v.get('ok') is None:
            pends.append('%s.%s' % (r, k))
print('validate fails:', fails)

# ---------- results.jsonl row ----------
rowd = {
    'id': 'XG040G-PON-EXTRAS-001',
    'path': '/interface ethernet pon config (official sub-menu attachment '
            'form; 9 config + 30 status fields)',
    'action': 'Boot #64 W11-A ponwrt 额外字段包真机验证（xg-md-boot64-w11a-w10d.itb；'
              '官方机制 config 子菜单 39 字段 + provider fix3；RAM-only）',
    'applicability': 'Y',
    'status': 'PARTIAL',
    'note': (
        'Boot #64 W11-A 额外字段包真机验证（FIT %s / %d B；kernel #149 %s/'
        '17,088,104 B；DTB %s/24,213 B；initrd %s/104,560,156 B；TFTP Bytes '
        'transferred=%d；banner #149；RAM-only，未 saveenv、无 flash/NAND 写；'
        '依据 W11-A 报告 %s sha %s）。预检 0 FAIL：FIT/initrd 关键成员 15/15、'
        'bootargs、既有 FIT（boot63/boot62/boot61/boot60/phaseb-fix/boot54/'
        'boot57/phaseb-pon）保留全部 PASS；Boot #63→#64 全树逐成员对比仅新增 '
        'ros/nova/lib/console/1342177280.mem（%s，135,027 B）与替换 '
        'ros/nova/bin/pon-provider（%s→%s），其余全部逐字节相同（cpio 成员 %s→%s，'
        '差 +1）；生产 initrd 与 QEMU 已验证 initrd %s 逐成员对比仅 portinfo.ko '
        '一处差异（板级 eth5 %s vs QEMU 通用版本），QEMU 39 字段 set/回读/UCI '
        '物化证据按 hash-parity 适用。启动协议：单飞锁外部 flock holder 全程持有'
        '（预检 LOCK_FREE→held，结束释放且 FREE），relay C0 01→%s（13 B，c1 前缀）；'
        'D0 01 断电 %s s（串口 %s B）→D0 00；U-Boot AN758X>；PHY10 回读门；瞬态 '
        'bootargs 960 B 文件 sha %s、959 B 行 sha %s（沿用 Boot #61 已证行，未 '
        'saveenv）；串口 capture-only 900 s。行 a 启动健康 PASS：banner #149；26 '
        '模块（23 baseline+3 PON，载序 frontend-core→en7572→xpon）；串口/dmesg 0 '
        'Oops/WARN/BUG；storm guard provider 行=1、resources bound=1，串口 %d B'
        '（<1 MB）；guest 主 DB %s、新增包 %s（/ros/nova/lib/console/1342177280.mem，'
        '135,027 B）、provider %s、/init a1ec8a3a…、omcimain e53e2624…、launcher '
        'bae20198…、trace 7a384562…、portinfo ed8b6625…、net fc7ab1e5…、parser '
        '7d5843e0…、loader/mproxy/libumsg 全部与 manifest 一致；官方 webfig 三件套'
        '（info 75dd8dae…/JG 95d80d1f…/symlink）在，自制 JG 缺席；write-sect '
        'PENDING-CREDENTIALS。行 b 包挂载 PASS：parser 进程 maps 恰 9 个 .mem 映射，'
        '新增行 `%s`（base 0x50000000，官方 mmap MAP_FIXED 规则），官方主 DB 仍映射 '
        '0x40000000 与 7 个官方 bundle；挂载后 0 crash；主 DB/net/parser 哈希不变，'
        '官方 PON 数据完整。行 c extras 状态 PASS（非凭据真值面）：provider '
        '「PON objects present after 45s (timer); state acquire」且 state 已填充；'
        '运行时 /ros/ram/pon.conf 在、provider 读取之（mode=xgpon/serial='
        '4C41420000000001）；debugfs line configured_mode=active_mode=xgpon（mode '
        'sink 可读）、frontend/pcs/registration/datapath 可读；sysfs '
        'eth5/xpon/{serial_number,registration_id,service_ready,data_path} 可读；'
        '无 OLT 诚实态 lifecycle=wait-optical-signal、optical=0、service_ready=0、'
        'data_path=0、onu_state=%s、ploamd_rx/xgem_rx/upstream_bursts_tx=0，10 s '
        '双采样计数不增长，不伪造 online；set→/ram/pon.conf UCI 物化路径 '
        'PENDING-CREDENTIALS（QEMU 证据：provider 日志 set fields=0x9 + apply '
        '(direct driver)，pon.conf-final sha a2e71785…；board 侧无 CLI set，provider '
        '日志无 set fields= 行，运行时 conf 为启动种子基线）。行 d 官方基线 PASS：'
        'net/parser/主 DB/launcher/omcimain/trace 哈希与 Boot #63 逐字节相同；官方 '
        'PON 对象仍发布、45 s 状态获取同形；官方 PON CLI 字面行 PENDING-'
        'CREDENTIALS。行 e 扩展 CLI 行 PENDING-CREDENTIALS：/interface ethernet '
        'pon config print/detail/value-list/set/回读/非法值拒绝与官方 '
        'print/set/monitor 均需 CLI 认证；QEMU 证据引用已逐哈希核验（extras_brief '
        'dae3d7fa…、extras_detail 1ea1850a…、extras_vlist f4da84f2…、'
        'extras_validation fd0eed8f…、official_cli 5d970637…），hash-parity 基础为'
        '生产/QEMU initrd 仅 portinfo.ko 差异。行 f SW-13 hash-parity + dbgsh 可及'
        '部分 PASS：QEMU SW-13/TAB 引用 sw13_console_raw d325ba1c…、tab2 28a3f747…、'
        'p1-console 4d769435… 哈希核验；板上 parser/loader/net 存活、parser 映射'
        '官方+新增 mem、串口/provider 无 Console has crashed、dmesg 0 crash；板上 '
        'TAB-15/S1 字面行为 PENDING-CREDENTIALS。行 g 本行 + 板账 Boot #64。行 h '
        '终态 RUNNING（Boot #64 FIT）、单飞锁 FREE（holder pid %s kill 后 flock '
        '探测 %s）、串口 %d B sha %s 归档。失败项仅：CLI/TAB/S1 凭据项 '
        'PENDING-CREDENTIALS（无 ROS_*，不落盘、不猜、不暴破）；set→UCI 物化与 '
        '39 字段 CLI 渲染未在板上执行（QEMU 已证）；无 OLT 使状态字段诚实空/0、'
        'OMCI/T-CONT/GEM 协议态无法产生。'
        % (fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, fit_size,
           w11a_sha, fit_sha,
           extra_sha, prov63_sha, prov_sha,
           cpio.get('boot63_base', '?'), cpio.get('boot64_prod', '?'),
           qemu_sha, 'ed8b6625…',
           relay.get('hex', '?'), poff.get('hold_s', '?'),
           poff.get('console_bytes_during_off', '?'),
           ba_sha, ba_line_sha, serial_size,
           mem_sha, extra_sha, prov_sha,
           extra_map or '50000000-... r--p 00000000 ... 1342177280.mem',
           reg.get('onu_state', '?'),
           lockrel.get('holder_pid', '?'), lockrel.get('probe', '?'),
           serial_size, serial_sha)),
    'failures': [
        'CLI/TAB/S1 凭据项 PENDING-CREDENTIALS：无 ROS_USER/ROS_PASSWORD/'
        'SSHPASS（不落盘、不猜、不暴破）；/interface ethernet pon config '
        'print/detail/value-list/set/回读/非法值拒绝、官方 print/set/monitor、'
        'write-sect、SW-13 板上复跑未执行，以 hash-parity + QEMU 证据如实标注。',
        'set→UCI 物化板上未触发：provider 的 cmd 0xfe0003 set 路径需官方 CLI；'
        'dbgsh 无 provider 消息注入通道（provider 只经 loader/nv 消息总线收命令，'
        '无文件/FIFO/套接字输入；/ram/pon-req.bin|pon-rep.bin 是 provider 写的'
        '调试转储且此处不存在），故无 CLI 凭据时不能脚本化 set。板上 /ros/ram/'
        'pon.conf 保持启动种子基线（mode=xgpon/serial=4C41420000000001），'
        'provider 日志无 set fields= 行；QEMU W11-A 已证 set fields=0x9 + '
        'apply (direct driver) 与 9 配置物化。',
        '无 OLT 环境限制：状态字段诚实空/0（wait-optical-signal/LOS/O1/计数不增长），'
        '不伪造 online；OMCI 认证、T-CONT/GEM/VLAN 协议态无法自然产生。',
        'WinBox 扩展未做（用户令“补充到官方cli中”，CLI-only）；官方 PON 页保持 '
        'W10-D 原生形态，本波未改 JG/provider 的 WinBox 用途。',
    ],
    'ops': 0,
    'time': time.strftime('%Y-%m-%d %H:%M:%S'),
    'campaign': '726',
    'batch': 'PON-EXTRAS-B64',
    'evidence_dir': '$S/board64_extras_20261208',
}

r_before = sha(R)
r_lines_before = len(open(R, encoding='utf-8').read().splitlines())
json.dump(rowd, open(B + '/row_b64.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
with open(R, 'a', encoding='utf-8') as f:
    f.write(json.dumps(rowd, ensure_ascii=False) + '\n')
r_after = sha(R)
r_lines_after = len(open(R, encoding='utf-8').read().splitlines())
assert r_lines_after == r_lines_before + 1, 'results.jsonl append failed'

# ---------- board ledger append ----------
ledger_section = '''## Boot #64 — W11-A ponwrt 额外字段包真机验证（官方机制 config 子菜单 39 字段；kernel #149，2026-12-08）

- **目的**：在 Boot #63 WinBox 修复栈之上，验证 W11-A 按官方包机制附着的 `/interface/ethernet/pon/config` 子菜单（9 配置 + 30 状态 = 39 字段；独立包 `1342177280.mem` base `0x50000000`；provider fix3 `3020d0ad…`）；RAM-only（S-6）。**判定 PARTIAL**：非凭据行为门 a/b/c(真值面)/d(surfaces)/f(hash-parity) PASS；CLI/TAB/S1/set→UCI 物化凭据项 PENDING-CREDENTIALS；无 OLT 使状态字段诚实空/0。
- **镜像**：FIT `xg-md-boot64-w11a-w10d.itb` sha256 `%(fit)s` / **%(fsize)d B**（kernel **#149** `%(kernel)s`/17,088,104 B；DTB `%(dtb)s`/24,213 B；initrd `%(initrd)s`/104,560,156 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=%(fsize)d`），既有 FIT（boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #63→#64 全树逐成员对比仅 2 处**：新增 `ros/nova/lib/console/1342177280.mem`（`%(extra)s`，135,027 B）、替换 `ros/nova/bin/pon-provider`（`%(prov63)s`→`%(prov)s`）；其余成员逐字节相同（cpio 成员 %(m63)s→%(m64)s，差 +1）。生产 initrd 与 QEMU 已验证 initrd `%(qemu)s` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异（板级 eth5 `ed8b6625…`）。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `%(ba)s`、959 B 行 sha `%(baline)s`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder；预检 LOCK_FREE、无 stale orphan；结束 kill 后 flock 探测 FREE，holder pid `%(lpid)s`）；relay `C0 01`→`%(relay)s`（13 B，`c1` 前缀）；`D0 01` 断电 hold **%(off)s s**（串口 %(offb)s B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 %(ssize)d B（<1 MB）；guest 主 DB `%(mem)s`、新增包 `%(extra)s`（`/ros/nova/lib/console/1342177280.mem`，135,027 B）、provider `%(prov)s`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig 三件套（info `75dd8dae…`、JG `95d80d1f…`、`roteros.jg.gz`→官方 JG），自制 JG 缺席。
- **行 b 包挂载（PASS）**：parser 进程 maps 恰 **9 个 `.mem`**：官方主 DB `0x40000000` + 官方 7 bundle（`0x40400000/0x41000000/0x43400000/0x43800000/0x45800000/0x48400000/0x4c000000`）+ 新增 `%(emap)s`（base **0x50000000**，offset 0，官方 `mmap(MAP_FIXED at base)` 规则）；挂载后 0 crash；主 DB `%(mem)s`、net `fc7ab1e5…`、parser `7d5843e0…` 不变，官方 PON 数据完整。
- **行 c extras 状态（真值面 PASS；set→UCI PENDING-CREDENTIALS）**：provider `PON objects present after 45s (timer); state acquire`，state 已填充；运行时 `/ros/ram/pon.conf` 在且 provider 读取（mode=xgpon、serial=4C41420000000001；`pon-conf` sha 与 Boot #63 基线一致）；debugfs `line` `configured_mode=active_mode=xgpon`（mode sink 可读）、`frontend/pcs/registration/datapath` 可读；sysfs `/sys/class/net/eth5/xpon/{serial_number,registration_id,service_ready,data_path}` 可读；无 OLT 诚实态 `lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`、`onu_state=%(onu)s`、`ploamd_rx/xgem_rx/upstream_bursts_tx=0`，10 s 双采样计数不增长、不伪造 online。**set→/ram/pon.conf UCI 物化未在板上触发**（无 CLI set；provider 日志无 `set fields=`；QEMU W11-A：`set fields=0x9` + `apply (direct driver)` + 9 配置物化证据 `a2e71785…`）。
- **行 d 官方基线（surfaces PASS；CLI 字面 PENDING-CREDENTIALS）**：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `%(mem)s`、launcher/omcimain/trace 与 Boot #63 逐字节相同；官方 PON 对象仍发布（`AMap object publish sent`）、45 s 状态获取同形；官方 `/interface ethernet pon print/detail/value-list/terse/set/monitor` 因无 `ROS_*` 未执行。
- **行 e 扩展 CLI（PENDING-CREDENTIALS）**：`/interface ethernet pon config print/detail/value-list`、`set numbers=0 <9 配置>` 回读、非法值拒绝均在板上未执行；QEMU W11-A 证据引用逐哈希核验（brief `dae3d7fa…`、detail `1ea1850a…`、vlist `f4da84f2…`、validation `fd0eed8f…`、official `5d970637…`），hash-parity 基础为生产/QEMU initrd 仅 portinfo.ko 差异。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/CLI PENDING）**：QEMU SW-13/TAB 引用 `d325ba1c…`/`28a3f747…`/`4d769435…` 哈希核验；W11-A QEMU 48 探针 token 与 Boot #63 基线逐项相同、TAB-15 含 `config`、0 crash；板上 parser/loader/net 存活、parser 映射官方+新增 mem、串口/provider 无 `Console has crashed`、dmesg 0 crash；板上 TAB-15/S1 字面行为 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-EXTRAS-001` **PARTIAL**（batch `PON-EXTRAS-B64`；failures=CLI/TAB/S1 凭据项 + set→UCI 未触发 + 无 OLT 状态诚实空/0；append-only，%(n1)d→%(n2)d 行，sha `%(r1)s`→`%(r2)s`）；本板账 Boot #64 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。
- **串口/终态**：`serial/b64-boot64.log` **%(ser)d B** sha256 `%(ser_sha)s`；marker `%(marker)s`。板卡 **RUNNING**（Boot #64 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚未触发：Boot #63 FIT `e16ddea4…` 保留于 TFTP。
- **证据**：`$S/board64_extras_20261208/`（`report.md`、`SHA256SUMS`、`result_b64.json`、`row_b64.json`、`ledger_section_b64.md`、`00_preflight/`（FIT/成员/Boot #63→#64 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W11-A 依据：`$S/pon_campaign/extra_fields_20261207.md`（sha `%(w11a)s`）。
''' % {
    'fit': fit_sha, 'fsize': fit_size, 'kernel': kernel_sha, 'dtb': dtb_sha,
    'initrd': initrd_sha, 'extra': extra_sha, 'prov63': prov63_sha,
    'prov': prov_sha, 'qemu': qemu_sha, 'm63': cpio.get('boot63_base', '?'),
    'm64': cpio.get('boot64_prod', '?'), 'ba': ba_sha,
    'baline': ba_line_sha, 'lpid': lockrel.get('holder_pid', '?'),
    'relay': relay.get('hex', '?'), 'off': poff.get('hold_s', '?'),
    'offb': poff.get('console_bytes_during_off', '?'), 'ssize': serial_size,
    'mem': mem_sha, 'onu': reg.get('onu_state', '?'),
    'n1': r_lines_before, 'n2': r_lines_after, 'r1': r_before, 'r2': r_after,
    'ser': serial_size, 'ser_sha': serial_sha, 'marker': marker_sha,
    'w11a': w11a_sha,
    'emap': extra_map or '50000000-... r--p 00000000 ... 1342177280.mem',
}

l_before = sha(LEDGER)
l_txt = open(LEDGER, encoding='utf-8').read()
if '## Boot #64' in l_txt:
    print('LEDGER already has Boot #64 — not appending twice')
else:
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write('\n' + ledger_section + '\n')
l_after = sha(LEDGER)
with open(B + '/ledger_section_b64.md', 'w', encoding='utf-8') as f:
    f.write(ledger_section)
with open(B + '/logs/ledger_append.json', 'w', encoding='utf-8') as f:
    json.dump({'results_jsonl': {'before': r_before, 'after': r_after,
                                 'lines_before': r_lines_before,
                                 'lines_after': r_lines_after},
               'board_ledger': {'before': l_before, 'after': l_after,
                                'path': LEDGER}}, f, indent=1)

# ---------- Chinese report ----------
report = '''# Boot #64 — W11-A ponwrt 额外字段包真机验证（官方机制 config 子菜单 39 字段；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非凭据行为门 a/b/c 真值面/d 官方基线/f hash-parity PASS；CLI/TAB/S1 与 set→UCI 物化 PENDING-CREDENTIALS）**。W11-A 按官方包形态在 `/interface/ethernet/pon` 下附着唯一子菜单 `config`，承载 ponwrt 额外 **9 配置 + 30 状态 = 39 字段**；本镜像相对 Boot #63 **仅新增官方机制包 `1342177280.mem`（base 0x50000000）并替换 provider 为 fix3**，其余全树逐字节相同。板上实测：包按官方挂载规则映射于 `0x50000000`，官方主 DB/7 bundle/PON 数据零回归；provider 以新哈希运行并读取 `/ram/pon.conf`；debugfs/sysfs 真值可读且无 OLT 诚实态（wait-optical-signal，不伪造 online）。
- 挂账：**CLI 字面行 PENDING-CREDENTIALS**（`config print/detail/value-list/set/回读/非法值拒绝`、官方 `print/set/monitor`、`write-sect`）；**set→/ram/pon.conf UCI 物化未在板上触发**（需 CLI；QEMU 已证）；TAB/S1 板上复跑凭据门。无 OLT 使 OMCI/T-CONT/GEM 协议态无法产生。
- 板卡终态 **RUNNING（Boot #64 FIT）**；未触发回滚；单飞锁已释放（FREE）；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot64-w11a-w10d.itb` sha256 `%(fit)s` / **%(fsize)d B** |
| kernel | #149 `%(kernel)s` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `%(dtb)s` / 24,213 B（同上） |
| initrd | `%(initrd)s` / 104,560,156 B（关键成员 15/15 + 缺席项/符号链接核验） |
| 新增包 | `1342177280.mem` `%(extra)s` / 135,027 B（base `0x50000000`，官方 M3 24B trailer，vtoff/vtsize 0x10000） |
| provider | `3020d0ad…`（fix3；Boot #63 基线 `%(prov63)s`） |
| QEMU 对照 initrd | `%(qemu)s`（与生产 initrd 逐成员对比仅 portinfo.ko 差异） |
| bootargs | 960 B 文件 sha `%(ba)s`、959 B 行 sha `%(baline)s`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = %(fsize)d` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `%(relay)s`（13 B，`c1` 前缀） |
| 断电 | `D0 01` hold %(off)s s（串口 %(offb)s B）→`D0 00`；PHY10 回读门；U-Boot `AN758X>` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder；预检 LOCK_FREE→held，结束释放、flock 探测 FREE |

- **Boot #63→#64 全树差证明**：逐成员树哈希对比（files %(f63)s→%(f64)s）仅新增 `ros/nova/lib/console/1342177280.mem`、替换 `ros/nova/bin/pon-provider` 两处；cpio 成员 %(m63)s→%(m64)s（差 +1）。其余全部逐字节相同。计数口径：`cpio -it` 行数不含 `TRAILER!!!` 记录；W11-A 报告的 1329→1330 为含 TRAILER 的同一计数（1328+1→1329+1），成员差值与新增包一致。
- **Hash-parity（QEMU 证据迁移）**：生产 initrd 与 QEMU 已验证 initrd `%(qemu)s` 全成员逐一对比，仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `ed8b6625…`）不同；其余成员逐字节相同，含官方 net/parser/主 DB/loader/mproxy/libumsg/`/init`/provider/omcimain/新增包。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 + guest 哈希 | **PASS**（write-sect PENDING） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard 1/1、串口 %(ssize)d B；主 DB/新增包/provider/init/omcimain/launcher/trace/portinfo/net/parser/loader/mproxy/libumsg 全对；官方 webfig 在、自制 JG 缺席 |
| b | 包挂载 0x50000000 | **PASS** | parser maps 9 个 .mem；新增行 base 0x50000000 offset 0；官方主 DB 0x40000000 + 7 bundle；0 crash；PON 数据完整 |
| c | extras 状态（dbgsh） | **PASS（真值面）**；set→UCI PENDING | provider acquire + state；/ram/pon.conf 在且被读取；debugfs/sysfs mode sink 与状态真值；无 OLT 诚实 wait-optical-signal/0，10 s 计数不增长；set 物化 QEMU 已证 |
| d | 官方基线 | **surfaces PASS**；CLI 字面 PENDING | net/parser/主 DB/launcher/omcimain/trace 与 Boot #63 逐字节相同；官方 PON 对象仍发布；print/set/monitor 未执行（无凭据） |
| e | 扩展 CLI 行 | **PENDING-CREDENTIALS** | config print/detail/value-list/set/回读/非法值拒绝与官方 CLI 需认证；QEMU 证据 `dae3d7fa…/1ea1850a…/f4da84f2…/fd0eed8f…/5d970637…` |
| f | SW-13 | **hash-parity + dbgsh 部分 PASS**；TAB/CLI PENDING | QEMU 48 探针/TAB-15 引用哈希核验；板上 parser/loader/net 存活、映射双 mem、0 Console crash、dmesg 0 crash |
| g | 台账 | 已写 | `XG040G-PON-EXTRAS-001` PARTIAL；板账 Boot #64 |
| h | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康与 guest 哈希

- 串口：`Bytes transferred = %(fsize)d`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 %(crash)s；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 %(ssize)d B（<1 MB）。
- guest：主 DB `%(mem)s`、新增包 `%(extra)s`（135,027 B）、provider `%(prov)s`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`；loader/mproxy/libumsg 不变；官方 webfig `roteros.info`=`75dd8dae…`、`roteros-570de9d592d71b24.jg.gz`=`95d80d1f…`、`roteros.jg.gz`→官方 JG；自制 JG 缺席。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — 包按官方挂载规则映射于 0x50000000

- parser 进程 maps（节选）：
  ```
  %(extra_map)s
  40000000-... r--p 00000000 ... /ros/nova/lib/console/1073741824.mem
  ```
- 恰 9 个 `.mem` 映射：官方主 DB + 7 官方 bundle（security/ppp/dhcp/hotspot/advanced-tools/ipv6/wifi）+ 新增包；新增映射 base **0x50000000**、文件偏移 0，符合 parser `0x21e30` 的 `mmap(MAP_FIXED at base)`（VA=FO+base）规则。
- 挂载后 dmesg/串口 0 crash；主 DB/net/parser 哈希不变，官方 PON 数据完整。

### 3.3 行 c — extras 状态真值与 mode sink

- provider 日志：`PON objects present after 45s (timer); state acquire`；state：
  `lifecycle=%(life)s`、`optical=%(optical)s`、`rx_power=%(rxp)s`、`phy_ready=%(phy)s`、`onu_state=%(onu)s`、`onu_id=%(onuid)s`、`service_ready=%(svc)s`、`data_path_configured=%(dpc)s`。
- `/ros/ram/pon.conf`（provider 运行时配置；启动种子）关键项：%(confkeys)s。
- debugfs `/sys/kernel/debug/airoha-xpon-eth5/line`：`configured_mode=xgpon`、`active_mode=xgpon`（mode sink 已生效于驱动）、`lifecycle=%(life)s`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`；`frontend/pcs/registration/datapath` 全部可读；`registration onu_state=%(onu)s/onu_id=%(onuid)s`，`pcs phy_ready=%(phy)s`。
- sysfs `/sys/class/net/eth5/xpon/`：`serial_number=4c41420000000001`、`registration_id=default-zero`、`service_ready=0`、`data_path=configured=0 count=0 pending=0`。
- 诚实性：10 s 双采样关键计数（ploamd/rx_start/tx_packets/rx_packets/CRC）不增长；无 OLT 时不伪造 online，与 W11-A「状态诚实空/0」一致。
- **set→/ram/pon.conf UCI 物化**：板上未触发（无 CLI set；dbgsh 无 provider 消息注入通道——provider 只经 loader/nv 消息总线收命令，无文件/FIFO/套接字输入，`/ram/pon-req.bin|pon-rep.bin` 为 provider 写的调试转储且此处不存在；provider 日志无 `set fields=`；运行时 conf 为启动种子基线）。QEMU W11-A 已证：`cmd 0xfe0003 → set fields=0x9 → apply (direct driver)`，9 配置写入（mode=xgspon、operator_id=CTCU、disable_enhanced_security=1、alloc_id_timeout=45、operator=ieee、model=MODL、firmware_version=FW1、chipset_id=0011223344556677、ge_ports=4；`pon.conf-final.txt` `a2e71785…`）。

### 3.4 行 d/e — 官方基线与扩展 CLI

- surfaces：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810ccc…`、launcher `bae20198…`、omcimain `e53e2624…`、trace `7a384562…` 与 Boot #63 逐字节相同；官方 PON 对象 `AMap object publish sent`、45 s 状态获取同形。
- QEMU 证据引用（逐哈希核验并复制到 `40_cli_parity/qemu_refs/`）：extras_brief `dae3d7fa…`（`Columns: NAME, OMCC-VERSION` + `0 pon1 v1.0`）、extras_detail `1ea1850a…`（39 字段）、extras_vlist `f4da84f2…`、extras_validation `fd0eed8f…`（set rc=0、回读、provider 拒绝 bogus/TOOLONG/abc/99）、official_cli `5d970637…`、pon.conf-final `a2e71785…`、provider-final `715ca08d…`。
- 板上 CLI/TAB/S1 字面行为：PENDING-CREDENTIALS（无 `ROS_*`；SSH 仅 banner；串口非交互 CLI）。

### 3.5 行 f — SW-13 hash-parity 与板上可及部分

- QEMU 引用：`sw13_console_raw.txt` `d325ba1c…`、`tab2.txt` `28a3f747…`、`p1-console.log` `4d769435…`（哈希核验并复制到 `50_sw13/`）；W11-A QEMU 48 探针 token 与 Boot #63 基线逐项相同（24 bad command + 17 syntax + 1 no such item），TAB-15 全含且含 `config`，0 crash。
- 板上 dbgsh：parser/loader/net 存活；parser maps 官方主 DB+7 bundle+新增包；串口/provider `Console has crashed`=0；dmesg 0 crash。
- 板上 TAB-15/S1 七菜单字面行为：PENDING-CREDENTIALS。

## 4. PENDING-CREDENTIALS（零凭据、零落盘、不猜）

1. `/interface ethernet pon config print / print detail / value-list`、`set numbers=0 <9 配置>`、回读与非法值拒绝。
2. 官方 `/interface ethernet pon print / detail / value-list / terse / set / monitor`。
3. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，读数需认证）。
4. SW-13 48 探针 / TAB-15 / S1 七菜单板上复跑（凭据门；QEMU 已绿）。

## 5. 关键发现

1. **官方机制成立**：新增包单独映射于 `0x50000000`，不改官方主 DB schema；parser 同时加载官方 7 bundle + 主 DB + `config` 包，官方 PON 表面零回归。
2. **差异面精确**：Boot #63→#64 全树仅新增包 + provider fix3 两处；cpio 成员 1328→1329（+1）；生产/QEMU 仅 portinfo shim 一处差异。
3. **状态诚实**：无 OLT 时 debugfs/sysfs 给 LOS/wait-optical-signal/O1/全 0 计数，provider state 与 debugfs 一致，不伪造 online；30 状态字段的数据源均可读。
4. **set 物化证据链**：板上因凭据门未触发 set，但 provider fix3 的 `cmd 0xfe0003 → pon_apply_flat → /ram/pon.conf` 路径已由 QEMU 同哈希二进制验证（set fields=0x9 + direct driver + UCI 物化），board 侧运行时 conf 为同一 provider 读取，路径可达性由 provider 日志/hash-parity 支撑。
5. **不变式保持**：官方主 DB/net/parser/loader/mproxy/libumsg/webfig 全部哈希不变；26 模块载序、0 crash、RAM-only 全部保持。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #64 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（holder pid %(lpid)s kill 后 flock 探测 FREE）；串口 `serial/b64-boot64.log` **%(ssize)d B** sha256 `%(ser_sha)s`；marker `%(marker)s`。
- 回滚路径（未触发）：Boot #63 FIT `xg-md-boot63-w10d.itb` sha256 `e16ddea4…`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/成员/Boot #63→#64 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b64.json`、`row_b64.json`、`ledger_section_b64.md`、`SHA256SUMS`。
- 依据：W11-A `$S/pon_campaign/extra_fields_20261207.md`（sha `%(w11a)s`）。

（完）
''' % {
    'fit': fit_sha, 'fsize': fit_size, 'kernel': kernel_sha, 'dtb': dtb_sha,
    'initrd': initrd_sha, 'extra': extra_sha, 'prov63': prov63_sha,
    'prov': prov_sha, 'qemu': qemu_sha, 'ba': ba_sha,
    'baline': ba_line_sha, 'relay': relay.get('hex', '?'),
    'off': poff.get('hold_s', '?'),
    'offb': poff.get('console_bytes_during_off', '?'),
    'f63': delta.get('files_boot63', '?'), 'f64': delta.get('files_boot64', '?'),
    'm63': cpio.get('boot63_base', '?'), 'm64': cpio.get('boot64_prod', '?'),
    'ssize': serial_size, 'mem': mem_sha,
    'crash': {k: v for k, v in crash.items() if v},
    'extra_map': extra_map or '50000000-... r--p 00000000 ... 1342177280.mem',
    'life': prov_state.get('lifecycle', '?'),
    'optical': prov_state.get('optical_signal', '?'),
    'rxp': prov_state.get('rx_power_dbm', '?'),
    'phy': prov_state.get('phy_ready', '?'),
    'onu': prov_state.get('onu_state', reg.get('onu_state', '?')),
    'onuid': prov_state.get('onu_id', reg.get('onu_id', '?')),
    'svc': prov_state.get('service_ready', '?'),
    'dpc': prov_state.get('data_path_configured', '?'),
    'confkeys': '; '.join(pon_conf_keys[:12]),
    'lpid': lockrel.get('holder_pid', '?'), 'serial_sha': serial_sha,
    'ser_sha': serial_sha,
    'marker': marker_sha, 'w11a': w11a_sha,
}
open(B + '/report.md', 'w', encoding='utf-8').write(report)
print('REPORT', B + '/report.md')
print('RESULTS_JSONL', r_lines_before, '->', r_lines_after,
      r_before[:12], '->', r_after[:12])
print('LEDGER', l_before[:12], '->', l_after[:12])
print('ROW', json.dumps(rowd, ensure_ascii=False)[:200])
