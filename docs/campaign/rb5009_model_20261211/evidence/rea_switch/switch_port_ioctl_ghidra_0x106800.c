// rea decompile_all
// name: switch_port_ioctl
// address: 0x106800
// body: available
// range: 0x106800-0x107057 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x106914 to 0x10d398 <EXTERNAL>::generic_mii_ioctl (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Type propagation algorithm not settling */

ulong switch_port_ioctl(long param_1,long param_2,int param_3)

{
  ulong uVar1;
  uint uVar2;
  ushort uVar3;
  short sVar4;
  bool bVar5;
  undefined2 uVar6;
  uint *__s;
  long lVar7;
  ulong uVar8;
  uint uVar9;
  int iVar10;
  ulong uVar11;
  size_t __n;
  long lVar12;
  code *UNRECOVERED_JUMPTABLE;
  uint uVar13;
  uint uVar14;
  uint uVar15;
  long lVar16;
  undefined1 uStack0000000000000000;
  uint local_18;
  uint local_14;
  uint local_10 [2];
  undefined8 uStack_8;
  
  if (0xe < param_3 - 0x89f0U) {
    if (param_3 < 0x894a) {
      if (0x8947 < param_3) {
        if (param_3 == 0x8948) {
          if (*(int *)(param_1 + 0x890) == -1) {
            return 0xffffffea;
          }
          if (*(code **)(param_1 + 0x8b0) != (code *)0x0) {
            uVar3 = *(ushort *)(param_2 + 0x10);
            uVar9 = (uint)uVar3;
            uVar15 = (uint)*(ushort *)(param_2 + 0x12);
            if (0xff < uVar3) {
              uVar9 = uVar3 & 0xff;
              uVar15 = (uint)*(ushort *)(param_2 + 0x12) | (uVar3 & 0xff00) << 8;
            }
            uVar6 = (**(code **)(param_1 + 0x8b0))(*(undefined8 *)(param_1 + 0x880),uVar9,uVar15);
            *(undefined2 *)(param_2 + 0x16) = uVar6;
          }
          return 0;
        }
        if (*(int *)(param_1 + 0x890) == -1) {
          return 0xffffffea;
        }
        if (*(code **)(param_1 + 0x8b8) == (code *)0x0) {
          return 0;
        }
        uVar3 = *(ushort *)(param_2 + 0x10);
        uVar9 = (uint)uVar3;
        uVar15 = (uint)*(ushort *)(param_2 + 0x12);
        if (0xff < uVar3) {
          uVar9 = uVar3 & 0xff;
          uVar15 = (uint)*(ushort *)(param_2 + 0x12) | (uVar3 & 0xff00) << 8;
        }
        (**(code **)(param_1 + 0x8b8))
                  (*(undefined8 *)(param_1 + 0x880),uVar9,uVar15,*(undefined2 *)(param_2 + 0x14));
        return 0;
      }
    }
    else if (((param_3 == 0x89b0) && (*(undefined8 **)(param_1 + 0xb38) != (undefined8 *)0x0)) &&
            (UNRECOVERED_JUMPTABLE = (code *)**(undefined8 **)(param_1 + 0xb38),
            UNRECOVERED_JUMPTABLE != (code *)0x0)) {
                    /* WARNING: Could not recover jumptable at 0x0010693c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      uVar8 = (*UNRECOVERED_JUMPTABLE)(param_1 + 0x888);
      return uVar8;
    }
    if (*(int *)(param_1 + 0x890) == -1) {
      return 0xffffffea;
    }
    uVar8 = generic_mii_ioctl(param_1 + 0x890,param_2 + 0x10,param_3,0);
    return uVar8;
  }
  lVar7 = param_1 + 0x880;
  if (*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) == 0) {
    return 0xffffffff;
  }
  lVar16 = sp_el0;
  uVar11 = *(ulong *)(param_2 + 0x10);
  bVar5 = 0xfffffffffffffff7 < uVar11;
  uVar8 = uVar11 + 8;
  uVar1 = 0;
  if (!bVar5 || uVar8 == 0) {
    uVar1 = *(ulong *)(lVar16 + 8);
  }
  if (bVar5) {
    uVar8 = 0xffffffffffffffff;
  }
  if ((CARRY8(uVar8,~uVar1) || CARRY8(uVar8 + ~uVar1,(ulong)bVar5)) && uVar8 != uVar1 + !bVar5) {
    __s = &local_18;
    __n = 8;
  }
  else {
    if (((long)(uVar11 << 8) >> 8 & uVar11 & (*(ulong *)(lVar16 + 8) ^ 0xffffffffffffffff)) != 0) {
      uVar11 = 0;
    }
    __n = __arch_copy_from_user(&local_18,uVar11,8);
    __s = (uint *)((long)local_10 - __n);
    if (__n == 0) {
      if (param_3 == 0x89fe) {
        if (local_18 == 10) {
          uVar11 = (ulong)local_14;
          bVar5 = 0xffffffffffffffef < uVar11;
          uVar8 = uVar11 + 0x10;
          uVar1 = 0;
          if (!bVar5 || uVar8 == 0) {
            uVar1 = *(ulong *)(lVar16 + 8);
          }
          if (bVar5) {
            uVar8 = 0xffffffffffffffff;
          }
          if ((CARRY8(uVar8,~uVar1) || CARRY8(uVar8 + ~uVar1,(ulong)bVar5)) &&
              uVar8 != uVar1 + !bVar5) {
            __s = local_10;
            __n = 0x10;
          }
          else {
            if ((uVar11 & (*(ulong *)(lVar16 + 8) ^ 0xffffffffffffffff)) != 0) {
              uVar11 = 0;
            }
            __n = __arch_copy_from_user(local_10,uVar11,0x10);
            __s = (uint *)(&uStack0000000000000000 + -__n);
            if (__n == 0) {
              *(ulong *)(param_1 + 0xfb0) = CONCAT44(local_10[1],local_10[0]);
              *(undefined8 *)(param_1 + 0xfb8) = uStack_8;
              FUN_00105700(lVar7,*(undefined4 *)(param_1 + 0xfa8));
              goto LAB_00106b60;
            }
          }
          goto LAB_00106870;
        }
        if (10 < local_18) {
          return 0xffffffea;
        }
        if (local_18 == 8) {
          if (*(long *)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0xa8) != 0) {
            *(ushort *)(param_1 + 0x3004) =
                 *(ushort *)(param_1 + 0x3004) & 0xffe0 |
                 (ushort)((local_14 >> 1 & 1) << 2) | (ushort)((local_14 >> 2 & 1) << 3) |
                 (ushort)((local_14 >> 3 & 1) << 4) |
                 (ushort)local_14 & 1 | (ushort)((local_14 >> 5 & 1) << 1);
            (**(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0xa8))(lVar7);
          }
        }
        else {
          if (local_18 == 9) {
            return 0xffffffea;
          }
          if (local_18 == 6) {
            if (*(long *)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 200) != 0) {
              *(ushort *)(param_1 + 0x3004) =
                   *(ushort *)(param_1 + 0x3004) & 0xfe00 |
                   *(ushort *)(param_1 + 0x3004) & 0x1f | (ushort)((local_14 & 3) << 5) |
                   (ushort)((local_14 >> 2 & 1) << 7) | (ushort)((local_14 >> 3 & 1) << 8);
              (**(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 200))(lVar7,local_14 & 3);
            }
          }
          else {
            if (5 < local_18) {
              return 0xffffffea;
            }
            if (local_18 < 4) {
              if (local_18 == 3) {
                uVar9 = local_14 & 0xfff;
                uVar15 = local_14 >> 0xc & 0xfff;
                if (uVar9 <= uVar15) {
                  uVar15 = uVar15 - uVar9 & 0xffff;
                  uVar2 = uVar15 + 1 & 0xffff;
                  uVar13 = 0;
                  lVar16 = *(long *)(param_1 + 0xf90);
                  sVar4 = *(short *)(param_1 + 0xfc0);
LAB_00106d58:
                  do {
                    iVar10 = uVar9 + uVar13;
                    uVar14 = uVar13;
                    if (sVar4 == 0) {
                      do {
                        UNRECOVERED_JUMPTABLE =
                             *(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0xb0);
                        if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
                          uVar13 = uVar14 + 1 & 0xffff;
                          if (((uVar13 * -0x3333 >> 1 & 0x7fff) + uVar13 * -0x19998000 & 0xffff) <
                              0x199a) goto code_r0x00106e70;
                        }
                        else {
                          uVar13 = uVar14 + 1 & 0xffff;
                          (*UNRECOVERED_JUMPTABLE)(lVar7,iVar10);
                          if (((uVar13 * -0x3333 >> 1 & 0x7fff) + uVar13 * -0x19998000 & 0xffff) <
                              0x199a) goto LAB_00106da0;
                        }
                        if (uVar15 == uVar14) goto LAB_00106b60;
                        iVar10 = uVar9 + uVar13;
                        uVar14 = uVar13;
                      } while( true );
                    }
                    lVar12 = *(long *)(lVar16 + 0xa0);
                    while( true ) {
                      while (*(code **)(lVar12 + 0xf0) != (code *)0x0) {
                        uVar13 = uVar14 + 1 & 0xffff;
                        (**(code **)(lVar12 + 0xf0))(lVar16,sVar4,iVar10);
                        if (((uVar13 * -0x3333 >> 1 & 0x7fff) + uVar13 * -0x19998000 & 0xffff) <
                            0x199a) goto LAB_00106da0;
                        if (uVar15 == uVar14) goto LAB_00106b60;
                        iVar10 = uVar13 + uVar9;
                        uVar14 = uVar13;
                        lVar12 = *(long *)(lVar16 + 0xa0);
                      }
                      uVar13 = uVar14 + 1 & 0xffff;
                      if (((uVar13 * -0x3333 >> 1 & 0x7fff) + uVar13 * -0x19998000 & 0xffff) <
                          0x199a) break;
                      if (uVar15 == uVar14) goto LAB_00106b60;
                      iVar10 = uVar13 + uVar9;
                      uVar14 = uVar13;
                    }
LAB_00106da0:
                    schedule();
                  } while (uVar2 != uVar13);
                }
              }
              else {
                if (local_18 == 0) {
                  if (*(long *)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0x198) == 0) {
                    return 0xffffffea;
                  }
                  lVar16 = sp_el0;
                  uVar8 = *(long *)(param_2 + 0x10) + 8;
                  bVar5 = 0xfffffffffffffff7 < uVar8;
                  uVar1 = *(long *)(param_2 + 0x10) + 0x10;
                  uVar11 = 0;
                  if (!bVar5 || uVar1 == 0) {
                    uVar11 = *(ulong *)(lVar16 + 8);
                  }
                  if (bVar5) {
                    uVar1 = 0xffffffffffffffff;
                  }
                  if ((CARRY8(uVar1,~uVar11) || CARRY8(uVar1 + ~uVar11,(ulong)bVar5)) &&
                      uVar1 != uVar11 + !bVar5) {
                    __s = local_10;
                    __n = 8;
                  }
                  else {
                    if (((long)(uVar8 * 0x100) >> 8 & uVar8 &
                        (*(ulong *)(lVar16 + 8) ^ 0xffffffffffffffff)) != 0) {
                      uVar8 = 0;
                    }
                    __n = __arch_copy_from_user(local_10,uVar8,8);
                    __s = (uint *)((long)local_10 + (8 - __n));
                    if (__n == 0) {
                      uVar8 = (**(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0x198))
                                        (lVar7,local_14 >> 0x18,local_14 & 0xffff,local_10[0],
                                         local_10[1]);
                      return uVar8;
                    }
                  }
                  goto LAB_00106870;
                }
                if (local_18 != 1) {
                  return 0xffffffea;
                }
                if ((local_14 >> 7 & 1) != 0) {
                  *(byte *)(param_1 + 0x3010) = *(byte *)(param_1 + 0x3010) | 1;
                }
                FUN_001006ac(lVar7,local_14 >> 2 & 0x1f,local_14 & 3,local_14 >> 7 & 1 ^ 1);
              }
            }
            else {
              lVar12 = *(long *)(param_1 + 0xf90);
              lVar16 = *(long *)(lVar12 + 0xa0);
              if (*(long *)(lVar16 + 0xb8) != 0) {
                uVar9 = local_14 & 0xfff;
                uVar15 = local_14 >> 0xc & 0xfff;
                if (uVar9 <= uVar15) {
                  if (local_18 == 4) {
                    for (; (**(code **)(lVar16 + 0xb8))(lVar12,lVar7,uVar9,local_14 >> 0x18),
                        uVar15 != uVar9; uVar9 = uVar9 + 1 & 0xffff) {
                      lVar16 = *(long *)(lVar12 + 0xa0);
                    }
                  }
                  else {
                    for (; (**(code **)(lVar16 + 0xc0))(lVar12,lVar7,uVar9), uVar15 != uVar9;
                        uVar9 = uVar9 + 1 & 0xffff) {
                      lVar16 = *(long *)(lVar12 + 0xa0);
                    }
                  }
                }
              }
            }
          }
        }
      }
      else if (param_3 == 0x89fa) {
        local_18 = (uint)*(ushort *)(param_1 + 0xf8a);
      }
      else if (param_3 < 0x89fb) {
        if (param_3 == 0x89f5) {
          UNRECOVERED_JUMPTABLE = *(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0x160);
          if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
            (*UNRECOVERED_JUMPTABLE)(lVar7,local_18 & 1,local_18 >> 1 & 1,local_14);
          }
        }
        else if (param_3 < 0x89f6) {
          if (param_3 == 0x89f4) {
            uVar8 = FUN_00105700(lVar7,local_18);
            return uVar8;
          }
          if (param_3 == 0x89f3) {
            UNRECOVERED_JUMPTABLE = *(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0x48);
            if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
              (*UNRECOVERED_JUMPTABLE)(lVar7,*(undefined4 *)(param_1 + 0xf98),local_18);
            }
            *(uint *)(param_1 + 0xf9c) = local_18;
          }
          else if (param_3 == 0x89f2) {
            UNRECOVERED_JUMPTABLE = *(code **)(*(long *)(*(long *)(param_1 + 0xf90) + 0xa0) + 0x48);
            if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
              (*UNRECOVERED_JUMPTABLE)(lVar7,local_18,*(undefined4 *)(param_1 + 0xf9c));
            }
            *(uint *)(param_1 + 0xf98) = local_18;
          }
          else if (param_3 == 0x89f0) {
            local_18 = *(uint *)((long)*(undefined8 **)(param_1 + 0xf90) + 0xc);
            if (local_14 != 0) {
              uVar11 = (ulong)local_14;
              lVar7 = sp_el0;
              bVar5 = 0xffffffffffffffef < uVar11;
              uVar8 = uVar11 + 0x10;
              uVar1 = 0;
              if (!bVar5 || uVar8 == 0) {
                uVar1 = *(ulong *)(lVar7 + 8);
              }
              if (bVar5) {
                uVar8 = 0xffffffffffffffff;
              }
              if ((CARRY8(uVar8,~uVar1) || CARRY8(uVar8 + ~uVar1,(ulong)bVar5)) &&
                  uVar8 != uVar1 + !bVar5) {
                return 0xffffffea;
              }
              if ((uVar11 & (*(ulong *)(lVar7 + 8) ^ 0xffffffffffffffff)) != 0) {
                uVar11 = 0;
              }
              lVar7 = __arch_copy_to_user(uVar11,**(undefined8 **)(param_1 + 0xf90),0x10);
              if (lVar7 != 0) {
                return 0xffffffea;
              }
            }
          }
          else {
            local_18 = *(uint *)(*(long *)(param_1 + 0xf90) + 0x10);
          }
        }
      }
LAB_00106b60:
      uVar11 = *(ulong *)(param_2 + 0x10);
      lVar7 = sp_el0;
      bVar5 = 0xfffffffffffffff7 < uVar11;
      uVar8 = uVar11 + 8;
      uVar1 = 0;
      if (!bVar5 || uVar8 == 0) {
        uVar1 = *(ulong *)(lVar7 + 8);
      }
      if (bVar5) {
        uVar8 = 0xffffffffffffffff;
      }
      if (!((CARRY8(uVar8,~uVar1) || CARRY8(uVar8 + ~uVar1,(ulong)bVar5)) && uVar8 != uVar1 + !bVar5
           )) {
        if (((long)(uVar11 << 8) >> 8 & uVar11 & (*(ulong *)(lVar7 + 8) ^ 0xffffffffffffffff)) != 0)
        {
          uVar11 = 0;
        }
        lVar7 = __arch_copy_to_user(uVar11,&local_18,8);
        uVar9 = 0xffffffea;
        if (lVar7 == 0) {
          uVar9 = 0;
        }
        return (ulong)uVar9;
      }
      return 0xffffffea;
    }
  }
LAB_00106870:
  memset(__s,0,__n);
  return 0xffffffea;
code_r0x00106e70:
  schedule();
  if (uVar2 == uVar13) goto LAB_00106b60;
  goto LAB_00106d58;
}

