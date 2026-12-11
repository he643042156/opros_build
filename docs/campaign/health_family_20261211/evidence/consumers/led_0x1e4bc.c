// rea decompile_all
// name: FUN_0001e4bc
// address: 0x1e4bc
// body: available
// range: 0x1e4bc-0x1f4af inclusive
// range: 0x1f58c-0x1f9e7 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x1ea34 to 0x14fb0 <EXTERNAL>::__assert_fail (external=false, thunk=true, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. This records Ghidra's FunctionManager flag, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x1efdc to 0x1495c <EXTERNAL>::abort (external=false, thunk=true, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. This records Ghidra's FunctionManager flag, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x1f2ac to 0x14fb0 <EXTERNAL>::__assert_fail (external=false, thunk=true, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. This records Ghidra's FunctionManager flag, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x1f488 to 0x14fb0 <EXTERNAL>::__assert_fail (external=false, thunk=true, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. This records Ghidra's FunctionManager flag, not an independent verification that the callee cannot return.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined4 FUN_0001e4bc(void)

{
  AMap *pAVar1;
  code *pcVar2;
  __nlink_t *p_Var3;
  byte bVar4;
  AMap AVar5;
  Looper *this;
  AHolder *this_00;
  undefined4 *puVar6;
  AMap *pAVar7;
  int *piVar8;
  int iVar9;
  ostream *poVar10;
  char *pcVar11;
  int iVar12;
  Document *this_01;
  undefined4 uVar13;
  void *pvVar14;
  char *pcVar15;
  undefined4 uVar16;
  size_t sVar17;
  uint uVar18;
  uint uVar19;
  __ino_t _Var20;
  int iVar21;
  int *piVar22;
  __nlink_t *p_Var23;
  __nlink_t *p_Var24;
  __nlink_t *p_Var25;
  AMap *pAVar26;
  AMap *pAVar27;
  __nlink_t *p_Var28;
  Looper *pLVar29;
  __nlink_t *p_Var30;
  undefined4 *puVar31;
  AMap *pAVar32;
  AMap *pAVar33;
  __nlink_t *local_15c;
  int local_158;
  int local_14c;
  int *local_148;
  int local_124;
  undefined1 auStack_120 [4];
  int *local_11c;
  undefined4 *local_118;
  string asStack_114 [4];
  int *local_110;
  undefined4 local_10c;
  char *local_108;
  undefined4 local_104;
  int *local_100;
  undefined1 local_fc;
  undefined4 *local_f8;
  undefined4 local_f4;
  undefined4 *local_f0;
  int *piStack_ec;
  int *local_e8 [3];
  int local_dc;
  int *local_d8;
  int local_d4;
  undefined1 local_d0 [4];
  int *local_cc;
  uint local_c8;
  __ino_t local_c4;
  __mode_t local_c0;
  __nlink_t local_bc;
  __uid_t local_b8;
  
  this = malloc(0x5c8);
  pLVar29 = this + 0x5bc;
  pAVar33 = (AMap *)0x5;
  nv::Looper::Looper(this,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
  *(undefined ***)this = &PTR_FUN_000225f8;
  *(undefined ***)(this + 0xa8) = &PTR_LAB_000226c4;
  getBoardName();
  string::string((string *)&local_dc,"ledgroup.ko");
  local_d0 = (undefined1  [4])0x0;
  local_cc = (int *)0x0;
  FUN_00018024(local_d0,0,(string *)&local_dc,&local_d8);
  nv::mod::loadMany(local_d0,2);
  FUN_0001737c(local_d0);
  string::freeptr();
  nv::Looper::setupLeave((uint)this);
  this_00 = malloc(200);
  string::string((string *)local_d0,"/nova/store/led/settings");
  AHolder::AHolder(this_00,(string *)local_d0);
  *(undefined ***)this_00 = &PTR_FUN_0002210c;
  string::freeptr();
  *(undefined ***)this_00 = &PTR_FUN_00022750;
  local_d0 = (undefined1  [4])0x0;
  puVar6 = malloc(8);
  *(undefined4 **)(this_00 + 0xbc) = puVar6;
  *puVar6 = &PTR_LAB_00022228;
  puVar6[1] = this_00;
  *(undefined4 *)(this_00 + 0xb4) = 0;
  *(undefined4 *)(this_00 + 0xb8) = 0;
  local_cc = (int *)0x0;
  FUN_0001964c(local_d0);
  this_00[0xc0] = (AHolder)0x0;
  *(AHolder **)(this + 0x5c0) = this_00;
  nv::Looper::addHandler((uint)this,(Handler *)0x3);
  pAVar7 = malloc(0x208);
  AMap::AMap(pAVar7,"/nova/store/leds",0x10,0,0x7fff);
  *(undefined ***)pAVar7 = &PTR_FUN_00022824;
  FUN_0001623c(pAVar7 + 0x128);
  FUN_0001623c(pAVar7 + 0x144);
  FUN_0001623c(pAVar7 + 0x160);
  *(undefined4 *)(pAVar7 + 0x17c) = 0;
  *(undefined4 *)(pAVar7 + 0x180) = 0;
  FUN_0001623c(pAVar7 + 0x184);
  string::string((string *)(pAVar7 + 0x1a0));
  string::string((string *)(pAVar7 + 0x1a4));
  tree_base::tree_base
            ((tree_base *)(pAVar7 + 0x1a8),(_func_bool_void_ptr_void_ptr_void_ptr *)&LAB_0001564c,
             0xc,(void *)0x0);
  *(undefined4 *)(pAVar7 + 0x1c4) = 0;
  *(undefined4 *)(pAVar7 + 0x1c8) = 0;
  *(undefined2 *)(pAVar7 + 0x1cc) = 0;
  *(code **)(pAVar7 + 0x1d8) = FUN_0001c130;
  *(undefined4 *)(pAVar7 + 0x1d0) = 0;
  *(undefined4 *)(pAVar7 + 0x1d4) = 0;
  *(AMap **)(pAVar7 + 0x1dc) = pAVar7;
  local_d0 = (undefined1  [4])0x0;
  local_cc = (int *)0x0;
  FUN_0001964c(local_d0);
  *(code **)(pAVar7 + 0x1e4) = FUN_0001d820;
  *(undefined4 *)(pAVar7 + 0x1e0) = 0;
  *(AMap **)(pAVar7 + 0x1e8) = pAVar7;
  local_d0 = (undefined1  [4])0x0;
  local_cc = (int *)0x0;
  FUN_0001964c(local_d0);
  FUN_0001623c(pAVar7 + 0x1ec);
  puVar6 = &DAT_0002546c;
  while (pAVar33 = pAVar33 + -1, pAVar33 != (AMap *)0x0) {
    pvVar14 = malloc(0x1c);
    FUN_0001623c();
    *puVar6 = pvVar14;
    puVar6 = puVar6 + 1;
  }
  local_d0 = (undefined1  [4])pAVar33;
  piVar8 = malloc(8);
  *piVar8 = (int)&PTR_FUN_00022210;
  piVar8[1] = (int)pAVar7;
  local_cc = piVar8;
  FUN_00015f34("/sys/class/leds/",local_d0);
  (**(code **)(*piVar8 + 0xc))(piVar8);
  DAT_00025464 = pAVar7;
  nv::Looper::addHandler((uint)this,(Handler *)0x1);
  pAVar7 = malloc(400);
  pAVar27 = pAVar7 + 0x16c;
  AMap::AMap(pAVar7,"/nova/store/led_triggers",0x18,1,0xfffffffd);
  *(undefined ***)pAVar7 = &PTR_FUN_00022b3c;
  *(undefined4 *)(pAVar7 + 300) = 0;
  *(undefined4 *)(pAVar7 + 0x128) = 0xfffffffe;
  *(undefined4 *)(pAVar7 + 0x130) = 0;
  *(undefined4 *)(pAVar7 + 0x134) = 0;
  pAVar7[0x138] = (AMap)0x0;
  *(undefined4 *)(pAVar7 + 0x13c) = 0;
  *(undefined4 *)(pAVar7 + 0x140) = 0;
  *(undefined4 *)(pAVar7 + 0x144) = 0;
  *(undefined4 *)(pAVar7 + 0x148) = 0;
  *(undefined4 *)(pAVar7 + 0x14c) = 0;
  FUN_0001623c(pAVar7 + 0x150);
  *(undefined4 *)(pAVar7 + 0x16c) = 0xffffffff;
  *(code **)(pAVar7 + 0x178) = FUN_00020358;
  pAVar7[0x170] = (AMap)0x0;
  *(undefined4 *)(pAVar7 + 0x174) = 0;
  *(AMap **)(pAVar7 + 0x17c) = pAVar27;
  local_d0 = (undefined1  [4])pAVar33;
  local_cc = (int *)pAVar33;
  FUN_0001964c(local_d0);
  *(undefined4 *)(pAVar7 + 0x180) = 0;
  *(undefined4 *)(pAVar7 + 0x184) = 0;
  iVar9 = nv::hasPackage(&DAT_00021572,4);
  AVar5 = (AMap)0x0;
  if (iVar9 != 0) {
    bVar4 = nv::hasPackage("wireless",8);
    AVar5 = (AMap)(bVar4 ^ 1);
  }
  pAVar7[0x188] = AVar5;
  pAVar7[0x138] = *(AMap *)(*(int *)(pAVar7 + 0x104) + 4);
  if (*(int *)(pAVar7 + 0x16c) == -1) {
    iVar9 = socket(0x10,3,0);
    *(int *)(pAVar7 + 0x16c) = iVar9;
    if (iVar9 < 0) {
      poVar10 = (ostream *)operator<<((ostream *)cout,"NLINK socket failed: ");
      piVar8 = __errno_location();
      pcVar11 = strerror(*piVar8);
      poVar10 = (ostream *)operator<<(poVar10,pcVar11);
      endl(poVar10);
    }
    else {
      fcntl(iVar9,4,0x800);
      uVar16 = *(undefined4 *)(pAVar7 + 0x16c);
      uVar13 = nv::getRunner();
      local_d0 = (undefined1  [4])FUN_00020538;
      local_cc = (int *)pAVar27;
      nv::ThinRunner::addSocket(uVar13,uVar16,1,local_d0);
      if ((local_d0 == (undefined1  [4])0x0) && ((AMap *)local_cc != (AMap *)0x0)) {
        (**(code **)(*local_cc + 0xc))();
      }
      FUN_00020358(pAVar27);
    }
  }
  DAT_00025454 = pAVar7;
  nv::Looper::addHandler((uint)this,(Handler *)0x2);
  iVar9 = 0;
  puVar6 = (undefined4 *)FUN_00016558();
  do {
    local_dc = (&DAT_00022cbc)[iVar9 * 2];
    piVar8 = (int *)(&DAT_00022cc0)[iVar9 * 2];
    local_d0 = (undefined1  [4])(*(undefined4 **)(this + 0x5bc) + 1);
    local_cc = (int *)**(undefined4 **)(this + 0x5bc);
    local_d8 = piVar8;
    if ((local_cc == piVar8) && (iVar12 = FUN_00015b34(local_d0,local_dc,piVar8), iVar12 == 0)) {
LAB_0001eb3c:
      *(undefined1 *)(*(int *)(this + 0x5c0) + 0xc0) = 1;
      break;
    }
    local_d0 = (undefined1  [4])((undefined4 *)*puVar6 + 1);
    local_cc = *(int **)*puVar6;
    if ((local_cc == piVar8) && (iVar12 = FUN_00015b34(local_d0,local_dc,local_d8), iVar12 == 0))
    goto LAB_0001eb3c;
    iVar9 = iVar9 + 1;
  } while (iVar9 != 0x80);
  string::string((string *)&local_124,"/nova/etc/leds/system.x3","");
  iVar9 = stat((char *)(local_124 + 4),(stat *)local_d0);
  if (iVar9 == 0) {
    this_01 = malloc(0x10);
    xml::Document::Document(this_01,(string *)&local_124);
    pAVar7 = DAT_00025454;
    if (**(int **)(this + 0x5bc) != 0) {
      getMarketName();
      pcVar11 = getenv("board");
      FUN_00015e40(cout,pLVar29);
      iVar9 = FUN_00015de8(pLVar29,auStack_120);
      if (iVar9 == 0) {
        uVar13 = operator<<((ostream *)cout,", ");
        FUN_00015e40(uVar13,auStack_120);
      }
      if (pcVar11 != (char *)0x0) {
        poVar10 = (ostream *)operator<<((ostream *)cout,", ");
        operator<<(poVar10,pcVar11);
      }
      iVar9 = 0;
      endl((ostream *)cout);
      FUN_000184a8(local_d0,this_01 + 0xc,0x121);
      while (local_d0 !=
             (undefined1  [4])((int)*(int **)(this_01 + 0xc) + **(int **)(this_01 + 0xc) + 4)) {
        iVar9 = iVar9 + 1;
        xml::NodeIterator::operator++((NodeIterator *)local_d0);
      }
      if (iVar9 != 0x8b) {
                    /* WARNING: Subroutine does not return */
        __assert_fail("bnum == 139","trigger.cpp",0x344,"loadXmlConfig");
      }
      FUN_000184a8(local_e8,this_01 + 0xc,0x121);
LAB_0001ea48:
      piVar8 = local_e8[0];
      if (local_e8[0] != (int *)((int)*(int **)(this_01 + 0xc) + **(int **)(this_01 + 0xc) + 4)) {
        local_108 = "config";
        local_104 = 6;
        uVar13 = FUN_00016558();
        local_110 = piVar8 + 2;
        local_fc = piVar8[2] != 0;
        piVar22 = (int *)((int)local_110 + piVar8[2] + 4);
        for (local_100 = piVar8 + 3; local_100 != piVar22;
            local_100 = (int *)((int)local_100 + *local_100 + 4)) {
          if (local_100[1] == 2) {
            xml::Attribute::text();
            FUN_000169e8(local_d0,&local_110,0x27);
            iVar9 = 0;
            if (((uint)local_cc & 0xff) != 0) {
              iVar9 = xml::Attribute::get<int>();
            }
            if (iVar9 == 4 || iVar9 == 1) {
              if (pcVar11 != (char *)0x0) {
                if (iVar9 == 1) {
                  pcVar15 = strstr(pcVar11,(char *)(local_11c + 1));
                  if (pcVar11 == pcVar15) goto LAB_0001eca8;
                }
                else {
                  DataMemoryBarrier(0xb);
                  if (((DAT_0002548c & 1) == 0) &&
                     (iVar9 = __cxa_guard_acquire(&DAT_0002548c), iVar9 != 0)) {
                    local_d0 = (undefined1  [4])(SHA1::vtable + 8);
                    local_c8 = 0;
                    local_c4 = 0;
                    sVar17 = strlen(pcVar11);
                    pcVar2 = (code *)SHA1::vtable._20_4_;
                    (*pcVar2)(local_d0,pcVar11,sVar17);
                    Hash::digest();
                    __aeabi_atexit(&DAT_00025490,&LAB_00015ce8,&DAT_000253d8);
                    __cxa_guard_release(&DAT_0002548c);
                  }
                  iVar9 = FUN_00015de8(&DAT_00025490,&local_11c);
                  if (iVar9 != 0) goto LAB_0001eca8;
                }
              }
            }
            else {
              xml::AttributeList::find((uint)local_d0);
              if (local_d0 == (undefined1  [4])((int)local_110 + *local_110 + 4)) {
                iVar12 = FUN_00015de8(&local_11c,pLVar29);
                if ((iVar12 != 0) || (iVar12 = FUN_00015de8(&local_11c,uVar13), iVar12 != 0))
                goto LAB_0001eea8;
              }
              else {
                local_d0 = (undefined1  [4])(local_11c + 1);
                local_f0 = *(undefined4 **)(this + 0x5bc) + 1;
                piVar8 = (int *)**(undefined4 **)(this + 0x5bc);
                piStack_ec = (int *)*local_11c;
                if (piVar8 <= (int *)*local_11c) {
                  piStack_ec = piVar8;
                }
                local_cc = piStack_ec;
                iVar12 = FUN_00015b34(local_d0,local_f0,piStack_ec);
                if (iVar12 == 0) {
LAB_0001eea8:
                  xml::AttributeList::find((uint)&local_f8);
                  if (local_f8 == (undefined4 *)((int)local_110 + *local_110 + 4)) {
LAB_0001ef48:
                    xml::AttributeList::find((uint)&local_dc);
                    if (local_dc != (int)local_110 + *local_110 + 4) {
                      xml::Attribute::text();
                      if (iVar9 == 2) {
                        iVar9 = FUN_00015de8(local_d0,auStack_120);
                      }
                      else {
                        if (iVar9 != 3) {
                          uVar13 = operator<<((ostream *)cout,"bad config flags for board: ");
                          poVar10 = (ostream *)FUN_00015e40(uVar13,&local_11c);
                          endl(poVar10);
                    /* WARNING: Subroutine does not return */
                          abort();
                        }
                        if (pcVar11 == (char *)0x0) goto LAB_0001ef08;
                        iVar9 = FUN_00015e2c(local_d0,pcVar11);
                      }
                      if (iVar9 == 0) goto LAB_0001ef08;
                      string::freeptr();
                    }
                    xml::AttributeList::find((uint)local_d0);
                    if (local_d0 != (undefined1  [4])((int)local_110 + *local_110 + 4)) {
                      uVar18 = 0;
                      if (((uint)local_cc & 0xff) != 0) {
                        uVar18 = xml::Attribute::get<int>();
                      }
                      uVar19 = getHwOptions();
                      if ((uVar18 & ~uVar19) != 0) goto LAB_0001ee20;
                    }
LAB_0001eca8:
                    uVar16 = operator<<((ostream *)cout,"xml ");
                    poVar10 = (ostream *)operator<<(uVar16,local_108,local_104);
                    uVar16 = operator<<(poVar10," found: ");
                    iVar9 = FUN_00015de8(&local_11c,uVar13);
                    if (iVar9 == 0) {
                      string::string((string *)&local_f8,(string *)&local_11c);
                    }
                    else {
                      local_d8 = local_11c + 1;
                      local_d4 = (int)local_d8 + *local_11c;
                      local_dc = CONCAT13(local_dc._3_1_,0x20);
                      string::string((string *)&local_f8);
                      ostringstream::ostringstream
                                ((ostringstream *)local_d0,(string *)&local_f8,0x10);
                      string::freeptr();
                      nv::hexdump::output((ostream *)&local_dc,SUB41(local_d0,0),false);
                      stringbuf::str();
                      ostringstream::~ostringstream((ostringstream *)local_d0);
                    }
                    poVar10 = (ostream *)FUN_00015e40(uVar16,&local_f8);
                    endl(poVar10);
                    string::freeptr();
                    goto LAB_0001ed74;
                  }
                  xml::Attribute::text();
                  getDefconfParam((string *)local_d0);
                  if (*(int *)local_d0 != 0) {
                    string::freeptr();
                    string::freeptr();
                    goto LAB_0001ef48;
                  }
                  string::freeptr();
LAB_0001ef08:
                  string::freeptr();
                }
              }
            }
LAB_0001ee20:
            string::freeptr();
          }
        }
        string::string((string *)&local_11c);
LAB_0001ed74:
        if (*local_11c == 0) goto code_r0x0001ed84;
        FUN_000184a8(&local_dc,local_e8,0x120);
        while (local_dc != (int)local_e8[0] + *local_e8[0] + 4) {
          memset(local_d0,0,0x1c);
          FUN_000181f8(pAVar7 + 0x148,local_d0);
          FUN_0001740c(local_d0);
          local_f8 = (undefined4 *)(local_dc + 8);
          FUN_000169e8(local_d0,&local_f8,0x26);
          if (((char)local_cc == '\0') || (_Var20 = xml::Attribute::get<int>(), _Var20 == 0)) {
            local_f8 = (undefined4 *)(local_dc + 8);
            xml::AttributeList::find((uint)local_d0);
            if (local_d0 == (undefined1  [4])(local_dc + *(int *)(local_dc + 8) + 0xc)) {
                    /* WARNING: Subroutine does not return */
              __assert_fail("wi->attributes().find(xml::EMPTY) != wi->attributes().end()",
                            "trigger.cpp",0x350,"loadXmlConfig");
            }
            poVar10 = (ostream *)operator<<((ostream *)cout,"trigger: empty");
            endl(poVar10);
          }
          else {
            iVar9 = *(int *)(pAVar7 + 0x14c);
            *(__ino_t *)(iVar9 + -0x1c) = _Var20;
            local_118 = (undefined4 *)(local_dc + 8);
            FUN_000169e8(&local_100,&local_118,0x11f);
            xml::Attribute::text();
            string::string((string *)&local_f8,asStack_114);
            local_f4 = 0xffffffff;
            local_d0 = (undefined1  [4])0x0;
            local_cc = (int *)0x0;
            FUN_0001818c(local_d0,0,&local_f8,&local_f0);
            FUN_00017534(iVar9 + -8,local_d0);
            FUN_000173f0(local_d0);
            string::freeptr();
            string::freeptr();
            local_f8 = (undefined4 *)(local_dc + 8);
            FUN_000169e8(local_d0,&local_f8,0x11c);
            xml::Attribute::text();
            pAVar33 = DAT_00025464;
            if (*local_100 == 0) {
              if (_Var20 == 6) {
                string::string((string *)&local_f8,"led1");
                FUN_00016c60(local_d0,pAVar33 + 0x160,&local_f8);
                string::freeptr();
              }
            }
            else {
              FUN_0001781c(iVar9 + -0x10,&local_100);
              FUN_00016c60(local_d0,DAT_00025464 + 0x160,&local_100);
            }
            puVar31 = *(undefined4 **)(iVar9 + -8);
            iVar12 = FUN_00015e2c(pLVar29,"CCR1009-7G-1C-1S+");
            if (iVar12 != 0) {
              local_110 = (undefined4 *)*puVar31 + 1;
              local_10c = *(undefined4 *)*puVar31;
              iVar12 = FUN_00015c4c(local_110,local_10c,&DAT_0002156d,4);
              if ((iVar12 != 0) && (iVar12 = nv::getCpuCount(), iVar12 == 0x10)) {
                string::erase((uint)puVar31,0);
              }
            }
            uVar13 = operator<<((ostream *)cout,"trigger: ");
            poVar10 = (ostream *)FUN_00015e40(uVar13,puVar31);
            poVar10 = (ostream *)operator<<(poVar10,' ');
            poVar10 = (ostream *)operator<<(poVar10,*(uint *)(iVar9 + -0x1c));
            poVar10 = (ostream *)operator<<(poVar10,' ');
            poVar10 = (ostream *)
                      operator<<(poVar10,*(int *)(iVar9 + -0xc) - *(int *)(iVar9 + -0x10) >> 2);
            endl(poVar10);
            FUN_0001b1d0(local_d0);
            local_c4 = _Var20;
            iVar9 = FUN_00015874(&local_c8);
            if (iVar9 != 0) {
              if (*(int *)*puVar31 == 0) {
                    /* WARNING: Subroutine does not return */
                __assert_fail("ifname.size()","trigger.cpp",0x36a,"loadXmlConfig");
              }
              FUN_00016c60(&local_f8,pAVar7 + 0x150,puVar31);
            }
            FUN_00017204(local_d0);
            string::freeptr();
          }
          xml::NodeIterator::operator++((NodeIterator *)&local_dc);
        }
        FUN_000184a8(local_d0,local_e8,0x39);
        while (local_d0 != (undefined1  [4])((int)local_e8[0] + *local_e8[0] + 4)) {
          local_100 = (int *)((int)local_d0 + 8);
          FUN_000169e8(&local_dc,&local_100,0x11c);
          xml::Attribute::text();
          local_100 = (int *)((int)local_d0 + 8);
          FUN_000169e8(&local_dc,&local_100,2);
          xml::Attribute::text();
          iVar9 = FUN_00015e2c(pLVar29,"CCR1009-7G-1C-1S+");
          if (iVar9 != 0) {
            local_f8 = local_118 + 1;
            local_f4 = *local_118;
            iVar9 = FUN_00015c4c(local_f8,local_f4,&DAT_0002156d,4);
            if ((iVar9 != 0) && (iVar9 = nv::getCpuCount(), iVar9 == 0x10)) {
              string::erase((uint)&local_118,0);
            }
          }
          uVar13 = FUN_00016f6c(DAT_00025464 + 0x1ec,asStack_114);
          FUN_00015d2c(uVar13,&local_118);
          uVar13 = operator<<((ostream *)cout,"mapping: ");
          poVar10 = (ostream *)FUN_00015e40(uVar13,asStack_114);
          uVar13 = operator<<(poVar10,"->");
          poVar10 = (ostream *)FUN_00015e40(uVar13,&local_118);
          endl(poVar10);
          string::freeptr();
          string::freeptr();
          xml::NodeIterator::operator++((NodeIterator *)local_d0);
        }
        string::freeptr();
      }
      iVar12 = *(int *)(pAVar7 + 0x14c);
      iVar9 = *(int *)(pAVar7 + 0x148);
      string::freeptr();
      if (iVar12 != iVar9) goto LAB_0001f0cc;
    }
  }
  else {
    this_01 = (Document *)0x0;
  }
  pAVar7 = DAT_00025454;
  local_d0 = (undefined1  [4])0x0;
  piVar8 = malloc(8);
  *piVar8 = (int)&PTR_LAB_000230cc;
  piVar8[1] = (int)pAVar7;
  local_cc = piVar8;
  FUN_00015f34("/sys/firmware/devicetree/base/leds/",local_d0);
  (**(code **)(*piVar8 + 0xc))(piVar8);
  p_Var23 = *(__nlink_t **)(pAVar7 + 0x148);
  iVar9 = *(int *)(pAVar7 + 0x14c);
  local_148 = &DAT_000230dc;
  while (iVar12 = *local_148, iVar12 != 0) {
    local_148 = local_148 + 1;
    p_Var25 = p_Var23 + iVar12 * 7 + 5;
    local_15c = p_Var23;
    for (local_158 = 0; iVar12 + local_158 < (iVar9 - (int)p_Var23 >> 2) * -0x49249249;
        local_158 = local_158 + 1) {
      if (p_Var25[-3] < local_15c[2]) {
        local_d0 = (undefined1  [4])p_Var25[-5];
        local_cc = (int *)p_Var25[-4];
        local_c4 = 0;
        local_c0 = 0;
        local_14c = local_158;
        local_c8 = p_Var25[-3];
        (*assertRelated)(&local_c4,p_Var25 + -2);
        local_c4 = p_Var25[-2];
        p_Var25[-2] = 0;
        local_c0 = p_Var25[-1];
        p_Var25[-1] = 0;
        local_bc = 0;
        local_b8 = 0;
        (*assertRelated)(&local_bc,p_Var25);
        local_bc = *p_Var25;
        local_b8 = p_Var25[1];
        p_Var25[1] = 0;
        *p_Var25 = 0;
        p_Var3 = local_15c;
        p_Var30 = p_Var25;
        do {
          p_Var28 = p_Var3;
          p_Var24 = p_Var28 + 3;
          p_Var30[-5] = *p_Var28;
          pcVar2 = assertRelated;
          p_Var30[-4] = p_Var28[1];
          p_Var30[-3] = p_Var28[2];
          (*pcVar2)(p_Var30 + -2,p_Var24);
          FUN_0001737c(p_Var30 + -2);
          p_Var30[-2] = p_Var28[3];
          p_Var30[-1] = p_Var28[4];
          p_Var28[4] = 0;
          p_Var28[3] = 0;
          FUN_00017534(p_Var30,p_Var28 + 5);
          local_14c = local_14c - iVar12;
          if (local_14c < 0) break;
          p_Var30 = p_Var30 + iVar12 * -7;
          p_Var3 = p_Var28 + iVar12 * -7;
        } while (local_c8 < p_Var23[local_14c * 7 + 2]);
        *p_Var28 = (__nlink_t)local_d0;
        p_Var28[1] = (__nlink_t)local_cc;
        p_Var28[2] = local_c8;
        (*assertRelated)(p_Var24,&local_c4);
        FUN_0001737c(p_Var24);
        p_Var28[3] = local_c4;
        p_Var28[4] = local_c0;
        local_c0 = 0;
        local_c4 = 0;
        FUN_00017534(p_Var28 + 5,&local_bc);
        FUN_0001740c(local_d0);
      }
      p_Var25 = p_Var25 + 7;
      local_15c = local_15c + 7;
    }
  }
  if (*(int *)(pAVar7 + 0x14c) == *(int *)(pAVar7 + 0x148)) {
    poVar10 = (ostream *)operator<<((ostream *)cout,"no led config found");
    endl(poVar10);
  }
  else {
    iVar9 = FUN_00015e2c(puVar6,&DAT_00021122);
    if (iVar9 != 0) {
      string::string((string *)local_d0,"poe-led","");
      pAVar7 = DAT_00025464;
      pAVar32 = DAT_00025464 + 0x1f0;
      pAVar33 = pAVar32;
      pAVar27 = (AMap *)(*(uint *)(DAT_00025464 + 0x1f0) & 0xfffffffc);
      while (pAVar26 = pAVar33, pAVar27 != (AMap *)0x0) {
        iVar9 = FUN_00015da8(pAVar27 + *(int *)(pAVar7 + 0x200),local_d0);
        pAVar1 = pAVar27 + 8;
        pAVar33 = pAVar27;
        pAVar27 = *(AMap **)(pAVar27 + 4);
        if (iVar9 != 0) {
          pAVar33 = pAVar26;
          pAVar27 = *(AMap **)pAVar1;
        }
      }
      if ((pAVar32 != pAVar26) &&
         (iVar9 = FUN_00015da8(local_d0,pAVar26 + *(int *)(pAVar7 + 0x200)), iVar9 != 0)) {
        pAVar26 = pAVar32;
      }
      if (pAVar26 != DAT_00025464 + 0x1f0) {
        string::assign((char *)(pAVar26 + 0x10));
      }
      FUN_00017b60(DAT_00025464 + 0x160,local_d0);
      iVar12 = *(int *)(DAT_00025454 + 0x14c);
      iVar9 = *(int *)(DAT_00025454 + 0x148);
      while (iVar12 != iVar9) {
        if ((*(int *)(iVar9 + 0x10) != *(int *)(iVar9 + 0xc)) &&
           (iVar21 = FUN_00015de8(*(int *)(iVar9 + 0xc),local_d0), iVar21 != 0)) {
          FUN_00017428(DAT_00025454 + 0x148,iVar9,iVar9 + 0x1c);
          break;
        }
        iVar9 = iVar9 + 0x1c;
      }
      string::freeptr();
    }
  }
LAB_0001f0cc:
  string::string((string *)&local_dc,"/sys/firmware/devicetree/base/leds/","");
  FUN_00015d84(local_e8,&local_dc,"allow-dark-mode");
  iVar9 = stat((char *)(local_e8[0] + 1),(stat *)local_d0);
  string::freeptr();
  string::freeptr();
  piVar8 = *(int **)(this + 0x5c0);
  if (iVar9 == 0) {
    *(undefined1 *)(piVar8 + 0x30) = 1;
  }
  (**(code **)(*piVar8 + 0xc0))();
  (**(code **)(*(int *)DAT_00025464 + 0xe4))();
  FUN_00017e30(local_d0);
  nv::message::message((message *)&local_dc);
  nv::Handler::subscribe((vector *)this,(uint)local_d0,(message *)0xfe000b);
  nv::message::~message((message *)&local_dc);
  FUN_000171e4(local_d0);
  FUN_00017fe4(local_d0,0x3a,1);
  nv::message::message((message *)&local_dc);
  nv::Handler::subscribe((vector *)this,(uint)local_d0,(message *)0xfe000b);
  nv::message::~message((message *)&local_dc);
  FUN_000171e4(local_d0);
  (**(code **)(*(int *)DAT_00025454 + 0xe4))();
  FUN_00016c94(DAT_00025464);
  FUN_0001d820(DAT_00025464);
  string::freeptr();
  if (this_01 != (Document *)0x0) {
    xml::Document::~Document(this_01);
    free(this_01);
  }
  DAT_00025488 = this;
  nv::Looper::run();
  return 0;
code_r0x0001ed84:
  string::freeptr();
  xml::NodeIterator::operator++((NodeIterator *)local_e8);
  goto LAB_0001ea48;
}

