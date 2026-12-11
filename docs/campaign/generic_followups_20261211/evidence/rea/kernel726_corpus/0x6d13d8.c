// rea decompile_all
// name: FUN_006d13d8
// address: 0x6d13d8
// body: available
// range: 0x6d13d8-0x6d1473 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined8 FUN_006d13d8(long param_1,undefined4 *param_2)

{
  long lVar1;
  long *plVar2;
  long lVar3;
  undefined8 uVar4;
  undefined4 local_8;
  undefined4 uStack_4;
  
  uVar4 = *(undefined8 *)(param_1 + 0x10);
  uStack_4 = *param_2;
  local_8 = param_2[1];
  lVar3 = FUN_006d2c88(param_1,&local_8);
  if (lVar3 == 0) {
    uVar4 = 0xfffffffe;
  }
  else {
    FUN_006cec34(param_1 + 0x80,lVar3);
    lVar1 = *(long *)(lVar3 + 0x60);
    plVar2 = *(long **)(lVar3 + 0x68);
    *(long **)(lVar1 + 8) = plVar2;
    *plVar2 = lVar1;
    *(undefined1 **)(lVar3 + 0x68) = &DAT_dead000000000122;
    FUN_006ce880(uVar4,3,lVar3,*(undefined4 *)(param_1 + 0x28));
    FUN_006cf410(param_1,lVar3,0x19);
    FUN_006ce650(lVar3);
    uVar4 = 0;
  }
  return uVar4;
}

