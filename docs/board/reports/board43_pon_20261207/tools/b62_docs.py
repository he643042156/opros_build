#!/usr/bin/env python3
"""Boot #62 deliverables: row JSON, results.jsonl append (append-only),
board ledger append, Chinese report, SHA256SUMS."""
import hashlib
import json
import os
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board62_pon_20261207'
R = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
L = '/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/BOARD_BOOT_LEDGER.md'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load(name, default=None):
    p = os.path.join(B, name)
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return default if default is not None else {}


res = load('result_b62.json')
fin = load('60_final/final_state.json')
ser = load('logs/serial_analysis_b62.json')
pre = load('00_preflight/preflight_result.json')
ordt = load('20_provider/ordering_times.json')
probevec = load('30_omci/controlled_probe_mib_vector.json')
parity = load('00_preflight/initrd_qemu_parity.json')

serial_sha = ser.get('sha256', '')
serial_size = ser.get('size', 0)
marker_sha = ''
try:
    marker_sha = sha(B + '/serial/b62-boot62.log.marker')
except OSError:
    pass
driver_sha = ''
try:
    driver_sha = sha(B + '/logs/b62_boot_driver.log')
except OSError:
    pass

FIT = '791c2ed5134af0b1eae3c010424b41d63eafffe89d9966d37fb263d1f42eea17'
FIT_SIZE = '121,654,431'
K = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
DTB = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
INITRD = '2fa8a2768bf56c17df04022b0aa4746de22359c6a80ca96137b1326c53ddbef5'
QEMU_IR = '16adcc3c5143fee77ac5d236b95c9597a9d8e9a0e9990df55e35b7f934a1ae48'
W10C_MD = '666cc5fd895d132b29214d5ef444955c2893730a6518583abc7c70750a040489'
BA_FILE = 'ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392'
BA_LINE = 'd6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff'

status = 'PARTIAL'
failures = [
    '行 e/f/g（CLI/TAB/WinBox 字面行为）PENDING-CREDENTIALS：执行环境无 '
    'ROS_USER/ROS_PASSWORD/SSHPASS（未提供，不落盘、不猜、不暴破）；'
    'SSH 仅 banner SSH-2.0-ROSSSH，串口控制台非交互 CLI。官方 '
    '/interface ethernet pon print/detail/value-list/terse/set/monitor、'
    'write-sect、SW-13 48 探针/TAB-15/S1、WinBox PON 实点均未执行；'
    '以 hash-parity + QEMU 证据如实标注，不伪装行为 PASS。',
    '行 d（自然 omcimain 桥/mib 向量未出现，非实现缺陷）：板上 eth5/pon1 '
    'operstate=down、carrier=0（无 OLT）；官方 net 已持有 PON@eth5 对象并'
    '写入 /pckg/pon/nova/bin/omcimain 合同，但在 PON link 状态推进前不 '
    'fork/exec OmciClient。自然启动下无 /ros/ram/omcimain.log、无 '
    '/ros/ram/omci-bridge.conf。受控探针（validator 手工拉起约 45 s，'
    'RAM-only，已清理）证明 is_omci_ready=1、net 会连接并发 misc '
    'check_ready，但 45 s 内未下发 mib attr set 向量——官方 net 只在 '
    'PON link/configure 状态才下发配置，故 board 上无 OLT 时 bridge '
    'active_serial 不可自然产生。',
    '行 b 措辞更正（非失败）：W10-C 预测内部 PonTrex 名为 PON@pon1；'
    '实测官方 net 的 sprintf 参数为内核 iface name，故为 PON@eth5；'
    'RouterOS 显示名仍为 pon1（DT ethernet@2 ros-name=pon1，eth5 of_node '
    '指向该节点）。对象存在性以 net 活堆证据直证。',
]

