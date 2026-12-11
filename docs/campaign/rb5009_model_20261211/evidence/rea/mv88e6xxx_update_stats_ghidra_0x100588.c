// rea decompile_all
// name: mv88e6xxx_update_stats
// address: 0x100588
// body: available
// range: 0x100588-0x1007fb inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void mv88e6xxx_update_stats(undefined8 *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  long lVar4;
  uint extraout_w11;
  uint uVar5;
  uint uVar6;
  uint extraout_w12;
  ulong uVar7;
  ulong extraout_x12;
  undefined2 *extraout_x13;
  undefined2 *puVar8;
  ulong uVar9;
  long *plVar10;
  undefined2 *puVar11;
  long *plVar12;
  long *plVar13;
  int aiStack_12c [75];
  
  plVar12 = (long *)param_1[0x9e];
  if (plVar12 != (long *)0x0) {
    if ((*plVar12 != 0) && (-1 < (*plVar12 - _jiffies) + 0x5a)) {
      return;
    }
    *plVar12 = _jiffies;
    plVar10 = plVar12 + 1;
    mutex_lock(plVar12 + 0x16d0);
    iVar1 = (*(int *)(param_1 + 0xb) != 0) + 1;
    for (uVar9 = 0; uVar6 = (uint)uVar9, uVar6 < *(uint *)(plVar12 + 0x16d5); uVar9 = uVar9 + 1) {
      plVar13 = (long *)param_1[uVar9 + 0xa5];
      if (plVar13 == (long *)0x0) {
        iVar3 = FUN_00100308(uVar9 & 0xffffffff,param_1 + 0x16);
        uVar6 = extraout_w12;
        if (iVar3 != 0) goto LAB_00100674;
      }
      else if (((uint)*(undefined8 *)(*plVar13 + 0x40) >> 2 & 1) == 0) {
LAB_00100674:
        puVar11 = &DAT_00106cf8;
        uVar5 = 0;
        uVar7 = (ulong)((uVar6 + 1) * 0x20);
        puVar8 = puVar11;
        do {
          if (puVar8[1] != -1) {
            FUN_0010042c(param_1,0,0x1d,
                         (uint)uVar7 | ((int)uVar5 >> 5) << 10 | uVar5 & 0x1f | 0xc000);
            FUN_0010042c(param_1,1,0x1d,0);
            FUN_0010042c(param_1,1,0x1e);
            FUN_0010042c(param_1,1,0x1f);
            uVar7 = extraout_x12;
            puVar8 = extraout_x13;
            uVar5 = extraout_w11;
          }
          uVar5 = uVar5 + 1;
          puVar8 = puVar8 + 8;
        } while (uVar5 != 0x4b);
        *(ushort *)((long)plVar12 + (ulong)*(uint *)(plVar12 + 0x1483) * 6 + 0x9608) =
             *(ushort *)((long)plVar12 + (ulong)*(uint *)(plVar12 + 0x1483) * 6 + 0x9608) | 1;
        (*(code *)param_1[0x11])(*param_1,plVar12 + 0x12c1);
        lVar4 = 0;
        iVar3 = 0;
        *(undefined4 *)(plVar12 + 0x1483) = 0;
        do {
          if (puVar11[1] != -1) {
            iVar2 = iVar3 * 4;
            iVar3 = iVar3 + 1;
            iVar2 = (iVar2 + 2) * iVar1;
            if (-1 < *(short *)((long)plVar12 + (ulong)(iVar2 - 1) * 6 + 0x960c)) {
              iVar2 = CONCAT22(*(undefined2 *)
                                ((long)plVar12 + (ulong)((iVar1 + iVar2) - 1) * 6 + 0x960c),
                               *(undefined2 *)
                                ((long)plVar12 + (ulong)(iVar3 * iVar1 * 4 - 1) * 6 + 0x960c));
              *(int *)((long)aiStack_12c + lVar4) = iVar2 - *(int *)((long)plVar10 + lVar4);
              *(int *)((long)plVar10 + lVar4) = iVar2;
            }
          }
          lVar4 = lVar4 + 4;
          puVar11 = puVar11 + 8;
        } while (lVar4 != 300);
        if (plVar13 == (long *)0x0) {
          iVar3 = FUN_00100308(uVar9 & 0xffffffff,param_1 + 0x16);
          if (iVar3 == 0) goto LAB_00100658;
          plVar13 = param_1 + (ulong)*(uint *)((long)param_1 + uVar9 * 4 + 200) * 0x7e + 0x7a1;
        }
        else {
          plVar13 = plVar13 + 99;
        }
        FUN_00100540(plVar13,aiStack_12c);
      }
LAB_00100658:
      plVar10 = (long *)((long)plVar10 + 300);
    }
    mutex_unlock(plVar12 + 0x16d0);
  }
  return;
}

