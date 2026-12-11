# E02 官方 switch.ko master switch_ioctl @0x107240：0x89f8/0x89f9 直达 switch_type->read/write
# 语料: work/pseudocode/lib__modules__5.6.3__drivers__net__switch/functions/0x107240.c
# 方法: REA decompile_all (Ghidra 12.2, profile 79602b89…)；switch.ko sha256 f933371f…
# 关键: type 指针 = *(long *)(param_1+0x920)；read 槽 +0x168，write 槽 +0x170（见 en7581_abi_check.c 静态断言）
# 注意: 0x89f8/0x89f9 不携带端口参数；地址由用户态自行编码，type->read(mac, raw_addr)

  300	      }
  301	      uVar8 = (*pcVar15)(lVar5,*(undefined8 *)(param_2 + 0x10));
  302	      return uVar8;
  303	    }
  304	    if (iVar12 == 0x89fd) goto LAB_00107458;
  305	    if (iVar12 == 0x89fb) {
  306	      pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x180);
  307	      goto joined_r0x001078bc;
  308	    }
  309	    if (iVar12 == 0x89fa) {
  310	      local_d4 = *(uint *)(param_1 + 0x35c0);
  311	      local_d0 = *(uint *)(param_1 + 0x940) | *(int *)(param_1 + 0x944) << 0x10;
  312	      goto LAB_00107458;
  313	    }
  314	    if (iVar12 == 0x89f9) {
  315	      if (*(long *)(*(long *)(param_1 + 0x920) + 0x170) != 0) {
  316	        if (0x18 < local_d4) {
  317	          printk("switch: no more than 24 reg writes in one batch\n");
  318	                    /* WARNING: Does not return */
  319	          pcVar15 = (code *)SoftwareBreakpoint(0x800,0x107940);
  320	          (*pcVar15)();
  321	        }
  322	        lVar10 = sp_el0;
  323	        uVar8 = *(long *)(param_2 + 0x10) + 8;
  324	        uVar11 = (ulong)local_d4 * 8;
  325	        bVar2 = CARRY8(uVar8,uVar11);
  326	        uVar7 = uVar8 + uVar11;
  327	        uVar13 = 0;
  328	        if (!bVar2 || uVar7 == 0) {
  329	          uVar13 = *(ulong *)(lVar10 + 8);
  330	        }
  331	        if (bVar2) {
  332	          uVar7 = 0xffffffffffffffff;
  333	        }
  334	        __n = uVar11;
  335	        if (!CARRY8(uVar7,~uVar13) && !CARRY8(uVar7 + ~uVar13,(ulong)bVar2) ||
  336	            uVar7 == uVar13 + !bVar2) {
  337	          if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff))
  338	              != 0) {
  339	            uVar8 = 0;
  340	          }
  341	          __n = __arch_copy_from_user(local_c0,uVar8,uVar11);
  342	        }
  343	        if (__n != 0) {
  344	          memset((void *)((long)local_c0 + (uVar11 - __n)),0,__n);
  345	          return 0xffffffea;
  346	        }
  347	        if (local_d4 != 0) {
  348	          uVar9 = 0;
  349	          puVar6 = local_c0;
  350	          do {
  351	            uVar9 = uVar9 + 1;
  352	            (**(code **)(*(long *)(param_1 + 0x920) + 0x170))(lVar5,*puVar6,puVar6[1]);
  353	            puVar6 = puVar6 + 2;
  354	          } while (uVar9 < local_d4);
  355	        }
  356	      }
  357	      goto LAB_00107458;
  358	    }
  359	    if (iVar12 != 0x89f8) {
  360	      if (iVar12 == 0x89f5) {
  361	        lVar10 = sp_el0;
  362	        uVar8 = *(long *)(param_2 + 0x10) + 8;
  363	        bVar2 = 0xfffffffffffffff7 < uVar8;
  364	        uVar7 = *(long *)(param_2 + 0x10) + 0x10;
  365	        uVar13 = 0;
  366	        if (!bVar2 || uVar7 == 0) {
  367	          uVar13 = *(ulong *)(lVar10 + 8);
  368	        }
  369	        if (bVar2) {
  370	          uVar7 = 0xffffffffffffffff;
  371	        }
  372	        if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) &&
  373	            uVar7 != uVar13 + !bVar2) {
  374	          puVar6 = local_c0;
  375	          sVar14 = 8;
  376	        }
  377	        else {
  378	          if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff))
  379	              != 0) {
  380	            uVar8 = 0;
  381	          }
  382	          sVar14 = __arch_copy_from_user(local_c0,uVar8,8);
  383	          puVar6 = (uint *)((long)local_c0 + (8 - sVar14));
  384	          if (sVar14 == 0) {
  385	            pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x158);
  386	            if (pcVar15 != (code *)0x0) {
  387	              (*pcVar15)(lVar5,local_c0[0],local_c0[1]);
  388	            }
  389	            goto LAB_00107458;
  390	          }
  391	        }
  392	        goto LAB_00107554;
  393	      }
  394	      if (iVar12 < 0x89f6) {
  395	        if (iVar12 == 0x89f0) {
  396	          local_d4 = *(uint *)(param_1 + 0x88c);
  397	        }
  398	        else if (iVar12 == 0x89f1) {
  399	          local_d4 = *(uint *)(param_1 + 0x890);
  400	        }
  401	      }
  402	      goto LAB_00107458;
  403	    }
  404	    pcVar15 = *(code **)(*(long *)(param_1 + 0x920) + 0x168);
  405	    if (pcVar15 == (code *)0x0) goto LAB_00107458;
  406	    if (local_d0 == 0) {
  407	      local_d4 = (*pcVar15)(lVar5,local_d4);
  408	      goto LAB_00107458;
  409	    }
  410	    if (0x18 < local_d0) {
  411	      printk("switch: no more than 10 reg read in one batch\n");
  412	                    /* WARNING: Does not return */
  413	      pcVar15 = (code *)SoftwareBreakpoint(0x800,0x107a2c);
  414	      (*pcVar15)();
  415	    }
  416	    lVar10 = sp_el0;
  417	    uVar8 = *(long *)(param_2 + 0x10) + 8;
  418	    bVar2 = 0xfffffffffffffff7 < uVar8;
  419	    uVar7 = *(long *)(param_2 + 0x10) + 0x10;
  420	    uVar13 = 0;
  421	    if (!bVar2 || uVar7 == 0) {
  422	      uVar13 = *(ulong *)(lVar10 + 8);
  423	    }
  424	    if (bVar2) {
  425	      uVar7 = 0xffffffffffffffff;
  426	    }
  427	    if ((CARRY8(uVar7,~uVar13) || CARRY8(uVar7 + ~uVar13,(ulong)bVar2)) && uVar7 != uVar13 + !bVar2)
  428	    {
  429	      puVar6 = local_cc;
  430	      sVar14 = 8;
  431	      goto LAB_00107554;
  432	    }
  433	    if (((long)(uVar8 * 0x100) >> 8 & uVar8 & (*(ulong *)(lVar10 + 8) ^ 0xffffffffffffffff)) != 0) {
  434	      uVar8 = 0;
  435	    }
  436	    sVar14 = __arch_copy_from_user(local_cc,uVar8,8);
  437	    puVar6 = (uint *)((long)local_cc + (8 - sVar14));
  438	    if (sVar14 != 0) goto LAB_00107554;
  439	    uVar7 = (ulong)local_d0;
  440	    uVar8 = 0;
  441	    if (local_d0 != 0) {
  442	      uVar9 = 0;
  443	      do {
  444	        uVar16 = ((int)uVar7 - uVar9) - 1;
  445	        if (local_cc[0] == 0) {
  446	          uVar16 = uVar9;
  447	        }
  448	        iVar12 = uVar9 * 4;
  449	        uVar9 = uVar9 + 1;
  450	        uVar4 = (**(code **)(*(long *)(param_1 + 0x920) + 0x168))(lVar5,local_d4 + iVar12);
  451	        local_c0[uVar16] = uVar4;
  452	        uVar7 = (ulong)local_d0;
  453	      } while (uVar9 < local_d0);
  454	      uVar8 = uVar7 * 4;
  455	      if (0xc0 < uVar8) {
  456	        __warn_printk("Buffer overflow detected (%d < %lu)!\n",0xc0);
  457	                    /* WARNING: Does not return */
  458	        pcVar15 = (code *)SoftwareBreakpoint(0x800,0x107b20);
  459	        (*pcVar15)();
  460	      }
