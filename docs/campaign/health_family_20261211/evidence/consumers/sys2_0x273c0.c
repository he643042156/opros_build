// rea decompile_all
// name: FUN_000273c0
// address: 0x273c0
// body: available
// range: 0x273c0-0x2811b inclusive
// range: 0x281fc-0x286df inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_000273c0(undefined4 *param_1)

{
  int *piVar1;
  undefined4 uVar2;
  int iVar3;
  void *pvVar4;
  int iVar5;
  bool bVar6;
  code *pcVar7;
  int iVar8;
  int local_44;
  int *local_3c;
  Object aOStack_38 [4];
  string asStack_34 [4];
  code *local_30;
  undefined4 *local_2c;
  
  if (0 < (int)param_1[0x4a]) {
    param_1[0x4a] = param_1[0x4a] + -1;
    uVar2 = nv::getRunner();
    local_30 = FUN_000273c0;
    local_2c = param_1;
    nv::ThinRunner::addTimer(uVar2,500,&local_30);
    FUN_0001c87c(&local_30);
  }
  if ((DAT_00058a1c != (int *)0x0) || (iVar3 = FUN_00022a38(), iVar3 != 0)) {
    if ((param_1[0x4a] & 1) != 0) {
      (**(code **)(*DAT_00058a1c + 200))();
      iVar3 = (**(code **)(*DAT_00058a1c + 0xc4))();
      if (iVar3 != 0) {
        *(undefined1 *)(DAT_00058aec + 0xb4) = 0;
      }
    }
    iVar3 = FUN_00024b24(DAT_00058aec);
    if ((iVar3 != 0) || ((param_1[0x4a] & 1) == 0)) {
      FUN_00023f4c(&local_30,param_1,0xe);
      pcVar7 = (code *)(param_1 + 0x2b);
      bVar6 = SUB41(param_1,0);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x2c))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000539c4;
        FUN_00025544(pvVar4,asStack_34,0xe,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0xd);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x24))(), -1 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"voltage");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000539ac;
        FUN_00025544(pvVar4,asStack_34,0xd,3,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x12);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x40))(), -1 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"current");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_00053994;
        FUN_00025544(pvVar4,asStack_34,0x12,4,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x15);
      if ((local_30 == pcVar7) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x28))(), -1 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"battery");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_0005397c;
        FUN_00025544(pvVar4,asStack_34,0x15,3,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x13);
      if ((local_30 == pcVar7) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x3c))(), -1 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"poe-out-limit-power");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_00053964;
        FUN_00025544(pvVar4,asStack_34,0x13,5,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x10);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x34))(), -1 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"power-consumption");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_0005394c;
        FUN_00025544(pvVar4,asStack_34,0x10,5,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x10);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x38))(), -1 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"poe-out-consumption");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_00053934;
        FUN_00025544(pvVar4,asStack_34,0x10,5,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x11);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x44))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"cpu-temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_0005391c;
        FUN_00025544(pvVar4,asStack_34,0x11,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x32);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x50))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"sfp-temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_00053904;
        FUN_00025544(pvVar4,asStack_34,0x32,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x33);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x48))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"switch-temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000538ec;
        FUN_00025544(pvVar4,asStack_34,0x33,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x34);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x4c))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"phy-temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000538d4;
        FUN_00025544(pvVar4,asStack_34,0x34,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x35);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x54))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"pcie-switch-temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000538bc;
        FUN_00025544(pvVar4,asStack_34,0x35,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      FUN_00023f4c(&local_30,param_1,0x37);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*DAT_00058a1c + 0x58))(), -0x111 < iVar3)) {
        pvVar4 = malloc(0x18);
        string::string(asStack_34,"wifi-temperature");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000538a4;
        FUN_00025544(pvVar4,asStack_34,0x37,1,&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4(&local_30);
        string::freeptr();
      }
      for (iVar3 = 1; iVar3 <= DAT_00058a1c[8]; iVar3 = iVar3 + 1) {
        FUN_00023f4c(&local_30,param_1,iVar3 + 0x1bbc);
        if (pcVar7 == local_30) {
          pvVar4 = malloc(0x18);
          s((char *)asStack_34,"board-temperature%d",iVar3);
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_0005388c;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1bbc,1,&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4(&local_30);
          string::freeptr();
        }
      }
      iVar8 = 0;
      iVar3 = 1;
      while (iVar3 <= DAT_00058a1c[6]) {
        (**(code **)(*DAT_00058a1c + 0x6c))(&local_30,DAT_00058a1c,iVar3);
        if (*(int *)local_30 == 0) {
          iVar8 = iVar8 + 1;
        }
        string::freeptr();
        iVar3 = iVar3 + 1;
      }
      iVar3 = 1;
      local_44 = 0;
      while( true ) {
        if (DAT_00058a1c[6] < iVar3) break;
        (**(code **)(*DAT_00058a1c + 0x6c))(&local_3c,DAT_00058a1c,iVar3);
        if (*local_3c == 0) {
          if (iVar8 == 1) {
            s((char *)&local_30,"psu");
          }
          else {
            local_44 = local_44 + 1;
            s((char *)&local_30,"psu%d",local_44);
          }
          string::operator=((string *)&local_3c,(string *)&local_30);
          string::freeptr();
        }
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 0x1c20);
        if (pcVar7 == local_30) {
          pvVar4 = malloc(0x18);
          FUN_00022048(asStack_34,&local_3c,"-voltage");
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_00053874;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1c20,3,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
        iVar5 = (**(code **)(*DAT_00058a1c + 0x60))(DAT_00058a1c,iVar3);
        if (-1 < iVar5) {
          FUN_00023f4c(&local_30,param_1,iVar3 + 0x1c84);
          if (pcVar7 == local_30) {
            pvVar4 = malloc(0x18);
            FUN_00022048(asStack_34,&local_3c,"-current");
            local_30 = (code *)0x0;
            local_2c = malloc(8);
            *local_2c = &PTR_LAB_0005385c;
            local_2c[1] = iVar3;
            FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1c84,4,&local_30);
            AMap::add(aOStack_38,bVar6);
            FUN_00023fa4(&local_30);
            string::freeptr();
          }
        }
        iVar3 = iVar3 + 1;
        string::freeptr();
      }
      for (iVar3 = 1; piVar1 = DAT_00058a1c, iVar3 <= DAT_00058a1c[5]; iVar3 = iVar3 + 1) {
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 0x1e78);
        if ((pcVar7 == local_30) && (iVar8 = (**(code **)(*piVar1 + 0x68))(piVar1,iVar3), 0 < iVar8)
           ) {
          pvVar4 = malloc(0x18);
          s((char *)asStack_34,"psu%d-input-voltage",iVar3);
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_00053844;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1e78,3,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 0x1db0);
        if ((pcVar7 == local_30) &&
           (iVar8 = (**(code **)(*DAT_00058a1c + 0x70))(DAT_00058a1c,iVar3), -0x111 < iVar8)) {
          pvVar4 = malloc(0x18);
          s((char *)asStack_34,"psu%d-temperature",iVar3);
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_0005382c;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1db0,1,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 0x1e14);
        if ((pcVar7 == local_30) &&
           (iVar8 = (**(code **)(*DAT_00058a1c + 0x74))(DAT_00058a1c,iVar3), 0 < iVar8)) {
          pvVar4 = malloc(0x18);
          s((char *)asStack_34,"psu%d-fan-speed",iVar3);
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_00053814;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1e14,2,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 0x1d4c);
        if ((pcVar7 == local_30) &&
           (iVar8 = (**(code **)(*DAT_00058a1c + 100))(DAT_00058a1c,iVar3), 0 < iVar8)) {
          pvVar4 = malloc(0x18);
          s((char *)asStack_34,"psu%d-power",iVar3);
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_000537fc;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1d4c,5,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
      }
      for (iVar3 = 1; piVar1 = DAT_00058a1c, iVar3 <= DAT_00058a1c[9]; iVar3 = iVar3 + 1) {
        if (DAT_00058a78 == DAT_00058a74) {
          FUN_0001d474();
        }
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 0x1ce8);
        if (pcVar7 == local_30) {
          pvVar4 = malloc(0x18);
          s((char *)asStack_34,"psu%d-state",iVar3);
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_000537e4;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 0x1ce8,6,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
      }
      FUN_00023f4c((string *)&local_30,param_1,0x36);
      if ((pcVar7 == local_30) && (iVar3 = (**(code **)(*piVar1 + 0xdc))(piVar1), -1 < iVar3)) {
        if (DAT_00058728 == -2) {
          FUN_0001d66c();
        }
        pvVar4 = malloc(0x18);
        s((char *)asStack_34,"fan-state");
        local_30 = (code *)0x0;
        local_2c = malloc(8);
        *local_2c = &PTR_LAB_000537cc;
        FUN_00025544(pvVar4,asStack_34,0x36,6,(string *)&local_30);
        AMap::add(aOStack_38,bVar6);
        FUN_00023fa4((string *)&local_30);
        string::freeptr();
      }
      for (iVar3 = 1; iVar8 = DAT_00058a1c[7], iVar3 <= iVar8; iVar3 = iVar3 + 1) {
        FUN_00023f4c((string *)&local_30,param_1,iVar3 + 7000);
        if (pcVar7 == local_30) {
          pvVar4 = malloc(0x18);
          if (iVar8 < 2) {
            s((char *)asStack_34,"fan-speed");
          }
          else {
            s((char *)asStack_34,"fan%d-speed",iVar3);
          }
          local_30 = (code *)0x0;
          local_2c = malloc(8);
          *local_2c = &PTR_LAB_000537b4;
          local_2c[1] = iVar3;
          FUN_00025544(pvVar4,asStack_34,iVar3 + 7000,2,(string *)&local_30);
          AMap::add(aOStack_38,bVar6);
          FUN_00023fa4((string *)&local_30);
          string::freeptr();
        }
      }
      if (((DAT_00058aec != 0) &&
          (iVar3 = *(int *)(*(int *)(DAT_00058aec + 0xa8) + 0xc), iVar3 != 0)) &&
         (DAT_00059b84 == 0)) {
        DAT_00059b84 = iVar3;
        for (iVar8 = 1; iVar8 <= *(int *)(DAT_00059b84 + 4); iVar8 = iVar8 + 1) {
          FUN_00023f4c((string *)&local_30,param_1,iVar8 + 7000);
          if (pcVar7 == local_30) {
            pvVar4 = malloc(0x18);
            s((char *)asStack_34,"fan%d-speed",iVar8);
            local_30 = (code *)0x0;
            local_2c = malloc(8);
            *local_2c = &PTR_LAB_0005379c;
            local_2c[1] = iVar8;
            FUN_00025544(pvVar4,asStack_34,iVar8 + 7000,2,(string *)&local_30);
            AMap::add(aOStack_38,bVar6);
            FUN_00023fa4((string *)&local_30);
            string::freeptr();
          }
        }
      }
    }
  }
  return;
}

