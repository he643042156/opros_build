// rea decompile_all
// name: FUN_00035998
// address: 0x35998
// body: available
// range: 0x35998-0x359bb inclusive
// range: 0x359c0-0x35e37 inclusive
// range: 0x35e3c-0x368b3 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x35ae4 to 0x33868 FUN_00033868 (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Ghidra Listing reports a terminal call at 0x35cb0 to 0x16a88 <EXTERNAL>::__assert_fail (external=false, thunk=true, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. This records Ghidra's FunctionManager flag, not an independent verification that the callee cannot return.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00035a7c */
/* WARNING: Restarted to delay deadcode elimination for space: register */

void FUN_00035998(int param_1,int param_2,undefined4 param_3)

{
  byte bVar1;
  byte bVar2;
  message *this;
  undefined4 uVar3;
  ostream *poVar4;
  void *pvVar5;
  ushort *puVar6;
  int iVar7;
  undefined4 *puVar8;
  char *pcVar9;
  undefined1 uVar10;
  uint uVar11;
  uint uVar12;
  int *piVar13;
  int *piVar14;
  code *pcVar15;
  int iVar16;
  code *pcVar17;
  int iVar18;
  uint uVar19;
  int iVar20;
  uint uVar21;
  bool bVar22;
  undefined8 uVar23;
  longlong lVar24;
  message amStack_5c [4];
  undefined4 local_58;
  undefined2 local_54;
  code *local_50;
  undefined4 local_4c;
  code *local_48;
  code *local_44;
  int local_40;
  int local_3c;
  int local_38;
  undefined1 local_34;
  int local_33;
  undefined2 local_2f;
  undefined1 local_2d;
  int local_2c;
  
  switch(param_3) {
  case 1:
    uVar3 = operator<<((ostream *)&DAT_0005b600,"\"");
    poVar4 = (ostream *)FUN_00017ef8(uVar3,*(int *)(param_1 + 0xe0) + 0x38);
    poVar4 = (ostream *)operator<<(poVar4,"\"");
    poVar4 = (ostream *)operator<<(poVar4," peer connected");
    endl(poVar4);
    *(undefined4 *)(param_1 + 0xe4) = 1;
    nv::message::message((message *)&local_58);
    nv::message::operator[]<nv::u32_id>(&local_48,&local_58,1);
    FUN_000314c0(&local_48,1);
    nv::message::operator[]<nv::u32_id>(&local_48,&local_58,2);
    FUN_000314c0(&local_48,2);
    uVar3 = *(undefined4 *)(param_1 + 0x120);
    nv::message::operator[]<nv::u32_id>(&local_48,&local_58,3);
    FUN_000314c0(&local_48,uVar3);
    FUN_000293a4(&local_50,*(int *)(param_1 + 0xe0) + 0x18);
    nv::message::operator[]<nv::raw_id>(&local_48,&local_58,4);
    nv::message::insert<nv::raw_id>(&local_48,local_44,&local_50);
    FUN_00019ad8(&local_50);
    FUN_0004a6b4(param_2,&local_58);
    this = (message *)&local_58;
    goto LAB_00035a98;
  case 2:
    nv::message::message(amStack_5c);
    puVar6 = *(ushort **)(param_2 + 0xb4);
    uVar12 = *(int *)(param_2 + 0xb8) - (int)puVar6;
    if ((((uVar12 < 2) || (uVar11 = (*puVar6 & 0xff) << 8 | (uint)(*puVar6 >> 8), 0x4000 < uVar11))
        || (uVar11 = uVar11 + 2, uVar12 < uVar11)) ||
       (uVar12 = nv::message::unflatten((uchar *)amStack_5c,(uint)(puVar6 + 1)), uVar12 == 0))
    goto switchD_00035e34_default;
    iVar7 = *(int *)(param_2 + 0xb4);
    FUN_00018768((int *)(param_2 + 0xb4),iVar7,iVar7 + uVar11);
    if (*(int *)(param_1 + 0xe4) == 1) {
      nv::message::operator[]<nv::u32_id>(&local_50,amStack_5c);
      iVar7 = nv::message::get<nv::u32_id>(local_50,local_4c);
      if (iVar7 == 1) {
        nv::message::get<nv::raw_id>(&local_48,amStack_5c,4);
        local_58 = 0;
        local_54 = 0;
        FUN_00021cc0(&local_58,&local_48);
        FUN_00019ad8(&local_48);
        uVar23 = nv::message::get<nv::u32_id>(amStack_5c,3);
        uVar12 = (uint)((ulonglong)uVar23 >> 0x20);
        if ((uint)uVar23 == *(uint *)(param_1 + 0x120)) {
          lVar24 = FUN_000293bc(*(int *)(param_1 + 0xe0) + 0x18,&local_58);
        }
        else if ((uint)uVar23 < *(uint *)(param_1 + 0x120)) {
          lVar24 = (ulonglong)uVar12 << 0x20;
        }
        else {
          lVar24 = CONCAT44(uVar12,1);
        }
        puVar8 = (undefined4 *)((ulonglong)lVar24 >> 0x20);
        bVar22 = (int)lVar24 == 0;
        iVar7 = param_1 + 0xe8;
        if (bVar22) {
          puVar8 = &local_58;
        }
        *(char *)(param_1 + 0xee) = (char)lVar24;
        if (!bVar22) {
          puVar8 = (undefined4 *)(*(int *)(param_1 + 0xe0) + 0x18);
        }
        FUN_0001baf8(iVar7,puVar8);
        uVar3 = operator<<((ostream *)&DAT_0005b600,"\"");
        poVar4 = (ostream *)FUN_00017ef8(uVar3,*(int *)(param_1 + 0xe0) + 0x38);
        poVar4 = (ostream *)operator<<(poVar4,"\"");
        poVar4 = (ostream *)operator<<(poVar4," peer becomes ");
        pcVar9 = "primary";
        if (*(char *)(param_1 + 0xee) == '\0') {
          pcVar9 = "secondary";
        }
        poVar4 = (ostream *)operator<<(poVar4,pcVar9);
        uVar3 = operator<<(poVar4," ");
        poVar4 = (ostream *)FUN_00017f18(uVar3,iVar7);
        endl(poVar4);
        iVar16 = *(int *)(*(int *)(param_1 + 0xdc) + 0x48);
        if (iVar16 != 0) {
          *(undefined4 *)(param_1 + 0xe4) = 2;
          FUN_00025cb4(iVar16);
          if (*(char *)(iVar16 + 0x70) != '\0') {
            *(undefined1 *)(iVar16 + 0x7a) = 0;
            local_48 = *(code **)(iVar16 + 0xf4);
            while ((code *)(iVar16 + 0xf0) != local_48) {
              iVar18 = *(int *)(local_48 + 0x10);
              *(undefined4 *)(iVar18 + 100) = 1;
              *(undefined4 *)(iVar18 + 0xe8) = 2;
              FUN_00018920(iVar18);
              FUN_000189b0(iVar18);
              tree_iterator_base::incr();
            }
          }
          iVar16 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)(param_1 + 0xe0));
          if (iVar16 == 0) {
                    /* WARNING: Subroutine does not return */
            __assert_fail("br","mlag/mlag.cpp",0x25d,"onHelloMsg");
          }
          FUN_000310e0(iVar16);
          FUN_0001baf8(iVar16 + 300,iVar7);
          FUN_0001bbf8(iVar16);
          FUN_000396d0(iVar16,*(byte *)(param_1 + 0xee) ^ 1);
          local_48 = FUN_0003233c;
          local_44 = (code *)param_1;
          FUN_00030944(iVar16,&local_48);
          FUN_000212c4(&local_48);
          pcVar17 = (code *)(DAT_0005b5f4 + 0xac);
          local_48 = *(code **)(DAT_0005b5f4 + 0xb0);
          while (pcVar17 != local_48) {
            FUN_00032720(param_1,*(undefined4 *)(local_48 + 0x10));
            tree_iterator_base::incr();
          }
          pcVar17 = (code *)(DAT_0005b5f8 + 0xf0);
          local_48 = *(code **)(DAT_0005b5f8 + 0xf4);
          local_44 = (code *)0xc;
          while (pcVar17 != local_48) {
            if (**(int **)(iVar16 + 4) == *(int *)(((int)local_48 - (int)local_44) + 0x20)) {
              FUN_00032140(param_1,(int)local_48 - (int)local_44,1,0);
            }
            tree_iterator_base::incr();
          }
          if (*(int *)(param_1 + 0xf0) != 0) {
            FUN_0001a22c(param_1 + 0xf4,*(int *)(param_1 + 0xf0) * 100);
            goto switchD_00035e34_caseD_6;
          }
        }
      }
      goto switchD_00035e34_default;
    }
    if (*(int *)(param_1 + 0xe4) != 2) goto switchD_00035e34_default;
    break;
  case 3:
    uVar3 = operator<<((ostream *)&DAT_0005b670,"\"");
    poVar4 = (ostream *)FUN_00017ef8(uVar3,*(int *)(param_1 + 0xe0) + 0x38);
    poVar4 = (ostream *)operator<<(poVar4,"\"");
    poVar4 = (ostream *)operator<<(poVar4," peer disconnected");
    endl(poVar4);
  case 0:
    FUN_00033868(*(undefined4 *)(param_1 + 0xd8),1,0);
    return;
  default:
    goto switchD_000359b8_default;
  }
  nv::message::operator[]<nv::u32_id>(&local_48,amStack_5c,1);
  uVar3 = nv::message::get<nv::u32_id>(local_48,local_44);
  switch(uVar3) {
  case 2:
    pcVar17 = (code *)nv::message::get<nv::u32_id>(amStack_5c,2);
    nv::message::get<nv::raw_id>(&local_48,amStack_5c,3);
    local_50 = (code *)0x0;
    local_4c = (uint)local_4c._2_2_ << 0x10;
    FUN_00021cc0(&local_50,&local_48);
    FUN_00019ad8(&local_48);
    uVar12 = nv::message::get<nv::bool_id>(amStack_5c,4);
    iVar7 = nv::message::get<nv::bool_id>(amStack_5c,5);
    iVar16 = nv::message::get<nv::u32_id>(amStack_5c,6);
    if (iVar16 == 0) {
      bVar1 = (*(byte *)(param_1 + 0xee) ^ 1) & 1;
    }
    else {
      bVar1 = 0;
    }
    if (bVar1 == 0) {
      for (piVar13 = *(int **)(param_1 + 0x128); *(int **)(param_1 + 300) != piVar13;
          piVar13 = piVar13 + 8) {
        if (pcVar17 == (code *)*piVar13) {
          if (iVar7 == 0) {
            bVar1 = *(byte *)((int)piVar13 + 0x1b);
            bVar2 = FUN_0001bb0c((int)piVar13 + 0x15,&local_50);
            *(undefined1 *)(piVar13 + 5) = 1;
            iVar7 = piVar13[7];
            FUN_0001baf8((int)piVar13 + 0x15,&local_50);
            *(char *)((int)piVar13 + 0x1b) = (char)uVar12;
            piVar13[7] = iVar16;
            if ((char)piVar13[2] == '\0') goto switchD_00035e34_default;
            bVar2 = bVar2 ^ 1;
            if (iVar16 != iVar7) {
              bVar2 = bVar2 | 1;
            }
            if (bVar2 != 0) {
              FUN_000325d8(param_1,piVar13);
            }
            if (uVar12 == bVar1) goto switchD_00035e34_default;
            iVar7 = piVar13[1];
            uVar10 = 0;
            if (*(char *)((int)piVar13 + 0x1b) != '\0') {
              uVar10 = *(undefined1 *)((int)piVar13 + 0xf);
            }
          }
          else {
            piVar13[5] = 0;
            piVar13[6] = 0;
            piVar13[7] = 0;
            if ((char)piVar13[2] == '\0') {
              FUN_00030820(param_1 + 0x128,piVar13,piVar13 + 8);
              goto switchD_00035e34_default;
            }
            FUN_000325d8(param_1,piVar13);
            iVar7 = piVar13[1];
            uVar10 = 0;
          }
          FUN_00031e60(param_1,iVar7,uVar10);
          goto switchD_00035e34_default;
        }
      }
      if (iVar7 == 0) {
        local_44 = (code *)0xffffffff;
        local_2f = 0;
        local_34 = 1;
        local_48 = pcVar17;
        local_40 = iVar7;
        local_3c = iVar7;
        local_38 = iVar7;
        local_33 = iVar7;
        FUN_0001baf8(&local_33,&local_50);
        local_2d = (char)uVar12;
        local_2c = iVar16;
        FUN_000305a8(param_1 + 0x128,&local_48);
      }
    }
    break;
  case 3:
    iVar7 = nv::message::get<nv::u32_id>(amStack_5c,2);
    uVar11 = 0;
    nv::message::get<nv::raw_id>(&local_48,amStack_5c,3);
    local_50 = (code *)0x0;
    local_4c = (uint)local_4c._2_2_ << 0x10;
    FUN_00021cc0(&local_50,&local_48);
    FUN_00019ad8(&local_48);
    iVar16 = nv::message::get<nv::u32_id>(amStack_5c,4);
    bVar1 = nv::message::get<nv::u32_id>(amStack_5c,5);
    uVar19 = (uint)bVar1;
    local_40 = **(int **)(param_1 + 0xe0);
    if (uVar19 < 9) {
      uVar11 = 0x164 >> uVar19;
    }
    local_48 = local_50;
    local_44 = (code *)CONCAT22(local_44._2_2_,(short)local_4c);
    if (uVar19 < 9) {
      uVar11 = uVar11 & 1;
    }
    local_3c = iVar16;
    pvVar5 = (void *)FUN_0002a980(DAT_0005b5f8,&local_48);
    if (uVar19 == 10) {
      uVar21 = (uint)(pvVar5 != (void *)0x0);
    }
    else {
      uVar21 = 0;
    }
    if (uVar21 == 0) {
      if (pvVar5 == (void *)0x0) {
        uVar21 = uVar11 & 1;
      }
      else {
        uVar21 = 0;
      }
      if (uVar21 == 0) {
        uVar11 = uVar11 & pvVar5 != (void *)0x0;
        if (uVar11 == 0) {
          if (pvVar5 != (void *)0x0) {
            bVar2 = *(byte *)((int)pvVar5 + 0x8c);
            if ((bVar2 & 8) != 0) {
              uVar11 = (bVar2 & 3) >> 1 ^ 1;
              if (uVar19 != 9) {
                uVar11 = 0;
              }
              if (uVar11 == 0) {
                if ((bVar1 & 0xfd) == 1) {
                  if (*(int *)((int)pvVar5 + 0x60) == **(int **)(param_1 + 0xdc)) {
                    if (*(char *)((int)pvVar5 + 0x8e) == '\x05') goto LAB_00036448;
LAB_00036458:
                    FUN_00032140(param_1,pvVar5,0);
                    *(undefined1 *)((int)pvVar5 + 0x8e) = 3;
                    uVar11 = uVar12;
                    goto LAB_000363d0;
                  }
                  if (*(char *)((int)pvVar5 + 0x8e) == '\x05') {
LAB_00036448:
                    iVar7 = FUN_0002a8e0(pvVar5);
                    if (iVar7 == 0) goto LAB_00036458;
                  }
                  else {
                    FUN_00032140(param_1,pvVar5,1,0);
                  }
                  *(undefined1 *)((int)pvVar5 + 0x8e) = 3;
                }
                else if (uVar19 == 7) {
                  *(byte *)((int)pvVar5 + 0x8e) = bVar1;
                  goto LAB_000363d0;
                }
              }
              else {
                bVar1 = *(byte *)((int)pvVar5 + 0x8d);
                *(byte *)((int)pvVar5 + 0x8d) = bVar1 | 2;
                if ((bVar1 & 1) != 0 || (bVar2 & 4) != 0) {
LAB_000363d0:
                  FUN_0002a0b8(DAT_0005b5f8,pvVar5,0);
                  if (uVar11 != 0) {
                    FUN_00029fb4(DAT_0005b5f8,pvVar5);
                  }
                }
              }
            }
          }
        }
        else {
          piVar13 = (int *)FUN_000215d0(DAT_0005b5f4,*(undefined4 *)((int)pvVar5 + 0x60));
          if (piVar13 != (int *)0x0) {
            if (*(char *)((int)pvVar5 + 0x8e) == '\0') {
              *(byte *)((int)pvVar5 + 0x8e) = bVar1;
              if ((uVar19 == 6) && ((*(byte *)((int)pvVar5 + 0x8c) & 0x42) == 0)) {
                *(byte *)((int)pvVar5 + 0x8c) = *(byte *)((int)pvVar5 + 0x8c) | 0x40;
                FUN_00029d7c(pvVar5);
                FUN_000242ac(DAT_0005b5f8,pvVar5);
              }
              break;
            }
            bVar2 = *(byte *)((int)pvVar5 + 0x8c);
            if ((bVar2 & 8) == 0) {
              uVar12 = 0;
              if (uVar19 != 5) goto LAB_00036248;
LAB_00036234:
              *(byte *)((int)pvVar5 + 0x8e) = bVar1;
              break;
            }
            uVar12 = uVar11;
            if (*(char *)((int)pvVar5 + 0x8e) != '\a') {
              uVar12 = (bVar2 & 7) >> 2;
            }
LAB_00036248:
            if (((bVar2 & 2) != 0) && (iVar16 = FUN_0002a8e0(pvVar5), iVar16 != 0)) {
              if (uVar19 != 6) break;
              goto LAB_00036234;
            }
            *(byte *)((int)pvVar5 + 0x8e) = bVar1;
            if (uVar19 == 6) {
              if ((*(byte *)((int)pvVar5 + 0x8c) & 0x4a) == 8) {
                *(byte *)((int)pvVar5 + 0x8c) = *(byte *)((int)pvVar5 + 0x8c) | 0x40;
                uVar12 = uVar11;
              }
            }
            if ((*(byte *)((int)pvVar5 + 0x8d) & 3) != 0) {
              *(byte *)((int)pvVar5 + 0x8d) = *(byte *)((int)pvVar5 + 0x8d) & 0xfc;
              uVar12 = uVar11;
            }
            if (iVar7 != 0) {
              for (piVar14 = *(int **)(param_1 + 0x128); *(int **)(param_1 + 300) != piVar14;
                  piVar14 = piVar14 + 8) {
                if (iVar7 == *piVar14) {
                  if (uVar19 == 8) {
                    bVar1 = 0;
                  }
                  else {
                    bVar1 = *(byte *)((int)piVar14 + 0xf) & 1;
                  }
                  if (bVar1 == 0) {
                    iVar16 = **(int **)(param_1 + 0xdc);
                  }
                  else {
                    iVar16 = piVar14[1];
                  }
                  if ((*(int *)((int)pvVar5 + 0x60) == iVar16) || (iVar16 == 0)) goto LAB_00036298;
                  if (iVar16 != **(int **)(param_1 + 0xdc)) {
                    iVar7 = 0;
                  }
                  goto LAB_00036374;
                }
              }
            }
            if ((piVar13 == *(int **)(param_1 + 0xdc)) ||
               (iVar16 = **(int **)(param_1 + 0xdc), iVar16 == 0)) {
LAB_00036298:
              if (uVar12 == 0) break;
            }
            else {
LAB_00036374:
              *(int *)((int)pvVar5 + 0x68) = iVar7;
              *(int *)((int)pvVar5 + 0x60) = iVar16;
              *(int *)((int)pvVar5 + 0x5c) = iVar16;
            }
            *(byte *)((int)pvVar5 + 0x8c) = *(byte *)((int)pvVar5 + 0x8c) & 0x7d;
            FUN_00029d7c(pvVar5);
            FUN_000242ac(DAT_0005b5f8,pvVar5);
            uVar12 = FUN_0002a010(DAT_0005b5f8,pvVar5);
            *(byte *)((int)pvVar5 + 0x8c) =
                 *(byte *)((int)pvVar5 + 0x8c) & 0xfb | (byte)(((uVar12 ^ 1) & 1) << 2);
            goto LAB_000361fc;
          }
        }
      }
      else {
        for (piVar13 = *(int **)(param_1 + 0x128);
            (*(int **)(param_1 + 300) != piVar13 && (iVar7 != *piVar13)); piVar13 = piVar13 + 8) {
        }
        if (uVar19 == 6 || *(int **)(param_1 + 300) == piVar13) {
LAB_00036168:
          iVar18 = **(int **)(param_1 + 0xdc);
        }
        else {
          iVar18 = piVar13[1];
          iVar16 = FUN_000215d0(DAT_0005b5f4,iVar18);
          if ((iVar16 == 0) || (iVar16 = FUN_00021dfc(), iVar16 == 0)) goto LAB_00036168;
          iVar7 = 0;
        }
        pvVar5 = malloc(0x90);
        FUN_00022a14();
        FUN_0001baf8((int)pvVar5 + 0x18,&local_48);
        *(int *)((int)pvVar5 + 0x20) = local_40;
        *(int *)((int)pvVar5 + 0x24) = local_3c;
        *(byte *)((int)pvVar5 + 0x8e) = bVar1;
        *(int *)((int)pvVar5 + 0x60) = iVar18;
        *(int *)((int)pvVar5 + 0x5c) = iVar18;
        *(byte *)((int)pvVar5 + 0x8c) = *(byte *)((int)pvVar5 + 0x8c) & 0x37 | 0x48;
        *(int *)((int)pvVar5 + 0x68) = iVar7;
        FUN_00029d7c(pvVar5);
        uVar12 = FUN_0002a010(DAT_0005b5f8,pvVar5);
        iVar7 = DAT_0005b5f8;
        *(byte *)((int)pvVar5 + 0x8c) =
             *(byte *)((int)pvVar5 + 0x8c) & 0xfb | (byte)(((uVar12 ^ 1) & 1) << 2);
        FUN_00029f8c(iVar7,pvVar5,0);
LAB_000361fc:
        FUN_00032140(param_1,pvVar5,uVar12,1);
      }
    }
    else {
      if ((*(char *)((int)pvVar5 + 0x8e) != '\n') && (*(uint *)(param_1 + 0x124) < 8)) {
        *(void **)(param_1 + 0x118) = pvVar5;
        FUN_0001a22c(param_1 + 0x10c,100);
      }
      *(int *)(param_1 + 0x124) = *(int *)(param_1 + 0x124) + 1;
      *(undefined1 *)((int)pvVar5 + 0x8e) = 10;
      FUN_0001a22c(param_1 + 0x100,*(int *)(param_1 + 0x124) * 100 + 500);
    }
    break;
  case 4:
    iVar7 = nv::message::get<nv::u32_id>(amStack_5c,2,0);
    nv::message::get<nv::bool_id>(amStack_5c,4,0);
    nv::message::get<nv::raw_id>(&local_48,amStack_5c,3);
    iVar16 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)(param_1 + 0xe0));
    if ((iVar16 != 0) && (iVar18 = *(int *)(*(int *)(param_1 + 0xdc) + 0x48), iVar18 != 0)) {
      if (iVar7 == 0) {
        iVar7 = (int)local_44 - (int)local_48;
LAB_000365a8:
        FUN_0001c690(iVar16,iVar18,local_48,iVar7);
      }
      else {
        local_50 = *(code **)(iVar16 + 0x118);
        while ((code *)(iVar16 + 0x114) != local_50) {
          iVar18 = *(int *)(local_50 + 0xc);
          if ((*(int *)(*(int *)(iVar18 + 4) + 4) == 0x28) &&
             (iVar7 == *(int *)(*(int *)(iVar18 + 4) + 0x68))) {
            iVar7 = FUN_00021dfc();
            if ((iVar7 != 0) || (iVar18 = *(int *)(*(int *)(param_1 + 0xdc) + 0x48), iVar18 != 0)) {
              iVar7 = (int)local_44 - (int)local_48;
              goto LAB_000365a8;
            }
            break;
          }
          tree_iterator_base::incr();
        }
      }
    }
    goto LAB_0003657c;
  case 5:
    iVar7 = nv::message::get<nv::u32_id>(amStack_5c,2,0);
    nv::message::get<nv::u32_id>(amStack_5c,3,0);
    nv::message::get<nv::raw_id>(&local_48,amStack_5c,4);
    iVar16 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)(param_1 + 0xe0));
    if (iVar16 != 0) {
      local_50 = *(code **)(iVar16 + 0x118);
      while ((code *)(iVar16 + 0x114) != local_50) {
        if ((*(int *)(*(int *)(*(int *)(local_50 + 0xc) + 4) + 4) == 0x28) &&
           (iVar7 == *(int *)(*(int *)(*(int *)(local_50 + 0xc) + 4) + 0x68))) {
          FUN_00042468(DAT_0005b66c,local_48,(int)local_44 - (int)local_48,
                       *(undefined4 *)(*(int *)(param_1 + 0xe0) + 0x34));
          break;
        }
        tree_iterator_base::incr();
      }
    }
