// rea decompile_all
// name: FUN_00032b90
// address: 0x32b90
// body: available
// range: 0x32b90-0x32dbb inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00032d84 */
/* WARNING: Restarted to delay deadcode elimination for space: register */

void FUN_00032b90(int *param_1)

{
  int iVar1;
  int iVar2;
  ushort uVar3;
  int *piVar4;
  undefined4 uVar5;
  undefined2 uVar6;
  int iVar7;
  int local_38;
  message amStack_34 [4];
  uchar *local_30;
  uchar *local_2c;
  undefined1 local_28 [4];
  undefined4 uStack_24;
  
  iVar1 = FUN_0002979c(DAT_0005b5f4,*(undefined4 *)(*param_1 + 0x14));
  if ((iVar1 != 0) &&
     (iVar1 = (**(code **)(**(int **)(iVar1 + 0x48) + 4))(), *(int *)(iVar1 + 0x228) == 3)) {
    uVar6 = 0;
    local_30 = (uchar *)0x0;
    local_2c = (uchar *)0x0;
    iVar7 = 0;
    iVar1 = FUN_000296e0(param_1,8);
    while (iVar1 != 0) {
      if ((*(ushort *)(iVar1 + 2) & 0x7fff) == 3) {
        local_38 = iVar1;
        for (iVar2 = FUN_00029648(&local_38); iVar2 != 0; iVar2 = FUN_0002968c(&local_38,iVar2)) {
          uVar3 = *(ushort *)(iVar2 + 2) & 0x7fff;
          if (uVar3 == 1) {
            vector<unsigned_char>::insert((uchar *)&local_30,local_2c,(uchar *)(iVar2 + 4));
          }
          else if (uVar3 == 2) {
            iVar7 = *(int *)(iVar2 + 4);
          }
          else if (uVar3 == 3) {
            uVar6 = *(undefined2 *)(iVar2 + 4);
          }
          local_38 = iVar1;
        }
      }
      local_38 = iVar1;
      iVar1 = FUN_00029730(param_1,iVar1);
      local_38 = iVar1;
    }
    if ((((iVar7 != 0) && (local_2c != local_30)) &&
        (iVar1 = FUN_0002979c(DAT_0005b5f4,iVar7), iVar1 != 0)) &&
       (((*(int *)(iVar1 + 0x48) != 0 && (*(int *)(iVar1 + 4) == 0x28)) &&
        (*(int *)(iVar1 + 0x68) != 0)))) {
      iVar7 = *(int *)(*(int *)(*(int *)(iVar1 + 0x48) + 0xa8) + 0x13c);
      for (piVar4 = *(int **)(iVar7 + 0x128); *(int **)(iVar7 + 300) != piVar4; piVar4 = piVar4 + 8)
      {
        if (*(int *)(iVar1 + 0x68) == *piVar4) {
          if (*(char *)((int)piVar4 + 0x1b) != '\0') {
            nv::message::message(amStack_34);
            nv::message::operator[]<nv::u32_id>(local_28,amStack_34,1);
            FUN_000314c0(local_28,5);
            uVar5 = *(undefined4 *)(iVar1 + 0x68);
            nv::message::operator[]<nv::u32_id>(local_28,amStack_34,2);
            FUN_000314c0(local_28,uVar5);
            nv::message::operator[]<nv::raw_id>(local_28,amStack_34);
            nv::message::insert<nv::raw_id>(local_28,uStack_24,&local_30);
            nv::message::operator[]<nv::u32_id>(local_28,amStack_34,3);
            FUN_000314c0(local_28,uVar6);
            FUN_0004a6b4(iVar7,amStack_34);
            nv::message::~message(amStack_34);
          }
          break;
        }
      }
    }
    FUN_00019ad8(&local_30);
  }
  return;
}

