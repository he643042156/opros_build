// rea decompile_all
// name: AMap::restoreObj
// address: 0x193ec
// body: available
// range: 0x193ec-0x1963b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* AMap::restoreObj(nv::message const&, unsigned int, unsigned int) */

void __thiscall AMap::restoreObj(AMap *this,message *param_1,uint param_2,uint param_3)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  ostream *poVar4;
  code *pcVar5;
  undefined1 auStack_40 [12];
  string asStack_34 [4];
  uint local_30;
  message amStack_2c [4];
  int local_28;
  int *local_24;
  
  piVar1 = (int *)(**(code **)(*(int *)this + 0xa4))();
  iVar2 = (**(code **)(*(int *)this + 0xcc))(this,param_2);
  if (iVar2 == 0) {
    (**(code **)(*(int *)this + 0xd4))(this,param_2);
  }
  else {
    param_2 = (**(code **)(*(int *)this + 0xd0))(this);
  }
  iVar2 = *(int *)this;
  piVar1[1] = param_2;
  iVar2 = (**(code **)(iVar2 + 0xe0))(this);
  if (iVar2 != 0) {
    pcVar5 = *(code **)(*piVar1 + 0x1c);
    uVar3 = nv::message::get<nv::u32_id>(param_1,0xff001e,0xffffffff);
    (*pcVar5)(piVar1,uVar3);
  }
  iVar2 = (**(code **)(*(int *)this + 0xdc))(this);
  if (iVar2 == 0) {
    (**(code **)(*piVar1 + 0x24))(piVar1,param_1,param_3);
  }
  else {
    nv::message::message((message *)&local_28);
    nv::message::message(amStack_2c);
    (**(code **)(*piVar1 + 0x20))(piVar1,&local_28,param_3 | 0x80000000);
    nv::merge((message *)&local_28,param_1,amStack_2c);
    (**(code **)(*piVar1 + 0x24))(piVar1,&local_28,param_3);
    nv::message::~message(amStack_2c);
    nv::message::~message((message *)&local_28);
  }
  (**(code **)(*(int *)this + 0xb0))(amStack_2c,this,piVar1);
  string::string(asStack_34);
  iVar2 = nv::isError(amStack_2c,&local_30,asStack_34);
  if (iVar2 == 0) {
    local_28 = piVar1[1];
    local_24 = piVar1;
    tree_base::insert_unique(auStack_40,(_func_tree_node_base_ptr_void_ptr *)(this + 0xa8));
    (**(code **)(*(int *)this + 0xc0))(this,piVar1);
  }
  else {
    uVar3 = operator<<((ostream *)&cout,"AMap: load from store error: ");
    poVar4 = (ostream *)FUN_0001843c(uVar3,asStack_34);
    poVar4 = (ostream *)operator<<(poVar4," (");
    poVar4 = (ostream *)operator<<(poVar4,local_30);
    poVar4 = (ostream *)operator<<(poVar4,")");
    endl(poVar4);
    nv::Store::remove(*(uint *)(this + 0x104));
    (**(code **)(*(int *)this + 0xd8))(this,param_2);
    (**(code **)(*piVar1 + 4))(piVar1);
  }
  string::freeptr();
  nv::message::~message(amStack_2c);
  return;
}

