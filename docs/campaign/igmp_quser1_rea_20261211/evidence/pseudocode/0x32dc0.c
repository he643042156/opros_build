// rea decompile_all
// name: FUN_00032dc0
// address: 0x32dc0
// body: available
// range: 0x32dc0-0x33177 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x32fb4 to 0x15f0c <EXTERNAL>::free (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00032ff4 */
/* WARNING: Restarted to delay deadcode elimination for space: register */

void FUN_00032dc0(undefined4 *param_1,undefined4 param_2)

{
  byte bVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  int iVar5;
  void *__ptr;
  int iVar6;
  undefined4 uVar7;
  char cVar8;
  int iVar9;
  bool bVar10;
  message amStack_34 [4];
  int local_30;
  uint local_2c;
  
  __ptr = (void *)*param_1;
  *param_1 = param_2;
  if (__ptr == (void *)0x0) {
    return;
  }
  iVar2 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)((int)__ptr + 0xe0));
  iVar9 = *(int *)((int)__ptr + 300);
  iVar6 = *(int *)((int)__ptr + 0x128);
  if (iVar2 == 0) {
    cVar8 = '\x01';
  }
  else {
    cVar8 = *(char *)(iVar2 + 0x10c);
  }
  *(undefined4 *)((int)__ptr + 0xe4) = 0;
  for (; iVar9 != iVar6; iVar6 = iVar6 + 0x20) {
    if (*(int *)(iVar6 + 4) != -1) {
      if (cVar8 != '\0') {
        nv::message::message(amStack_34);
        nv::message::insert_vector(amStack_34,0xff0001,0x14,0x6d);
        nv::message::insert<nv::u32_id>(amStack_34,0xff0007,2);
        nv::message::insert<nv::u32_id>(amStack_34,0xfe0001,*(undefined4 *)(iVar6 + 4));
        nv::message::insert<nv::bool_id>(amStack_34,0x834,1);
        piVar3 = (int *)nv::getLooper();
        (**(code **)(*piVar3 + 0x9c))(&local_30,piVar3,amStack_34,6000);
        nv::message::~message((message *)&local_30);
        nv::message::~message(amStack_34);
      }
      if (*(char *)((int)__ptr + 0xee) == '\0') {
        iVar5 = FUN_000215d0(DAT_0005b5f4,*(undefined4 *)(iVar6 + 4));
        if (((iVar5 == 0) || (*(int *)(iVar5 + 0x48) == 0)) ||
           (iVar4 = FUN_0003950c(DAT_0005b5c8,**(undefined4 **)((int)__ptr + 0xe0)), iVar4 == 0))
        goto LAB_000330a8;
        FUN_00039744(iVar4,*(undefined4 *)(iVar5 + 0x48),*(undefined4 *)(iVar6 + 0x1c));
      }
      FUN_00031e60(__ptr,*(undefined4 *)(iVar6 + 4),0);
    }
LAB_000330a8:
  }
  if (iVar2 != 0) {
    if (cVar8 != '\0') {
      local_30 = 0;
      local_2c = local_2c & 0xffff0000;
      FUN_0001baf8(iVar2 + 300,&local_30);
      FUN_0001bbf8(iVar2);
    }
    FUN_000396d0(iVar2,0);
    FUN_000397e8(iVar2,0);
    local_30 = 0;
    local_2c = 0;
    FUN_00030944(iVar2,&local_30);
    FUN_000212c4(&local_30);
    iVar6 = DAT_0005b5f8 + 0xf0;
    local_30 = *(int *)(DAT_0005b5f8 + 0xf4);
    local_2c = 0xc;
    while (iVar6 != local_30) {
      iVar9 = local_30 - local_2c;
      if ((*(int *)(iVar9 + 0x20) == **(int **)((int)__ptr + 0xe0)) &&
         ((*(byte *)(iVar9 + 0x8c) & 8) != 0)) {
        iVar5 = FUN_000215d0(DAT_0005b5f4,*(undefined4 *)(iVar9 + 0x60));
        if ((iVar5 == 0) || (*(int *)(iVar5 + 4) != 0x28)) {
          bVar10 = false;
        }
        else {
          bVar10 = *(int *)(iVar5 + 0x68) != 0;
        }
        bVar1 = *(byte *)(iVar9 + 0x8d);
        if ((bVar1 & 2) == 0) {
          if ((!bVar10) || ((bVar1 & 1) == 0)) goto LAB_00033120;
          *(byte *)(iVar9 + 0x8d) = bVar1 & 0xfd;
LAB_0003314c:
          *(byte *)(iVar9 + 0x8d) = *(byte *)(iVar9 + 0x8d) & 0xfe;
        }
        else {
          *(byte *)(iVar9 + 0x8d) = bVar1 & 0xfd;
          if (bVar10) goto LAB_0003314c;
        }
        uVar7 = nv::getJiffies();
        *(undefined4 *)(iVar9 + 0x28) = uVar7;
        FUN_000242ac(DAT_0005b5f8,iVar9);
      }
LAB_00033120:
      tree_iterator_base::incr();
    }
  }
  nv::message::message(amStack_34);
  uVar7 = **(undefined4 **)((int)__ptr + 0xdc);
  nv::message::operator[]<nv::u32_id>(&local_30,amStack_34,3);
  FUN_000314c0(&local_30,uVar7);
  nv::message::operator[]<nv::bool_id>(&local_30,amStack_34,1000);
  nv::message::insert<nv::bool_id>(&local_30,local_2c,1);
  FUN_00025180(DAT_0005b660,amStack_34);
  iVar6 = *(int *)(*(int *)((int)__ptr + 0xdc) + 0x48);
  if ((((iVar6 != 0) && (FUN_00025cb4(iVar6), iVar2 != 0)) &&
      (*(int **)((int)__ptr + 0xdc) != (int *)0x0)) &&
     ((*(int *)(iVar2 + 0xfc) == **(int **)((int)__ptr + 0xdc) && (*(int *)(iVar2 + 0x228) != 0))))
  {
    FUN_000198cc(iVar6);
  }
  FUN_0004bb74(__ptr);
  nv::message::~message(amStack_34);
  FUN_00030840((int)__ptr + 0x128);
  FUN_00022950((int)__ptr + 0x10c);
  FUN_00022950((int)__ptr + 0x100);
  FUN_00022950((int)__ptr + 0xf4);
  FUN_0002fe18((int)__ptr + 0xcc);
  FUN_00019ad8((int)__ptr + 0xc4);
  FUN_00019ad8((int)__ptr + 0xbc);
  FUN_00019ad8((int)__ptr + 0xb4);
  FUN_0004ccb8(__ptr);
  free(__ptr);
  return;
}

