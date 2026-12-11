// rea decompile_all
// name: FUN_00017b78
// address: 0x17b78
// body: available
// range: 0x17b78-0x17c93 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_00017b78(undefined4 param_1,uint param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 *puVar3;
  int local_48;
  undefined4 *puStack_44;
  undefined4 *puStack_40;
  int local_3c [2];
  int local_34 [7];
  
  FUN_00017040("all-leds",param_2 ^ 1);
  FUN_00017040("all-sfp-leds",param_2 ^ 1);
  iVar2 = DAT_00025464;
  tree_base::tree_base
            ((tree_base *)local_34,(_func_bool_void_ptr_void_ptr_void_ptr *)&LAB_00015dd0,0xc,
             (void *)0x0);
  if (3 < *(uint *)(iVar2 + 0x188)) {
    tree_base::copy_over
              ((tree_base *)local_34,(_func_tree_node_base_ptr_tree_node_base_ptr *)(iVar2 + 0x184))
    ;
  }
  if (local_34[0] != 0) {
    FUN_0001773c(&puStack_44,DAT_00025464,local_34);
    puVar3 = puStack_44;
    while (iVar2 = DAT_00025464, puStack_40 != puVar3) {
      uVar1 = *puVar3;
      puVar3 = puVar3 + 1;
      FUN_000155ec(local_3c,DAT_00025464,uVar1);
      if (local_3c[0] != iVar2 + 0xac) {
        FUN_00016034(&local_48,*(undefined4 *)(local_3c[0] + 0x10));
        iVar2 = iVar2 + 0x128;
        if (param_2 == 0) {
          FUN_00017b60(iVar2,&local_48);
        }
        else {
          FUN_00017040(local_48 + 4,0);
          FUN_00016c60(local_3c,iVar2,&local_48);
        }
        string::freeptr();
      }
    }
    FUN_000171e4(&puStack_44);
  }
  FUN_00017b6c(local_34);
  return;
}

