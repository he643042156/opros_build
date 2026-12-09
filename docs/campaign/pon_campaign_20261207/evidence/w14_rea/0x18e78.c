// rea decompile_all
// name: AMap::cmdRemoveObj
// address: 0x18e78
// body: available
// range: 0x18e78-0x1919f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00018fec */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* AMap::cmdRemoveObj(nv::message const&, unsigned int) */

message * AMap::cmdRemoveObj(message *param_1,uint param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  message *in_r2;
  undefined4 uVar7;
  bool in_r3;
  int *piVar8;
  undefined1 auStack_40 [4];
  message amStack_3c [4];
  message amStack_38 [4];
  int local_34;
  int local_30 [3];
  
  FUN_00017b60(&local_34);
  if (local_34 == param_2 + 0xac) {
    local_30[0] = 0;
    local_30[1] = 0;
    nv::errorMsg(param_1,0xfe0004,0,0);
  }
  else {
    piVar8 = *(int **)(local_34 + 0x10);
    iVar1 = (**(code **)(*piVar8 + 0x18))(piVar8);
    iVar2 = nv::message::get<nv::u32_id>();
    if (iVar1 == iVar2) {
      local_30[0] = piVar8[1];
      iVar1 = tree_base::find((void *)(param_2 + 0x108));
      iVar2 = nv::message::get<nv::u32_id>();
      if ((iVar2 < 0) || (iVar1 == param_2 + 0x10c)) {
        iVar2 = (**(code **)(*piVar8 + 8))(piVar8);
        iVar3 = FUN_00017b2c(piVar8);
        if (iVar3 == 0) {
          iVar3 = (**(code **)(*piVar8 + 0xc))(piVar8);
        }
        else {
          iVar3 = 0;
        }
        iVar4 = (**(code **)(*piVar8 + 0x10))(piVar8);
        nv::message::message(amStack_38);
        if (iVar3 != 0) {
          nv::message::insert<nv::u32_id>(amStack_38,0xff0007,0xfe0005);
          nv::message::insert<nv::u32_id>(amStack_38,0xfe0001,piVar8[1]);
          (**(code **)(*piVar8 + 0x20))(piVar8,amStack_38,5);
        }
        (**(code **)(*(int *)param_2 + 0xbc))(amStack_3c,param_2,piVar8);
        iVar5 = nv::isError(amStack_3c,(uint *)0x0,(string *)0x0);
        if (iVar5 == 0) {
          local_30[0] = local_34;
          tree_base::erase(param_2 + 0xa8,local_34,map_node_destr<unsigned_int,Object*>);
          (**(code **)(*(int *)param_2 + 0xd8))(param_2,piVar8[1]);
          if (iVar2 != 0) {
            removeObj(param_2);
          }
          if (iVar1 != param_2 + 0x10c) {
            local_30[0] = iVar1;
            tree_base::erase(param_2 + 0x108,iVar1,set_node_destr<unsigned_int>);
          }
          (**(code **)(*(int *)param_2 + 200))(param_2,piVar8);
          (**(code **)(*piVar8 + 0x14))(auStack_40,piVar8);
          (**(code **)(*piVar8 + 4))(piVar8);
          if (iVar4 != 0) {
            nv::message::message((message *)local_30);
            nv::Handler::notifyChange(param_2,in_r3,(void *)0x0,(message *)0x0);
            nv::message::~message((message *)local_30);
          }
          if (iVar3 != 0) {
            FUN_00017dfc(local_30,auStack_40," removed");
            nv::Handler::sendUndo((message *)param_2,in_r2,(string *)amStack_38);
            string::freeptr();
          }
          nv::message::message(param_1,amStack_3c);
          string::freeptr();
        }
        else {
          nv::message::message(param_1,amStack_3c);
        }
        nv::message::~message(amStack_3c);
        nv::message::~message(amStack_38);
        return param_1;
      }
      uVar6 = DAT_00029458;
      uVar7 = DAT_0002945c;
    }
    else {
      uVar6 = DAT_00029448;
      uVar7 = DAT_0002944c;
    }
    nv::failedMsg(param_1,uVar6,uVar7);
  }
  return param_1;
}

