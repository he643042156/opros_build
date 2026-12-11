// rea decompile_all
// name: FUN_00022a38
// address: 0x22a38
// body: available
// range: 0x22a38-0x22d57 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int * FUN_00022a38(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  uint uVar1;
  int iVar2;
  int *piVar3;
  ostream *poVar4;
  int iVar5;
  undefined4 uStack_20;
  undefined4 uStack_1c;
  undefined4 uStack_18;
  
  if (DAT_00058a1c == (int *)0x0) {
    uStack_20 = param_1;
    uStack_1c = param_2;
    uStack_18 = param_3;
    uVar1 = FUN_000297bc();
    if ((uVar1 & 0x408000) != 0) {
      iVar5 = 10;
      insmod("misc/ts.ko","");
      do {
        iVar2 = open("/dev/ts",2);
        if (-1 < iVar2) {
          FUN_00029788(&uStack_1c);
          iVar5 = FUN_0001af80(&uStack_1c,"1100Dx4");
          string::freeptr();
          if (iVar5 == 0) {
            piVar3 = malloc(0x68);
            FUN_00028ef8(piVar3,iVar2);
            *piVar3 = (int)&PTR_FUN_0005099c;
            piVar3[0x12] = 0;
            *(undefined1 *)(piVar3 + 0x13) = 0;
            poVar4 = (ostream *)operator<<((ostream *)cout,"VoltageRB2011G::VoltageRB2011G");
            endl(poVar4);
            piVar3[0x14] = 1;
            piVar3[0x15] = 10;
          }
          else {
            piVar3 = malloc(0x8c);
            FUN_00028ef8(piVar3,iVar2);
            *piVar3 = (int)&PTR_FUN_000508a8;
            piVar3[0x1a] = (int)&DAT_00058730;
            piVar3[0x12] = 0;
            piVar3[0x14] = 0;
            *(undefined1 *)(piVar3 + 0x19) = 1;
            piVar3[0x16] = 0;
            piVar3[0x17] = 0;
            piVar3[0x18] = 0;
            memset(piVar3 + 0x1b,0,0x20);
            FUN_000295ec(piVar3,0);
            FUN_000295ec(piVar3,1);
            poVar4 = (ostream *)operator<<((ostream *)cout,"Voltage1100Dx4::Voltage1100Dx4");
            endl(poVar4);
            piVar3[6] = 2;
          }
          goto LAB_00022ce4;
        }
        usleep(100000);
        iVar5 = iVar5 + -1;
      } while (iVar5 != 0);
    }
    insmod("misc/stm8_fan.ko","");
    insmod("misc/fan_i2c.ko","");
    insmod("misc/simple_fan.ko","");
    insmod("kernel/drivers/hwmon/lm75.ko","");
    FUN_00029788(&uStack_1c);
    iVar5 = FUN_0001af80(&uStack_1c,"ccr3232-12ds-4dq");
    if (iVar5 == 0) {
      FUN_00029788(&uStack_20);
      iVar5 = FUN_0001af80(&uStack_20,"ccr3232-16xg-4ds-2dq");
      string::freeptr();
    }
    string::freeptr();
    if (iVar5 != 0) {
      insmod("kernel/drivers/hwmon/xgene-hwmon.ko","");
    }
    uVar1 = FUN_000297bc();
    if ((uVar1 & 0x10000) != 0) {
      iVar5 = FUN_0001bbc8("/dev/poe",8);
      if (iVar5 == 0) {
        iVar5 = FUN_0001bbc8("/dev/poe0",9);
        if (iVar5 == 0) {
          iVar5 = 10;
          insmod("misc/poe_v4.ko","");
          do {
            iVar2 = FUN_0001bbc8("/dev/poe",8);
            if ((iVar2 != 0) || (iVar2 = FUN_0001bbc8("/dev/poe0",9), iVar2 != 0)) break;
            usleep(50000);
            iVar5 = iVar5 + -1;
          } while (iVar5 != 0);
        }
      }
    }
    FUN_00029788(&uStack_1c);
    iVar5 = FUN_0001af80(&uStack_1c,&DAT_0004a541);
    string::freeptr();
    if (iVar5 == 0) {
      piVar3 = malloc(0x120);
      FUN_0002bd3c();
    }
    else {
      piVar3 = malloc(0x120);
      FUN_0002bd3c();
      piVar3[0x47] = -1;
      *piVar3 = (int)&PTR_FUN_00050aa4;
      poVar4 = (ostream *)operator<<((ostream *)cout,"VoltageGDSS::VoltageGDSS");
      endl(poVar4);
      iVar5 = FUN_0001bbc8("/dev/switchtec0",0xf);
      if (iVar5 != 0) {
        iVar5 = open("/dev/switchtec0",2);
        piVar3[0x47] = iVar5;
        poVar4 = (ostream *)operator<<((ostream *)cout,"/dev/switchtec0 fd - ");
        poVar4 = (ostream *)operator<<(poVar4,piVar3[0x47]);
        endl(poVar4);
        if (-1 < piVar3[0x47]) {
          FUN_00026f74(piVar3);
        }
      }
    }
LAB_00022ce4:
    (**(code **)(*piVar3 + 0xd4))(piVar3);
    DAT_00058a1c = piVar3;
  }
  return DAT_00058a1c;
}

