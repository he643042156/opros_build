// rea decompile_all
// name: switch_get_ethtool_stats
// address: 0x100e00
// body: available
// range: 0x100e00-0x100eb3 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x100e5c to 0x10d0e8 <EXTERNAL>::memcpy (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Ghidra Listing reports a terminal call at 0x100ea4 to 0x10d0e8 <EXTERNAL>::memcpy (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void switch_get_ethtool_stats(long param_1,undefined8 param_2,void *param_3)

{
  uint uVar1;
  code *pcVar2;
  size_t __n;
  
  if (*(long *)(param_1 + 0x920) == 0) {
    if (param_3 != (void *)0x0) {
LAB_00100e44:
      memcpy(param_3,(void *)(param_1 + 0x35c8),0x3f0);
      return;
    }
  }
  else if ((*(long *)(param_1 + 0xd80) == 0) ||
          (pcVar2 = *(code **)(*(long *)(param_1 + 0x920) + 0x178), pcVar2 == (code *)0x0)) {
    if (param_3 != (void *)0x0) goto LAB_00100e64;
  }
  else {
    (*pcVar2)(param_1 + 0x880);
    if (param_3 != (void *)0x0) {
      if (*(long *)(param_1 + 0x920) == 0) goto LAB_00100e44;
LAB_00100e64:
      uVar1 = *(uint *)(param_1 + 0x35c0);
      __n = (ulong)uVar1 * 0x3f0;
      memcpy(param_3,(void *)(param_1 + 0x35c8),__n);
      memcpy((void *)((long)param_3 + (ulong)(uVar1 * 0x7e) * 8),(void *)(param_1 + 0x4588),__n);
      return;
    }
  }
  return;
}

