// rea decompile_all
// name: FUN_00025f7c
// address: 0x25f7c
// body: available
// range: 0x25f7c-0x26e93 inclusive
// range: 0x26f4c-0x2731b inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_00025f7c(int param_1,undefined4 param_2)

{
  undefined4 *puVar1;
  int *piVar2;
  undefined1 uVar3;
  undefined2 uVar4;
  uint uVar5;
  int iVar6;
  undefined4 *puVar7;
  uint uVar8;
  int iVar9;
  undefined4 uVar10;
  ostream *poVar11;
  undefined4 *__ptr;
  undefined4 **ppuVar12;
  int iVar13;
  int iVar14;
  uint uVar15;
  uint extraout_r2;
  int *piVar16;
  undefined4 *puVar17;
  undefined4 *puVar18;
  undefined4 **ppuVar19;
  uint uVar20;
  int *piVar21;
  byte bVar22;
  int *piVar23;
  uint *puVar24;
  undefined4 *puVar25;
  int iVar26;
  bool bVar27;
  bool bVar28;
  bool bVar29;
  int *piVar30;
  undefined8 uVar31;
  undefined8 uVar32;
  undefined4 **local_140;
  string asStack_124 [4];
  undefined4 *local_120;
  undefined4 *local_11c;
  undefined4 *local_118;
  undefined4 *local_114;
  undefined4 *local_110;
  undefined4 *local_10c;
  undefined4 local_108;
  uint local_104;
  uint local_100;
  uint local_fc;
  uint local_f8;
  undefined4 local_f4;
  uint local_f0;
  undefined2 local_ec;
  uint local_e8;
  undefined4 local_e4;
  uint local_e0;
  uint local_dc;
  string asStack_d8 [4];
  undefined4 local_d4;
  string asStack_d0 [4];
  uint local_cc;
  uint local_c8;
  uint local_c4;
  uint local_c0;
  undefined2 local_bc;
  int local_b8 [7];
  uint local_9c;
  undefined4 **local_98 [3];
  undefined4 **local_8c;
  undefined4 local_88;
  undefined4 local_84;
  undefined4 local_80;
  undefined2 local_7c;
  undefined4 local_78;
  undefined4 local_74;
  undefined4 local_70;
  undefined4 local_6c;
  string asStack_68 [4];
  undefined4 local_64;
  string asStack_60 [4];
  undefined1 auStack_5c [8];
  undefined4 local_54;
  undefined4 uStack_50;
  undefined2 local_4c;
  undefined1 auStack_48 [28];
  undefined4 local_2c;
  
  uVar5 = nv::message::get<nv::u32_id>(param_2,0x10002);
  iVar6 = nv::message::get<nv::u32_id>(param_2,0x10001);
  local_cc = (uint)(iVar6 != 3);
  if ((uVar5 & 0x14040) != 0) {
    local_cc = 0;
  }
  if (local_cc != 0) {
    return;
  }
  puVar7 = (undefined4 *)nv::message::get<nv::u32_id>(param_2,0xfe0001);
  uVar8 = nv::message::get<nv::u32_id>(param_2,0x10003);
  nv::message::get<nv::string_id>(asStack_124,param_2,0x10005);
  iVar9 = nv::message::get<nv::u32_id>(param_2,0x10004,0xffffffff);
  uVar10 = operator<<((ostream *)cout,"PORTDEV: ");
  nv::message::get<nv::string_id>(local_98,param_2,0x10006);
  poVar11 = (ostream *)FUN_00017ef8(uVar10,local_98);
  operator<<(poVar11," 0x");
  poVar11 = (ostream *)FUN_00017eb8();
  poVar11 = (ostream *)operator<<(poVar11,(uint)puVar7);
  poVar11 = (ostream *)operator<<(poVar11," status 0x");
  operator<<(poVar11,uVar8);
  FUN_00017ed8();
  string::freeptr();
  local_108 = 0xffffffff;
  local_f4 = 0xffffffff;
  local_ec = 0;
  local_e4 = 0xffffffff;
  local_104 = local_cc;
  local_100 = local_cc;
  local_fc = local_cc;
  local_f8 = local_cc;
  local_f0 = local_cc;
  local_e8 = local_cc;
  local_e0 = local_cc;
  local_dc = local_cc;
  string::string(asStack_d8);
  local_d4 = 0xffffffff;
  string::string(asStack_d0);
  local_b8[0] = 4;
  local_140 = (undefined4 **)(param_1 + 0xac);
  local_bc = 0;
  ppuVar12 = (undefined4 **)(*(uint *)(param_1 + 0xac) & 0xfffffffc);
  while (ppuVar12 != (undefined4 **)0x0) {
    ppuVar19 = (undefined4 **)ppuVar12[1];
    if (*(undefined4 **)((int)ppuVar12 + *(int *)(param_1 + 0xbc)) < puVar7) {
      ppuVar19 = (undefined4 **)ppuVar12[2];
    }
    else {
      local_140 = ppuVar12;
    }
    ppuVar12 = ppuVar19;
  }
  local_c8 = local_cc;
  local_c4 = local_cc;
  local_c0 = local_cc;
  local_9c = local_cc;
  if ((local_140 == (undefined4 **)(param_1 + 0xac)) ||
     (puVar7 < *(undefined4 **)((int)local_140 + *(int *)(param_1 + 0xbc)))) {
    __ptr = malloc(0x70);
    FUN_00023f6c(__ptr,puVar7,asStack_124,iVar9,iVar6,uVar5);
    local_110 = puVar7;
    local_10c = __ptr;
    tree_base::insert_unique(local_98,(_func_tree_node_base_ptr_void_ptr *)(param_1 + 0xa8));
    local_140 = local_98[0];
  }
  else {
    __ptr = local_140[4];
    local_108 = *__ptr;
    local_104 = __ptr[1];
    local_100 = __ptr[2];
    local_fc = CONCAT22(local_fc._2_2_,*(undefined2 *)(__ptr + 3));
    local_f8 = __ptr[4];
    local_f4 = __ptr[5];
    FUN_0001baf8(&local_f0,__ptr + 6);
    local_e8 = __ptr[8];
    local_e4 = __ptr[9];
    local_e0 = __ptr[10];
    local_dc = __ptr[0xb];
    FUN_0001ba94(asStack_d8,__ptr + 0xc);
    local_d4 = __ptr[0xd];
    FUN_0001ba94(asStack_d0,__ptr + 0xe);
    FUN_00022578(&local_cc,__ptr + 0xf);
    local_c4 = __ptr[0x11];
    local_c0 = __ptr[0x12];
    local_bc = *(undefined2 *)(__ptr + 0x13);
    if (local_b8[0] == __ptr[0x14]) {
      if (local_b8[0] != 4) {
        local_98[0] = (undefined4 **)FUN_00022838;
        local_98[1] = (undefined4 **)&LAB_0001ff3c;
        local_98[2] = (undefined4 **)&LAB_0001ff58;
        local_8c = (undefined4 **)&LAB_0001ff6c;
        (*(code *)local_98[local_b8[0]])(&local_110,local_b8,__ptr + 0x14);
      }
    }
    else {
      if (local_b8[0] != 4) {
        FUN_0001fe68(local_b8);
      }
      FUN_0001ffa4(local_b8,__ptr + 0x14);
    }
    local_9c = __ptr[0x1b];
  }
  __ptr[2] = uVar5;
  uVar3 = nv::message::get<nv::bool_id>(param_2,0xfe000a,0);
  *(undefined1 *)((int)__ptr + 0xd) = uVar3;
  if (__ptr[1] != 0xc) {
    nv::message::get<nv::string_id>(local_98,param_2,0x10006);
    string::operator=((string *)(__ptr + 0xe),(string *)local_98);
    string::freeptr();
    if (__ptr[1] != 0xc) {
      FUN_0001ba94(__ptr + 0xc,asStack_124);
    }
  }
  __ptr[4] = uVar8;
  uVar10 = nv::message::get<nv::u32_id>(param_2,0x1001e,0xffffffff);
  __ptr[5] = uVar10;
  if (__ptr[1] != 0xc) {
    uVar10 = nv::message::get<nv::u32_id>(param_2,0x10069,0);
    __ptr[10] = uVar10;
    if (__ptr[1] != 0xc) {
      uVar10 = nv::message::get<nv::u32_id>(param_2,0x10065,0);
      __ptr[0xb] = uVar10;
    }
  }
  nv::message::get<nv::u32_array_id>(local_98,param_2,0x1003c);
  FUN_000241cc(__ptr + 0xf,local_98);
  FUN_0001a500(local_98);
  if (((uVar5 & 0x10040) == 0) || ((uVar8 & 0x40) == 0)) {
    bVar22 = (byte)((uVar5 & 0x7fff) >> 0xe);
    if (iVar6 == 3) {
      bVar22 = 1;
    }
    bVar22 = (byte)uVar8 & 1 & bVar22;
  }
  else {
    bVar22 = 1;
  }
  *(byte *)(__ptr + 3) = bVar22;
  ppuVar12 = (undefined4 **)nv::message::get<nv::u32_id>(param_2,0x3fb,0xffffffff);
  uVar10 = nv::message::get<nv::u32_id>(param_2,0x3fc,0x32);
  if (ppuVar12 != (undefined4 **)0xffffffff) {
    puVar25 = (undefined4 *)(param_1 + 200);
    puVar17 = (undefined4 *)(*(uint *)(param_1 + 200) & 0xfffffffc);
    puVar7 = puVar25;
    while (puVar17 != (undefined4 *)0x0) {
      puVar24 = puVar17 + 1;
      puVar18 = puVar17;
      if (*(undefined4 ***)((int)puVar17 + *(int *)(param_1 + 0xd8)) < ppuVar12) {
        puVar18 = puVar7;
        puVar24 = puVar17 + 2;
      }
      puVar7 = puVar18;
      puVar17 = (undefined4 *)*puVar24;
    }
    if ((puVar25 == puVar7) ||
       (ppuVar12 < *(undefined4 ***)((int)puVar7 + *(int *)(param_1 + 0xd8)))) {
      puVar7 = malloc(0x48);
      *puVar7 = ppuVar12;
      puVar7[1] = uVar10;
      puVar7[2] = 0xffffffff;
      puVar7[3] = 0xffffffff;
      puVar7[4] = 0xffffffff;
      puVar7[5] = 0xffffffff;
      string::string((string *)(puVar7 + 6));
      nv::AsyncReget::AsyncReget((AsyncReget *)(puVar7 + 7));
      uVar15 = puVar7[1];
      puVar7[0xf] = 0;
      puVar7[0x10] = 0;
      puVar7[0x11] = 0;
      if (uVar15 - 1 < 3) {
        uVar10 = 0x104;
        goto LAB_00026a6c;
      }
      iVar6 = uVar15 - 0xb;
      bVar29 = 8 < uVar15;
      bVar27 = uVar15 == 9;
      if (!bVar27) {
        bVar29 = iVar6 != 0;
      }
      bVar28 = iVar6 != 1;
      if (!bVar29 || (bVar27 || !bVar28)) {
        iVar6 = 1;
      }
      if (bVar29 && (!bVar27 && bVar28)) {
        iVar6 = 0;
      }
      if (bVar29 && (!bVar27 && bVar28)) {
        if (uVar15 - 4 < 2) {
LAB_00026b50:
          uVar20 = 0x40;
          puVar7[0xf] = 0x40;
          if (uVar15 != 4) goto LAB_00026b64;
LAB_00026b78:
          uVar20 = uVar20 | 0x180;
LAB_00026b7c:
          puVar7[0xf] = uVar20 | 1;
          if (uVar15 == 0x2c) {
            puVar7[0xf] = uVar20 | 0x39;
          }
          puVar7[2] = 0x37;
          puVar7[3] = 0x34;
LAB_00026b9c:
          uVar10 = 0x36;
          goto LAB_00026360;
        }
        if ((uVar15 - 6 & 0xfffffffd) == 0) {
          if (uVar15 == 8) goto LAB_00026b50;
LAB_00026b64:
          uVar31 = FUN_0001fd78(uVar15);
          uVar15 = (uint)((ulonglong)uVar31 >> 0x20);
          uVar20 = extraout_r2;
          if ((int)uVar31 != 0) goto LAB_00026b78;
          uVar20 = extraout_r2 | 0x100;
          goto LAB_00026b7c;
        }
        uVar31 = FUN_0001fd78(uVar15,uVar15,iVar6);
        uVar15 = (uint)((ulonglong)uVar31 >> 0x20);
        if ((int)uVar31 != 0) goto LAB_00026b64;
        uVar31 = FUN_00021da8(uVar15);
        if ((int)uVar31 == 0) {
          uVar32 = FUN_00021dc8((int)((ulonglong)uVar31 >> 0x20));
          if ((int)uVar32 != 0) goto LAB_00026ba4;
          uVar31 = FUN_0001fdb0((int)((ulonglong)uVar32 >> 0x20));
          iVar6 = (int)((ulonglong)uVar31 >> 0x20);
          if ((int)uVar31 == 0) {
            if (iVar6 == 0x29 || iVar6 == 0x16) {
              uVar10 = 0x100;
LAB_00026a6c:
              puVar7[0xf] = uVar10;
              puVar7[3] = 0x34;
            }
            else {
              if (((iVar6 == 0xf) || (iVar6 == 0x22 || iVar6 == 0xe)) ||
                 (iVar6 == 0x2d || iVar6 == 0x27)) {
                uVar10 = 0x10111;
                goto LAB_00026a6c;
              }
              if ((iVar6 == 0x23 || iVar6 == 0x1e) || (iVar6 == 0x21 || iVar6 == 0x1c)) {
                puVar7[0xf] = 0x111f9;
                puVar7[3] = 0x34;
                if (iVar6 == 0x21) {
                  puVar7[0x10] = 0x100;
                }
              }
            }
            goto LAB_00026364;
          }
          puVar7[0xf] = 0xfe9b9;
          puVar7[2] = 0x37;
          goto LAB_00026b9c;
        }
LAB_00026ba4:
        puVar7[0xf] = 0xfe9b9;
        puVar7[2] = 0x37;
        puVar7[4] = 0x36;
        if ((int)uVar31 != 0) {
          puVar7[0x11] = 0x376;
          puVar7[0xf] = 0xfd9b9;
        }
      }
      else {
        puVar7[0xf] = 0x118b;
        uVar10 = 0x50;
        puVar7[2] = 0x4a;
        puVar7[3] = 0x40;
LAB_00026360:
        puVar7[4] = uVar10;
      }
LAB_00026364:
      memset(local_98,0,0x10);
      FUN_0004a870(asStack_124,0x89f0,0,local_98);
      string::assign((char *)(puVar7 + 6));
      string::string((string *)&local_114,(char *)local_98);
      nv::ifreqDataIoctl((string *)&local_114,&local_110,0x89fa);
      string::freeptr();
      puVar7[5] = (uint)local_10c & 0xffff;
      puVar18 = (undefined4 *)(*(uint *)(param_1 + 200) & 0xfffffffc);
      puVar17 = puVar25;
      while (puVar18 != (undefined4 *)0x0) {
        puVar24 = puVar18 + 1;
        puVar1 = puVar18;
        if (*(undefined4 ***)((int)puVar18 + *(int *)(param_1 + 0xd8)) < ppuVar12) {
          puVar1 = puVar17;
          puVar24 = puVar18 + 2;
        }
        puVar17 = puVar1;
        puVar18 = (undefined4 *)*puVar24;
      }
      if ((puVar25 == puVar17) ||
         (ppuVar12 < *(undefined4 ***)((int)puVar17 + *(int *)(param_1 + 0xd8)))) {
        local_98[1] = (undefined4 **)0x0;
        local_110 = puVar25;
        local_98[0] = ppuVar12;
        puVar17 = (undefined4 *)
                  tree_base::insert_unique(param_1 + 0xc4,puVar25,local_98,FUN_000201f8);
      }
      puVar17[4] = puVar7;
      (**(code **)(*DAT_0005b5c8 + 0xac))();
    }
    else {
      puVar7 = (undefined4 *)puVar7[4];
    }
    __ptr[8] = puVar7;
    if ((puVar7 != (undefined4 *)0x0) &&
       (ppuVar19 = (undefined4 **)__ptr[9], ppuVar19 == (undefined4 **)0xffffffff)) {
      local_98[0] = ppuVar19;
      local_98[1] = ppuVar19;
      nv::ifreqDataIoctl(asStack_124,local_98,0x89fa);
      __ptr[9] = local_98[0];
    }
  }
  if (__ptr[1] == 0x28 || (__ptr[1] & 0xffffffbf) == 1) {
    uVar31 = FUN_00021dfc(__ptr);
    uVar10 = 0;
    if ((int)uVar31 != 0) {
      if ((int)((ulonglong)uVar31 >> 0x20) != 1) goto LAB_00026488;
      uVar10 = nv::message::get<nv::u32_id>(param_2,0x41c,0);
    }
    __ptr[0x1b] = uVar10;
  }
LAB_00026488:
  if ((uVar8 & 0x40) != 0) {
    bVar29 = nv::message::has<nv::raw_id>(param_2,0x3e9);
    if (bVar29) {
      nv::message::get<nv::raw_id>(local_98,param_2,0x3e9);
      FUN_00021cc0(__ptr + 6,local_98);
      FUN_00019ad8(local_98);
    }
    else {
      nv::kernelGetMacAddr((string *)local_98);
      FUN_0001baf8(__ptr + 6,local_98);
    }
  }
  iVar6 = __ptr[1];
  if (iVar6 == 0x28) {
    uVar10 = nv::message::get<nv::u32_id>(param_2,0x7d2);
    __ptr[0x15] = uVar10;
    nv::message::get<nv::u32_array_id>(local_98,param_2,0x7d1);
    FUN_000241cc(__ptr + 0x18,local_98);
    FUN_0001a500(local_98);
    nv::message::extract<nv::u32_id>(param_2,0x7df,__ptr + 0x1a);
  }
  else if (iVar6 == 0x41) {
    uVar10 = nv::message::get<nv::u32_id>(param_2,1,0xffffffff);
    iVar6 = FUN_000215d0(param_1,uVar10);
    if (iVar6 != 0) {
      __ptr[0x1b] = *(undefined4 *)(iVar6 + 0x6c);
      __ptr[8] = *(undefined4 *)(iVar6 + 0x20);
      __ptr[0x15] = iVar6;
    }
    uVar3 = nv::message::get<nv::bool_id>(param_2,0xfe0029,0);
    *(undefined1 *)(__ptr + 0x16) = uVar3;
  }
  else if (iVar6 == 0x1e) {
    uVar10 = nv::message::get<nv::u32_id>(param_2,0x7d2,0xffffffff);
    __ptr[0x15] = uVar10;
    uVar4 = nv::message::get<nv::u32_id>(param_2,0x7d1,0);
    *(undefined2 *)(__ptr + 0x16) = uVar4;
    uVar3 = nv::message::get<nv::bool_id>(param_2,0x7d3,0);
    *(undefined1 *)((int)__ptr + 0x5a) = uVar3;
  }
  else if (iVar6 == 3) {
    uVar10 = nv::message::get<nv::u32_id>(param_2,2,0xffffffff);
    uVar10 = FUN_000215d0(param_1,uVar10);
    __ptr[0x15] = uVar10;
  }
  poVar11 = (ostream *)operator<<((ostream *)cout," valid:");
  poVar11 = (ostream *)operator<<(poVar11,(bool)(char)local_fc);
  poVar11 = (ostream *)operator<<(poVar11,"->");
  operator<<(poVar11,*(bool *)(__ptr + 3));
  if ((uVar8 & 0x40) != 0) {
    uVar10 = operator<<((ostream *)cout," ");
    FUN_00017f18(uVar10,__ptr + 6);
  }
  if (__ptr[5] != -1) {
    poVar11 = (ostream *)operator<<((ostream *)cout," masterID:");
    operator<<(poVar11,__ptr[5]);
  }
  if (ppuVar12 != (undefined4 **)0xffffffff) {
    poVar11 = (ostream *)operator<<((ostream *)cout," group:");
    operator<<(poVar11,(uint)ppuVar12);
  }
  if (__ptr[1] == 0x28) {
    poVar11 = (ostream *)operator<<((ostream *)cout," slaves:");
    operator<<(poVar11,'[');
    for (puVar24 = (uint *)__ptr[0x18]; puVar24 != (uint *)__ptr[0x19]; puVar24 = puVar24 + 1) {
      if ((uint *)__ptr[0x18] != puVar24) {
        operator<<(poVar11,", ");
      }
      operator<<(poVar11,*puVar24);
    }
    operator<<(poVar11,']');
  }
  if (__ptr[1] == 0x41) {
    uVar10 = operator<<((ostream *)cout," slave: ");
    if (__ptr[0x15] == 0) {
      string::string((string *)local_98,"-");
    }
    else {
      string::string((string *)local_98,(string *)(__ptr[0x15] + 0x38));
    }
    poVar11 = (ostream *)FUN_00017ef8(uVar10,local_98);
    poVar11 = (ostream *)operator<<(poVar11," hw: ");
    operator<<(poVar11,*(bool *)(__ptr + 0x16));
    string::freeptr();
  }
  iVar6 = FUN_00021dfc(__ptr);
  if ((iVar6 != 0) && (__ptr[1] == 0x3f || __ptr[1] == 1)) {
    poVar11 = (ostream *)operator<<((ostream *)cout," speed:");
    operator<<(poVar11,__ptr[0x1b]);
  }
  endl((ostream *)cout);
  if ((__ptr[1] != 0xc) && (__ptr[0xd] != iVar9 && iVar9 != -1)) {
    FUN_000222a4(__ptr,iVar9);
  }
  if (((char)local_fc != '\0') && (*(char *)(__ptr + 3) == '\0')) {
    if (((undefined4 *)__ptr[0x12] == (undefined4 *)0x0) ||
       (iVar6 = (*(code *)**(undefined4 **)__ptr[0x12])(), iVar6 != 0)) {
      if (__ptr[1] == 0x1e) {
        FUN_00031a8c(DAT_0005b5c8);
      }
    }
    else {
      FUN_000242d4(__ptr[0x12],1);
    }
  }
  if (__ptr[1] == 0x28) {
    FUN_00022660(param_1,__ptr);
  }
  else if (__ptr[5] == -1) {
    if (__ptr[1] == 3) {
      uVar10 = DAT_0005b5f8;
      local_120 = &local_108;
      local_11c = __ptr;
      uVar8 = FUN_00029784(&local_108);
      uVar15 = FUN_00029784(__ptr);
      if (uVar8 != uVar15) {
        local_118 = &local_108;
        if (((uVar15 | uVar8 ^ 1) & 0xff) != 0) {
          local_118 = __ptr;
        }
        puVar7 = (undefined4 *)MacAddr::empty();
        if ((puVar7 == (undefined4 *)0x0) && (iVar6 = local_118[0x15], iVar6 != 0)) {
          if (*(int *)(iVar6 + 4) == 0x1e) {
            local_114 = puVar7;
            local_114 = (undefined4 *)FUN_0003950c(DAT_0005b5c8,*(undefined4 *)(iVar6 + 0x54));
          }
          else {
            local_114 = (undefined4 *)0x0;
            if (*(int **)(iVar6 + 0x48) == (int *)0x0) goto LAB_000266fc;
            local_114 = puVar7;
            local_114 = (undefined4 *)(**(code **)(**(int **)(iVar6 + 0x48) + 4))();
          }
          iVar13 = DAT_0005b658;
          if ((local_114 != (undefined4 *)0x0) && (*(char *)(local_114 + 7) != '\0')) {
            local_98[0] = &local_118;
            local_98[2] = &local_11c;
            local_8c = &local_120;
            uVar4 = 0;
            local_98[1] = &local_114;
            local_88 = uVar10;
            if (*(char *)(local_114 + 0x1a) != '\0') {
              if (*(int *)(iVar6 + 4) != 0x1e) {
                uVar10 = *(undefined4 *)local_114[1];
                local_110 = (undefined4 *)0x0;
                local_10c = malloc(0xc);
                *local_10c = &PTR_LAB_00054550;
                local_10c[1] = &local_114;
                local_10c[2] = local_98;
                FUN_00041570(iVar13,uVar10,&local_110);
                FUN_0002acd0(&local_110);
                goto LAB_000266fc;
              }
              uVar4 = *(undefined2 *)(iVar6 + 0x58);
            }
            FUN_0002a704(local_98,uVar4);
          }
        }
      }
    }
  }
  else {
    puVar7 = (undefined4 *)FUN_000215d0(param_1);
    if ((puVar7 != (undefined4 *)0x0) &&
       (ppuVar12 = (undefined4 **)puVar7[1],
       ppuVar12 == (undefined4 **)0x28 || ppuVar12 == (undefined4 **)0x41)) {
      local_98[0] = (undefined4 **)*puVar7;
      local_98[2] = (undefined4 **)puVar7[2];
      local_8c = (undefined4 **)CONCAT22(local_8c._2_2_,*(undefined2 *)(puVar7 + 3));
      local_88 = puVar7[4];
      local_84 = puVar7[5];
      local_78 = puVar7[8];
      local_74 = puVar7[9];
      local_80 = puVar7[6];
      local_70 = puVar7[10];
      local_7c = (undefined2)puVar7[7];
      local_6c = puVar7[0xb];
      local_98[1] = ppuVar12;
      string::string(asStack_68,(string *)(puVar7 + 0xc));
      local_64 = puVar7[0xd];
      string::string(asStack_60,(string *)(puVar7 + 0xe));
      FUN_00022304(auStack_5c,puVar7 + 0xf);
      local_54 = puVar7[0x11];
      uStack_50 = puVar7[0x12];
      local_4c = *(undefined2 *)(puVar7 + 0x13);
      FUN_0001ffa4(auStack_48,puVar7 + 0x14);
      local_2c = puVar7[0x1b];
      if (puVar7[1] == 0x28) {
        FUN_00022660(param_1,puVar7);
      }
      else if (puVar7[1] == 0x41) {
        puVar7[0x1b] = __ptr[0x1b];
        puVar7[8] = __ptr[8];
        puVar7[0x15] = __ptr;
      }
      if (puVar7[0x12] != 0) {
        FUN_00025e48(puVar7[0x12],local_98);
      }
      FUN_000241a0(local_98);
    }
  }
LAB_000266fc:
  piVar23 = DAT_0005b5c8;
  if ((char)local_fc == '\0') {
    if ((*(char *)(__ptr + 3) == '\0') || ((uVar5 & 0x10000) != 0)) goto LAB_000267c4;
    uVar10 = operator<<((ostream *)cout,"BRIDGE: notifyNewPortDev ");
    poVar11 = (ostream *)FUN_00017ef8(uVar10,__ptr + 0xe);
    endl(poVar11);
    iVar6 = FUN_0002177c(DAT_0005b660,*__ptr);
    if ((iVar6 == 0) || (*(char *)(iVar6 + 0x88) == '\0')) {
      uVar10 = operator<<((ostream *)cout,"BH: notifyNewPortDev: ");
      poVar11 = (ostream *)FUN_00017ef8(uVar10,__ptr + 0xe);
      poVar11 = (ostream *)operator<<(poVar11," no port or disabled");
      endl(poVar11);
    }
    else {
      piVar21 = (int *)(piVar23[0x2b] & 0xfffffffc);
      piVar16 = piVar23 + 0x2b;
      while (piVar21 != (int *)0x0) {
        piVar30 = piVar21 + 1;
        piVar2 = piVar21;
        if (*(uint *)((int)piVar21 + piVar23[0x2f]) < *(uint *)(iVar6 + 0xa4)) {
          piVar2 = piVar16;
          piVar30 = piVar21 + 2;
        }
        piVar16 = piVar2;
        piVar21 = (int *)*piVar30;
      }
      if ((piVar23 + 0x2b != piVar16) &&
         (*(uint *)((int)piVar16 + piVar23[0x2f]) <= *(uint *)(iVar6 + 0xa4))) {
        iVar13 = piVar16[4];
        FUN_0001d894(iVar13,__ptr,iVar6);
        (**(code **)(*DAT_0005b5c8 + 0xac))();
        FUN_0003175c(iVar13);
        FUN_000242ac(DAT_0005b660,iVar6);
      }
    }
    if ((char)local_fc == '\0') goto LAB_000267c4;
  }
  if (((*(char *)(__ptr + 3) != '\0') && ((undefined4 *)__ptr[0x12] != (undefined4 *)0x0)) &&
     (iVar6 = (*(code *)**(undefined4 **)__ptr[0x12])(), iVar6 == 0)) {
    FUN_00025e48(__ptr[0x12],&local_108);
  }
LAB_000267c4:
  if ((__ptr[1] == 0x1e) && (*(char *)(__ptr + 3) != '\0')) {
    FUN_00031a8c(DAT_0005b5c8);
  }
  piVar23 = (int *)__ptr[0x12];
  if (((piVar23 != (int *)0x0) &&
      (iVar13 = FUN_00022588(__ptr + 0xf,&local_cc), iVar6 = DAT_0005b658, iVar13 == 0)) &&
     ((iVar13 = (**(code **)(*piVar23 + 8))(piVar23), iVar13 != 0 &&
      (iVar13 = (**(code **)(*piVar23 + 4))(piVar23), *(char *)(iVar13 + 0x68) != '\0')))) {
    local_114 = *(undefined4 **)(iVar6 + 0xb0);
    while (puVar7 = local_114, local_114 != (undefined4 *)(iVar6 + 0xacU)) {
      tree_iterator_base::incr();
      iVar13 = puVar7[4];
      if (((*(char *)(iVar13 + 0x48) == '\0') && (*(int *)(iVar13 + 0x4c) == 0)) &&
         (iVar26 = *(int *)(iVar13 + 0x14), iVar14 = (**(code **)(*piVar23 + 4))(piVar23),
         iVar26 == **(int **)(iVar14 + 4))) {
        FUN_0003acb8(iVar6,iVar13);
      }
    }
    local_110 = *(undefined4 **)(iVar6 + 0xb0);
    while ((undefined4 *)(iVar6 + 0xacU) != local_110) {
      iVar13 = local_110[4];
      if (((*(char *)(iVar13 + 0x48) == '\0') &&
          (iVar26 = *(int *)(iVar13 + 0x14), iVar14 = (**(code **)(*piVar23 + 4))(piVar23),
          iVar26 == **(int **)(iVar14 + 4))) && (*(int *)(iVar13 + 0x4c) == 0)) {
        iVar14 = FUN_000229e4(iVar13,piVar23);
        ppuVar12 = *(undefined4 ***)piVar23[1];
        iVar26 = FUN_0002c0f8(iVar13);
        if (iVar14 == 0) {
          if (iVar26 != 0) {
            local_98[0] = ppuVar12;
            iVar14 = FUN_0002c0bc(iVar13 + 0x30,local_98);
            uVar5 = (uint)(*(int *)(iVar13 + 0x34) != iVar14);
            uVar10 = 0;
            goto LAB_0002724c;
          }
        }
        else if (iVar26 == 0) {
          uVar5 = FUN_0003a9b4(piVar23,iVar13 + 0x20);
          uVar10 = 1;
LAB_0002724c:
          FUN_0004f1b8(piVar23,iVar13,uVar10,uVar5);
        }
        FUN_0003db48(iVar6,iVar13);
      }
      tree_iterator_base::incr();
    }
    FUN_00031b34(DAT_0005b5c8);
  }
  FUN_00024454(DAT_0005b660,__ptr,0);
  FUN_0004a5dc(DAT_0005b5fc,__ptr);
  if ((int *)__ptr[0x12] != (int *)0x0) {
    uVar10 = (**(code **)(*(int *)__ptr[0x12] + 4))();
    FUN_00033868(uVar10,0,__ptr);
  }
  if ((__ptr[1] != 0xc) && (iVar9 == -1 && __ptr[0xd] != iVar9)) {
    FUN_000222a4(__ptr,0xffffffff);
  }
  if ((__ptr[4] & 0x82) != 0) {
    local_98[0] = *(undefined4 ***)(param_1 + 0xb0);
    while ((undefined4 **)(param_1 + 0xac) != local_98[0]) {
      puVar7 = local_98[0][4];
      if ((__ptr != puVar7) &&
         (((puVar7[1] == 3 || (puVar7[1] == 0x41)) && (__ptr == (undefined4 *)puVar7[0x15])))) {
        puVar7[0x15] = 0;
      }
      tree_iterator_base::incr();
    }
    FUN_000222a4(__ptr,0xffffffff);
    FUN_000241a0(__ptr);
    free(__ptr);
    local_98[0] = local_140;
    tree_base::erase(param_1 + 0xa8,local_140,&LAB_000200f8);
  }
  FUN_000241a0(&local_108);
  string::freeptr();
  return;
}

