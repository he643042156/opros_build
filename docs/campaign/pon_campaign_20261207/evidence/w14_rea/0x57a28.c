// rea decompile_all
// name: nv::AMapMirror::notifyObj
// address: 0x57a28
// body: available
// range: 0x57a28-0x57b8f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* nv::AMapMirror::notifyObj(unsigned int, bool, nv::message const&) */

void __thiscall
nv::AMapMirror::notifyObj(AMapMirror *this,uint param_1,bool param_2,message *param_3)

{
  tree_node_base *ptVar1;
  tree_node_base *ptVar2;
  int iVar3;
  tree_node_base *ptVar4;
  tree_node_base *ptVar5;
  tree_node_base *ptVar6;
  tree_node_base *ptVar7;
  undefined1 auStack_38 [8];
  byte local_30 [4];
  uint local_2c;
  message *local_28;
  tree_node_base *local_24;
  
  ptVar7 = (tree_node_base *)(this + 0xdc);
  ptVar4 = ptVar7;
  ptVar6 = (tree_node_base *)(*(uint *)(this + 0xdc) & 0xfffffffc);
  while (ptVar5 = ptVar4, ptVar6 != (tree_node_base *)0x0) {
    ptVar2 = ptVar6 + -4;
    ptVar1 = ptVar6 + 8;
    ptVar4 = ptVar6;
    ptVar6 = *(tree_node_base **)(ptVar6 + 4);
    if (*(uint *)ptVar2 < param_1) {
      ptVar4 = ptVar5;
      ptVar6 = *(tree_node_base **)ptVar1;
    }
  }
  local_24 = (tree_node_base *)0x0;
  if ((ptVar7 != ptVar5) && (*(uint *)(ptVar5 + -4) <= param_1)) {
    local_24 = ptVar5 + -8;
  }
  local_30[0] = param_2;
  local_2c = param_1;
  local_28 = param_3;
  if (!param_2) {
    iVar3 = FUN_00041d5c(this + 0xc0);
    param_2 = false;
    if (iVar3 != 0) {
      FUN_00051828(this + 0xc0,local_30);
      param_2 = (bool)local_30[0];
    }
  }
  if (local_24 == (tree_node_base *)0x0) {
    if (param_2 != false) {
      return;
    }
    ptVar4 = (tree_node_base *)(**(code **)(*(int *)this + 0xa4))(this);
    *(uint *)(ptVar4 + 4) = param_1;
    (**(code **)(*(int *)ptVar4 + 8))(ptVar4,param_3);
    sectree_base::insert_unique
              ((_func_bool_tree_node_base_ptr_tree_node_base_ptr *)auStack_38,ptVar7);
    local_24 = ptVar4;
  }
  else if (param_2 == false) {
    local_24[0x14] = (tree_node_base)0x0;
    (**(code **)(*(int *)local_24 + 8))(local_24,param_3);
  }
  else {
    secmap_node::unlink();
  }
  iVar3 = FUN_00041d5c(this + 200);
  if (iVar3 != 0) {
    FUN_00051828(this + 200,local_30);
  }
  if ((param_2 != false) && (local_24 != (tree_node_base *)0x0)) {
    (**(code **)(*(int *)local_24 + 4))();
  }
  return;
}

