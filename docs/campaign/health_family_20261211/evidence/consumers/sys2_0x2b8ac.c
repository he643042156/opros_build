// rea decompile_all
// name: FUN_0002b8ac
// address: 0x2b8ac
// body: available
// range: 0x2b8ac-0x2bce3 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0002b8ac(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  ostream *poVar4;
  int iVar5;
  undefined4 *puVar6;
  int iVar7;
  undefined4 *puVar8;
  dirent *pdVar9;
  undefined4 *puVar10;
  dirent **local_dc;
  int local_d8;
  int local_d4;
  undefined4 local_d0;
  undefined4 uStack_cc;
  dirent **local_c8;
  undefined4 uStack_c4;
  char acStack_a8 [64];
  code *local_68;
  int local_64;
  
  iVar1 = scandir("/sys/class/hwmon/",&local_c8,(__selector *)0x0,alphasort);
  if (-1 < iVar1) {
    for (iVar7 = 0; iVar1 != iVar7; iVar7 = iVar7 + 1) {
      pdVar9 = local_c8[iVar7];
      iVar3 = sscanf(pdVar9->d_name + 8,"hwmon%d",(int *)&local_68);
      if ((iVar3 == 1) && ((int)DAT_0005874c < (int)local_68)) {
        DAT_0005874c = local_68;
        poVar4 = (ostream *)operator<<((ostream *)cout,"found /sys/class/hwmon/hwmon");
        poVar4 = (ostream *)operator<<(poVar4,(int)local_68);
        endl(poVar4);
        FUN_0002a9fc(param_1,local_68);
      }
      free(pdVar9);
    }
    *(int *)(param_1 + 0x14) = *(int *)(param_1 + 0xbc) - *(int *)(param_1 + 0xb8) >> 3;
    *(int *)(param_1 + 0x1c) = *(int *)(param_1 + 0x6c) - *(int *)(param_1 + 0x68) >> 3;
    *(int *)(param_1 + 0x20) = *(int *)(param_1 + 0x5c) - *(int *)(param_1 + 0x58) >> 3;
    free(local_c8);
  }
  iVar1 = FUN_0001bbc8("/sys/class/gpio/psu1-state/value",0x20);
  if (iVar1 != 0) {
    *(undefined4 *)(param_1 + 0x24) = 1;
    iVar1 = FUN_0001bbc8("/sys/class/gpio/psu2-state/value",0x20);
    if (iVar1 != 0) {
      *(undefined4 *)(param_1 + 0x24) = 2;
    }
  }
  if (*(int *)(param_1 + 0x74) != *(int *)(param_1 + 0x70)) {
    if (*(int *)(param_1 + 0xd8) != 0) {
      FUN_0001bb90();
    }
    FUN_000271e8(param_1);
  }
  FUN_00029788(&local_68);
  iVar1 = FUN_0001af80(&local_68,"ccr3232-12ds-4dq");
  if (iVar1 == 0) {
    FUN_00029788(acStack_a8);
    iVar1 = FUN_0001af80(acStack_a8,"ccr3232-16xg-4ds-2dq");
    string::freeptr();
  }
  string::freeptr();
  if (iVar1 != 0) {
    if (*(int *)(param_1 + 0xe0) != 0) {
      FUN_0001bb90();
    }
    FUN_000292e8(param_1);
    if (*(int *)(param_1 + 0xe4) != 0) {
      FUN_0001bb90();
    }
    *(undefined4 *)(param_1 + 0xe8) = 0xc;
    FUN_0002943c(param_1);
  }
  if (*(int *)(param_1 + 0x14) == 0) {
    *(int *)(param_1 + 0x18) = *(int *)(param_1 + 0x4c) - *(int *)(param_1 + 0x48) >> 3;
    if (*(int *)(param_1 + 0x24) != 0) goto LAB_0002b9d4;
    iVar1 = *(int *)(param_1 + 0x7c) - *(int *)(param_1 + 0x78) >> 3;
  }
  else {
    if (*(int *)(param_1 + 0x18) == 0) {
      puVar6 = *(undefined4 **)(param_1 + 0x48);
      puVar8 = *(undefined4 **)(param_1 + 0x4c);
      while (puVar8 != puVar6) {
        uVar2 = *puVar6;
        puVar10 = puVar6 + 1;
        puVar6 = puVar6 + 2;
        iVar1 = FUN_00026e20("poe-out",uVar2,*puVar10,"in");
        if (iVar1 != 0) {
          *(int *)(param_1 + 0x18) = *(int *)(param_1 + 0x18) + 1;
        }
      }
    }
    iVar1 = *(int *)(param_1 + 0x14);
  }
  *(int *)(param_1 + 0x24) = iVar1;
LAB_0002b9d4:
  iVar1 = scandir("/sys/class/thermal/",&local_dc,(__selector *)0x0,alphasort);
  if (-1 < iVar1) {
    for (iVar7 = 0; iVar1 != iVar7; iVar7 = iVar7 + 1) {
      pdVar9 = local_dc[iVar7];
      iVar3 = sscanf(pdVar9->d_name + 8,"thermal_zone%d",&local_d8);
      if (iVar3 == 1) {
        if (DAT_00058750 < local_d8) {
          DAT_00058750 = local_d8;
          poVar4 = (ostream *)operator<<((ostream *)cout,"found /sys/class/thermal/thermal_zone");
          poVar4 = (ostream *)operator<<(poVar4,local_d8);
          endl(poVar4);
        }
        iVar3 = local_d8;
        local_d4 = local_d8;
        iVar5 = FUN_0001bed4();
        if (iVar5 == 0) {
          getBoardName();
          iVar5 = FUN_0001af80(&local_68,"E60iUGS");
          string::freeptr();
          if (iVar5 != 0) goto LAB_0002bcc4;
        }
        iVar5 = FUN_0002469c(param_1 + 0xc0,&local_d4);
        if (iVar5 == *(int *)(param_1 + 0xc4)) {
          sprintf(acStack_a8,"/sys/class/thermal/thermal_zone%d/temp",iVar3);
          sprintf((char *)&local_68,"/sys/class/thermal/thermal_zone%d/type",iVar3);
          FUN_0001ab98(&local_c8,acStack_a8);
          iVar3 = FUN_0001bbc8(local_c8,uStack_c4);
          if (iVar3 != 0) {
            FUN_0001ab98(&local_d0,&local_68);
            iVar3 = FUN_0001bbc8(local_d0,uStack_cc);
            if ((((iVar3 != 0) && (iVar3 = FUN_00025fb8(&local_68,&local_c8,0x20), 0 < iVar3)) &&
                ((iVar3 = strncmp((char *)&local_c8,"cpu-thermal",0xb), iVar3 == 0 ||
                 (iVar3 = strncmp((char *)&local_c8,"soc-thermal",0xb), iVar3 == 0)))) &&
               (iVar3 = FUN_0002606c(acStack_a8,&local_d0), iVar3 == 0)) {
              FUN_00029c18(param_1 + 0xc0,&local_d4);
            }
          }
        }
      }
LAB_0002bcc4:
      free(pdVar9);
    }
    free(local_dc);
  }
  if (DAT_00059bd8 < 0x96) {
    iVar1 = DAT_00059bd8 / 10;
    uVar2 = nv::getRunner();
    iVar1 = iVar1 + 1;
    local_68 = FUN_0002b8ac;
    local_64 = param_1;
    nv::ThinRunner::addTimer(uVar2,iVar1 * 100,&local_68);
    FUN_0001c87c(&local_68);
    DAT_00059bd8 = DAT_00059bd8 + iVar1;
  }
  return;
}

