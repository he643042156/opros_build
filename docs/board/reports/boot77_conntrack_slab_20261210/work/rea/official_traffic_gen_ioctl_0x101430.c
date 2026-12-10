// rea decompile_all
// name: traffic_gen_ioctl
// address: 0x101430
// body: available
// range: 0x101430-0x1019d7 inclusive
// range: 0x101ac8-0x10206b inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x1019d4 to 0x10262c FUN_0010262c (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

long traffic_gen_ioctl(long param_1,uint param_2,undefined8 param_3)

{
  undefined8 *puVar1;
  undefined8 *puVar2;
  long lVar3;
  uint uVar4;
  uint uVar5;
  undefined4 uVar6;
  long *plVar7;
  int iVar8;
  uint uVar9;
  int iVar10;
  uint *__src;
  char *pcVar11;
  undefined8 uVar12;
  undefined8 *puVar13;
  long lVar14;
  void *pvVar15;
  long lVar16;
  long *plVar17;
  ulong uVar18;
  undefined8 extraout_x1;
  ulong uVar19;
  uint *puVar20;
  size_t __n;
  uint uVar21;
  ulong uVar22;
  long *plVar23;
  undefined *puVar24;
  ulong uVar25;
  ulong uVar26;
  long *plVar27;
  undefined *puVar28;
  long lVar29;
  long lVar30;
  ulong uVar31;
  long lVar32;
  long lVar33;
  uint uVar34;
  undefined1 auVar35 [16];
  int local_4c;
  undefined4 local_48;
  int local_44;
  int local_40;
  undefined4 local_3c;
  int local_38;
  undefined4 uStack_34;
  undefined4 local_30;
  undefined2 local_2c;
  undefined1 local_2a;
  undefined4 local_10;
  int local_c;
  
  lVar30 = *(long *)(param_1 + 200);
  if (param_2 == 0xfd407803) {
    __src = (uint *)kmalloc_order(0x3d40,0xcc0,2);
    if (__src == (uint *)0x0) {
      pcVar11 = "traffic_gen_get: alloc failed\n";
      goto LAB_00101b80;
    }
    lVar14 = FUN_001006e8(__src,param_3,0x3d40);
    if (lVar14 == 0) {
      auVar35 = FUN_0010080c(*(undefined8 *)(lVar30 + 8),*__src);
      uVar31 = auVar35._8_8_;
      lVar30 = auVar35._0_8_;
      if (lVar30 == 0) {
        pcVar11 = "traffic_gen_get: cannot find port %d\n";
LAB_00101bc4:
        printk(pcVar11,uVar31);
        goto LAB_001016a4;
      }
      FUN_00100650(__src + 0x10);
      lVar14 = *(long *)(lVar30 + 0x10);
      lVar32 = *(long *)(lVar30 + 0xe148);
      FUN_001007a4(lVar30 + 0x8000,extraout_x1,lVar14);
      FUN_001007b8(lVar14 + 0x434);
      *__src = *(uint *)(lVar30 + 0x2c);
      __src[1] = *(uint *)(*(long *)(lVar30 + 0x10) + 0x430);
      uVar31 = 0xffffffff;
      while (uVar31 = cpumask_next(uVar31,&__cpu_online_mask), (uint)uVar31 < _nr_cpu_ids) {
        lVar33 = lVar32 + (uVar31 & 0xffffffff) * 0x3d00;
        lVar14 = lVar33 + 0x38;
        __src[0xf4c] = __src[0xf4c] + *(int *)(lVar33 + 0x3cf0);
        puVar20 = __src + 0x1e;
        __src[0xf4d] = __src[0xf4d] + *(int *)(lVar33 + 0x3cf4);
        do {
          puVar20[-0xc] = puVar20[-0xc] + *(int *)(lVar14 + -0x30);
          *(long *)(puVar20 + -10) = *(long *)(puVar20 + -10) + *(long *)(lVar14 + -0x28);
          puVar20[-0xb] = puVar20[-0xb] + *(int *)(lVar14 + -0x2c);
          *(long *)(puVar20 + -8) = *(long *)(puVar20 + -8) + *(long *)(lVar14 + -0x20);
          puVar20[-6] = puVar20[-6] + *(int *)(lVar14 + -0x18);
          puVar20[-5] = puVar20[-5] + *(int *)(lVar14 + -0x14);
          uVar9 = *(uint *)(lVar14 + -0x10);
          if (uVar9 != 0xffffffff) {
            uVar34 = puVar20[-4];
            if (uVar9 < puVar20[-4]) {
              uVar34 = uVar9;
            }
            puVar20[-4] = uVar34;
            uVar9 = puVar20[-3];
            if (puVar20[-3] < *(uint *)(lVar14 + -0xc)) {
              uVar9 = *(uint *)(lVar14 + -0xc);
            }
            puVar20[-3] = uVar9;
            *(long *)(puVar20 + -2) = *(long *)(puVar20 + -2) + *(long *)(lVar14 + -8);
            lVar33 = 0;
            do {
              *(int *)((long)puVar20 + lVar33) =
                   *(int *)((long)puVar20 + lVar33) + *(int *)(lVar14 + lVar33);
              lVar33 = lVar33 + 4;
            } while (lVar33 != 0x100);
          }
          puVar20 = puVar20 + 0x4e;
          lVar14 = lVar14 + 0x138;
        } while (__src + 0xf5a != puVar20);
      }
      *(undefined1 *)(*(long *)(lVar30 + 0x10) + 0x434) = 0;
      __local_bh_enable_ip();
      lVar30 = FUN_00101258(param_3,__src,0x3d40);
      if (lVar30 == 0) {
        kfree(__src);
        return 0;
      }
      pcVar11 = "traffic_gen_get: copy_to_user failed\n";
    }
    else {
      pcVar11 = "traffic_gen_get: copy_from_user failed\n";
    }
LAB_00101ba0:
    printk(pcVar11);
LAB_001016a4:
    kfree(__src);
    return -0x16;
  }
  if (0xfd407803 < param_2) {
    return -0x19;
  }
  if (param_2 != 0xc8087807) {
    if (0xc8087807 < param_2) {
      return -0x19;
    }
    if (param_2 == 0xc0387806) {
      iVar8 = FUN_001012b8(param_3);
      goto LAB_00101ea4;
    }
    if (0xc0387806 < param_2) {
      return -0x19;
    }
    if (param_2 == 0xc0147805) {
      lVar30 = FUN_001006e8(&local_4c,param_3,0x14);
      if (lVar30 == 0) {
        memset(&local_38,0,0x38);
        local_10 = local_48;
        local_c = local_4c;
        local_2a = 0x11;
        if (local_40 != 0) {
          local_38 = local_40;
        }
        plVar17 = (long *)ip_route_output_flow(&init_net,&local_38,0);
        if ((long *)0xfffffffffffff000 < plVar17) {
          return -0x16;
        }
        local_4c = local_c;
        local_48 = local_10;
        local_44 = *(int *)((long)plVar17 + 0x84);
        if (*(int *)((long)plVar17 + 0x84) == 0) {
          local_44 = local_c;
        }
        if (*plVar17 != 0) {
          local_40 = *(int *)(*plVar17 + 0x100);
        }
        local_3c = (**(code **)(plVar17[1] + 0x20))(plVar17);
        dst_release(plVar17);
        lVar30 = FUN_00101258(param_3,&local_4c,0x14);
        if (lVar30 == 0) {
          return 0;
        }
        pcVar11 = "traffic_gen_route: copy_to_user failed\n";
      }
      else {
        pcVar11 = "traffic_gen_route: copy_from_user failed\n";
      }
LAB_00101b80:
      printk(pcVar11);
      return -0x16;
    }
    if (0xc0147805 < param_2) {
      return -0x19;
    }
    if (param_2 == 0xc0107804) {
      lVar14 = FUN_001006e8(&local_38,param_3,0x10);
      if (lVar14 == 0) {
        *(undefined4 *)(lVar30 + 0x430) = 0;
        *(long *)(lVar30 + 0x428) = _jiffies + 100;
        *(undefined4 *)(lVar30 + 0x420) = 0xffffffff;
        *(undefined4 *)(lVar30 + 0x18) = local_30;
        *(undefined2 *)(lVar30 + 0x1c) = local_2c;
        lVar30 = FUN_00101258(param_3,lVar30 + 0x10);
        if (lVar30 == 0) {
          return 0;
        }
        pcVar11 = "traffic_gen_config: copy_to_user failed\n";
      }
      else {
        pcVar11 = "traffic_gen_config: copy_from_user failed\n";
      }
      goto LAB_00101b80;
    }
    if (0xc0107804 < param_2) {
      return -0x19;
    }
    if (param_2 == 0x400c7801) {
      lVar14 = FUN_001006e8(&local_38,param_3,0xc);
      if (lVar14 != 0) {
        return -0x16;
      }
      pvVar15 = (void *)FUN_0010080c(*(undefined8 *)(lVar30 + 8),uStack_34);
      if (local_38 == 0) {
        if (pvVar15 != (void *)0x0) {
          FUN_0010034c((long)pvVar15 + 0x18);
          call_rcu(pvVar15,traffic_gen_dev_free);
        }
      }
      else {
        if ((*(byte *)(lVar30 + 4) & 1) == 0) {
          *(undefined1 *)(lVar30 + 4) = 1;
          register_rx_handler_ignorefastpath(&DAT_00103220);
          register_fast_path(&PTR_traffic_gen_rx_fast_00103240,0);
        }
        if (pvVar15 == (void *)0x0) {
          pvVar15 = (void *)vmalloc(0x3de180);
          if (pvVar15 == (void *)0x0) {
            pcVar11 = "traffic_gen_set_iface: kmalloc(struct traffic_gen_dev_state) failed\n";
            goto LAB_001015cc;
          }
          memset(pvVar15,0,0x3de180);
          *(long *)((long)pvVar15 + 0x10) = lVar30;
          lVar14 = *(long *)(lVar30 + 8);
          *(long *)((long)pvVar15 + 0x18) = lVar14;
          *(long **)((long)pvVar15 + 0x20) = (long *)(lVar30 + 8);
          *(long *)(lVar30 + 8) = (long)pvVar15 + 0x18;
          if (lVar14 != 0) {
            *(long *)(lVar14 + 8) = (long)pvVar15 + 0x18;
          }
          *(undefined4 *)((long)pvVar15 + 0x30) = local_30;
          *(ulong *)((long)pvVar15 + 0x28) = CONCAT44(uStack_34,local_38);
          puVar13 = (undefined8 *)((long)pvVar15 + 0x50);
          do {
            puVar1 = puVar13 + 0x8c;
            *puVar13 = pvVar15;
            puVar2 = puVar13 + 0x90;
            *puVar1 = puVar1;
            puVar13[0x8d] = puVar1;
            puVar13 = puVar2;
          } while ((undefined8 *)((long)pvVar15 + 0xe150) != puVar2);
          *(long *)((long)pvVar15 + 0xe140) = (long)pvVar15 + 0xe180;
          *(long *)((long)pvVar15 + 0xe148) = (long)pvVar15 + 0x1f6180;
          FUN_0010068c();
          FUN_0010068c(*(undefined8 *)((long)pvVar15 + 0xe148));
        }
        else {
          if (*(long *)((long)pvVar15 + 0x38) != 0) {
            FUN_00100778();
            *(undefined8 *)((long)pvVar15 + 0x38) = 0;
            FUN_001010a0(*(undefined8 *)((long)pvVar15 + 0x10));
          }
          *(ulong *)((long)pvVar15 + 0x28) = CONCAT44(uStack_34,local_38);
          *(undefined4 *)((long)pvVar15 + 0x30) = local_30;
        }
        uVar12 = dev_get_by_index(&init_net,local_30);
        *(undefined8 *)((long)pvVar15 + 0x38) = uVar12;
      }
      return 0;
    }
    if (param_2 != 0x43d07802) {
      return -0x19;
    }
    __src = (uint *)kmem_cache_alloc(_DAT_001052a8,0xcc0);
    if (__src == (uint *)0x0) {
      pcVar11 = "traffic_gen_ioctl: kmalloc(struct traffic_gen_stream_parameters) failed\n";
LAB_001015cc:
      printk(pcVar11);
      return -0xc;
    }
    lVar14 = FUN_001006e8(__src,param_3,0x3d0);
    if (lVar14 != 0) goto LAB_001016a4;
    lVar14 = FUN_0010080c(*(undefined8 *)(lVar30 + 8),__src[1]);
    if ((lVar14 != 0) && (uVar9 = __src[2], uVar9 < 0x32)) {
      lVar32 = (ulong)uVar9 * 0x480;
      uVar31 = (ulong)uVar9;
      if (*__src == 0) {
        plVar17 = (long *)(lVar14 + lVar32 + 0x4b0);
        *(undefined4 *)(lVar14 + uVar31 * 0x480 + 0x58) = 0;
        plVar23 = *(long **)(lVar14 + lVar32 + 0x4b0);
        while (plVar27 = plVar23 + -1, plVar17 != plVar23) {
          FUN_0010034c(plVar23 + 2);
          plVar23 = (long *)plVar27[1];
        }
        synchronize_net();
        plVar23 = *(long **)(lVar14 + lVar32 + 0x4b0);
        plVar27 = (long *)*plVar23;
        while (plVar7 = plVar27, plVar17 != plVar23) {
          lVar33 = *plVar23;
          plVar27 = (long *)plVar23[1];
          *(long **)(lVar33 + 8) = plVar27;
          *plVar27 = lVar33;
          *plVar23 = -0x2152ffffffffff00;
          plVar23[1] = -0x2152fffffffffede;
          kfree();
          plVar27 = (long *)*plVar7;
          plVar23 = plVar7;
        }
        traffic_gen_packet_builder_cleanup(lVar14 + lVar32 + 0x58);
        goto LAB_0010198c;
      }
      if (*(int *)(lVar14 + uVar31 * 0x480 + 0x58) == 0) {
        lVar33 = *(long *)(lVar14 + 0x38);
        if (lVar33 != 0) {
          uVar9 = __src[4];
          if (*(int *)(lVar33 + 0x22c) == 0) {
            iVar8 = FUN_001003a0();
            if ((iVar8 - 0x40U < uVar9) || (*(uint *)(lVar33 + 0x228) + 0xe < uVar9)) {
              if (DAT_001034a8 < *(uint *)(lVar33 + 0x228)) {
                rtnl_lock();
                if (DAT_001034a8 != 0) {
                  skb_bin_release(s_trafficgen_00103280);
                }
                DAT_001034a8 = *(uint *)(lVar33 + 0x228);
                printk("traffic_gen_set_stream: bigger dummy mtu %u\n");
                skb_bin_request(s_trafficgen_00103280,DAT_001034a8 + 0xe);
                rtnl_unlock();
              }
              iVar8 = FUN_001003a0();
              if ((iVar8 - 0x40U < __src[4]) || (*(int *)(lVar33 + 0x228) + 0xeU < __src[4]))
              goto LAB_00101738;
            }
          }
          else if (*(int *)(lVar33 + 0x22c) + 0xeU < uVar9) {
LAB_00101738:
            printk("traffic_gen_set_stream: too big packet for %s\n",lVar33);
            goto LAB_001016cc;
          }
          pvVar15 = memcpy((void *)(lVar14 + lVar32 + 0x58),__src,0x3d0);
          lVar33 = lVar14 + uVar31 * 0x480;
          if ((*(int *)(lVar33 + 0x6c) != 0) || (*(int *)(lVar33 + 0x70) != 0)) {
            lVar3 = lVar14 + lVar32 + 0x40;
            puVar13 = (undefined8 *)(lVar14 + lVar32 + 0x4a0);
            traffic_gen_packet_builder_init(pvVar15);
            puVar24 = &__cpu_online_mask;
            lVar16 = lVar14 + uVar31 * 0x480;
            lVar33 = lVar3 + 0x460;
            lVar29 = 1;
            *(undefined1 *)(lVar16 + 0x490) = *(undefined1 *)(lVar30 + 0x1c);
            iVar8 = *(int *)(lVar16 + 100);
            iVar10 = *(int *)(lVar16 + 0x68);
            *(undefined1 *)(lVar16 + 0x491) = *(undefined1 *)(lVar30 + 0x1d);
            uVar34 = *(uint *)(lVar3 + 0x34);
            *puVar13 = 0;
            puVar13[1] = 0;
            for (uVar9 = *(uint *)(lVar3 + 0x38);
                (uVar9 < 0x80 && (uVar9 <= *(uint *)(lVar3 + 0x3c))); uVar9 = uVar9 + 1) {
              uVar19 = *(ulong *)(puVar24 + (ulong)(uint)((int)uVar9 >> 6) * 8) >>
                       ((ulong)uVar9 & 0x3f);
              if ((uVar19 & 1) != 0) {
                uVar22 = lVar29 << ((ulong)uVar9 & 0x3f);
                auVar35 = thunk_FUN_00100330(uVar19,lVar33 + (ulong)(uVar9 >> 6) * 8);
                if ((auVar35._0_8_ & 1) == 0) {
                  lVar30 = FUN_0010262c();
                  return lVar30;
                }
                *auVar35._8_8_ = *auVar35._8_8_ | uVar22;
              }
            }
            uVar9 = __bitmap_weight(puVar13,0x80);
            if (uVar9 != 0) {
              uVar5 = (uint)(iVar8 + iVar10) >> 1;
              *(undefined4 *)(lVar14 + uVar31 * 0x480 + 0x494) = 1;
              if (*(int *)(lVar3 + 0x2c) == 0) {
                if (*(int *)(lVar3 + 0x30) == 0) goto LAB_0010198c;
                uVar19 = (ulong)((long)*(int *)(lVar3 + 0x30) * 1000000) >> 3;
              }
              else {
                uVar19 = (long)*(int *)(lVar3 + 0x2c) * (ulong)uVar5;
              }
              uVar22 = uVar19;
              if (*(char *)(*(long *)(*(long *)(lVar14 + uVar31 * 0x480 + 0x50) + 0x10) + 0x1d) ==
                  '\0') {
                uVar25 = 0;
                if ((ulong)uVar9 != 0) {
                  uVar25 = uVar19 / uVar9;
                }
                uVar22 = (ulong)(uVar5 * 10000);
                if (uVar5 * 10000 < uVar25) {
                  uVar22 = uVar25;
                }
              }
              uVar4 = *(uint *)(lVar3 + 0x34);
              uVar21 = 0xffffffff;
              if (uVar4 != 0) {
                if (uVar19 < 0x100000000) {
                  uVar21 = 0;
                  if (uVar19 != 0) {
                    uVar21 = (uint)((uVar4 * uVar22) / uVar19);
                  }
                }
                else {
                  uVar25 = uVar19 >> 0x10 & 0xffffffff;
                  uVar21 = 0;
                  if (uVar25 != 0) {
                    uVar21 = (uint)((uVar4 * uVar22 >> 0x10) / uVar25);
                  }
                }
                if (uVar4 != uVar9 * uVar21) {
                  uVar21 = uVar21 + 1;
                }
              }
              uVar25 = 0xffffffff;
              do {
                uVar9 = cpumask_next(uVar25,puVar13);
                if (_nr_cpu_ids <= uVar9) break;
                plVar17 = (long *)kmem_cache_alloc(_DAT_00105290,0xdc0);
                lVar33 = cntfrq_el0;
                uVar25 = (ulong)uVar9;
                if (plVar17 == (long *)0x0) {
                  printk(
                        "traffic_gen_setup_tx_stream: kmalloc(struct traffic_gen_cpu_stream) failed\n"
                        );
                  break;
                }
                uVar26 = (ulong)uVar5 * lVar33;
                *plVar17 = lVar3;
                lVar33 = *(long *)(lVar3 + 0x470);
                *(long **)(lVar33 + 8) = plVar17 + 1;
                plVar17[1] = lVar33;
                plVar17[2] = lVar14 + lVar32 + 0x4b0;
                *(long **)(lVar3 + 0x470) = plVar17 + 1;
                uVar18 = uVar22;
                if (uVar19 < uVar22) {
                  uVar18 = uVar19;
                }
                uVar19 = uVar19 - uVar18;
                if (0xffffffff < uVar18) {
                  uVar26 = uVar26 >> 0x10;
                  uVar18 = uVar18 >> 0x10 & 0xffffffff;
                }
                uVar6 = 0;
                if (uVar18 != 0) {
                  uVar6 = (undefined4)(uVar26 / uVar18);
                }
                *(undefined4 *)(plVar17 + 5) = uVar6;
                lVar33 = cntpct_el0;
                plVar17[6] = lVar33;
                *(uint *)(plVar17 + 7) = uVar21;
                if (uVar21 != 0xffffffff) {
                  if (uVar34 < uVar21) {
                    *(uint *)(plVar17 + 7) = uVar34;
                    uVar34 = 0;
                  }
                  else {
                    uVar34 = uVar34 - uVar21;
                  }
                }
                plVar23 = plVar17 + 3;
                plVar27 = (long *)(*(long *)(*(long *)(*(long *)(lVar14 + uVar31 * 0x480 + 0x50) +
                                                      0x10) + (uVar25 + 4) * 8) + 8);
                lVar33 = *plVar27;
                *plVar23 = lVar33;
                plVar17[4] = (long)plVar27;
                *plVar27 = (long)plVar23;
                if (lVar33 != 0) {
                  *(long **)(lVar33 + 8) = plVar23;
                }
                *(uint *)(*(long *)(*(long *)(lVar14 + uVar31 * 0x480 + 0x50) + 0x10) + 0x420) =
                     uVar9;
              } while (uVar19 != 0);
            }
          }
LAB_0010198c:
          *(undefined4 *)(lVar14 + lVar32 + 0x498) = 0;
          iVar8 = 0;
          FUN_001010a0(lVar30);
          goto LAB_001016d0;
        }
        pcVar11 = "traffic_gen_set_stream: netdev gone\n";
      }
      else {
        pcVar11 = "traffic_gen_set_stream: already valid\n";
      }
      printk(pcVar11);
    }
LAB_001016cc:
    iVar8 = -0x16;
LAB_001016d0:
    kfree(__src);
    return (long)iVar8;
  }
  __src = (uint *)kmem_cache_alloc(_DAT_001052b8,0xcc0);
  if (__src == (uint *)0x0) {
    pcVar11 = "traffic_gen_inject: kmalloc(struct traffic_gen_inject) failed\n";
    goto LAB_00101b80;
  }
  lVar30 = FUN_001006e8(__src,param_3,0x808);
  if (lVar30 != 0) {
    pcVar11 = "traffic_gen_inject: copy_from_user failed\n";
    goto LAB_00101ba0;
  }
  lVar30 = dev_get_by_index(&init_net,*__src);
  if (lVar30 == 0) {
    pcVar11 = "traffic_gen_inject: could not find ifindex: %d\n";
    uVar31 = (ulong)*__src;
    goto LAB_00101bc4;
  }
  FUN_001007a4();
  lVar14 = FUN_0010037c();
  if (*(int *)(lVar14 + 0x2030) == 0) {
    lVar14 = skb_bin_alloc_buffer(0xa20);
  }
  else {
    uVar9 = *(int *)(lVar14 + 0x2030) - 1;
    *(uint *)(lVar14 + 0x2030) = uVar9;
    lVar14 = *(long *)(lVar14 + (ulong)uVar9 * 8 + 0x30);
  }
  if (lVar14 == 0) {
    iVar8 = -0xc;
    printk("traffic_gen: get fpb failed\n");
  }
  else {
    lVar32 = FUN_00100344();
    puVar28 = &per_cpu_fp_state;
    puVar24 = &per_cpu_fp_state + lVar32;
    uVar19 = lVar14 + 0x40U & 0xffffffffffff | (ulong)__src[1] << 0x30;
    *(ulong *)(&per_cpu_fp_state + lVar32) = uVar19;
    uVar9 = __src[1];
    uVar31 = (ulong)uVar9;
    if (*(int *)(lVar30 + 0x22c) == 0) {
      uVar34 = *(int *)(lVar30 + 0x228) + 0xe;
      if ((uVar9 <= uVar34) && (iVar8 = FUN_001003a0(), (uint)uVar31 <= iVar8 + 0x100U))
      goto LAB_00101fec;
      pcVar11 = "traffic_gen_inject: too long %u < %u mtu\n";
LAB_00101fac:
      printk(pcVar11,uVar34);
      FUN_00100918(lVar14);
    }
    else {
      uVar34 = *(int *)(lVar30 + 0x22c) + 0xe;
      if (uVar34 < uVar9) {
        pcVar11 = "traffic_gen_inject: too long %u < %u l2mtu\n";
        goto LAB_00101fac;
      }
LAB_00101fec:
      pvVar15 = (void *)(uVar19 | 0xffff000000000000);
      if (*(short *)(lVar30 + 0x23c) == 1) {
        __n = uVar31 & 0xffffffff;
      }
      else {
        *(undefined2 *)((long)pvVar15 + 0xc) = 8;
        uVar31 = *(ulong *)(puVar28 + lVar32) & 0xffffffffffff |
                 (*(ulong *)(puVar28 + lVar32) >> 0x30) + 0xe << 0x30;
        *(ulong *)(puVar28 + lVar32) = uVar31;
        pvVar15 = (void *)((uVar31 | 0xffff000000000000) + 0xe);
        __n = (size_t)__src[1];
      }
      memcpy(pvVar15,__src + 2,__n);
      iVar8 = 0;
      iVar10 = fast_path_tx(lVar30,puVar24);
      FUN_001003b8();
      if (-1 < iVar10) goto LAB_00101f38;
      printk("traffic_gen_inject: %s fast path tx len:%d ret:%d\n",lVar30,__src[1],iVar10);
    }
    iVar8 = -0xe;
  }
LAB_00101f38:
  __local_bh_enable_ip(0x101f38,0x200);
  FUN_00100778(lVar30);
  kfree(__src);
LAB_00101ea4:
  lVar30 = -0x16;
  if (iVar8 == 0) {
    lVar30 = 0;
  }
  return lVar30;
}

