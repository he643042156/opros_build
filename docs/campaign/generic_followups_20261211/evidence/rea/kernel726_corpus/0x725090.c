// rea decompile_all
// name: FUN_00725090
// address: 0x725090
// body: available
// range: 0x725090-0x725213 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined4 FUN_00725090(long param_1,int param_2,undefined8 param_3)

{
  undefined4 uVar1;
  long lVar2;
  long lVar3;
  undefined8 *puVar4;
  int iVar5;
  undefined8 uVar6;
  undefined8 local_64;
  undefined8 local_5c;
  undefined8 local_54;
  undefined8 uStack_4c;
  undefined8 uStack_44;
  undefined8 local_3c;
  undefined8 uStack_34;
  undefined8 local_20;
  undefined8 uStack_18;
  undefined4 local_c;
  undefined4 local_8;
  undefined4 local_4;
  
  iVar5 = *(int *)(param_1 + 1000);
  if (iVar5 == 0) {
    iVar5 = 0xfe;
  }
  lVar2 = FUN_007218f8(*(undefined8 *)(param_1 + 0x30),iVar5);
  if (lVar2 == 0) {
    return 0xfffffffe;
  }
  if (param_2 == 0x89e0) {
    lVar3 = FUN_00722034(&local_64,param_3,0x14);
    if (lVar3 != 0) {
      return 0xfffffff2;
    }
    if (*(int *)(lVar2 + 0x118) <= (int)(uint)(ushort)local_64) {
      return 0xffffffea;
    }
    local_64 = CONCAT62(local_64._2_6_,
                        (ushort)local_64 &
                        -(ushort)((local_64 & 0xffff) < (ulong)(long)*(int *)(lVar2 + 0x118)));
    FUN_00722558();
    lVar2 = FUN_006d299c(lVar2,local_64 & 0xffff);
    if (lVar2 == 0) {
      FUN_007225cc();
      return 0xffffff9d;
    }
    local_64 = CONCAT44((int)*(undefined8 *)(lVar2 + 0x30),(undefined4)local_64);
    local_5c = CONCAT44((int)*(undefined8 *)(lVar2 + 0x20),(int)*(undefined8 *)(lVar2 + 0x38));
    local_54 = CONCAT44(local_54._4_4_,(int)*(undefined8 *)(lVar2 + 0x28));
    FUN_007225cc();
    puVar4 = &local_64;
    uVar6 = 0x14;
  }
  else {
    if (param_2 != 0x89e1) {
      return 0xfffffdfd;
    }
    lVar3 = FUN_00722034(&uStack_44,param_3,0x44);
    if (lVar3 != 0) {
      return 0xfffffff2;
    }
    local_64 = local_20;
    local_5c = uStack_18;
    local_54 = local_3c;
    uStack_4c = uStack_34;
    lVar2 = FUN_006d2c88(lVar2,&local_64,0xffffffff);
    if (lVar2 == 0) {
      return 0xffffff9d;
    }
    local_c = (undefined4)*(undefined8 *)(lVar2 + 0x30);
    local_8 = (undefined4)*(undefined8 *)(lVar2 + 0x28);
    local_4 = (undefined4)*(undefined8 *)(lVar2 + 0x38);
    uVar6 = 0x44;
    puVar4 = &uStack_44;
  }
  lVar2 = FUN_007220b8(param_3,puVar4,uVar6);
  uVar1 = 0xfffffff2;
  if (lVar2 == 0) {
    uVar1 = 0;
  }
  return uVar1;
}

