// rea decompile_all
// name: FUN_0002b460
// address: 0x2b460
// body: available
// range: 0x2b460-0x2b57f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


string * FUN_0002b460(string *param_1,int param_2,int param_3)

{
  int iVar1;
  string asStack_13c [4];
  undefined4 *local_138;
  undefined4 local_134;
  undefined4 *local_130 [8];
  char acStack_110 [256];
  
  sprintf(acStack_110,"/sys/class/hwmon/hwmon%d/in%d_label",
          *(int *)(*(int *)(param_2 + 0x48) + (param_3 + -1) * 8),
          *(int *)(*(int *)(param_2 + 0x48) + (param_3 + -1) * 8 + 4));
  string::string((string *)local_130,acStack_110);
  local_138 = local_130[0] + 1;
  local_134 = *local_130[0];
  iVar1 = FUN_0001bbc8(local_138,local_134);
  string::freeptr();
  if ((iVar1 == 0) || (iVar1 = FUN_00025fb8(acStack_110,local_130,0x20), iVar1 < 1)) {
LAB_0002b574:
    string::string(param_1);
  }
  else {
    if (*(char *)((int)local_130 + iVar1 + -1) == '\n') {
      *(undefined1 *)((int)local_130 + iVar1 + -1) = 0;
    }
    string::string(asStack_13c,(char *)local_130);
    iVar1 = FUN_0001af80(asStack_13c,"poe-out");
    if (iVar1 == 0) {
      iVar1 = FUN_0001af80(asStack_13c,"psu");
      if (iVar1 != 0) {
        string::freeptr();
        goto LAB_0002b574;
      }
      string::string(param_1,(char *)local_130);
    }
    else {
      s((char *)param_1,&DAT_0004b7a3,local_130,param_3);
    }
    string::freeptr();
  }
  return param_1;
}

