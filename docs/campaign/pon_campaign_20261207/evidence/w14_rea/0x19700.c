// rea decompile_all
// name: AMap::remove
// address: 0x19700
// body: available
// range: 0x19700-0x19803 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* AMap::remove(AMapIterator) */

void __thiscall AMap::remove(AMap *this,int *param_2)

{
  int iVar1;
  int *piVar2;
  int local_1c [2];
  
  iVar1 = (**(code **)(**(int **)(*param_2 + 0x10) + 8))();
  if (iVar1 != 0) {
    removeObj((uint)this);
  }
  local_1c[0] = *param_2;
  piVar2 = *(int **)(local_1c[0] + 0x10);
  tree_base::erase(this + 0xa8,local_1c[0],map_node_destr<unsigned_int,Object*>);
  (**(code **)(*(int *)this + 0xd8))(this,piVar2[1]);
  local_1c[0] = piVar2[1];
  tree_base::erase(this + 0x108,(_func_void_tree_node_base_ptr *)local_1c);
  iVar1 = (**(code **)(*piVar2 + 0x10))(piVar2);
  if (iVar1 != 0) {
    iVar1 = piVar2[1];
    nv::message::message((message *)local_1c);
    nv::Handler::notifyChange((uint)this,SUB41(iVar1,0),(void *)0x0,(message *)0x0);
    nv::message::~message((message *)local_1c);
  }
                    /* WARNING: Could not recover jumptable at 0x00019800. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(*piVar2 + 4))(piVar2);
  return;
}

