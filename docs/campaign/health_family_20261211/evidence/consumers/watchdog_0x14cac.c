// rea decompile_all
// name: FUN_00014cac
// address: 0x14cac
// body: available
// range: 0x14cac-0x14e7f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


message * FUN_00014cac(message *param_1,undefined4 *param_2,int param_3,int param_4)

{
  uint uVar1;
  int iVar2;
  undefined4 uVar3;
  function *pfVar4;
  undefined4 *puVar6;
  undefined4 *puVar5;
  undefined4 *puVar7;
  undefined4 *__s;
  int iVar8;
  uint uVar9;
  message *pmStack_28;
  undefined4 *puStack_24;
  int iStack_20;
  
  pmStack_28 = param_1;
  puStack_24 = param_2;
  iStack_20 = param_3;
  uVar1 = FUN_00013fcc(param_2 + 0x2d,*(undefined1 *)(param_4 + 8));
  if (param_3 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = (uVar1 ^ 1) & 1;
  }
  if (uVar1 == 0) {
    __s = param_2 + 0x30;
    iVar8 = *(int *)(param_4 + 0x1c);
    iVar2 = IPAddr6::empty();
    if (iVar2 == 0) {
      iVar2 = IPAddr6::empty();
      if (iVar2 != 0) {
        uVar3 = nv::getRunner();
        pmStack_28 = (message *)FUN_0001432c;
        puStack_24 = __s;
        nv::ThinRunner::addTimer(uVar3,1000,&pmStack_28);
        FUN_00013984(&pmStack_28);
      }
      iVar2 = memcmp(__s,(undefined4 *)(param_4 + 0xc),0x10);
      if ((iVar2 != 0) || (iVar8 != param_2[0x34])) {
        param_2[0x35] = 0;
      }
      puVar5 = (undefined4 *)(param_4 + 0xc);
      puVar7 = __s;
      do {
        puVar6 = puVar5 + 1;
        *puVar7 = *puVar5;
        puVar5 = puVar6;
        puVar7 = puVar7 + 1;
      } while (puVar6 != (undefined4 *)(param_4 + 0x1c));
      param_2[0x34] = iVar8;
    }
    else {
      iVar2 = IPAddr6::empty();
      if (iVar2 == 0) {
        pfVar4 = (function *)nv::getRunner();
        pmStack_28 = (message *)FUN_0001432c;
        puStack_24 = __s;
        nv::ThinRunner::removeTimer(pfVar4);
        FUN_00013984(&pmStack_28);
      }
      memset(__s,0,0x10);
      if (param_2[0x38] != -1) {
        uVar1 = nv::getLooper();
        nv::Handler::cancelPost(uVar1);
      }
      param_2[0x38] = 0xffffffff;
    }
    uVar9 = *(uint *)(param_4 + 0x20);
    iVar2 = *(int *)(param_4 + 0x24);
    uVar1 = nv::getJiffies();
    param_2[0x36] = uVar9;
    if (uVar1 < uVar9) {
      param_2[0x35] = 0;
    }
    if (iVar2 != param_2[0x37]) {
      param_2[0x37] = iVar2;
      iVar2 = IPAddr6::empty();
      if (iVar2 == 0) {
        pfVar4 = (function *)nv::getRunner();
        pmStack_28 = (message *)FUN_0001432c;
        puStack_24 = __s;
        nv::ThinRunner::removeTimer(pfVar4);
        FUN_00013984(&pmStack_28);
        FUN_0001432c(__s);
      }
    }
    FUN_0001461c(param_2 + 0x39,*(undefined1 *)(param_4 + 0x28));
    if (param_2[0x41] != 0) {
      FUN_000138e4();
    }
    param_2[0x41] = 0;
    nv::message::message(param_1);
  }
  else {
    nv::message::message(param_1,(message *)&DAT_00018304);
  }
  return param_1;
}

