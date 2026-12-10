#!/usr/bin/env python3
"""Boot #70 deliverables: gate_results.json, result/row JSON, results.jsonl
append (append-only, before/after sha), final_state.json."""
import hashlib
import json
import os
import time

S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board70_igmp_20261210'
R_WORK = '/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/results.jsonl'
R_REPO = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/'
          'docs/campaign/ledger/results.jsonl')
LEDGER = ('/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/board/'
          'BOARD_BOOT_LEDGER.md')

FIT = 'c5e0f463f2329f16e77d9ddc8d30001cf7249d54fbec22a220b7b3deeb9e450c'
FIT_SIZE = 122040631
KERNEL = '5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea'
DTB = 'cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244'
INITRD = 'd98333de0fd6870ac1116bb3a5097ddf6fe3728521e2213ac931b2c39fdd792a'
INITRD_SIZE = 104926520
INITRD_BASE = 'f4d91a383781e9969a276869b69d0af67c4a59a82b3bf3e33041f512e6441e08'
INITRD_BASE_SIZE = 104910920
KO_OLD = 'adfb1157956619a243652c6b86defcb1350df6f64752d671ea48454200c177ba'
KO_NEW = 'de5f646f7401f1573f0365b90380886883c17f5d1e9c74b765171a1c4b9e53a3'
SERIAL = '3c9673112d1ec07a9b93d20465b93a24423caf4fbbc4ed0e45e1278c566abbff'
SERIAL_MARKER = '7db9bcbaeeafd391ba9797f9754ff53b80557881511b6fa1715dfe3656b221b1'
LEDGER_AFTER = 'cedfa494dd9d5a0bd0bd4d89fb4aef366320feebc87b9aa262fb028fd9b05853'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


