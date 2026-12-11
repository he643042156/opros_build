// rea decompile_all
// name: ledgroup_set
// address: 0x100304
// body: available
// range: 0x100304-0x100393 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void ledgroup_set(long param_1,int param_2)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  long *plVar4;
  long *plVar5;
  int iVar6;
  int iVar7;
  undefined4 uVar8;
  
  plVar5 = (long *)(param_1 + 0x1c0);
  iVar6 = 0;
  plVar4 = plVar5;
  do {
    bVar3 = plVar4 != (long *)*plVar4;
    plVar4 = plVar4 + 10;
    if (bVar3) {
      iVar6 = iVar6 + 1;
    }
  } while (plVar4 != (long *)(param_1 + 0x440));
  iVar7 = 0;
  do {
    if (plVar5 != (long *)*plVar5) {
      iVar1 = iVar7 * 0xff;
      iVar7 = iVar7 + 1;
      iVar2 = 0;
      if (iVar6 != 0) {
        iVar2 = iVar1 / iVar6;
      }
      uVar8 = 0xff;
      if (param_2 < iVar2 + 1) {
        uVar8 = 0;
      }
      led_trigger_event(plVar5 + -4,uVar8);
    }
    plVar5 = plVar5 + 10;
  } while (plVar5 != (long *)(param_1 + 0x440));
  return;
}

