// rea decompile_all
// name: alloc_switchdev
// address: 0x1014e0
// body: available
// range: 0x1014e0-0x10159b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


long alloc_switchdev(int param_1,undefined4 param_2,undefined4 param_3)

{
  long lVar1;
  char acStack_10 [16];
  
  if (param_1 < 0) {
    lVar1 = alloc_etherdev_mqs(param_2,param_3);
  }
  else {
    sprintf(acStack_10,"switch%d",param_1);
    lVar1 = alloc_netdev_mqs(param_2,acStack_10,0,switch_setup_dev,param_3,param_3);
  }
  if (lVar1 != 0) {
    *(uint *)(lVar1 + 0x21c) = *(uint *)(lVar1 + 0x21c) | 0x80000;
    *(undefined8 *)(lVar1 + 0x5b08) = 0xfffffffe0;
    *(long *)(lVar1 + 0x5b10) = lVar1 + 0x5b10;
    *(long *)(lVar1 + 0x5b18) = lVar1 + 0x5b10;
    *(undefined4 *)(lVar1 + 0x398) = 0;
    *(int *)(lVar1 + 0x890) = param_1;
    *(code **)(lVar1 + 0x5b20) = switch_restart_task;
    __mutex_init(lVar1 + 0x5b78,"&mac->fdb_mutex",&DAT_00108f18);
  }
  return lVar1;
}

