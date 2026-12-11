// rea decompile_all
// name: switch_self_test
// address: 0x10fa0
// body: available
// range: 0x10fa0-0x11223 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 5a8093a8075596b0f4069a6ceaf2125ed4f9657a7bccbdbf255153b43c8786a2
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Relocatable MIPS ELF: Ghidra assigns each allocated section an analysis address and applies the object's relocations there. Returned addresses are analysis coordinates, not the addresses a kernel or linker would choose at load time.; Undefined symbols (for example kernel exports used by a module) are placed in Ghidra's EXTERNAL block; their definitions are outside this artifact. inspect_native_load_image reports each relocation with Ghidra's status; HI16 entries report PARTIAL because Ghidra applies them together with their paired LO16.; Soft-float o32: Ghidra's MIPS32 compiler specifications model hard-float o32 only. After analysis REA installs a program-specific `__rea_soft_float` prototype, derived from the default o32 model without its floating-point registers and rules, and assigns it to every function, external function and function-pointer definition whose declared types use float or double, so those values keep their types and use integer registers and stack slots.; Soft-float prototype outcome: 0 functions and 0 function-pointer definitions use __rea_soft_float.; Ghidra analysis was seeded before auto-analysis from /home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/rea/seeds/switch_mmips.tsv (sha256 df741dbca76ff35a23b84bb487a6dd71f80a8650a5eb1332e532df1c4369de7e: 15 function, 0 code, 0 label entries). Seeded functions, code and names are caller assertions, not Ghidra discoveries.; Seed outcome: 15 functions created, 0 already present, 0 failed; 0 code seeds decoded, 0 failed; 0 labels applied, 0 failed; 0 seeds outside initialized memory.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void switch_self_test(int param_1,int param_2)

{
  code *pcVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 *puVar7;
  int iVar8;
  uint uVar9;
  undefined4 uVar10;
  uint uVar11;
  int *piVar12;
  int iVar13;
  
  pcVar1 = *(code **)(*(int *)(param_1 + 0x6c) + 0xd8);
  if (pcVar1 == (code *)0x0) {
    return;
  }
  uVar4 = *(undefined4 *)(param_2 + 8);
  uVar9 = *(uint *)(param_2 + 4);
  uVar10 = *(undefined4 *)(param_2 + 0x10);
  uVar5 = *(undefined4 *)(param_2 + 0xc);
  if ((uVar9 & 8) != 0) {
    uVar2 = *(uint *)(param_1 + 0x4bc);
    if (uVar2 != 0) {
      piVar12 = (int *)(param_1 + 0x6d4);
      uVar11 = 0;
      do {
        iVar13 = *piVar12;
        if (*(int *)(iVar13 + 0x698) != 0) {
          puVar7 = (undefined4 *)(iVar13 + 0x69c);
          printk(&_LC5,*(undefined2 *)(iVar13 + 0x682));
          do {
            uVar6 = *puVar7;
            puVar7 = puVar7 + 1;
            printk(&_LC6,uVar6);
          } while (puVar7 != (undefined4 *)(iVar13 + 0x6ac));
          printk(&_LC7);
          uVar2 = *(uint *)(param_1 + 0x4bc);
        }
        uVar11 = uVar11 + 1;
        piVar12 = piVar12 + 1;
      } while (uVar11 < uVar2);
    }
    iVar13 = param_1 + 0x2968;
    iVar8 = 0;
    do {
      iVar3 = find_next_bit(iVar13,0x80,0);
      if (iVar3 != 0x80) {
        iVar3 = iVar13 + -0x2968;
        printk(&_LC8,iVar8);
        do {
          puVar7 = (undefined4 *)(iVar3 + 0x2968);
          iVar3 = iVar3 + 4;
          printk(&_LC6,*puVar7);
        } while (iVar3 != iVar13 + -0x2958);
        printk(&_LC7);
      }
      iVar8 = iVar8 + 1;
      iVar13 = iVar13 + 0x10;
    } while (iVar8 != 0x20);
    iVar13 = 0;
    if (*(int *)(*(int *)(param_1 + 0x6c) + 0x20) == 0) {
      pcVar1 = *(code **)(*(int *)(param_1 + 0x6c) + 0xd8);
    }
    else {
      uVar2 = 0;
      do {
        iVar8 = find_next_bit(*(int *)(param_1 + 0x2e00) + iVar13 + 0x14,0x80,0);
        if (iVar8 != 0x80) {
          uVar11 = 0;
          puVar7 = (undefined4 *)(param_1 + 0x4d4);
          printk(&_LC9,uVar2);
          do {
            if ((*(uint *)(*(int *)(param_1 + 0x2e00) + iVar13 + ((int)uVar11 >> 5) * 4 + 0x14) >>
                 (uVar11 & 0x1f) & 1) != 0) {
              printk(&_LC10,*(undefined4 *)*puVar7);
            }
            uVar11 = uVar11 + 1;
            puVar7 = puVar7 + 1;
          } while (uVar11 != 0x80);
          printk(&_LC7);
        }
        uVar2 = uVar2 + 1;
        iVar13 = iVar13 + 0x24;
      } while (uVar2 < *(uint *)(*(int *)(param_1 + 0x6c) + 0x20));
      pcVar1 = *(code **)(*(int *)(param_1 + 0x6c) + 0xd8);
    }
  }
  (*pcVar1)(param_1,uVar9,uVar4,uVar5,uVar10);
  return;
}

