// rea decompile_all
// name: nv::Handler::notifyChange
// address: 0x4422c
// body: available
// range: 0x4422c-0x443e7 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* nv::Handler::notifyChange(unsigned int, bool, void*, nv::message const&) */

void __thiscall
nv::Handler::notifyChange(Handler *this,uint param_1,bool param_2,void *param_3,message *param_4)

{
  bool bVar1;
  int *piVar2;
  undefined4 *puVar3;
  int *piVar4;
  int iVar5;
  message *this_00;
  int *piVar6;
  byte bVar7;
  int *piVar8;
  undefined4 *puVar9;
  undefined4 *puVar10;
  code *local_3c [2];
  int *local_34;
  code *local_30;
  Handler *local_2c;
  
  local_3c[0] = (code *)param_1;
  piVar2 = (int *)FUN_0004b31c(this + 0x4c,&DAT_00088a14);
  if (piVar2[1] != *piVar2) {
    puVar3 = (undefined4 *)FUN_0004b31c(this + 0x4c,&DAT_00088a14);
    bVar1 = false;
    puVar10 = (undefined4 *)puVar3[1];
    bVar7 = 0;
    puVar3 = (undefined4 *)*puVar3;
    while (puVar10 != puVar3) {
      puVar9 = puVar3 + 1;
      piVar2 = (int *)*puVar3;
      puVar3 = puVar9;
      if ((void *)piVar2[3] == param_3) {
        piVar6 = piVar2 + 0xc;
        piVar4 = piVar6;
        piVar8 = (int *)(piVar2[0xc] & 0xfffffffc);
        while (piVar8 != (int *)0x0) {
          if (*(code **)((int)piVar8 + piVar2[0x10]) < local_3c[0]) {
            piVar8 = (int *)piVar8[2];
          }
          else {
            piVar4 = piVar8;
            piVar8 = (int *)piVar8[1];
          }
        }
        if ((piVar6 == piVar4) || (local_3c[0] < *(code **)((int)piVar4 + piVar2[0x10]))) {
          local_30 = local_3c[0];
          local_2c = (Handler *)((uint)local_2c & 0xffffff00);
          local_34 = piVar6;
          piVar4 = (int *)tree_base::insert_unique
                                    (piVar2 + 0xb,piVar6,&local_30,
                                     map_node_move_constr<unsigned_int,bool>,
                                     map_node_move_constr<unsigned_int,bool>);
        }
        *(bool *)(piVar4 + 4) = param_2;
        iVar5 = message::empty(param_4);
        if (iVar5 == 0) {
          this_00 = (message *)FUN_0004f6cc(piVar2 + 0x12,local_3c);
          message::operator=(this_00,param_4);
        }
        if ((99 < *piVar2) && (iVar5 = FUN_0004051c(piVar2), iVar5 == 100)) {
          bVar7 = bVar7 | 1;
        }
        bVar7 = bVar7 | *(byte *)((int)piVar2 + 0x19);
        bVar1 = true;
      }
    }
    if (bVar7 == 0) {
      if ((bVar1) && (*(int *)(this + 0x68) == 0)) {
        local_30 = invokeRequestFlushNotifies;
        local_2c = this;
        Timer::Timer((Timer *)&local_34,0x14,&local_30);
        Timer::operator=((Timer *)(this + 0x68),(Timer *)&local_34);
        Timer::~Timer((Timer *)&local_34);
        FUN_00041998(&local_30);
      }
    }
    else {
      invokeRequestFlushNotifies(this);
    }
  }
  return;
}

