// rea decompile_all
// name: FUN_004199b4
// address: 0x4199b4
// body: available
// range: 0x4199b4-0x419a93 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 0a978af0c58490aaaeae1a8f88746df96a8036d49158d00388bf97f4b638132d
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_004199b4(int param_1)

{
  byte bVar1;
  char cVar2;
  uint uVar3;
  int iVar4;
  uint uVar5;
  byte bVar6;
  undefined4 local_10;
  
  iVar4 = *(int *)(param_1 + 4);
  local_10._0_2_ = 0;
  if (*(char *)(iVar4 + 0x68) != '\0') {
    local_10._0_2_ = (undefined2)*(undefined4 *)(iVar4 + 0x80);
  }
  local_10 = CONCAT12((*(int *)(iVar4 + 0x28) != 0) << 1 | 1U | *(char *)(iVar4 + 0x68) << 2 |
                      *(char *)(iVar4 + 0x32) << 3 | *(char *)(iVar4 + 0x84) << 4,
                      (undefined2)local_10) & 0xff1fffff;
  uVar3 = FUN_00440658(iVar4,0);
  iVar4 = *(int *)(param_1 + 4);
  if (uVar3 == 0) {
    uVar3 = (uint)*(byte *)(iVar4 + 0xfa);
  }
  uVar5 = (uint)*(byte *)(iVar4 + 0xfb);
  bVar6 = (byte)(uVar3 << 5);
  cVar2 = FUN_00419998(iVar4 + 0x134);
  bVar1 = local_10._2_1_ & 0x1f;
  local_10._0_3_ = CONCAT12((byte)(uVar5 << 6) | bVar6 | cVar2 << 7 | bVar1,(undefined2)local_10);
  FUN_00440570(*(int *)(param_1 + 0x24) + 0x18,0x89fe,2,&local_10);
  return;
}

