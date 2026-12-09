#!/usr/bin/env python3
"""Boot #63 deliverables: row JSON, results.jsonl append (append-only),
board ledger append, Chinese report, ledger notes."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board63_winbox_20261208'
R = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/'
          'BOARD_BOOT_LEDGER.md')
REPORT = S + '/pon_campaign/winbox_fix_20261207.md'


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
val = load(B + '/result_b63.json')
fin = load(B + '/60_final/final_state.json')
sa = load(B + '/logs/serial_analysis_b63.json')


def chk(d, k):
    v = d.get('checks', {}).get(k, {})
    return v.get('detail', '')


def row(d, r, k):
    return d.get('rows', {}).get(r, {}).get(k, {})


fit_sha = 'e16ddea41a50d1728a5375fce2b2c332e195c83007963b09c218ef6eefe879cf'
fit_size = 121539103
initrd_sha = '7872fb02553ad8bc3e28b81844a9105ff2294308429b6fabffde0e089cbfe4fa'
qemu_sha = 'cf161100aebfc413b41ceed0905244423d059266c3798de8b87ca36580f41fab'
kernel_sha = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
dtb_sha = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
info_sha = '75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6'
jg_sha = '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f'
custom_sha = 'fd362f85f84bf914113d5700ca1ecde00bb5e223be331be468ce1f392acaa614'
ba_sha = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
ba_line_sha = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
w10d_sha = '23079bdbe9717c6d68944dba6fcf7d6b357f786f53e1978ce556cdf7ddfb7c50'

serial_size = sa.get('size', 0)
serial_sha = sa.get('sha256', '')
marker = B + '/serial/b63-boot63.log.marker'
marker_sha = sha(marker) if os.path.exists(marker) else ''
crash = sa.get('crash_patterns', {})
cpio = pre.get('cpio_member_counts', {})
diff = pre.get('webfig_diff', {})
parity = pre.get('initrd_qemu_parity', {})
http = load(B + '/50_webfig/http_hashes.json')
sw13 = load(B + '/50_sw13/qemu_b63_sw13_compare.json')
tab15 = load(B + '/50_sw13/qemu_b63_tab15_compare.json')
lockrel = load(B + '/60_final/lock_release.txt')

verdict_a = 'PASS' if all(v.get('ok') is not False
                          for v in val.get('rows', {}).get('a', {}).values()) \
    and val.get('rows', {}).get('a') else 'FAIL'
verdict_b = 'PASS' if all(v.get('ok') is not False
                          for v in val.get('rows', {}).get('b', {}).values()) \
    and val.get('rows', {}).get('b') else 'FAIL'
verdict_c = 'PASS' if all(v.get('ok') is not False
                          for v in val.get('rows', {}).get('c', {}).values()) \
    and val.get('rows', {}).get('c') else 'FAIL'
verdict_d = 'PARTIAL'
verdict_e = 'PARTIAL'

all_fails = []
for r, checks in val.get('rows', {}).items():
    for k, v in checks.items():
        if v.get('ok') is False:
            all_fails.append('%s.%s' % (r, k))
print('validate fails:', all_fails)

# ---------- results.jsonl row ----------
rowd = {
    'id': 'XG040G-PON-WINBOX-001',
    'path': '/interface ethernet pon WinBox 4.5 native PON tab (official webfig '
            'assets restored) + Interface->PON custom page removal',
    'action': 'Boot #63 W10-D WinBox PON 页修复真机验证（xg-md-boot63-w10d.itb，'
              '官方 webfig 资产还原/自制 JG 移除，RAM-only）',
    'applicability': 'Y',
    'status': 'PARTIAL',
    'note': (
        'Boot #63 W10-D WinBox 空白 PON 页修复真机验证（FIT %s / %d B；kernel '
        '#149 %s/17,088,104 B；DTB %s/24,213 B；initrd %s/104,424,984 B；TFTP '
        'Bytes transferred=%d；banner #149；RAM-only，未 saveenv、无 flash/NAND '
        '写；依据 W10-D 报告 %s sha %s）。预检 0 FAIL：FIT/initrd/关键成员 14/14、'
        'bootargs、既有 FIT（boot62/61/60/phaseb-fix/boot54/boot57/phaseb-pon）'
        '保留全部 PASS；Boot #62→#63 全树逐成员对比仅 3 处差：roteros.info '
        'c2106323→%s、roteros.jg.gz 符号链接 custom→%s、自制 JG %s 删除，其余全部'
        '逐字节相同（cpio 成员 %s→%s，差 1）；生产 initrd 与 QEMU 已验证 initrd '
        '%s 逐成员对比仅 portinfo.ko 一处差异（板级 eth5 %s vs 通用 6281e27c…），'
        'QEMU WinBox 4.5 证据适用。启动协议：单飞锁外部 flock holder 全程持有'
        '（预检 LOCK_FREE→held，结束释放且 FREE），relay C0 01→c1000000000100000000000000'
        '（13 B，c1 前缀）；D0 01 断电 32 s（串口 0 B）→D0 00；U-Boot AN758X>；'
        'PHY10 回读 BMCR=00a51840/PMSR=0；瞬态 bootargs 960 B 文件 sha %s、959 B '
        '行 sha %s（沿用 Boot #61 已证行，未 saveenv）；串口 capture-only 900 s。'
        '行 a 启动健康 PASS：banner #149；26 模块（23 baseline+3 PON，载序 '
        'frontend-core→en7572→xpon）；串口/dmesg 0 Oops/WARN/BUG；storm guard '
        'provider 行=1、resources bound=1，串口 %d B（<1 MB）；guest 主 DB '
        '77810ccc…、/init a1ec8a3a…、provider 3e4d075f…、omcimain e53e2624…、'
        'launcher bae20198…、trace 7a384562…、portinfo ed8b6625…、net fc7ab1e5…、'
        'parser 7d5843e0…、loader 50089c18…/mproxy e4cf19cd…/libumsg e8182610… '
        '全部与 manifest 一致；console 无 1342177280.mem；write-sect '
        'PENDING-CREDENTIALS。行 b WebFig/WinBox 资产 PASS（文件/HTTP）：guest '
        'webfig 官方三件套 roteros.info=%s（116 B，unique 570de9/size 947350）、'
        'roteros-570de9d592d71b24.jg.gz=%s（947,350 B）、roteros.jg.gz→官方 JG；'
        '自制 JG %s（fd362f85…）在 guest 目录/roteros.info/符号链接//ram/gum.list 中'
        '均不存在（gum.list 为官方行）；HTTP 200 逐字节同哈希（info/JG/直取官方 JG），'
        '自制 JG URL=%s；自制 Interfaces→PON 页不再注入，官方客户端原生 PON 页为唯一'
        '表面。行 c provider/omcimain/trace PASS（哈希不变）：provider=3e4d075f…、'
        'trace=7a384562…、omcimain=e53e2624… 与 Boot #62 完全一致；provider 仍'
        '「objects present after 45s (timer); state acquire」且 state 已填充；pond '
        '常驻；serial LD_PRELOAD=/trace.so 标记在；自然无 OLT 下 omcimain 不启动'
        '（与 Boot #62 同形，诚实 no-OLT 行为）。行 d 官方 CLI surfaces hash-parity '
        'PASS；print/detail/value-list/terse/set/monitor 字面行为 PENDING-CREDENTIALS'
        '（无 ROS_*，不落盘、不猜）。行 e SW-13 hash-parity + dbgsh 可及部分 PASS：'
        'QEMU b63 48 探针 absent=40/empty=0/table=0、probe_class_mismatches=0、'
        's1_mismatches=0、console_crashed=0（sha %s）；TAB-15 PASS（sha %s）；板上 '
        'parser/loader/net 存活、parser 仅映射官方 1073741824.mem、无 Console crash；'
        '板上 TAB/S1 字面行为 PENDING-CREDENTIALS。行 f 本行 + 板账 Boot #63。行 g '
        '终态 RUNNING（Boot #63 FIT）、单飞锁 FREE（holder pid %s kill 后 flock 探测 '
        '%s）、串口 %d B sha %s 归档。失败项仅：WinBox PON tab 实点为 USER-VISIBLE/'
        'PENDING-CREDENTIALS（需用户在 WinBox 4.5 登录点验）；CLI/TAB/S1 凭据项 '
        'PENDING-CREDENTIALS；无 OLT 环境使 OLT Max MTU/OLT 字段诚实缺省。'
        % (fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, fit_size, w10d_sha,
           w10d_sha, info_sha, jg_sha, custom_sha,
           cpio.get('boot62_base', '?'), cpio.get('boot63_prod', '?'),
           qemu_sha, 'ed8b6625…',
           ba_sha, ba_line_sha, serial_size,
           info_sha, jg_sha, custom_sha,
           http.get('custom_jg_status', {}).get('http_code', '?'),
           sha(B + '/50_sw13/qemu_b63_sw13.json')[:16]
           if os.path.exists(B + '/50_sw13/qemu_b63_sw13.json') else '?',
           sha(B + '/50_sw13/qemu_b63_tab15.json')[:16]
           if os.path.exists(B + '/50_sw13/qemu_b63_tab15.json') else '?',
           lockrel.get('holder_pid', '?'), lockrel.get('probe', '?'),
           serial_size, serial_sha)),
    'failures': [
        '行 b WinBox PON 标签实点（USER-VISIBLE/PENDING-CREDENTIALS）：'
        'WinBox 4.5 → Interfaces → pon1 → PON tab 需用户登录点击；QEMU 机器证据'
        '（W10-D m02_pon_tab.png/b01_pon.png/c04_applied.png）已证官方原生页填充且'
        '双向可写，板上文件/HTTP 资产已逐字节核验，但设备侧无凭据无法代替用户点验。',
        '行 d/e CLI/TAB/S1 字面行为 PENDING-CREDENTIALS：无 ROS_USER/ROS_PASSWORD/'
        'SSHPASS（不落盘、不猜、不暴破）；官方 /interface ethernet pon '
        'print/detail/value-list/terse/set/monitor、write-sect、SW-13 48 探针/'
        'TAB-15/S1 未在板上执行，以 hash-parity + QEMU 证据如实标注。',
        '无 OLT 环境限制：eth5/pon1 carrier=0，OLT Max MTU/OLT 相关字段诚实缺省，'
        'omcimain 自然不启动；与 Boot #62 同形，非本修复缺陷。',
    ],
    'ops': 0,
    'time': time.strftime('%Y-%m-%d %H:%M:%S'),
    'campaign': '726',
    'batch': 'PON-WINBOX-B63',
    'evidence_dir': '$S/board63_winbox_20261208',
}

r_before = sha(R)
r_lines_before = len(open(R, encoding='utf-8').read().splitlines())
json.dump(rowd, open(B + '/row_b63.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
with open(R, 'a', encoding='utf-8') as f:
    f.write(json.dumps(rowd, ensure_ascii=False) + '\n')
r_after = sha(R)
r_lines_after = len(open(R, encoding='utf-8').read().splitlines())
assert r_lines_after == r_lines_before + 1, 'results.jsonl append failed'

# ---------- board ledger append ----------
ledger_section = '''## Boot #63 — W10-D WinBox 空白 PON 页修复真机验证（官方 webfig 资产还原 / 自制 JG 移除；kernel #149，2026-12-08）

- **目的**：在 Boot #62 官方 CLI 激活栈之上，按 W10-D 路线 (b) 恢复官方 WebFig 资产（`roteros.info` 指向官方 JG、`roteros.jg.gz` 符号链接回官方 JG、删除自制 `roteros-49b6827495d96165.jg.gz` 注入页），使 WinBox 4.5 的官方 Ethernet 对话框原生 PON 标签成为唯一 PON 表面；RAM-only（S-6）。**判定 PARTIAL**：非凭据行为门 a/b/c 全 PASS；CLI/TAB/WinBox 实点凭据项 PENDING-CREDENTIALS；无 OLT 使 OLT 字段诚实缺省。
- **镜像**：FIT `xg-md-boot63-w10d.itb` sha256 `%(fit)s` / **%(fsize)d B**（kernel **#149** `%(kernel)s`/17,088,104 B；DTB `%(dtb)s`/24,213 B；initrd `%(initrd)s`/104,424,984 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=%(fsize)d`），既有 FIT（boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #62→#63 全树逐成员对比仅 3 处差异**：`ros/home/web/webfig/roteros.info` `c2106323…`→`%(info)s`、`roteros.jg.gz` 符号链接 `roteros-49b6827495d96165.jg.gz`→`roteros-570de9d592d71b24.jg.gz`、删除自制 JG `%(custom)s`；其余成员逐字节相同（cpio 成员 %(m62)s→%(m63)s，差 1）。生产 initrd 与 QEMU 已验证 initrd `%(qemu)s` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异（板级 eth5 `ed8b6625…` vs 通用 `6281e27c…`）。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `%(ba)s`、959 B 行 sha `%(baline)s`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder；预检 LOCK_FREE、无 stale orphan；结束 kill 后 flock 探测 FREE，holder pid `%(lpid)s`）；relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 %(ssize)d B（<1 MB）；guest 主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`、官方 loader/mproxy/libumsg 哈希不变；`1342177280.mem` 计数 0。**guest webfig 三件套**：`roteros.info`=`%(info)s`（116 B）、`roteros-570de9d592d71b24.jg.gz`=`%(jg)s`（947,350 B）、`roteros.jg.gz`→官方 JG；自制 JG `%(custom)s` 不存在（目录/roteros.info/符号链接//ram/gum.list 四路核验）。
- **行 b WebFig/WinBox 资产（PASS，文件/HTTP）**：`roteros.info` 内容 `{ crc: 2208956530, size: 947350, unique: "roteros-570de9d592d71b24.jg", version: "7.26beta7" }`；`/ram/gum.list` 重新生成为官方行；管理口 HTTP `roteros.info` 116 B、`roteros.jg.gz` 与直取官方 JG 均 947,350 B 且逐字节同哈希；自制 JG URL 返回 HTTP %(neg)s。**自制 Interfaces→PON 页不再注入**，官方客户端原生 PON 标签为唯一表面；板上实点为 USER-VISIBLE/PENDING-CREDENTIALS（需用户 WinBox 4.5 登录点验；QEMU 证据 m02_pon_tab/b01_pon/c04_applied 已证填充与双向写）。
- **行 c provider/omcimain/trace（PASS，哈希不变）**：provider `3e4d075f…`、trace `7a384562…`、omcimain `e53e2624…` 与 Boot #62 完全一致；provider 仍 `PON objects present after 45s (timer); state acquire`、state 已填充（wait-optical-signal/optical no/rx -40.00/phy_ready 1/O1）；pond 常驻、P-B-10 在；串口 `compat: LD_PRELOAD=/trace.so` 标记在；自然无 OLT 下 omcimain 不启动（与 Boot #62 同形，服务于官方 CLI 路径，WinBox 官方页不再使用 provider）。
- **行 d/e 官方 CLI 与 SW-13（surfaces PASS；字面行为 PENDING-CREDENTIALS）**：官方 net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810ccc…` 与预检 Boot #62 逐字节相同。QEMU b63 电池：SW-13 48 探针 absent=40/empty=0/table=0、probe_class_mismatches=0、s1_mismatches=0、console_crashed=0（`b63_sw13_compare.json` 为 PASS）；TAB-15 PASS（`b63_tab15_compare.json`）；hash-parity：生产 initrd 与 QEMU initrd 仅 portinfo 一成员差异。板上 dbgsh 可及部分 PASS：parser/loader/net 存活、parser 仅映射官方 `1073741824.mem`、`Console has crashed`=0；`/interface ethernet pon print/detail/value-list/terse/set/monitor`、write-sect、TAB-15/S1 因无 `ROS_*` 未执行（PENDING-CREDENTIALS）。
- **台账**：`results.jsonl` 新增 `XG040G-PON-WINBOX-001` **PARTIAL**（batch `PON-WINBOX-B63`；failures=WinBox 实点凭据项 + CLI/TAB/S1 凭据项 + 无 OLT 字段缺省；append-only，%(n1)d→%(n2)d 行，sha `%(r1)s`→`%(r2)s`）；本板账 Boot #63 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。
- **串口/终态**：`serial/b63-boot63.log` **%(ser)d B** sha256 `%(ser_sha)s`；marker `%(marker)s`；driver 事件见 `logs/b63_boot_driver.log`。板卡 **RUNNING**（Boot #63 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。
- **证据**：`$S/board63_winbox_20261208/`（`report.md`、`SHA256SUMS`、`result_b63.json`、`row_b63.json`、`ledger_section_b63.md`、`00_preflight/`（FIT/成员/webfig 全树差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`、`50_webfig/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W10-D 依据：`$S/pon_campaign/winbox_fix_20261207.md`（sha `%(w10d)s`）。
''' % {
    'fit': fit_sha, 'fsize': fit_size, 'kernel': kernel_sha, 'dtb': dtb_sha,
    'initrd': initrd_sha, 'info': info_sha, 'custom': custom_sha,
    'm62': cpio.get('boot62_base', '?'), 'm63': cpio.get('boot63_prod', '?'),
    'qemu': qemu_sha, 'ba': ba_sha, 'baline': ba_line_sha,
    'lpid': lockrel.get('holder_pid', '?'), 'ssize': serial_size,
    'jg': jg_sha, 'neg': http.get('custom_jg_status', {}).get('http_code', '?'),
    'n1': r_lines_before, 'n2': r_lines_after,
    'r1': r_before, 'r2': r_after,
    'ser': serial_size, 'ser_sha': serial_sha, 'marker': marker_sha,
    'w10d': w10d_sha,
}

l_before = sha(LEDGER)
l_txt = open(LEDGER, encoding='utf-8').read()
if '## Boot #63' in l_txt:
    print('LEDGER already has Boot #63 — not appending twice')
else:
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write('\n' + ledger_section + '\n')
l_after = sha(LEDGER)
with open(B + '/ledger_section_b63.md', 'w', encoding='utf-8') as f:
    f.write(ledger_section)
with open(B + '/logs/ledger_append.json', 'w', encoding='utf-8') as f:
    json.dump({'results_jsonl': {'before': r_before, 'after': r_after,
                                 'lines_before': r_lines_before,
                                 'lines_after': r_lines_after},
               'board_ledger': {'before': l_before, 'after': l_after,
                                'path': LEDGER}}, f, indent=1)

# ---------- Chinese report ----------
serial_sha12 = serial_sha[:12]
report = '''# Boot #63 — W10-D WinBox 空白 PON 页修复真机验证（官方 webfig 资产还原 / 自制 JG 移除；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非凭据行为门 a/b/c 全 PASS；d/e surfaces hash-parity PASS）**。WinBox 空白页根因按 W10-D REA 结论处置：不再走自制 provider 页，恢复官方 WebFig 资产，改用官方 WinBox 4.5 原生 PON 标签（Ethernet 对话框内，`0x1388` 门控由官方 net 对象点亮）。本镜像相对 Boot #62 **仅 webfig 引用关系 3 处变化**（官方 `roteros.info`、官方 `roteros.jg.gz` 符号链接、删除自制 JG），其余全树逐字节相同。
- 挂账两项：**WinBox PON 标签实点 USER-VISIBLE/PENDING-CREDENTIALS**（需用户登录点验；QEMU 已给机器证据）；**CLI/TAB/S1 字面行为 PENDING-CREDENTIALS**（无 `ROS_*`，不伪装）。无 OLT 使 OLT 相关字段诚实缺省。
- 板卡终态 **RUNNING（Boot #63 FIT）**；未触发回滚；单飞锁已释放（FREE）；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot63-w10d.itb` sha256 `%(fit)s` / **%(fsize)d B** |
| kernel | #149 `%(kernel)s` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `%(dtb)s` / 24,213 B（同上） |
| initrd | `%(initrd)s` / 104,424,984 B（关键成员 14/14 + 缺席项/符号链接核验） |
| QEMU 对照 initrd | `%(qemu)s`（与生产 initrd 逐成员对比仅 portinfo.ko 差异） |
| bootargs | 960 B 文件 sha `%(ba)s`、959 B 行 sha `%(baline)s`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = %(fsize)d` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀） |
| 断电 | `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 回读 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder；预检 LOCK_FREE→held，结束释放、flock 探测 FREE |

- **Boot #62→#63 全树差证明**：逐成员树哈希对比（files %(f62)s→%(f63)s）仅 `roteros.info`（`c2106323…`→`%(info)s`）、`roteros.jg.gz` 符号链接（custom→`roteros-570de9d592d71b24.jg.gz`）、删除自制 JG `%(custom)s` 三处；cpio 成员 %(m62)s→%(m63)s（差 1）。其余全部逐字节相同。
- **Hash-parity（QEMU 证据迁移）**：生产 initrd 与 QEMU 已验证 initrd `%(qemu)s` 全成员逐一对比，仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `ed8b6625…` vs 通用 `6281e27c…`）不同；其余成员逐字节相同，含官方 net/parser/主 DB/loader/mproxy/libumsg/`/init`/provider/omcimain。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 + guest 哈希 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard 1/1、串口 %(ssize)d B；主 DB/init/provider/omcimain/launcher/trace/portinfo/net/parser/loader/mproxy/libumsg 全对；官方 webfig 资产在、自制 JG 缺席 |
| b | WebFig/WinBox 资产 | **PASS（文件/HTTP）**；PON 实点 USER-VISIBLE | 官方三件套 HTTP 200 同哈希；symlink→官方 JG；自制 JG 四路缺席、URL HTTP %(neg)s；无自制 PON 页注入 |
| c | provider/omcimain/trace | **PASS** | 哈希与 Boot #62 全同；provider acquire + state 填充；trace preload 标记在；omcimain 无 OLT 自然不启动（同形） |
| d | 官方 CLI | **surfaces PASS；字面行 PENDING-CREDENTIALS** | net/parser/主 DB 与 Boot #62 逐字节相同；print/detail/set/monitor 未执行（无凭据） |
| e | SW-13 | **hash-parity + dbgsh 部分 PASS；TAB/CLI PENDING** | QEMU 48 探针 0 差异、TAB-15 PASS；板上 parser/loader/net 存活、仅映射官方 DB、0 crash |
| f | 台账 | 已写 | `XG040G-PON-WINBOX-001` PARTIAL；板账 Boot #63 |
| g | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康与 guest 哈希

- 串口：`Bytes transferred = %(fsize)d`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 %(crash)s；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 %(ssize)d B（<1 MB）。
- guest：主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`、net `fc7ab1e5…`、parser `7d5843e0…`；loader/mproxy/libumsg 不变；console 目录 `1342177280.mem` 计数 0。
- **webfig 资产**：`roteros.info`=`%(info)s`（116 B）、`roteros-570de9d592d71b24.jg.gz`=`%(jg)s`（947,350 B）、`roteros.jg.gz`→官方 JG；自制 JG `%(custom)s` **不存在**（目录/roteros.info/符号链接//ram/gum.list 四路核验）。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — WebFig/WinBox 资产在线

- guest 目录：官方 JG 947,350 B 与官方 info；符号链接 `roteros.jg.gz -> roteros-570de9d592d71b24.jg.gz`。
- `/ram/gum.list` 由 `roteros.info` 重新生成为官方行（unique 570de9、size 947350；无自制条目）。
- HTTP（管理口）：`/webfig/roteros.info` 200/116 B sha `%(info)s`；`/webfig/roteros.jg.gz` 与 `/webfig/roteros-570de9d592d71b24.jg.gz` 均 200/947,350 B sha `%(jg)s`；`/webfig/%(custom_name)s` 返回 HTTP %(neg)s。
- **无自制 PON 页注入**：自制 JG 是 W10-A `Interfaces→PON` 页载体，现四路缺席；官方 WinBox 4.5 原生 PON 标签（Ethernet 对话框内，`b1388`=5000 门控 + `s1389/u138a/s13ec–s13f5` 字段）为唯一表面。QEMU 机器证据：`m02_pon_tab.png`/`b01_pon.png`/`c04_applied.png`（填充 + 双向写 LOID）；板上实点为 USER-VISIBLE（用户点验）。

### 3.3 行 c — provider/omcimain/trace 仍加载（哈希不变）

- provider `3e4d075f…`、trace `7a384562…`、omcimain `e53e2624…` 与 Boot #62 完全一致；`/pckg/pon/nova/bin/omcimain` 可执行。
- provider 日志仍 `PON objects present after 45s (timer); state acquire`；state 已填充（`wait-optical-signal`/optical no/rx -40.00/phy_ready 1/O1）；pond 常驻、socket 在。
- 串口 `compat: LD_PRELOAD=/trace.so` 标记在（官方 CLI 路径仍加载 trace；WinBox 官方页不再使用 provider）。
- 自然无 OLT：eth5/pon1 carrier=0，官方 net 持 PON@eth5 对象但不 fork/exec omcimain——与 Boot #62 同形，非回归。

### 3.4 行 d/e — 官方 CLI 与 SW-13

- surfaces：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `77810ccc…` 与预检 Boot #62 逐字节相同（未修改官方文件）。
- QEMU：`b63_sw13_compare.json`（sha `%(sw13)s`）48 探针 absent=40/empty=0/table=0、probe_class_mismatches=0、s1_mismatches=0、console_crashed=0、verdict PASS；`b63_tab15_compare.json`（sha `%(tab15)s`）verdict PASS、bad=[]。
- 板上 dbgsh：parser/loader/net 存活；parser maps 仅官方 `1073741824.mem`、无 `1342177280.mem`；`Console has crashed`=0。
- 板上 CLI/TAB/S1 字面行为：PENDING-CREDENTIALS（无 `ROS_*`；SSH 仅 banner，串口非交互 CLI）。

## 4. PENDING-CREDENTIALS（零凭据、零落盘、不猜）

1. WinBox 4.5 → Interfaces → `pon1` → PON 标签实点（用户操作；预期 Status 诚实非 online，身份/QCOM/v7.99/v1.1/OMCC 来自官方 net 对象）。
2. `/interface ethernet pon print / print detail / value-list / terse / set / monitor` 与非法值校验（官方 CLI 认证）。
3. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，读数需认证）。
4. SW-13 48 探针 / TAB-15 / S1 七菜单板上复跑（凭据门；QEMU 已绿）。

## 5. 关键发现

1. **修复面精确**：Boot #62→#63 全树仅 webfig 三处差异（info 内容、JG 符号链接、自制 JG 删除），其余 1327 个文件/链接逐字节相同；cpio 成员 1329→1328（差 1）。「官方文件零修改」成立：官方 JG/info 为原厂资产，本次只恢复引用关系。
2. **WinBox 表面切换**：自制 `Interfaces→PON` 页移除后，官方客户端原生 PON 标签成为唯一 PON 表面；不再依赖自制 provider 对象（其 `0xfe0013` DEAD 标志缺陷仅留档，未实施）。
3. **QEMU→板证据链**：生产 initrd 与 QEMU initrd 仅 portinfo shim 一成员差异；QEMU 的 WinBox 4.5 填充/双向写/SW-13/TAB-15 证据按 hash-parity 适用。
4. **不变式保持**：官方主 DB/net/parser/loader/mproxy/libumsg 全部哈希不变；provider/omcimain/trace 仍在（官方 CLI 路径用）；26 模块载序、0 crash、RAM-only 全部保持。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #63 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（holder pid %(lpid)s kill 后 flock 探测 FREE）；串口 `serial/b63-boot63.log` **%(ssize)d B** sha256 `%(serial_sha)s`；marker `%(marker)s`。
- 回滚路径（未触发）：Boot #62 FIT `xg-md-boot62-w10c.itb` sha256 `791c2ed5…2eea17`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/成员/webfig 全树差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`40_cli_parity/`、`50_webfig/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b63.json`、`row_b63.json`、`ledger_section_b63.md`、`SHA256SUMS`。
- 依据：W10-D `$S/pon_campaign/winbox_fix_20261207.md`（sha `%(w10d)s`）。

（完）
''' % {
    'fit': fit_sha, 'fsize': fit_size, 'kernel': kernel_sha, 'dtb': dtb_sha,
    'initrd': initrd_sha, 'qemu': qemu_sha, 'ba': ba_sha,
    'baline': ba_line_sha, 'f62': diff.get('files_boot62', '?'),
    'f63': diff.get('files_boot63', '?'), 'info': info_sha,
    'custom': custom_sha, 'custom_name': 'roteros-49b6827495d96165.jg.gz',
    'm62': cpio.get('boot62_base', '?'), 'm63': cpio.get('boot63_prod', '?'),
    'neg': http.get('custom_jg_status', {}).get('http_code', '?'),
    'ssize': serial_size,
    'crash': {k: v for k, v in crash.items() if v},
    'jg': jg_sha,
    'sw13': sha(B + '/50_sw13/qemu_b63_sw13.json')[:16]
    if os.path.exists(B + '/50_sw13/qemu_b63_sw13.json') else '?',
    'tab15': sha(B + '/50_sw13/qemu_b63_tab15.json')[:16]
    if os.path.exists(B + '/50_sw13/qemu_b63_tab15.json') else '?',
    'lpid': lockrel.get('holder_pid', '?'), 'serial_sha': serial_sha,
    'marker': marker_sha, 'w10d': w10d_sha,
}
open(B + '/report.md', 'w', encoding='utf-8').write(report)
print('REPORT', B + '/report.md')
print('RESULTS_JSONL', r_lines_before, '->', r_lines_after, r_before[:12],
      '->', r_after[:12])
print('LEDGER', l_before[:12], '->', l_after[:12])
print('ROW', json.dumps(rowd, ensure_ascii=False)[:200])
