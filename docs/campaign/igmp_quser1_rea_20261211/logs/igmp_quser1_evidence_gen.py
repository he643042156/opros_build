import os

base = "/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_quser1_rea_20261211/evidence"
os.makedirs(base, exist_ok=True)


def w(name, text):
    with open(os.path.join(base, name), "w") as f:
        f.write(text)


w("gate_strings_0x30490.txt", """FUN_00030490 (MLAG peer-port gate) literal pool and resolved strings
target: /nova/bin/bridge2 sha256 38870f2c054e1b476752a906e939d252795f7443a40af181091a6207a26d08a0
mapping: VA = file offset + 0x10000 (ROS ARM ELF32, first LOAD)

literal pool VA -> string VA -> string
0x30574 -> 0x52c28 -> "bridge disabled"            (bridge->enabled byte at +0x1c == 0)
0x30584 -> 0x52c38 -> "no peer port info"          (registry lookup by peer ifindex failed, or flags & 0x82)
0x30588 -> 0x52c4a -> "peer port not bridged"      (entry+0x48 == 0, no attached port handler)
0x3057c -> 0x52c60 -> "peer port belongs to different bridge"
0x30580 -> 0x52c86 -> "bridge not running"         (FUN_00021dfc(bridge entry) == 0)
0x3058c -> 0x52c99 -> "peer port not running"      (FUN_00021dfc(peer entry) == 0)
0x30590 -> 0x52caf -> "peer port is an mlag bond"  (entry type == 0x28 && entry+0x68 != 0)

FUN_00021dfc (running predicate):
0x21dfc: return (~*(uint *)(param_1 + 0x10) & 0x80400) == 0;
i.e. status flags must have BOTH bit 0x400 and bit 0x80000 set (R-running mask).

Instruction anchors in FUN_00030490:
0x30498 ldrb r4,[r0,#0x1c]            ; enabled
0x304ac ldr  r1,[r0,#0xfc]            ; peer port ifindex
0x304b4 bl   0x215d0                  ; registry lookup
0x304c4 tst  r3,#0x82                 ; reject deleted/absent flags
0x304cc ldr  r0,[r6,#0x48]            ; attached port handler
0x30500 bl   0x21dfc                  ; bridge running
0x30540 bl   0x21dfc                  ; peer port running
0x30554 cmp  r3,#0x28                 ; mlag bond type
0x30564 cmp  r3,#0                    ; type+0x68 must be 0
""")

w("membership_sites.txt", """Official /nova/bin/bridge2 (sha256 38870f2c...; ARM32 ELF) NETLINK_ADD_MEMBERSHIP enumeration
wrapper: FUN_00029564 at 0x29564
  setsockopt(fd, SOL_NETLINK=0x10e, NETLINK_ADD_MEMBERSHIP=1, &group, 4)

ADD sites (all setsockopt opt=1):
1) FUN_0002d5e0 @0x2d5e0, group 3 (RTNLGRP_NEIGH)
   guard: *(char *)(param_1+0x144) == 0 (one-time global FDB monitor init)
   callers: FDB store init path (0x2d5e0 called from object start; one-shot byte)
2) FUN_00030fec @0x30fec, group 0x1a (26, RTNLGRP_MDB)
   guard: *(byte *)(param_1+0x110) != 0 -> return; set to 1 after subscription
   callers: 0x2d6b0 (bridge/switch port-add config path, near "HW: switchEnable"),
            0x33194 (MLAG engine creation block), 0x40f78
3) FUN_00033194 @0x33194, group 0x22 (34, vendor RTNLGRP_BRIGMP)
   site: 0x3343c mov r1,#0x22; 0x33440 ldr r0,[r8],#0x24; 0x33444 bl 0x29564
   guard: inside state==3 creation block, reached only when FUN_00030490 (MLAG peer-port
          gate) returns nonzero; no config-property check inside the block.
   callers: FUN_000339b8 (BridgeHandler::setConfig -> 0x33194 with state 1/2),
            FUN_00033868 (state refresh -> 0x33194 with state 3/1),
            FUN_0001e4d0 ("bridgeDisable" -> state 0, no creation),
            FUN_00035998 (MLAG handler -> FUN_00033868).

DROP sites (opt=2, no ADD):
- FUN_0002e0ac @0x2e0ac: opt=2 group 3 ("FDB: stopUpdate", shutdown path)
- FUN_0003557c @0x3557c: opt=2 group 0x1a (26) when the bridge-mdb store's port list empties
- no DROP for group 0x22 anywhere in bridge2.

Other SOL_NETLINK setsockopts (not membership):
- FUN_0004d4b4 @0x4d4b4: opt=10 (CAP_ACK), opt=11 (EXT_ACK) on the main netlink socket.
Legacy bind() nl_groups: none found; all memberships use setsockopt.
""")

