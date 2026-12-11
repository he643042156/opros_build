// rea decompile_all
// name: FUN_0004d4b4
// address: 0x4d4b4
// body: available
// range: 0x4d4b4-0x4e30b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0004dddc */
/* WARNING: Restarted to delay deadcode elimination for space: register */

undefined4 FUN_0004d4b4(void)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  int iVar4;
  ostream *poVar5;
  int *piVar6;
  char *pcVar7;
  void *__s;
  Handler *pHVar8;
  ASecMap *pAVar9;
  AMap *pAVar10;
  AHolder *this;
  undefined4 uVar11;
  undefined4 uVar12;
  int iVar13;
  ASecMap *pAVar14;
  message amStack_750 [4];
  message amStack_74c [4];
  message amStack_748 [4];
  message amStack_744 [4];
  undefined4 *local_740;
  undefined4 *local_73c;
  undefined4 local_738;
  undefined *local_734;
  undefined4 local_730;
  message amStack_72c [4];
  undefined4 local_728;
  message amStack_724 [4];
  undefined2 local_720;
  message amStack_71c [4];
  undefined2 local_718;
  undefined4 local_714;
  undefined4 local_710;
  socklen_t local_708 [2];
  undefined1 auStack_700 [36];
  sockaddr local_6dc [15];
  Looper aLStack_5e8 [1476];
  
  uVar2 = time((time_t *)0x0);
  srand(uVar2);
  nv::Looper::Looper(aLStack_5e8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
  piVar3 = malloc(0xc);
  piVar3[1] = 0;
  piVar3[2] = 0;
  *piVar3 = -1;
  DAT_0005b66c = piVar3;
  iVar4 = socket(0x10,3,0);
  if (iVar4 < 0) {
    poVar5 = (ostream *)operator<<((ostream *)cerr,"[ERR] opening netlink: ");
    piVar6 = __errno_location();
    pcVar7 = strerror(*piVar6);
    poVar5 = (ostream *)operator<<(poVar5,pcVar7);
    endl(poVar5);
    *piVar3 = iVar4;
    if (iVar4 != -1) goto LAB_0004d5b8;
  }
  else {
    local_734 = (undefined *)0x1;
    setsockopt(iVar4,0x10e,10,&local_734,4);
    setsockopt(iVar4,0x10e,0xb,&local_734,4);
    local_6dc[0].sa_data[0] = '\0';
    local_6dc[0].sa_data[1] = '\0';
    local_6dc[0].sa_data[2] = '\0';
    local_6dc[0].sa_data[3] = '\0';
    local_6dc[0].sa_data[4] = '\0';
    local_6dc[0].sa_data[5] = '\0';
    local_6dc[0].sa_data[6] = '\0';
    local_6dc[0].sa_data[7] = '\0';
    local_6dc[0].sa_data[8] = '\0';
    local_6dc[0].sa_data[9] = '\0';
    local_6dc[0].sa_family = 0x10;
    iVar13 = bind(iVar4,local_6dc,0xc);
    if (-1 < iVar13) {
      local_6dc[0].sa_family = 0;
      local_6dc[0].sa_data[0] = '\0';
      local_6dc[0].sa_data[1] = '\0';
      local_708[0] = 0xc;
      local_6dc[0].sa_data[2] = '\0';
      local_6dc[0].sa_data[3] = '\0';
      local_6dc[0].sa_data[4] = '\0';
      local_6dc[0].sa_data[5] = '\0';
      local_6dc[0].sa_data[6] = '\0';
      local_6dc[0].sa_data[7] = '\0';
      local_6dc[0].sa_data[8] = '\0';
      local_6dc[0].sa_data[9] = '\0';
      iVar13 = getsockname(iVar4,local_6dc,local_708);
      if (-1 < iVar13) {
        *piVar3 = iVar4;
        piVar3[2] = CONCAT22(local_6dc[0].sa_data._4_2_,local_6dc[0].sa_data._2_2_);
        goto LAB_0004d5b8;
      }
    }
    close(iVar4);
    poVar5 = (ostream *)operator<<((ostream *)cerr,"[ERR] bind netlink: ");
    piVar6 = __errno_location();
    pcVar7 = strerror(*piVar6);
    poVar5 = (ostream *)operator<<(poVar5,pcVar7);
    endl(poVar5);
    *piVar3 = -1;
  }
  poVar5 = (ostream *)operator<<((ostream *)cerr,"[ERR] netlink init failed");
  endl(poVar5);
LAB_0004d5b8:
  __s = malloc(0x3c);
  memset(__s,0,0x3c);
  DAT_0005b6c0 = __s;
  pHVar8 = malloc(0x148);
  nv::Handler::Handler(pHVar8);
  *(undefined ***)pHVar8 = &PTR_FUN_000543b4;
  FUN_00022564(pHVar8 + 0xa8);
  FUN_00022564(pHVar8 + 0xc4);
  FUN_00022564(pHVar8 + 0xe0);
  FUN_00022564(pHVar8 + 0xfc);
  *(undefined4 *)(pHVar8 + 0x11c) = 0;
  *(undefined4 *)(pHVar8 + 0x120) = 0;
  nv::AsyncReget::AsyncReget((AsyncReget *)(pHVar8 + 0x128));
  *(undefined4 *)(pHVar8 + 0x118) = 0;
  *(undefined4 *)(pHVar8 + 0x124) = 0;
  DAT_0005b5f4 = pHVar8;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0xa);
  pHVar8 = malloc(0x110);
  nv::Handler::Handler(pHVar8);
  *(undefined ***)pHVar8 = &PTR_FUN_00055450;
  FUN_0003a58c(pHVar8 + 0xa8);
  *(undefined4 *)(pHVar8 + 0xc4) = 0;
  *(undefined4 *)(pHVar8 + 200) = 0;
  string::string((string *)(pHVar8 + 0xcc));
  *(Handler **)(pHVar8 + 0x104) = pHVar8 + 0x104;
  *(Handler **)(pHVar8 + 0x108) = pHVar8 + 0x104;
  *(undefined4 *)(pHVar8 + 0xd4) = 0;
  *(undefined4 *)(pHVar8 + 0xd8) = 0;
  *(undefined4 *)(pHVar8 + 0xdc) = 0;
  *(undefined4 *)(pHVar8 + 0xe0) = 0;
  *(undefined4 *)(pHVar8 + 0xe4) = 0;
  *(undefined4 *)(pHVar8 + 0xe8) = 0;
  *(undefined4 *)(pHVar8 + 0xec) = 0;
  *(undefined4 *)(pHVar8 + 0xf0) = 0;
  *(undefined4 *)(pHVar8 + 0xf4) = 0;
  *(undefined4 *)(pHVar8 + 0xf8) = 0;
  pHVar8[0xfc] = (Handler)0x0;
  *(undefined4 *)(pHVar8 + 0x100) = 0;
  *(undefined4 *)(pHVar8 + 0x10c) = 0;
  pHVar8[0xd0] = (Handler)0x0;
  DAT_0005b5c8 = pHVar8;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x1);
  pAVar9 = malloc(0x120);
  string::string((string *)local_6dc,"/nova/store/bridgeports");
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,0,0x80000000,true);
  *(undefined ***)pAVar9 = &PTR_FUN_0005457c;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_00054274;
  *(ASecMap **)(pAVar9 + 0x100) = pAVar9 + 0x100;
  *(ASecMap **)(pAVar9 + 0x104) = pAVar9 + 0x100;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar9 + 0x108;
  *(ASecMap **)(pAVar9 + 0x10c) = pAVar9 + 0x108;
  *(undefined4 *)(pAVar9 + 0x11c) = 0;
  pAVar14 = pAVar9 + 0x110;
  DAT_0005b660 = pAVar9;
  *(undefined4 *)pAVar14 = 1;
  *(ASecMap **)(pAVar9 + 0x114) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x118) = pAVar14;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x2);
  pAVar9 = malloc(400);
  string::string((string *)local_6dc,"/nova/store/bridge-fdb");
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,1,0xfffffffd,false);
  *(undefined ***)pAVar9 = &PTR_FUN_00054b34;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_00054934;
  *(undefined **)(pAVar9 + 0x100) = &DAT_00054a48;
  *(undefined4 *)(pAVar9 + 0x110) = 0;
  local_6dc[0].sa_family = 0;
  local_6dc[0].sa_data[0] = '\0';
  local_6dc[0].sa_data[1] = '\0';
  local_6dc[0].sa_data[2] = '\0';
  local_6dc[0].sa_data[3] = '\0';
  local_6dc[0].sa_data[4] = '\0';
  local_6dc[0].sa_data[5] = '\0';
  pAVar14 = pAVar9 + 0x104;
  *(undefined4 *)pAVar14 = 1;
  *(undefined4 *)(pAVar9 + 0x120) = 0;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x10c) = pAVar14;
  pAVar14 = pAVar9 + 0x114;
  *(undefined4 *)pAVar14 = 1;
  *(undefined4 *)(pAVar9 + 0x130) = 0;
  *(ASecMap **)(pAVar9 + 0x118) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x11c) = pAVar14;
  pAVar14 = pAVar9 + 0x124;
  *(undefined4 *)pAVar14 = 1;
  *(undefined4 *)(pAVar9 + 0x140) = 0;
  *(ASecMap **)(pAVar9 + 0x128) = pAVar14;
  *(ASecMap **)(pAVar9 + 300) = pAVar14;
  pAVar14 = pAVar9 + 0x134;
  *(undefined4 *)pAVar14 = 1;
  pAVar9[0x144] = (ASecMap)0x0;
  *(ASecMap **)(pAVar9 + 0x138) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x13c) = pAVar14;
  *(code **)(pAVar9 + 0x14c) = FUN_0002e0ac;
  *(undefined4 *)(pAVar9 + 0x148) = 0;
  *(ASecMap **)(pAVar9 + 0x150) = pAVar9;
  FUN_0001a1f0(local_6dc);
  *(undefined4 *)(pAVar9 + 0x154) = 1;
  *(undefined4 *)(pAVar9 + 0x158) = 0;
  *(undefined4 *)(pAVar9 + 0x15c) = 0;
  *(undefined4 *)(pAVar9 + 0x160) = 0;
  pAVar9[0x164] = (ASecMap)0x0;
  FUN_00022564(pAVar9 + 0x168);
  *(undefined4 *)(pAVar9 + 0x184) = 0;
  *(undefined4 *)(pAVar9 + 0x188) = 0;
  *(undefined4 *)(pAVar9 + 0x18c) = 0;
  DAT_0005b5f8 = pAVar9;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x3);
  pHVar8 = malloc(0xb0);
  pAVar9 = DAT_0005b5f8;
  nv::Handler::Handler(pHVar8);
  *(undefined ***)pHVar8 = &PTR_FUN_00056fd8;
  *(undefined **)(pHVar8 + 0xa8) = &DAT_00057088;
  *(ASecMap **)(pHVar8 + 0xac) = pAVar9;
  DAT_0005b668 = pHVar8;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x65);
  pAVar10 = malloc(0x128);
  AMap::AMap(pAVar10,"/nova/store/bridge-msti",0x17,1);
  *(undefined ***)pAVar10 = &PTR_FUN_0005625c;
  DAT_0005b650 = pAVar10;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0xb);
  pAVar10 = malloc(0x128);
  AMap::AMap(pAVar10,"/nova/store/bridge-mst-override",0x1f,1);
  *(undefined ***)pAVar10 = &PTR_FUN_00056044;
  DAT_0005b5c4 = pAVar10;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0xc);
  pAVar10 = malloc(0x128);
  AMap::AMap(pAVar10,"/nova/store/bridge-vlans",0x18,1);
  *(undefined ***)pAVar10 = &PTR_FUN_00055664;
  DAT_0005b658 = pAVar10;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0xd);
  pHVar8 = malloc(200);
  memset(pHVar8,0,200);
  nv::Handler::Handler(pHVar8);
  *(undefined4 *)(pHVar8 + 0xa8) = 0xffffffff;
  *(undefined ***)pHVar8 = &PTR_FUN_000570d4;
  FUN_00022564(pHVar8 + 0xac);
  DAT_0005b664 = pHVar8;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x3e7);
  pAVar9 = malloc(0x128);
  string::string((string *)local_6dc,"/nova/store/bridge-mdb");
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,1,0xfffffffd,false);
  *(undefined ***)pAVar9 = &PTR_FUN_00055b50;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_00055e28;
  pAVar14 = pAVar9 + 0x100;
  *(undefined4 *)pAVar14 = 1;
  *(undefined4 *)(pAVar9 + 0x10c) = 0;
  *(ASecMap **)(pAVar9 + 0x104) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar14;
  *(undefined2 *)(pAVar9 + 0x110) = 0;
  *(undefined4 *)(pAVar9 + 0x114) = 0;
  *(undefined4 *)(pAVar9 + 0x118) = 0;
  *(undefined4 *)(pAVar9 + 0x11c) = 0;
  *(undefined4 *)(pAVar9 + 0x120) = 0;
  DAT_0005b5fc = pAVar9;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x9);
  this = malloc(0xb8);
  string::string((string *)local_6dc,"/nova/store/bridge-mlag");
  AHolder::AHolder(this,(string *)local_6dc);
  *(undefined ***)this = &PTR_FUN_00056e30;
  string::freeptr();
  *(undefined ***)this = &PTR_FUN_00056f04;
  DAT_0005b734 = this;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x28);
  pAVar9 = malloc(0x110);
  string::string((string *)local_6dc);
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,1,0xfffffffd,false);
  *(undefined ***)pAVar9 = &PTR_FUN_00057180;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_000567b8;
  *(undefined4 *)(pAVar9 + 0x10c) = 0;
  pAVar14 = pAVar9 + 0x100;
  *(undefined4 *)pAVar14 = 1;
  *(ASecMap **)(pAVar9 + 0x104) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar14;
  DAT_0005b700 = pAVar9;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0xe);
  pAVar9 = malloc(0x130);
  string::string((string *)local_6dc,"/nova/store/bridge-msrp-streams");
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,1,0xfffffffd,true);
  *(undefined ***)pAVar9 = &PTR_FUN_00057290;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_00056d20;
  *(undefined4 *)(pAVar9 + 0x10c) = 0;
  local_6dc[0].sa_family = 0;
  local_6dc[0].sa_data[0] = '\0';
  local_6dc[0].sa_data[1] = '\0';
  pAVar14 = pAVar9 + 0x100;
  *(undefined4 *)pAVar14 = 1;
  *(undefined4 *)(pAVar9 + 0x11c) = 0;
  *(ASecMap **)(pAVar9 + 0x104) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar14;
  local_6dc[0].sa_data[2] = '\0';
  local_6dc[0].sa_data[3] = '\0';
  local_6dc[0].sa_data[4] = '\0';
  local_6dc[0].sa_data[5] = '\0';
  pAVar14 = pAVar9 + 0x110;
  *(undefined4 *)pAVar14 = 1;
  *(undefined4 *)(pAVar9 + 0x120) = 0;
  *(ASecMap **)(pAVar9 + 0x114) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x118) = pAVar14;
  *(undefined1 **)(pAVar9 + 0x124) = &LAB_00050584;
  *(ASecMap **)(pAVar9 + 0x128) = pAVar9;
  FUN_0001a1f0(local_6dc);
  DAT_0005b65c = pAVar9;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0xf);
  pAVar9 = malloc(0x110);
  string::string((string *)local_6dc);
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,1,0xfffffffd,false);
  *(undefined ***)pAVar9 = &PTR_FUN_000573a0;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_000569d8;
  *(undefined4 *)(pAVar9 + 0x10c) = 0;
  pAVar14 = pAVar9 + 0x100;
  *(undefined4 *)pAVar14 = 1;
  *(ASecMap **)(pAVar9 + 0x104) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar14;
  DAT_0005b704 = pAVar9;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x10);
  pAVar10 = malloc(0x128);
  AMap::AMap(pAVar10,"/nova/store/bridge-msrp-domains",0x1f,1);
  *(undefined ***)pAVar10 = &PTR_FUN_00056474;
  DAT_0005b654 = pAVar10;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)&DAT_00000011);
  pAVar9 = malloc(0x110);
  string::string((string *)local_6dc);
  nv::ASecMap::ASecMap(pAVar9,(string *)local_6dc,1,0xfffffffd,false);
  *(undefined ***)pAVar9 = &PTR_FUN_000574b8;
  string::freeptr();
  *(undefined ***)pAVar9 = &PTR_FUN_00056bf8;
  *(undefined4 *)(pAVar9 + 0x10c) = 0;
  pAVar14 = pAVar9 + 0x100;
  *(undefined4 *)pAVar14 = 1;
  *(ASecMap **)(pAVar9 + 0x104) = pAVar14;
  *(ASecMap **)(pAVar9 + 0x108) = pAVar14;
  DAT_0005b708 = pAVar9;
  nv::Looper::addHandler((uint)aLStack_5e8,(Handler *)0x12);
  poVar5 = (ostream *)operator<<((ostream *)cout,"about to init");
  endl(poVar5);
  (**(code **)(*(int *)DAT_0005b658 + 0xe4))();
  (**(code **)(*(int *)DAT_0005b660 + 0xd8))();
  (**(code **)(*(int *)DAT_0005b650 + 0xe4))();
  (**(code **)(*(int *)DAT_0005b5c4 + 0xe4))();
  (**(code **)(*(int *)DAT_0005b5f8 + 0xd8))();
  (**(code **)(*(int *)DAT_0005b5fc + 0xd8))();
  (**(code **)(*(int *)DAT_0005b65c + 0xd8))();
  (**(code **)(*(int *)DAT_0005b654 + 0xe4))();
  pHVar8 = DAT_0005b5c8;
  *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + 1;
  nv::hasPackage(&DAT_00053f31,4);
  pHVar8[0xfc] = (Handler)0x31;
  nv::message::message(amStack_750);
  nv::message::insert_vector(amStack_750,0xff0001,0x14,0);
  nv::message::insert<nv::u32_id>(amStack_750,0xff0007,6);
  nv::message::insert<nv::u32_id>(amStack_750,0x10001,0xc);
  local_734 = &DAT_000575d0;
  local_730 = 5;
  nv::message::message(amStack_72c);
  local_728 = 0xffffffff;
  nv::message::message(amStack_724);
  local_734 = nv::FullReget::vtable + 8;
  local_720 = 0;
  nv::message::message(amStack_71c);
  local_718 = 1;
  local_714 = 0;
  local_710 = 0;
  nv::Reget::setBase((message *)&local_734);
  nv::Store::Store((Store *)local_708,"/nova/store/bridge-mlag",0x17);
  while (iVar4 = nv::Reget::isEmpty(), iVar4 == 0) {
    nv::Reget::pop();
    nv::message::get<nv::message_id>(local_6dc,amStack_74c,0x10008);
    nv::message::message(amStack_748,(flat_message *)local_6dc);
    FUN_00019ad8(local_6dc);
    bVar1 = nv::message::has<nv::bool_id>(amStack_748);
    if (!bVar1) {
      nv::message::insert<nv::bool_id>(amStack_748,0x68);
    }
    bVar1 = nv::message::has<nv::bool_id>(amStack_748,0x69);
    if (!bVar1) {
      nv::message::insert<nv::bool_id>(amStack_748,0x69);
    }
    bVar1 = nv::message::has<nv::bool_id>(amStack_748,0x7d);
    if (!bVar1) {
      nv::message::insert<nv::bool_id>(amStack_748,0x7d);
    }
    uVar11 = nv::message::get<nv::u32_id>(amStack_74c,0xfe0001);
    uVar12 = nv::message::get<nv::u32_id>(amStack_748,100);
    local_6dc[0].sa_family = 0x3903;
    local_6dc[0].sa_data[0] = '\x05';
    local_6dc[0].sa_data[1] = '\0';
    local_6dc[0].sa_data[2] = '\0';
    local_6dc[0].sa_data[3] = '\0';
    local_6dc[0].sa_data[4] = '\0';
    local_6dc[0].sa_data[5] = '\0';
    iVar4 = FUN_0003a28c(uVar11,uVar12,&DAT_00053903,0);
    nv::message::extract<nv::string_id>(amStack_74c,0x10006,*(int *)(iVar4 + 4) + 0x38);
    FUN_00034744(local_6dc);
    iVar13 = nv::Allocator::isAllocated((uint)auStack_700);
    if (iVar13 != 0) {
      nv::Store::get((uint)&local_740);
      iVar13 = nv::message::get<nv::u32_id>(&local_740,1);
      if (iVar13 == **(int **)(iVar4 + 4)) {
        bVar1 = nv::message::has<nv::u32_id>(amStack_748,0x84);
        if (!bVar1) {
          uVar11 = nv::message::get<nv::u32_id>(&local_740,2);
          nv::message::insert<nv::u32_id>(uVar11,0x84,uVar11);
        }
        bVar1 = nv::message::has<nv::u32_id>(amStack_748,0x85);
        if (!bVar1) {
          uVar11 = nv::message::get<nv::u32_id>(&local_740,4);
          nv::message::insert<nv::u32_id>(uVar11,0x85,uVar11);
        }
        bVar1 = nv::message::has<nv::u32_id>(amStack_748,0x86);
        if (!bVar1) {
          uVar11 = nv::message::get<nv::u32_id>(&local_740,5);
          nv::message::insert<nv::u32_id>(uVar11,0x86,uVar11);
        }
        nv::Store::removeAll();
      }
      nv::message::~message((message *)&local_740);
    }
    FUN_00034a9c(amStack_744,iVar4,amStack_748,local_6dc);
    iVar13 = nv::isError(amStack_744,(uint *)0x0,(string *)0x0);
    if (iVar13 == 0) {
      local_740 = (undefined4 *)**(undefined4 **)(iVar4 + 4);
      piVar3 = (int *)FUN_0003a5a0(pHVar8 + 0xa8,&local_740);
      *piVar3 = iVar4;
      FUN_000339b8(iVar4,local_6dc,1);
      FUN_00021880(DAT_0005b660,**(undefined4 **)(iVar4 + 4));
    }
    else {
      FUN_0002b2f0(&local_740,iVar4);
      local_73c = local_740 + 1;
      local_738 = *local_740;
      FUN_000395d0(pHVar8,local_73c,local_738);
      string::freeptr();
      FUN_0003448c(iVar4);
    }
    nv::message::~message(amStack_744);
    FUN_00031698(local_6dc);
    nv::message::~message(amStack_748);
    nv::message::~message(amStack_74c);
  }
  *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + -1;
  if (*(int *)(pHVar8 + 0xa8) == 0) {
    uVar2 = nv::getLooper();
    nv::Looper::setupLeave(uVar2);
  }
  else {
    FUN_0003b148(pHVar8);
  }
  nv::Store::~Store((Store *)local_708);
  nv::FullReget::~FullReget((FullReget *)&local_734);
  nv::message::~message(amStack_750);
  pHVar8 = DAT_0005b664;
  local_6dc[0].sa_family = 0xa4a8;
  local_6dc[0].sa_data[0] = '\x04';
  local_6dc[0].sa_data[1] = '\0';
  local_6dc[0].sa_data._2_2_ = SUB42(DAT_0005b664,0);
  local_6dc[0].sa_data._4_2_ = SUB42((uint)DAT_0005b664 >> 0x10,0);
  uVar11 = nv::sendAsyncGetall(DAT_0005b664,local_6dc,0x14,0);
  *(undefined4 *)(pHVar8 + 0xa8) = uVar11;
  FUN_00021a94(local_6dc);
  nv::message::message((message *)local_708);
  nv::message::insert<nv::u32_id>((message *)local_708,0x10001,0x2e);
  FUN_00021d68(local_6dc,0);
  nv::Handler::subscribe((vector *)pHVar8,(uint)local_6dc,(message *)0xfe000b);
  FUN_0001a500(local_6dc);
  nv::message::~message((message *)local_708);
  (**(code **)(*(int *)DAT_0005b734 + 0xc0))();
  poVar5 = (ostream *)operator<<((ostream *)cout,"do run");
  endl(poVar5);
  nv::Looper::run();
  nv::Looper::~Looper(aLStack_5e8);
  return 0;
}

