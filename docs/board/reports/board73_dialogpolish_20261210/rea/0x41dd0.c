// rea decompile_all
// name: FUN_00041dd0
// address: 0x41dd0
// body: available
// range: 0x41dd0-0x42d8b inclusive
// range: 0x42f04-0x43a27 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int FUN_00041dd0(code *param_1)

{
  byte *pbVar1;
  int iVar2;
  undefined4 uVar3;
  ostream *poVar4;
  int iVar5;
  code *pcVar6;
  ssize_t sVar7;
  char *pcVar8;
  code *pcVar9;
  code cVar10;
  undefined4 *puVar11;
  undefined4 *puVar12;
  uint uVar13;
  uint uVar14;
  undefined4 *puVar15;
  int iVar16;
  uint *puVar17;
  string *psVar18;
  string *this;
  uint uVar19;
  string *this_00;
  int *piVar20;
  string asStack_1ec [4];
  int local_1e8;
  uint local_1e4;
  uint local_1e0;
  undefined4 local_1dc;
  uint local_1d8;
  uint local_1d4;
  undefined4 *local_1d0;
  undefined4 local_1cc;
  undefined4 local_1c8;
  undefined4 local_1c4;
  undefined4 local_1c0;
  undefined4 local_1bc;
  int local_1b8;
  undefined4 local_1b4;
  undefined4 local_1b0;
  undefined4 local_1ac;
  undefined4 local_1a8;
  undefined4 local_1a4;
  undefined4 local_1a0 [4];
  uint local_190;
  code *local_180;
  code *local_17c;
  string asStack_178 [4];
  string asStack_174 [4];
  string asStack_170 [4];
  string asStack_16c [4];
  string asStack_168 [4];
  string asStack_164 [4];
  string asStack_160 [4];
  string asStack_15c [4];
  string asStack_158 [4];
  undefined1 local_154;
  string asStack_150 [4];
  string asStack_14c [4];
  string asStack_148 [4];
  undefined1 local_144;
  undefined4 local_140;
  undefined4 *local_13c [2];
  byte local_134;
  undefined1 local_131;
  undefined1 auStack_110 [36];
  undefined4 local_ec;
  undefined1 auStack_e8 [160];
  int local_48;
  int local_44;
  int local_40;
  
  pbVar1 = (byte *)FUN_00021698();
  if ((uint)*pbVar1 * -0xfc != -0xf810) {
    do {
      close(0);
    } while( true );
  }
  FUN_00036674(*(int *)(DAT_001d369c + 0x6ec) + 0x1c,param_1 + 0x70);
  if (*(int *)(param_1 + 0x16c) == *(int *)(param_1 + 0x170)) {
    FUN_00049804(param_1 + 0x16c,1);
  }
  FUN_00036740(&local_ec,*(int *)(param_1 + 0x10));
  FUN_000202d4(param_1 + 0x28,&local_ec);
  FUN_000202d4(param_1 + 0x2e,param_1 + 0x28);
  MacAddr::str();
  string::operator=((string *)(param_1 + 0xbc),(string *)&local_ec);
  string::freeptr();
  for (uVar13 = 0; puVar17 = *(uint **)(param_1 + 0xbc), uVar13 < *puVar17; uVar13 = uVar13 + 1) {
    iVar2 = tolower((uint)*(byte *)((int)puVar17 + uVar13 + 4));
    *(char *)((int)puVar17 + uVar13 + 4) = (char)iVar2;
  }
  memset(auStack_e8,0,0xc0);
  local_ec = 3;
  uVar13 = FUN_0002b154(*(int *)(param_1 + 0x10),&local_ec);
  if (uVar13 != 0) {
    pcVar6 = param_1 + 0xb8;
    string::assign((char *)pcVar6);
    string::assign((char *)(param_1 + 0xc0));
    iVar2 = FUN_0002a1fc(param_1 + 0xc0,&DAT_00189058);
    if (iVar2 != 0) {
      string::assign((char *)(param_1 + 0xc0));
    }
    if (param_1[0x2e] == (code)0x2) {
      string::assign((char *)(param_1 + 0xc0));
    }
    if (local_48 == -0x5050baac) {
      *(int *)(param_1 + 0xc4) = local_44;
      *(int *)(param_1 + 0xf8) = local_40;
    }
    iVar2 = FUN_0002a1fc(pcVar6,"admtek");
    if (((iVar2 != 0) || (iVar2 = FUN_0002a1fc(pcVar6,"rb616"), iVar2 != 0)) ||
       (iVar2 = FUN_0002a1fc(pcVar6,"switch"), iVar2 != 0)) {
      param_1[0xd4] = (code)0x1;
      param_1[0x17] = (code)0x1;
      param_1[0x15] = (code)0x0;
    }
    iVar2 = FUN_0002a1fc(pcVar6,"atl1c");
    if (iVar2 != 0) {
      param_1[0x15] = (code)0x1;
    }
    iVar2 = nv::getLooper();
    if ((*(uint *)(iVar2 + 0x108) & 0x20) != 0) {
      iVar2 = string::compare((char *)pcVar6);
      if (((iVar2 != 0) && (iVar2 = string::compare((char *)pcVar6), iVar2 != 0)) &&
         (iVar2 = string::compare((char *)pcVar6), iVar2 != 0)) {
        iVar2 = string::compare((char *)pcVar6);
        uVar13 = (uint)(iVar2 == 0);
      }
      param_1[0x15] = SUB41(uVar13,0);
    }
  }
  psVar18 = (string *)(param_1 + 0xc);
  this = (string *)(param_1 + 0x78);
  (**(code **)(**(int **)(param_1 + 8) + 8))((string *)&local_140,*(int **)(param_1 + 8),psVar18);
  string::operator=(this,(string *)&local_140);
  string::freeptr();
  if ((*(uint *)(param_1 + 0xc4) & 1) != 0) {
    local_1a0[0] = 0;
    local_180 = param_1;
    FUN_00047c44((string *)&local_140,local_1a0,&local_180);
    FUN_00047fbc(param_1 + 0x154);
    *(code **)(param_1 + 0x154) = local_140;
    *(undefined4 **)(param_1 + 0x158) = local_13c[0];
    local_140 = (code *)0x0;
    local_13c[0] = (undefined4 *)0x0;
    FUN_00047fbc((string *)&local_140);
  }
  if ((*(uint *)(param_1 + 0xc4) & 0x40) != 0) {
    local_1a0[0] = 0;
    local_180 = param_1;
    FUN_00047c44((string *)&local_140,local_1a0,&local_180);
    FUN_00047fbc(param_1 + 0x154);
    *(code **)(param_1 + 0x154) = local_140;
    *(undefined4 **)(param_1 + 0x158) = local_13c[0];
    local_140 = (code *)0x0;
    local_13c[0] = (undefined4 *)0x0;
    FUN_00047fbc((string *)&local_140);
  }
  if ((*(uint *)(param_1 + 0xc4) & 0x800) != 0) {
    local_1a0[0] = 0;
    local_180 = param_1;
    FUN_00047c44((string *)&local_140,local_1a0,&local_180);
    FUN_00047fbc(param_1 + 0x154);
    *(code **)(param_1 + 0x154) = local_140;
    *(undefined4 **)(param_1 + 0x158) = local_13c[0];
    local_140 = (code *)0x0;
    local_13c[0] = (undefined4 *)0x0;
    FUN_00047fbc((string *)&local_140);
  }
  uVar13 = *(uint *)(param_1 + 0xc4);
  if ((uVar13 & 0x21400) != 0) {
    tokenize((string *)&local_180,(char)param_1 + -0x40);
    if ((int)local_17c - (int)local_180 == 8) {
      uVar14 = (uVar13 & 0x3fffff) >> 0x12;
      local_1d0 = *(undefined4 **)(local_180 + 4) + 1;
      local_1cc = **(undefined4 **)(local_180 + 4);
      uVar13 = FUN_000201c4(local_1d0,local_1cc);
      uVar19 = -uVar14 & uVar13;
      uVar13 = uVar14 - 1 & uVar13;
      *(uint *)(param_1 + 0x14c) = uVar19;
      *(uint *)(param_1 + 0x148) = uVar13;
      if (uVar13 != 0) {
        puVar11 = (undefined4 *)(*(int *)(DAT_001d369c + 0x6ec) + 0x1c);
        for (puVar15 = (undefined4 *)*puVar11; puVar11 != puVar15; puVar15 = (undefined4 *)*puVar15)
        {
          iVar2 = FUN_00047bbc(puVar15 + 0x39);
          if (((iVar2 != 0) && (piVar20 = (int *)puVar15[0x39], *piVar20 - 1U < 2)) &&
             ((uVar19 == puVar15[0x37] && (puVar15[0x36] == 0)))) {
            if (puVar15 != (undefined4 *)0x70) {
              iVar2 = puVar15[0x3a];
              if (iVar2 != 0) {
                *(int *)(iVar2 + 4) = *(int *)(iVar2 + 4) + 1;
              }
              FUN_00047fbc(param_1 + 0x154);
              *(int **)(param_1 + 0x154) = piVar20;
              *(int *)(param_1 + 0x158) = iVar2;
              local_140 = (code *)0x0;
              local_13c[0] = (undefined4 *)0x0;
              FUN_00047fbc((string *)&local_140);
              local_140 = param_1;
              FUN_000477d8(*(int *)(param_1 + 0x154) + 4,(string *)&local_140);
              goto LAB_00042290;
            }
            break;
          }
        }
        uVar3 = operator<<((ostream *)cout,"initQsfp: ");
        FUN_0002b198((string *)&local_140,*(int *)(param_1 + 0x10));
        poVar4 = (ostream *)FUN_000200ac(uVar3,(string *)&local_140);
        poVar4 = (ostream *)operator<<(poVar4," base ");
        poVar4 = (ostream *)operator<<(poVar4,*(uint *)(param_1 + 0x14c));
        poVar4 = (ostream *)operator<<(poVar4," chan ");
        poVar4 = (ostream *)operator<<(poVar4,*(uint *)(param_1 + 0x148));
        pcVar8 = " cannot find base port!!!!";
        goto LAB_0004222c;
      }
      if ((*(uint *)(param_1 + 0xc4) & 0x8000) == 0) {
        local_1a0[0] = 1;
      }
      else {
        local_1a0[0] = 2;
      }
      local_140 = param_1;
      FUN_00047c44(&local_1d8,local_1a0,(string *)&local_140);
      FUN_00047fbc(param_1 + 0x154);
      *(uint *)(param_1 + 0x154) = local_1d8;
      *(uint *)(param_1 + 0x158) = local_1d4;
      local_1d8 = uVar13;
      local_1d4 = uVar13;
      FUN_00047fbc(&local_1d8);
    }
    else {
      FUN_0002b198((string *)&local_140,*(int *)(param_1 + 0x10));
      poVar4 = (ostream *)FUN_000200ac(cout,(string *)&local_140);
      uVar3 = operator<<(poVar4," unknown qsfp channel: \"");
      poVar4 = (ostream *)FUN_000200ac(uVar3,param_1 + 0xc0);
      pcVar8 = "\"";
LAB_0004222c:
      poVar4 = (ostream *)operator<<(poVar4,pcVar8);
      endl(poVar4);
      string::freeptr();
    }
LAB_00042290:
    FUN_000233c0(&local_180);
  }
  if ((*(uint *)(param_1 + 0xc4) & 0x100) != 0) {
    param_1[0x142] = (code)0x1;
  }
  iVar2 = DAT_001d369c;
  if ((*(uint *)(param_1 + 0xc4) & 0x4000) != 0) {
    param_1[0x143] = (code)0x1;
    uVar3 = *(undefined4 *)(iVar2 + 0x5dc);
    local_140 = (code *)0x0;
    local_13c[0] = malloc(8);
    *local_13c[0] = &PTR_FUN_001a712c;
    local_13c[0][1] = param_1;
    FUN_00035108(uVar3,10000,1,(string *)&local_140);
    FUN_00035064((string *)&local_140);
    string::string((string *)&local_140);
    iVar2 = FUN_0002a1fc(this,"ether-pcie1");
    if ((iVar2 != 0) || (iVar2 = FUN_0002a1fc(this,"ether-pcie2"), iVar2 != 0)) {
      string::assign((char *)&local_140);
    }
    if (*(int *)local_140 != 0) {
      puVar15 = (undefined4 *)(*(int *)(DAT_001d369c + 0x6ec) + 0x1c);
      for (puVar11 = (undefined4 *)*puVar15; puVar11 != puVar15; puVar11 = (undefined4 *)*puVar11) {
        if ((puVar11[-0x1b] != 0) &&
           (iVar2 = FUN_00020020(puVar11[-0x1b] + 0x24,(string *)&local_140), iVar2 != 0)) {
          *(int *)(param_1 + 0x15c) = *(int *)puVar11[-0x1b];
          break;
        }
      }
    }
    string::freeptr();
  }
  if ((*(uint *)(param_1 + 0xc4) & 0x200) != 0) {
    iVar2 = FUN_0002c260();
    if (((iVar2 == 0) && (pcVar8 = getenv("board"), pcVar8 != (char *)0x0)) &&
       (iVar2 = strcmp(pcVar8,"ltap-hb"), iVar2 == 0)) {
      return 0;
    }
    param_1[0x17] = (code)0x0;
    param_1[0x15] = (code)0x1;
    puVar11 = malloc(0xac);
    *puVar11 = &DAT_001a6fac;
    puVar11[1] = 0;
    puVar11[2] = param_1;
    puVar11[3] = 0xffffffff;
    puVar11[4] = 0;
    puVar15 = puVar11 + 5;
    *puVar15 = 1;
    puVar11[8] = 0;
    puVar11[6] = puVar15;
    puVar11[7] = puVar15;
    puVar11[9] = 0;
    puVar11[10] = 0;
    puVar11[0xb] = 0;
    puVar11[0xc] = 0;
    puVar11[0xd] = 0;
    puVar11[0xe] = 0;
    puVar11[0xf] = 0;
    puVar11[0x10] = 0;
    puVar11[0x11] = 0;
    puVar11[0x12] = 0;
    puVar11[0x13] = 0;
    puVar11[0x14] = 0;
    puVar11[0x15] = 0;
    *(undefined2 *)(puVar11 + 0x16) = 0;
    string::string((string *)(puVar11 + 0x17));
    *(undefined1 *)(puVar11 + 0x18) = 0;
    string::string((string *)(puVar11 + 0x19));
    puVar11[0x1a] = 0xffffffff;
    puVar11[0x1b] = 0;
    string::string((string *)(puVar11 + 0x1c));
    string::string((string *)(puVar11 + 0x1d));
    string::string((string *)(puVar11 + 0x1e));
    string::string((string *)(puVar11 + 0x1f));
    string::string((string *)(puVar11 + 0x20));
    puVar11[0x21] = 0;
    puVar11[0x22] = 0;
    puVar11[0x23] = 0;
    *(undefined2 *)(puVar11 + 0x24) = 0;
    puVar11[0x25] = 0xffffffff;
    puVar11[0x26] = 0;
    *(undefined2 *)(puVar11 + 0x27) = 0;
    puVar11[0x28] = 0;
    string::string((string *)(puVar11 + 0x29));
    *(undefined1 *)(puVar11 + 0x2a) = 0;
    local_140 = FUN_000373a4;
    local_13c[0] = puVar11;
    uVar3 = nv::createPacketReceiver((string *)&local_140,0xffffffff,1,0x88e1,0x800,1,1000,0);
    FUN_00021b60(puVar11 + 4,uVar3);
    FUN_00047e44((string *)&local_140);
    iVar2 = socket(0x10,3,0x1b);
    puVar11[3] = iVar2;
    if (iVar2 < 0) {
      FUN_00036c58((string *)&local_140,puVar11);
      poVar4 = (ostream *)FUN_000200ac(cout,(string *)&local_140);
      uVar3 = operator<<(poVar4,"socket: ");
      __errno_location();
      nv::sysctlErrorStr((char *)&local_180,0x188bd9);
      poVar4 = (ostream *)FUN_000200ac(uVar3,&local_180);
      endl(poVar4);
      string::freeptr();
      string::freeptr();
    }
    iVar2 = *(int *)(param_1 + 0x1b4);
    puVar11[1] = puVar11[1] + 1;
    if (iVar2 != 0) {
      FUN_000200fc();
    }
    *(undefined4 **)(param_1 + 0x1b4) = puVar11;
  }
  iVar2 = FUN_0003d124(param_1 + 0xb8,"natsemi");
  if (iVar2 == 0) {
    iVar2 = open("/proc/bus/pci/00/00.0",0);
    if (-1 < iVar2) {
      sVar7 = read(iVar2,(string *)&local_140,4);
      if (((sVar7 == 4) && (((uint)local_140 & 0xffff) == 0x1078)) &&
         ((local_140._2_2_ == 1 &&
          ((iVar16 = FUN_0002a1fc(param_1 + 0xc0,"00:0b.0"), iVar16 != 0 ||
           (iVar16 = FUN_0002a1fc(param_1 + 0xc0,"00:0c.0"), iVar16 != 0)))))) goto LAB_0004257c;
      close(iVar2);
    }
    uVar13 = (uint)(0x205dc <
                   ((uint)(byte)param_1[0x32] << 8 | (uint)(byte)param_1[0x31] << 0x10 |
                   (uint)(byte)param_1[0x33]));
  }
  else {
LAB_0004257c:
    uVar13 = 1;
  }
  *(uint *)(param_1 + 0xb0) = uVar13;
  local_140 = (code *)0x3;
  FUN_00049f94(param_1 + 0x118,*(int *)(param_1 + 0x11c),4,(string *)&local_140);
  local_140 = (code *)0xffffffff;
  FUN_00049f94(param_1 + 0x120,*(int *)(param_1 + 0x124),4,(string *)&local_140);
  memset(local_1a0,0,0x20);
  iVar2 = FUN_0002c2c4(*(int *)(param_1 + 0x10),local_1a0,0x8947);
  local_1ac = 0;
  if (iVar2 != 0) {
    *(uint *)(param_1 + 200) = local_190 & 0xffff;
  }
  local_1a8 = 0;
  local_1a4 = 0;
  local_1b0 = 0x12;
  iVar2 = nv::ifreqDataIoctl(psVar18,&local_1b0,0x8946);
  if (iVar2 != 0) {
    if ((*(uint *)(param_1 + 0xc4) & 0x80) == 0) {
      param_1[0x9d] = (code)0x1;
    }
    else {
      param_1[0x9d] = (code)0x0;
    }
  }
  local_1bc = 0;
  local_1b8 = 0;
  local_1b4 = 0;
  local_1c0 = 0x50;
  iVar2 = nv::ifreqDataIoctl(psVar18,&local_1c0,0x8946);
  if (iVar2 != 0) {
    cVar10 = SUB41(local_1b8,0);
    if (local_1b8 != 0) {
      cVar10 = (code)(~(byte)cVar10 & 1);
    }
    param_1[0x130] = cVar10;
  }
  memset(local_13c,0,0x50);
  pcVar6 = param_1 + 0x88;
  local_140 = (code *)0x4c;
  local_131 = 3;
  iVar2 = nv::ifreqDataIoctl(psVar18,(string *)&local_140,0x8946);
  if (iVar2 == 0) {
    FUN_00021c14(&local_180,&DAT_001d37d0);
    FUN_0002aacc(pcVar6,&local_180);
    FUN_00021840(&local_180);
    local_180 = (code *)0x6;
    FUN_0002abc8(pcVar6,&local_180);
  }
  else {
    FUN_0003e0a8(&local_180,auStack_110);
    FUN_0002aacc(pcVar6,&local_180);
    FUN_00021840(&local_180);
    iVar16 = DAT_001d37d0;
    iVar2 = DAT_001d37d4 - DAT_001d37d0 >> 2;
    do {
      iVar2 = iVar2 + -1;
      if (iVar2 < 0) goto LAB_00042720;
      pcVar9 = *(code **)(iVar16 + iVar2 * 4);
      local_180 = pcVar9;
      iVar5 = FUN_00034d38(pcVar6,&local_180);
    } while (iVar5 == 0);
    *(code **)(param_1 + 0x98) = pcVar9;
LAB_00042720:
    *(uint *)(param_1 + 0xd0) = (uint)local_134;
  }
  iVar2 = FUN_0002a1fc(param_1 + 0xb8,"tilegx");
  if (iVar2 != 0) {
    local_180 = (code *)0x0;
    FUN_00039f68(pcVar6,&local_180);
    local_180 = (code *)0x2;
    FUN_00039f68(pcVar6,&local_180);
    local_180 = (code *)0x4;
    FUN_00039f68(pcVar6,&local_180);
  }
  FUN_0002af38(param_1 + 0x80,pcVar6);
  *(int *)(param_1 + 0x94) = *(int *)(param_1 + 0x98);
  FUN_0003d420(param_1);
  if (param_1[0xd4] != (code)0x0) {
    param_1[0xd5] = (code)0x0;
    string::string((string *)&local_1c8,(char *)(*(int *)(param_1 + 0x10) + 0xc));
    FUN_00029dd4(&local_180,&local_1c8,0x89f0);
    *(code **)(param_1 + 0xd8) = local_180;
    string::freeptr();
    if (*(int *)(param_1 + 0xd8) == -1) {
      param_1[0xd4] = (code)0x0;
    }
    else {
      string::string((string *)&local_1c8,(char *)(*(int *)(param_1 + 0x10) + 0xc));
      FUN_00029dd4(&local_180,&local_1c8,0x89f1);
      *(code **)(param_1 + 0xdc) = local_180;
      string::freeptr();
      if (param_1[0xd4] != (code)0x0) {
        *(uint *)(param_1 + 0x20) = *(uint *)(param_1 + 0x20) | 0x800000;
        if ((*(int *)(param_1 + 0xd8) - 4U < 10) &&
           ((0x25fU >> (*(int *)(param_1 + 0xd8) - 4U & 0xff) & 1) != 0)) {
          param_1[0xd5] = (code)0x1;
        }
      }
    }
  }
  iVar16 = *(int *)(param_1 + 0x10);
  iVar2 = *(int *)(iVar16 + 0x40);
  if (iVar2 != 0) {
    *(int *)(param_1 + 0xfc) = iVar2;
    *(int *)(param_1 + 0xf4) = iVar2;
    memset(local_1a0,0,0x20);
    local_190 = *(uint *)(iVar16 + 0x40);
    iVar2 = FUN_0002c2c4(iVar16,local_1a0,0x894d);
    if (iVar2 != 0) {
      param_1[0xf0] = (code)0x1;
    }
  }
  iVar2 = FUN_0002c098(0x26);
  if (iVar2 != 0) {
    puVar11 = malloc(0x90);
    this_00 = (string *)(puVar11 + 2);
    string::string((string *)&local_1e4,this);
    *(undefined1 *)puVar11 = 0;
    puVar11[1] = 0;
    string::string(this_00);
    puVar11[6] = 0;
    puVar11[8] = 1;
    puVar11[7] = 0;
    puVar11[10] = 10;
    puVar11[0xb] = 0xff0000;
    puVar11[9] = 0;
    puVar11[0xc] = 0;
    puVar11[0xd] = 0;
    puVar11[0xe] = 0;
    *(undefined1 *)(puVar11 + 0xf) = 0;
    puVar11[3] = 0xffffffff;
    puVar11[4] = 0xffffffff;
    FUN_000200cc(puVar11 + 0x10);
    puVar11[0x14] = 0;
    *(undefined2 *)(puVar11 + 0x15) = 0;
    string::string((string *)(puVar11 + 0x16));
    *(undefined2 *)(puVar11 + 0x17) = 0;
    puVar11[0x18] = 0x78;
    puVar11[0x19] = 0;
    puVar11[0x1a] = 0;
    puVar11[0x1b] = 0;
    puVar11[0x1c] = 0;
    puVar11[0x1d] = 0;
    puVar11[0x1e] = 0;
    *(undefined1 *)(puVar11 + 0x1f) = 0;
    puVar11[0x21] = 0;
    puVar11[0x22] = 0;
    puVar11[0x20] = 0xffffffff;
    string::string((string *)(puVar11 + 0x23));
    string::string((string *)&local_1e0,(string *)&local_1e4);
    puVar11[5] = 0;
    puVar11[1] = param_1;
    while (DAT_001d37e0 == '\0') {
      DAT_001d37e0 = '\x01';
      insmod("misc/poe_simple.ko","");
      FUN_00054994(puVar11,"/dev/poe");
      FUN_00054994(puVar11,"/dev/poe0");
      FUN_00054994(puVar11,"/dev/poe1");
      FUN_00054994(puVar11,"/dev/poe2");
      FUN_00054994(puVar11,"/dev/poe3");
      FUN_00054994(puVar11,"/dev/poe4");
      FUN_00054994(puVar11,"/dev/poe5");
      if (DAT_001d37e8 == DAT_001d37e4) {
        uVar13 = 0;
      }
      else {
        uVar13 = ioctl(*(int *)(DAT_001d37e4 + 4),0x80046ff5);
      }
      if ((DAT_001d305c != 0) &&
         ((uVar13 == 0 || ((uint)(DAT_001d37e8 - DAT_001d37e4 >> 3) < uVar13)))) {
        usleep(50000);
        DAT_001d37e0 = '\0';
        DAT_001d305c = DAT_001d305c + -1;
      }
    }
    if (DAT_001d37e8 != DAT_001d37e4) {
      local_1dc = 0xffffffff;
      sscanf((char *)(local_1e0 + 4),"ether%d",&local_1dc);
      if (-1 < (int)local_1dc) {
        for (uVar13 = 0; uVar13 < (uint)(DAT_001d37e8 - DAT_001d37e4 >> 3); uVar13 = uVar13 + 1) {
          iVar2 = *(int *)(DAT_001d37e4 + uVar13 * 8 + 4);
          puVar11[3] = iVar2;
          iVar2 = ioctl(iVar2,0x80046fd1,local_1dc);
          if (-1 < iVar2) {
            puVar11[4] = iVar2;
            goto LAB_00042f28;
          }
        }
        if (-1 < (int)puVar11[4]) {
LAB_00042f28:
          uVar14 = ioctl(puVar11[3],0x6fea);
          if (-1 < (int)uVar14) {
            puVar11[0x22] = uVar14;
          }
          if (-1 < (int)uVar14) {
            *(char *)((int)puVar11 + 0x87) = (char)((uVar14 & 0xf) >> 3);
          }
          uVar14 = ioctl(puVar11[3],0x40046fe1,puVar11[4] * 0x100 + 0x430003);
          if (4 < uVar14) {
            uVar14 = 0;
          }
          *(char *)((int)puVar11 + 0x2f) = (char)uVar14;
          if ((*(byte *)(puVar11 + 0x22) & 1) == 0) {
            local_17c = (code *)CONCAT31(local_17c._1_3_,(char)puVar11[4]);
            *(undefined1 *)(puVar11 + 0x21) = 1;
            *(undefined1 *)((int)puVar11 + 0x86) = 1;
            local_180 = (code *)(*(byte *)(puVar11 + 0x22) & 1);
            iVar2 = ioctl(puVar11[3],0xc0086fe3,&local_180);
            if (-1 < iVar2) {
              *(undefined1 *)((int)puVar11 + 0x85) = 1;
            }
            if ((puVar11[0x22] & 2) == 0) {
              *(undefined1 *)((int)puVar11 + 0x85) = 0;
            }
            string::assign((char *)this_00);
            uVar14 = FUN_0004ee88(puVar11,0,puVar11[3]);
            if (uVar14 == 0x1391) {
              *(undefined1 *)((int)puVar11 + 0x87) = 0;
            }
            else if (uVar14 < 0x1392) {
              if (uVar14 == 0x140) {
                string::assign((char *)this_00);
              }
              else if (uVar14 == 0x162) {
                FUN_0002a0cc(&local_180,"proxy-",this_00);
                string::operator=(this_00,(string *)&local_180);
                string::freeptr();
              }
            }
            if (8 < (uint)(DAT_001d37e8 - DAT_001d37e4)) {
              local_1c8 = (code *)CONCAT13(local_1c8._3_1_,0x235f);
              local_1c8._0_2_ = CONCAT11((char)uVar13 + '1',0x5f);
              string::string((string *)&local_180,(char *)&local_1c8);
              string::append(this_00);
              string::freeptr();
            }
          }
          else {
            string::assign((char *)this_00);
            if ((((puVar11[0x22] & 4) == 0) && (iVar2 = FUN_0003dc18(puVar11[1]), iVar2 == 0)) &&
               (puVar11[8] == 1)) {
              puVar11[8] = 0;
            }
          }
          iVar16 = puVar11[4];
          iVar2 = ioctl(puVar11[3],0x80046fff);
          if (iVar16 == iVar2) {
            puVar11[8] = 0;
            puVar11[5] = 1;
          }
          else {
            *(undefined1 *)puVar11 = 1;
          }
          FUN_0004f570(puVar11);
          iVar2 = nv::getLooper();
          local_1c8 = FUN_00055160;
          local_1c4 = 0;
          FUN_0004fb0c(iVar2 + 0xa8,puVar11,FUN_00055160,0,uVar13 * 10 + puVar11[4] + 100);
          uVar3 = nv::getRunner();
          local_180 = (code *)&LAB_0004f790;
          local_17c = (code *)puVar11;
          nv::ThinRunner::addTimer(uVar3,100,&local_180);
          FUN_00021064(&local_180);
        }
      }
    }
    string::freeptr();
    puVar15 = malloc(0x10);
    puVar15[1] = 1;
    puVar15[2] = 0;
    *puVar15 = &PTR_FUN_001a7144;
    puVar15[3] = puVar11;
    string::freeptr();
    FUN_00047f8c(param_1 + 0x100);
    *(undefined4 **)(param_1 + 0x100) = puVar11;
    *(undefined4 **)(param_1 + 0x104) = puVar15;
    local_180 = (code *)0x0;
    local_17c = (code *)0x0;
    FUN_00047f8c(&local_180);
  }
  iVar2 = FUN_0002c098(0x74);
  if (iVar2 == 0) goto LAB_00043494;
  pcVar6 = malloc(0x2c);
  string::string(asStack_1ec,this);
  *pcVar6 = (code)0x0;
  *(int *)(pcVar6 + 4) = 0;
  *(int *)(pcVar6 + 8) = 0;
  *(int *)(pcVar6 + 0xc) = 0;
  pcVar6[0x10] = (code)0x0;
  *(int *)(pcVar6 + 0x14) = 0;
  *(int *)(pcVar6 + 0x18) = 0;
  *(int *)(pcVar6 + 0x1c) = 0;
  *(undefined2 *)(pcVar6 + 0x20) = 0;
  pcVar6[0x22] = (code)0x0;
  string::string((string *)(pcVar6 + 0x24));
  pcVar6[0x28] = (code)0x0;
  string::string((string *)&local_1e8,asStack_1ec);
  local_1e4 = 0xffffffff;
  sscanf((char *)(local_1e8 + 4),"ether%d",(int *)&local_1e4);
  if (-1 < (int)local_1e4) {
    iVar2 = 0x51;
    do {
      if (DAT_001d3060 < 0) {
        DAT_001d3060 = open("/dev/poe_in",2);
        if (DAT_001d3060 < 0) {
          usleep(50000);
        }
      }
      else {
        local_1e0 = local_1e4;
        iVar16 = ioctl(DAT_001d3060,0xc0046902,&local_1e0);
        if (iVar16 == 0) {
          *(uint *)(pcVar6 + 0xc) = local_1e0;
          break;
        }
      }
      iVar2 = iVar2 + -1;
    } while (iVar2 != 0);
    if (-1 < DAT_001d3060) {
      local_1dc = local_1e4;
      iVar2 = ioctl(DAT_001d3060,0xc0046903,&local_1dc);
      if (iVar2 == 0) {
        if ((*(uint *)(pcVar6 + 0xc) & 2) == 0) {
          if ((local_1dc & 0xff) < 9) {
            *(uint *)(pcVar6 + 0x1c) = local_1dc;
            if (local_1dc < 4) {
              cVar10 = (code)0x2;
            }
            else if (local_1dc == 4) {
              cVar10 = (code)0x3;
            }
            else if (local_1dc < 7) {
              cVar10 = (code)0x4;
            }
            else {
              cVar10 = (code)0x5;
            }
            goto LAB_0004323c;
          }
        }
        else if (((local_1dc & 0xff) < 9) || ((local_1dc._2_2_ & 0xff) < 9)) {
          *(ushort *)(pcVar6 + 0x1e) = local_1dc._2_2_;
          *(ushort *)(pcVar6 + 0x1c) = (ushort)local_1dc;
          if ((ushort)local_1dc < 5 || 8 < (local_1dc & 0xff)) {
            cVar10 = (code)(((local_1dc._2_2_ & 0xff) < 9 && 4 < local_1dc._2_2_) + '\x04');
          }
          else {
            cVar10 = (code)0x5;
          }
LAB_0004323c:
          pcVar6[0x10] = cVar10;
          if (DAT_001d37ec == (undefined4 *)0x0) {
            puVar11 = malloc(0x34);
            *puVar11 = 0;
            puVar11[1] = 0;
            puVar11[2] = 0;
            puVar11[3] = 0;
            puVar11[4] = 0;
            puVar11[5] = 0;
            puVar11[6] = 0;
            puVar11[7] = 0;
            puVar11[8] = 0;
            puVar11[9] = 0;
            puVar11[10] = 0xffff0000;
            puVar11[0xb] = 0xffffffff;
            puVar11[0xc] = 0xffffffff;
            if (DAT_001d3064 < 0) {
              DAT_001d3064 = open("/dev/poe",2);
              iVar2 = 0;
              if (DAT_001d3064 < 0) {
                do {
                  s((char *)&local_180,"/dev/poe%d",iVar2);
                  DAT_001d3064 = open((char *)(local_180 + 4),2);
                  if (-1 < DAT_001d3064) {
                    string::freeptr();
                    break;
                  }
                  iVar2 = iVar2 + 1;
                  string::freeptr();
                } while (iVar2 != 0xc);
              }
            }
            if (((-1 < DAT_001d3064) && (uVar13 = ioctl(DAT_001d3064,0x6fea), 0 < (int)uVar13)) &&
               ((uVar13 & 1) != 0)) {
              *(undefined1 *)((int)puVar11 + 0x1d) = 1;
            }
            if (DAT_001d37f0 < 1) {
              iVar2 = ioctl(DAT_001d3060,0x80046ff9,0);
              DAT_001d37f0 = iVar2 / 100;
              if ((iVar2 < 100) && (-1 < DAT_001d3064)) {
                iVar2 = ioctl(DAT_001d3064,0x80046ff9,0);
                DAT_001d37f0 = iVar2 / 100;
              }
            }
            if (DAT_001d37f4 < 1) {
              iVar2 = ioctl(DAT_001d3060,0x80046901,0);
              DAT_001d37f4 = iVar2 / 100;
            }
            uVar3 = nv::getRunner();
            local_180 = FUN_00055320;
            local_17c = (code *)puVar11;
            nv::ThinRunner::addTimer(uVar3,400,&local_180);
            FUN_00021064(&local_180);
            DAT_001d37ec = puVar11;
          }
          puVar11 = DAT_001d37ec;
          *pcVar6 = (code)0x1;
          iVar2 = DAT_001d369c;
          puVar15 = (undefined4 *)puVar11[1];
          *(code **)(pcVar6 + 8) = param_1;
          iVar2 = *(int *)(*(int *)(iVar2 + 0x648) + 0xa8);
          if (*(char *)(iVar2 + 0x131) == '\0') {
            cVar10 = (code)(*(byte *)(iVar2 + 0x120) ^ 1);
          }
          else {
            cVar10 = (code)0x0;
          }
          pcVar6[0x28] = cVar10;
          puVar12 = (undefined4 *)*puVar11;
          do {
            local_180 = pcVar6;
            if (puVar15 == puVar12) {
              if ((*(uint *)(pcVar6 + 0xc) & 2) == 0) {
                uVar13 = *(uint *)(pcVar6 + 0x1c);
              }
              else {
                uVar14 = (uint)*(ushort *)(pcVar6 + 0x1c);
                uVar13 = (uint)*(ushort *)(pcVar6 + 0x1e);
                if (8 < (byte)pcVar6[0x1c]) {
                  uVar14 = 0;
                }
                if (8 < (byte)pcVar6[0x1e]) {
                  uVar13 = 0;
                }
                uVar13 = uVar13 + uVar14;
              }
              if (7 < (int)uVar13) {
                uVar13 = 8;
              }
              iVar2 = FUN_0004fcbc(uVar13 & 0xff);
              if (DAT_001d37f4 != 0) {
                if (iVar2 == 0) {
                  iVar2 = DAT_001d37f0;
                }
                else if (DAT_001d37f4 <= iVar2) {
                  iVar2 = DAT_001d37f4;
                }
              }
              *(int *)(pcVar6 + 4) = iVar2;
              FUN_0004fd3c(puVar11,&local_180);
              FUN_0004fce0(puVar11);
              break;
            }
            pcVar9 = (code *)*puVar12;
            puVar12 = puVar12 + 1;
          } while (pcVar6 != pcVar9);
        }
      }
    }
  }
  string::freeptr();
  puVar11 = malloc(0x10);
  puVar11[1] = 1;
  puVar11[2] = 0;
  *puVar11 = &PTR_FUN_001a715c;
  puVar11[3] = pcVar6;
  string::freeptr();
  FUN_00047f9c(param_1 + 0x108);
  *(code **)(param_1 + 0x108) = pcVar6;
  *(undefined4 **)(param_1 + 0x10c) = puVar11;
  local_180 = (code *)0x0;
  local_17c = (code *)0x0;
  FUN_00047f9c(&local_180);
LAB_00043494:
  iVar2 = FUN_00047bbc(param_1 + 0x154);
  if ((((iVar2 != 0) && (pcVar6 = (code *)**(undefined4 **)(param_1 + 0x154), pcVar6 == (code *)0x0)
       ) && (iVar2 = FUN_00047c04(param_1 + 0x110), iVar2 == 0)) &&
     (iVar2 = nv::hasPackage(&DAT_0018940b,3), iVar2 != 0)) {
    puVar11 = malloc(0xc0);
    *puVar11 = &DAT_001a717c;
    pcVar8 = (char *)(puVar11 + 3);
    string::string((string *)(puVar11 + 1),psVar18);
    iVar2 = *(int *)(param_1 + 0xc);
    puVar11[2] = param_1;
    s(pcVar8,"PON@%s ",iVar2 + 4);
    string::string((string *)&local_1e0,"MKTK");
    string::string((string *)&local_1dc,"v7.99");
    string::string((string *)&local_180,"v1.0");
    local_1e4 = CONCAT31(local_1e4._1_3_,0x80);
    FUN_000e4cc8(puVar11 + 4,param_1,&local_1e0,(string *)&local_1dc,(string *)&local_180,
                 (string *)&local_1e4);
    string::freeptr();
    string::freeptr();
    string::freeptr();
    string::string((string *)(puVar11 + 0x14));
    puVar11[0x15] = 0;
    puVar11[0x16] = 0;
    puVar11[0x17] = &DAT_00192099;
    puVar11[0x18] = &DAT_00192099;
    puVar11[0x19] = 0;
    puVar11[0x1a] = 0;
    puVar11[0x1b] = 0;
    puVar11[0x1c] = 0;
    puVar11[0x1d] = 0;
    memset(puVar11 + 0x1e,0,0x14);
    puVar11[0x23] = 0;
    puVar11[0x24] = 0;
    puVar11[0x25] = 0;
    puVar11[0x26] = 0;
    puVar11[0x27] = FUN_000e9afc;
    puVar11[0x28] = puVar11;
    local_180 = pcVar6;
    local_17c = pcVar6;
    FUN_00021064((string *)&local_180);
    *puVar11 = &PTR_FUN_001a71f0;
    string::string((string *)&local_180,"/pckg/pon/nova/bin/omcimain");
    local_17c = (code *)CONCAT22(local_17c._2_2_,0xc19);
    string::string((string *)(puVar11 + 0x29),(string *)&local_180);
    *(undefined2 *)(puVar11 + 0x2a) = local_17c._0_2_;
    puVar11[0x2b] = 0xffffffff;
    FUN_0001ffd8(puVar11 + 0x2c,pcVar8,"OmciClient::");
    *(undefined1 *)(puVar11 + 0x2d) = 0;
    string::freeptr();
    string::string((string *)&local_180,"/proc/trex/");
    string::string((string *)(puVar11 + 0x2e),(string *)&local_180);
    FUN_0001ffd8(puVar11 + 0x2f,pcVar8,"Proc::");
    string::freeptr();
    string::string((string *)&local_1e4,"QCOM");
    string::string((string *)&local_1e0,"v7.99");
    string::string((string *)&local_1dc,"v1.1");
    local_1e8 = CONCAT31(local_1e8._1_3_,0xb1);
    FUN_000e4cc8((string *)&local_180,param_1,(string *)&local_1e4,&local_1e0,(string *)&local_1dc,
                 &local_1e8);
    puVar11[4] = local_180;
    string::operator=((string *)(puVar11 + 5),(string *)&local_17c);
    string::operator=((string *)(puVar11 + 6),asStack_178);
    string::operator=((string *)(puVar11 + 7),asStack_174);
    string::operator=((string *)(puVar11 + 8),asStack_170);
    string::operator=((string *)(puVar11 + 9),asStack_16c);
    string::operator=((string *)(puVar11 + 10),asStack_168);
    string::operator=((string *)(puVar11 + 0xb),asStack_164);
    string::operator=((string *)(puVar11 + 0xc),asStack_160);
    string::operator=((string *)(puVar11 + 0xd),asStack_15c);
    string::operator=((string *)(puVar11 + 0xe),asStack_158);
    *(undefined1 *)(puVar11 + 0xf) = local_154;
    string::operator=((string *)(puVar11 + 0x10),asStack_150);
    string::operator=((string *)(puVar11 + 0x11),asStack_14c);
    string::operator=((string *)(puVar11 + 0x12),asStack_148);
    *(undefined1 *)(puVar11 + 0x13) = local_144;
    FUN_000e4d90((string *)&local_180);
    string::freeptr();
    string::freeptr();
    string::freeptr();
    string::string((string *)&local_180,"NULLSTR");
    FUN_0001fd50(puVar11 + 5,(string *)&local_180);
    string::freeptr();
    FUN_0001fd50(puVar11 + 0x14,pcVar8);
    puVar11[0x17] = "drivers/";
    puVar11[0x18] = &DAT_0018923d;
    FUN_000e4e04(puVar11 + 0x15,&DAT_001d38d4);
    s((char *)&local_180,"omciibc_devname=%s",puVar11[1] + 4);
    FUN_000e4c60(puVar11 + 0x14,"omciibc",(string *)&local_180);
    string::freeptr();
    uVar13 = nv::getCpuCount();
    s((char *)&local_180,"trex_cpuid=%u,%u,%u",(uint)(3 < uVar13));
    FUN_000e4c60(puVar11 + 0x14,&DAT_00192099,(string *)&local_180);
    string::freeptr();
    poVar4 = (ostream *)FUN_000200ac(cout,pcVar8);
    poVar4 = (ostream *)operator<<(poVar4,"PonTrex");
    poVar4 = (ostream *)operator<<(poVar4," created");
    endl(poVar4);
    puVar15 = malloc(0x10);
    *puVar15 = &PTR_LAB_001a7264;
    puVar15[1] = 1;
    puVar15[2] = 0;
    puVar15[3] = puVar11;
    FUN_00047fac(param_1 + 0x110);
    *(undefined4 **)(param_1 + 0x110) = puVar11;
    *(undefined4 **)(param_1 + 0x114) = puVar15;
  }
  if (param_1[0xf0] != (code)0x0) {
    *(uint *)(param_1 + 0x20) = *(uint *)(param_1 + 0x20) | 0x20000;
  }
  uVar13 = *(uint *)(param_1 + 0x20);
  *(uint *)(param_1 + 0x20) = uVar13 | 0x40000;
  iVar2 = FUN_00020ff8(param_1 + 0x100);
  if ((iVar2 != 0) && (**(char **)(param_1 + 0x100) != '\0')) {
    *(uint *)(param_1 + 0x20) = uVar13 | 0x2c0000;
  }
  iVar2 = FUN_00047be0(param_1 + 0x108);
  if ((iVar2 != 0) && (**(char **)(param_1 + 0x108) != '\0')) {
    *(uint *)(param_1 + 0x20) = *(uint *)(param_1 + 0x20) | 0x300000;
  }
  iVar2 = FUN_00047c04(param_1 + 0x110);
  if (iVar2 == 0) {
    iVar2 = 1;
  }
  else {
    *(uint *)(param_1 + 0x20) = *(uint *)(param_1 + 0x20) | 0x400000;
  }
  return iVar2;
}

