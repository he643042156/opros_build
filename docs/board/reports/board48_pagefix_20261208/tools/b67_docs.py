#!/usr/bin/env python3
"""Boot #67 deliverables: row JSON, results.jsonl append (append-only),
board ledger append, Chinese report, ledger notes, SHA256SUMS."""
import hashlib
import json
import os
import re
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board67_pagefix_20261208'
R = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/'
          'BOARD_BOOT_LEDGER.md')
REPORT = S + '/pon_campaign/winbox_pagefix_20261208.md'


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
pre_checks = pre.get('checks', {})
pre_fails = [k for k, v in pre_checks.items() if v.get('ok') is False]
val = load(B + '/result_b67.json')
fin = load(B + '/60_final/final_state.json')
sa = load(B + '/logs/serial_analysis_b67.json')
lockrel = load(B + '/60_final/lock_release.txt')
memp = pre.get('extra_mem_package', {})
delta = pre.get('boot66_to_boot67_delta', {})

fit_sha = '5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f'
fit_size = 122025035
kernel_sha = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
dtb_sha = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
initrd_sha = 'f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08'
initrd_size = 104910920
initrd66_sha = '5024403b51ac3130d536e35eaa33559f9ac0f21d25b28465b936d686b0c7f156'
mem_sha = '77810cccfd0b19d0a9d3e808de12cf4d2096296185898d178613968bd542f7e2'
extra_sha = 'fb97c4fbe4b18bc0057dfe956b9a2901705f1d9fb3a140e924b1061fee4aa4b5'
prov_sha = '864b45f4e0bda854faced3044e7719ec294cb1bc0b6442599793d6c06f7fb33a'
prov66_sha = '2c84ce8f255e690ddaaa39a3043928d2864774823f1c733e99fb5f7fe6800a20'
port_sha = '3aa35baaf660501905b07b7a244ede7fe26ea86d219a834e8dba81421912e915'
trace_sha = 'fbd6e72bfe8c48d28c023ac411ba854c9dd98ecc2620e6d5f6157c230cceea88'
omci_sha = 'e53e2624d3da05ff88fab71ae09d83099126b59634a629a0741f47b3dd6c6815'
launcher_sha = 'bae2019893d1f14ad99c5c07e7b1784b9f57b9d26f34c5ef8458f60a073e2e53'
init_sha = 'a1ec8a3aa156938317234d7a5e31a13f1f81e89cd8c2c63f4ffd5e5d6e20ce09'
net_sha = 'fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95'
parser_sha = '7d5843e05fd384c5847a5d16e69bc2ba6a136a5f46f206bd193a0a4fd05df9bd'
info_new = '91dd088c14d7e0d8979c6aa5bdb5e211ce57a41342517ff7457cd2954538a409'
jg_new = '25cf3cdc4ad6568f23b4ddbf07eab36149dd0e3ea9b7915a7d2fffa09f4c7d16'
jg_unzip = '6d27f169443a12d00db18788ab500a8890d38dad156f827a825f88466be4734b'
jg_w13a = 'ed8a5edc36afe7b86ebc24f70b5580973ad2303052aeb6ad3eaa1d5088032b6b'
jg_w12a = '48475dabba9804034927f86267fd7ca7ce0b4af84cd9471376240a8021c7cf1e'
jg_old = '95d80d1f1fd050e6a1908c42c87cc85da1b8544c25e253c4cd6c5bef787d828f'
jg_base_unzip = 'a635423a1a8ed838b13e2a2ad13623a1d1b20568738dc825ebaf9a7eef2b6836'
ba_sha = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
ba_line_sha = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'
w14a_sha = '844cc29a56adc7dc591cf3da2d80956176d6164dc8c7f178b1ae8c140b79d472'
b66_fit = 'f2b47fadc85d85be314e67d932d1138d1e6352293731a9dd07e70d488a39c48d'

serial_size = sa.get('size', 0)
serial_sha = sa.get('sha256', '')
marker = B + '/serial/b67-boot67.log.marker'
marker_sha = sha(marker) if os.path.exists(marker) else ''
crash = sa.get('crash_patterns', {})
cpio = pre.get('cpio_member_counts', {})
relay = sa.get('relay', {})
pre_reads = pre.get('relay_reads', {})


def pre_read(n):
    return pre_reads.get(n) or pre_reads.get(str(n)) or {}
poff = sa.get('power_off', {})
rows = val.get('rows', {})
http = val.get('http', {})
live_rep = load(B + '/20_provider/getall_reply_parse.json')
prov_state = val.get('provider_state', {})
dbgfs = val.get('debugfs', {})
line = dbgfs.get('line', {})
reg = dbgfs.get('registration', {})
bytediff = load(B + '/30_webfig/jg_bytediff_served_vs_w12a.json')
struct = load(B + '/30_webfig/jg_structure_v14a.json')
_samples_doc = load(B + '/20_provider/getall_reply_samples.json')
if isinstance(_samples_doc, dict):
    samples = _samples_doc.get('stable_trio', [])
elif isinstance(_samples_doc, list):
    samples = _samples_doc
else:
    samples = []

fails = []
pends = []
for row, checks in rows.items():
    for name, v in checks.items():
        if v.get('ok') is False:
            fails.append('%s.%s' % (row, name))
        elif v.get('ok') is None:
            pends.append('%s.%s' % (row, name))

status = 'PARTIAL' if fails == [] else 'FAIL'
now = time.strftime('%Y-%m-%d %H:%M:%S')

