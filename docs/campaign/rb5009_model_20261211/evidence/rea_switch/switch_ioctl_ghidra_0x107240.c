// rea decompile_all
// name: switch_ioctl
// address: 0x107240
// body: available
// range: 0x107240-0x10793f inclusive
// range: 0x107948-0x107a2b inclusive
// range: 0x107a34-0x107b1f inclusive
// range: 0x107b28-0x107c37 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x1072e8 to 0x10d398 <EXTERNAL>::generic_mii_ioctl (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


ulong switch_ioctl(long param_1,long param_2,undefined8 param_3)

{
  ushort uVar1;
  bool bVar2;
  undefined2 uVar3;
  uint uVar4;
  long lVar5;
  uint *puVar6;
  ulong __n;
  ulong uVar7;
  ulong uVar8;
  uint uVar9;
  long lVar10;
  ulong uVar11;
  int iVar12;
  ulong uVar13;
  size_t sVar14;
  code *pcVar15;
  uint uVar16;
  uint local_d4;
  undefined4 local_d0;
  uint local_cc [2];
  undefined1 auStack_c3 [3];
  uint local_c0 [48];
  
  iVar12 = (int)param_3;
  if (0xe < iVar12 - 0x89f0U) {
    if (1 < iVar12 - 0x8948U) {
      uVar8 = generic_mii_ioctl(param_1 + 0x8d8,param_2 + 0x10,param_3,0);
      return uVar8;
    }
    if (iVar12 == 0x8948) {
      if (*(int *)(param_1 + 0x8d8) == -1) {
        return 0xffffffea;
      }
      if (*(code **)(param_1 + 0x8f8) != (code *)0x0) {
        uVar1 = *(ushort *)(param_2 + 0x10);
        uVar9 = (uint)uVar1;
        uVar16 = (uint)*(ushort *)(param_2 + 0x12);
        if (0xff < uVar1) {
          uVar9 = uVar1 & 0xff;
          uVar16 = (uint)*(ushort *)(param_2 + 0x12) | (uVar1 & 0xff00) << 8;
        }
        uVar3 = (**(code **)(param_1 + 0x8f8))(*(undefined8 *)(param_1 + 0x880),uVar9,uVar16);
        *(undefined2 *)(param_2 + 0x16) = uVar3;
      }
    }
    else {
      if (*(int *)(param_1 + 0x8d8) == -1) {
        return 0xffffffea;
      }
      if (*(code **)(param_1 + 0x900) != (code *)0x0) {
        uVar1 = *(ushort *)(param_2 + 0x10);
        uVar9 = (uint)uVar1;
        uVar16 = (uint)*(ushort *)(param_2 + 0x12);
        if (0xff < uVar1) {
          uVar9 = uVar1 & 0xff;
          uVar16 = (uint)*(ushort *)(param_2 + 0x12) | (uVar1 & 0xff00) << 8;
        }
        (**(code **)(param_1 + 0x900))
                  (*(undefined8 *)(param_1 + 0x880),uVar9,uVar16,*(undefined2 *)(param_2 + 0x14));
      }
    }
    return 0;
  }
  lVar5 = param_1 + 0x880;
  if (*(long *)(param_1 + 0x920) == 0) {
    return 0xffffffff;
  }
  lVar10 = sp_el0;
  uVar13 = *(ulong *)(param_2 + 0x10);
  bVar2 = 0xfffffffffffffff7 < uVar13;
  uVar8 = uVar13 + 8;
  uVar7 = 0;
  if (!bVar2 || uVar8 == 0) {
    uVar7 = *(ulong *)(lVar10 + 8);
  }
  if (bVar2) {
    uVar8 = 0xffffffffffffffff;
  }
  if ((CARRY8(uVar8,~uVar7) || CARRY8(uVar8 + ~uVar7,(ulong)bVar2)) && uVar8 != uVar7 + !bVar2) {
    puVar6 = &local_d4;
    sVar14 = 8;
LAB_001072a8:
    memset(puVar6,0,sVar14);
    return 0xffffffea;
  }
  if (((long)(uVar13 << 8) >> 8 & uVar13 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff)) != 0) {
    uVar13 = 0;
  }
  sVar14 = __arch_copy_from_user(&local_d4,uVar13,8);
  puVar6 = (uint *)((long)local_cc - sVar14);
  if (sVar14 != 0) goto LAB_001072a8;
  if (iVar12 == 0x89fe) {
    if (local_d4 != 0xb) {
      if (0xb < local_d4) {
        return 0xffffffea;
      }
      if (local_d4 == 9) {
        pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0xa0);
        if (pcVar15 != (code *)0x0) {
          (*pcVar15)(lVar5,local_d0);
        }
      }
      else {
        if (local_d4 == 10) {
          return 0xffffffea;
        }
        if (local_d4 == 7) {
          pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0xd0);
          if (pcVar15 != (code *)0x0) {
            uVar9 = local_d0 & 0xfff;
            uVar16 = local_d0 >> 0xc & 0xfff;
            if (uVar9 <= uVar16) {
              uVar4 = local_d0 >> 0x18;
              for (; (*pcVar15)(lVar5,uVar4,uVar9), uVar16 != uVar9; uVar9 = uVar9 + 1 & 0xffff) {
                pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0xd0);
              }
            }
          }
        }
        else {
          if (5 < local_d4) {
            return 0xffffffea;
          }
          if (local_d4 < 4) {
            if (local_d4 == 0) {
              lVar5 = *(long *)(lVar5 + (ulong)local_d0._2_1_ * 8 + 0x528);
              if (lVar5 == 0) {
                return 0xffffffea;
              }
              if (*(long *)(*(long *)(*(long *)(lVar5 + 0x710) + 0xa0) + 0x198) == 0) {
                return 0xffffffea;
              }
              lVar10 = sp_el0;
              uVar8 = *(long *)(param_2 + 0x10) + 8;
              bVar2 = 0xfffffffffffffff7 < uVar8;
              uVar7 = *(long *)(param_2 + 0x10) + 0x10;
              uVar13 = 0;
              if (!bVar2 || uVar7 == 0) {
                uVar13 = *(ulong *)(lVar10 + 8);
              }
              if (bVar2) {
                uVar7 = 0xffffffffffffffff;
              }
              if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) &&
                  uVar7 != uVar13 + !bVar2) {
                puVar6 = local_c0;
                sVar14 = 8;
              }
              else {
                if (((long)(uVar8 * 0x100) >> 8 & uVar8 &
                    (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff)) != 0) {
                  uVar8 = 0;
                }
                sVar14 = __arch_copy_from_user(local_c0,uVar8,8);
                puVar6 = (uint *)((long)local_c0 + (8 - sVar14));
                if (sVar14 == 0) {
                  uVar8 = (**(code **)(*(long *)(*(long *)(lVar5 + 0x710) + 0xa0) + 0x198))
                                    (lVar5,local_d0 >> 0x18,local_d0 & 0xffff,local_c0[0],
                                     local_c0[1]);
                  return uVar8;
                }
              }
              memset(puVar6,0,sVar14);
              return 0xffffffea;
            }
            if (local_d4 != 2) {
              return 0xffffffea;
            }
            uVar13 = (ulong)local_d0;
            lVar10 = sp_el0;
            bVar2 = 0xfffffffffffffffb < uVar13;
            uVar8 = uVar13 + 4;
            uVar7 = 0;
            if (!bVar2 || uVar8 == 0) {
              uVar7 = *(ulong *)(lVar10 + 8);
            }
            if (bVar2) {
              uVar8 = 0xffffffffffffffff;
            }
            if ((CARRY8(uVar8,~uVar7) || CARRY8(uVar8 + ~uVar7,(ulong)bVar2)) &&
                uVar8 != uVar7 + !bVar2) {
              puVar6 = local_c0;
              sVar14 = 4;
            }
            else {
              if ((uVar13 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff)) != 0) {
                uVar13 = 0;
              }
              sVar14 = __arch_copy_from_user(local_c0,uVar13,4);
              puVar6 = (uint *)((long)local_c0 + (4 - sVar14));
              if (sVar14 == 0) {
                *(uint *)(param_1 + 0x5b38) = local_c0[0];
                pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x98);
                if (pcVar15 != (code *)0x0) {
                  (*pcVar15)(lVar5,param_1 + 0x5b38);
                }
                goto LAB_00107458;
              }
            }
            goto LAB_00107554;
          }
          lVar10 = *(long *)(param_1 + 0x920);
          if (*(long *)(lVar10 + 0xb8) != 0) {
            uVar9 = local_d0 & 0xfff;
            uVar16 = local_d0 >> 0xc & 0xfff;
            if (uVar9 <= uVar16) {
              if (local_d4 == 4) {
                uVar4 = local_d0 >> 0x18;
                for (; (**(code **)(lVar10 + 0xb8))(lVar5,0,uVar9,uVar4), uVar16 != uVar9;
                    uVar9 = uVar9 + 1 & 0xffff) {
                  lVar10 = *(long *)(param_1 + 0x920);
                }
              }
              else {
                for (; (**(code **)(lVar10 + 0xc0))(lVar5,0,uVar9), uVar9 != uVar16;
                    uVar9 = uVar9 + 1 & 0xffff) {
                  lVar10 = *(long *)(param_1 + 0x920);
                }
              }
            }
          }
        }
      }
      goto LAB_00107458;
    }
    if (*(long *)(*(long *)(param_1 + 0x920) + 0x110) == 0) goto LAB_00107458;
    uVar8 = *(long *)(param_2 + 0x10) + 8;
    bVar2 = 0xfffffffffffffff6 < uVar8;
    uVar7 = *(long *)(param_2 + 0x10) + 0x11;
    uVar13 = 0;
    if (!bVar2 || uVar7 == 0) {
      uVar13 = *(ulong *)(lVar10 + 8);
    }
    if (bVar2) {
      uVar7 = 0xffffffffffffffff;
    }
    if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) && uVar7 != uVar13 + !bVar2)
    {
      puVar6 = local_cc;
      sVar14 = 9;
LAB_00107554:
      memset(puVar6,0,sVar14);
      return 0xffffffea;
    }
    if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff)) != 0) {
      uVar8 = 0;
    }
    sVar14 = __arch_copy_from_user(local_cc,uVar8,9);
    if (sVar14 != 0) {
      puVar6 = (uint *)(auStack_c3 + -sVar14);
      goto LAB_00107554;
    }
    mutex_lock(param_1 + 0x5b78);
    (**(code **)(*(long *)(param_1 + 0x920) + 0x110))(lVar5,local_cc,local_c0);
    mutex_unlock(param_1 + 0x5b78);
    uVar8 = *(long *)(param_2 + 0x10) + 8;
    bVar2 = 0xffffffffffffffe7 < uVar8;
    uVar7 = *(long *)(param_2 + 0x10) + 0x20;
    uVar13 = 0;
    if (!bVar2 || uVar7 == 0) {
      uVar13 = *(ulong *)(lVar10 + 8);
    }
    if (bVar2) {
      uVar7 = 0xffffffffffffffff;
    }
    if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) && uVar7 != uVar13 + !bVar2)
    {
      return 0xffffffea;
    }
    lVar5 = sp_el0;
    if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar5 + 8) ^ 0xffffffffffffffff)) != 0) {
      uVar8 = 0;
    }
    uVar8 = __arch_copy_to_user(uVar8,local_c0,0x18);
  }
  else {
    if (iVar12 == 0x89fc) {
      pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x188);
joined_r0x001078bc:
      if (pcVar15 == (code *)0x0) {
        return 0xfffffff0;
      }
      uVar8 = (*pcVar15)(lVar5,*(undefined8 *)(param_2 + 0x10));
      return uVar8;
    }
    if (iVar12 == 0x89fd) goto LAB_00107458;
    if (iVar12 == 0x89fb) {
      pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x180);
      goto joined_r0x001078bc;
    }
    if (iVar12 == 0x89fa) {
      local_d4 = *(uint *)(param_1 + 0x35c0);
      local_d0 = *(uint *)(param_1 + 0x940) | *(int *)(param_1 + 0x944) << 0x10;
      goto LAB_00107458;
    }
    if (iVar12 == 0x89f9) {
      if (*(long *)(*(long *)(param_1 + 0x920) + 0x170) != 0) {
        if (0x18 < local_d4) {
          printk("switch: no more than 24 reg writes in one batch\n");
                    /* WARNING: Does not return */
          pcVar15 = (code *)SoftwareBreakpoint(0x800,0x107940);
          (*pcVar15)();
        }
        lVar10 = sp_el0;
        uVar8 = *(long *)(param_2 + 0x10) + 8;
        uVar11 = (ulong)local_d4 * 8;
        bVar2 = CARRY8(uVar8,uVar11);
        uVar7 = uVar8 + uVar11;
        uVar13 = 0;
        if (!bVar2 || uVar7 == 0) {
          uVar13 = *(ulong *)(lVar10 + 8);
        }
        if (bVar2) {
          uVar7 = 0xffffffffffffffff;
        }
        __n = uVar11;
        if (!CARRY8(uVar7,~uVar13) && !CARRY8(uVar7 + ~uVar13,(ulong)bVar2) ||
            uVar7 == uVar13 + !bVar2) {
          if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff))
              != 0) {
            uVar8 = 0;
          }
          __n = __arch_copy_from_user(local_c0,uVar8,uVar11);
        }
        if (__n != 0) {
          memset((void *)((long)local_c0 + (uVar11 - __n)),0,__n);
          return 0xffffffea;
        }
        if (local_d4 != 0) {
          uVar9 = 0;
          puVar6 = local_c0;
          do {
            uVar9 = uVar9 + 1;
            (**(code **)(*(long *)(param_1 + 0x920) + 0x170))(lVar5,*puVar6,puVar6[1]);
            puVar6 = puVar6 + 2;
          } while (uVar9 < local_d4);
        }
      }
      goto LAB_00107458;
    }
    if (iVar12 != 0x89f8) {
      if (iVar12 == 0x89f5) {
        lVar10 = sp_el0;
        uVar8 = *(long *)(param_2 + 0x10) + 8;
        bVar2 = 0xfffffffffffffff7 < uVar8;
        uVar7 = *(long *)(param_2 + 0x10) + 0x10;
        uVar13 = 0;
        if (!bVar2 || uVar7 == 0) {
          uVar13 = *(ulong *)(lVar10 + 8);
        }
        if (bVar2) {
          uVar7 = 0xffffffffffffffff;
        }
        if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) &&
            uVar7 != uVar13 + !bVar2) {
          puVar6 = local_c0;
          sVar14 = 8;
        }
        else {
          if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff))
              != 0) {
            uVar8 = 0;
          }
          sVar14 = __arch_copy_from_user(local_c0,uVar8,8);
          puVar6 = (uint *)((long)local_c0 + (8 - sVar14));
          if (sVar14 == 0) {
            pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x158);
            if (pcVar15 != (code *)0x0) {
              (*pcVar15)(lVar5,local_c0[0],local_c0[1]);
            }
            goto LAB_00107458;
          }
        }
        goto LAB_00107554;
      }
      if (iVar12 < 0x89f6) {
        if (iVar12 == 0x89f0) {
          local_d4 = *(uint *)(param_1 + 0x88c);
        }
        else if (iVar12 == 0x89f1) {
          local_d4 = *(uint *)(param_1 + 0x890);
        }
      }
      goto LAB_00107458;
    }
    pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x168);
    if (pcVar15 == (code *)0x0) goto LAB_00107458;
    if (local_d0 == 0) {
      local_d4 = (*pcVar15)(lVar5,local_d4);
      goto LAB_00107458;
    }
    if (0x18 < local_d0) {
      printk("switch: no more than 10 reg read in one batch\n");
                    /* WARNING: Does not return */
      pcVar15 = (code *)SoftwareBreakpoint(0x800,0x107a2c);
      (*pcVar15)();
    }
    lVar10 = sp_el0;
    uVar8 = *(long *)(param_2 + 0x10) + 8;
    bVar2 = 0xfffffffffffffff7 < uVar8;
    uVar7 = *(long *)(param_2 + 0x10) + 0x10;
    uVar13 = 0;
    if (!bVar2 || uVar7 == 0) {
      uVar13 = *(ulong *)(lVar10 + 8);
    }
    if (bVar2) {
      uVar7 = 0xffffffffffffffff;
    }
    if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) && uVar7 != uVar13 + !bVar2)
    {
      puVar6 = local_cc;
      sVar14 = 8;
      goto LAB_00107554;
    }
    if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff)) != 0) {
      uVar8 = 0;
    }
    sVar14 = __arch_copy_from_user(local_cc,uVar8,8);
    puVar6 = (uint *)((long)local_cc + (8 - sVar14));
    if (sVar14 != 0) goto LAB_00107554;
    uVar7 = (ulong)local_d0;
    uVar8 = 0;
    if (local_d0 != 0) {
      uVar9 = 0;
      do {
        uVar16 = ((int)uVar7 - uVar9) - 1;
        if (local_cc[0] == 0) {
          uVar16 = uVar9;
        }
        iVar12 = uVar9 * 4;
        uVar9 = uVar9 + 1;
        uVar4 = (**(code **)(*(long *)(param_1 + 0x920) + 0x168))(lVar5,local_d4 + iVar12);
        local_c0[uVar16] = uVar4;
        uVar7 = (ulong)local_d0;
      } while (uVar9 < local_d0);
      uVar8 = uVar7 * 4;
      if (0xc0 < uVar8) {
        __warn_printk("Buffer overflow detected (%d < %lu)!\n",0xc0);
                    /* WARNING: Does not return */
        pcVar15 = (code *)SoftwareBreakpoint(0x800,0x107b20);
        (*pcVar15)();
      }
    }
    uVar11 = (ulong)local_cc[1];
    lVar5 = sp_el0;
    bVar2 = CARRY8(uVar11,uVar8);
    uVar7 = uVar11 + uVar8;
    uVar13 = 0;
    if (!bVar2 || uVar7 == 0) {
      uVar13 = *(ulong *)(lVar5 + 8);
    }
    if (bVar2) {
      uVar7 = 0xffffffffffffffff;
    }
    if (!CARRY8(uVar7,~uVar13) && !CARRY8(uVar7 + ~uVar13,(ulong)bVar2) || uVar7 == uVar13 + !bVar2)
    {
      if ((uVar11 & (*(ulong *)(lVar5 + 8) ^ 0xffffffffffffffff)) != 0) {
        uVar11 = 0;
      }
      uVar8 = __arch_copy_to_user(uVar11,local_c0);
    }
  }
  if (uVar8 != 0) {
    return 0xffffffea;
  }
LAB_00107458:
  uVar13 = *(ulong *)(param_2 + 0x10);
  lVar5 = sp_el0;
  bVar2 = 0xfffffffffffffff7 < uVar13;
  uVar8 = uVar13 + 8;
  uVar7 = 0;
  if (!bVar2 || uVar8 == 0) {
    uVar7 = *(ulong *)(lVar5 + 8);
  }
  if (bVar2) {
    uVar8 = 0xffffffffffffffff;
  }
  if ((CARRY8(uVar8,~uVar7) || CARRY8(uVar8 + ~uVar7,(ulong)bVar2)) && uVar8 != uVar7 + !bVar2) {
    return 0xffffffea;
  }
  if (((long)(uVar13 << 8) >> 8 & uVar13 & (*(ulong *)(lVar5 + 8) ^ 0xffffffffffffffff)) != 0) {
    uVar13 = 0;
  }
  lVar5 = __arch_copy_to_user(uVar13,&local_d4,8);
  uVar9 = 0xffffffea;
  if (lVar5 == 0) {
    uVar9 = 0;
  }
  return (ulong)uVar9;
}

