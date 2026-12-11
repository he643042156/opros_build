// rea decompile_all
// name: FUN_0003557c
// address: 0x3557c
// body: available
// range: 0x3557c-0x35923 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0003557c(int *param_1,int *param_2)

{
  int iVar1;
  undefined4 uVar2;
  ostream *poVar3;
  int *piVar4;
  int iVar5;
  code *pcVar6;
  int *piVar7;
  int *local_34;
  int *local_30;
  int *local_2c;
  int *local_28;
  int *local_24;
  int *local_20;
  int *local_1c;
  
  iVar1 = FUN_0001819c(*param_2,param_1);
  if (iVar1 == 0) {
    local_24 = (int *)param_1[0x46];
    while (local_24 != param_1 + 0x45) {
      if ((*(char *)(local_24[3] + 0x70) != '\0') &&
         (*(int *)(local_24[3] + 0x7c) == *(int *)(*param_2 + 0x24))) {
        FUN_0002d064();
      }
      tree_iterator_base::incr();
    }
  }
  else {
    uVar2 = operator<<((ostream *)cout,"HW: switchDisable: ");
    poVar3 = (ostream *)operator<<(uVar2,*(int *)(param_1[1] + 0x38) + 4);
    uVar2 = operator<<(poVar3,":");
    poVar3 = (ostream *)FUN_00017ef8(uVar2,*(int *)(*param_2 + 0x24) + 0x18);
    endl(poVar3);
    piVar4 = (int *)*param_2;
    if ((*(uint *)(piVar4[9] + 0x3c) & 0x10) != 0) {
      (**(code **)(*piVar4 + 0x34))(piVar4,param_1,0);
    }
    local_24 = (int *)param_1[0x46];
    while (local_24 != param_1 + 0x45) {
      if ((*(char *)(local_24[3] + 0x70) != '\0') &&
         (*(int *)(local_24[3] + 0x7c) == *(int *)(*param_2 + 0x24))) {
        FUN_0002d064();
      }
      tree_iterator_base::incr();
    }
    (**(code **)(*(int *)*param_2 + 0x20))();
    local_20 = (int *)(uint)*(byte *)(param_1 + 0x1a);
    if ((local_20 == (int *)0x0) &&
       (piVar4 = (int *)*param_2, (*(uint *)(piVar4[9] + 0x3c) & 0x10) != 0)) {
      pcVar6 = *(code **)(*piVar4 + 0x30);
      FUN_0001a4a4(&local_2c,&DAT_00054f0c);
      local_34 = local_20;
      local_30 = local_20;
      FUN_0001a6b0(&local_34,&local_2c);
      local_24 = local_20;
      local_1c = local_20;
      (*pcVar6)(piVar4,param_1,&local_34,&local_24,0);
      FUN_0001a53c(&local_20);
      FUN_0001a53c(&local_34);
      FUN_0001a500(&local_2c);
    }
    iVar1 = DAT_0005b5f8;
    piVar4 = (int *)*param_2;
    local_20 = (int *)param_2[1];
    local_24 = piVar4;
    FUN_0002925c(&local_24);
    iVar5 = FUN_00021f14(piVar4[9]);
    if (iVar5 != 0) {
      (**(code **)(*piVar4 + 0x48))(piVar4);
    }
    if (*(char *)(iVar1 + 0x144) != '\0') {
      FUN_0002dfec(iVar1,piVar4);
    }
    if (*(int *)(iVar1 + 0x18c) != 0) {
      local_2c = (int *)0x0;
      nv::Timer::operator=((Timer *)(iVar1 + 0x18c),(Timer *)&local_2c);
      nv::Timer::~Timer((Timer *)&local_2c);
    }
    piVar7 = *(int **)(iVar1 + 0x184);
    while (piVar7 != *(int **)(iVar1 + 0x188)) {
      if (*(int *)(*piVar7 + 0x24) == piVar4[9]) {
        FUN_0002b1a0(iVar1 + 0x184);
        break;
      }
      piVar7 = piVar7 + 2;
    }
    FUN_000291ec(&local_24);
    iVar1 = DAT_0005b5fc;
    piVar4 = (int *)*param_2;
    piVar7 = (int *)param_2[1];
    local_2c = piVar4;
    local_28 = piVar7;
    FUN_0002925c(&local_2c);
    iVar5 = FUN_00021f14(piVar4[9]);
    if (iVar5 != 0) {
      local_24 = piVar4;
      local_20 = piVar7;
      FUN_0002925c(&local_24);
      FUN_0004eac8(iVar1,&local_24,piVar4[1],0,0);
      FUN_000291ec(&local_24);
      piVar7 = *(int **)(iVar1 + 0x11c);
      while (piVar7 != *(int **)(iVar1 + 0x120)) {
        if (*(int *)(*piVar7 + 0x24) == piVar4[9]) {
          FUN_0002b1a0(iVar1 + 0x11c);
          break;
        }
        piVar7 = piVar7 + 2;
      }
      if ((*(int *)(iVar1 + 0x11c) == *(int *)(iVar1 + 0x120)) && (*(char *)(iVar1 + 0x110) != '\0')
         ) {
        *(undefined1 *)(iVar1 + 0x110) = 0;
        piVar4 = DAT_0005b6c0;
        if (*DAT_0005b6c0 != 0) {
          local_24 = (int *)0x1a;
          setsockopt(*(int *)(*DAT_0005b6c0 + 0x10),0x10e,2,&local_24,4);
        }
        FUN_0002ac94(piVar4 + 1);
        FUN_0001a1f0(piVar4 + 3);
      }
    }
    FUN_000291ec(&local_2c);
    local_24 = param_1;
    tree_base::erase((void *)(*param_2 + 8),(_func_void_tree_node_base_ptr *)&local_24);
  }
  return;
}