gates = [
    {
        'id': 'B1', 'name': '加载/静态', 'judgment': 'PASS',
        'summary': 'bridge2.ko de5f646f… 在真机 #149 加载 Live；26 模块；dmesg 0 '
                   'Oops/WARN/BUG、0 Unknown symbol、无 rtmsgindex；kallsyms 四个新符号'
                   '可见；官方二进制零改动。',
        'evidence': [
            '10_health/bridge2_module_file_hash.txt',
            '10_health/bridge2_module_line.txt',
            '10_health/proc_modules.txt',
            '10_health/module_count.txt',
            '10_health/kallsyms_igmp.txt',
            '10_health/dmesg_full.txt',
            '10_health/dmesg_crash_count.txt',
            '10_health/dmesg_unknown_symbol_count.txt',
            '10_health/sys_module_bridge2.txt',
            '10_health/official_elf_hashes.txt',
        ],
        'notes': '模块 init（br_init→br_netlink_init→br_igmp_rtnl_init）成功是模块 Live '
                 '的必要条件：rtnl_register_many 失败会使模块加载失败，故 B1 同时证明 '
                 '0x73 doit 注册路径成功。br_igmp_add 为 static，kallsyms（KALLSYMS_ALL）'
                 '可见：br_igmp_add/br_igmp_rtnl_init/br_igmp_rtnl_uninit/br_igmp_notify。',
    },
    {
        'id': 'B2', 'name': '发射（官方 CLI 建桥 + 真实 IGMP）',
        'judgment': 'PENDING-CREDENTIALS',
        'summary': '板上无 ROS 桥（/sys/class/net 无任何带 bridge/ 子目录的 netdev），'
                   '官方 /nova/bin/bridge2 daemon 未运行；种子 defconf 为官方 stock 配置'
                   '（仅 ether1 192.168.88.1/24），无 igmp-snooping 桥。无 ROS_* 凭据，'
                   '无法按 §8 用官方 CLI 建桥发真实 IGMP 报告，本门板上不可执行。',
        'evidence': [
            '20_gates/bridge_netdevs.txt',
            '20_gates/ps_official.txt',
            '00_preflight/pre_defconf_custom.txt',
            '00_preflight/pre_sys_class_net.txt',
            '20_gates/kprobe_setup.txt',
            '20_gates/kprobe_trace_20s.txt',
        ],
        'notes': 'QEMU 已 19/19 通过（emit 8 例逐字节）；板上 kprobe br_igmp_notify 注册成功、'
                 '无桥基线 20 s 计数 0。需用户侧官方 CLI 建桥（见 §4）后重跑。',
    },
    {
        'id': 'B3', 'name': 'MDB/转发', 'judgment': 'PENDING-CREDENTIALS',
        'summary': '无 ROS 桥 ⇒ 无 MDB；/interface bridge mdb 为官方 CLI，需凭据。',
        'evidence': ['20_gates/bridge_netdevs.txt', '20_gates/proc_net_igmp.txt',
                     '20_gates/proc_net_dev.txt'],
        'notes': 'QEMU 已证 RTM_GETMDB dump 与 RTM_NEWMDB 通知；板级待桥建立后复验。',
    },
    {
        'id': 'B4', 'name': '注入受理（官方用户态 hop / Q-USER-1）',
        'judgment': 'PENDING-CREDENTIALS',
        'summary': '官方 /nova/bin/bridge2 未运行、无 ROS 桥，官方注入 hop 板上无法触发；'
                   'kprobe br_igmp_add 注册成功且基线 0 次。Q-USER-1 保持 PENDING-USER。',
        'evidence': ['20_gates/ps_official.txt', '20_gates/bridge_netdevs.txt',
                     '20_gates/kprobe_setup.txt', '20_gates/kprobe_trace_20s.txt'],
        'notes': '内核侧受理与 MDB 落地 QEMU 10/10 已过；官方 daemon hop 需真实 ROS 桥。'
                 '官方二进制 /nova/bin/bridge2 未改动（38870f2c…）。',
    },
    {
        'id': 'B5', 'name': '无回环/无风暴', 'judgment': 'PARTIAL',
        'summary': '无桥基线 20 s：br_igmp_notify=0、br_igmp_add=0（无虚假通知/注入）；'
                   'CPU/softirq 基线稳定；无风暴。正向“注入不再触发通知”需 B4 成功注入，'
                   '当前 PENDING-CREDENTIALS。',
        'evidence': ['20_gates/kprobe_trace_20s.txt', '20_gates/proc_stat_t0.txt',
                     '20_gates/proc_stat_10s.txt'],
        'notes': 'kprobe 未做 buffer 扩容（Boot #23 OOM 教训）；tracefs 用后已 umount。',
    },
    {
        'id': 'B6', 'name': '回归', 'judgment': 'PARTIAL',
        'summary': '启动健康 PASS：26 模块、0 crash、PON/provider fix11 在线、ping 3/3、'
                   'TCP 8291 OPEN、官方 ELF 哈希全同；VLAN filtering / DHCP snooping / '
                   'fast-path / 桥端口增删与 write-sect 均需官方 CLI 配置，'
                   'PENDING-CREDENTIALS。',
        'evidence': ['10_health/official_elf_hashes.txt', '30_serial/serial_analysis_b70.json',
                     '40_final/ping_final.txt', '40_final/tcp_final.txt',
                     '40_final/ledger_section_b70.md'],
        'notes': 'RAM-only 协议由 xg_boot.sh 台账记录（瞬态 setenv、未 saveenv、'
                 '无 flash/NAND 写）；write-sect 数值读取需官方 CLI（无凭据）。',
    },
    {
        'id': 'B7', 'name': '回退', 'judgment': 'PARTIAL',
        'summary': 'git apply -R 后六文件源码哈希逐字节回到报告 §1 基线（与 src_base、'
                   'repo baseline 相同）；反向补丁基线可编译（7dfc4a71…/3,279,720 B/'
                   'vermagic 6.18.60 SMP mod_unload aarch64）；因工具链差异（内核 0336f6 '
                   'vs 模块构建 15f715）二进制哈希不等于 #67 initrd 内 adfb1157…；'
                   '行为 no-op 复验需 CLI → PENDING-CREDENTIALS。',
        'evidence': ['40_final/rollback_offline/rollback_source_hashes.txt',
                     '40_final/rollback_offline/rollback_verdict.txt',
                     '40_final/rollback_offline/build_baseline_rollback.log',
                     '40_final/rollback_offline/rollback_module_hash.txt',
                     '40_final/rollback_offline/Module.symvers.*.txt'],
        'notes': 'Module.symvers build149 前后/恢复三个哈希均为 b2d2f7c8…（未污染）。',
    },
]

