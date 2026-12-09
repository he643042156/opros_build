// rea decompile_all
// name: AMap::cmdSetObj
// address: 0x18a68
// body: available
// range: 0x18a68-0x18e53 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00018dc8 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* AMap::cmdSetObj(nv::message const&, unsigned int) */

message * AMap::cmdSetObj(message *param_1,uint param_2)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  undefined4 uVar4;
  message *in_r2;
  undefined4 uVar5;
  bool in_r3;
  int *piVar6;
  message amStack_40 [4];
  message amStack_3c [4];
  int local_38;
  undefined1 auStack_34 [4];
  int local_30 [3];
  
  FUN_00017b60(&local_38);
  if (local_38 == param_2 + 0xac) {
    local_30[0] = 0;
    local_30[1] = 0;
    nv::errorMsg(param_1,0xfe0004,0,0);
    return param_1;
  }
  piVar6 = *(int **)(local_38 + 0x10);
  iVar1 = (**(code **)(*piVar6 + 0x18))(piVar6);
  iVar2 = nv::message::get<nv::u32_id>();
  if (iVar1 != iVar2) {
    uVar4 = DAT_00029448;
    uVar5 = DAT_0002944c;
LAB_00018b04:
    nv::failedMsg(param_1,uVar4,uVar5);
    return param_1;
  }
  local_30[0] = piVar6[1];
  iVar1 = tree_base::find((void *)(param_2 + 0x108));
  iVar2 = nv::message::get<nv::u32_id>();
  if ((-1 < iVar2) && (iVar1 != param_2 + 0x10c)) {
    uVar4 = DAT_00029450;
    uVar5 = DAT_00029454;
    goto LAB_00018b04;
  }
  iVar1 = FUN_00017b2c(piVar6);
  if (iVar1 == 0) {
    iVar1 = (**(code **)(*piVar6 + 0xc))(piVar6);
  }
  else {
    iVar1 = 0;
  }
  nv::message::message(amStack_3c);
  piVar3 = (int *)(**(code **)(*(int *)param_2 + 0xa4))(param_2);
  (**(code **)(*(int *)param_2 + 0xa8))(param_2,piVar3,piVar6);
  iVar2 = (**(code **)(*(int *)param_2 + 0xdc))(param_2);
  if (iVar2 == 0) {
    if (iVar1 != 0) {
      (**(code **)(*piVar6 + 0x20))(piVar6,amStack_3c,5);
    }
    (**(code **)(*piVar6 + 0x24))(piVar6);
    if (iVar1 == 0) goto LAB_00018c28;
    nv::message::message((message *)local_30);
    (**(code **)(*piVar6 + 0x20))(piVar6,(message *)local_30,5);
    nv::message::exclude(amStack_3c);
  }
  else {
    nv::message::message((message *)local_30);
    (**(code **)(*piVar6 + 0x20))(piVar6,(message *)local_30,0x80000005);
    nv::merge((message *)local_30,in_r2,amStack_3c);
    (**(code **)(*piVar6 + 0x24))(piVar6,(message *)local_30,5);
  }
  nv::message::~message((message *)local_30);
LAB_00018c28:
  (**(code **)(*(int *)param_2 + 0xb8))(amStack_40,param_2,piVar3,piVar6);
  iVar2 = nv::isError(amStack_40,(uint *)0x0,(string *)0x0);
  if (iVar2 == 0) {
    iVar2 = (**(code **)(*piVar6 + 8))(piVar6);
    if (iVar2 == 0) {
      iVar2 = (**(code **)(*piVar3 + 8))(piVar3);
      if (iVar2 != 0) {
        removeObj(param_2);
      }
    }
    else {
      storeObj((Object *)param_2);
    }
    (**(code **)(*(int *)param_2 + 0xc4))(param_2,piVar3,piVar6);
    iVar2 = (**(code **)(*piVar6 + 0x10))(piVar6);
    if (iVar2 != 0) {
      nv::message::message((message *)local_30);
      nv::Handler::notifyChange(param_2,in_r3,(void *)0x0,(message *)0x0);
      nv::message::~message((message *)local_30);
    }
    if ((iVar1 != 0) && (iVar1 = (**(code **)(*piVar6 + 0xc))(piVar6), iVar1 != 0)) {
      nv::message::insert<nv::u32_id>(iVar1,0xff0007,0xfe0003);
      nv::message::insert<nv::u32_id>(iVar1,0xfe0001);
      (**(code **)(*piVar6 + 0x14))((message *)local_30,piVar6);
      FUN_00017dfc(auStack_34,(message *)local_30," changed");
      nv::Handler::sendUndo((message *)param_2,in_r2,(string *)amStack_3c);
      string::freeptr();
      string::freeptr();
    }
  }
  else {
    (**(code **)(*(int *)param_2 + 0xa8))(param_2,piVar6,piVar3);
  }
  if (piVar3 != (int *)0x0) {
    (**(code **)(*piVar3 + 4))(piVar3);
  }
  nv::message::message(param_1,amStack_40);
  nv::message::~message(amStack_40);
  nv::message::~message(amStack_3c);
  return param_1;
}

