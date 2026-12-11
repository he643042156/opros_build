// rea decompile_all
// name: FUN_00432fe0
// address: 0x432fe0
// body: available
// range: 0x432fe0-0x433323 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 0a978af0c58490aaaeae1a8f88746df96a8036d49158d00388bf97f4b638132d
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_00432fe0(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  string asStack_60 [8];
  undefined1 auStack_58 [8];
  undefined4 local_50;
  undefined4 local_4c;
  int *local_48;
  int *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  int *local_38 [2];
  int local_30;
  
  FUN_004128f0(asStack_60,param_1 + 0xc);
  nv::message::insert<nv::u32_array_id>(param_2,1,asStack_60);
  FUN_0040962c(asStack_60);
  nv::message::insert<nv::u32_id>(param_2,2,*(undefined4 *)(param_1 + 0x14));
  nv::message::insert<nv::u32_array_id>(param_2,3,param_1 + 0x18);
  nv::message::insert<nv::u32_array_id>(param_2,4,param_1 + 0x20);
  nv::message::insert<nv::u32_array_id>(param_2,5,param_1 + 0x28);
  nv::message::insert<nv::u32_array_id>(param_2,6,param_1 + 0x30);
  nv::message::insert<nv::u32_array_id>(param_2,7,param_1 + 0x38);
  nv::message::insert<nv::bool_id>(param_2,0xfe000a,*(undefined1 *)(param_1 + 0x48));
  nv::message::insert<nv::bool_id>(param_2,0xfe0007,*(int *)(param_1 + 0x4c) != 0);
  nv::message::insert<nv::string_id>(param_2,0xfe0009,param_1 + 0x40);
  local_40 = 0;
  local_3c = 0;
  if (**(int **)(param_1 + 0x44) != 0) {
    FUN_00435a4c(&local_40,param_1 + 0x44);
  }
  string::string((string *)local_38);
  iVar1 = FUN_0042bdc0(DAT_0045eed8,*(undefined4 *)(param_1 + 0x14));
  if ((iVar1 != 0) && (*(char *)(iVar1 + 0x1c) != '\0')) {
    if (*(char *)(iVar1 + 0x68) != '\0') {
      FUN_00412594(auStack_58,param_1 + 0x18);
      FUN_00412594(asStack_60,param_1 + 0x28);
      FUN_0042b4ac(&local_48,auStack_58,asStack_60);
      FUN_0040962c(asStack_60);
      FUN_0040962c(auStack_58);
      FUN_00412594(auStack_58,param_1 + 0x20);
      FUN_00412594(asStack_60,param_1 + 0x30);
      FUN_0042b4ac(&local_50,auStack_58,asStack_60);
      FUN_00409574(&local_48,local_44,local_50,local_4c);
      FUN_0040962c(&local_50);
      FUN_0040962c(asStack_60);
      FUN_0040962c(auStack_58);
      for (piVar3 = local_48; local_44 != piVar3; piVar3 = piVar3 + 1) {
        iVar4 = *piVar3;
        if (0xff < iVar4 + 0xfe000000U) {
          local_30 = FUN_00411958(DAT_0045eee4,iVar4);
          iVar2 = FUN_0042bdc0(DAT_0045eed8,iVar4);
          if (((local_30 == 0) && (iVar2 == 0)) &&
             (iVar4 = FUN_00411780(DAT_0045ee7c,iVar4), iVar4 != 0)) {
            if (*local_38[0] != 0) {
              string::push_back((char)local_38);
            }
            string::append((string *)local_38);
          }
        }
      }
      if (*local_38[0] != 0) {
        string::append((char *)local_38);
        FUN_00435a4c(&local_40,local_38);
      }
      FUN_0040962c(&local_48);
      if ((*(char *)(iVar1 + 0x1c) == '\0') || (*(char *)(iVar1 + 0x68) != '\0')) goto LAB_00433250;
    }
    string::string(asStack_60,"vlan-filtering is disabled");
    FUN_0042cb8c(&local_40,asStack_60);
    string::freeptr();
  }
LAB_00433250:
  nv::message::insert<nv::string_array_id>(param_2,0xfe001c,&local_40);
  string::freeptr();
  FUN_00411e28(&local_40);
  return;
}