row = {
    'id': 'XG040G-PON-MENU-003',
    'path': '/interface ethernet pon official 7.26 CLI path (PON@pon1) + '
            'W10-C package/hasPackage + pon-provider + omcimain Proc + '
            'Boot #61 ordering fix',
    'action': 'Boot #62 W10-C 官方 CLI 路径 PON 激活真机验证'
              '（xg-md-boot62-w10c.itb，RAM-only）',
    'applicability': 'Y',
    'status': status,
    'note': (
        'Boot #62 官方 CLI 路径 PON 激活 + Boot #61 顺序修复真机验证'
        '（FIT ' + FIT + ' / ' + FIT_SIZE + ' B；kernel #149 ' + K[:16] +
        '…/17,088,104 B；DTB ' + DTB[:16] + '…/24,213 B；initrd ' +
        INITRD[:16] + '…/104,540,316 B；TFTP Bytes transferred=121654431；'
        'banner #149；RAM-only，未 saveenv、无 flash/NAND 写）。'
        '启动协议：单飞锁外部 flock holder 全程持有（PID 715734；预检 '
        'LOCK_FREE、无 stale orphan），结束释放；relay C0 01→'
        'c1000000000100000000000000（13 B，c1 前缀）；D0 01 断电 32 s'
        '（串口 0 B）→D0 00；U-Boot AN758X>；PHY10 回读 '
        'BMCR=00a51840/PMSR=0；瞬态 bootargs 960 B 文件 sha ' + BA_FILE +
        '…、959 B 行 sha ' + BA_LINE + '…（沿用 Boot #61 已证行，未 '
        'saveenv）；串口 capture-only 900 s。'
        'Preflight 0 FAIL：FIT/initrd/关键成员 12/12、bootargs、既有 FIT '
        '保留全部 PASS；生产 initrd 与 QEMU 已验证 c4 initrd（' +
        QEMU_IR + '）逐成员对比 1092/1092，唯一差异 '
        'ros/lib/modules/6.18.60/misc/portinfo.ko（板上 eth5 变体 '
        'ed8b6625… vs 通用 6281e27c…），其余 1091 成员逐字节相同'
        '（含官方主 DB、net、parser、loader/mproxy/libumsg、/init、'
        'provider、omcimain）。'
        '行 a PASS：banner #149；26 模块（23 baseline+3 PON，载序 '
        'frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg 0 '
        'Oops/WARN/BUG（UBI mtd3 attach 失败与 Boot #61 基线逐字同形，'
        '为 mtdram 既有现象）；storm guard provider 行恰 1、'
        '`PON resources bound to eth5` 恰 1，串口 77,123 B、5 min 窗口 '
        '61,616 B（<1 MB）；guest 主 DB=77810ccc…、/init=a1ec8a3a…'
        '（D1）、provider=3e4d075f…、omcimain=e53e2624…、'
        'launcher=bae20198…、trace=7a384562…、portinfo=ed8b6625…；'
        '1342177280.mem 已删除（console 目录计数 0）；官方 '
        'loader/mproxy/libumsg 哈希不变；write-sect PENDING-CREDENTIALS。'
        '行 b PASS（机制/对象）：compat bundle overlay=8、/pckg bundle '
        'links=8；portinfo `hooked eth5 flags=0x1 extra=0x0 '
        'magic=0xafaf4554` 1 次、`get_drvinfo #1..#3 dev=eth5 cmd=3` 3 次；'
        '官方 net（pid 970）活堆直证 PON 对象：`PON@eth5 `、'
        '`/pckg/pon/nova/bin/omcimain`、`omciibc_devname=eth5`、'
        '`PON@eth5 OmciClient::/Proc::`——官方 PON 对象存在（自 #58 延续）。'
        '更正：内部名为 PON@eth5（W10-C 写 PON@pon1），显示名 pon1'
        '（DT ethernet@2 ros-name=pon1，eth5 of_node 指向该节点）。'
        '自然启动下官方 net 未 fork/exec omcimain（eth5 carrier=0、无 OLT，'
        '官方行为延迟到 link/state 推进），记 no-OLT 诚实观察。'
        '行 c PASS（顺序修复证明）：provider 于 16.1 s 启动，日志先记 '
        '`PON objects absent at start; acquire deferred`，对象出现后 '
        '`PON objects present after 45s (timer); state acquire`；绝对时刻 '
        '16.1+45=61.05 s，晚于 `PON resources bound to eth5` 56.936 s'
        '（+4.11 s，5 s 定时器粒度），不再出现 Boot #61 的 ~16 s 空 '
        'self-test。state JSON 已填充：lifecycle=wait-optical-signal、'
        'optical_signal=no、rx_power_dbm=-40.00、phy_ready=1、'
        'onu_state=O1、service_ready=no；debugfs 真值 '
        'configured/active_mode=xgpon、identity 4c41420000000001、'
        'los=0x01（MD32）、rx_power_8472=0x0001（-40 dBm 类）。'
        '行 d PARTIAL（自然 no-OLT 门控）：pond 常驻 pid 1109、'
        'airoha-pond.line0.sock 在 /proc/net/unix、P-B-10 /var/run ready '
        '2 次、pondctl status RC=0（channel_available=false）；'
        'is_omci_ready 输入（xpon sysfs+pond socket）齐备。自然态'
        'omcimain/bridge 不存在；受控契约探针（validator 手工拉起 '
        'omcimain 约 45 s，RAM-only，已 kill 并清理 /ram 工件）得到 '
        'is_omci_ready=1（net_pid 970 连接 1 次并发 misc check_ready 1 次），'
        '但 45 s 内 mib attr set=0、无 /ros/ram/omci-bridge.conf——'
        '与 QEMU（virtio 有 carrier，net 状态 restarting-onu→下发 11 条 '
        'mib set 向量）对照，说明官方 net 只在 PON link/configure 状态'
        '下发 OMCI 配置；本板无 OLT，natural bridge active_serial 不可达。'
        '行 e PENDING-CREDENTIALS：官方 `/interface ethernet pon '
        'print/detail/value-list/terse/set/monitor` 未执行（无 ROS_*）；'
        'hash-parity 证明镜像除 portinfo shim 外与 QEMU 已验证构建一致，'
        'QEMU c5_cli.json（sha 77581978…）期望输出适用。'
        '行 f PENDING-CREDENTIALS：SW-13/TAB-15/S1 行为未跑；QEMU '
        'c5_sw13.json（sha dfe7f427…）48 探针 0 差异、c5_tab15.json'
        '（sha 67e37d05…）15/15；板上 dbgsh 可及部分 PASS：parser/loader/'
        'net 存活、parser 只映射官方 1073741824.mem、无 Console crash。'
        '行 g PASS（文件/HTTP）：roteros.info=c2106323…（116 B）、'
        'roteros-49b6827495d96165.jg.gz=fd362f85…（115,168 B）；管理口 '
        'HTTP 两文件 200 且响应体逐字节同哈希；WinBox PON tab 实点/'
        '官方字段消费为 USER-VISIBLE，留待用户凭据操作。'
        '行 i：板卡 RUNNING（Boot #62 FIT），ping 3/3、SSH-2.0-ROSSSH、'
        '26 模块、0 crash；单飞锁释放；串口归档。判定 PARTIAL：'
        '非认证行为门 a/c 全 PASS、b 对象/机制 PASS、d pond/契约探针 '
        'PASS；挂账为 CLI/TAB/WinBox 凭据项与无 OLT 导致的自然 omcimain/'
        'bridge 门控。依据：W10-C 报告 $S/pon_campaign/'
        'official_pon_cli_20261207.md（sha ' + W10C_MD + '）。'
    ),
    'failures': failures,
    'ops': 0,
    'time': time.strftime('%Y-%m-%d %H:%M:%S'),
    'campaign': '726',
    'batch': 'PON-CLI-B62',
    'evidence_dir': '$S/board62_pon_20261207',
}

