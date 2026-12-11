// rea decompile_all
// name: switch_pre_start
// address: 0x10cbc
// body: available
// range: 0x10cbc-0x10ecf inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 5a8093a8075596b0f4069a6ceaf2125ed4f9657a7bccbdbf255153b43c8786a2
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Relocatable MIPS ELF: Ghidra assigns each allocated section an analysis address and applies the object's relocations there. Returned addresses are analysis coordinates, not the addresses a kernel or linker would choose at load time.; Undefined symbols (for example kernel exports used by a module) are placed in Ghidra's EXTERNAL block; their definitions are outside this artifact. inspect_native_load_image reports each relocation with Ghidra's status; HI16 entries report PARTIAL because Ghidra applies them together with their paired LO16.; Soft-float o32: Ghidra's MIPS32 compiler specifications model hard-float o32 only. After analysis REA installs a program-specific `__rea_soft_float` prototype, derived from the default o32 model without its floating-point registers and rules, and assigns it to every function, external function and function-pointer definition whose declared types use float or double, so those values keep their types and use integer registers and stack slots.; Soft-float prototype outcome: 0 functions and 0 function-pointer definitions use __rea_soft_float.; Ghidra analysis was seeded before auto-analysis from /home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/rea/seeds/switch_mmips.tsv (sha256 df741dbca76ff35a23b84bb487a6dd71f80a8650a5eb1332e532df1c4369de7e: 15 function, 0 code, 0 label entries). Seeded functions, code and names are caller assertions, not Ghidra discoveries.; Seed outcome: 15 functions created, 0 already present, 0 failed; 0 code seeds decoded, 0 failed; 0 labels applied, 0 failed; 0 seeds outside initialized memory.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int switch_pre_start(int *param_1)

{
  int iVar1;
  int *piVar2;
  uint uVar3;
  int iVar4;
  
  param_1[0xb8e] = 0;
  iVar1 = param_1[0x1b];
  if (*(int *)(iVar1 + 0x1c) == 0) {
    if (param_1[300] != 0) {
      warn_slowpath_fmt("switch.c",0x896,9,0);
      return -0x10;
    }
  }
  else if (param_1[300] == 0) {
    warn_slowpath_fmt("switch.c",0x893,9,0);
    return -0x10;
  }
  if (*(code **)(iVar1 + 0xa4) != (code *)0x0) {
    (**(code **)(iVar1 + 0xa4))(param_1);
    iVar1 = param_1[0x1b];
  }
  if (*(code **)(iVar1 + 0xa8) != (code *)0x0) {
    iVar1 = (**(code **)(iVar1 + 0xa8))(param_1);
    if (iVar1 != 0) {
      return iVar1;
    }
    iVar1 = param_1[0x1b];
  }
  if (*(code **)(iVar1 + 0xb8) != (code *)0x0) {
    (**(code **)(iVar1 + 0xb8))(param_1,*(undefined4 *)(*param_1 + 0x148));
  }
  if (param_1[0x12f] != 0) {
    piVar2 = param_1 + 0x1b5;
    uVar3 = 0;
    do {
      iVar1 = *piVar2;
      uVar3 = uVar3 + 1;
      *(undefined4 *)(iVar1 + 0x698) = 0;
      *(undefined4 *)(iVar1 + 0x6c4) = 0;
      *(undefined4 *)(iVar1 + 0x6e4) = 0;
      *(undefined4 *)(iVar1 + 0x704) = 0;
      *(undefined4 *)(iVar1 + 0x724) = 0;
      piVar2 = piVar2 + 1;
    } while (uVar3 < (uint)param_1[0x12f]);
  }
  iVar1 = *param_1;
  if (*(int *)(iVar1 + 0x244) != 0) {
    piVar2 = param_1 + 0x239;
    uVar3 = 0;
    do {
      *piVar2 = 0;
      uVar3 = uVar3 + 1;
      piVar2[1] = 0;
      piVar2 = piVar2 + 8;
    } while (uVar3 < *(uint *)(iVar1 + 0x244));
  }
  iVar4 = -0xc;
  memset(param_1 + 0xa5a,0,0x100);
  iVar1 = alloc_workqueue("%s_ordered",0xa0002,1,*param_1);
  param_1[0xb89] = iVar1;
  if (iVar1 != 0) {
    param_1[0xb83] = (int)&LAB_00014748;
    iVar4 = register_switchdev_notifier(param_1 + 0xb83);
    if (iVar4 == 0) {
      param_1[0xb86] = (int)FUN_00010ed0;
      iVar4 = register_switchdev_blocking_notifier(param_1 + 0xb86);
      if (iVar4 == 0) {
        return 0;
      }
      printk("Failed to register switchdev blk notifier\n");
      unregister_switchdev_notifier(param_1 + 0xb83);
    }
    else {
      printk("Failed to register switchdev notifier\n");
    }
    destroy_workqueue(param_1[0xb89]);
  }
  return iVar4;
}

