// rea decompile_all
// name: FUN_00724830
// address: 0x724830
// body: available
// range: 0x724830-0x724deb inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


ulong FUN_00724830(long param_1,int param_2,long param_3,uint param_4)

{
  undefined4 uVar1;
  bool bVar2;
  int iVar3;
  uint uVar4;
  long lVar5;
  long lVar6;
  ulong uVar7;
  ulong uVar8;
  long *__s;
  undefined4 *puVar9;
  uint *puVar10;
  int extraout_w1;
  int extraout_w1_00;
  long lVar11;
  long lVar12;
  long lVar13;
  undefined2 local_4e;
  ushort local_4c;
  byte local_4a;
  undefined1 local_49;
  undefined2 local_48;
  undefined4 local_44;
  char acStack_40 [56];
  ushort local_8;
  
  if ((*(short *)(param_1 + 0x20a) != 3) || (*(short *)(param_1 + 0xe) != 0x3a)) {
    return 0xffffffa1;
  }
  iVar3 = *(int *)(param_1 + 1000);
  lVar12 = *(long *)(param_1 + 0x30);
  if (iVar3 == 0) {
    iVar3 = 0xfe;
  }
  lVar5 = FUN_007218f8(lVar12,iVar3);
  if (lVar5 == 0) {
    return 0xfffffffe;
  }
  if (param_2 == 200) {
    if (param_4 < 4) {
      return 0xffffffea;
    }
    rtnl_lock();
    FUN_00722370();
    if (*(long *)(lVar5 + 0x30) == 0) {
      *(long *)(lVar5 + 0x30) = param_1;
      *(ulong *)(param_1 + 0x60) = *(ulong *)(param_1 + 0x60) | 0x1000000;
      *(int *)(*(long *)(lVar12 + 0x708) + 0x6c) = *(int *)(*(long *)(lVar12 + 0x708) + 0x6c) + 1;
      FUN_007222ec();
      FUN_006f7d64(lVar12,0x50,4,0xffffffff,*(undefined8 *)(lVar12 + 0x708));
LAB_007249c8:
      uVar8 = 0;
      goto LAB_00724980;
    }
    FUN_007222ec();
LAB_0072497c:
    uVar8 = 0xffffff9e;
    goto LAB_00724980;
  }
  if ((param_1 != *(long *)(lVar5 + 0x30)) &&
     (uVar8 = ns_capable(*(undefined8 *)(lVar12 + 0x50),0xc), (uVar8 & 1) == 0)) {
    return 0xfffffff3;
  }
  switch(param_2) {
  case 0xc9:
    uVar8 = FUN_007246ec(param_1);
    return uVar8 & 0xffffffff;
  case 0xca:
    if (param_4 < 0xc) {
      return 0xffffffea;
    }
    lVar6 = FUN_00722034(&local_4c,param_3,0xc);
    if (lVar6 != 0) {
      return 0xfffffff2;
    }
    if (0x1f < local_4c) {
      return 0xffffffe9;
    }
    rtnl_lock();
    lVar13 = *(long *)(lVar5 + 0x30);
    lVar6 = FUN_006d299c(lVar5,local_4c);
    if (lVar6 == 0) {
      if (local_4a == 0) {
        lVar6 = dev_get_by_index(lVar12,local_48);
        if (lVar6 == 0) {
          uVar8 = 0xffffff9d;
          goto LAB_00724980;
        }
        uVar4 = dev_set_allmulti(lVar6,1);
        if (uVar4 != 0) {
LAB_00724b00:
          uVar8 = (ulong)uVar4;
          FUN_00721870(lVar6);
          goto LAB_00724980;
        }
LAB_00724b30:
        lVar11 = *(long *)(lVar6 + 0x2e0);
        if (lVar11 != 0) {
          *(int *)(lVar11 + 0x184) = *(int *)(lVar11 + 0x184) + 1;
          FUN_006f7d64(*(undefined8 *)(lVar6 + 0x4a0),0x50,4,*(undefined4 *)(lVar6 + 0x100));
        }
        __s = (long *)kmem_cache_alloc(0,0xcc0);
        if (__s == (long *)0x0) {
          uVar8 = 0xfffffff4;
          goto LAB_00724980;
        }
        memset(__s,0,0x80);
        *(uint *)(__s + 2) = (uint)local_4c;
        lVar11 = *(long *)(lVar5 + 0x70);
        *(long **)(lVar11 + 8) = __s;
        *__s = lVar11;
        __s[1] = lVar5 + 0x70;
        *(long **)(lVar5 + 0x70) = __s;
        FUN_006d2b54(__s,lVar6,local_44,local_49,(uint)local_4a | (uint)(param_1 != lVar13) << 0xf,1
                    );
        FUN_00722370();
        __s[3] = lVar6;
        if ((*(ushort *)((long)__s + 0x4a) & 1) != 0) {
          *(long **)(lVar5 + 0x128) = __s;
        }
        FUN_007222ec();
        FUN_00722934(lVar12,8,__s,(uint)local_4c,*(undefined4 *)(lVar5 + 0x28));
        goto LAB_007249c8;
      }
      if (local_4a != 1) {
        uVar8 = 0xffffffea;
        goto LAB_00724980;
      }
      if (*(long *)(lVar5 + 0x128) == 0) {
        if (*(uint *)(lVar5 + 0x28) == 0xfe) {
          strcpy(acStack_40,"pim6reg");
        }
        else {
          sprintf(acStack_40,"pim6reg%u",*(uint *)(lVar5 + 0x28));
        }
        lVar6 = alloc_netdev_mqs(0,acStack_40,0,&LAB_00721a38,1);
        if (lVar6 != 0) {
          *(long *)(lVar6 + 0x4a0) = lVar12;
          iVar3 = register_netdevice();
          if (iVar3 == 0) {
            iVar3 = dev_open(lVar6,0);
            if (iVar3 == 0) {
              FUN_00721894(lVar6);
              uVar4 = dev_set_allmulti(lVar6,1);
              if (uVar4 == 0) goto LAB_00724b30;
              unregister_netdevice_queue(lVar6,0);
              goto LAB_00724b00;
            }
            unregister_netdevice_queue(lVar6,0);
          }
          else {
            free_netdev(lVar6);
          }
        }
        uVar8 = 0xffffff97;
        goto LAB_00724980;
      }
    }
    goto LAB_0072497c;
  case 0xcb:
    if (param_4 < 2) {
      return 0xffffffea;
    }
    lVar12 = FUN_00722034(&local_4e,param_3,2);
    if (lVar12 != 0) {
      return 0xfffffff2;
    }
    rtnl_lock();
    uVar7 = FUN_00722e1c(lVar5,local_4e,0,0);
    break;
  case 0xcc:
  case 0xcd:
    iVar3 = -1;
    goto LAB_007248f0;
  default:
    return 0xffffffa4;
  case 0xcf:
    if (param_4 != 4) {
      return 0xffffffea;
    }
    lVar12 = FUN_0072181c(param_3,4);
    if (lVar12 == 0) {
      return 0xfffffff2;
    }
    FUN_0072184c(param_3);
    puVar9 = (undefined4 *)FUN_00721844();
    FUN_0072183c(puVar9,*puVar9);
    *(bool *)(lVar5 + 0x120) = extraout_w1 != 0;
    return 0;
  case 0xd0:
    if (param_4 != 4) {
      return 0xffffffea;
    }
    lVar12 = FUN_0072181c(param_3,4);
    if (lVar12 == 0) {
      return 0xfffffff2;
    }
    uVar8 = 0;
    FUN_0072184c(param_3);
    puVar9 = (undefined4 *)FUN_00721844();
    FUN_0072183c(puVar9,*puVar9);
    bVar2 = extraout_w1_00 != 0;
    rtnl_lock();
    if ((bool)*(char *)(lVar5 + 0x121) != bVar2) {
      *(bool *)(lVar5 + 0x120) = bVar2;
      *(bool *)(lVar5 + 0x121) = bVar2;
    }
    goto LAB_00724980;
  case 0xd1:
    if (param_4 != 4) {
      return 0xffffffea;
    }
    lVar6 = FUN_0072181c(param_3,4);
    if (lVar6 == 0) {
      return 0xfffffff2;
    }
    uVar8 = 0;
    FUN_0072184c(param_3);
    puVar10 = (uint *)FUN_00721844();
    uVar4 = *puVar10;
    FUN_0072183c();
    if (99999999 < uVar4) {
      return 0xffffffea;
    }
    if (param_1 == *(long *)(lVar5 + 0x30)) {
      return 0xfffffff0;
    }
    rtnl_lock();
    uVar7 = FUN_00722150(lVar12,uVar4);
    if (uVar7 < 0xfffffffffffff001) {
      *(uint *)(param_1 + 1000) = uVar4;
      goto LAB_00724980;
    }
    break;
  case 0xd2:
  case 0xd3:
    iVar3 = 0;
LAB_007248f0:
    if (param_4 < 0x40) {
      return 0xffffffea;
    }
    lVar6 = FUN_00722034(acStack_40,param_3,0x40);
    if (lVar6 != 0) {
      return 0xfffffff2;
    }
    uVar4 = (uint)local_8;
    if (iVar3 != 0) {
      uVar4 = 0xffffffff;
    }
    rtnl_lock();
    if (param_2 == 0xcd || param_2 == 0xd3) {
      uVar7 = FUN_007241c4(lVar5,acStack_40,uVar4);
    }
    else {
      uVar7 = FUN_00723c64(lVar12,lVar5,acStack_40,*(long *)(lVar5 + 0x30) == param_1,uVar4,
                           param_3 + 0x40);
    }
    break;
  case 0xd4:
    if (param_4 != 4) {
      return 0xffffffea;
    }
    lVar12 = FUN_0072181c(param_3,4);
    if (lVar12 == 0) {
      return 0xfffffff2;
    }
    uVar8 = 0;
    FUN_0072184c(param_3);
    puVar9 = (undefined4 *)FUN_00721844();
    uVar1 = *puVar9;
    FUN_0072183c();
    rtnl_lock();
    FUN_00724260(lVar5,uVar1);
    goto LAB_00724980;
  }
  uVar8 = uVar7 & 0xffffffff;
LAB_00724980:
  rtnl_unlock();
  return uVar8;
}

