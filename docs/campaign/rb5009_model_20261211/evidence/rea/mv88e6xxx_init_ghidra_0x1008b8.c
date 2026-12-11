// rea decompile_all
// name: mv88e6xxx_init
// address: 0x1008b8
// body: available
// range: 0x1008b8-0x100be3 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined8 mv88e6xxx_init(undefined8 *param_1)

{
  int iVar1;
  uint uVar2;
  char *__s1;
  undefined8 uVar3;
  undefined *puVar4;
  ulong uVar5;
  long *plVar6;
  long lVar7;
  long lVar8;
  
  lVar8 = param_1[0x9e];
  *(undefined8 **)(lVar8 + 0xb6a0) = param_1;
  __s1 = (char *)get_hcfg(0x17,0);
  *(undefined4 *)(param_1 + 0x15) = 1;
  lVar7 = param_1[0x9e];
  *(undefined4 *)((long)param_1 + 0xc4) = 0xffffffff;
  *(undefined8 *)(lVar7 + 0xb6a8) = 0xb;
  *(undefined8 *)(lVar7 + 0xb6b0) = 0x100000000000;
  *(undefined4 *)(lVar7 + 0xb6b8) = 5;
  iVar1 = strcmp(__s1,"ccr2004-16g-2s+");
  if (iVar1 == 0) {
    *(undefined4 *)(lVar7 + 0xb678) = 1;
    *(undefined4 *)((long)param_1 + 0xc) = 0x1e;
  }
  else {
    iVar1 = of_machine_is_compatible(&DAT_00105e00);
    if (iVar1 != 0) {
      *(undefined4 *)(lVar7 + 0xb678) = 3;
      *(undefined4 *)((long)param_1 + 0xc) = 0x23;
      *(undefined4 *)(param_1 + 0x18) = 9;
      sprintf((char *)(lVar7 + 0xd6c8),"%s-all-leds",(char *)*param_1);
      *(char **)(lVar7 + 0xd6e0) = (char *)(lVar7 + 0xd6c8);
      *(code **)(lVar7 + 0xd700) = mv88e6xxx_led_all_off_set;
      *(char **)(lVar7 + 0xd750) = "dark-mode-trigger";
      led_classdev_register_ext(0,lVar7 + 0xd6e0,0);
      goto LAB_001009a4;
    }
    iVar1 = strcmp(__s1,"5006");
    if (iVar1 == 0) {
      *(undefined4 *)(lVar7 + 0xb678) = 2;
      *(undefined8 *)(lVar7 + 0xb6ac) = 0x1000000010;
      *(undefined8 *)(lVar7 + 0xb6b4) = 0x400000100;
      *(undefined4 *)((long)param_1 + 0xc) = 0x21;
      *(undefined4 *)(lVar7 + 0xb6a8) = 6;
      *(undefined4 *)(param_1 + 0x18) = 5;
      goto LAB_001009a4;
    }
    iVar1 = strcmp(__s1,"al6011");
    if ((iVar1 != 0) && (iVar1 = strcmp(__s1,"al6011_rm"), iVar1 != 0)) {
      *(undefined4 *)(lVar7 + 0xb678) = 0;
      *(undefined4 *)((long)param_1 + 0xc) = 0x1c;
      *(undefined4 *)(param_1 + 0x18) = 0;
      goto LAB_001009a4;
    }
    *(undefined4 *)(lVar7 + 0xb678) = 4;
  }
  *(undefined4 *)(param_1 + 0x18) = 10;
LAB_001009a4:
  uVar2 = *(uint *)(param_1 + 0x18);
  if (uVar2 != 0xffffffff) {
    uVar5 = -(ulong)((uint)((int)uVar2 / 0x40) >> 0x1f) & 0xfffffff800000000 |
            (ulong)(uint)((int)uVar2 / 0x40) << 3;
    *(ulong *)((long)param_1 + uVar5 + 0xb0) =
         *(ulong *)((long)param_1 + uVar5 + 0xb0) | 1L << ((ulong)uVar2 & 0x3f);
    uVar2 = *(uint *)((long)param_1 + 0xc4);
    if (uVar2 != 0xffffffff) {
      uVar5 = -(ulong)((uint)((int)uVar2 / 0x40) >> 0x1f) & 0xfffffff800000000 |
              (ulong)(uint)((int)uVar2 / 0x40) << 3;
      *(ulong *)((long)param_1 + uVar5 + 0xb0) =
           *(ulong *)((long)param_1 + uVar5 + 0xb0) | 1L << ((ulong)uVar2 & 0x3f);
    }
  }
  lVar7 = __kmalloc((ulong)*(uint *)(lVar8 + 0xb6b4) << 1,0xdc0);
  *(long *)(lVar8 + 0xb6c0) = lVar7;
  uVar3 = 0xfffffff4;
  if (lVar7 != 0) {
    for (uVar2 = 0; uVar2 < *(uint *)(lVar8 + 0xb6b4); uVar2 = uVar2 + 1) {
      *(short *)(*(long *)(lVar8 + 0xb6c0) + (ulong)uVar2 * 2) = (short)uVar2;
    }
    memset((void *)(lVar8 + 0xb6c8),-1,0x2000);
    *(undefined4 *)(lVar8 + 0xb6bc) = 0;
    __mutex_init(lVar8 + 0xb680,"&priv->multichip_mutex",&DAT_00105dfc);
    param_1[0xe] = *param_1;
    param_1[0xf] = builtin_phy_read;
    param_1[0x10] = builtin_phy_write;
    param_1[0xc] = 0x1f0000001f;
    *(byte *)(param_1 + 0xd) = *(byte *)(param_1 + 0xd) | 4;
    for (lVar7 = 0; (uint)lVar7 < *(uint *)(param_1 + 0xa1); lVar7 = lVar7 + 1) {
      plVar6 = (long *)param_1[lVar7 + 0x125];
      if ((*(ushort *)(plVar6 + 0xe1) >> 4 & 1) != 0) {
        plVar6[1] = (long)&PTR_phy_qca8081_ops_001054b0;
        plVar6[6] = (long)ext_cl22_phy_read;
        plVar6[7] = (long)ext_cl22_phy_write;
        *(undefined4 *)(plVar6 + 2) = 0;
        *(undefined **)(*plVar6 + 0x840) = &macsec_nss_ops;
        *(ulong *)(*plVar6 + 200) = *(ulong *)(*plVar6 + 200) | 0x400000000000000;
      }
      if ((*(ushort *)(plVar6 + 0xe1) & 3) != 0) {
        *(undefined4 *)(plVar6 + 2) = 10;
        *(ushort *)((long)plVar6 + 0x194) = *(ushort *)((long)plVar6 + 0x194) | 0x80;
        iVar1 = of_machine_is_compatible(&DAT_00105e00);
        if (iVar1 == 0) {
          gpiod_add_lookup_table(&DAT_00105538);
          puVar4 = &DAT_001055c8;
        }
        else {
          puVar4 = &DAT_00105500;
        }
        plVar6[0x59] = (long)puVar4;
        sfp_request_gpios();
        plVar6[1] = (long)&DAT_00105600;
      }
    }
    uVar3 = 0;
  }
  return uVar3;
}

