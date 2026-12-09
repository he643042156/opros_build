// rea decompile_all
// name: AMap::cmdGetAll
// address: 0x19b9c
// body: available
// range: 0x19b9c-0x19deb inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00019c74 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* AMap::cmdGetAll(nv::message const&, unsigned int, unsigned int) */

message * AMap::cmdGetAll(message *param_1,uint param_2,uint param_3)

{
  undefined4 *puVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  int in_r3;
  uint uVar5;
  int iVar6;
  uint uVar7;
  bool bVar8;
  uint in_stack_00000000;
  message amStack_3c [4];
  int local_38;
  message amStack_34 [4];
  uint local_30;
  uint local_2c;
  int local_28;
  int local_24;
  
  local_38 = *(int *)(param_2 + 0xb0);
  iVar6 = param_2 + 0xac;
  if (in_r3 != -1) {
    puVar1 = (undefined4 *)FUN_00017b60(&local_28);
    local_38 = local_28;
    if (local_28 == iVar6) {
      local_28 = 0;
      local_24 = 0;
      nv::errorMsg(param_1,0xfe0004,*puVar1,puVar1[1]);
      return param_1;
    }
  }
  if (999 < in_stack_00000000) {
    in_stack_00000000 = 1000;
  }
  uVar2 = nv::message::get<nv::u32_id>(param_3,0xfe000c,5);
  nv::message::message(amStack_3c);
  if ((uVar2 & 0x20000000) != 0) {
    (**(code **)(*(int *)param_2 + 0xac))(&local_30,param_2);
    local_28 = 0;
    local_24 = 0;
    nv::message::flatten((vector *)&local_30);
    nv::message::insert<nv::message_id>((vector *)&local_30,0xfe001d,&local_28);
    FUN_0001993c(&local_28);
    nv::message::~message((message *)&local_30);
  }
  uVar5 = 0;
  uVar7 = 0;
  local_30 = 0;
  local_2c = 0;
  while( true ) {
    if ((uVar5 == in_stack_00000000) || (local_38 == iVar6)) goto LAB_00019d64;
    nv::message::message(amStack_34);
    nv::message::insert<nv::u32_id>
              (amStack_34,0xfe0001,*(undefined4 *)(*(int *)(local_38 + 0x10) + 4));
    iVar3 = FUN_00017b2c(*(undefined4 *)(local_38 + 0x10));
    if (iVar3 != 0) {
      uVar4 = (**(code **)(**(int **)(local_38 + 0x10) + 0x18))();
      nv::message::insert<nv::u32_id>(uVar4,0xff001e,uVar4);
    }
    (**(code **)(**(int **)(local_38 + 0x10) + 0x20))
              (*(int **)(local_38 + 0x10),amStack_34,uVar2 & 0x7fffffff);
    local_28 = 0;
    local_24 = 0;
    nv::message::flatten((vector *)amStack_34);
    uVar7 = uVar7 + (local_24 - local_28);
    bVar8 = local_2c <= local_30;
    if (local_30 != local_2c) {
      bVar8 = 0x3fff < uVar7;
    }
    if (bVar8 && (local_30 != local_2c && uVar7 != 0x4000)) break;
    FUN_00019a88(&local_30,&local_28);
    FUN_0001993c(&local_28);
    nv::message::~message(amStack_34);
    uVar5 = uVar5 + 1;
    tree_iterator_base::incr();
  }
  FUN_0001993c(&local_28);
  nv::message::~message(amStack_34);
LAB_00019d64:
  nv::message::operator[]<nv::message_array_id>(&local_28,amStack_3c,0xfe0002);
  nv::message::insert<nv::message_array_id>(&local_28,local_24,&local_30);
  if (local_38 != iVar6) {
    nv::message::insert<nv::u32_id>
              (&local_28,0xfe0003,*(undefined4 *)(*(int *)(local_38 + 0x10) + 4));
  }
  nv::message::message(param_1,amStack_3c);
  FUN_00019b7c(&local_30);
  nv::message::~message(amStack_3c);
  return param_1;
}