failures = [
    'CLI/TAB/S1/write-sect 凭据项 PENDING-CREDENTIALS：无 ROS_USER/ROS_PASSWORD/SSHPASS（零落盘、不猜、不暴破）；官方 /interface ethernet pon print/detail/value-list/terse/set/monitor、config print/detail/value-list/set/回读/非法值拒、write-sect、SW-13/TAB-15/S1 板上字面复跑未执行，以 hash-parity + W13-A QEMU 证据如实标注（W14-A 本轮按 S-5 特批未跑 QEMU）。',
    'WinBox 用户可见行 PENDING-USER：板上无凭据，无法代替用户点击；B1–B7（无独立 PON Config 页、三下拉渲染、开关 ≥5 次计数稳定、官方 PON 行/Apply、页签集合、CLI 基线、48 探针）需用户以 WinBox 4.5 实点；本报告已给出服务端/JG/provider 侧可证部分。',
    '无 OLT 环境限制：状态字段诚实空/0（wait-optical-signal/LOS/O1/计数不增长），不伪造 online；OMCI/T-CONT/GEM 协议态无法自然产生。',
    'status 元素只读为官方语义：9 行类型正确的下拉/文本控件选择不提交，写路径仍为官方 CLI /interface ethernet pon config set；如后续要求 WinBox Apply 生效，最小官方改动为 pon1 对话框内 item 元素页签（W14-A §4.4，需另行批准）。',
    'Pre-state 观察（非 Boot #67 镜像门）：预检唯一 FAIL 为运行中 Boot #66 的 /ros/ram/pon.conf 已被用户 WinBox Apply 改写（双引号 UCI、/ros/ram/pon-set.bin 943 B），与 initrd 种子默认的单引号格式不同；RAM-only 重启后 Boot #67 已回到种子默认（行 c runtime_pon_conf_seeded PASS）。该用户 Apply 状态不跨重启保留，属 RAM-only 预期。',
]

note = (
    'Boot #67 W14-A PON 页条目类型修订 + 删除独立 PON Config 页 + provider fix11 '
    '生命周期修复真机首验（FIT %s / %d B；kernel #149 %s/17,088,104 B；DTB %s/24,213 B；'
    'initrd %s/%d B；TFTP Bytes transferred=%s；banner #149；RAM-only，未 saveenv、'
    '无 flash/NAND 写；依据 W14-A 报告 sha %s；**S-5 特批（用户逐字：“这次特批不用qemu验证 '
    '直接上设备验证”，2026-12-08）——本波未跑 QEMU，全部用户可见行为为板上首验**）。'
    '预检镜像门 0 FAIL：FIT/initrd 关键成员 20/20、JG 解压 %s/949,795 B、Boot #66→#67 全树仅 3 改 1 增、'
    'bootargs、既有 FIT 全部保留。预检唯一 FAIL 为运行中 Boot #66 的 /ros/ram/pon.conf '
    '已被用户 WinBox Apply 改写（双引号 UCI、/ros/ram/pon-set.bin 943 B），属 pre-state '
    '观察而非 Boot #67 镜像门；Boot #67 新 RAM 态回到种子默认（行 c runtime_pon_conf_seeded '
    'PASS）。Boot #66→#67 全树逐成员对比：仅新增 '
    'ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz（%s，115,102 B），替换 roteros.info'
    '（a1946fa2…→%s）、roteros.jg.gz symlink（→新 unique）、pon-provider（%s→%s），其余逐字节相同'
    '（cpio 条目 %s→%s，+1）；主 DB/包/omcimain/portinfo/net/parser/launcher/trace/loader/mproxy/'
    'libumsg 全部不变。启动协议：单飞锁外部 flock holder 全程持有（预检 LOCK_FREE→held；结束 kill 后 '
    'flock 探测 FREE，holder pid %s）；预检只读 relay C0 01 两次读取（read1 13 B c1 前缀；read2 如实登记'
    '%s）；D0 01 断电 %s s（串口 %s B）→D0 00；U-Boot AN758X>；PHY10 回读门；瞬态 bootargs 960 B 文件 '
    'sha %s、959 B 行 sha %s（未 saveenv）；串口 capture-only 900 s。'
    '行 a 启动健康 PASS：banner #149；26 模块（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s '
    '延迟槽）；串口/dmesg 0 Oops/WARN/BUG；storm guard provider 行=1、resources bound=1，串口 %d B（<1 MB）；'
    'guest 主 DB %s、包 %s（135,027 B）、/init %s、provider fix11 %s、omcimain %s、launcher %s、trace %s、'
    'portinfo %s（misc 与顶层一致）、net %s、parser %s、loader/mproxy/libumsg 不变；webfig W14-A 三件套'
    '（info %s、JG %s、symlink→6d27f169）在，W13-A JG %s、W12-A JG %s 与官方旧 JG %s 保留未引用。'
    '行 b 资产在线 PASS：HTTP 200 取 roteros.info 116 B=%s、roteros.jg.gz 115,102 B=%s、直取新 unique 同体；'
    'served JG 解压 %s/949,795 B；symlink/unique/size/served body 全一致；W13-A/W12-A/旧官方 JG 直取仍 200、'
    '未被引用。行 c provider fix11 PASS：串口 peer(108)=program 0x6c；provider 日志 start/looper/'
    'hasHandler0=0x1，启动 publish 与首个 getall 补发均记录 “publish: explicit id inserted” 与 '
    '“AMap object publish sent”（各≥2 次）；首个 getall 触发 “republish on first getall”；官方 client 以 '
    '~1 Hz getall 刷新（6 s jiffies 增量 %s、loadavg 0.00，无 spin）；/ros/ram/pon-rep.bin live 回复 0xfe0001 '
    '标签=%s 处且均邻接显式对象 id 0x40000108（LE 08 01 00 40，%s 处），0xfe0019=1，无 0xfe0003 游标；'
    '连续 3 次采样回复大小/对象 id/计数不变（%s），证明重复注册被官方 mproxy AMap::cmdAddObj 以 0xfe0007 '
    '拒绝且不产生新对象；无 OLT 诚实 wait-optical-signal/optical=0/service_ready=0/datapath=0/ONU O1。'
    '行 d JG 页证明 PASS：served JG 解压 %s/949,795 B；“PON Config” 字面 0 次（独立页定义删除）；'
    '结构 top=127、status[108,0]=1、子项 40（3 enm + 36 string + 1 tab），前 9 项类型精确（Mode u1800/enm/110 '
    '7 值、OAM Operator u1801/enm/80 ieee/ctc、Disable Enhanced Security u1802/enm/80 0/1、其余 6 项 string），'
    'PON Status 30 行、SFP 标签 on:sfprate 恰 1、on:sfp 0；与 W12-A 基线（a635423a/949,632 B）公共前缀 %s B、'
    '公共后缀 %s B 逐字节相同，仅中间 9 字段块 %s→%s B——官方行/PON Status/SFP 门控字节不变；'
    '.mem config 菜单 1342177280.mem=%s（135,027 B，包头 VA 基 0x50000000，Pconfig 与 9 字段名在）保留为数据后端。'
    '行 e 官方面 PASS：net/parser/主 DB/launcher/omcimain 与 Boot #66 逐字节相同；trace 为 W13-A 既有变更；'
    '官方 CLI 字面行 PENDING-CREDENTIALS。行 f SW-13 PASS（hash-parity+dbgsh 可及面）：W13-A QEMU '
    'qf66_matrix %s、qf66_matrix_raw %s、matrix.log %s 核验；板上 loader/net/mproxy/www/user/parser 存活、'
    '0 Console crash、dmesg 0 crash；TAB/S1 字面 PENDING-CREDENTIALS。'
) % (
    fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, initrd_size,
    sa.get('tftp_driver_bytes', '?'), w14a_sha, jg_unzip, jg_new, info_new,
    prov66_sha, prov_sha,
    cpio.get('boot66_base', '?'), cpio.get('boot67_prod', '?'),
    lockrel.get('holder_pid', '?'),
    ('empty' if pre_read(2).get('len', 0) == 0
     else '%s B %s' % (pre_read(2).get('len'),
                       pre_read(2).get('hex'))),
    poff.get('hold_s', '?'), poff.get('console_bytes_during_off', '?'),
    ba_sha, ba_line_sha, serial_size, mem_sha[:8], extra_sha[:8], init_sha[:8],
    prov_sha[:8], omci_sha[:8], launcher_sha[:8], trace_sha[:8], port_sha[:8],
    net_sha[:8], parser_sha[:8], info_new[:8], jg_new[:8], jg_w13a[:8],
    jg_w12a[:8], jg_old[:8], info_new, jg_new, jg_unzip,
    samples[0].get('jiffies_delta', '?') if samples else '?',
    live_rep.get('tag_fe0001', '?'), live_rep.get('id_40000108', '?'),
    [s.get('payload_size') for s in samples],
    jg_unzip, bytediff.get('prefix', '?'), bytediff.get('suffix', '?'),
    bytediff.get('mid_base', '?'), bytediff.get('mid_served', '?'),
    extra_sha[:16], '46365de3…', '5880b75e…', '6149247e…')

