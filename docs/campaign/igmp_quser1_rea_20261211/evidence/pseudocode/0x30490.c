// rea decompile_all
// name: FUN_00030490
// address: 0x30490
// body: available
// range: 0x30490-0x30573 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int FUN_00030490(int param_1)

{
  int iVar1;
  int iVar2;
  
  if (*(char *)(param_1 + 0x1c) == '\0') {
LAB_00030514:
    string::assign((char *)(param_1 + 0x140));
    return 0;
  }
  iVar1 = FUN_000215d0(DAT_0005b5f4,*(undefined4 *)(param_1 + 0xfc));
  if (((iVar1 != 0) && ((*(uint *)(iVar1 + 0x10) & 0x82) == 0)) &&
     (*(int **)(iVar1 + 0x48) != (int *)0x0)) {
    iVar2 = (**(code **)(**(int **)(iVar1 + 0x48) + 4))();
    if (**(int **)(iVar2 + 4) == **(int **)(param_1 + 4)) {
      iVar2 = FUN_00021dfc(*(int **)(param_1 + 4),**(int **)(iVar2 + 4));
      if ((iVar2 == 0) || (iVar2 = FUN_00021dfc(iVar1), iVar2 == 0)) goto LAB_00030514;
      if (*(int *)(iVar1 + 4) != 0x28) {
        return iVar2;
      }
      if (*(int *)(iVar1 + 0x68) == 0) {
        return iVar2;
      }
    }
  }
  string::assign((char *)(param_1 + 0x140));
  return 0;
}

