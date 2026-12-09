// rea decompile_all
// name: AMap::cmdAddObj
// address: 0x185c8
// body: available
// range: 0x185c8-0x189d7 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0001895c */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* AMap::cmdAddObj(nv::message const&) */

message * AMap::cmdAddObj(message *param_1)

{
  Object *pOVar1;
  int iVar2;
  int iVar3;
  int *piVar4;
  message *this;
  Object *in_r1;
  undefined4 uVar5;
  message *in_r2;
  undefined1 auStack_40 [8];
  message amStack_38 [4];
  Object *local_34;
  message amStack_30 [4];
  message amStack_2c [4];
  Object *local_28;
  int *local_24;
  
  iVar2 = nv::message::get<nv::u32_id>();
  if ((iVar2 != -1) && (iVar3 = (**(code **)(*(int *)in_r1 + 0xe0))(), iVar3 == 0)) {
    nv::failedMsg(param_1,DAT_00029440,DAT_00029444);
    return param_1;
  }
  local_34 = (Object *)nv::message::get<nv::u32_id>();
  if (local_34 != (Object *)0xffffffff) {
    if ((local_34 < *(uint *)(in_r1 + 0xf0)) || (*(uint *)(in_r1 + 0xf4) < local_34)) {
      uVar5 = 0xfe0004;
    }
    else {
      iVar3 = nv::Allocator::isAllocated((uint)(in_r1 + 0xe0));
      if ((iVar3 == 0) && (FUN_00017b60(&local_28), local_28 == in_r1 + 0xac)) {
        local_34 = (Object *)(**(code **)(*(int *)in_r1 + 0xd4))();
        goto LAB_000186b4;
      }
      uVar5 = 0xfe0007;
    }
    local_24 = (int *)0x0;
    local_28 = (Object *)0x0;
    nv::errorMsg(param_1,uVar5,0,0);
    return param_1;
  }
  local_34 = (Object *)(**(code **)(*(int *)in_r1 + 0xd0))();
LAB_000186b4:
  piVar4 = (int *)(**(code **)(*(int *)in_r1 + 0xa4))();
  piVar4[1] = (int)local_34;
  (**(code **)(*piVar4 + 0x1c))(piVar4,iVar2);
  iVar2 = (**(code **)(*(int *)in_r1 + 0xdc))();
  if (iVar2 == 0) {
    (**(code **)(*piVar4 + 0x24))(piVar4);
  }
  else {
    nv::message::message((message *)&local_28);
    nv::message::message(amStack_2c);
    (**(code **)(*piVar4 + 0x20))(piVar4,&local_28,0x80000005);
    nv::merge((message *)&local_28,in_r2,amStack_2c);
    (**(code **)(*piVar4 + 0x24))(piVar4,&local_28,5);
    nv::message::~message(amStack_2c);
    nv::message::~message((message *)&local_28);
  }
  (**(code **)(*(int *)in_r1 + 0xb4))(amStack_38);
  iVar2 = nv::isError(amStack_38,(uint *)0x0,(string *)0x0);
  if (iVar2 == 0) {
    iVar2 = nv::message::get<nv::bool_id>();
    if ((iVar2 != 0) && (iVar2 = nv::message::get<nv::u32_id>(), iVar2 < 0)) {
      tree_base::insert_unique(auStack_40,(_func_tree_node_base_ptr_void_ptr *)(in_r1 + 0x108));
    }
    local_28 = local_34;
    local_24 = piVar4;
    tree_base::insert_unique(auStack_40,(_func_tree_node_base_ptr_void_ptr *)(in_r1 + 0xa8));
    iVar2 = (**(code **)(*piVar4 + 8))(piVar4);
    if (iVar2 != 0) {
      storeObj(in_r1);
    }
    (**(code **)(*(int *)in_r1 + 0xc0))();
    iVar2 = (**(code **)(*piVar4 + 0x10))(piVar4);
    pOVar1 = local_34;
    if (iVar2 != 0) {
      nv::message::message((message *)&local_28);
      nv::Handler::notifyChange((uint)in_r1,SUB41(pOVar1,0),(void *)0x0,(message *)0x0);
      nv::message::~message((message *)&local_28);
    }
    this = (message *)FUN_00017b2c(piVar4);
    if (this == (message *)0x0) {
      iVar2 = (**(code **)(*piVar4 + 0xc))(piVar4);
      this = (message *)0x0;
      if (iVar2 != 0) {
        nv::message::message(amStack_30);
        nv::message::insert<nv::u32_id>(amStack_30,0xff0007,0xfe0006);
        nv::message::insert<nv::u32_id>(amStack_30,0xfe0001,local_34);
        (**(code **)(*piVar4 + 0x14))((message *)&local_28,piVar4);
        FUN_00017dfc(amStack_2c,(message *)&local_28," added");
        nv::Handler::sendUndo((message *)in_r1,in_r2,(string *)amStack_30);
        string::freeptr();
        string::freeptr();
        this = amStack_30;
        nv::message::~message(this);
      }
    }
    nv::message::insert<nv::u32_id>(this,0xfe0001,local_34);
  }
  else {
    (**(code **)(*(int *)in_r1 + 0xd8))();
    (**(code **)(*piVar4 + 4))(piVar4);
  }
  nv::message::message(param_1,amStack_38);
  nv::message::~message(amStack_38);
  return param_1;
}

