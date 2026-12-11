// rea decompile_all
// name: FUN_0004ccb8
// address: 0x4ccb8
// body: available
// range: 0x4ccb8-0x4cdff inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined4 * FUN_0004ccb8(undefined4 *param_1,undefined4 *param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 extraout_r2;
  uint uVar3;
  uint extraout_r3;
  undefined4 *puVar4;
  function *pfVar5;
  list_node_base *__ptr;
  list_node_base *this;
  list_node_base *plVar6;
  list_node_base *plVar7;
  undefined4 *puVar8;
  
  *param_1 = &PTR_FUN_00054de4;
  if ((undefined1 *)param_1[0x23] != (undefined1 *)0x0) {
    *(undefined1 *)param_1[0x23] = 1;
    param_1[0x23] = 0;
  }
  uVar3 = param_1[2] - 1;
  if (uVar3 < 10) {
    uVar2 = 1;
    puVar4 = (undefined4 *)(1 << (uVar3 & 0xff) & 0x2c3);
    puVar8 = param_1;
    if (puVar4 == (undefined4 *)0x0) {
      if ((1 << (uVar3 & 0xff) & 0x13cU) == 0) goto LAB_0004cd30;
      param_2 = puVar4;
      FUN_0004ba2c(param_1,4,param_1[5],0,0,0);
      uVar2 = extraout_r2;
      uVar3 = extraout_r3;
      puVar8 = puVar4;
    }
    FUN_0004900c(param_1,0,uVar2,uVar3,puVar8,param_2);
  }
LAB_0004cd30:
  pfVar5 = (function *)param_1[0x1b];
  if (pfVar5 != (function *)0xffffffff) {
    iVar1 = nv::getRunner();
    nv::ThinRunner::removeSocket(iVar1,pfVar5);
  }
  FUN_00022950(param_1 + 0x2a);
  FUN_00022950(param_1 + 0x27);
  FUN_00022950(param_1 + 0x24);
  FUN_0004a740(param_1 + 0x1d);
  if (-1 < (int)param_1[0x1b]) {
    close(param_1[0x1b]);
  }
  *param_1 = &DAT_00054dbc;
  FUN_00019ad8(param_1 + 0x18);
  FUN_00019ad8(param_1 + 0x14);
  this = (list_node_base *)(param_1 + 0x10);
  plVar6 = *(list_node_base **)this;
  __ptr = *(list_node_base **)plVar6;
  list_base::unlink(this,__ptr);
  while (plVar6 != __ptr) {
    plVar7 = *(list_node_base **)__ptr;
    FUN_00019ad8(__ptr + 8);
    free(__ptr);
    __ptr = plVar7;
  }
  list_base::~list_base((list_base *)this);
  FUN_00019ad8(param_1 + 0xe);
  FUN_00019ad8(param_1 + 0xc);
  string::freeptr();
  return param_1;
}

