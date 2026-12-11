// rea decompile_all
// name: FUN_0002b77c
// address: 0x2b77c
// body: available
// range: 0x2b77c-0x2b89b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int FUN_0002b77c(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  int *piVar5;
  int *piVar6;
  undefined4 *local_128;
  undefined4 uStack_124;
  char acStack_120 [260];
  
  piVar6 = *(int **)(param_1 + 100);
  iVar4 = -0x80000000;
  for (piVar5 = *(int **)(param_1 + 0x60); piVar6 != piVar5; piVar5 = piVar5 + 2) {
    sprintf(acStack_120,"/sys/class/hwmon/hwmon%d/temp%d_input",*piVar5,piVar5[1]);
    string::string((string *)&local_128,acStack_120);
    puVar3 = local_128 + 1;
    uVar1 = *local_128;
    iVar2 = FUN_0001bbc8(puVar3,uVar1,uVar1,puVar3,puVar3,uVar1);
    string::freeptr();
    if (iVar2 != 0) {
      iVar2 = FUN_0002603c(acStack_120);
      if (iVar4 < iVar2 / 1000) {
        iVar4 = iVar2 / 1000;
      }
    }
  }
  piVar6 = *(int **)(param_1 + 0xc4);
  piVar5 = *(int **)(param_1 + 0xc0);
  while (piVar6 != piVar5) {
    iVar2 = *piVar5;
    piVar5 = piVar5 + 1;
    sprintf(acStack_120,"/sys/class/thermal/thermal_zone%d/temp",iVar2);
    FUN_0001ab98(&local_128,acStack_120);
    iVar2 = FUN_0001bbc8(local_128,uStack_124);
    if (((iVar2 != 0) && (iVar2 = FUN_0002606c(acStack_120,&local_128), iVar2 == 0)) &&
       (iVar4 < (int)local_128 / 1000)) {
      iVar4 = (int)local_128 / 1000;
    }
  }
  iVar2 = -0x112;
  if (iVar4 != -0x80000000) {
    iVar2 = iVar4;
  }
  return iVar2;
}