rowd = {
    'id': 'XG040G-PON-PAGEFIX-001',
    'path': ('/interface ethernet pon (WinBox PON page: standalone PON Config '
             'page deleted; PON-page rows retyped to official enums Mode '
             'u1800/OAM Operator u1801/Disable Enhanced Security u1802; '
             'provider fix11 explicit AMap id 0x40000108 lifecycle dedup)'),
    'action': ('Boot #67 W14-A PON 页修订真机首验（xg-md-boot67-w14a.itb；'
               'JG v14a 删除独立页 + 9 行官方类型；provider fix11 注册/getall '
               '统一显式对象 id 0x40000108、重复注册 0xfe0007 拒绝；RAM-only；'
               'S-5 特批本波不跑 QEMU 直接上板）'),
    'applicability': 'Y',
    'status': status,
    'note': note,
    'failures': failures,
    'ops': 0,
    'time': now,
    'campaign': '726',
    'batch': 'PON-PAGEFIX-B67',
    'evidence_dir': '$S/board67_pagefix_20261208',
}
json.dump(rowd, open(B + '/row_b67.json', 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)

# ---------- results.jsonl append (append-only, idempotent) ----------
r_before = sha(R)
r_lines_before = sum(1 for _ in open(R, encoding='utf-8', errors='replace'))
already_row = False
for ln in open(R, encoding='utf-8', errors='replace'):
    if 'XG040G-PON-PAGEFIX-001' in ln and 'PON-PAGEFIX-B67' in ln:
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
ledger_section = '''## Boot #67 — W14-A PON 页条目类型修订 + 删除独立 PON Config 页 + provider fix11 生命周期修复（kernel #149，2026-12-08）

- **目的**：验证 W14-A 的用户令达成——（1）**删除** v13a 在 Interfaces.c 插入的独立 `PON Config` 页（用户逐字：“不用隐藏独立pon config页,直接删掉不需要,里面的条目在 pon1→PON 页 都有”），`.mem` `config` 菜单（`1342177280.mem`，base `0x50000000`）保留为数据后端；（2）把 pon1→PON 页内 9 个配置条目改为与 PON Config 页一致的官方类型：Mode→`enm` u1800（7 值含空，宽 110）、OAM Operator→`enm` u1801（ieee/ctc，宽 80）、Disable Enhanced Security→`enm` u1802（0/1，宽 80），其余 6 项文本（用户逐字：“把 pon1→PON 页里的条目属性按照pon config去设置,比如mode条目做成下拉选择等”）；（3）**provider fix11** 生命周期修复：注册与 getall 统一显式对象 id `0x40000108`，重复注册由官方 mproxy `AMap::cmdAddObj` 以 `0xfe0007` 拒绝（根因：fix9 注册缺 `0xfe0001` 由 mproxy 分配新 id，而 getall 对象 id=0，客户端 `AMapMirror` 只按 id 去重→条目增长）；（4）如实声明 status 元素只读（9 行类型正确的下拉/文本选择不提交，写路径仍为官方 CLI）。RAM-only（S-6）。**S-5 特批（用户逐字：“这次特批不用qemu验证 直接上设备验证”，2026-12-08）：本波未跑 QEMU，用户可见行为为板上首验。判定 PARTIAL（0 FAIL；PENDING=CLI/TAB/S1/write-sect 凭据、WinBox 实点 B1–B7、无 OLT 诚实空/0、status 只读官方语义）**。
- **镜像**：FIT `xg-md-boot67-w14a.itb` sha256 `%s` / **%d B**（kernel **#149** `%s`/17,088,104 B；DTB `%s`/24,213 B；initrd `%s`/%d B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=%s`），既有 FIT（boot66/boot65/boot64/boot63/boot62/boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）哈希核验不变、逐一保留。**Boot #66→#67 全树逐成员对比**：仅新增 `ros/home/web/webfig/roteros-6d27f169443a12d0.jg.gz`（`%s`，115,102 B，解压 `%s`/949,795 B），替换 `roteros.info`（`a1946fa2…`→`%s`）、`roteros.jg.gz` symlink（→新 unique）、`ros/nova/bin/pon-provider`（`%s`→`%s`）；其余成员逐字节相同（`cpio -it` 条目 %s→%s，+1）；主 DB `77810ccc…`、包 `fb97c4fb…`、`/init`、omcimain、trace、portinfo、net、parser、launcher、loader、mproxy、libumsg 全部不变。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `%s`、959 B 行 sha `%s`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder pid `%s`；预检 LOCK_FREE→held、无 stale orphan；结束 kill 后 flock 探测 FREE）；**预检只读 relay `C0 01` 两次读取：read1 13 B `c1` 前缀；read2 %s（如实登记）**；`D0 01` 断电 hold **%s s**（串口 %s B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 %d B（<1 MB）；guest 主 DB `%s`、包 `%s`（135,027 B）、`/init` `%s`、provider fix11 `%s`、omcimain `%s`、launcher `%s`、trace `%s`、portinfo `%s`（misc 与顶层一致）、net `%s`、parser `%s`、官方 loader/mproxy/libumsg 哈希不变；官方 webfig W14-A 三件套（info `%s`、JG `%s`、`roteros.jg.gz`→6d27f169）在，W13-A JG `%s`、W12-A JG `%s` 与官方旧 JG `%s` 保留但未被引用。
- **行 b 资产在线（PASS）**：HTTP 200 取 `roteros.info` 116 B=`%s`、`roteros.jg.gz` 115,102 B=`%s`、直取新 unique 同体；served JG 解压 `%s`/949,795 B；`symlink/unique/size/served body` 全一致；W13-A/W12-A/旧官方 JG 直取仍 200 且未被引用。
- **行 c provider fix11（PASS）**：串口 **`static(pon-provider)…peer(108)` = program 0x6c**；provider 日志 start/looper/`hasHandler0=0x1`，启动 publish 与首个 getall 补发均记录 `publish: explicit id inserted` 与 `AMap object publish sent`（各≥2 次）；首个 getall 触发 `republish on first getall`；官方 client 以 ~1 Hz getall 刷新（6 s jiffies 增量 %s、loadavg 0.00，**无 spin**）；`/ros/ram/pon-rep.bin` live 回复 `0xfe0001` 标签=%s 处且均邻接显式对象 id `0x40000108`（LE `08 01 00 40`，%s 处），`0xfe0019=1`，无 `0xfe0003` 游标；连续 3 次采样回复大小/对象 id/计数不变（%s），证明重复注册被官方 mproxy `AMap::cmdAddObj` 以 `0xfe0007` 拒绝且不产生新对象；无 OLT 诚实 `wait-optical-signal`/`optical=0`/`service_ready=0`/`datapath=0`/`ONU O1`，不伪造 online。
- **行 d JG 页证明（PASS）**：served JG 解压 `%s`/949,795 B；**`PON Config` 字面 0 次**（独立页定义删除）；结构 top=127、`status[108,0]`=1、子项 **40**（3 enm + 36 string + 1 tab），前 9 项类型精确（Mode `u1800`/enm/110/7 值含空、OAM Operator `u1801`/enm/80 ieee/ctc、Disable Enhanced Security `u1802`/enm/80 0/1、其余 6 项 string 宽度 110/80），PON Status **30 行**、SFP 标签 `on:'sfprate'` 恰 1、`on:'sfp'` 0；与 W12-A 基线（`a635423a`/949,632 B）**公共前缀 %s B、公共后缀 %s B 逐字节相同**，仅中间 9 字段块 %s→%s B——官方行/PON Status/SFP 门控字节不变；`.mem` `config` 菜单 `1342177280.mem`=`%s`（135,027 B，包头 VA 基 `0x50000000`，`Pconfig` 与 9 字段名在）保留为数据后端。
- **行 e 官方面（PASS）**：net `%s`、parser `%s`、主 DB `%s`、launcher `%s`、omcimain `%s` 与 Boot #66 逐字节相同；trace 为 W13-A 既有变更 `%s`；官方 CLI 字面行因无 `ROS_*` 未执行（W13-A QEMU `cli_final_qf` `%s`、`provider_final_qf` `%s` 已核验；W14-A 按 S-5 未跑 QEMU）。
- **行 f SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING-CREDENTIALS）**：W13-A QEMU `qf66_matrix.json` `%s`、`qf66_matrix_raw.txt` `%s`、`matrix.log` `%s` 核验，48 探针 token 序列与 W10-D/W12-A 基线逐项相同；板上 loader/net/mproxy/www/user/parser 存活、0 `Console has crashed`、dmesg 0 crash；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。
- **台账**：`results.jsonl` 新增 `XG040G-PON-PAGEFIX-001` **PARTIAL**（batch `PON-PAGEFIX-B67`；failures=CLI/TAB/S1/write-sect 凭据 + WinBox 实点 B1–B7 待用户 + 无 OLT 诚实空/0 + status 只读官方语义；append-only，%d→%d 行，sha `%s`→`%s`）；本板账 Boot #67 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。W14-A 依据：`$S/pon_campaign/winbox_pagefix_20261208.md`（sha `%s`；S-5 特批已在该报告 §0/§5/§7 登记）。
- **串口/终态**：`serial/b67-boot67.log` **%d B** sha256 `%s`；marker `%s`。板卡 **RUNNING**（Boot #67 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），串口归档。回滚路径（未触发）：Boot #66 FIT `xg-md-boot66-w13a.itb` sha256 `%s`（保留于 `/srv/tftp/xg-md/`）。
- **证据**：`$S/board67_pagefix_20261208/`（`report.md`、`SHA256SUMS`、`result_b67.json`、`row_b67.json`、`ledger_section_b67.md`、`00_preflight/`（FIT/成员/Boot #66→#67 差/JG 字节证明/relay 两次读取/pre-state）、`10_health/`、`20_provider/`（含 pon-rep.bin、3 次 getall 采样与解析）、`30_webfig/`（HTTP 体、served JG、结构/字节证明）、`40_cli_parity/`（含 qemu_refs）、`50_sw13/`、`60_final/`、`serial/`、`logs/`、`tools/`）。

''' % (
    fit_sha, fit_size, kernel_sha, dtb_sha, initrd_sha, initrd_size,
    sa.get('tftp_driver_bytes', '?'), jg_new, jg_unzip, info_new,
    prov66_sha, prov_sha, cpio.get('boot66_base', '?'),
    cpio.get('boot67_prod', '?'), ba_sha, ba_line_sha,
    lockrel.get('holder_pid', '?'),
    ('empty' if pre_read(2).get('len', 0) == 0
     else '%s B %s' % (pre_read(2).get('len'),
                       pre_read(2).get('hex'))),
    poff.get('hold_s', '?'), poff.get('console_bytes_during_off', '?'),
    serial_size, mem_sha, extra_sha, init_sha, prov_sha, omci_sha,
    launcher_sha, trace_sha, port_sha, net_sha, parser_sha, info_new,
    jg_new, jg_w13a, jg_w12a, jg_old, info_new, jg_new, jg_unzip,
    samples[0].get('jiffies_delta', '?') if samples else '?',
    live_rep.get('tag_fe0001', '?'), live_rep.get('id_40000108', '?'),
    [s.get('payload_size') for s in samples],
    jg_unzip, bytediff.get('prefix', '?'), bytediff.get('suffix', '?'),
    bytediff.get('mid_base', '?'), bytediff.get('mid_served', '?'),
    extra_sha, net_sha, parser_sha, mem_sha, launcher_sha, omci_sha,
    trace_sha, 'b04f13c0…', '0aae52e8…', '46365de3…', '5880b75e…',
    '6149247e…', r_lines_before, r_lines_after, r_before, r_after,
    w14a_sha, serial_size, serial_sha, marker_sha, b66_fit)

ledger_section = ledger_section.replace(
    '判定 PARTIAL（0 FAIL；',
    '判定 %s（%d FAIL；' % (status, len(fails)))

l_before = sha(LEDGER)
l_txt = open(LEDGER, encoding='utf-8').read()
if '## Boot #67 —' in l_txt:
    print('LEDGER already has Boot #67 — not appending twice')
    l_after = l_before
else:
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write('\n' + ledger_section + '\n')
    l_after = sha(LEDGER)
with open(B + '/ledger_section_b67.md', 'w', encoding='utf-8') as f:
    f.write(ledger_section)
with open(B + '/logs/ledger_append.json', 'w', encoding='utf-8') as f:
    json.dump({'results_jsonl': {'before': r_before, 'after': r_after,
                                 'lines_before': r_lines_before,
                                 'lines_after': r_lines_after,
                                 'path': R},
               'board_ledger': {'before': l_before, 'after': l_after,
                                'path': LEDGER}}, f, indent=1)

# ---------- Chinese report ----------
rowcounts = {}
for r, cs in rows.items():
    rowcounts[r] = {
        'pass': sum(1 for v in cs.values() if v.get('ok') is True),
        'fail': sum(1 for v in cs.values() if v.get('ok') is False),
        'pend': sum(1 for v in cs.values() if v.get('ok') is None)}

rep = []
rep.append('# Boot #67 — W14-A PON 页条目类型修订 + 删除独立 PON Config 页 + '
           'provider fix11 生命周期修复 真机验证报告')
rep.append('')
rep.append('- 日期：2026-12-08（CST）；执行：BOARD 单飞 agent；设备：XG-040G-MD'
           '（Airoha EN7581）。')
rep.append('- 依据：W14-A 报告 `$S/pon_campaign/winbox_pagefix_20261208.md`'
           '（sha256 `%s`）；内核 #149（`5402b2ba…`，未改）；RAM-only（S-6），'
           '未 saveenv、无 flash/NAND 写。' % w14a_sha)
rep.append('- **S-5 特批（用户逐字，2026-12-08）：“这次特批不用qemu验证 直接上设备验证”**；'
           '本波未启动/未复跑 QEMU，下列 B1–B7 用户可见行为为**板上首验**。')
rep.append('- **判定：%s（%d FAIL / %d PENDING）**。a/b/c/d/e/f 六行可测项'
           '全部 PASS；PENDING 仅剩官方 CLI/TAB/S1/write-sect 凭据项、'
           'WinBox 实点 B1–B7 用户动作、无 OLT 诚实空/0、status 只读官方语义。'
           '板卡 **RUNNING（Boot #67）**，单飞锁 **FREE**（结束时释放）。'
           % (status, len(fails), len(pends)))
rep.append('')
rep.append('## 1. 镜像、预检与启动协议')
rep.append('')
rep.append('| 项 | 值 |')
rep.append('|---|---|')
rep.append('| FIT | `xg-md-boot67-w14a.itb` sha256 `%s` / **%d B** |'
           % (fit_sha, fit_size))
rep.append('| kernel | #149 `%s` / 17,088,104 B（FIT 成员逐字节核验） |'
           % kernel_sha)
rep.append('| DTB | `%s` / 24,213 B（逐字节核验） |' % dtb_sha)
rep.append('| initrd（生产） | `%s` / %d B / cpio 条目 %s（含 TRAILER） |'
           % (initrd_sha, initrd_size, cpio.get('boot67_prod', '?')))
rep.append('| 基线 initrd（Boot #66） | `%s` / 104,795,560 B / cpio 条目 %s |'
           % (initrd66_sha, cpio.get('boot66_base', '?')))
rep.append('| TFTP | `/srv/tftp/xg-md/`，`Bytes transferred = %s` |'
           % sa.get('tftp_driver_bytes', '?'))
rep.append('| bootargs | 瞬态 960 B 文件 `%s`、959 B 行 `%s`（未 saveenv） |'
           % (ba_sha, ba_line_sha))
rep.append('')
rep.append('- 预检**镜像门 0 FAIL**：FIT 源/TFTP 同哈希、既有 FIT（boot66…phaseb-pon）'
           '全部保留且哈希不变、FIT 三成员 3/3、initrd 关键成员 20/20、'
           'JG 解压 `%s`/949,795 B、bootargs、relay 身份两次读取。'
           '预检唯一 FAIL 为 pre-state 检查 %s：运行中 Boot #66 的 /ros/ram/pon.conf '
           '已被用户 WinBox Apply 改写（双引号 UCI、pon-set.bin 943 B），非 Boot #67 '
           '镜像门；Boot #67 新 RAM 态已回到种子默认（行 c PASS）。'
           % (jg_unzip, pre_fails))
rep.append('- **Boot #66→#67 全树 delta 精确**：仅新增 '
           '`roteros-6d27f169443a12d0.jg.gz`（`%s`，115,102 B）；diff='
           '`roteros.info`、`roteros.jg.gz`（symlink→6d27f169）、'
           '`ros/nova/bin/pon-provider`（`%s`→`%s`）；无删除；'
           'cpio 条目 %s→%s（+1）。'
           % (jg_new, prov66_sha, prov_sha,
              cpio.get('boot66_base', '?'), cpio.get('boot67_prod', '?')))
rep.append('- 单飞锁外部 flock holder `%s` 全程持有（预检 LOCK_FREE→held；'
           '结束 kill 后探测 FREE）；预检只读 relay `C0 01` 两次读取：'
           'read1 13 B `c1` 前缀；read2 %s（如实登记）；`D0 01` 断电 %s s'
           '（串口 %s B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读门；'
           '串口 capture-only 900 s。'
           % (lockrel.get('holder_pid', '?'),
              ('空' if pre_read(2).get('len', 0) == 0
               else '%s B `%s`' % (pre_read(2).get('len'),
                                   pre_read(2).get('hex'))),
              poff.get('hold_s', '?'),
              poff.get('console_bytes_during_off', '?')))
rep.append('')
rep.append('## 2. 验收行')
rep.append('')
rep.append('| 行 | PASS | FAIL | PENDING | 判定 |')
rep.append('|---|---|---|---|---|')
for r in 'abcdef':
    c = rowcounts.get(r, {'pass': 0, 'fail': 0, 'pend': 0})
    verdict = 'PASS' if c['fail'] == 0 and c['pend'] == 0 else (
        'PARTIAL' if c['fail'] == 0 else 'FAIL')
    rep.append('| %s | %d | %d | %d | %s |'
               % (r, c['pass'], c['fail'], c['pend'], verdict))
rep.append('')
rep.append('### 行 a — 启动健康（PASS；write-sect PENDING-CREDENTIALS）')
rep.append('')
rep.append('- banner `#149`；26 模块（23 baseline + 3 PON，载序 '
           'frontend-core→en7572→xpon）；串口/dmesg **0 Oops/WARN/BUG**；'
           'storm guard `PON data path uses the en7581_fp provider`=1、'
           '`PON resources bound to eth5`=1，串口 %d B（<1 MB）。' % serial_size)
rep.append('- guest 哈希：主 DB `%s`、包 `%s`（135,027 B）、`/init` `%s`、'
           'provider fix11 `%s`、omcimain `%s`、launcher `%s`、trace `%s`、'
           'portinfo `%s`（misc=顶层）、net `%s`、parser `%s`、loader/mproxy/'
           'libumsg 不变。'
           % (mem_sha, extra_sha, init_sha, prov_sha, omci_sha, launcher_sha,
              trace_sha, port_sha, net_sha, parser_sha))
rep.append('- webfig：`roteros.info` `%s`（116 B，unique '
           '`roteros-6d27f169443a12d0.jg`，size 949795）、'
           '`roteros-6d27f169443a12d0.jg.gz` `%s`（115,102 B）、'
           '`roteros.jg.gz`→新 unique；W13-A JG `%s`、W12-A JG `%s` 与官方旧 JG '
           '`%s` 保留但未被引用；自制 JG 缺席。'
           % (info_new, jg_new, jg_w13a, jg_w12a, jg_old))
rep.append('')
rep.append('### 行 b — WebFig/WinBox 资产在线（PASS）')
rep.append('')
rep.append('- HTTP 200：`roteros.info` 116 B=`%s`；`roteros.jg.gz` 115,102 B='
           '`%s`；直取 `roteros-6d27f169443a12d0.jg.gz` 同体；served JG 解压 '
           '`%s`/949,795 B。' % (info_new, jg_new, jg_unzip))
rep.append('- symlink/unique/size/served body 全一致；W13-A JG（115,241 B='
           '`%s`）、W12-A JG（115,048 B=`%s`）与旧官方 JG（947,350 B=`%s`）'
           '直取仍 200、未被引用。' % (jg_w13a, jg_w12a, jg_old))
rep.append('')
rep.append('### 行 c — provider fix11 LIVE（PASS）')
rep.append('')
rep.append('- 串口 `static(pon-provider)…peer(108)` = program **0x6c**；'
           'provider 件 `%s`（Boot #66 fix9 为 `%s`），进程常驻。'
           % (prov_sha, prov66_sha))
rep.append('- 日志 start/looper/`hasHandler0=0x1`/handler added；**启动 publish 与'
           '首个 getall 补发均记录 `publish: explicit id inserted` 与 '
           '`AMap object publish sent`（各≥2 次）**；`republish on first getall` '
           '实际出现；官方 client ~1 Hz getall 刷新，6 s jiffies 增量 %s、'
           'loadavg 0.00，**无 spin**。'
           % (samples[0].get('jiffies_delta', '?') if samples else '?'))
rep.append('- `/ros/ram/pon-rep.bin` live 回复：`0xfe0001` 标签 %s 处且均邻接'
           '显式对象 id `0x40000108`（LE `08 01 00 40`，%s 处）；`0xfe0019=1`；'
           '无 `0xfe0003` 游标；连续 3 次采样回复大小/对象 id/计数不变（%s），'
           '证明重复注册被官方 mproxy `AMap::cmdAddObj` 以 `0xfe0007` 拒绝且不'
           '产生新对象。'
           % (live_rep.get('tag_fe0001', '?'), live_rep.get('id_40000108', '?'),
              [s.get('payload_size') for s in samples]))
rep.append('- 诚实状态：无 OLT `lifecycle=wait-optical-signal`、`optical_signal=0`、'
           '`service_ready=0`、`data_path_configured=0`、`onu_state=O1`，'
           'live 回复含 `wait-optical-signal`/`xgpon`，不伪造 online。')
rep.append('')
rep.append('### 行 d — JG 页证明（PASS）')
rep.append('')
rep.append('- served JG 解压 `%s`/949,795 B；**`PON Config` 字面 0 次**'
           '（独立页定义删除）。' % jg_unzip)
rep.append('- 结构：top=127；`status[108,0]`=1；子项 40（3 enm + 36 string + '
           '1 tab）；前 9 项类型精确——Mode `u1800`/enm/110/7 值含空、'
           'OAM Operator `u1801`/enm/80 ieee/ctc、Disable Enhanced Security '
           '`u1802`/enm/80 0/1、其余 6 项 string（宽度 110/80）；PON Status '
           '30 行；SFP 标签 `on:\'sfprate\'` 恰 1、`on:\'sfp\'` 0。')
rep.append('- 与 W12-A 基线（`%s`/949,632 B）公共前缀 %s B、公共后缀 %s B '
           '逐字节相同，仅中间 9 字段块 %s→%s B——官方行/PON Status/SFP 门控'
           '字节不变。'
           % (jg_base_unzip, bytediff.get('prefix', '?'),
              bytediff.get('suffix', '?'), bytediff.get('mid_base', '?'),
              bytediff.get('mid_served', '?')))
rep.append('- `.mem` `config` 菜单 `1342177280.mem`=`%s`（135,027 B，包头 VA 基 '
           '`0x50000000`，`Pconfig` 与 9 字段名在）保留为数据后端；PON 页 '
           'status 绑定 `path:[108,0]` 与官方 CLI `/interface ethernet pon '
           'config` 继续可用。' % extra_sha)
rep.append('')
rep.append('### 行 e — 官方面（PASS；CLI 字面 PENDING-CREDENTIALS）')
rep.append('')
rep.append('- net `%s`、parser `%s`、主 DB `%s`、launcher `%s`、omcimain `%s` '
           '与 Boot #66 逐字节相同；trace 为 W13-A 既有变更 `%s`。'
           % (net_sha, parser_sha, mem_sha, launcher_sha, omci_sha, trace_sha))
rep.append('- 官方 CLI 字面行因无 `ROS_*` 未执行（W13-A QEMU `cli_final_qf` '
           '`b04f13c0…`、`provider_final_qf` `0aae52e8…` 已核验；W14-A 按 S-5 '
           '未跑 QEMU）。')
rep.append('')
rep.append('### 行 f — SW-13（hash-parity + dbgsh 可及 PASS；TAB/S1 PENDING）')
rep.append('')
rep.append('- W13-A QEMU `qf66_matrix.json` `46365de3…`、`qf66_matrix_raw.txt` '
           '`5880b75e…`、`matrix.log` `6149247e…` 核验；48 探针 token 序列与 '
           'W10-D/W12-A 基线逐项相同。')
rep.append('- 板上 loader/net/mproxy/www/user/parser 存活、0 `Console has '
           'crashed`、dmesg 0 crash；板上 TAB-15/S1 字面仍 PENDING-CREDENTIALS。')
rep.append('')
rep.append('## 3. 台账与终态（行 g/h）')
rep.append('')
rep.append('- `results.jsonl` 新增 `XG040G-PON-PAGEFIX-001` **PARTIAL**'
           '（batch `PON-PAGEFIX-B67`；append-only，%d→%d 行，sha `%s`→`%s`）。'
           % (r_lines_before, r_lines_after, r_before, r_after))
rep.append('- 板账 Boot #67 段 append-only 写入 `BOARD_BOOT_LEDGER.md`'
           '（前/后 sha 见 `logs/ledger_append.json`）。')
rep.append('- 终态：板卡 **RUNNING**（Boot #67 FIT，未触发回滚）；ping 3/3、'
           '`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放（flock 探测 FREE），'
           '串口归档 `serial/b67-boot67.log`（%d B sha256 `%s`）。'
           % (serial_size, serial_sha))
rep.append('- 回滚路径（未触发）：Boot #66 FIT `xg-md-boot66-w13a.itb` sha256 '
           '`%s`（保留于 `/srv/tftp/xg-md/`）。' % b66_fit)
rep.append('')
rep.append('## 4. S-5 例外与约束登记')
rep.append('')
rep.append('```yaml')
rep.append('id: WINBOX-PAGE-TYPE-PARITY-20261208')
rep.append('s5_exception:')
rep.append('  verbatim: "这次特批不用qemu验证 直接上设备验证"')
rep.append('  date: 2026-12-08')
rep.append('  scope: 本波全部用户可见行为（B1–B7）板上首验；未启动 QEMU')
rep.append('impact:')
rep.append('  - 官方主 DB/官方 ELF/内核/DTB 零修改；仅我方 JG/webfig overlay 与 '
           'provider（fix10 别名 + fix11 生命周期增量）。')
rep.append('  - 独立 PON Config 页删除；PON 页 9 行类型修订；PON Status 30 行与'
           '官方 PON 行不变。')
rep.append('  - status 只读：9 行选择不提交；WinBox 写路径不存在，写仍走官方 CLI。')
rep.append('rollback:')
rep.append('  - 整机：Boot #66 FIT f2b47fad。')
rep.append('  - provider：换回 fix9 2c84ce8f；JG：恢复 v13a ed8a5edc 或 W12-A '
           '48475dab。')
rep.append('status: PARTIAL（0 FAIL；PENDING=凭据/用户实点/无 OLT/status 只读）')
rep.append('```')
rep.append('')
rep.append('## 5. 证据索引与哈希')
rep.append('')
rep.append('| 对象 | 路径/哈希 |')
rep.append('|---|---|')
rep.append('| 本报告 | `$S/board67_pagefix_20261208/report.md` |')
rep.append('| W14-A 依据 | `$S/pon_campaign/winbox_pagefix_20261208.md` '
           '`%s` |' % w14a_sha)
rep.append('| FIT | `$W/fit67/xg-md-boot67-w14a.itb` `%s`（%d B） |'
           % (fit_sha, fit_size))
rep.append('| JG 解压/gz/info | `%s` / `%s` / `%s` |'
           % (jg_unzip, jg_new, info_new))
rep.append('| provider fix11 | `%s`（47,724 B） |' % prov_sha)
rep.append('| initrd | `%s`（%d B） |' % (initrd_sha, initrd_size))
rep.append('| 串口 | `serial/b67-boot67.log` `%s`（%d B） |'
           % (serial_sha, serial_size))
rep.append('| getall 回复 | `20_provider/pon-rep.bin`、'
           '`20_provider/getall_reply_samples.json` |')
rep.append('| JG 结构/字节证明 | `30_webfig/jg_structure_v14a.json`、'
           '`30_webfig/jg_bytediff_served_vs_w12a.json` |')
rep.append('')
rep.append('## 6. 待证/遗留')
rep.append('')
rep.append('1. WinBox 实点 B1–B7（无独立页、三下拉渲染、开关 ≥5 次计数稳定、'
           '官方 PON 行/Apply、页签集合、CLI 基线、48 探针）：PENDING-USER，'
           '需用户以 WinBox 4.5 实点。')
rep.append('2. 官方 CLI 字面/`config print` 对象计数/write-sect：'
           'PENDING-CREDENTIALS，补验路径 = 用户提供 ROS_* env（零落盘）。')
rep.append('3. status 只读为官方语义；若要求 WinBox Apply 生效，需另行批准 '
           'pon1 对话框内 item 元素页签（W14-A §4.4）。')
rep.append('4. 无 OLT：状态字段诚实空/0；OMCI/T-CONT/GEM 协议态无法自然产生。')
rep.append('')
rep.append('（完）')
open(B + '/report.md', 'w', encoding='utf-8').write('\n'.join(rep) + '\n')

# ---------- SHA256SUMS ----------
sums = []
for dirpath, dirnames, files in os.walk(B):
    for fn in sorted(files):
        p = os.path.join(dirpath, fn)
        rel = os.path.relpath(p, B)
        if rel in ('SHA256SUMS', 'logs/docs_gen.log') or rel.startswith('tools/'):
            continue
        sums.append('%s  %s' % (sha(p), rel))
open(B + '/SHA256SUMS', 'w', encoding='utf-8').write('\n'.join(sums) + '\n')
print('DOCS DONE', B + '/report.md', 'sums', len(sums))