q_user_1 = {
    'status': 'PENDING-USER',
    'summary': '官方 /nova/bin/bridge2（sha256 38870f2c…，未改动）在板上未运行；'
               '板上无 ROS 桥对象，官方 0x73 注入 hop 无法触发，故 Q-USER-1 无法在本波'
               '凭据受限环境内闭环。',
    'blocked_by': '无 ROS_* 凭据；种子 defconf 无桥；官方 daemon 由 ROS 桥对象驱动。',
    'required_user_actions': [
        '提供 ROS_* 凭据或用户以 WinBox/CLI 建桥：/interface bridge add '
        'name=br-igmp igmp-snooping=yes；/interface bridge port add bridge=br-igmp '
        'interface=<LAN口>；',
        '从桥端口侧注入真实 IGMPv2/v3 report/leave（STB 或测试仪），'
        '同时抓取串口/dmesg 与 /nova/bin/bridge2 日志；',
        '复跑 B2-B5：kprobe br_igmp_notify 计数 1:1、MDB 出现/老化、'
        '无 [ERR] inject igmp / tx nl:、无重复通知。',
    ],
}

gate_results = {
    'wave': 'IGMP 0x73 bridge2 board validation (S-7 step 4)',
    'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'boot': {'number': 70, 'fit': 'xg-md-boot70-igmp.itb', 'fit_sha256': FIT,
             'serial_sha256': SERIAL, 'result': 'PASS'},
    'gates': gates,
    'q_user_1': q_user_1,
    'overall': 'PARTIAL',
    'overall_note': 'Boot #70 PASS；B1 PASS；B2/B3/B4 PENDING-CREDENTIALS（无 ROS 桥/'
                    '无官方 daemon/无 CLI）；B5/B6/B7 PARTIAL（静态/负向证据充分，'
                    '正向行为需官方 CLI 配置）。',
    'pending': [
        {'id': 'write-sect=0', 'status': 'PENDING-CREDENTIALS',
         'note': '官方 CLI 读取；本波串口/台账证明瞬态 setenv 与 RAM-only 启动协议。'},
        {'id': 'B2/B3/B4 official-hop', 'status': 'PENDING-USER',
         'note': '见 q_user_1.required_user_actions。'},
        {'id': 'B6 VLAN/DHCP/fast-path regression', 'status': 'PENDING-CREDENTIALS'},
        {'id': 'B7 behavior no-op', 'status': 'PENDING-CREDENTIALS',
         'note': '源码回退已 PASS；二进制哈希因工具链差异不复现 adfb1157。'},
        {'id': 'provider republish on first getall', 'status': 'OBSERVED-0',
         'note': 'Boot #70 健康观测 republish=0（#67 为 ≥1）；本波非门，'
                 '可能为首个官方 getall 时序；不影响 IGMP 结论。'},
    ],
}
json.dump(gate_results, open(B + '/20_gates/gate_results.json', 'w'), indent=1)

result = {
    'id': 'XG040G-BR-IGMP-001',
    'wave': 'S-7 step 4 (board) + step 5 (commit)',
    'date': '2026-12-10',
    'board_boot': 70,
    'fit': {'name': 'xg-md-boot70-igmp.itb', 'sha256': FIT, 'size': FIT_SIZE,
            'tftp': '/srv/tftp/xg-md/xg-md-boot70-igmp.itb'},
    'kernel': {'sha256': KERNEL, 'size': 17088104, 'version': '6.18.60 #149'},
    'dtb': {'sha256': DTB, 'size': 24213},
    'initrd': {'sha256': INITRD, 'size': INITRD_SIZE,
               'base_sha256': INITRD_BASE, 'base_size': INITRD_BASE_SIZE},
    'bridge2_ko': {'before_sha256': KO_OLD, 'before_size': 3282392,
                   'after_sha256': KO_NEW, 'after_size': 3297992,
                   'member_diff_count': 1},
    'boot_result': 'PASS',
    'serial': {'path': B + '/30_serial/b70-boot70.log', 'size': 77019,
               'sha256': SERIAL, 'marker_sha256': SERIAL_MARKER},
    'ledger': {'path': LEDGER, 'after_sha256': LEDGER_AFTER,
               'boot_entry': 'Boot #70'},
    'gates': {g['id']: g['judgment'] for g in gates},
    'q_user_1': 'PENDING-USER',
    'overall': 'PARTIAL',
    'official_binaries_unchanged': True,
}
json.dump(result, open(B + '/40_final/result_b70.json', 'w'), indent=1)

