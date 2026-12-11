// rea decompile_all
// name: FUN_0001c238
// address: 0x1c238
// body: available
// range: 0x1c238-0x1c40f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0001c238(int param_1,char *param_2,undefined4 param_3,char *param_4,uint param_5)

{
  uint *puVar1;
  uint uVar2;
  size_t param1;
  int iVar3;
  undefined4 uVar4;
  ostream *poVar5;
  char *pcVar6;
  uint uVar7;
  uint uVar8;
  int local_54 [2];
  ofstream aoStack_4c [28];
  uint local_30;
  
  string::string((string *)local_54,0x40,'\0');
  param1 = string::capacity();
  iVar3 = snprintf((char *)(local_54[0] + 4),param1,"%s%s/trigger","/sys/class/leds/",param_2);
  if (0 < iVar3) {
    string::resize((uint)local_54,(char)iVar3);
  }
  if (**(int **)(param_1 + 0x1a4) == 0) {
    FUN_00016c94(param_1);
  }
  iVar3 = __str_find((char *)(*(uint **)(param_1 + 0x1a4) + 1),**(uint **)(param_1 + 0x1a4),param_4,
                     0,param_5);
  if (iVar3 == -1) {
    uVar4 = operator<<((ostream *)cout,"trigger: ");
    poVar5 = (ostream *)operator<<(uVar4,param_4,param_5);
    uVar4 = operator<<(poVar5," for led: ");
    poVar5 = (ostream *)operator<<(uVar4,param_2,param_3);
    poVar5 = (ostream *)operator<<(poVar5," is not ready");
    endl(poVar5);
    pcVar6 = (char *)FUN_00016f6c(param_1 + 0x144,local_54);
    string::assign(pcVar6,param_4);
    FUN_00019fc4(param_1 + 0x1d4,100);
  }
  else {
    ofstream::ofstream(aoStack_4c,(string *)local_54,0);
    if ((local_30 & 5) == 0) {
      operator<<(aoStack_4c,param_4,param_5);
    }
    else {
      uVar4 = operator<<((ostream *)cerr,"can\'t open: ");
      poVar5 = (ostream *)FUN_00015e40(uVar4,local_54);
      endl(poVar5);
    }
    uVar7 = *(uint *)(param_1 + 0x148) & 0xfffffffc;
    uVar8 = param_1 + 0x148U;
    while (uVar7 != 0) {
      iVar3 = FUN_00015da8(uVar7 + *(int *)(param_1 + 0x158),local_54);
      puVar1 = (uint *)(uVar7 + 4);
      uVar2 = uVar7;
      if (iVar3 != 0) {
        uVar2 = uVar8;
        puVar1 = (uint *)(uVar7 + 8);
      }
      uVar8 = uVar2;
      uVar7 = *puVar1;
    }
    if ((param_1 + 0x148U != uVar8) &&
       (iVar3 = FUN_00015da8(local_54,uVar8 + *(int *)(param_1 + 0x158)), iVar3 == 0)) {
      tree_base::erase(param_1 + 0x144,uVar8,FUN_000160dc);
    }
    ofstream::~ofstream(aoStack_4c);
  }
  string::freeptr();
  return;
}

