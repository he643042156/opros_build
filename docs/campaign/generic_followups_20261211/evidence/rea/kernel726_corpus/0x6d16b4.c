// rea decompile_all
// name: FUN_006d16b4
// address: 0x6d16b4
// body: available
// range: 0x6d16b4-0x6d1d1f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


ulong FUN_006d16b4(long param_1,int param_2,long param_3,uint param_4)

{
  undefined4 uVar1;
  bool bVar2;
  uint uVar3;
  int iVar4;
  long lVar5;
  long lVar6;
  ulong uVar7;
  long *__s;
  undefined4 *puVar8;
  int extraout_w1;
  int extraout_w1_00;
  long lVar9;
  ulong uVar10;
  byte bVar11;
  long lVar12;
  long lVar13;
  long lVar14;
  ushort local_44;
  byte local_42;
  undefined1 local_41;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 uStack_38;
  char acStack_34 [16];
  undefined8 local_24;
  undefined8 local_1c;
  undefined8 local_14;
  undefined8 uStack_c;
  byte local_4;
  
  lVar12 = *(long *)(param_1 + 0x30);
  rtnl_lock();
  if ((*(short *)(param_1 + 0x20a) != 3) || (*(short *)(param_1 + 0xe) != 2)) {
    uVar10 = 0xffffffa1;
    goto LAB_006d16f4;
  }
  iVar4 = *(int *)(param_1 + 0x3c4);
  if (iVar4 == 0) {
    iVar4 = 0xfd;
  }
  lVar5 = FUN_006cda00(lVar12,iVar4);
  if (lVar5 == 0) {
    uVar10 = 0xfffffffe;
    goto LAB_006d16f4;
  }
  if (param_2 == 200) {
    if (param_4 == 4) {
      if (*(long *)(lVar5 + 0x30) == 0) {
        uVar3 = FUN_00680fb0(param_1,1,FUN_006d110c);
        uVar10 = (ulong)uVar3;
        if (uVar3 == 0) {
          *(long *)(lVar5 + 0x30) = param_1;
          *(int *)(*(long *)(lVar12 + 0x2a8) + 0xc) = *(int *)(*(long *)(lVar12 + 0x2a8) + 0xc) + 1;
          FUN_006b1924(lVar12,0x50,4,0xffffffff,*(undefined8 *)(lVar12 + 0x2a8));
        }
        goto LAB_006d16f4;
      }
      goto LAB_006d18c4;
    }
    goto LAB_006d17cc;
  }
  if ((param_1 != *(long *)(lVar5 + 0x30)) &&
     (uVar10 = ns_capable(*(undefined8 *)(lVar12 + 0x50),0xc), (uVar10 & 1) == 0)) {
LAB_006d174c:
    uVar10 = 0xfffffff3;
    goto LAB_006d16f4;
  }
  switch(param_2) {
  case 0xc9:
    if (param_1 == *(long *)(lVar5 + 0x30)) {
      rtnl_unlock();
      uVar10 = FUN_00680fb0(param_1,0,0);
      return uVar10 & 0xffffffff;
    }
    goto LAB_006d174c;
  case 0xca:
  case 0xcb:
    if (param_4 == 0x10) {
      lVar6 = FUN_006cde28(&local_44,param_3,0x10);
      if (lVar6 != 0) goto LAB_006d1888;
      if (param_2 != 0xca) {
        uVar7 = FUN_006cf4d4(lVar5,local_44,0,0);
        goto LAB_006d1b90;
      }
      lVar13 = *(long *)(lVar5 + 0x30);
      local_24 = 0;
      local_1c = 0;
      local_14 = 0;
      uStack_c = 0;
      local_4 = 0;
      lVar6 = FUN_006d299c(lVar5,local_44);
      if (lVar6 == 0) {
        if (local_42 != 4) {
          if (local_42 < 5) {
            if (local_42 == 0) {
              lVar6 = __ip_dev_find(lVar12,local_3c,1);
              if (lVar6 == 0) goto LAB_006d1944;
LAB_006d1a40:
              uVar3 = dev_set_allmulti(lVar6,1);
              uVar10 = (ulong)uVar3;
              if (uVar3 == 0) goto LAB_006d1a54;
            }
            else {
              if (local_42 != 1) break;
              lVar6 = FUN_006ceaa8(lVar12,&local_44);
              if (lVar6 == 0) goto LAB_006d19ac;
              uVar3 = dev_set_allmulti(lVar6,1);
              uVar10 = (ulong)uVar3;
              if (uVar3 == 0) goto LAB_006d1a54;
              FUN_006ce588(lVar6,&local_44);
            }
LAB_006d1a0c:
            FUN_006cd998(lVar6);
            goto LAB_006d16f4;
          }
          if (local_42 == 8) {
            lVar6 = dev_get_by_index(lVar12,local_3c);
            if (lVar6 != 0) {
              if (*(long *)(lVar6 + 0x2d8) != 0) goto LAB_006d1a40;
LAB_006d1940:
              FUN_006cd998(lVar6);
            }
LAB_006d1944:
            uVar10 = 0xffffff9d;
            goto LAB_006d16f4;
          }
          break;
        }
        if (*(long *)(lVar5 + 0x128) == 0) {
          if (*(uint *)(lVar5 + 0x28) == 0xfd) {
            strcpy(acStack_34,"pimreg");
          }
          else {
            sprintf(acStack_34,"pimreg%u",*(uint *)(lVar5 + 0x28));
          }
          lVar6 = alloc_netdev_mqs(0,acStack_34,0,&LAB_006cdb2c,1);
          if (lVar6 != 0) {
            *(long *)(lVar6 + 0x4a0) = lVar12;
            iVar4 = register_netdevice();
            if (iVar4 == 0) {
              uVar10 = FUN_006cea14(lVar6);
              if (((uVar10 & 1) != 0) && (iVar4 = dev_open(lVar6,0), iVar4 == 0)) {
                FUN_006cd9bc(lVar6);
                uVar3 = dev_set_allmulti(lVar6,1);
                uVar10 = (ulong)uVar3;
                if (uVar3 != 0) {
                  unregister_netdevice_queue(lVar6,0);
                  goto LAB_006d1a0c;
                }
LAB_006d1a54:
                lVar14 = *(long *)(lVar6 + 0x2d8);
                if (lVar14 != 0) {
                  __s = (long *)kmem_cache_alloc(0,0xcc0);
                  if (__s == (long *)0x0) {
                    uVar10 = 0xfffffff4;
                  }
                  else {
                    memset(__s,0,0x80);
                    *(uint *)(__s + 2) = (uint)local_44;
                    lVar9 = *(long *)(lVar5 + 0x70);
                    *(long **)(lVar9 + 8) = __s;
                    *__s = lVar9;
                    __s[1] = lVar5 + 0x70;
                    *(long **)(lVar5 + 0x70) = __s;
                    *(int *)(lVar14 + 0xcc) = *(int *)(lVar14 + 0xcc) + 1;
                    FUN_006b1924(lVar12,0x50,4,*(undefined4 *)(lVar6 + 0x100),lVar14 + 0xc0);
                    FUN_00678150(lVar14);
                    FUN_006d2b54(__s,lVar6,local_40,local_41,
                                 (uint)local_42 | (uint)(param_1 != lVar13) << 0xf,5);
                    iVar4 = dev_get_port_parent_id(lVar6,&local_24,1);
                    bVar11 = local_4;
                    if (iVar4 == 0) {
                      memcpy(__s + 10,&local_24,(ulong)local_4);
                    }
                    else {
                      bVar11 = 0;
                    }
                    *(byte *)(__s + 0xe) = bVar11;
                    *(ulong *)((long)__s + 0x74) = CONCAT44(uStack_38,local_3c);
                    FUN_006ce4ac();
                    __s[3] = lVar6;
                    if ((*(ushort *)((long)__s + 0x4a) >> 2 & 1) != 0) {
                      *(long **)(lVar5 + 0x128) = __s;
                    }
                    FUN_006cddc0(&DAT_00bd2cf8);
                    uVar10 = 0;
                    FUN_006ce910(lVar12,8,__s,local_44,*(undefined4 *)(lVar5 + 0x28));
                  }
                  goto LAB_006d16f4;
                }
                goto LAB_006d1940;
              }
              unregister_netdevice_queue(lVar6,0);
            }
            else {
              free_netdev(lVar6);
            }
          }
LAB_006d19ac:
          uVar10 = 0xffffff97;
          goto LAB_006d16f4;
        }
      }
LAB_006d18c4:
      uVar10 = 0xffffff9e;
      goto LAB_006d16f4;
    }
    break;
  case 0xcc:
  case 0xcd:
    iVar4 = -1;
    goto LAB_006d177c;
  default:
    uVar10 = 0xffffffa4;
    goto LAB_006d16f4;
  case 0xcf:
    if (param_4 != 4) break;
    lVar12 = FUN_006cd944(param_3,4);
    if (lVar12 != 0) {
      uVar10 = 0;
      FUN_006cd974(param_3);
      puVar8 = (undefined4 *)FUN_006cd96c();
      FUN_006cd964(puVar8,*puVar8);
      *(bool *)(lVar5 + 0x120) = extraout_w1 != 0;
      goto LAB_006d16f4;
    }
    goto LAB_006d1888;
  case 0xd0:
    if (param_4 == 4) {
      lVar12 = FUN_006cd944(param_3,4);
      if (lVar12 != 0) {
        uVar10 = 0;
        FUN_006cd974(param_3);
        puVar8 = (undefined4 *)FUN_006cd96c();
        FUN_006cd964(puVar8,*puVar8);
        bVar2 = extraout_w1_00 != 0;
        if ((bool)*(char *)(lVar5 + 0x121) != bVar2) {
          *(bool *)(lVar5 + 0x120) = bVar2;
          *(bool *)(lVar5 + 0x121) = bVar2;
          *(bool *)(lVar5 + 0x122) = extraout_w1_00 == 4;
        }
        goto LAB_006d16f4;
      }
      goto LAB_006d1888;
    }
    break;
  case 0xd1:
    if (param_4 != 4) break;
    lVar6 = FUN_006cd944(param_3,4);
    if (lVar6 == 0) goto LAB_006d1888;
    uVar10 = 0;
    FUN_006cd974(param_3);
    puVar8 = (undefined4 *)FUN_006cd96c();
    uVar1 = *puVar8;
    FUN_006cd964();
    if (param_1 == *(long *)(lVar5 + 0x30)) {
      uVar10 = 0xfffffff0;
      goto LAB_006d16f4;
    }
    uVar7 = FUN_006ce2d0(lVar12,uVar1);
    if (uVar7 < 0xfffffffffffff001) {
      *(undefined4 *)(param_1 + 0x3c4) = uVar1;
      goto LAB_006d16f4;
    }
    goto LAB_006d1b90;
  case 0xd2:
  case 0xd3:
    iVar4 = 0;
LAB_006d177c:
    if (0x1f < param_4) {
      lVar6 = FUN_006cde28(&local_24,param_3,0x20);
      if (lVar6 == 0) {
        uVar3 = (uint)(ushort)local_1c;
        if (iVar4 != 0) {
          uVar3 = 0xffffffff;
        }
        if (param_2 == 0xcd || param_2 == 0xd3) {
          uVar7 = FUN_006d13d8(lVar5,&local_24);
        }
        else {
          uVar7 = FUN_006d0838(lVar12,lVar5,&local_24,*(long *)(lVar5 + 0x30) == param_1,uVar3,
                               param_3 + 0x20);
        }
LAB_006d1b90:
        uVar10 = uVar7 & 0xffffffff;
      }
      else {
LAB_006d1888:
        uVar10 = 0xfffffff2;
      }
      goto LAB_006d16f4;
    }
    break;
  case 0xd4:
    if (param_4 == 4) {
      lVar12 = FUN_006cd944(param_3,4);
      if (lVar12 != 0) {
        uVar10 = 0;
        FUN_006cd974(param_3);
        puVar8 = (undefined4 *)FUN_006cd96c();
        FUN_006cd964(puVar8,*puVar8);
        FUN_006d0f60(lVar5);
        goto LAB_006d16f4;
      }
      goto LAB_006d1888;
    }
  }
LAB_006d17cc:
  uVar10 = 0xffffffea;
LAB_006d16f4:
  rtnl_unlock();
  return uVar10;
}

