// rea decompile_all
// name: mv88e6xxx_phy_sfp_set_settings
// address: 0x102d68
// body: available
// range: 0x102d68-0x102e57 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x102dfc to 0x102790 FUN_00102790 (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void mv88e6xxx_phy_sfp_set_settings(long param_1,long param_2)

{
  char cVar1;
  int iVar2;
  long lVar3;
  undefined8 uVar4;
  
  lVar3 = *(long *)(param_1 + 0x20);
  cVar1 = *(char *)(param_2 + 0x13);
  uVar4 = *(undefined8 *)(lVar3 + 0xf90);
  if ((((*(ulong *)(param_2 + 0x48) >> 0x2a & 1) == 0) &&
      ((*(ulong *)(param_2 + 0x48) >> 0x2b & 1) == 0)) &&
     (((uint)*(undefined8 *)(param_2 + 0x48) >> 0xc & 1) == 0)) {
    iVar2 = 0xc;
    if ((*(ulong *)(param_2 + 0x48) >> 0x30 & 1) == 0) {
      if ((cVar1 == '\0') &&
         (((*(ulong *)(param_2 + 0x48) >> 0x2f & 1) != 0 ||
          (((uint)*(undefined8 *)(param_2 + 0x48) >> 0xf & 1) != 0)))) {
        iVar2 = 0xb;
      }
      else {
        iVar2 = 9;
        if ((*(ulong *)(param_2 + 0x48) >> 0x29 & 1) == 0) {
          iVar2 = 10 - ((uint)*(undefined8 *)(param_2 + 0x48) >> 0x11 & 1);
        }
      }
    }
  }
  else {
    iVar2 = 0xd;
  }
  FUN_00102b28(uVar4,*(undefined2 *)(lVar3 + 0xf8a),iVar2,cVar1 != '\0');
  FUN_00102a60(uVar4,*(undefined2 *)(lVar3 + 0xf8a),4,0x2000,0x1800,
               (uint)(cVar1 == '\x01') << 0xc | 0xffff8140);
  FUN_001018a8(uVar4,*(undefined2 *)(lVar3 + 0xf8a),1,0x10,0);
  FUN_00102790(lVar3 + 0x880,param_2);
  return;
}

