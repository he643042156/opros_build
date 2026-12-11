// rea decompile_all
// name: mv88e6xxx_phy_sfp_get_settings
// address: 0x100da8
// body: available
// range: 0x100da8-0x100e7b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void mv88e6xxx_phy_sfp_get_settings(long param_1,ushort *param_2)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  ulong uVar4;
  long lVar5;
  long lVar6;
  long lVar7;
  
  lVar6 = *(long *)(param_1 + 0x20);
  lVar5 = *(long *)(lVar6 + 0xf90);
  lVar7 = *(long *)(lVar5 + 0x4f0);
  uVar4 = FUN_00100cb8(lVar5,*(undefined4 *)(param_1 + 8),0);
  *param_2 = (ushort)((*(uint *)(param_2 + 0xe) & 2) == 0 && (uVar4 & 0x800) != 0);
  uVar2 = (uint)(uVar4 >> 8) & 3;
  *(byte *)(param_2 + 8) = (byte)(uVar4 >> 10) & 1;
  if (uVar2 == 3) {
    param_2[6] = 10000;
    param_2[7] = 0;
    bVar1 = *(int *)(lVar5 + 0xc) == 0x23;
  }
  else {
    if (uVar2 == 1) {
      uVar3 = 100;
      goto LAB_00100e14;
    }
    if (uVar2 != 2) {
      uVar3 = 10;
      goto LAB_00100e14;
    }
    param_2[6] = 1000;
    param_2[7] = 0;
    if (*(int *)(lVar5 + 0xc) == 0x23) {
      return;
    }
    bVar1 = *(int *)(lVar7 + ((ulong)*(ushort *)(lVar6 + 0xf8a) + 0x2904) * 4 + 0xc) == 0xb;
  }
  if (!bVar1) {
    return;
  }
  uVar3 = 0x9c4;
LAB_00100e14:
  *(undefined4 *)(param_2 + 6) = uVar3;
  return;
}

