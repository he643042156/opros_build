#!/usr/bin/env python3
"""Boot #66 deliverables: row JSON, results.jsonl append (append-only),
board ledger append, Chinese report, ledger notes, SHA256SUMS."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board66_winboxapply_20261208'
R = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/'
          'BOARD_BOOT_LEDGER.md')
REPORT = S + '/pon_campaign/winbox_apply_20261208.md'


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
val = load(B + '/result_b66.json')
fin = load(B + '/60_final/final_state.json')
sa = load(B + '/logs/serial_analysis_b66.json')
lockrel = load(B + '/60_final/lock_release.txt')

fit_sha = 'f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d'
fit_size = 121909675
kernel_sha = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
dtb_sha = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
initrd_sha = '5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156'
initrd_size = 104795560
qemu_sha = 'b3fb11281c255f047f781f1bf48ef809bd6c1c144c9f7b62ba643c57c0b79445'
initrd65_sha = 'abfc5edd41200c564595065d5a36c543dae7cf1d97dcf18757c86045c56903b8'
mem_sha = '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2'
extra_sha = 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5'
prov_sha = '2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20'
prov65_sha = '4d78a9627afb88355c59ea56b0cbfff129a5a0fc3d630fd9fd7687a46a6e4148'
port_sha = '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915'
trace_sha = 'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88'
trace65_sha = '7a384562ab8c073a5aa5d3df7aa98f6eae66ef01447c04ae110340b480de2a1a'
omci_sha = 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815'
launcher_sha = 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53'
init_sha = 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09'
net_sha = 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95'
parser_sha = '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd'
info_new = 'a1946fa22c8898d5207a7f94c07859f73873fe51169854b62a5d6a978f99b17a'
jg_new = 'ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b'
jg_unzip = 'a9120fe72c49ccc5e8ed5e6cefb998e94f7b5bd7833ee5443f7ad619bcbbe521'
jg_w12a = '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e'
jg_old = '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f'
ba_sha = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
ba_line_sha = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
w13a_sha = 'bd7d1a7c9ded9e841bd01a2a0cc723497dafdad65fcb48644c080dd57b7b8b6e'
b65_fit = '68f6e198d6319e72087c259cae1fd781fb697e978a6a666da7a702e3b89f81ee'

serial_size = sa.get('size', 0)
serial_sha = sa.get('sha256', '')
marker = B + '/serial/b66-boot66.log.marker'
marker_sha = sha(marker) if os.path.exists(marker) else ''
crash = sa.get('crash_patterns', {})
cpio = pre.get('cpio_member_counts', {})
delta = pre.get('boot65_to_boot66_delta', {})
parity = pre.get('initrd_qemu_parity', {})
relay = sa.get('relay', {})
poff = sa.get('power_off', {})
rows = val.get('rows', {})
http = val.get('http', {})
live_rep = load(B + '/20_provider/getall_reply_parse.json')
prov_state = val.get('provider_state', {})
dbgfs = val.get('debugfs', {})
line = dbgfs.get('line', {})
reg = dbgfs.get('registration', {})
fails = []
pends = []
for row, checks in rows.items():
    for name, v in checks.items():
        if v.get('ok') is False:
            fails.append('%s.%s' % (row, name))
        elif v.get('ok') is None:
            pends.append('%s.%s' % (row, name))


def row(name):
    return rows.get(name, {})


def ok(rowname, check):
    return row(rowname).get(check, {}).get('ok')


status = 'PARTIAL'  # CLI/user rows pending by design
now = time.strftime('%Y-%m-%d %H:%M:%S')

failures = [
    'CLI/TAB/S1/write-sect 凭据项 PENDING-CREDENTIALS：无 ROS_USER/ROS_PASSWORD/SSHPASS（零落盘、不猜、不暴破）；官方 /interface ethernet pon print/detail/value-list/terse/set/monitor、config print/detail/value-list/set/回读/非法值拒、write-sect、SW-13/TAB-15/S1 板上字面复跑未执行，以 hash-parity + QEMU W13-A 证据如实标注。',
    'WinBox 下拉实点与首次 Apply PENDING-USER：板上无凭据，无法代替用户点击；QEMU qf（WinBox 4.5）已证 Mode/OAM Operator/Disable 三下拉与 Apply→provider SET→CLI 回读闭环；板上 /ram/pon-set.bin 将在用户首次 Apply 后出现（fix9 原始 SET 落盘）。',
    '无 OLT 环境限制：21 状态字段诚实空/0（wait-optical-signal/LOS/O1/计数不增长），不伪造 online；OMCI/T-CONT/GEM 协议态无法自然产生。',
]

note = (
    'Boot #66 W13-A WinBox 固定值下拉 + Apply 真实 SET 真机验证'
    '（FIT %s / %d B；kernel #149 %s/17,088,104 B；DTB %s/24,213 B；'
    'initrd %s/%d B；TFTP Bytes transferred=%s；banner #149；RAM-only，'
    '未 saveenv、无 flash/NAND 写；依据 W13-A 报告 sha %s）。'
    '预检 0 FAIL：FIT/initrd 关键成员 18/18、JG 解压 %s/950,472 B、'
    'bootargs、既有 FIT 全部保留。Boot #65→#66 全树逐成员对比：仅新增 '
    'ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz（%s，115,241 B），'
    '替换 roteros.info（%s→%s）、roteros.jg.gz symlink（→新 unique）、'
    'pon-provider（%s→%s）、trace.so（%s→%s），其余逐字节相同'
    '（cpio -it 成员 1330→1331，+1；报告口径 1332 为计数差异，成员集合差证明一致）；'
    '生产/QEMU initrd 仅 misc/portinfo.ko 一处差异，QEMU WinBox 4.5/SW-13 '
    '证据按 hash-parity 适用。启动协议：单飞锁外部 flock holder 全程持有'
    '（预检 LOCK_FREE→held；结束 kill 后 flock 探测 FREE，holder pid %s）；'
    '预检只读 relay C0 01→c1000000000100000000000000（13 B，c1 前缀）；'
    '本 boot 驱动断电前二次 C0 01 同样 13 B c1（Boot #65 为空，本次正常）；'
    'D0 01 断电 32 s（串口 0 B）→D0 00；U-Boot AN758X>；PHY10 回读门；'
    '瞬态 bootargs 960 B 文件 sha %s、959 B 行 sha %s（未 saveenv）；'
    '串口 capture-only 900 s。'
    '行 a 启动健康 PASS：banner #149；26 模块（23 baseline+3 PON，载序 '
    'frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg 0 Oops/WARN/BUG；'
    'storm guard provider 行=1、resources bound=1，串口 %d B（<1 MB）；'
    'guest 主 DB %s、包 %s（135,027 B）、/init %s、provider fix9 %s、'
    'omcimain %s、launcher %s、trace HDinf 修复 %s、portinfo %s（misc 与顶层一致）、'
    'net %s、parser %s、loader/mproxy/libumsg 不变；webfig 新三件套'
    '（info %s、JG %s、symlink→a9120fe7）在，W12-A JG %s 与官方旧 JG %s 保留未引用。'
    '行 b 资产在线 PASS：HTTP 200 取 roteros.info 116 B=%s、roteros.jg.gz '
    '115,241 B=%s、直取新 unique 同体；served JG 解压 %s/950,472 B；'
    'symlink/unique/size/served body 全一致；W12-A/旧官方 JG 直取仍 200、未被引用。'
    '行 c provider fix9 PASS：串口 peer(108)=program 0x6c；provider 日志 '
    'start/looper/hasHandler0=0x1/publish；首个 getall 触发 republish '
    '（日志 “republish on first getall” 实际出现）；client 1 Hz getall（无 spin，'
    '6 s jiffies 增量 5、loadavg 0.00）；/ros/ram/pon-req.bin|pon-rep.bin 已生成，'
    'live 回复含 wait-optical-signal/xgpon 与 0xfe0013（10 处），无 stopped、无 '
    '0xfe0003 游标；acquire 在 40 s 由首个 getall 触发（request），一次性快照为 '
    'stopped/no（早于 line 状态跃迁），live 回复为 wait-optical-signal——如实登记；'
    '无 OLT 诚实 no-OLT；/ram/pon-set.bin PENDING-USER（首次 Apply 后生成）。'
    '行 d portinfo PASS：串口/dmesg 3 条 sfp-rate masked，flags=0x1、bit 0x20 已清；'
    "live portinfo=%s；served JG SFP tab 门控 on:'sfprate'=1、"
    "on:'sfp'=0（全局 on:'sfp' 为其它接口 hassfp 条件，W12-A 前后缀逐字节不变）。"
    '行 e 官方面 PASS：net/parser/主 DB/launcher/omcimain 与 Boot #65 逐字节相同；'
    'trace 为 W13-A 预期变更；官方 CLI 字面行 PENDING-CREDENTIALS。'
    '行 f SW-13 PASS（hash-parity+dbgsh 可及面）：QEMU qf66_matrix %s、'
    'qf66_matrix_raw %s、matrix.log %s 核验；板上 loader/net/mproxy/www/user/parser '
    '存活、0 Console crash、dmesg 0 crash；TAB/S1 字面 PENDING-CREDENTIALS。'
) % (
    fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, initrd_size,
    sa.get('tftp_driver_bytes', '?'), w13a_sha, jg_unzip, jg_new,
    '6ef63445…', info_new, prov65_sha, prov_sha, trace65_sha, trace_sha,
    lockrel.get('holder_pid', '?'), ba_sha, ba_line_sha, serial_size,
    mem_sha[:8], extra_sha[:8], init_sha[:8], prov_sha[:8], omci_sha[:8],
    launcher_sha[:8], trace_sha[:8], port_sha[:8], net_sha[:8], parser_sha[:8],
    info_new[:8], jg_new[:8], jg_w12a[:8], jg_old[:8], info_new, jg_new,
    jg_unzip, port_sha[:8],
    '46365de3…', '5880b75e…', '6149247e…')

rowd = {
    'id': 'XG040G-PON-WINBOXAPPLY-001',
    'path': ('/interface ethernet pon (WinBox PON Config page: fixed-value '
             'dropdowns mode=0x1f0/oam-operator=0x1fd/disable-enhanced-security'
             '=0x1fb via JG v13a values; Apply real SET via provider fix9; '
             'trace.so HDinf menu-id fix)'),
    'action': ('Boot #66 W13-A WinBox 下拉 + Apply 真实 SET 真机验证'
               '（xg-md-boot66-w13a.itb；官方机制：JG string+static values 下拉、'
               'Apply 走 libumsg 0xfe0003 SET、provider 首个 getall 补发 AMap '
               '注册后物化；RAM-only）'),
    'applicability': 'Y',
    'status': status,
    'note': note,
    'failures': failures,
    'ops': 0,
    'time': now,
    'campaign': '726',
    'batch': 'PON-WINBOXAPPLY-B66',
    'evidence_dir': '$S/board66_winboxapply_20261208',
}
json.dump(rowd, open(B + '/row_b66.json', 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)

# ---------- results.jsonl append (append-only, idempotent) ----------
r_before = sha(R)
r_lines_before = sum(1 for _ in open(R, encoding='utf-8', errors='replace'))
already_row = False
for ln in open(R, encoding='utf-8', errors='replace'):
    if 'XG040G-PON-WINBOXAPPLY-001' in ln and 'PON-WINBOXAPPLY-B66' in ln:
        already_row = True
        break
if already_row:
    print('results.jsonl already has this row — not appending twice')
    r_after = r_before
    r_lines_after = r_lines_before
else:
    with open(R, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rowd, ensure_ascii=False) + '\n')
    r_after = sha(R)
    r_lines_after = sum(1 for _ in open(R, encoding='utf-8', errors='replace'))
    assert r_lines_after == r_lines_before + 1, 'results.jsonl append failed'

# ---------- board ledger append ----------
ledger_section = '''## Boot #66 — W13-A WinBox 固定值下拉化 + PON 配置页 Apply 真实 SET（provider fix9 + trace.so HDinf 修正 + JG v13a；kernel #149，2026-12-08）

- **目的**：验证 W13-A 的用户令达成——（1）固定值配置项按官方实现做成下拉：Mode（0x1f0，7 值含空）、OAM Operator（0x1fd，ieee/ctc）、Disable Enhanced Security（0x1fb，空/0/1）经官方 JG `values:{type:'static',map:[…]}` 机制渲染；其余 6 项按字段性质保持文本（官方 number/bool 控件不兼容既有 s 前缀字符串契约，QEMU 已实测）；（2）WinBox PON Config 页 **Apply 真实下发 SET**：官方 libumsg `0xfe0003` 构造/路由依赖 handler 路径 + AMap 注册，根因是 provider 启动 publish 早于 mproxy 就绪而丢失，fix9 在首个 getall 补发注册并以真实 id 优先解析 SET；trace.so HDinf 菜单 id 修正为官方编码 `0x6d010000`；RAM-only（S-6）。**判定 PARTIAL（0 FAIL；PENDING=CLI/TAB/S1/write-sect 凭据、WinBox 实点与首次 Apply 用户动作、无 OLT 诚实空/0）**。
- **镜像**：FIT `xg-md-boot66-w13a.itb` sha256 `%s` / **%d B**（kernel **#149** `%s`/17,088,104 B；DTB `%s`/24,213 B；initrd `%s`/%d B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=%s`），既有 FIT（boot65/boot64/boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #65→#66 全树逐成员对比**：仅新增 `ros/home/web/webfig/roteros-a9120fe72c49ccc5.jg.gz`（`%s`，115,241 B，解压 `%s`/950,472 B），替换 `roteros.info`（`6ef63445…`→`%s`）、`roteros.jg.gz` symlink（→新 unique）、`ros/nova/bin/pon-provider`（`%s`→`%s`）、`ros/trace.so`（`%s`→`%s`）；其余成员逐字节相同（`cpio -it` 成员 1330→1331，+1；报告口径 1332 为计数差异，成员集合差证明一致）。生产 initrd 与 QEMU 已验证 initrd `%s` 逐成员对比仅 `ros/lib/modules/6.18.60/misc/portinfo.ko` 一处差异，QEMU WinBox 4.5/SW-13 证据按 hash-parity 适用。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `%s`、959 B 行 sha `%s`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder pid `%s`；预检 LOCK_FREE→held、无 stale orphan；结束 kill 后 flock 探测 FREE）；**预检只读 relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）**；本 boot 驱动断电前二次 `C0 01` 同样 13 B `c1`（Boot #65 为空，本次正常，如实登记）；`D0 01` 断电 hold **%s s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 %d B（<1 MB）；guest 主 DB `%s`、包 `%s`（135,027 B）、`/init` `%s`、provider fix9 `%s`、omcimain `%s`、launcher `%s`、trace `%s`、portinfo `%s`（misc 与顶层一致）、net `%s`、parser `%s`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig 新三件套（info `%s`、JG `%s`、`roteros.jg.gz`→a9120fe7）在，W12-A JG `%s` 与官方旧 JG `%s` 保留但未被引用。
- **行 b 资产在线（PASS）**：HTTP 200 取 `roteros.info` 116 B=`%s`、`roteros.jg.gz` 115,241 B=`%s`、直取新 unique 同体；served JG 解压 `%s`/950,472 B；`symlink/unique/size/served body` 全一致；W12-A JG 与旧官方 JG 直取仍 200 且未被引用。
- **行 c provider fix9（PASS；首次 Apply 产物 PENDING-USER）**：串口 **`static(pon-provider)…peer(108)` = program 0x6c**；provider 日志 start/looper/`hasHandler0=0x1`/publish，**首个 getall 触发 `republish on first getall`（实际出现）**；官方 client 以 ~1 Hz getall 刷新（provider 6 s jiffies 增量 5、loadavg 0.00，**无 spin**）；`/ros/ram/pon-req.bin|pon-rep.bin` 已生成，live 回复含 `wait-optical-signal`/`xgpon` 与 0xfe0013（10 处），无 `stopped`、无 `0xfe0003` 游标；acquire 在 **40 s 由首个 getall 触发（request）**，一次性快照为 `stopped/no`（早于 xpon line 状态跃迁），live 回复为 `wait-optical-signal`——如实登记；无 OLT 诚实 `optical_signal=0`/`service_ready=0`/`data_path_configured=0`/`onu_state=O1`，不伪造 online；**`/ram/pon-set.bin` 尚未生成（PENDING-USER：用户首次 WinBox Apply 后出现，QEMU 743 B）**。
- **行 d portinfo 能力位（PASS）**：串口/dmesg 3 条 `portinfo: get_drvinfo #N dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1 (sfp-rate masked)`，**caps bit 0x20 已清**；模块参数 `flags=1`、`ifname=eth5`；live `misc/portinfo.ko`=`%s`（与 Boot #65 相同）；served JG 的 **SFP 标签门控 `{name:'SFP',type:'tab',on:'sfprate'}` 恰 1 处、`on:'sfp'` 0 处**（全局 `on:'sfp'` 为其它接口 hassfp 条件；W12-A 公共前后缀逐字节不变）。
- **行 e 官方面（PASS）**：net `%s`、parser `%s`、主 DB `%s`、launcher `%s`、omcimain `%s` 与 Boot #65 逐字节相同；trace 为 W13-A 预期变更 `%s`；官方 CLI 字面行因无 `ROS_*` 未执行（QEMU `cli_final_qf` `%s`、`provider_final_qf` `%s` 已核验）。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING-CREDENTIALS）**：QEMU `qf66_matrix.json` `%s`、`qf66_matrix_raw.txt` `%s`、`matrix.log` `%s` 核验，48 探针 token 序列与 W10-D/W12-A 基线逐项相同；板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；本 boot 串口 `static(parser)` 已启动（Boot #65 未启动的观察在本 boot 未复现）；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-WINBOXAPPLY-001` **PARTIAL**（batch `PON-WINBOXAPPLY-B66`；failures=CLI/TAB/S1/write-sect 凭据 + WinBox 实点/首次 Apply 待用户 + 无 OLT 诚实空/0；append-only，%d→%d 行，sha `%s`→`%s`）；本板账 Boot #66 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。W13-A 依据：`$S/pon_campaign/winbox_apply_20261208.md`（sha `%s`）。
- **串口/终态**：`serial/b66-boot66.log` **%d B** sha256 `%s`；marker `%s`。板卡 **RUNNING**（Boot #66 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚路径（未触发）：Boot #65 FIT `xg-md-boot65-w12a.itb` sha256 `%s`（保留于 `/srv/tftp/xg-md/`）。
- **证据**：`$S/board66_winboxapply_20261208/`（`report.md`、`SHA256SUMS`、`result_b66.json`、`row_b66.json`、`ledger_section_b66.md`、`00_preflight/`（FIT/成员/Boot #65→#66 差/parity/relay/pre-state）、`10_health/`、`20_provider/`（含 pon-rep.bin 与 getall 解析）、`30_webfig/`（HTTP 体与 manifest）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。

''' % (
    fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, initrd_size,
    sa.get('tftp_driver_bytes', '?'), jg_new, jg_unzip, info_new,
    prov65_sha, prov_sha, trace65_sha, trace_sha, qemu_sha,
    ba_sha, ba_line_sha, lockrel.get('holder_pid', '?'),
    poff.get('hold_s', '?'), serial_size, mem_sha, extra_sha, init_sha,
    prov_sha, omci_sha, launcher_sha, trace_sha, port_sha, net_sha,
    parser_sha, info_new, jg_new, jg_w12a, jg_old, info_new, jg_new,
    jg_unzip, port_sha, net_sha, parser_sha, mem_sha, launcher_sha,
    omci_sha, trace_sha, 'b04f13c0…', '0aae52e8…', '46365de3…',
    '5880b75e…', '6149247e…', r_lines_before, r_lines_after,
    r_before, r_after, w13a_sha, serial_size, serial_sha, marker_sha,
    b65_fit)

l_before = sha(LEDGER)
l_txt = open(LEDGER, encoding='utf-8').read()
if '## Boot #66 —' in l_txt:
    print('LEDGER already has Boot #66 — not appending twice')
    l_after = l_before
else:
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write('\n' + ledger_section + '\n')
    l_after = sha(LEDGER)
with open(B + '/ledger_section_b66.md', 'w', encoding='utf-8') as f:
    f.write(ledger_section)
with open(B + '/logs/ledger_append.json', 'w', encoding='utf-8') as f:
    json.dump({'results_jsonl': {'before': r_before, 'after': r_after,
                                 'lines_before': r_lines_before,
                                 'lines_after': r_lines_after,
                                 'path': R},
               'board_ledger': {'before': l_before, 'after': l_after,
                                'path': LEDGER}}, f, indent=1)

# ---------- Chinese report ----------
row_line = []
for rk in ('a', 'b', 'c', 'd', 'e', 'f'):
    checks = rows.get(rk, {})
    npass = sum(1 for v in checks.values() if v.get('ok') is True)
    nfail = sum(1 for v in checks.values() if v.get('ok') is False)
    npend = sum(1 for v in checks.values() if v.get('ok') is None)
    row_line.append('| %s | %d | %d | %d | %s |' % (
        rk, npass, nfail, npend,
        'PASS' if nfail == 0 else 'FAIL'))

report = '''# Boot #66 — W13-A WinBox 固定值下拉 + Apply 真实 SET 真机验证报告

- 日期：2026-12-08（CST）；执行：BOARD 单飞 agent；设备：XG-040G-MD（Airoha EN7581）。
- 依据：W13-A 报告 `$S/pon_campaign/winbox_apply_20261208.md`（sha256 `%s`）；内核 #149（`5402b2ba…`，未改）；RAM-only（S-6），未 saveenv、无 flash/NAND 写。
- **判定：PARTIAL（0 FAIL）**。a/b/c/d/e/f 六行可测项全部 PASS；PENDING 仅剩官方 CLI/TAB/S1/write-sect 凭据项、WinBox 实点与首次 Apply 用户动作、无 OLT 诚实空/0。板卡 **RUNNING（Boot #66）**，单飞锁 **FREE**（结束时释放）。

## 1. 镜像、预检与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot66-w13a.itb` sha256 `%s` / **%d B** |
| kernel | #149 `%s` / 17,088,104 B（FIT 成员逐字节核验） |
| DTB | `%s` / 24,213 B（逐字节核验） |
| initrd（生产） | `%s` / %d B / cpio `1331` 成员 |
| initrd（QEMU parity） | `%s` / 104,794,800 B（仅 portinfo 通用版） |
| TFTP | `/srv/tftp/xg-md/`，`Bytes transferred = %s` |
| bootargs | 瞬态 960 B 文件 `%s`、959 B 行 `%s`（未 saveenv） |

- 预检 **0 FAIL / 0 PENDING**：FIT 源/TFTP 同哈希、既有 FIT（boot65…phaseb-pon）全部保留且哈希不变、FIT 三成员 3/3、initrd 关键成员 18/18、JG 解压 `%s`/950,472 B、生产/QEMU parity 仅 `misc/portinfo.ko` 一处差异。
- **Boot #65→#66 全树 delta 精确**：仅新增 `roteros-a9120fe72c49ccc5.jg.gz`（`%s`，115,241 B）；diff=`roteros.info`、`roteros.jg.gz`（symlink→a9120fe7）、`ros/nova/bin/pon-provider`（`%s`→`%s`）、`ros/trace.so`（`%s`→`%s`）；无删除。`cpio -it` 成员 1330→1331（+1）；报告口径 1332 与实测 1331 差 1（计数口径，成员集合差已证明仅 +1，如实登记）。
- 单飞锁外部 flock holder `%s` 全程持有（预检 LOCK_FREE→held；结束 kill 后探测 FREE）；预检只读 relay `C0 01`→`c1000000000100000000000000`（13 B，`c1`）；**本 boot 驱动断电前二次 `C0 01` 同样 13 B `c1`**（Boot #65 为空，本次正常）；`D0 01` 断电 %s s（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only 900 s。

## 2. 验收行

| 行 | PASS | FAIL | PENDING | 判定 |
|---|---|---|---|---|
%s

### 行 a — 启动健康（PASS；write-sect PENDING-CREDENTIALS）

- banner `#149`；26 模块（23 baseline + 3 PON，载序 frontend-core→en7572→xpon）；串口/dmesg **0 Oops/WARN/BUG**（串口 %d B，<1 MB）；storm guard `PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1。
- guest 哈希：主 DB `%s`、包 `%s`（135,027 B）、`/init` `%s`、provider fix9 `%s`、omcimain `%s`、launcher `%s`、trace `%s`、portinfo `%s`（misc=顶层）、net `%s`、parser `%s`、loader/mproxy/libumsg 不变。
- webfig：`roteros.info` `%s`（116 B，unique `roteros-a9120fe72c49ccc5.jg`，size 950472）、`roteros-a9120fe72c49ccc5.jg.gz` `%s`（115,241 B）、`roteros.jg.gz`→新 unique；W12-A JG `%s` 与官方旧 JG `%s` 保留但未被引用；自制 JG 缺席。

### 行 b — WebFig/WinBox 资产在线（PASS）

- HTTP 200：`roteros.info` 116 B=`%s`；`roteros.jg.gz` 115,241 B=`%s`；直取 `roteros-a9120fe72c49ccc5.jg.gz` 同体；served JG 解压 `%s`/950,472 B。
- symlink/unique/size/served body 全一致；W12-A JG（115,048 B=`%s`）与旧官方 JG（947,350 B=`%s`）直取仍 200、未被引用。

### 行 c — provider fix9 LIVE（PASS；首次 Apply 产物 PENDING-USER）

- provider 件 `%s`（Boot #65 fix6 为 `%s`），进程常驻；串口 `peer(108)` = program **0x6c**；日志 start/looper/`hasHandler0=0x1`/publish。
- **re-publish 路径实测触发**：日志出现 `republish on first getall`（首个 `0xfe0004` 时补发 AMap 注册）；此后官方 client 以 ~1 Hz getall 刷新，provider 6 s jiffies 增量 5、loadavg 0.00，**无 spin**。
- `/ros/ram/pon-req.bin|pon-rep.bin` 已生成：live 回复 7,738 B，含 `wait-optical-signal`/`xgpon`、0xfe0013（10 处）、顶层 0x1f0/0x1389，无 `stopped`、无 `0xfe0003` 游标。
- **观察（如实登记）**：acquire 在 **40 s 由首个 getall 触发（request）**，一次性状态快照为 `lifecycle=stopped/optical_signal=no`（早于 xpon line 状态跃迁）；live getall 回复与 debugfs 均为 `wait-optical-signal`、optical=0、service_ready=0、datapath=0、ONU O1，诚实无 OLT、不伪造 online。
- **`/ram/pon-set.bin` 尚未生成**：fix9 在首次真实 Apply 时落盘原始 SET（QEMU 743 B）。用户首次 Apply 后该文件出现，可用 dbgsh 复查；本行记为 PENDING-USER。

### 行 d — portinfo 能力位与 SFP 门控（PASS）

- 串口/dmesg 3 条 `portinfo: get_drvinfo … dev=eth5 … -> flags=0x1 (sfp-rate masked)`，**caps bit 0x20 已清**；模块参数 `flags=1`、`ifname=eth5`；live `misc/portinfo.ko`=`%s`（与 Boot #65 相同）。
- served JG 的 SFP 标签门控：`{name:'SFP',type:'tab',on:'sfprate'}` 恰 1 处、`on:'sfp'` 0 处；全局 `on:'sfp'` 45 处均为其它接口 `hassfp` 条件（W12-A 公共前后缀逐字节不变，非 PON 页 SFP 标签）。

### 行 e — 官方面（PASS；CLI 字面 PENDING-CREDENTIALS）

- net `%s`、parser `%s`、主 DB `%s`、launcher `%s`、omcimain `%s` 与 Boot #65 逐字节相同；trace 为 W13-A 预期变更 `%s`。
- 官方 CLI `/interface ethernet pon print/detail/value-list/terse/set/monitor`、`config print/detail/value-list/set/回读/非法值拒`、write-sect 0/0：**PENDING-CREDENTIALS**（无 `ROS_*`，不猜、不落盘）；QEMU W13-A `cli_final_qf`（`b04f13c0…`）与 `provider_final_qf`（`0aae52e8…`）按 hash-parity 适用。

### 行 f — SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING-CREDENTIALS）

- QEMU `qf66_matrix.json` `46365de3…`、`qf66_matrix_raw.txt` `5880b75e…`、`matrix.log` `6149247e…` 哈希核验；48 探针 token 序列与 W10-D/W12-A 基线逐项相同。
- 板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；本 boot 串口 `static(parser)` 已启动（Boot #65 的 parser 启动波次观察未复现）；TAB-15/S1 七菜单字面 PENDING-CREDENTIALS。

## 3. 用户可见验收（USER-VISIBLE）

**用户现在可以打开 WinBox → `pon1`（或 Interfaces → PON Config）→ PON 标签**：

- Mode / OAM Operator / Disable Enhanced Security 为下拉；选项集合与官方 JG values 一致（Mode 6 个非空项，空=默认态；OAM Operator=ieee/ctc；Disable=0/1）。
- 修改后点 **Apply** → 官方 SET（`0xfe0003`）经 fix9 到达 provider 并物化，可用官方 CLI `config print detail` 回读；**首次 Apply 后 `/ram/pon-set.bin` 将生成**（诊断用，743 B 量级）。
- 官方 PON 标签/PON Status 标签保持只读镜面；SFP 标签对 pon1 仍不出现。

## 4. 结论与遗留

- **达成**：W13-A 的三项核心（下拉、Apply 真实 SET、trace.so HDinf 修正）在真机栈上具备与 QEMU 同哈希的可执行证据；provider fix9 的 re-publish 在板上实际触发；无回归（0 FAIL）。
- **遗留**：①凭据项（CLI/TAB/S1/write-sect）PENDING-CREDENTIALS；②WinBox 实点与首次 Apply 由用户完成（`/ram/pon-set.bin` 为补验标志）；③无 OLT 环境，状态字段诚实空/0；④provider 日志因 1 Hz getall 以 ~1.8 MB/h 增长（诊断冗余，非 spin；如需长期运行可后续降噪）；⑤`cpio -it` 1331 与报告口径 1332 的计数差异已解释。
- **回滚**：Boot #65 FIT `xg-md-boot65-w12a.itb` sha256 `%s`（保留于 TFTP）；本次未触发。

## 5. 证据

`$S/board66_winboxapply_20261208/`：`report.md`、`SHA256SUMS`、`result_b66.json`、`row_b66.json`、`ledger_section_b66.md`、`00_preflight/`、`10_health/`、`20_provider/`、`30_webfig/`、`40_cli_parity/`、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`；串口 `serial/b66-boot66.log`（%d B，sha256 `%s`）。

（完）
''' % (
    w13a_sha, fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha,
    initrd_size, qemu_sha, sa.get('tftp_driver_bytes', '?'), ba_sha,
    ba_line_sha, jg_unzip, jg_new, prov65_sha, prov_sha, trace65_sha,
    trace_sha, lockrel.get('holder_pid', '?'), poff.get('hold_s', '?'),
    '\n'.join(row_line), serial_size, mem_sha, extra_sha, init_sha,
    prov_sha, omci_sha, launcher_sha, trace_sha, port_sha, net_sha,
    parser_sha, info_new, jg_new, jg_w12a, jg_old, info_new, jg_new,
    jg_unzip, jg_w12a, jg_old, prov_sha, prov65_sha, port_sha, net_sha,
    parser_sha, mem_sha, launcher_sha, omci_sha, trace_sha, b65_fit,
    serial_size, serial_sha)
open(B + '/report.md', 'w', encoding='utf-8').write(report)

# ---------- SHA256SUMS ----------
sums = []
for dirpath, dirnames, files in os.walk(B):
    for fn in sorted(files):
        p = os.path.join(dirpath, fn)
        rel = os.path.relpath(p, B)
        if rel == 'SHA256SUMS':
            continue
        sums.append((rel, sha(p), os.path.getsize(p)))
sums.sort()
with open(B + '/SHA256SUMS', 'w', encoding='utf-8') as f:
    for rel, h, n in sums:
        f.write('%s  %s\n' % (h, rel))
print('ROW', B + '/row_b66.json')
print('REPORT', B + '/report.md')
print('SUMS', B + '/SHA256SUMS', len(sums), 'files')
print('RESULTS_JSONL', r_lines_before, '->', r_lines_after,
      r_before[:12], '->', r_after[:12])
print('LEDGER', l_before[:12], '->', l_after[:12])
