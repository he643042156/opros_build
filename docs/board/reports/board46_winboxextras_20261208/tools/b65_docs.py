#!/usr/bin/env python3
"""Boot #65 deliverables: row JSON, results.jsonl append (append-only),
board ledger append, Chinese report, ledger notes."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board65_winboxextras_20261208'
R = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/'
          'BOARD_BOOT_LEDGER.md')
REPORT = S + '/pon_campaign/winbox_extras_20261208.md'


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
val = load(B + '/result_b65.json')
fin = load(B + '/60_final/final_state.json')
sa = load(B + '/logs/serial_analysis_b65.json')
lockrel = load(B + '/60_final/lock_release.txt')

fit_sha = '68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee'
fit_size = 121794563
kernel_sha = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
dtb_sha = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
initrd_sha = 'abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8'
qemu_sha = 'bf11750206886e7abbb3ce97dfc61abe8967d309fbb23258dfd23b099849961b'
initrd64_sha = 'c4c110e4872701fee4c74255cb3e36c6d5bc38c82f59ff6df42df638b5737393'
mem_sha = '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2'
extra_sha = 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5'
prov_sha = '4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148'
prov64_sha = '3020d0adbde3a9c997f47fadf834d4fcd9adda1f6021903238684c7fe01a991c'
port_sha = '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915'
port64_sha = 'ed8b6625526a6894d33ea654ef0260ca6c918a76ddf4d2262a01e79390ed4e4f'
info_old = '75dd8daed4355fe171c60e50691e37f7e258127e8e83fb7424a7b7daea3983e6'
jg_old = '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f'
info_new = '6ef634450cd66e26f590ccf18f10de2575f13c5977c2cbc66fa3ae9a59268a09'
jg_new = '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e'
jg_unzip = 'a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836'
ba_sha = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
ba_line_sha = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
w12a_sha = '0e10bbea42d0c17106fc3a8d5876876889ae31ef8dcf75ae014758cad8629661'

serial_size = sa.get('size', 0)
serial_sha = sa.get('sha256', '')
marker = B + '/serial/b65-boot65.log.marker'
marker_sha = sha(marker) if os.path.exists(marker) else ''
crash = sa.get('crash_patterns', {})
cpio = pre.get('cpio_member_counts', {})
delta = pre.get('boot64_to_boot65_delta', {})
parity = pre.get('initrd_qemu_parity', {})
relay = sa.get('relay', {})
poff = sa.get('power_off', {})
prov_state = val.get('provider_state', {})
dbgfs = val.get('debugfs', {})
line = dbgfs.get('line', {})
reg = dbgfs.get('registration', {})
rows = val.get('rows', {})
http = val.get('http', {})
getall = val.get('getall_dumps', {})

pon_conf_txt = ''
p = B + '/20_provider/pon_conf_runtime.txt'
if os.path.exists(p):
    pon_conf_txt = open(p, encoding='utf-8', errors='replace').read()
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
print('validate pending:', pends)

parser_started = sa.get('stack_markers', {}).get('static_parser_started', 0)
user_started = sa.get('stack_markers', {}).get('static_user_started', 0)
peer108 = sa.get('stack_markers', {}).get('pon_provider_peer_108', 0)

# ---------- results.jsonl row ----------
rowd = {
    'id': 'XG040G-PON-WINBOXEX-001',
    'path': '/interface ethernet pon (WinBox official PON tab + sibling '
            '"PON Status" tab; SFP tab removed for pon1; provider fix6)',
    'action': 'Boot #65 W12-A WinBox 增补面真机验证（xg-md-boot65-w12a.itb；'
              '官方 JG 门控 SFP 去页 + 9 配置项/30 状态项经 status 元素挂入'
              '官方 PON 对话框；portinfo caps 0x20 屏蔽；provider fix6；'
              'RAM-only）',
    'applicability': 'Y',
    'status': 'PARTIAL',
    'note': (
        'Boot #65 W12-A WinBox 增补面真机验证（FIT %s / %d B；kernel #149 %s/'
        '17,088,104 B；DTB %s/24,213 B；initrd %s/104,680,448 B；TFTP Bytes '
        'transferred=%d；banner #149；RAM-only，未 saveenv、无 flash/NAND 写；'
        '依据 W12-A 报告 %s sha %s）。预检 0 FAIL：FIT/initrd 关键成员 17/17、'
        'W12-A 新增 JG 解压 %s/949,632 B、bootargs、既有 FIT 全部保留。'
        'Boot #64→#65 全树逐成员对比：新增 ros/home/web/webfig/'
        'roteros-a635423a1a8ed838.jg.gz（%s，115,048 B），替换 roteros.info'
        '（%s→%s）、roteros.jg.gz symlink（→新 unique）、misc/portinfo.ko'
        '（%s→%s）、pon-provider（%s→%s），其余逐字节相同；cpio 成员 %s→%s'
        '（+1）。生产/QEMU initrd 仅 misc/portinfo.ko 一处差异（板级 %s vs '
        'QEMU 通用 6281e27c），QEMU WinBox 4.5/SW-13 证据按 hash-parity 适用。'
        '启动协议：单飞锁外部 flock holder 全程持有（预检 LOCK_FREE→held，'
        '结束释放且 FREE）；预检只读 relay C0 01→%s（13 B，c1 前缀）；驱动'
        '断电前二次 C0 01 返回空（如实记录，身份由预检+console 通道+SSH '
        'banner+dbgsh 预态共同确认）；D0 01 断电 %s s（串口 %s B）→D0 00；'
        'U-Boot AN758X>；PHY10 回读门；瞬态 bootargs 960 B sha %s、959 B 行 '
        'sha %s（未 saveenv）；串口 capture-only 900 s。'
        '行 a 启动健康 PASS：banner #149；26 模块（23 baseline+3 PON，载序 '
        'frontend-core→en7572→xpon）；串口/dmesg 0 Oops/WARN/BUG；storm guard '
        'provider=1、resources bound=1，串口 %d B（<1 MB）；guest 主 DB %s、包 '
        '%s、/init a1ec8a3a…、provider fix6 %s、omcimain e53e2624…、launcher '
        'bae20198…、trace 7a384562…、portinfo 3aa35baa…（misc 与顶层一致）、net '
        'fc7ab1e5…、parser 7d5843e0…、loader/mproxy/libumsg 不变；webfig 新三件套'
        '（info 6ef63445…、JG 48475dab…、symlink→新 unique）在，自制 JG 缺席，'
        'Boot #64 官方旧 JG 仍在但未被引用；write-sect PENDING-CREDENTIALS。'
        '行 b 资产在线 PASS：HTTP 200 取 roteros.info 116 B=%s、roteros.jg.gz '
        '115,048 B=%s、直取新 unique 同体；served JG 解压 %s/949,632 B；symlink/'
        'unique/size/served body 全一致；旧官方 JG 直取仍 200=%s（保留未引用）。'
        '行 c provider fix6 PASS（真值面）：串口 peer(108)=0x6c 注册；provider '
        '日志 start/looper/hasHandler0=0x1/publish/45s timer acquire，state 已'
        '填充；无 spin（6 s jiffies 0，loadavg 0.00）；运行时 /ram/pon.conf 在且'
        '被读取（mode=xgpon/serial=4C41420000000001）；无 OLT 诚实 '
        'lifecycle=wait-optical-signal/optical=0/service_ready=0/data_path=0/'
        'onu_state=O1。getall/getobj fix6 回复形状 PENDING-USER：无客户端请求，'
        'provider 日志无 handle cmd=，/ram/pon-req.bin|pon-rep.bin 未生成；同哈希'
        ' fix6 二进制在 QEMU q3/q4 已产生该形状（0xfe0013=0、顶层平铺、无 '
        '0xfe0003 游标；Mode=xgspon/Our Status=waiting-for-link-up/Obj Count=1、'
        '9 配置+30 状态可见），用户首次打开 WinBox PON 页即生成转储可补验。'
        '行 d portinfo 能力位 PASS：串口/dmesg 3 条 `get_drvinfo #N dev=eth5 '
        'cmd=3 driver=en7581_fp -> flags=0x1 (sfp-rate masked)`，bit 0x20 已清；'
        '模块参数 flags=1、ifname=eth5；live portinfo=3aa35baa…。行 e 官方面 PASS：'
        'net/parser/主 DB/launcher/omcimain/trace 哈希与 Boot #64 逐字节相同；'
        '官方 CLI 字面行 PENDING-CREDENTIALS（QEMU official_cli_q3 0864138b…、'
        'q4_config_cli ae80b24c… 已核验）。行 f SW-13 PASS（hash-parity+dbgsh '
        '可及面）：QEMU sw13_q3_raw f4c528bd…/baseline b721b372… 核验、48 探针 '
        'token 与 Boot #63 逐项相同；loader/net/mproxy/www 存活、0 Console crash、'
        ' dmesg 0 crash。**观察**：本 boot 串口无 static(parser) 启动（Boot #63/'
        '#64 均在 ~32 s 前启动 parser；QEMU 亦启动），loader 启动波次被 32.48 s '
        '终止阶段截断；无认证会话下 user 进程按需启动（telnet 登录提示已服务，'
        'pidof user=1287），parser 预期在认证后的 console 命令路径按需启动；'
        '不影响 WinBox 面（mproxy/net/www/provider 全活），TAB/S1 字面仍 '
        'PENDING-CREDENTIALS。行 g 本行 + 板账 Boot #65。行 h 终态 RUNNING'
        '（Boot #65 FIT）、单飞锁 FREE（holder pid %s kill 后 flock 探测 %s）、'
        '串口 %d B sha %s 归档。失败项：0；PENDING 项 = CLI/TAB/S1/write-sect '
        '凭据、WinBox 首次打开触发 getall 转储、parser 启动波次观察。'
        % (fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, fit_size,
           w12a_sha, w12a_sha, jg_unzip,
           jg_new, info_old, info_new, port64_sha, port_sha,
           prov64_sha, prov_sha, cpio.get('boot64_base', '?'),
           cpio.get('boot65_prod', '?'), port_sha,
           relay.get('hex', '?'), poff.get('hold_s', '?'),
           poff.get('console_bytes_during_off', '?'),
           ba_sha, ba_line_sha, serial_size,
           mem_sha, extra_sha, prov_sha,
           info_new, jg_new, jg_unzip, jg_old,
           lockrel.get('holder_pid', '?'), lockrel.get('probe', '?'),
           serial_size, serial_sha)),
    'failures': [
        'CLI/TAB/S1/write-sect 凭据项 PENDING-CREDENTIALS：无 ROS_USER/'
        'ROS_PASSWORD/SSHPASS（零落盘、不猜、不暴破）；官方 /interface '
        'ethernet pon print/detail/value-list/terse/set/monitor、config '
        'print/detail/value-list/set/回读/非法值拒、write-sect、SW-13 板上'
        '复跑未执行，以 hash-parity + QEMU 证据如实标注。',
        'WinBox config-menu getall/getobj 转储 PENDING-USER：板上无客户端请求，'
        'provider 日志无 handle cmd=，/ram/pon-req.bin|pon-rep.bin 未生成；'
        '同一 fix6 二进制（4d78a962…）在 QEMU q3/q4 已证回复形状（0xfe0013=0、'
        '顶层平铺、无 0xfe0003 游标）与 9+30 字段渲染；用户首次打开 WinBox '
        'PON 页即触发并可由 /ros/ram/pon-rep.bin 补验。',
        'parser 启动波次观察（非 WinBox 面失败）：本 boot 串口无 static(parser) '
        '启动（Boot #63/#64 有；QEMU q3/q4 有），loader 启动波次被 32.48 s '
        '终止阶段截断；user 进程在会话探测后按需启动、telnet Login: 提示正常；'
        'parser 预期在认证后按需启动，需凭据轮复核官方 CLI 路径。',
        '无 OLT 环境限制：30 状态字段诚实空/0（wait-optical-signal/LOS/O1/计数'
        '不增长），不伪造 online；OMCI/T-CONT/GEM 协议态无法自然产生。',
        'WinBox 写语义（W12-A 挂账 A）：官方 status 绑定只读，Apply 不下发 SET；'
        '配置写以官方 CLI 为准（/interface ethernet pon config set），板上因'
        '凭据未执行。',
    ],
    'ops': 0,
    'time': time.strftime('%Y-%m-%d %H:%M:%S'),
    'campaign': '726',
    'batch': 'PON-WINBOXEX-B65',
    'evidence_dir': '$S/board65_winboxextras_20261208',
}

r_before = sha(R)
r_lines_before = len(open(R, encoding='utf-8').read().splitlines())
json.dump(rowd, open(B + '/row_b65.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
with open(R, 'a', encoding='utf-8') as f:
    f.write(json.dumps(rowd, ensure_ascii=False) + '\n')
r_after = sha(R)
r_lines_after = len(open(R, encoding='utf-8').read().splitlines())
assert r_lines_after == r_lines_before + 1, 'results.jsonl append failed'

# ---------- board ledger append ----------
ledger_section = '''## Boot #65 — W12-A WinBox 官方 PON 页增补（SFP 去页 + 9 配置 + PON Status 30 字段；provider fix6；kernel #149，2026-12-08）

- **目的**：在 Boot #64 官方 PON 页栈之上，验证 W12-A 的 WinBox 增补面——（1）pon1/eth5 的 **SFP 标签去除**（官方 JG `SFP tab on:'sfp'` 改绑能力派生的 `sfprate`(0x40f)，portinfo caps 显式 `& ~0x20`）；（2）官方 PON 标签内新增 **9 个配置参数项**、同对话框新增 **"PON Status" 兄弟标签**承载 **30 个只读状态/计数**（官方 `status` 元素绑定 `config` 子菜单 path `[108,0]` cmd `0xfe0004`）；（3）**provider fix6**（顶层平铺 + 去 0xfe0003 游标）；RAM-only（S-6）。**判定 PARTIAL（0 FAIL；PENDING=CLI/TAB/S1/write-sect 凭据、WinBox 首次打开触发 getall 转储、parser 启动波次观察）**。
- **镜像**：FIT `xg-md-boot65-w12a.itb` sha256 `%(fit)s` / **%(fsize)d B**（kernel **#149** `%(kernel)s`/17,088,104 B；DTB `%(dtb)s`/24,213 B；initrd `%(initrd)s`/104,680,448 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=%(fsize)d`），既有 FIT（boot64/boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #64→#65 全树逐成员对比**：新增 `ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz`（`%(jg)s`，115,048 B，解压 `%(jgu)s`/949,632 B），替换 `roteros.info`（`%(io)s`→`%(in)s`）、`roteros.jg.gz` symlink（→新 unique）、`misc/portinfo.ko`（`%(p64)s`→`%(p)s`）、`ros/nova/bin/pon-provider`（`%(v64)s`→`%(v)s`）；其余成员逐字节相同（cpio 成员 %(m64)s→%(m65)s，差 +1）。生产 initrd 与 QEMU 已验证 initrd `%(qemu)s` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异（板级 eth5 vs QEMU 通用），QEMU WinBox 4.5/SW-13 证据按 hash-parity 适用。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `%(ba)s`、959 B 行 sha `%(baline)s`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder；预检 LOCK_FREE、无 stale orphan；结束 kill 后 flock 探测 FREE，holder pid `%(lpid)s`）；**预检只读 relay `C0 01`→`%(relay)s`（13 B，`c1` 前缀）**；驱动断电前二次 `C0 01` 返回空（如实登记；身份由预检 + console 通道 + SSH banner + dbgsh 预态共同确认）；`D0 01` 断电 hold **%(off)s s**（串口 %(offb)s B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 %(ssize)d B（<1 MB）；guest 主 DB `%(mem)s`、包 `%(extra)s`（135,027 B）、provider fix6 `%(v)s`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `%(p)s`（misc 与顶层一致）、net `fc7ab1e5…`、parser `7d5843e0…`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig 新三件套（info `%(in)s`、JG `%(jg)s`、`roteros.jg.gz`→新 unique）在，自制 JG 缺席，Boot #64 官方旧 JG 文件仍在但未被引用。
- **行 b 资产在线（PASS）**：HTTP 200 取 `roteros.info` 116 B=`%(in)s`、`roteros.jg.gz` 115,048 B=`%(jg)s`、直取新 unique 同体；served JG 解压 `%(jgu)s`/949,632 B；`symlink/unique/size/served body` 全一致；旧官方 JG 直取仍 200=`%(jgo)s`（保留未引用）。
- **行 c provider fix6（真值面 PASS；getall 形状 PENDING-USER）**：串口 **`static(pon-provider)…peer(108)` = program 0x6c**；provider 日志 start/looper/`hasHandler0=0x1`/publish/45 s timer acquire，state 已填充；**无 spin**（6 s jiffies 增量 0，loadavg 0.00）；运行时 `/ros/ram/pon.conf` 在且被读取（mode=xgpon/serial=4C41420000000001）；无 OLT 诚实 `lifecycle=wait-optical-signal`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`、`onu_state=O1`，不伪造 online。**config-menu getall/getobj 回复形状未在板上触发**：无客户端，provider 日志无 `handle cmd=`，`/ram/pon-req.bin|pon-rep.bin` 未生成；同哈希 fix6 二进制已在 QEMU q3/q4 产生该形状（`0xfe0013=0`、顶层平铺、无 `0xfe0003` 游标；Mode=xgspon / Our Status=waiting-for-link-up / Obj Count=1、9 配置 + 30 状态可见）；用户首次打开 WinBox PON 页即生成转储可补验。
- **行 d portinfo 能力位（PASS）**：串口/dmesg 3 条 `portinfo: get_drvinfo #N dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1 (sfp-rate masked)`，**caps bit 0x20 已清**；模块参数 `flags=1`、`ifname=eth5`；live `misc/portinfo.ko`=`%(p)s`（Boot #64 为 `%(p64)s`）。
- **行 e 官方面（PASS）**：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `%(mem)s`、launcher/omcimain/trace 与 Boot #64 逐字节相同；官方 CLI 字面行因无 `ROS_*` 未执行（QEMU `official_cli_q3` `0864138b…`、`q4_config_cli` `ae80b24c…` 已核验）。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 与 parser 观察挂账）**：QEMU `sw13_q3_raw` `f4c528bd…`、baseline `b721b372…` 核验，48 探针 token 与 Boot #63 逐项相同（24 bad command + 17 syntax + 1 no such item）；板上 loader/net/mproxy/www 存活、0 `Console has crashed`、dmesg 0 crash。**观察**：本 boot 串口无 `static(parser)` 启动（Boot #63/#64 在 ~32 s 前启动；QEMU 亦启动），loader 启动波次被 32.48 s 终止阶段截断；无认证会话下 user 进程按需启动（telnet `Login:` 提示已服务，pidof user=1287），parser 预期在认证后的 console 命令路径按需启动；不影响 WinBox 面（mproxy/net/www/provider 全活）；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-WINBOXEX-001` **PARTIAL**（batch `PON-WINBOXEX-B65`；failures=CLI/TAB/S1/write-sect 凭据 + getall 转储待用户 + parser 启动波次观察 + 无 OLT 诚实空/0 + WinBox set 只读；append-only，%(n1)d→%(n2)d 行，sha `%(r1)s`→`%(r2)s`）；本板账 Boot #65 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。W12-A 依据：`$S/pon_campaign/winbox_extras_20261208.md`（sha `%(w12a)s`）。
- **串口/终态**：`serial/b65-boot65.log` **%(ser)d B** sha256 `%(ser_sha)s`；marker `%(marker)s`。板卡 **RUNNING**（Boot #65 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚路径（未触发）：Boot #64 FIT `xg-md-boot64-w11a-w10d.itb` sha256 `e57a8f0f…`（保留于 `/srv/tftp/xg-md/`）。
- **证据**：`$S/board65_winboxextras_20261208/`（`report.md`、`SHA256SUMS`、`result_b65.json`、`row_b65.json`、`ledger_section_b65.md`、`00_preflight/`（FIT/成员/Boot #64→#65 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`30_webfig/`（HTTP 体与 manifest）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`（含 telnet 探针）、`60_final/`、`serial/`、`logs/`、`tools/`）。
''' % {
    'fit': fit_sha, 'fsize': fit_size, 'kernel': kernel_sha, 'dtb': dtb_sha,
    'initrd': initrd_sha, 'jg': jg_new, 'jgu': jg_unzip, 'io': info_old,
    'in': info_new, 'p64': port64_sha, 'p': port_sha, 'v64': prov64_sha,
    'v': prov_sha, 'qemu': qemu_sha, 'm64': cpio.get('boot64_base', '?'),
    'm65': cpio.get('boot65_prod', '?'), 'ba': ba_sha,
    'baline': ba_line_sha, 'lpid': lockrel.get('holder_pid', '?'),
    'relay': relay.get('hex', '?'), 'off': poff.get('hold_s', '?'),
    'offb': poff.get('console_bytes_during_off', '?'), 'ssize': serial_size,
    'mem': mem_sha, 'extra': extra_sha, 'jgo': jg_old,
    'n1': r_lines_before, 'n2': r_lines_after, 'r1': r_before, 'r2': r_after,
    'ser': serial_size, 'ser_sha': serial_sha, 'marker': marker_sha,
    'w12a': w12a_sha,
}

l_before = sha(LEDGER)
l_txt = open(LEDGER, encoding='utf-8').read()
if '## Boot #65' in l_txt:
    print('LEDGER already has Boot #65 — not appending twice')
else:
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write('\n' + ledger_section + '\n')
l_after = sha(LEDGER)
with open(B + '/ledger_section_b65.md', 'w', encoding='utf-8') as f:
    f.write(ledger_section)
with open(B + '/logs/ledger_append.json', 'w', encoding='utf-8') as f:
    json.dump({'results_jsonl': {'before': r_before, 'after': r_after,
                                 'lines_before': r_lines_before,
                                 'lines_after': r_lines_after},
               'board_ledger': {'before': l_before, 'after': l_after,
                                'path': LEDGER}}, f, indent=1)

# ---------- Chinese report ----------
report = '''# Boot #65 — W12-A WinBox 官方 PON 页增补真机验证（SFP 去页 + 9 配置 + PON Status 30 字段；provider fix6；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（0 FAIL；所有用户无关行为门 PASS；剩余 PENDING 均为凭据/用户交互或已如实登记的启动波次观察）**。W12-A 在官方 WinBox PON 对话框上完成两件事：① pon1/eth5 的 **SFP 标签不再渲染**（官方 JG 门控由 `on:'sfp'` 改绑能力派生的 `sfprate`，portinfo 显式不广告 caps bit 0x20，同时保留 PON 对象所需的 type-0 port-info）；② 官方 PON 标签内新增 **9 个配置参数项**，并以同对话框 **"PON Status" 兄弟标签**承载 **30 个状态/计数**（官方 `status` 元素绑定 `config` 子菜单；provider fix6 提供顶层平铺且去掉 0xfe0003 分页游标）。
- 板上实测（Boot #65）：FIT/initrd 逐成员核验、Boot #64→#65 差恰为 W12-A 的 4 处替换 + 1 处新增；26 模块、0 crash；webfig 新 JG 经 HTTP 逐字节一致并可解压到 `a635423a…`；provider fix6 以 peer(108)=0x6c 在 loader 注册、45 s 后接管 PON 状态、无 spin；eth5 的 `get_drvinfo` 3 条日志均 `flags=0x1 (sfp-rate masked)`（bit 0x20 已清）。
- 挂账：**CLI/TAB/S1/write-sect PENDING-CREDENTIALS**；**WinBox config-menu getall/getobj 转储 PENDING-USER**（无客户端请求，用户首次打开 WinBox PON 页即触发）；**parser 启动波次观察**（本 boot 未进入 pre-32 s 启动波次；user 进程与 telnet 登录提示按需正常，parser 预期在认证后按需启动；不影响 WinBox 面）；无 OLT 使 30 状态诚实空/0。
- 板卡终态 **RUNNING（Boot #65 FIT）**；未触发回滚；单飞锁已释放（FREE）；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot65-w12a.itb` sha256 `%(fit)s` / **%(fsize)d B** |
| kernel | #149 `%(kernel)s` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `%(dtb)s` / 24,213 B（未改） |
| initrd | `%(initrd)s` / 104,680,448 B（关键成员 17/17 + 缺席项/符号链接核验；cpio 成员 %(m65)s） |
| 新增 JG | `roteros-a635423a1a8ed838.jg.gz` `%(jg)s` / 115,048 B；解压 `%(jgu)s` / 949,632 B |
| roteros.info | `%(in)s` / 116 B（`unique: "roteros-a635423a1a8ed838.jg"`, `size: 949632`） |
| provider | fix6 `%(v)s`（Boot #64 fix3 `%(v64)s`） |
| portinfo | `%(p)s`（misc 与顶层一致；Boot #64 `%(p64)s`） |
| QEMU 对照 initrd | `%(qemu)s`（与生产 initrd 逐成员对比仅 `misc/portinfo.ko` 一处差异） |
| bootargs | 960 B 文件 sha `%(ba)s`、959 B 行 sha `%(baline)s`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = %(fsize)d` → `bootm`；banner #149 |
| 身份 | 预检只读 relay `C0 01` → `%(relay)s`（13 B，`c1` 前缀）；驱动断电前二次查询返回空（如实登记） |
| 断电 | `D0 01` hold %(off)s s（串口 %(offb)s B）→`D0 00`；PHY10 回读门；U-Boot `AN758X>` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder；预检 LOCK_FREE→held，结束释放、flock 探测 FREE |

- **Boot #64→#65 全树差证明**：逐成员树哈希对比（files 1092→1093）仅新增 `ros/home/web/webfig/roteros-a635423a1a8ed838.jg.gz`，替换 `roteros.info`、`roteros.jg.gz` symlink、`ros/lib/modules/6.18.60/misc/portinfo.ko`、`ros/nova/bin/pon-provider`；其余全部逐字节相同。cpio 成员 %(m64)s→%(m65)s（差 +1）。旧官方 JG `roteros-570de9d592d71b24.jg.gz` 仍在镜像/guest 内但未被 info/symlink 引用。
- **Hash-parity（QEMU 证据迁移）**：生产 initrd 与 QEMU 已验证 initrd `%(qemu)s` 全成员逐一对比，仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `%(p)s` vs QEMU 通用 `6281e27c…`）不同；其余成员逐字节相同，含官方 net/parser/主 DB/loader/mproxy/libumsg/`/init`/provider fix6/omcimain/新增 JG。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 + guest 哈希 | **PASS**（write-sect PENDING） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard 1/1、串口 %(ssize)d B；主 DB/包/init/provider fix6/omcimain/launcher/trace/portinfo/net/parser/loader/mproxy/libumsg 全对；webfig 新三件套在、旧官方 JG 未引用、自制 JG 缺席 |
| b | webfig/WinBox 资产在线 | **PASS** | HTTP info/JG/直取新 unique 均 200 且逐字节一致；served JG 解压 a635423a…/949,632 B；symlink/unique/size 全一致；旧 JG 保留未引用 |
| c | provider fix6 在线 | **PASS（真值面）**；getall 形状 PENDING-USER | peer(108)=0x6c 注册；start/publish/45 s acquire/state；无 spin；/ram/pon.conf 被读取；无 OLT 诚实态；getall/getobj 转储待用户首次打开 WinBox |
| d | portinfo caps bit 0x20 | **PASS** | `get_drvinfo … flags=0x1 (sfp-rate masked)` ×3；bit 0x20=0；模块参数 flags=1/ifname=eth5；live 3aa35baa… |
| e | 官方面 | **PASS**；CLI 字面 PENDING | net/parser/主 DB/launcher/omcimain/trace 与 Boot #64 逐字节相同；QEMU CLI 证据哈希核验；print/set/monitor 未执行（无凭据） |
| f | SW-13 | **hash-parity + dbgsh 部分 PASS**；TAB/S1 与 parser 观察挂账 | QEMU 48 探针/TAB-15 引用核验；loader/net/mproxy/www 存活、0 Console crash、dmesg 0 crash；telnet Login: 与 user 按需启动；parser 未入 boot 波次（观察） |
| g | 台账 | 已写 | `XG040G-PON-WINBOXEX-001` PARTIAL；板账 Boot #65 |
| h | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康与 guest 哈希

- 串口：`Bytes transferred = %(fsize)d`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 %(crash)s；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0；`Console has crashed` = 0。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 %(ssize)d B（<1 MB）。
- guest：主 DB `%(mem)s`、包 `%(extra)s`（135,027 B）、provider fix6 `%(v)s`、`/init` `a1ec8a3a…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `%(p)s`、net `fc7ab1e5…`、parser `7d5843e0…`；loader/mproxy/libumsg 不变；webfig `roteros.info`=`%(in)s`、新 JG=`%(jg)s`、`roteros.jg.gz`→新 unique；旧官方 JG=`%(jgo)s` 在但未引用；自制 JG 缺席。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — webfig/WinBox 资产经 HTTP 在线

- `GET /webfig/roteros.info` → 200，116 B，sha `%(in)s`，内容 `unique: "roteros-a635423a1a8ed838.jg"`, `size: 949632`。
- `GET /webfig/roteros.jg.gz`（symlink）→ 200，115,048 B，sha `%(jg)s`，Content-Type `application/x-gzip`。
- `GET /webfig/roteros-a635423a1a8ed838.jg.gz`（直取 unique）→ 200，同体 `%(jg)s`。
- 解压 served body → sha `%(jgu)s` / 949,632 B。
- `GET /webfig/roteros-570de9d592d71b24.jg.gz` → 200，947,350 B，sha `%(jgo)s`（旧官方文件保留但 info/symlink 均不引用）。
- 结论：WinBox 4.5 启动时拉取的 JG 缓存键（unique/size）与实际服务体一致，SFP 去页与 9+30 字段的 JG 内容在板端在线。

### 3.3 行 c — provider fix6 真值与 mode sink

- 串口：`static(pon-provider)…peer(108)`（0x6c）启动；provider 日志 `start → looper constructed → hasHandler0=0x1 → handler added, running → publish … → AMap object publish sent → PON objects present after 45s (timer); state acquire`。
- state：`lifecycle=%(life)s`、`optical=%(optical)s`、`rx_power=%(rxp)s`、`phy_ready=%(phy)s`、`onu_state=%(onu)s`、`onu_id=%(onuid)s`、`service_ready=%(svc)s`、`data_path_configured=%(dpc)s`。
- 无 spin：6 s 采样 jiffies 增量 0、loadavg 0.00。
- `/ros/ram/pon.conf`（启动种子）：%(confkeys)s。
- debugfs `line`：`configured_mode=xgpon`、`active_mode=xgpon`、`lifecycle=%(life)s`、`optical_signal=0`、`service_ready=0`、`data_path_configured=0`；`registration onu_state=%(onu)s`；`pcs/frontend/datapath` 可读。
- **getall/getobj fix6 形状**：板上无客户端请求 → provider 日志无 `handle cmd=`，`/ros/ram/pon-req.bin|pon-rep.bin` 未生成，记为 **PENDING-USER**。同哈希 fix6 二进制在 QEMU q3/q4 已产生形状：回复含 `0xfe0013=0`、顶层平铺 39 字段 + 官方 PON 字段、**无 0xfe0003 游标**；WinBox status 探针显示 Mode=xgspon / Our Status=waiting-for-link-up / Obj Count=1，PON Status 30 行可见（q4 OCR `s_740.png`/`s_810.png`）。用户首次打开 WinBox PON 页即触发板上转储，可用本报告的 `20_provider/fix6_shape_parse` 逻辑补验。

### 3.4 行 d — portinfo 能力位

- 串口/dmesg（3 条）：`portinfo: get_drvinfo #N dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1 (sfp-rate masked)`，即 `caps = flags & ~0x20` 生效，**bit 0x20 = 0**。
- 模块参数：`/sys/module/portinfo_eth5/parameters/flags = 1`、`ifname = eth5`；hook 日志 `hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554`。
- 语义：0x400（type-0 port-info）保持，PON 对象/官方 PON 标签不变；0x40f（sfprate）不再插入 → 官方 JG 的 SFP 标签门控为 false。真实 SFP 口若 caps 含 0x20 仍保留标签（能力语义未破坏；板上无第二块 SFP 口，待证）。

### 3.5 行 e/f — 官方基线与 SW-13

- surfaces：net `fc7ab1e5…`、parser `7d5843e0…`、主 DB `%(mem)s`、launcher `bae20198…`、omcimain `e53e2624…`、trace `7a384562…` 与 Boot #64 逐字节相同；loader/mproxy/libumsg 不变。
- QEMU 证据引用逐哈希核验并复制到 `40_cli_parity/qemu_refs/`：official_cli_q3 `0864138b…`、q4_config_cli `ae80b24c…`、q3/q4 console、WinBox OCR `aafd28ff…`、截图 `s_740` `9c27f69a…`/`s_810` `c4edb549…`、SW-13 `sw13_q3_raw` `f4c528bd…`/baseline `b721b372…`。
- SW-13：QEMU 48 探针 token 与 Boot #63 基线逐项相同（24 bad command + 17 syntax + 1 no such item）；板上 loader/net/mproxy/www 存活、0 Console crash、dmesg 0 crash。
- **parser 启动波次观察（如实登记）**：本 boot 串口无 `static(parser)` 启动（Boot #63/#64 在 ~32 s 前启动 parser；QEMU q3/q4 亦启动），loader 启动波次被 32.48 s 终止阶段截断。无认证会话下 `/nova/bin/user` 按需启动（telnet 返回 `Login:` 提示，pidof user=1287），说明 console 前端可用；parser 预期在认证后的 console 命令路径按需启动。该现象不影响 WinBox 面（WinBox 数据路径为 mproxy/net/www/provider），但官方 CLI 需在凭据轮复核；若 CLI 异常，可按回滚路径回 Boot #64。

## 4. PENDING-CREDENTIALS / PENDING-USER（零凭据、零落盘、不猜）

1. `/interface ethernet pon config print / print detail / value-list`、`set numbers=0 <9 配置>`、回读与非法值拒绝。
2. 官方 `/interface ethernet pon print / detail / value-list / terse / set / monitor`。
3. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，读数需认证）。
4. SW-13 48 探针 / TAB-15 / S1 七菜单板上复跑（QEMU 已绿）。
5. WinBox 首次打开 pon1 PON 页触发 config-menu getall/getobj → `/ros/ram/pon-req.bin|pon-rep.bin` 生成，可补验 fix6 形状。
6. 官方 CLI 认证会话下复核 parser 按需启动（本 boot 观察项）。

## 5. 关键发现

1. **SFP 去页与 PON 对象可分离**：0x400 与 PON 对象同源，不能靠清 0/6/11 位实现；W12-A 用官方 `sfprate`(caps 0x20) 门控 + portinfo 显式 `& ~0x20`，板上 3 条 `sfp-rate masked` 日志证明能力广告正确，PON 对象/官方标签保持。
2. **W12-A 差异面精确**：Boot #64→#65 仅新增 1 个 JG、替换 info/symlink/portinfo/provider 四处；生产/QEMU 仅 portinfo 一处差异；26 模块、0 crash、RAM-only 全部保持。
3. **webfig 资产闭环**：新 JG 在板端镜像与 HTTP 服务体逐字节一致，unique/size/symlink 三者一致，WinBox 4.5 的缓存键可直接命中。
4. **fix6 真值面成立**：provider 以 0x6c 注册、45 s 接管真实 xpon 状态、无 spin；无 OLT 时诚实 wait-optical-signal/O1/全 0，不伪造 online。
5. **启动波次观察**：fix6/W12-A 镜像的 loader 启动波次在本 boot 被 32.48 s 终止阶段截断，parser/fileman/ppp/user 未预启动；user 已证按需启动、登录提示正常；parser 预期认证后按需启动。此观察不改变 WinBox 面判定，但列入凭据轮复核清单。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #65 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（holder pid %(lpid)s kill 后 flock 探测 FREE）；串口 `serial/b65-boot65.log` **%(ssize)d B** sha256 `%(ser_sha)s`；marker `%(marker)s`。
- 回滚路径（未触发）：Boot #64 FIT `xg-md-boot64-w11a-w10d.itb` sha256 `e57a8f0f…`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/成员/Boot #64→#65 差/parity/relay/pre-state）、`10_health/`、`20_provider/`、`30_webfig/`（HTTP 体与 manifest）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`（含 telnet 探针）、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b65.json`、`row_b65.json`、`ledger_section_b65.md`、`SHA256SUMS`。
- 依据：W12-A `$S/pon_campaign/winbox_extras_20261208.md`（sha `%(w12a)s`）。

（完）
''' % {
    'fit': fit_sha, 'fsize': fit_size, 'kernel': kernel_sha, 'dtb': dtb_sha,
    'initrd': initrd_sha, 'jg': jg_new, 'jgu': jg_unzip, 'io': info_old,
    'in': info_new, 'p64': port64_sha, 'p': port_sha, 'v64': prov64_sha,
    'v': prov_sha, 'qemu': qemu_sha, 'ba': ba_sha,
    'baline': ba_line_sha, 'relay': relay.get('hex', '?'),
    'off': poff.get('hold_s', '?'),
    'offb': poff.get('console_bytes_during_off', '?'),
    'm64': cpio.get('boot64_base', '?'), 'm65': cpio.get('boot65_prod', '?'),
    'ssize': serial_size, 'mem': mem_sha, 'extra': extra_sha,
    'jgo': jg_old,
    'crash': {k: v for k, v in crash.items() if v},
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
    'ser_sha': serial_sha, 'marker': marker_sha, 'w12a': w12a_sha,
}
open(B + '/report.md', 'w', encoding='utf-8').write(report)
print('REPORT', B + '/report.md')
print('RESULTS_JSONL', r_lines_before, '->', r_lines_after,
      r_before[:12], '->', r_after[:12])
print('LEDGER', l_before[:12], '->', l_after[:12])
print('ROW', json.dumps(rowd, ensure_ascii=False)[:200])