row = {
    'id': 'XG040G-BR-IGMP-001',
    'path': 'bridge2 RTM_NEWIGMP (0x73) private ABI: kernel RTNLGRP_BRIGMP(34) nested notify + (PF_BRIDGE,0x73) flat inject doit with inject-suppression',
    'action': 'Boot #70 IGMP 0x73 bridge2 真机复核（S-7 step ④；FIT xg-md-boot70-igmp.itb；initrd 仅换 ros/lib/modules/6.18.60/net/bridge/bridge2.ko；RAM-only）',
    'applicability': 'Y',
    'status': 'PARTIAL',
    'note': ('Boot #70 PASS（FIT c5e0f463…/122040631 B；kernel #149 5402b2ba…/17088104 B；'
             'DTB cd34284b…/24213 B；initrd d98333de…/104926520 B；成员 diff=1：'
             'bridge2.ko adfb1157…(3282392 B)→de5f646f…(3297992 B)；串口 '
             '3c967311…/77019 B；板账 Boot #70 after cedfa494…；26 模块、0 Oops/WARN/BUG、'
             '0 Unknown symbol、PON/provider fix11 标记各 1、ping 3/3、TCP 8291 OPEN；'
             '官方 net/loader/mproxy/libumsg//nova/bin/bridge2(38870f2c…)/console.mem 哈希全同）。'
             'B1 PASS（kallsyms br_igmp_notify/br_igmp_rtnl_init/br_igmp_rtnl_uninit/'
             'br_igmp_add；sys_module initstate=live；模块 init 成功即 0x73 doit 注册成功）。'
             'B2/B3/B4 PENDING-CREDENTIALS（板上无 ROS 桥、官方 /nova/bin/bridge2 daemon 未运行、'
             '种子 defconf 无桥、无 ROS_* 凭据；kprobe 基线 20 s notify=0/add=0）。'
             'B5 PARTIAL（负向无虚假通知/注入；正向注入抑制待 B4）。'
             'B6 PARTIAL（启动健康/官方哈希 PASS；VLAN/DHCP/fast-path/桥端口与 write-sect 待官方 CLI）。'
             'B7 PARTIAL（git apply -R 六文件回到 §1 基线且与 src_base/repo 相同；'
             '反向基线可编译 7dfc4a71…/3279720 B，因工具链 0336f6 vs 15f715 二进制哈希≠adfb1157…；'
             '行为 no-op 待 CLI）。Q-USER-1 PENDING-USER；write-sect PENDING-CREDENTIALS。')
}
json.dump(row, open(B + '/40_final/row_b70.json', 'w'), indent=1)

# ---- append-only results.jsonl (work copy + repo copy) ----
before_work = sha(R_WORK)
before_repo = sha(R_REPO)
n_before_work = sum(1 for _ in open(R_WORK, 'rb'))
n_before_repo = sum(1 for _ in open(R_REPO, 'rb'))
line = json.dumps(row, ensure_ascii=False) + '\n'
with open(R_WORK, 'a', encoding='utf-8') as f:
    f.write(line)
with open(R_REPO, 'a', encoding='utf-8') as f:
    f.write(line)
after_work = sha(R_WORK)
after_repo = sha(R_REPO)
ledger_sha = sha(LEDGER)
final = {
    'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'results_jsonl_work': {'path': R_WORK, 'before_sha256': before_work,
                           'after_sha256': after_work,
                           'lines_before': n_before_work,
                           'lines_after': n_before_work + 1},
    'results_jsonl_repo': {'path': R_REPO, 'before_sha256': before_repo,
                           'after_sha256': after_repo,
                           'lines_before': n_before_repo,
                           'lines_after': n_before_repo + 1},
    'row_id': 'XG040G-BR-IGMP-001',
    'row_file': B + '/40_final/row_b70.json',
    'ledger': {'path': LEDGER, 'after_sha256': ledger_sha},
    'board_state': 'RUNNING Boot #70 (no rollback)',
}
json.dump(final, open(B + '/40_final/final_state.json', 'w'), indent=1)
print(json.dumps(final, indent=1))
