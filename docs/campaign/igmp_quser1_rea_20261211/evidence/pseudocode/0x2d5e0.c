// rea decompile_all
// name: FUN_0002d5e0
// address: 0x2d5e0
// body: available
// range: 0x2d5e0-0x2d6a3 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x2d60c to 0x29d9c FUN_00029d9c (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0002d5e0(int param_1)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  if (*(char *)(param_1 + 0x144) == '\0') {
    puVar2 = *(undefined4 **)(param_1 + 0x188);
    for (puVar1 = *(undefined4 **)(param_1 + 0x184); puVar2 != puVar1; puVar1 = puVar1 + 2) {
      FUN_0002d4c8(param_1,*puVar1);
    }
    *(undefined1 *)(param_1 + 0x144) = 1;
    puVar1 = DAT_0005b6c0;
    FUN_00029dd8(DAT_0005b6c0);
    FUN_00029564(*puVar1,3);
    FUN_0002ac94(puVar1 + 5);
    puVar1[5] = FUN_0002e674;
    puVar1[6] = param_1;
    local_28 = 0;
    local_24 = 0;
    FUN_0001a1f0(puVar1 + 7);
    puVar1[7] = &LAB_00029db4;
    puVar1[8] = param_1;
    local_20 = 0;
    local_1c = 0;
    FUN_0001a1f0(&local_20);
    FUN_0002ac94(&local_28);
    FUN_0002959c(DAT_0005b6c0);
  }
  FUN_00029d9c(param_1);
  return;
}