LAB_0003657c:
    FUN_00019ad8(&local_48);
    break;
  case 6:
switchD_00035e34_caseD_6:
    *(undefined4 *)(param_1 + 0x11c) = 0;
    break;
  case 7:
    iVar7 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)(param_1 + 0xe0));
    if (iVar7 != 0) {
      iVar18 = *(int *)(iVar7 + 0x21c);
      iVar16 = *(int *)(*(int *)(param_1 + 0xdc) + 0x48);
      nv::message::get<nv::u32_array_id>(&local_48,amStack_5c,2);
      pcVar17 = local_44;
      for (pcVar15 = local_48; pcVar15 != pcVar17; pcVar15 = pcVar15 + 4) {
        local_50 = *(code **)(iVar16 + 0xf4);
        while ((code *)(iVar16 + 0xf0) != local_50) {
          if (*(int *)pcVar15 == *(int *)(*(int *)(*(int *)(local_50 + 0x10) + 0x108) + 0x10)) {
            FUN_0001a810();
          }
          tree_iterator_base::incr();
        }
      }
      FUN_0001a500(&local_48);
      local_48 = *(code **)(iVar7 + 0x118);
      while ((code *)(iVar7 + 0x114) != local_48) {
        FUN_0001acf4(*(int *)(local_48 + 0xc));
        tree_iterator_base::incr();
      }
      if ((iVar18 == 0) && (*(int *)(iVar7 + 0x21c) != 0)) {
        FUN_0002296c(iVar7 + 0x21c);
      }
    }
    break;
  case 8:
    iVar7 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)(param_1 + 0xe0));
    if ((iVar7 != 0) && (iVar16 = nv::message::get<nv::u32_id>(amStack_5c,2,0), iVar16 != 0)) {
      nv::message::get<nv::raw_id>(&local_48,amStack_5c,3);
      local_50 = *(code **)(iVar7 + 0x118);
      while ((code *)(iVar7 + 0x114) != local_50) {
        iVar18 = *(int *)(local_50 + 0xc);
        if ((*(int *)(*(int *)(iVar18 + 4) + 4) == 0x28) &&
           (iVar16 == *(int *)(*(int *)(iVar18 + 4) + 0x68))) {
          iVar20 = *(int *)(iVar18 + 8);
          bVar1 = FUN_0004a928(iVar18,1);
          bVar1 = bVar1 ^ 1;
          if (iVar20 == 0) {
            bVar1 = bVar1 | 1;
          }
          if (bVar1 == 0) {
            FUN_000471a8(iVar20,local_48,(int)local_44 - (int)local_48);
            break;
          }
        }
        tree_iterator_base::incr();
      }
      goto LAB_0003657c;
    }
  }
switchD_00035e34_default:
  this = amStack_5c;
LAB_00035a98:
  nv::message::~message(this);
switchD_000359b8_default:
  return;
}