w("trigger_chain.txt", """Exact trigger chain for group 34 subscription
1) Config source: RouterOS bridge property mlag-peer-port (bridge print detail shows it; default none).
   Message attr 0x84 -> config struct +0xe0 (FUN_00034a9c reads 0x84 into +0xe0).
   FUN_0001e858 copies config struct into BridgeHandler+0x1c, so bridge+0xfc == attr 0x84 (peer ifindex).
2) FUN_000339b8 (BridgeHandler::setConfig) compares new peer ifindex (config+0xe0) with bridge+0xfc
   and calls FUN_00033194(param_1, 1 or 2). 0x33194 state machine:
   0x33198 cmp r1,#3; 0x331a8 beq 0x331e4 (state 3 -> creation)
   0x331ac cmp r1,#1; beq 0x335d8 (state 1: destroy helper, state=2, then gate)
   0x331b4 cmp r1,#2; beq 0x335ec (state 2: gate)
   0x335ec bl 0x30490; 0x335f8 bne 0x331dc (gate pass -> state=3 -> creation)
3) FUN_00030490 is the MLAG peer-port validator (failure strings above). It requires:
   - bridge enabled (+0x1c != 0)
   - peer ifindex (+0xfc) resolves in the interface registry
   - peer status flags (entry+0x10): (flags & 0x82) == 0
   - attached port handler (entry+0x48 != 0) and same bridge identity
   - bridge entry running and peer entry running: (flags & 0x80400) == 0x80400
   - peer is not an MLAG bond: if entry type == 0x28 then entry+0x68 == 0
4) Creation block 0x331e4..:
   - 0x33424 bl 0x30fec (ensure group 26 MDB subscription on the bridge-mdb store)
   - 0x3343c..0x33444 setsockopt(SOL_NETLINK,1,&34)  <-- group 34 subscription
   - 0x33448.. registers FUN_00032b90 on DAT_0005b6c0 (+0x24/+0x28)
   - timer 0x33900 armed at 500 ms (0x337b8: FUN_0001a22c(helper+0xf4,500))
5) Runtime lifetime: FUN_00033900 first checks helper+0xe4; if != 2 it calls
   FUN_00033868(bridge,1,0) and stops state 3. helper+0xe4 becomes 1 on "peer connected"
   (FUN_00035998 case 1) and 2 only after an MLAG peer hello message (case 2).
   Therefore, without a live MLAG peer, the engine is created, subscribes group 34, and is
   stopped by the 500 ms timer; the netlink membership itself has no DROP path and persists.
6) Consumer: FUN_00032b90 parses MDBA_IGMP attrs 1=packet, 2=port ifindex, 3=VID; it requires
   the attr-2 entry to be type 0x28 with +0x68 (master) != 0 and the per-port flag +0x1b set;
   it then emits nv message type 5. FUN_00035998 case 5 receives it and calls FUN_00042468
   ("[ERR] inject igmp: ") to send netlink message 0x50073 with attrs 1/2/3.
   => the full injection path is MLAG-bond (type 0x28) specific.
""")

w("board_evidence_excerpt.txt", """B4 runtime evidence excerpt (from igmp_b234_closure_20261210_work)
run_b4diag_20261210T152500Z.log:
  /interface bridge print detail -> 0 R name="br-igmp" ... protocol-mode=none
      igmp-snooping=yes ... mlag-peer-port=none
  /interface bridge port print detail -> interface=ether3 bridge=br-igmp ... hw=yes
  netlink_setsockopt kprobe on bridge2 PID 3848:
      opt=0xa val=1 (CAP_ACK), opt=0xb val=1 (EXT_ACK)
      opt=0x1 val=3  (ADD_MEMBERSHIP RTNLGRP_NEIGH)
      opt=0x1 val=26 (ADD_MEMBERSHIP RTNLGRP_MDB)
      G34_HITS=0 (no val=0x22)
run_plain2_20261210T151952Z.log: bridge br-igmp R; same mlag-peer-port=none; br_igmp_notify fires.
All four B4 topologies (ether3-only, lan3-only, lan3+ether3, warm daemon+ether3) had
mlag-peer-port=none and never subscribed group 34.
Board kernel netdev flags observed in run_diag (reference only):
  eth1_flags=0x1303, br0_flags=0x1003 (upstream 6.18 flags; no vendor private bits).
""")

w("source_check.txt", """Our recovered bridge2 source cross-check
The recovered tree /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/bridge2 is the KERNEL
module (net/bridge replacement), not the official userspace C++ daemon.
Relevant kernel emission path (mirrored in git opros_fwdfast modules/bridge2):
  br_private.h: RTNLGRP_BRIGMP 34 (private vendor group)
  br_mdb.c: br_igmp_notify() -> rtnl_notify(..., RTNLGRP_BRIGMP, ...) at ~line 1813
            br_igmp_add() registered as RTM_NEWIGMP handler (~line 1810)
Our module emits the 0x73 notification unconditionally for snooped IGMP frames and accepts
RTM_NEWIGMP injections; it contains no NETLINK_ADD_MEMBERSHIP call and no MLAG logic.
The MLAG peer-port gate and group-34 subscription live only in the official userspace
/nova/bin/bridge2 (functions above). Input needed for our source: none; kernel side is
correct. To get the official userspace to consume group 34, the bridge must have a valid
mlag-peer-port and (for injection) an MLAG bond carrying the IGMP frames.
""")

print("written")
