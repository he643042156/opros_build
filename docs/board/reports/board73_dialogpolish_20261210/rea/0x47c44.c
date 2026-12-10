// rea decompile_all
// name: FUN_00047c44
// address: 0x47c44
// body: available
// range: 0x47c44-0x47d8b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined4 * FUN_00047c44(undefined4 *param_1,int *param_2,undefined4 *param_3)

{
  int *piVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  piVar1 = malloc(0x84);
  local_24 = *param_3;
  *piVar1 = *param_2;
  piVar1[1] = 0;
  piVar1[2] = 0;
  FUN_00036784(piVar1 + 3,0x100);
  tree_base::tree_base
            ((tree_base *)(piVar1 + 6),(_func_bool_void_ptr_void_ptr_void_ptr *)&LAB_00045404,0xc,
             (void *)0x0);
  tree_base::tree_base
            ((tree_base *)(piVar1 + 0xd),(_func_bool_void_ptr_void_ptr_void_ptr *)&LAB_00045404,0xc,
             (void *)0x0);
  piVar1[0x14] = 0;
  piVar1[0x15] = 0;
  iVar2 = nv::getJiffies();
  piVar1[0x16] = iVar2 + -100;
  local_20 = 0;
  puVar3 = malloc(8);
  *puVar3 = &PTR_FUN_0019e8e8;
  puVar3[1] = piVar1;
  piVar1[0x19] = (int)puVar3;
  piVar1[0x17] = 0;
  piVar1[0x18] = 0;
  local_1c = 0;
  FUN_00021064(&local_20);
  if (*piVar1 == 0) {
    iVar2 = 0x5f;
  }
  else if (*piVar1 - 1U < 2) {
    iVar2 = 0x50;
  }
  else {
    iVar2 = 0;
  }
  piVar1[0x1a] = iVar2;
  *(undefined1 *)((int)piVar1 + 0x72) = 0;
  piVar1[0x1b] = -0x80000000;
  *(undefined2 *)(piVar1 + 0x1c) = 0x100;
  piVar1[0x1d] = 0x7fffffff;
  string::string((string *)(piVar1 + 0x1e));
  string::string((string *)(piVar1 + 0x1f));
  string::string((string *)(piVar1 + 0x20));
  FUN_000477d8(piVar1 + 1,&local_24);
  *param_1 = piVar1;
  puVar3 = malloc(0x10);
  puVar3[1] = 1;
  puVar3[2] = 0;
  *puVar3 = &PTR_FUN_001a7784;
  puVar3[3] = piVar1;
  param_1[1] = puVar3;
  return param_1;
}

