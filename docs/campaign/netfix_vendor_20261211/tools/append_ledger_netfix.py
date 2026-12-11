#!/usr/bin/env python3
import json, fcntl, time, os
L = '/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/ledger/results.jsonl'
C = '/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/netfix_vendor_20261211'
now = time.strftime('%Y-%m-%d %H:%M:%S')
common = dict(action='IT', applicability='Y', status='PASS', failures=[], ops=0,
              time=now, diag_absent=[], soft=[],
              cleanup='no board ops, no commit; modules PLANNED for coordinated boot')
rows = []
rows.append(dict(id='XG040G-NETFIX-VENDOR',
    path='NETFIX vendor-REA batch summary: XT-CUSTOM (xt_ein/ipt_psd/ulog/snif families), GENL-WGLOG, PRIV-894D',
    note=('VERDICTS: XT-CUSTOM=PASS(module-level; EINAT data-plane honest deferred); WGLOG=PASS; 894D=PASS. '
          'NEW KOS (11): xt_ein c6719446, ipt_psd aae5eb45, ulog 2149438f, ipt_ulog 8163adc2, ebt_ulog f8dbb79a, '
          'snif 0181d46a, ipt_snif 2ab4948b, ebt_snif a93127a2, wireguard 7d3009ac, netfix_test 9d7f6f72, '
          'l2mtu_test fc9a7229 (all vermagic 6.18.60 SMP mod_unload aarch64, built vs #152 Module.symvers d2af9a22...). '
          'PATCHES: 0015-ros-wglog-vendor-genl.patch a0d283d7...; 0016-roscompat-siocsifl2mtu.patch 227bc25e... '
          '(both patch -p1 self-check OK). '
          'QEMU: patched Image.gz e94b5a2b... (#153 test build from #152 source+0016); clean official initrd final smoke '
          'd562d9c0... NETFIX 12/12 + ULOG_LISTEN PASS (type111 payload212 prefix NETFIX type1) + SNIF_RECV PASS; '
          'wglog 37d4e074... family/group/created/deleted PASS; l2mtu 12326a58... native+32-bit compat rc0, '
          'handler+notifier 0x10023, EOPNOTSUPP after unload, ENODEV missing. REPORT netfix_vendor_20261211.md. '
          'No board ops, no commit.')))
rows.append(dict(id='XG040G-NETFIX-VENDOR-XT-CUSTOM',
    path='XT-CUSTOM: official 7.26beta7 vendor match/target modules xt_ein(EINAT), ipt_psd, ulog family (misc/ulog+ipt_ulog+ebt_ulog), snif family (misc/snif+ipt_snif+ebt_snif)',
    note=('REA (official module shas: xt_ein 0dba84ac, ipt_psd e96d7e48, ipt_ulog b44645c8, ipt_snif b5242d74, '
          'ebt_ulog 0cbe83df, ebt_snif 538cdc0f, misc/ulog 92038d67, misc/snif f573fa08) recovered ABI: '
          'EINAT rev0 fam2 size20 hooks0x11 (two 256-bucket hash tables, ctnetlink delete listener nl_groups=0xc, '
          'SNAT/DNAT nf_nat_setup_info, vendor status bits 0x200000/0x100000, ordered workqueue, expiry delayed work); '
          'psd rev0 fam2 size12; ULOG target/match rev0 f2/f10 size64 with 7.26 ulog_info 64B (extra u32@0x2c, '
          'char[16]@0x30) and ulog_packet_msg 0xa8B (mark@0x3c, flags@0x40, ct@0x44, ct tuples@0x48.., zone@0x90, '
          'ext@0x94/0x98, payload@0xa8); SNIF target rev0 size16 with mode0 5B magic 01 00 00 01 01 + eth/L3 and '
          'mode1 NTP timestamp format. Sources: GPL 7.25.1 ports for psd/ulog; no GPL for xt_ein/snif -> full REA '
          'recovery (src/xt_ein, src/snif). QEMU clean-initrd: all 8 modules insmod rc0; NETFIX_TEST 12/12 PASS; '
          'psd match on 2nd scan port PASS; ULOG_LISTEN PASS; SNIF_RECV 63B magic PASS; EINAT checkentry(ctnetlink '
          'bind) ret0. HONEST: EINAT target data path not exercised (needs confirmed conntrack; console .mem exposes '
          'endpoint-independent-nat); ULOG blocked in roscompat images by roscompat.ko NETLINK_NFLOG stub -> '
          'integration choice replace-stub vs exempt; console .mem has psd/sniff-target but no ulog literal '
          '(kernel-level gate).')))
