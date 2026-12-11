// rea decompile_all
// name: FUN_006d29c8
// address: 0x6d29c8
// body: available
// range: 0x6d29c8-0x6d2b23 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined8 FUN_006d29c8(undefined8 param_1,long param_2,uint param_3,ulong param_4)

{
  ulong uVar1;
  code *pcVar2;
  bool bVar3;
  long lVar4;
  long lVar5;
  undefined8 uVar6;
  size_t __n;
  int iVar7;
  ulong uVar8;
  ulong uVar9;
  
  if (*(long *)(param_2 + 0x48) != 0) {
    kfree();
    *(undefined8 *)(param_2 + 0x48) = 0;
  }
  *(undefined4 *)(param_2 + 0x40) = 0;
  if (param_3 == 0) {
LAB_006d2b04:
    uVar6 = 0;
  }
  else {
    uVar8 = (ulong)param_3 * 4;
    lVar4 = __kmalloc(uVar8,0xa20);
    if (lVar4 != 0) {
      lVar5 = __kmalloc((ulong)param_3 << 3,0xa20);
      *(long *)(param_2 + 0x48) = lVar5;
      if (lVar5 != 0) {
        if (0x7fffffff < uVar8) {
                    /* WARNING: Does not return */
          pcVar2 = (code *)SoftwareBreakpoint(0x800,0x6d2a68);
          (*pcVar2)();
        }
        lVar5 = sp_el0;
        bVar3 = CARRY8(param_4,uVar8);
        uVar9 = param_4 + uVar8;
        uVar1 = 0;
        if (!bVar3 || uVar9 == 0) {
          uVar1 = *(ulong *)(lVar5 + 8);
        }
        if (bVar3) {
          uVar9 = 0xffffffffffffffff;
        }
        if ((CARRY8(uVar9,~uVar1) || CARRY8(uVar9 + ~uVar1,(ulong)bVar3)) && uVar9 != uVar1 + !bVar3
           ) {
          __n = uVar8;
LAB_006d2b10:
          memset((void *)(lVar4 + (uVar8 - __n)),0,__n);
          kfree(lVar4);
          return 0xfffffff2;
        }
        if ((param_4 & (long)(param_4 << 8) >> 8 & (*(ulong *)(lVar5 + 8) ^ 0xffffffffffffffff)) !=
            0) {
          param_4 = 0;
        }
        __n = __arch_copy_from_user(lVar4,param_4,uVar8);
        if (__n != 0) goto LAB_006d2b10;
        uVar8 = 0;
        *(uint *)(param_2 + 0x40) = param_3;
        do {
          iVar7 = (int)uVar8;
          uVar9 = -(uVar8 >> 0x1f & 1) & 0xfffffff800000000 | (uVar8 & 0xffffffff) << 3;
          uVar8 = (ulong)(iVar7 + 1);
          uVar6 = FUN_006d299c(param_1,*(undefined4 *)(lVar4 + (long)iVar7 * 4));
          *(undefined8 *)(*(long *)(param_2 + 0x48) + uVar9) = uVar6;
        } while ((uint)uVar8 != param_3);
        kfree(lVar4);
        goto LAB_006d2b04;
      }
      kfree(lVar4);
    }
    uVar6 = 0xfffffff4;
  }
  return uVar6;
}

