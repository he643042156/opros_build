// rea decompile_all
// name: FUN_0002e0ac
// address: 0x2e0ac
// body: available
// range: 0x2e0ac-0x2e18f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0002e0ac(int param_1)

{
  int *piVar1;
  int iVar2;
  int iVar3;
  ostream *poVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  int local_20;
  int local_1c;
  
  poVar4 = (ostream *)operator<<((ostream *)cout,"FDB: stopUpdate");
  endl(poVar4);
  puVar6 = *(undefined4 **)(param_1 + 0x188);
  for (puVar5 = *(undefined4 **)(param_1 + 0x184); piVar1 = DAT_0005b6c0, puVar6 != puVar5;
      puVar5 = puVar5 + 2) {
    FUN_0002dfec(param_1,*puVar5);
  }
  if (*DAT_0005b6c0 != 0) {
    local_20 = 3;
    setsockopt(*(int *)(*DAT_0005b6c0 + 0x10),0x10e,2,&local_20,4);
  }
  FUN_0002ac94(piVar1 + 5);
  FUN_0001a1f0(piVar1 + 7);
  *(undefined1 *)(param_1 + 0x144) = 0;
  *(undefined4 *)(param_1 + 0x158) = 0;
  local_20 = *(int *)(param_1 + 0xf4);
  local_1c = 0xc;
  while (iVar3 = local_1c, iVar2 = local_20, local_20 != param_1 + 0xf0) {
    tree_iterator_base::incr();
    if ((*(byte *)((iVar2 - iVar3) + 0x8c) & 0x18) == 8) {
      FUN_00029fb4(param_1);
    }
  }
  return;
}