rows.append(dict(id='XG040G-NETFIX-VENDOR-WGLOG',
    path='GENL-WGLOG: RouterOS private WireGuard logging generic-netlink family provider',
    note=('Provider determination (S-13): official 7.26beta7 drivers/net/wireguard/wireguard.ko (sha af5c9536) '
          'contains wglog x2; upstream 6.18 wireguard 0; MikroTik GPL 7.25.1 patch adds drivers/net/wireguard/logger.c '
          '(patch lines 228606-228700) + uapi WGLOG block (736728-736751) + calls in device.c/peer.c/socket.c/timers.c/'
          'main.c -> official provider is inside the vendor wireguard module, not a separate module; no falsifying '
          'negative. Implementation: patch 0015-ros-wglog-vendor-genl.patch (a0d283d7..., 380 lines) adds logger.c/h '
          '+ wglog_uapi.h + 12 call sites + uapi WGLOG block; OOT-built wireguard.ko 7d3009ac (depends udp_tunnel,'
          'ip6_udp_tunnel,libchacha20poly1305,libcurve25519). QEMU: deps loaded, our wireguard loaded; '
          'CTRL_CMD_GETFAMILY(wglog) family id=26, mcast group name=wglog id=9; join -> RTM_NEWLINK wgnt0 => '
          'Interface created event; RTM_DELLINK => Interface deleted event; all PASS (wglog_session3.txt 37d4e074...). '
          'In-tree integration pending future coordinated kernel build (patch delivered); no board ops.')))
rows.append(dict(id='XG040G-NETFIX-VENDOR-PRIV-894D',
    path='PRIV-894D: RouterOS SIOCSIFL2MTU (0x894d) dev_ifsioc semantics + 6.18 ABI-safe compat implementation',
    note=('Semantics (two authorities): MikroTik GPL linux-5.6.3.patch sockios.h 736663 SIOCSIFL2MTU 0x894D; '
          'dev_ioctl.c 744819 case: netif_device_present -> ops->ndo_change_l2mtu(dev, ifr_mtu) -> err; if (dev->flags '
          '& IFF_UP) call_netdevice_notifiers(NETDEV_CHANGEL2MTU); compat_sock_ioctl_trans 753550 adds SIOCSIFL2MTU; '
          'official 7.26 vmlinux REA kernel726 0x62c2d0 shows netdev_ops+0x80 and notifier 0x23. net sites: '
          'FUN_00041dd0 (iface init, netdev+0x40) and FUN_000410f0 (set mtu/l2mtu, netdev+0xf4), 32-bit ARM via '
          'nv::ifreqIoctl. Design: 6.18 net_device_ops is fully packed (0x2a8, last ndo_hwtstamp_set@0x2a0, 85 members, '
          'zero holes measured by preprocessor+offsetof); appending a member would make unpatched OOT modules '
          '(wireguard/switch) OOB-read their ops table, so implementation is an ABI-zero-risk registry compat layer: '
          'include/linux/netdev_l2mtu.h + netdev_l2mtu_handler_register/unregister + netdev_change_l2mtu; dev_ifsioc '
          'case identical semantics; private NETDEV_CHANGEL2MTU=0x10023; net/socket.c compat case; sockios.h define. '
          'Patch 0016 227bc25e...; official GPL 5.6.3 tree has zero ndo_change_l2mtu assignments, so -EOPNOTSUPP for '
          'devices without handler is official-equivalent. Test kernel: private O=build k894d from #152, Image.gz '
          'e94b5a2b... (#153 test UTS), source restored+sha-verified after build; build151 Module.symvers untouched. '
          'QEMU (smoke_transcript5.txt 12326a58...): l2mtu_test registers handlers; native l2mtu_ioctl lo rc0 + '
          'CALL/NOTIFY 0x10023; 32-bit armhf l2mtu_ioctl32 lo rc0 + CALL/NOTIFY (compat path proven); missing dev '
          'ENODEV; after rmmod handler -> EOPNOTSUPP errno95. Per-device switch/en7581 callback support is a '
          'documented follow-up only if official closed switch ops proves it.')))
with open(L, 'a') as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    for r in rows:
        r.update(common)
        f.write(json.dumps(r, ensure_ascii=False, separators=(', ', ': ')) + '\n')
    f.flush()
    os.fsync(f.fileno())
    fcntl.flock(f, fcntl.LOCK_UN)
json.dump(rows, open(C + '/ledger_rows_netfix_vendor.json', 'w'), ensure_ascii=False, indent=1)
print('LEDGER_APPENDED', [r['id'] for r in rows])
print('LEDGER_LINES', sum(1 for _ in open(L)))
