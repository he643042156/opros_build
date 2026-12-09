// rea decompile_all
// name: AMap::setAutoStore
// address: 0x193dc
// body: available
// range: 0x17334-0x1733f inclusive
// range: 0x193dc-0x193eb inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* AMap::setAutoStore(bool) */

void AMap::setAutoStore(bool param_1)

{
  int iVar1;
  Object *pOVar2;
  int in_r1;
  Object *pOVar3;
  Object *in_r3;
  Object *pOVar4;
  Object *pOStack_1c;
  
  pOVar2 = (Object *)(uint)param_1;
  pOVar2[0x124] = SUB41(in_r1,0);
  if (in_r1 == 0) {
    return;
  }
  pOVar3 = *(Object **)(pOVar2 + 0xcc);
  pOVar4 = pOVar2;
  pOStack_1c = in_r3;
  while (pOVar3 != pOVar2 + 200) {
    FUN_00017b60(&pOStack_1c,pOVar2,*(undefined4 *)(pOVar3 + 0xc),pOVar3,pOVar4);
    if ((pOStack_1c == pOVar2 + 0xac) ||
       (iVar1 = (**(code **)(**(int **)(pOStack_1c + 0x10) + 8))(), iVar1 == 0)) {
      nv::Store::remove(*(uint *)(pOVar2 + 0x104));
    }
    else {
      saveObj(pOVar2);
    }
    tree_iterator_base::incr();
  }
  tree_base::clear((_func_void_tree_node_base_ptr *)(pOVar2 + 0xc4));
  return;
}

