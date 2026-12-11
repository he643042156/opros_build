// rea decompile_all
// name: mtk_netlink_rx
// address: 0x14d24
// body: available
// range: 0x14d24-0x1529f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 5a8093a8075596b0f4069a6ceaf2125ed4f9657a7bccbdbf255153b43c8786a2
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x14e68 to 0x1c014 <EXTERNAL>::rtnl_unlock (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Ghidra Listing reports a terminal call at 0x14efc to 0x1c15c <EXTERNAL>::mutex_unlock (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Relocatable MIPS ELF: Ghidra assigns each allocated section an analysis address and applies the object's relocations there. Returned addresses are analysis coordinates, not the addresses a kernel or linker would choose at load time.; Undefined symbols (for example kernel exports used by a module) are placed in Ghidra's EXTERNAL block; their definitions are outside this artifact. inspect_native_load_image reports each relocation with Ghidra's status; HI16 entries report PARTIAL because Ghidra applies them together with their paired LO16.; Soft-float o32: Ghidra's MIPS32 compiler specifications model hard-float o32 only. After analysis REA installs a program-specific `__rea_soft_float` prototype, derived from the default o32 model without its floating-point registers and rules, and assigns it to every function, external function and function-pointer definition whose declared types use float or double, so those values keep their types and use integer registers and stack slots.; Soft-float prototype outcome: 0 functions and 0 function-pointer definitions use __rea_soft_float.; Ghidra analysis was seeded before auto-analysis from /home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/rea/seeds/switch_mmips.tsv (sha256 df741dbca76ff35a23b84bb487a6dd71f80a8650a5eb1332e532df1c4369de7e: 15 function, 0 code, 0 label entries). Seeded functions, code and names are caller assertions, not Ghidra discoveries.; Seed outcome: 15 functions created, 0 already present, 0 failed; 0 code seeds decoded, 0 failed; 0 labels applied, 0 failed; 0 seeds outside initialized memory.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table
// limitations_truncated: true; decompile-index.json keeps the complete list
// pseudocode: provider-specific; not original source


void mtk_netlink_rx(int param_1)

{
  ushort uVar1;
  ushort uVar2;
  int iVar3;
  int *piVar4;
  code *pcVar5;
  int iVar6;
  uint *puVar7;
  uint uVar8;
  uint uVar9;
  int *piVar10;
  uint uVar11;
  uint uVar12;
  uint uVar13;
  int *piVar14;
  undefined **ppuVar15;
  undefined **ppuVar16;
  int iVar17;
  undefined *puVar18;
  ushort *puVar19;
  undefined *puVar20;
  int unaff_gp;
  int local_50;
  int local_4c;
  int local_48;
  int local_44;
  int local_40;
  int local_3c;
  int local_38;
  int local_34;
  int local_30;
  char *local_2c;
  
  piVar14 = *(int **)(param_1 + 0xac);
  if (*piVar14 - 0x10U < 0xc) {
    return;
  }
  puVar18 = (undefined *)piVar14[4];
  if (*(ushort *)(piVar14 + 1) < 0x600) {
    mutex_lock(&DAT_0001995c);
    uVar1 = *(ushort *)(piVar14 + 1);
  }
  else {
    rtnl_lock();
    uVar1 = *(ushort *)(piVar14 + 1);
  }
  uVar2 = uVar1 >> 8;
  if (uVar2 == 5) {
    iVar3 = dev_get_by_index(&init_net,piVar14[5]);
    if (iVar3 == 0) {
LAB_00014f88:
      uVar8 = (uint)*(ushort *)(piVar14 + 1);
LAB_00014f8c:
      if (uVar8 >> 8 < 6) goto LAB_00014ecc;
      goto LAB_00014e48;
    }
    if (*(int *)(iVar3 + 0x138) << 6 < 0) {
      local_50 = 0;
      local_4c = 0;
      iVar17 = *piVar14 + -0x1c;
      local_48 = 0;
      local_44 = 0;
      local_40 = 0;
      local_3c = 0;
      local_38 = 0;
      local_34 = 0;
      if (3 < iVar17) {
        puVar19 = (ushort *)(piVar14 + 7);
        do {
          uVar1 = *puVar19;
          while( true ) {
            uVar8 = (uint)uVar1;
            if ((uVar8 < 4) || (iVar17 < (int)uVar8)) goto LAB_00015170;
            if (puVar19[1] != 1) break;
            nla_memcpy(&local_50,puVar19,0x20);
            uVar8 = *puVar19 + 3 & 0xfffffffc;
            iVar17 = iVar17 - uVar8;
            puVar19 = (ushort *)((int)puVar19 + uVar8);
            if (iVar17 < 4) goto LAB_00015170;
            uVar1 = *puVar19;
          }
          uVar8 = uVar8 + 3 & 0xfffffffc;
          iVar17 = iVar17 - uVar8;
          puVar19 = (ushort *)((int)puVar19 + uVar8);
        } while (3 < iVar17);
      }
LAB_00015170:
      puVar7 = (uint *)(*(int *)(iVar3 + 0x2e0) +
                       *(int *)(&__per_cpu_offset + *(int *)(unaff_gp + 0xc) * 4));
      puVar7[8] = puVar7[8] + 1;
      SYNC(0);
      uVar11 = *puVar7;
      uVar8 = uVar11 + local_50;
      uVar13 = puVar7[2];
      *puVar7 = uVar8;
      uVar12 = puVar7[4];
      uVar9 = puVar7[6];
      puVar7[1] = (uint)(uVar8 < uVar11) + puVar7[1] + local_4c;
      uVar8 = uVar13 + local_48;
      puVar7[2] = uVar8;
      puVar7[3] = (uint)(uVar8 < uVar13) + puVar7[3] + local_44;
      uVar8 = uVar12 + local_40;
      puVar7[4] = uVar8;
      puVar7[5] = (uint)(uVar8 < uVar12) + puVar7[5] + local_3c;
      uVar8 = uVar9 + local_38;
      puVar7[6] = uVar8;
      puVar7[7] = (uint)(uVar8 < uVar9) + puVar7[7] + local_34;
      SYNC(0);
      puVar7[8] = puVar7[8] + 1;
    }
    uVar8 = Status & 1;
    piVar4 = (int *)(*(int *)(iVar3 + 0x2c4) +
                    *(int *)(&__per_cpu_offset + *(int *)(unaff_gp + 0xc) * 4));
    *piVar4 = *piVar4 + -1;
    Status = Status & 0xfffffffe;
    if (uVar8 != 0) {
      Status = Status | 1;
    }
    uVar2 = *(ushort *)(piVar14 + 1) >> 8;
  }
  else if ((undefined **)switch_macs != &switch_macs) {
    local_2c = 
    "/mnt/data0/builds/gitlab-runner/runner0/U3ayR6tNH/0/dev-rb/ros/ros/ros/kernel/linux6/include/net/netlink.h"
    ;
    ppuVar16 = (undefined **)switch_macs;
    do {
      ppuVar15 = ppuVar16 + -0x12d;
      if (uVar2 == 6) {
        if ((((uVar1 & 0xff) != 0) || (*(int *)(ppuVar16[-0x112] + 0x20) == 0)) ||
           (DAT_000199a0 == 0)) {
LAB_00014eb0:
          ppuVar16 = (undefined **)*ppuVar16;
          goto joined_r0x00014f80;
        }
        local_30 = piVar14[3];
        iVar17 = piVar14[2];
        puVar20 = ppuVar16[-0x12a];
        iVar3 = __alloc_skb(0xf00,0xcc0,0,0xffffffff);
        if (iVar3 == 0) goto LAB_00014eb0;
        if (((*(int *)(iVar3 + 0x5c) == 0) &&
            (0x1b < *(int *)(iVar3 + 0xa4) - *(int *)(iVar3 + 0xa0))) &&
           (piVar4 = (int *)__nlmsg_put(iVar3,0,iVar17,0x600,0xc,0), piVar4 != (int *)0x0)) {
          piVar4[4] = (int)puVar20;
          piVar4[5] = 0;
          piVar4[6] = 0;
          iVar6 = FUN_00011f2c(iVar3,piVar4,ppuVar15);
          iVar17 = DAT_000199a0;
          if (iVar6 == 0) {
            *piVar4 = *(int *)(iVar3 + 0xa0) - (int)piVar4;
            netlink_unicast(iVar17,iVar3,local_30,0x40);
            ppuVar16 = (undefined **)*ppuVar16;
            if (ppuVar16 != &switch_macs) goto LAB_00014ebc;
            uVar8 = (uint)*(ushort *)(piVar14 + 1);
            goto LAB_00014f8c;
          }
          piVar10 = *(int **)(iVar3 + 0xac);
          if (piVar4 < piVar10) {
            warn_slowpath_fmt(local_2c,999,9,0);
            piVar10 = *(int **)(iVar3 + 0xac);
          }
          skb_trim(iVar3,(int)piVar4 - (int)piVar10);
          kfree_skb(iVar3);
          ppuVar16 = (undefined **)*ppuVar16;
        }
        else {
          kfree_skb(iVar3);
          ppuVar16 = (undefined **)*ppuVar16;
        }
        if (ppuVar16 == &switch_macs) {
          uVar8 = (uint)*(ushort *)(piVar14 + 1);
          goto LAB_00014f8c;
        }
      }
      else {
        if (uVar2 == 4) {
          if (((0x7f < (uint)piVar14[5]) || (ppuVar15[piVar14[5] + 0x135] == (undefined *)0x0)) ||
             (*(code **)(ppuVar16[-0x112] + 0xe4) == (code *)0x0)) goto LAB_00014eb0;
          (**(code **)(ppuVar16[-0x112] + 0xe4))(ppuVar15[piVar14[5] + 0x135],piVar14);
          ppuVar16 = (undefined **)*ppuVar16;
          if (ppuVar16 != &switch_macs) goto LAB_00014ebc;
          uVar8 = (uint)*(ushort *)(piVar14 + 1);
          goto LAB_00014f8c;
        }
        pcVar5 = *(code **)(ppuVar16[-0x112] + 0xe0);
        if (pcVar5 == (code *)0x0) goto LAB_00014eb0;
        if (puVar18 == (undefined *)0xffffffff) {
          (*pcVar5)(ppuVar15);
          ppuVar16 = (undefined **)*ppuVar16;
        }
        else {
          if (ppuVar16[-0x12a] != puVar18) goto LAB_00014eb0;
          (*pcVar5)(ppuVar15,piVar14);
          ppuVar16 = (undefined **)*ppuVar16;
        }
joined_r0x00014f80:
        if (ppuVar16 == &switch_macs) goto LAB_00014f88;
      }
LAB_00014ebc:
      uVar1 = *(ushort *)(piVar14 + 1);
      uVar2 = uVar1 >> 8;
    } while( true );
  }
  if (uVar2 < 6) {
LAB_00014ecc:
    mutex_unlock(&DAT_0001995c);
    return;
  }
LAB_00014e48:
  rtnl_unlock();
  return;
}

