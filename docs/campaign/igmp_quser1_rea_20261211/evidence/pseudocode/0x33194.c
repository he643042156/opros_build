// rea decompile_all
// name: FUN_00033194
// address: 0x33194
// body: available
// range: 0x33194-0x33817 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x331d8 to 0x32dc0 FUN_00032dc0 (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_00033194(int param_1,int param_2)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int *piVar7;
  undefined4 uVar8;
  undefined1 *puVar9;
  bool bVar10;
  code *local_3c;
  int *local_38;
  undefined1 *local_34;
  int *local_30;
  undefined1 local_2c [4];
  int *local_28;
  char local_24 [4];
  uint local_20;
  undefined4 local_1c;
  
  *(int *)(param_1 + 0x228) = param_2;
  if (param_2 != 3) {
    if (param_2 == 1) {
      FUN_00032dc0(param_1 + 0x13c,0);
      *(undefined4 *)(param_1 + 0x228) = 2;
    }
    else if (param_2 != 2) {
      tree_base::clear((_func_void_tree_node_base_ptr *)(param_1 + 0x22c));
      FUN_00032dc0(param_1 + 0x13c,0);
      return;
    }
    iVar4 = FUN_00030490(param_1);
    if (iVar4 == 0) {
      return;
    }
    *(undefined4 *)(param_1 + 0x228) = 3;
  }
  puVar1 = malloc(0x130);
  memset(puVar1,0,0x130);
  *puVar1 = &DAT_00054dbc;
  string::string((string *)(puVar1 + 1));
  puVar1[2] = 0;
  puVar1[0xc] = 0;
  puVar1[0xd] = 0;
  puVar1[0xe] = 0;
  puVar1[0xf] = 0;
  list_base::list_base((list_base *)(puVar1 + 0x10));
  puVar1[0x1b] = 0xffffffff;
  puVar1[0x1c] = 0xffffffff;
  puVar1[0x14] = 0;
  puVar1[0x15] = 0;
  puVar1[0x16] = 0x5dc;
  puVar1[0x18] = 0;
  puVar1[0x19] = 0;
  *(undefined1 *)(puVar1 + 0x1a) = 0;
  *puVar1 = &PTR_FUN_00054de4;
  puVar1[0x1d] = 0;
  puVar1[0x1e] = 0;
  puVar1[0x1f] = 0;
  *(undefined2 *)(puVar1 + 0x20) = 0;
  puVar1[0x21] = 0;
  *(undefined1 *)(puVar1 + 0x22) = 0;
  puVar1[0x23] = 0;
  puVar1[0x24] = 0;
  puVar1[0x25] = FUN_00048378;
  puVar1[0x26] = puVar1;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  local_28 = (int *)0x0;
  FUN_0001a1f0(local_2c);
  puVar1[0x28] = &LAB_0004c130;
  puVar1[0x27] = 0;
  puVar1[0x29] = puVar1;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  local_28 = (int *)0x0;
  FUN_0001a1f0(local_2c);
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  puVar2 = malloc(8);
  *puVar2 = &PTR_FUN_00051d5c;
  puVar2[1] = puVar1;
  puVar1[0x2a] = 0;
  puVar1[0x2b] = 0;
  puVar1[0x2c] = puVar2;
  local_28 = (int *)0x0;
  FUN_0001a1f0(local_2c);
  puVar1[0x2d] = 0;
  puVar1[0x2e] = 0;
  puVar1[0x2f] = 0;
  puVar1[0x30] = 0;
  puVar1[0x31] = 0;
  puVar1[0x32] = 0;
  puVar1[0x33] = 0;
  puVar1[0x34] = 0;
  puVar1[0x35] = 0;
  puVar1[0x36] = 0;
  puVar1[0x37] = 0;
  puVar1[0x38] = 0;
  puVar1[0x39] = 0;
  puVar1[0x3a] = 0;
  *(undefined2 *)(puVar1 + 0x3b) = 0;
  *(undefined1 *)((int)puVar1 + 0xee) = 0;
  puVar1[0x3c] = 0;
  puVar1[0x3d] = 0;
  puVar1[0x3e] = FUN_00033900;
  puVar1[0x3f] = puVar1;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  local_28 = (int *)0x0;
  FUN_0001a1f0(local_2c);
  puVar1[0x40] = 0;
  puVar1[0x41] = FUN_00032550;
  puVar1[0x42] = puVar1;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  local_28 = (int *)0x0;
  FUN_0001a1f0(local_2c);
  puVar1[0x43] = 0;
  puVar1[0x44] = FUN_000303cc;
  puVar1[0x45] = puVar1;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  local_28 = (int *)0x0;
  FUN_0001a1f0(local_2c);
  puVar1[0x48] = 0x80;
  puVar1[0x46] = 0;
  puVar1[0x47] = 0;
  puVar1[0x49] = 0;
  puVar1[0x4a] = 0;
  puVar1[0x4b] = 0;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  FUN_00032dc0(param_1 + 0x13c,puVar1);
  FUN_00032dc0(local_2c,0);
  iVar4 = FUN_000215d0(DAT_0005b5f4,*(undefined4 *)(param_1 + 0xfc));
  FUN_00025cb4(*(undefined4 *)(iVar4 + 0x48));
  iVar6 = *(int *)(param_1 + 0x13c);
  *(undefined4 *)(iVar6 + 0x58) = 0x5dc;
  FUN_00031458(iVar6 + 0x30,0x5dc);
  FUN_00031458(iVar6 + 0x38,*(undefined4 *)(iVar6 + 0x58));
  FUN_00031458(iVar6 + 0xc4,3000);
  FUN_000397e8(param_1,iVar4);
  FUN_000198cc(*(undefined4 *)(iVar4 + 0x48));
  FUN_00030fec(DAT_0005b5fc);
  puVar1 = DAT_0005b6c0;
  FUN_00029dd8(DAT_0005b6c0);
  FUN_00029564(*puVar1,0x22);
  FUN_0002fddc(puVar1 + 9);
  puVar1[9] = FUN_00032b90;
  puVar1[10] = FUN_00032b90;
  local_2c._0_2_ = 0;
  local_2c[2] = '\0';
  local_2c[3] = '\0';
  local_28 = (int *)0x0;
  FUN_0002fddc(local_2c);
  piVar7 = *(int **)(param_1 + 0x13c);
  iVar5 = *(int *)(param_1 + 0x100);
  iVar6 = *(int *)(param_1 + 0x104);
  piVar7[0x36] = param_1;
  piVar7[0x37] = iVar4;
  piVar7[0x38] = *(int *)(param_1 + 4);
  piVar7[0x48] = iVar5;
  piVar7[0x3c] = iVar6;
  local_3c = FUN_00035998;
  local_38 = piVar7;
  FUN_0002fe18(piVar7 + 0x33);
  piVar7[0x33] = (int)FUN_00035998;
  iVar4 = *(int *)(iVar4 + 0x30);
  piVar7[0x34] = (int)piVar7;
  local_34 = &LAB_0004bcec;
  bVar10 = DAT_0005b6c4 == '\0';
  piVar7[0x13] = 0x800;
  piVar7[0x17] = 0x800;
  local_30 = piVar7;
  if (bVar10) {
    DAT_0005b6c4 = '\x01';
    uVar3 = time((time_t *)0x0);
    srand(uVar3);
  }
  iVar6 = rand();
  uVar3 = piVar7[0x13];
  piVar7[3] = iVar6;
  piVar7[4] = iVar6;
  if (uVar3 < 0x5b5) {
    piVar7[0xb] = uVar3;
  }
  else {
    piVar7[0xb] = 0x5b4;
  }
  piVar7[5] = iVar6 + 1;
  piVar7[10] = uVar3;
  piVar7[6] = 0;
  piVar7[7] = 0;
  piVar7[8] = 0;
  piVar7[9] = 0;
  piVar7[0x11] = 100;
  piVar7[0x12] = 0;
  *(undefined1 *)(piVar7 + 0x1a) = 0;
  uVar3 = if_nametoindex((char *)(iVar4 + 4));
  if (uVar3 != 0) {
    iVar4 = piVar7[0x1b];
    if (iVar4 == -1) {
      iVar4 = socket(0x11,2,0xb588);
      piVar7[0x1b] = iVar4;
      if (iVar4 == -1) goto LAB_000335b4;
    }
    local_24[0] = '\0';
    local_24[1] = '\0';
    local_24[2] = '\0';
    local_24[3] = '\0';
    local_20._0_1_ = '\0';
    local_20._1_1_ = '\0';
    local_20._2_1_ = '\0';
    local_20._3_1_ = '\0';
    local_1c = 0;
    local_2c._0_2_ = 0x11;
    local_2c[2] = -0x78;
    local_2c[3] = -0x4b;
    local_28 = (int *)uVar3;
    iVar4 = bind(iVar4,(sockaddr *)local_2c,0x14);
    if (-1 < iVar4) {
      piVar7[0x1c] = uVar3;
      FUN_0004a740(piVar7 + 0x1d);
      piVar7[0x1d] = (int)&LAB_0004bcec;
      piVar7[0x1e] = (int)piVar7;
      puVar9 = (undefined1 *)0x1;
      goto LAB_0003361c;
    }
    if (-1 < piVar7[0x1b]) {
      close(piVar7[0x1b]);
      piVar7[0x1b] = -1;
    }
  }
