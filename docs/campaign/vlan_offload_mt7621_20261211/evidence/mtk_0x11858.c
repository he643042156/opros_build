// rea decompile_all
// name: mtk_set_bridge
// address: 0x11858
// body: available
// range: 0x11858-0x11ad3 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 18eaefc2b080e607e5ba34617dfdb4cf6e3b051a70b0a0e41140e6fcb3b33994
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x11acc to 0x110d0 FUN_000110d0 (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Relocatable MIPS ELF: Ghidra assigns each allocated section an analysis address and applies the object's relocations there. Returned addresses are analysis coordinates, not the addresses a kernel or linker would choose at load time.; Undefined symbols (for example kernel exports used by a module) are placed in Ghidra's EXTERNAL block; their definitions are outside this artifact. inspect_native_load_image reports each relocation with Ghidra's status; HI16 entries report PARTIAL because Ghidra applies them together with their paired LO16.; Soft-float o32: Ghidra's MIPS32 compiler specifications model hard-float o32 only. After analysis REA installs a program-specific `__rea_soft_float` prototype, derived from the default o32 model without its floating-point registers and rules, and assigns it to every function, external function and function-pointer definition whose declared types use float or double, so those values keep their types and use integer registers and stack slots.; Soft-float prototype outcome: 0 functions and 0 function-pointer definitions use __rea_soft_float.; Ghidra analysis was seeded before auto-analysis from /home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/rea/seeds/mediatek_switch.tsv (sha256 b3afe83a6bbb27ebf0f9f7887f5be3590fea552ab917d39a3d0b75025cdfd49f: 33 function, 0 code, 0 label entries). Seeded functions, code and names are caller assertions, not Ghidra discoveries.; Seed outcome: 32 functions created, 1 already present, 0 failed; 0 code seeds decoded, 0 failed; 0 labels applied, 0 failed; 0 seeds outside initialized memory.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body ret
// limitations_truncated: true; decompile-index.json keeps the complete list
// pseudocode: provider-specific; not original source


void mtk_set_bridge(int param_1,int *param_2)

{
  undefined4 uVar1;
  int iVar2;
  int *piVar3;
  uint uVar4;
  uint uVar5;
  
  uVar4 = 0;
  if ((*param_2 & 0x40000) != 0) {
    uVar4 = FUN_00010184();
    uVar4 = (uVar4 | *(uint *)(param_1 + 0x74)) << 0x10 | 0x50000001;
  }
  FUN_0001083c(param_1);
  (*(code *)PTR_mtk_read_00015410)(param_1,0x94,uVar4);
  (*(code *)PTR_mtk_read_00015410)(param_1,0x98,0);
  (*(code *)PTR_mtk_read_00015410)(param_1,0x90,0x80001fff);
  piVar3 = (int *)(param_1 + 0x84);
  FUN_0001083c(param_1);
  uVar4 = *(uint *)(param_1 + 0x70);
  for (uVar5 = 0; uVar5 < uVar4; uVar5 = uVar5 + 1) {
    FUN_00010080(param_1,*piVar3 * 0x100 + 0x2004,3,*(byte *)((int)param_2 + 2) >> 1 & 2);
    iVar2 = *piVar3;
    piVar3 = piVar3 + 1;
    FUN_00010080(param_1,iVar2 * 0x100 + 0x2010,0x700,
                 ((*(ushort *)((int)param_2 + 2) & 7) >> 2 ^ 1) << 8);
    uVar4 = *(uint *)(param_1 + 0x70);
  }
  FUN_00011750(param_1);
  FUN_00010080(param_1,0x24,0x70007,0);
  FUN_00010080(param_1,0x28,0x70007,6);
  FUN_00010080(param_1,0x2c,0x70007,0);
  FUN_00010080(param_1,0x30,0x70007,0);
  FUN_00010080(param_1,0x34,0x70007,0);
  if (*param_2 << 10 < 0) {
    uVar1 = FUN_00010184(param_1);
    FUN_0001114c(param_1,3,0xffff,0x180,uVar1,0);
    FUN_0001114c(param_1,4,0xffff,0xc200,uVar1,1);
    FUN_0001114c(param_1,5,0xffff,0x21,uVar1,2);
    FUN_00010fa0(param_1,1,0x38,0,1,1 << (*(uint *)(param_1 + 0x84) & 0x1f),1,0);
    return;
  }
  FUN_000110d0(param_1,3);
  FUN_000110d0(param_1,4);
  FUN_000110d0(param_1,5);
  return;
}

