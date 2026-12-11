// rea decompile_all
// name: FUN_000339b8
// address: 0x339b8
// body: available
// range: 0x339b8-0x34373 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_000339b8(int param_1,byte *param_2,undefined4 param_3)

{
  uint uVar1;
  uint uVar2;
  int *piVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  uint uVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  int local_144 [4];
  undefined2 local_134;
  undefined1 local_132;
  int local_130 [4];
  undefined2 local_120;
  undefined1 local_11e;
  undefined2 local_11c;
  undefined1 local_11a;
  undefined4 local_118;
  undefined4 local_114;
  int local_110;
  int local_10c;
  undefined2 local_108;
  byte local_106;
  undefined4 local_105;
  undefined2 local_101;
  undefined4 local_ff;
  undefined2 local_fb;
  undefined4 local_f8;
  int local_f4;
  int local_f0;
  int local_ec;
  undefined4 local_e8;
  undefined4 local_e4;
  int local_e0;
  string asStack_dc [4];
  int local_d8;
  int local_d4;
  byte local_d0;
  int local_cc;
  int local_c8;
  undefined4 uStack_c4;
  undefined4 uStack_c0;
  undefined4 local_bc;
  int local_b8;
  byte local_b4;
  undefined1 auStack_b0 [8];
  undefined2 local_a8;
  byte local_a6;
  string asStack_a4 [4];
  string asStack_a0 [4];
  string asStack_9c [4];
  string asStack_98 [4];
  int local_94;
  undefined2 local_90;
  byte local_8e;
  string asStack_8c [4];
  string asStack_88 [4];
  string asStack_84 [4];
  string asStack_80 [4];
  undefined2 local_7c;
  byte local_7a;
  int local_78;
  undefined4 local_74;
  int local_70;
  int local_6c;
  int local_68;
  int local_64;
  int local_60;
  int local_5c;
  int local_58;
  int local_54;
  int local_50;
  int local_4c;
  undefined4 local_48;
  int local_44;
  undefined4 local_40;
  int local_3c;
  int local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined1 local_2c;
  
  local_11a = *(undefined1 *)(param_1 + 0x1e);
  local_11c = *(undefined2 *)(param_1 + 0x1c);
  local_118 = *(undefined4 *)(param_1 + 0x20);
  local_106 = *(byte *)(param_1 + 0x32);
  local_105 = *(undefined4 *)(param_1 + 0x33);
  local_101 = *(undefined2 *)(param_1 + 0x37);
  local_ff = *(undefined4 *)(param_1 + 0x39);
  local_fb = *(undefined2 *)(param_1 + 0x3d);
  local_f8 = *(undefined4 *)(param_1 + 0x40);
  local_10c = *(int *)(param_1 + 0x2c);
  local_f4 = *(int *)(param_1 + 0x44);
  local_114 = *(undefined4 *)(param_1 + 0x24);
  local_110 = *(int *)(param_1 + 0x28);
  local_108 = *(undefined2 *)(param_1 + 0x30);
  local_f0 = *(int *)(param_1 + 0x48);
  local_ec = *(int *)(param_1 + 0x4c);
  local_e8 = *(undefined4 *)(param_1 + 0x50);
  local_e4 = *(undefined4 *)(param_1 + 0x54);
  local_e0 = *(int *)(param_1 + 0x58);
  string::string(asStack_dc,(string *)(param_1 + 0x5c));
  local_d8 = *(int *)(param_1 + 0x60);
  local_d4 = *(int *)(param_1 + 100);
  local_d0 = *(byte *)(param_1 + 0x68);
  local_cc = *(int *)(param_1 + 0x6c);
  local_c8 = *(int *)(param_1 + 0x70);
  uStack_c4 = *(undefined4 *)(param_1 + 0x74);
  uStack_c0 = *(undefined4 *)(param_1 + 0x78);
  local_bc = *(undefined4 *)(param_1 + 0x7c);
  local_b8 = *(int *)(param_1 + 0x80);
  local_b4 = *(byte *)(param_1 + 0x84);
  FUN_00021360(auStack_b0,param_1 + 0x88);
  local_a6 = *(byte *)(param_1 + 0x92);
  local_a8 = *(undefined2 *)(param_1 + 0x90);
  string::string(asStack_a4,(string *)(param_1 + 0x94));
  string::string(asStack_a0,(string *)(param_1 + 0x98));
  string::string(asStack_9c,(string *)(param_1 + 0x9c));
  string::string(asStack_98,(string *)(param_1 + 0xa0));
  local_94 = *(int *)(param_1 + 0xa4);
  local_8e = *(byte *)(param_1 + 0xaa);
  local_90 = *(undefined2 *)(param_1 + 0xa8);
  string::string(asStack_8c,(string *)(param_1 + 0xac));
  string::string(asStack_88,(string *)(param_1 + 0xb0));
  string::string(asStack_84,(string *)(param_1 + 0xb4));
  string::string(asStack_80,(string *)(param_1 + 0xb8));
  local_7a = *(byte *)(param_1 + 0xbe);
  local_7c = *(undefined2 *)(param_1 + 0xbc);
  local_78 = *(int *)(param_1 + 0xc0);
  local_74 = *(undefined4 *)(param_1 + 0xc4);
  local_70 = *(int *)(param_1 + 200);
  local_6c = *(int *)(param_1 + 0xcc);
  local_68 = *(int *)(param_1 + 0xd0);
  local_64 = *(int *)(param_1 + 0xd4);
  local_60 = *(int *)(param_1 + 0xd8);
  local_5c = *(int *)(param_1 + 0xdc);
  local_58 = *(int *)(param_1 + 0xe0);
  local_54 = *(int *)(param_1 + 0xe4);
  local_50 = *(int *)(param_1 + 0xe8);
  local_4c = *(int *)(param_1 + 0xec);
  local_48 = *(undefined4 *)(param_1 + 0xf0);
  local_3c = *(int *)(param_1 + 0xfc);
  local_38 = *(int *)(param_1 + 0x100);
  local_34 = *(undefined4 *)(param_1 + 0x104);
  local_30 = *(undefined4 *)(param_1 + 0x108);
  local_44 = *(int *)(param_1 + 0xf4);
  local_2c = *(undefined1 *)(param_1 + 0x10c);
  local_40 = *(undefined4 *)(param_1 + 0xf8);
  if ((char)local_11c == '\0') {
    FUN_0001e858(param_1 + 0x1c,param_2);
    FUN_0001bc30(param_1,0,1);
    if (*(char *)(param_1 + 0x1c) != '\0') {
      FUN_0001e150(param_1);
      FUN_0001c328(param_1);
    }
    if (*(int *)(param_1 + 0xfc) != -1) {
      uVar4 = 2;
LAB_00033d48:
      FUN_00033194(param_1,uVar4);
    }
  }
  else {
    uVar7 = (uint)*param_2;
    if (uVar7 == 0) {
      FUN_0001e4d0(param_1);
      FUN_0001e858(param_1 + 0x1c,param_2);
      FUN_0001bc30(param_1,0,1);
      goto LAB_00033c40;
    }
    if ((((*(int *)(param_2 + 0xc) == local_110) && (param_2[0x15] == local_108._1_1_)) &&
        (param_2[0x16] == local_106)) &&
       (((param_2[0x4c] == local_d0 && (*(int *)(param_2 + 100) == local_b8)) &&
        (param_2[0x68] == local_b4)))) {
      FUN_00021360(local_130,auStack_b0);
      uVar1 = FUN_000213a8(param_2 + 0x6c,local_130);
      if (uVar1 == 0) {
        uVar2 = uVar7;
      }
      else if (((*(int *)(param_2 + 0x88) == local_94) && (param_2[0x75] == local_a8._1_1_)) &&
              (param_2[0x76] == local_a6)) {
        uVar2 = FUN_0001bae4(param_2 + 0x78,asStack_a4);
        if ((uVar2 == 0) && (uVar2 = FUN_0001bae4(param_2 + 0x7c,asStack_a0), uVar2 == 0)) {
          if ((param_2[0x8c] != (byte)local_90) ||
             ((param_2[0x8d] != local_90._1_1_ || (param_2[0x8e] != local_8e)))) goto LAB_00033cf0;
          uVar2 = FUN_0001bae4(param_2 + 0x90,asStack_8c);
          if ((uVar2 == 0) && (uVar2 = FUN_0001bae4(param_2 + 0x94,asStack_88), uVar2 == 0)) {
            if ((((param_2[0xa0] != (byte)local_7c) || (param_2[0xa1] != local_7c._1_1_)) ||
                (param_2[0xa2] != local_7a)) ||
               (((param_2[0xdd] != local_40._1_1_ || (param_2[0xde] != local_40._2_1_)) ||
                (param_2[0xdf] != local_40._3_1_)))) goto LAB_00033cf0;
            uVar2 = (uint)(*(int *)(param_2 + 0xd8) != local_44);
          }
        }
      }
      else {
LAB_00033cf0:
        uVar2 = uVar1;
      }
      FUN_0001a53c(local_130);
      if (uVar2 == 0) {
        if (*(int *)(param_2 + 0x3c) != local_e0) {
          (**(code **)(*(int *)(param_1 + 0xc) + 0x24))(param_1 + 0xc);
          puVar9 = *(undefined4 **)(param_1 + 0x18);
          for (puVar8 = *(undefined4 **)(param_1 + 0x14); puVar9 != puVar8; puVar8 = puVar8 + 2) {
            (**(code **)(*(int *)*puVar8 + 0x24))((int *)*puVar8,*(undefined4 *)(param_2 + 0x3c));
          }
        }
        if (((param_2[0x16] != 0) &&
            ((*(int *)(param_2 + 0xa4) == local_78 ||
             (FUN_0002b7fc(param_1 + 0xc,0), param_2[0x16] != 0)))) &&
           (((param_2[0xa8] != (byte)local_74 ||
             ((((*(int *)(param_2 + 0xac) != local_70 || (*(int *)(param_2 + 0xb0) != local_6c)) ||
               (*(int *)(param_2 + 0xb4) != local_68)) ||
              ((*(int *)(param_2 + 0xb8) != local_64 || (*(int *)(param_2 + 0xbc) != local_60))))))
            || ((((*(int *)(param_2 + 0xc0) != local_5c ||
                  ((*(int *)(param_2 + 0xc4) != local_58 || (*(int *)(param_2 + 200) != local_54))))
                 || (*(int *)(param_2 + 0xcc) != local_50)) ||
                ((*(int *)(param_2 + 0xd0) != local_4c || (param_2[0xd4] != (byte)local_48)))))))) {
          FUN_0002bd00(param_1 + 0xc,param_2 + 0xa8);
        }
        if (param_2[0x4c] != 0) {
          iVar6 = *(int *)(param_2 + 0x50);
          if ((iVar6 == local_cc) && (*(int *)(param_2 + 0x54) == local_c8)) {
LAB_00034040:
            if (param_2[0x60] != (byte)local_bc) {
LAB_00034050:
              (**(code **)(*(int *)(param_1 + 0xc) + 0x2c))(param_1 + 0xc,0,param_2 + 0x50);
              puVar8 = *(undefined4 **)(param_1 + 0x18);
              for (puVar9 = *(undefined4 **)(param_1 + 0x14); puVar8 != puVar9; puVar9 = puVar9 + 2)
              {
                (**(code **)(*(int *)*puVar9 + 0x2c))((int *)*puVar9,0,param_2 + 0x50);
              }
            }
          }
          else {
            *(int *)(param_1 + 0x6c) = iVar6;
            local_144[0] = local_cc;
            local_144[1] = 0;
            if (*(int *)(param_2 + 0x54) == 1) {
              iVar6 = 0x1000;
            }
            local_144[2] = 0;
            local_130[1] = 0;
            local_144[3] = 0;
            local_134 = 1;
            local_132 = 0;
            local_130[2] = 0;
            local_130[3] = 0;
            local_120 = 1;
            local_11e = 0;
            local_130[0] = iVar6;
            FUN_000453b4(DAT_0005b658,param_1,local_144,local_130);
            FUN_0003d944(param_1);
            if (param_2[0x4c] != 0) {
              if (*(int *)(param_2 + 0x54) == local_c8) goto LAB_00034040;
              goto LAB_00034050;
            }
          }
        }
        if ((byte)local_40 != param_2[0xdc]) {
          *(byte *)(param_1 + 0xf8) = param_2[0xdc];
          local_130[0] = *(int *)(param_1 + 0x118);
          while (param_1 + 0x114 != local_130[0]) {
            FUN_00025148(*(undefined4 *)(local_130[0] + 0xc));
            tree_iterator_base::incr();
          }
        }
        iVar6 = FUN_0001bae4(param_2 + 0x40,asStack_dc);
        if ((iVar6 == 0) && (iVar6 = 0, *(int *)(param_2 + 0x44) != local_d8)) {
          iVar6 = 1;
        }
        uVar1 = 0;
        if (*(int *)(param_2 + 0x10) != local_10c) {
          piVar3 = (int *)FUN_0001c670(param_1);
          *(byte *)(*piVar3 + 0x30) =
               (byte)((uint)*(undefined4 *)(param_2 + 0x10) >> 8) & 0xf0 |
               *(byte *)(*piVar3 + 0x30) & 0xf;
          iVar5 = *(int *)(param_1 + 0x178);
          *(undefined4 *)(iVar5 + 0x14) = *(undefined4 *)(param_2 + 0x10);
          AMap::changed(DAT_0005b650,SUB41(iVar5,0));
          uVar1 = uVar7;
        }
        uVar7 = (uint)(*(int *)(param_2 + 0x2c) != local_f0 || *(int *)(param_2 + 0x28) != local_f4)
        ;
        if (*(int *)(param_2 + 0x30) != local_ec) {
          uVar7 = 1;
        }
        if (*(int *)(param_2 + 0x48) != local_d4) {
          uVar7 = 1;
        }
        FUN_0001e858(param_1 + 0x1c,param_2);
        uVar1 = uVar1 | uVar7;
        if ((param_2[0x14] != (byte)local_108) ||
           (iVar5 = FUN_0001bb0c(param_2 + 0x17,&local_105), iVar5 == 0)) {
          uVar7 = FUN_0001bc30(param_1,0,1);
          uVar1 = uVar1 | uVar7 & 0xff;
        }
        if (iVar6 == 0) {
          if (uVar1 != 0) {
            FUN_0001c2e8(param_1);
          }
        }
        else {
          FUN_0001e0f8(param_1);
        }
        iVar6 = *(int *)(param_2 + 0xe0);
        if (iVar6 == local_3c) {
          if (*(int *)(param_2 + 0xe4) == local_38) {
            iVar6 = *(int *)(param_1 + 0x13c);
            if (iVar6 != 0) {
              if ((*(int *)(iVar6 + 0xe4) == 2) &&
                 (iVar5 = *(int *)(param_2 + 0xe8), iVar5 != *(int *)(iVar6 + 0xf0))) {
                *(int *)(iVar6 + 0xf0) = iVar5;
                if (iVar5 == 0) {
                  FUN_0002296c(iVar6 + 0xf4);
                  *(undefined4 *)(iVar6 + 0x11c) = 0;
                }
                else {
                  FUN_0001a22c(iVar6 + 0xf4,iVar5 * 100);
                  *(undefined4 *)(iVar6 + 0x11c) = 0;
                }
              }
              goto LAB_00033c40;
            }
            uVar4 = 2;
          }
          else {
            if (iVar6 == -1) goto LAB_00033c40;
            uVar4 = 1;
          }
          FUN_00033194(param_1,uVar4);
          goto LAB_00033c40;
        }
        if (local_3c == -1) {
          puVar8 = (undefined4 *)0x0;
        }
        else {
          puVar8 = (undefined4 *)FUN_000215d0(DAT_0005b5f4);
        }
        FUN_00033194(param_1,iVar6 != -1);
        if (puVar8 != (undefined4 *)0x0) {
          FUN_000313a0(param_1,*puVar8);
          if (((((undefined4 *)puVar8[0x12] != (undefined4 *)0x0) &&
               (iVar6 = (*(code *)**(undefined4 **)puVar8[0x12])(), iVar6 == 0)) &&
              (iVar6 = puVar8[0x12], param_1 == *(int *)(iVar6 + 0xa8))) &&
             (*(char *)(iVar6 + 0x7a) != '\0')) {
            *(undefined1 *)(iVar6 + 0x78) = 0;
            *(undefined1 *)(iVar6 + 0x7a) = 0;
            if (*(char *)(iVar6 + 0x70) != '\0') {
              FUN_0001b820(iVar6);
              FUN_00019590(iVar6);
              FUN_0001c328(*(undefined4 *)(iVar6 + 0xa8));
            }
          }
        }
        goto LAB_00033c00;
      }
    }
    FUN_0001e4d0(param_1);
    FUN_0001e858(param_1 + 0x1c,param_2);
    FUN_0001bc30(param_1,0,1);
    FUN_0001e150(param_1);
    FUN_0001c328(param_1);
    if (*(int *)(param_1 + 0xfc) != -1) {
      uVar4 = 1;
      goto LAB_00033d48;
    }
  }
LAB_00033c00:
  FUN_00031400(param_1,local_3c);
LAB_00033c40:
  FUN_0003195c(param_1,param_3);
  FUN_00031698(&local_11c);
  return;
}