LAB_000335b4:
  puVar9 = (undefined1 *)0x0;
  FUN_0004a68c(local_2c);
  string::operator=((string *)(piVar7 + 1),(string *)local_2c);
  string::freeptr();
LAB_0003361c:
  FUN_0004a740(&local_34);
  FUN_0002fe18(&local_3c);
  if (puVar9 == (undefined1 *)0x0) {
    local_34 = puVar9;
    puVar1 = malloc(8);
    *puVar1 = &PTR_LAB_00054c58;
    puVar1[1] = param_1;
    uVar8 = nv::getRunner();
    local_30 = (int *)puVar9;
    local_2c = (undefined1  [4])puVar9;
    local_28 = puVar1;
    nv::ThinRunner::addTimer(uVar8,500,local_2c);
    FUN_0001a1f0(local_2c);
    FUN_0001a1f0(&local_34);
  }
  else {
    nv::message::message((message *)&local_34);
    uVar8 = *(undefined4 *)piVar7[0x37];
    nv::message::operator[]<nv::u32_id>(local_2c,&local_34,3);
    FUN_000314c0(local_2c,uVar8);
    nv::message::operator[]<nv::u32_id>(local_2c,&local_34,0xc);
    FUN_000314c0(local_2c,1);
    nv::message::operator[]<nv::u32_id>(local_2c,&local_34,0x1e);
    FUN_000314c0(local_2c,2);
    FUN_00025180(DAT_0005b660,&local_34);
    local_24[0] = (char)DAT_0005b6c5;
    local_24[1] = DAT_0005b6c5._1_1_;
    local_24[2] = DAT_0005b6c5._2_1_;
    local_24[3] = DAT_0005b6c5._3_1_;
    local_2c = (undefined1  [4])piVar7[0x1c];
    local_28 = (int *)0x60000;
    local_20 = (uint)DAT_0005b6c9;
    iVar4 = setsockopt(piVar7[0x1b],0x107,1,local_2c,0x10);
    if (iVar4 != 0) {
      FUN_0004a68c(local_2c);
      string::operator=((string *)(piVar7 + 1),(string *)local_2c);
      string::freeptr();
    }
    piVar7[0x21] = 1;
    FUN_0001a22c(piVar7 + 0x2a,0);
    if (piVar7[2] == 0) {
      FUN_0001baf8(piVar7 + 0x1f,&DAT_0005b6c5);
      iVar4 = piVar7[0x1b];
      uVar8 = nv::getRunner();
      local_2c = (undefined1  [4])&LAB_0004c52c;
      local_28 = piVar7;
      nv::ThinRunner::addSocket(uVar8,iVar4,1,local_2c);
      if ((local_2c == (undefined1  [4])0x0) && (local_28 != (int *)0x0)) {
        (**(code **)(*local_28 + 0xc))();
      }
      FUN_0004ba2c(piVar7,2,piVar7[3],0,0,1);
      piVar7[2] = 2;
    }
    FUN_0001a22c(piVar7 + 0x3d,500);
    nv::message::~message((message *)&local_34);
  }
  return;
}

