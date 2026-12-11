// rea decompile_all
// name: FUN_00102800
// address: 0x102800
// body: available
// range: 0x102800-0x102de3 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_00102800(long *param_1,int param_2,uint param_3,byte *param_4,undefined4 param_5,
                undefined8 param_6)

{
  undefined2 uVar1;
  short sVar2;
  ushort uVar3;
  undefined4 uVar4;
  int iVar5;
  long lVar6;
  uint *puVar7;
  short *psVar8;
  ulong uVar9;
  undefined1 *puVar10;
  long lVar11;
  undefined4 *puVar12;
  ulong uVar13;
  long lVar14;
  byte *pbVar15;
  byte *pbVar16;
  void *__dest;
  uint uVar17;
  uint uVar18;
  
  uVar3 = (ushort)param_2;
  if ((param_3 >> 8 & 1) != 0) {
    uVar4 = FUN_00100ec0(0x27c0);
    lVar6 = kmalloc_order(0x27c0,0xdc0,uVar4);
    if (lVar6 == 0) {
      return -0xc;
    }
    *(short *)(lVar6 + 0x708) = (short)param_3;
    *(ushort *)(lVar6 + 0x70a) = uVar3;
    *(long **)(lVar6 + 0x710) = param_1;
    *(undefined8 *)(lVar6 + 0x2798) = param_6;
    memset((void *)(lVar6 + 0x730),0xff,0x10);
    *(undefined4 *)(lVar6 + 0x10) = 0xffffffff;
    param_1[(ulong)uVar3 + 0xa5] = lVar6;
    uVar18 = *(uint *)(param_1 + 0xa1);
    param_1[(ulong)uVar18 + 0x125] = lVar6;
    *(uint *)(param_1 + 0xa1) = uVar18 + 1;
    uVar9 = (ulong)(*(ushort *)(lVar6 + 0x70a) >> 6);
    param_1[uVar9 + 0xa2] = param_1[uVar9 + 0xa2] | 1L << ((ulong)*(ushort *)(lVar6 + 0x70a) & 0x3f)
    ;
    uVar18 = *(uint *)(param_1 + 0x59);
    *(int *)((long)param_1 + ((ulong)uVar18 + 0xb8) * 4) = param_2;
    *(uint *)((long)param_1 + ((ulong)*(ushort *)(lVar6 + 0x70a) + 0xbc) * 4) = uVar18;
    uVar9 = (ulong)(*(ushort *)(lVar6 + 0x70a) >> 6);
    param_1[uVar9 + 0x5a] = param_1[uVar9 + 0x5a] | 1L << ((ulong)*(ushort *)(lVar6 + 0x70a) & 0x3f)
    ;
    *(int *)(param_1 + 0x59) = (int)param_1[0x59] + 1;
    *(int *)(param_1 + 0x5a8) = (int)param_1[0x5a8] + 1;
    return 0;
  }
  uVar18 = param_3 & 0x100;
  lVar6 = alloc_etherdev_mqs(0x27c0,*(undefined4 *)(*param_1 + 0x388));
  if (lVar6 == 0) {
    return -0xc;
  }
  *(short *)(lVar6 + 0xf88) = (short)param_3;
  *(ushort *)(lVar6 + 0xf8a) = uVar3;
  uVar17 = *(uint *)(param_1[0x14] + 0x10);
  if (uVar17 < 9) {
    if (uVar17 < 4) {
LAB_001028c0:
      *(long **)(lVar6 + 0xf90) = param_1;
      uVar17 = *(uint *)(param_1[0x14] + 0x10);
      goto joined_r0x00102924;
    }
  }
  else if (uVar17 != 0x16) goto LAB_001028c0;
  *(ushort *)(lVar6 + 0xf8a) = uVar3 + 1;
  *(long **)(lVar6 + 0xf90) = param_1;
  uVar17 = *(uint *)(param_1[0x14] + 0x10);
joined_r0x00102924:
  if (uVar17 < 0x34) {
    puVar7 = (uint *)(lVar6 + 0x1000);
    do {
      *puVar7 = uVar18;
      uVar18 = uVar18 + 1;
      puVar7 = puVar7 + 0x10;
    } while (uVar18 != 0x80);
    *(undefined8 *)(lVar6 + 0x3018) = param_6;
    *(undefined8 *)(lVar6 + 0x650) = param_6;
    *(long *)(lVar6 + 0x880) = lVar6;
    *(undefined8 *)(lVar6 + 0x888) = *(undefined8 *)(param_1[0x14] + 0x40);
    *(long *)(lVar6 + 0x8a8) = lVar6;
    *(code **)(lVar6 + 0x8b0) = switch_port_mdio_read;
    *(code **)(lVar6 + 0x8b8) = switch_port_mdio_write;
    iVar5 = of_machine_is_compatible("econet,en7523");
    if (iVar5 != 0) {
      param_2 = param_2 + (uint)(*(int *)(*(long *)(*(long *)(lVar6 + 0xf90) + 0xa0) + 0x10) == 0xe)
                          * 8;
    }
    *(int *)(lVar6 + 0x890) = param_2;
    *(undefined8 *)(lVar6 + 0x898) = 0x1f0000001f;
    *(byte *)(lVar6 + 0x8a0) =
         *(byte *)(lVar6 + 0x8a0) & 0xf8 |
         *(byte *)(lVar6 + 0x8a0) & 3 | (byte)((*(uint *)(param_1[0x14] + 0x1c) & 1) << 2);
    *(code **)(lVar6 + 0x8c0) = switch_port_link_changed;
    memset((void *)(lVar6 + 0xfb0),0xff,0x10);
    *(undefined1 *)(lVar6 + 0x3006) = 0;
    *(byte *)(lVar6 + 0x3010) = *(byte *)(lVar6 + 0x3010) & 0xfe;
    *(undefined4 *)(lVar6 + 0xfa4) = param_5;
    psVar8 = *(short **)(param_1[0x14] + 0x38);
    *(undefined8 *)(lVar6 + 0xb98) = 0;
    *(undefined8 *)(lVar6 + 0xba0) = 0;
    if ((psVar8 == (short *)0x0) || (*psVar8 == -1)) {
      uVar9 = 0xe000000000000000;
      uVar13 = 1;
    }
    else {
      do {
        sVar2 = psVar8[1];
        if (-1 < sVar2) {
          lVar14 = lVar6 + (ulong)((uint)(int)sVar2 >> 6) * 8;
          *(ulong *)(lVar14 + 0xb98) = *(ulong *)(lVar14 + 0xb98) | 1L << ((long)sVar2 & 0x3fU);
        }
        psVar8 = psVar8 + 8;
      } while (*psVar8 != -1);
      uVar13 = *(ulong *)(lVar6 + 0xba0) | 1;
      uVar9 = *(ulong *)(lVar6 + 0xb98) | 0xe000000000000000;
    }
    *(ulong *)(lVar6 + 0xba0) = uVar13;
    *(ulong *)(lVar6 + 0xb98) = uVar9;
    lVar14 = param_1[0x14];
    if (*(int *)(lVar14 + 0x2c) != 0) {
      puVar10 = (undefined1 *)__kmalloc(*(int *)(lVar14 + 0x2c),0xcc0);
      *(undefined1 **)(lVar6 + 0x3008) = puVar10;
      if (puVar10 == (undefined1 *)0x0) {
        return -0xc;
      }
      lVar14 = param_1[0x14];
      if ((*(int *)(lVar14 + 0x2c) != 0) && (*puVar10 = 0, 1 < *(uint *)(lVar14 + 0x2c))) {
        uVar9 = 1;
        do {
          *(undefined1 *)(*(long *)(lVar6 + 0x3008) + uVar9) = 0;
          uVar18 = (int)uVar9 + 1;
          uVar9 = (ulong)uVar18;
          lVar14 = param_1[0x14];
        } while (uVar18 < *(uint *)(lVar14 + 0x2c));
      }
    }
    uVar18 = *(uint *)(*param_1 + 0x388);
    lVar11 = *(long *)(*param_1 + 0x1f0);
    if (*(long *)(lVar11 + 0x28) == 0) {
      uVar17 = 0;
      if (*(long *)(lVar11 + 0x30) != 0) {
        uVar17 = (uint)(*(long *)(lVar14 + 0x78) != 0);
      }
    }
    else {
      uVar17 = (uint)(*(long *)(lVar14 + 0x78) != 0);
    }
    lVar11 = *(long *)(lVar11 + 0x38);
    lVar14 = ((ulong)(1 < uVar18) * 2 + (long)(int)uVar17) * 2;
    if (lVar11 != 0) {
      lVar14 = lVar14 + 1;
    }
    __dest = *(void **)(&DAT_00108f20 + lVar14 * 8);
    if (__dest == (void *)0x0) {
      __dest = (void *)kmem_cache_alloc(_DAT_0010d440,0xcc0);
      *(void **)(&DAT_00108f20 + lVar14 * 8) = __dest;
      memcpy(__dest,&DAT_0010afb0,0x230);
      if (1 < uVar18) {
        *(code **)((long)__dest + 0x40) = switch_port_select_queue;
      }
      if (uVar17 != 0) {
        *(code **)((long)__dest + 0x20) = switch_port_fast_path_start_xmit;
        *(code **)((long)__dest + 0x28) = switch_port_xmit_fast;
      }
      if (lVar11 != 0) {
        *(code **)((long)__dest + 0x38) = switch_port_features_check;
      }
    }
    *(void **)(lVar6 + 0x1f0) = __dest;
    *(undefined4 **)(lVar6 + 0x1f8) = &DAT_00108d30;
    *(undefined4 *)(lVar6 + 0x460) = *(undefined4 *)(*param_1 + 0x460);
    *(short *)(lVar6 + 0x23e) =
         (short)*(undefined4 *)(param_1[0x14] + 0x18) + *(short *)(lVar6 + 0x23e);
    puVar12 = *(undefined4 **)(lVar6 + 0x300);
    uVar1 = *(undefined2 *)(param_4 + 4);
    *puVar12 = *(undefined4 *)param_4;
    *(undefined2 *)(puVar12 + 1) = uVar1;
    uVar9 = 0;
    pbVar16 = param_4;
    do {
      pbVar15 = pbVar16 + 1;
      uVar9 = (ulong)*pbVar16 | uVar9 << 8;
      pbVar16 = pbVar15;
    } while (pbVar15 != param_4 + 6);
    uVar9 = uVar9 + 1;
    pbVar16 = param_4 + 5;
    do {
      pbVar15 = pbVar16 + -1;
      *pbVar16 = (byte)uVar9;
      uVar9 = uVar9 >> 8;
      pbVar16 = pbVar15;
    } while (pbVar15 != param_4 + -1);
    iVar5 = *(int *)(*param_1 + 0x22c);
    *(int *)(lVar6 + 0x22c) = iVar5;
    uVar17 = iVar5 - *(int *)(param_1[0x14] + 0x18);
    *(uint *)(lVar6 + 0x22c) = uVar17;
    uVar18 = *(uint *)(param_1[0x14] + 0x20);
    if (uVar17 < *(uint *)(param_1[0x14] + 0x20)) {
      uVar18 = uVar17;
    }
    *(uint *)(lVar6 + 0x22c) = uVar18;
    uVar9 = *(ulong *)(*param_1 + 200) & 0x18000151013;
    *(ulong *)(lVar6 + 200) = uVar9;
    *(ulong *)(lVar6 + 0xd0) = *(ulong *)(*param_1 + 0xd0) & 0x18000151013;
    uVar13 = *(ulong *)(*param_1 + 0xe0);
    *(ulong *)(lVar6 + 200) = uVar9 | 0x400000000000000;
    *(ulong *)(lVar6 + 0xe0) = uVar13 & 0x18000151013;
    *(undefined1 *)(lVar6 + 0x494) = 1;
    *(uint *)(lVar6 + 0x21c) = *(uint *)(lVar6 + 0x21c) | 0x80080000;
    *(undefined4 *)(lVar6 + 0x398) = 0;
    *(undefined **)(lVar6 + 0x840) = &macsec_empty_ops;
    netif_carrier_off(lVar6);
    iVar5 = register_netdevice(lVar6);
    if (iVar5 == 0) {
      param_1[(ulong)*(ushort *)(lVar6 + 0xf8a) + 0xa5] = lVar6 + 0x880;
      uVar18 = *(uint *)(param_1 + 0xa1);
      param_1[(ulong)uVar18 + 0x125] = lVar6 + 0x880;
      *(uint *)(param_1 + 0xa1) = uVar18 + 1;
      uVar9 = (ulong)(*(ushort *)(lVar6 + 0xf8a) >> 6);
      param_1[uVar9 + 0xa2] =
           param_1[uVar9 + 0xa2] | 1L << ((ulong)*(ushort *)(lVar6 + 0xf8a) & 0x3f);
      return 0;
    }
    printk("register port failed\n");
  }
  else {
    iVar5 = -0x16;
    printk("unknown switch family %d\n");
  }
  kfree(lVar6);
  return iVar5;
}