# ---------- row JSON ----------
with open(B + '/row_b62.json', 'w', encoding='utf-8') as f:
    json.dump(row, f, indent=1, ensure_ascii=False)

# ---------- results.jsonl append-only ----------
r_before = sha(R)
r_text = open(R, encoding='utf-8', errors='replace').read()
if 'XG040G-PON-MENU-003' not in r_text:
    with open(R, 'a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
r_after = sha(R)

# ---------- board ledger ----------
ledger_section = '''## Boot #62 — 官方 CLI 路径 PON 激活 + W10-C provider/omcimain/package 机制 + Boot #61 顺序修复（kernel #149，2026-12-08）

- **目的**：验证 W10-C 官方 CLI 路径在真机的激活——官方主 DB 的 `/interface ethernet pon` 记录（原样，零修改）经官方 net 的 `PON@<iface>` 对象/hasPackage("pon")/portinfo 厂商 ABI 机制出现，自有 `pon-provider`（官方字段合同）与 `/pckg/pon/nova/bin/omcimain`（官方 Proc 合同）生效；同时闭环 Boot #61 发现的 provider 启动早于 xpon 的顺序缺陷。RAM-only（S-6）。**判定 PARTIAL**：非认证行为门 a/c 全 PASS、b 对象/机制 PASS、d pond/契约探针 PASS；CLI/TAB/WinBox 凭据项 PENDING-CREDENTIALS，且无 OLT 使官方 net 自然延迟 omcimain/bridge。
- **镜像**：FIT `xg-md-boot62-w10c.itb` sha256 `791c2ed5…2eea17` / **121,654,431 B**（kernel **#149** `5402b2ba…`/17,088,104 B；DTB `cd34284b…`/24,213 B；initrd `2fa8a276…`/104,540,316 B；FIT 三成员逐一提取核验）。TFTP `/srv/tftp/xg-md/`（`tftp_bytes=121654431`），既有 FIT（boot61/boot60/phaseb-fix/boot54/boot57/phaseb-pon）逐一保留且哈希不变。生产 initrd 与 QEMU 已验证 c4 initrd `16adcc3c…` 逐成员对比 1092/1092：唯一差异 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 `ed8b6625…` vs 通用 `6281e27c…`），其余 1091 成员逐字节相同。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，960 B 文件 sha `ae88032f…`、959 B 行 sha `d6a2c608…`（沿用 Boot #61 已证行，未 saveenv、无 flash/NAND 写）。单飞锁 `work/cli_test_726/.lock` 全程持有（外部 flock holder PID 715734；预检 LOCK_FREE、无 stale orphan），结束释放；relay `C0 01`→`c1000000000100000000000000`（13 B，`c1` 前缀）；`D0 01` 断电 hold **32 s**（串口 0 B）→`D0 00`；U-Boot `AN758X>`；PHY10 回读 `BMCR=00a51840`/`PMSR=0`；串口 capture-only（`WP12I_DRAIN_CR=0`，900 s）。
- **行 a 启动健康（PASS；write-sect PENDING-CREDENTIALS）**：banner #149；**26 模块**（23 baseline+3 PON，载序 frontend-core→en7572→xpon，45 s 延迟槽）；串口/dmesg **0 Oops/WARN/BUG**（UBI mtd3 attach 失败与 Boot #61 基线逐字同形，属 mtdram 既有现象）；storm guard `PON data path uses the en7581_fp provider` 恰 1、`PON resources bound to eth5` 恰 1，串口 77,123 B、5 min 窗口 61,616 B（<1 MB）；guest 主 DB `77810ccc…`、`/init` `a1ec8a3a…`（D1）、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`；`1342177280.mem` 已删除（console 目录 0）；官方 loader/mproxy/libumsg 哈希不变。
- **行 b 官方激活标记（PASS，对象直证）**：`compat: bundle overlay: 8`、`/pckg bundle links: 8`；`portinfo: hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554` 1 次、`get_drvinfo #1..#3 dev=eth5 cmd=3` 3 次；官方 net（pid 970）**活堆直证** PON 对象：`PON@eth5 `、`/pckg/pon/nova/bin/omcimain`、`omciibc_devname=eth5`、`PON@eth5 OmciClient::/Proc::`。**措辞更正**：内部 PonTrex 名为 **PON@eth5**（W10-C 预测 PON@pon1；sprintf 参数是内核 iface name），RouterOS 显示名仍为 **pon1**（DT `ethernet@2` `ros-name=pon1`，`eth5/of_node` 指向该节点）。自然启动下官方 net 未 fork/exec omcimain：`eth5` operstate=down、carrier=0（无 OLT），官方 net 将 OmciClient 延迟到 PON link/state 推进——no-OLT 诚实行为，非包缺失。
- **行 c 顺序修复证明（PASS）**：provider 于 **16.1 s** 启动，先记 `PON objects absent at start; acquire deferred`；xpon 于 **56.936 s** `PON resources bound to eth5`；provider 定时器在 **45 s** 后 `PON objects present after 45s (timer); state acquire`，绝对时刻 **61.05 s**（晚于 bound +4.11 s，5 s 粒度），不再是 Boot #61 的 ~16 s 空 self-test。state JSON 已填充：`lifecycle=wait-optical-signal, optical_signal=no, rx_power_dbm=-40.00, phy_ready=1, onu_state=O1, service_ready=no`；debugfs `configured/active_mode=xgpon`、identity `4c41420000000001`、`los=0x01`（MD32）、`rx_power_8472=0x0001`（-40 dBm 类）。
- **行 d OMCIMAIN 桥（PARTIAL，自然 no-OLT 门控）**：pond 常驻 pid 1109、`/var/run/airoha-pond.line0.sock` 在 `/proc/net/unix`、P-B-10 `/var/run ready` 2 次、`pondctl status` RC=0（`channel_available=false`）；is_omci_ready 输入（xpon sysfs + pond socket）齐备。自然态无 omcimain 进程、无 `/ros/ram/omcimain.log`、无 `/ros/ram/omci-bridge.conf`。**受控契约探针**（validator 手工拉起 omcimain 约 45 s，RAM-only，随后 kill 并清理 `/ram` 工件；明确非官方生命周期）：`is_omci_ready=1`；net 连接 1 次并下发 `misc check_ready` 1 次；但 45 s 内 `mib attr set=0`、bridge 未生成——对照 QEMU（virtio carrier up，net 状态 restarting-onu 后下发 11 条 mib set 并生成 `active_serial`），说明官方 net 只在 PON link/configure 状态下发 OMCI 配置向量；本板无 OLT，natural bridge active_serial 不可达。探针清理 PASS（无进程/无 3097 LISTEN，仅 TIME_WAIT）。
- **行 e/f/g（CLI/TAB/WinBox：PENDING-CREDENTIALS，hash-parity 明示）**：官方 `/interface ethernet pon print/detail/value-list/terse/set/monitor`、write-sect、SW-13 48 探针/TAB-15/S1、WinBox PON 实点均因无 `ROS_*` 未执行（不落盘、不猜、不暴破；SSH 仅 banner，串口非交互 CLI）。hash-parity：生产 initrd 与 QEMU c4 仅 portinfo 一成员差异（1091/1092 逐字节相同），QEMU `c5_cli.json`（`77581978…`）、`c5_sw13.json`（`dfe7f427…`，48 探针 0 差异）、`c5_tab15.json`（`67e37d05…`，15/15）适用。板上 dbgsh 可及部分 PASS：parser/loader/net 存活、parser 仅映射官方 `1073741824.mem`、无 Console crash；WebFig `roteros.info=c2106323…`（116 B）、`roteros-49b6827495d96165.jg.gz=fd362f85…`（115,168 B），HTTP 200 且响应体同哈希；WinBox `Interfaces→PON` USER-VISIBLE 留给用户。
- **台账**：`results.jsonl` 新增 `XG040G-PON-MENU-003` **PARTIAL**（batch `PON-CLI-B62`；failures=CLI 凭据项 + 无 OLT 自然 omcimain/bridge 门控 + PON@eth5 措辞更正；append-only，sha `%s`→`%s`）；本板账 Boot #62 段（append-only；前/后 sha 见 `logs/ledger_append.json`）。
- **串口/终态**：`serial/b62-boot62.log` **%d B** sha256 `%s`；marker `%s`；driver 事件 `%s`。板卡 **RUNNING**（Boot #62 FIT，未触发回滚）；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁释放，串口归档。
- **证据**：`$S/board62_pon_20261207/`（`report.md`、`SHA256SUMS`、`result_b62.json`、`row_b62.json`、`00_preflight/`、`10_health/`、`20_provider/`、`30_omci/`、`40_cli_parity/`、`50_webfig/`、`60_final/`、`serial/`、`logs/`、`tools/`）。W10-C 依据：`$S/pon_campaign/official_pon_cli_20261207.md`（sha `666cc5fd…`）。
''' % (r_before, r_after, serial_size, serial_sha, marker_sha, driver_sha)

l_before = sha(L)
l_text = open(L, encoding='utf-8', errors='replace').read()
if '## Boot #62' not in l_text:
    with open(L, 'a', encoding='utf-8') as f:
        f.write('\n' + ledger_section + '\n')
l_after = sha(L)
with open(B + '/ledger_section_b62.md', 'w', encoding='utf-8') as f:
    f.write(ledger_section)
with open(B + '/logs/ledger_append.json', 'w', encoding='utf-8') as f:
    json.dump({'results_jsonl': {'before': r_before, 'after': r_after},
               'board_ledger': {'before': l_before, 'after': l_after}},
              f, indent=1)

# ---------- report.md ----------
report = '''# Boot #62 — 官方 CLI 路径 PON 激活真机验证（W10-C provider/omcimain/package 机制 + Boot #61 顺序修复；kernel #149，2026-12-08）

## 0. 结论

- **判定：PARTIAL（非认证行为门 a/c 全 PASS；b 对象/机制 PASS；d pond/契约探针 PASS）**。官方 net 已按官方机制创建 **PON@eth5** 对象（活堆直证），portinfo 厂商 ABI、hasPackage("pon") bundle overlay、/pckg/pon/nova/bin/omcimain 合同均在场；自有 pon-provider 的 Boot #61 顺序缺陷已闭环（对象出现后 45 s 定时器获取，state 已填充）。
- 两项挂账：**CLI/TAB/WinBox 字面行为 PENDING-CREDENTIALS**（无 ROS_*，未执行、不伪装）；**无 OLT 导致的自然 omcimain/bridge 门控**——板上 eth5 carrier=0，官方 net 在 PON link/configure 状态前不启动 OmciClient、不下发 mib 配置向量；受控契约探针证明 is_omci_ready=1 且 net 会连接 check_ready，但 bridge active_serial 需 OLT link 才能自然产生。
- 板卡终态 **RUNNING（Boot #62 FIT）**；未触发回滚；单飞锁已释放；串口 900 s capture-only 已归档。

## 1. 镜像与启动协议

| 项 | 值 |
|---|---|
| FIT | `xg-md-boot62-w10c.itb` sha256 `%s` / **%s B** |
| kernel | #149 `%s…` / 17,088,104 B（FIT 成员提取核验） |
| DTB | `%s…` / 24,213 B（同上） |
| initrd | `%s…` / 104,540,316 B（12/12 关键成员逐字节核验） |
| QEMU 对照 initrd | c4 `%s…`（1092 成员中仅 portinfo 一成员不同） |
| bootargs | 960 B 文件 sha `%s…`、959 B 行 sha `%s…`（沿用 Boot #61，未 saveenv） |
| 装载 | `tftpboot 0x87000000` → `Bytes transferred = 121654431` → `bootm`；banner #149 |
| 身份 | relay `C0 01` → `c1000000000100000000000000`（13 B，`c1` 前缀） |
| 断电 | `D0 01` hold 32 s（串口 0 B）→ `D0 00`；PHY10 回读 `BMCR=00a51840`/`PMSR=0` |
| 锁 | `work/cli_test_726/.lock` 外部 flock holder（PID 715734）；预检 LOCK_FREE、无 stale orphan；结束释放 |

- **Hash-parity 证明（明示）**：生产 initrd 与 QEMU 已验证 c4 initrd 全成员对比 `files_prod=1092 / files_qemu=1092`，差异仅 `ros/lib/modules/6.18.60/misc/portinfo.ko`（板级 eth5 变体 `ed8b6625…` vs 通用 `6281e27c…`）；其余 **1091 成员逐字节相同**，含官方主 DB `77810ccc…`、官方 net、parser、loader/mproxy/libumsg、`/init`、provider、omcimain。QEMU CLI/SW-13/TAB-15 证据因此适用于本镜像（除板级 portinfo shim）。

## 2. 逐行判定

| 行 | 项 | 判定 | 依据摘要 |
|---|---|---|---|
| a | 启动健康 | **PASS**（write-sect PENDING-CREDENTIALS） | banner #149；26 模块；0 Oops/WARN/BUG；storm guard provider=1/bound=1；guest 主 DB/init/provider/omcimain/portinfo 哈希；`1342177280.mem` 计数 0 |
| b | 官方激活标记 | **PASS**（对象直证；自然 omcimain 延迟为 no-OLT 诚实行为） | bundle overlay=8、pckg links=8；portinfo magic hook；net 活堆 `PON@eth5`+`/pckg/pon/nova/bin/omcimain`+`omciibc_devname=eth5`；DT `ros-name=pon1` |
| c | 顺序修复证明 | **PASS** | provider 16.1 s 启动、absent deferred；对象 56.936 s 绑定；45 s 后（绝对 61.05 s）acquire；state 已填充（wait-optical-signal/rx -40.00/phy_ready 1/O1） |
| d | OMCIMAIN 桥 | **PARTIAL** | pond pid 1109 + socket + P-B-10 + pondctl RC=0；自然 omcimain/bridge 不存在（carrier=0）；受控探针 is_omci_ready=1、net check_ready=1，但无 mib 向量/bridge（官方 net 需 PON link/configure 状态） |
| e | CLI 行 | **PENDING-CREDENTIALS** | print/detail/value-list/terse/set/monitor 未执行；hash-parity + QEMU c5_cli 期望 |
| f | SW-13 电池 | **PENDING-CREDENTIALS**（dbgsh 可及部分 PASS） | QEMU 48 探针 0 差异、TAB 15/15；板上 parser/loader/net 存活、parser 仅映射官方 DB、0 crash |
| g | WinBox/webfig | **PASS（文件/HTTP）**；PON 实点 USER-VISIBLE | `c2106323…`/`fd362f85…`，HTTP 200 同哈希 |
| h | 台账 | 已写 | `XG040G-PON-MENU-003` PARTIAL；本板账 Boot #62 |
| i | 终态 | **RUNNING / 锁 FREE** | ping 3/3、SSH banner、26 模块、0 crash；串口归档 |

## 3. 详细证据

### 3.1 行 a — 启动健康

- 串口：`Bytes transferred = 121654431 (7404c9f hex)`；`Linux version 6.18.60 … #149 SMP`。
- 模块：`/proc/modules` 26 项；baseline 23 全在；PON 3 载序 `airoha_pon_frontend_core → airoha_en7572 → airoha_xpon`。
- 崩溃：串口 crash 模式 0；dmesg `Oops|WARNING:|BUG:|kernel panic` = 0。UBI mtd3 `failed to attach` 与 Boot #61 基线**逐字同形**（mtdram 既有现象，非本轮回归）。
- Storm guard：`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1；串口 77,123 B，5 min 窗口 61,616 B（阈值 1 MB）。
- guest：主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`；loader/mproxy/libumsg 不变；console 目录 `1342177280.mem` 计数 0。
- write-sect：PENDING-CREDENTIALS（无 CLI）；RAM-only、未 saveenv 成立。

### 3.2 行 b — 官方激活标记与对象

- `compat: bundle overlay: 8`、`compat: /pckg bundle links: 8`；`/pckg/pon/nova/bin/omcimain` 在 chroot 内可执行（`EXEC_RC=0`），`/ros/bndl/pon/nova/bin/omcimain` 哈希 `e53e2624…`。
- portinfo：`loading (flags=0x1 extra=0x0 ifname='eth5' pon_scan=0)` 1 次；`hooked eth5 flags=0x1 extra=0x0 magic=0xafaf4554` 1 次；`get_drvinfo #1..#3 dev=eth5 cmd=3 driver='en7581_fp' -> flags=0x1` 3 次。
- 官方 PON 对象：net（pid 970）堆 `0x1bff000–0x1c56000` 只读扫描得到 `PON@eth5 `、`/pckg/pon/nova/bin/omcimain`、`omciibc_devname=eth5`、`PON@eth5 OmciClient::`、`PON@eth5 Proc::`。官方 net 是唯一构造该对象的组件。
- **措辞更正**：内部名为 **PON@eth5**（W10-C 预测 PON@pon1；`sprintf` 的字符串参数是内核 iface name，`+4` 是 RouterOS string 数据偏移，不是跳过 4 字符）。RouterOS 显示名仍为 **pon1**：`/sys/class/net/eth5/of_node` → `.../ethernet@1fb50000/ethernet@2`，该节点 `ros-name=pon1`、`reg=0x02`。
- 自然启动下官方 net 未 fork/exec omcimain（`ps` 无进程、无 `/ros/ram/omcimain.log`）；eth5 `operstate=down`、`carrier=0`（无 OLT）。对象与合同已就绪，进程启动由 PON link/state 推进触发——no-OLT 诚实行为。

### 3.3 行 c — 顺序修复证明

- provider 启动：`/proc/978/stat` starttime=16.1 s；日志 `PON objects absent at start; acquire deferred`（不再有 Boot #61 的 ~16 s 空 self-test）。
- xpon 绑定：`[ 56.936387] PON resources bound to eth5`（MD32 56.824 s、provider data path 56.869 s、launcher objects 57.704 s/43 s）。
- provider 定时器：`PON objects present after 45s (timer); state acquire`；绝对时刻 16.1+45=**61.05 s**，晚于绑定 56.936 s（+4.11 s，5 s 定时器粒度）。
- state JSON：`{"lifecycle":"wait-optical-signal","optical_signal":"no","rx_power_dbm":"-40.00","tx_power_dbm":"-40.00","temperature_celsius":"41.96","voltage_volts":"3.3281","phy_ready":"1","onu_state":"O1","onu_id":"1023","service_ready":"no",…}`。
- debugfs 真值：`configured_mode/active_mode=xgpon`；`rx_power_8472=0x0001`（-40 dBm 类）；`los=0x01`（MD32 串口）；sysfs identity `active_serial_number=4c41420000000001`、`serial_number=4c41420000000001`、`registration_id=default-zero`。

### 3.4 行 d — omcimain / pond

- 自然态：无 omcimain 进程；`/ros/ram/omcimain.log`、`/ros/ram/omci-bridge.conf` 均不存在；`/proc/net/tcp` 无 3097 监听。
- pond：pid 1109 `airoha-pond --line line0`；`/var/run/airoha-pond.line0.sock` 在 `/proc/net/unix`；launcher `P-B-10: /var/run ready` 2 次；`pondctl status --line line0` RC=0，`channel_available=false`、`backend_state=inactive`（无 OLT，诚实）。
- is_omci_ready 输入：`/sys/class/net/eth5/xpon` 存在 + pond socket 存在。
- **受控契约探针（validator 诱发，非官方激活；RAM-only；已清理）**：手工拉起 `/pckg/pon/nova/bin/omcimain`（pid 1373）→ `misc check_ready` 回 `is_omci_ready=1`；net 连接 1 次、`misc check_ready` 1 次；45 s 内 `mib attr set=0`、无 bridge。清理后进程消失、无 3097 LISTEN（仅 TIME_WAIT）。
- 对照 QEMU：QEMU virtio carrier up，net 状态 `restarting-onu`，在 ready=1 后下发 11 条 mib set 并生成桥文件 `active_serial=4d4b544b12345678`（`v5_contract_capture.txt`）。板上 `wait-optical-signal`（无 OLT），net 不下发配置向量。结论：**is_omci_ready=1 是必要条件但非充分条件；mib 向量/bridge 需 PON link/configure 状态**。QEMU 证据按 hash-parity 适用，但板上 natural bridge 无 OLT 不可达，如实挂 PENDING。

### 3.5 行 e/f/g — CLI、SW-13、WinBox

- CLI：无 `ROS_USER/ROS_PASSWORD/SSHPASS`；SSH 仅 banner `SSH-2.0-ROSSSH`；串口控制台非交互 CLI。`/interface ethernet pon print/detail/value-list/terse/set/monitor`、非法值校验、`get value-name` 官方空输出行为均未复跑，记 PENDING-CREDENTIALS。
- SW-13/TAB/S1：同样 PENDING-CREDENTIALS。QEMU 参考：`c5_sw13.json`（`dfe7f427…`）48 探针 0 decision-token 差异；`c5_tab15.json`（`67e37d05…`）15/15；`c5_cli.json`（`77581978…`）print/detail/value-list/set/monitor 全 PASS。
- 板上 dbgsh 可及：parser（pid 1069）/loader/net 存活；parser maps 仅 `1073741824.mem@0x40000000`，无 `1342177280.mem`；`Console has crashed`=0。
- WebFig：`roteros.info=c2106323…`（116 B）、`roteros-49b6827495d96165.jg.gz=fd362f85…`（115,168 B），管理口 HTTP 两文件 200 且响应体同哈希。WinBox `Interfaces → PON` 实点与官方字段消费为 USER-VISIBLE，留给用户。

## 4. PENDING-CREDENTIALS（零凭据、零落盘、不猜）

1. `/interface ethernet pon print / print detail / value-list / terse / count-only / set / monitor` 及非法值校验（官方 CLI 认证）。
2. `write-sect-since-reboot` / `write-sect-total`（RAM-only 纪律成立，但官方读数需认证）。
3. SW-13 48 探针、TAB-15、S1 七菜单。
4. WinBox 登录后 `Interfaces → PON` 四 tab 实点、官方字段消费与双向同步（用户操作）。
5. `get <numbers> value-name=...`：W10-C 已证官方基线对本镜像同样空输出（官方行为，非本实现缺陷）；如需复跑仍要凭据。

## 5. 关键发现

1. **PON@eth5 vs PON@pon1（文档更正）**：官方 net 的内部 PonTrex 名使用内核 iface name（eth5），RouterOS 显示名由 DT `ros-name=pon1` 决定；W10-C §2.1 的 “PON@pon1” 是预期而非实测。CLI 行 NAME 仍应为 pon1；内部名以 net 活堆为准。
2. **omcimain 启动门控**：官方 net 在 PON link/state 推进前不 fork/exec OmciClient；只要 carrier=0（无 OLT），即使 is_omci_ready=1 也不会下发 11 条 mib set，因此 `/ram/omci-bridge.conf` 不会自然出现。该行为与 QEMU（carrier up）差异由官方二进制状态机决定，不是 W10-C 实现缺陷。板级要验证 bridge 需真实 OLT 或后续 REA 确认的可控状态注入（本轮未做，遵守官方行为）。
3. **顺序修复闭环**：provider 由 16.1 s 一次性空读改为对象出现后（56.9 s→61.05 s，定时器 45 s）获取，state 已填充；Boot #61 的缺陷消失。
4. **Hash-parity**：生产 initrd 与 QEMU c4 仅 portinfo 一成员差异；官方 net/parser/主 DB/provider/omcimain/`/init` 逐字节相同，QEMU 行为证据可迁移。
5. **基线同形**：UBI mtd3 attach 失败与 Boot #61 串口逐字相同，非本波回归；storm guard 通过。

## 6. 终态与证据索引

- 板卡 **RUNNING（Boot #62 FIT）**；ping 3/3、`SSH-2.0-ROSSSH`、26 模块、0 crash；单飞锁 **FREE**（外部 holder 结束释放）；串口 `serial/b62-boot62.log` **%d B** sha256 `%s`；marker `%s`；driver 事件 `%s`。
- 回滚路径（未触发）：Boot #61 FIT `xg-md-boot61-w10b.itb` sha256 `2af4b821…ee502c`（保留于 `/srv/tftp/xg-md/`）。
- 证据：`00_preflight/`（FIT/initrd/成员/hash-parity/relay/pre-state）、`10_health/`、`20_provider/`（provider 日志/state/ordering/debugfs/sysfs）、`30_omci/`（pond/natural/controlled probe）、`40_cli_parity/`、`50_webfig/`、`60_final/`、`serial/`、`logs/`、`tools/`、`result_b62.json`、`row_b62.json`、`ledger_section_b62.md`、`SHA256SUMS`。
- 依据：W10-C `$S/pon_campaign/official_pon_cli_20261207.md`（sha `%s`）；W10-B `parser_rea_20261207.md`（sha `c30fce75…`）。

（完）
''' % (FIT, FIT_SIZE, K[:16], DTB[:16], INITRD[:16], QEMU_IR[:16],
       BA_FILE[:16], BA_LINE[:16], serial_size, serial_sha, marker_sha,
       driver_sha, W10C_MD)
with open(B + '/report.md', 'w', encoding='utf-8') as f:
    f.write(report)

# ---------- SHA256SUMS ----------
rows = []
for root, dirs, files in os.walk(B):
    for fn in sorted(files):
        p = os.path.join(root, fn)
        if fn == 'SHA256SUMS':
            continue
        rows.append('%s  %s' % (sha(p), os.path.relpath(p, B)))
rows.sort(key=lambda x: x.split('  ', 1)[1])
with open(B + '/SHA256SUMS', 'w', encoding='utf-8') as f:
    f.write('\n'.join(rows) + '\n')
print('ROW', row['id'], status)
print('RESULTS_JSONL', r_before, '->', r_after)
print('BOARD_LEDGER', l_before, '->', l_after)
print('SHA256SUMS files=%d sha=%s' % (len(rows), sha(B + '/SHA256SUMS')))
