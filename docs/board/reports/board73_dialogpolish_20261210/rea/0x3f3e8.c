// rea decompile_all
// name: FUN_0003f3e8
// address: 0x3f3e8
// body: available
// range: 0x3f3e8-0x3fa5f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x3fa14 to 0x1d024 <EXTERNAL>::nv::message::insert<nv::bool_id> (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0003f404 */
/* WARNING: Restarted to delay deadcode elimination for space: register */

void FUN_0003f3e8(int param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  int iVar2;
  char cVar3;
  undefined4 uVar4;
  int iVar5;
  char *pcVar6;
  int *piVar7;
  int iStack_20;
  undefined4 uStack_1c;
  undefined4 uStack_18;
  
  iStack_20 = param_1;
  uStack_1c = param_2;
  uStack_18 = param_3;
  FUN_00037108();
  nv::message::insert<nv::u32_id>(param_1,0xfe0012,*(undefined4 *)(param_1 + 0xa8));
  nv::message::insert<nv::bool_id>(param_1,0x3f3,*(undefined1 *)(param_1 + 0x7c));
  nv::message::insert<nv::u32_id>(param_1,0x3f2,*(undefined4 *)(param_1 + 0x90));
  nv::message::insert<nv::u32_id>(param_1,0x41b,*(undefined4 *)(param_1 + 0x94));
  nv::message::insert<nv::bool_id>(param_1,0x3f4,*(undefined1 *)(param_1 + 0x9c));
  if (*(char *)(param_1 + 0x9d) != '\0') {
    nv::message::insert<nv::u32_id>(param_1,0x407,*(undefined4 *)(param_1 + 0xa4));
    nv::message::insert<nv::u32_id>(param_1,0x408,*(undefined4 *)(param_1 + 0xa0));
  }
  FUN_0003f304(&iStack_20,param_1 + 0x80);
  nv::message::insert<nv::u32_array_id>(param_1,0x40c,&iStack_20);
  FUN_00021840(&iStack_20);
  nv::message::insert<nv::u32_id>(param_1,0x3f5,*(undefined4 *)(param_1 + 0xac));
  iVar2 = FUN_0002a1fc(param_1 + 0xb8,"korina");
  if (iVar2 != 0) {
    nv::message::insert<nv::bool_id>(iVar2,0x3f7,*(undefined1 *)(param_1 + 0xb4));
  }
  nv::message::insert<nv::u32_id>(iVar2,0x3f8,*(undefined4 *)(param_1 + 0xe0));
  nv::message::insert<nv::u32_id>(iVar2,0x3f9,*(undefined4 *)(param_1 + 0xe8));
  nv::message::insert<nv::u32_id>(iVar2,0x3fa,*(undefined4 *)(param_1 + 0xec));
  if (*(char *)(param_1 + 0xd4) != '\0') {
    nv::message::insert<nv::u32_id>(iVar2,0x3fb,*(undefined4 *)(param_1 + 0xdc));
    nv::message::insert<nv::u32_id>(iVar2,0x3fc,*(undefined4 *)(param_1 + 0xd8));
  }
  nv::message::insert<nv::u32_id>(iVar2,0x1002e,*(undefined1 *)(param_1 + 0xd5));
  if (*(int *)(param_1 + 0xf8) != 0) {
    nv::message::insert<nv::u32_id>(iVar2,0x10067);
  }
  if (*(int *)(param_1 + 0xf4) != 0) {
    nv::message::insert<nv::u32_id>(iVar2,0x10065);
  }
  iVar2 = FUN_00020ff8(param_1 + 0x100);
  if ((iVar2 == 0) || (pcVar6 = *(char **)(param_1 + 0x100), *(int *)(pcVar6 + 0x10) < 0))
  goto LAB_0003f6b4;
  nv::message::insert<nv::bool_id>(iVar2,0x3fe,*pcVar6);
  if (*pcVar6 != '\0') {
    nv::message::insert<nv::string_id>(iVar2,0x405,pcVar6 + 8);
  }
  bVar1 = nv::message::has<nv::u32_id>(param_2,0x524);
  if (bVar1) {
LAB_0003f5f4:
    uVar4 = 2;
  }
  else {
    getEnvBoardName();
    iVar2 = FUN_0002a1fc(&iStack_20,&DAT_00188f21);
    string::freeptr();
    if (iVar2 != 0) goto LAB_0003f5f4;
    uVar4 = 0;
  }
  nv::message::insert<nv::u32_id>(iVar2,0x524,uVar4);
  nv::message::insert<nv::u32_id>(iVar2,0x3ff,*(undefined4 *)(pcVar6 + 0x20));
  nv::message::insert<nv::bool_id>(iVar2,0x48d,pcVar6[0x87]);
  if (pcVar6[0x87] != '\0') {
    nv::message::insert<nv::u32_id>(iVar2,0x406,*(undefined4 *)(pcVar6 + 0x24));
  }
  nv::message::insert<nv::u32_id>(iVar2,0x403,*(undefined4 *)(pcVar6 + 0x28));
  nv::message::insert<nv::bool_id>(iVar2,0x410,pcVar6[0x5d]);
  iVar2 = MacAddr::empty();
  if (iVar2 == 0) {
    FUN_000365ec(&iStack_20,pcVar6 + 0x50);
    nv::message::insert<nv::raw_id>(0,0x413,&iStack_20);
    FUN_000230e8(&iStack_20);
    iVar2 = 0;
  }
  else {
    iVar2 = IPAddr6::isIPv4();
    if ((iVar2 == 0) && (iVar2 = IPAddr6::empty(), iVar2 == 0)) {
      nv::message::insert<nv::addr6_id>(0,0x412,pcVar6 + 0x40);
    }
    else {
      nv::message::insert<nv::be32_id>(iVar2,0x411,*(undefined4 *)(pcVar6 + 0x4c));
    }
  }
  nv::message::insert<nv::u32_id>(iVar2,0x414,*(undefined4 *)(pcVar6 + 0x60));
  nv::message::insert<nv::u32_id>(iVar2,0x415,*(undefined4 *)(pcVar6 + 100));
LAB_0003f6b4:
  iVar2 = FUN_00047be0(param_1 + 0x108);
  if ((iVar2 != 0) && (**(char **)(param_1 + 0x108) != '\0')) {
    bVar1 = nv::message::has<nv::u32_id>(param_2,0x524);
    if (!bVar1) {
      getEnvBoardName();
      iVar2 = FUN_0002a1fc(&iStack_20,&DAT_00188f21);
      string::freeptr();
    }
    nv::message::insert<nv::u32_id>(iVar2,0x524);
  }
  uVar4 = FUN_00047bbc(param_1 + 0x154);
  nv::message::insert<nv::bool_id>(uVar4,0x400,uVar4);
  nv::message::insert<nv::u32_id>(uVar4,0x41e,*(undefined4 *)(param_1 + 0xc4));
  iVar2 = FUN_00047bbc(param_1 + 0x154);
  if (iVar2 != 0) {
    if ((*(uint *)(param_1 + 0xc4) & 0x20) != 0) {
      nv::message::insert<nv::bool_id>(iVar2,0x402,*(undefined1 *)(param_1 + 0x141));
      nv::message::insert<nv::bool_id>(iVar2,0x40f,1);
    }
    if ((*(uint *)(param_1 + 0xc4) & 4) != 0) {
      nv::message::insert<nv::bool_id>(iVar2,0x41d,*(undefined1 *)(param_1 + 0x150));
    }
    iVar5 = **(int **)(param_1 + 0x154);
    if ((iVar5 == 0) || ((iVar5 - 1U < 2 && (*(int *)(param_1 + 0x148) == 0)))) {
      nv::message::insert<nv::bool_id>(iVar2,0x40c,(char)(*(int **)(param_1 + 0x154))[0x1c]);
      nv::message::insert<nv::u32_id>(iVar2,0x40d,*(undefined4 *)(*(int *)(param_1 + 0x154) + 0x68))
      ;
      nv::message::insert<nv::bool_id>(iVar2,0x41a,1);
    }
  }
  if (*(char *)(param_1 + 0x142) != '\0') {
    nv::message::insert<nv::u32_id>(iVar2,0x40a,*(undefined4 *)(param_1 + 0x144));
  }
  if (*(char *)(param_1 + 0x130) != '\0') {
    nv::message::insert<nv::u32_id>(iVar2,0x40b,*(undefined4 *)(param_1 + 0x134));
  }
  if (*(char *)(param_1 + 0x143) != '\0') {
    nv::message::insert<nv::u32_id>(iVar2,0x40e,*(undefined4 *)(param_1 + 0x15c));
  }
  uVar4 = FUN_00047c04(param_1 + 0x110);
  nv::message::insert<nv::bool_id>(uVar4,5000,uVar4);
  iVar2 = FUN_00047c04(param_1 + 0x110);
  if (iVar2 != 0) {
    piVar7 = *(int **)(param_1 + 0x110);
    FUN_000e49d8(&iStack_20,piVar7 + 4);
    nv::message::insert<nv::string_id>(iVar2,0x13ec,&iStack_20);
    string::freeptr();
    FUN_000e4a30(&iStack_20,piVar7 + 4,1);
    nv::message::insert<nv::string_id>(iVar2,0x13ed,&iStack_20);
    string::freeptr();
    FUN_000e4a94(&iStack_20,piVar7 + 4,1);
    nv::message::insert<nv::string_id>(iVar2,0x13ee,&iStack_20);
    string::freeptr();
    FUN_000e4af8(&iStack_20,piVar7 + 4);
    nv::message::insert<nv::string_id>(iVar2,0x13ef,&iStack_20);
    string::freeptr();
    FUN_000e4b20(&iStack_20,piVar7 + 4);
    nv::message::insert<nv::string_id>(iVar2,0x13f0,&iStack_20);
    string::freeptr();
    FUN_000e4b50(&iStack_20,piVar7 + 4,1);
    nv::message::insert<nv::string_id>(iVar2,0x13f1,&iStack_20);
    string::freeptr();
    FUN_000e4bb4(&iStack_20,piVar7 + 4);
    nv::message::insert<nv::string_id>(iVar2,0x13f2,&iStack_20);
    string::freeptr();
    FUN_000e4be4(&iStack_20,piVar7 + 4);
    nv::message::insert<nv::string_id>(iVar2,0x13f3,&iStack_20);
    string::freeptr();
    FUN_000e4c0c(&iStack_20,piVar7 + 4);
    nv::message::insert<nv::string_id>(iVar2,0x13f4,&iStack_20);
    string::freeptr();
    cVar3 = (char)piVar7[0xf];
    if (cVar3 == '\0') {
      cVar3 = (char)piVar7[0x13];
    }
    nv::message::insert<nv::u32_id>(iVar2,0x13f5,cVar3);
    (**(code **)(*piVar7 + 8))(piVar7,param_2);
  }
  nv::message::insert<nv::bool_id>(iVar2,0x1000d,*(byte *)(param_1 + 0x16) ^ 1);
  return;
}

