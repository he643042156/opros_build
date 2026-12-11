// rea decompile_all
// name: FUN_000261bc
// address: 0x261bc
// body: available
// range: 0x261bc-0x26273 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int FUN_000261bc(int param_1)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  int *piVar4;
  undefined4 *local_12c;
  undefined4 *local_128;
  undefined4 local_124;
  char acStack_120 [260];
  
  piVar4 = *(int **)(param_1 + 0x94);
  iVar2 = -0x80000000;
  for (piVar3 = *(int **)(param_1 + 0x90); piVar4 != piVar3; piVar3 = piVar3 + 2) {
    sprintf(acStack_120,"/sys/class/hwmon/hwmon%d/temp%d_input",*piVar3,piVar3[1]);
    string::string((string *)&local_12c,acStack_120);
    local_128 = local_12c + 1;
    local_124 = *local_12c;
    iVar1 = FUN_0001bbc8(local_128,local_124);
    string::freeptr();
    if (iVar1 != 0) {
      iVar1 = FUN_0002603c(acStack_120);
      if (iVar2 < iVar1 / 1000) {
        iVar2 = iVar1 / 1000;
      }
    }
  }
  if (iVar2 == -0x80000000) {
    iVar2 = *(int *)(param_1 + 0xd0);
    if (*(int *)(param_1 + 0xd0) < -0x110) {
      iVar2 = -0x112;
    }
  }
  return iVar2;
}

