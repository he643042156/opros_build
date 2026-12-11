# E04 官方 switch.ko 端口模型：端口来自 DT switch 子节点，端口号来自 'port-number' 属性
# 语料: 0x107dd0.c = switch_init_of_port；0x102800.c = FUN_00102800（每端口 netdev 创建）
# 关键事实：
#  - switch_init_of_port 读取 DT 属性（DAT_00109ad0，'port-number'）作为 port id，缺省直接 -EINVAL
#  - 每个子节点创建一个 switch_port netdev；mac->ports_by_num[port] = port
#  - 端口 netdev 的 xmit 走 switch_type->port_xmit / port_xmit_fast；并非 GSW 专属
#  - 仅当 switch_type->id == 0xe (14, econet,en7523 家族) 时 port number 整体 +8

===== 0x107dd0.c 关键行 =====
   40	  iVar3 = of_property_read_variable_u32_array(param_2,&DAT_00109ad0,&local_60,1,0);
   41	  if (iVar3 < 0) {
   42	    printk("switch: cannot add port - no port number\n");
   43	    return 0xffffffea;
   44	  }
   45	  lVar6 = of_find_property(param_2,"sfp-plus",0);
   46	  lVar7 = of_find_property(param_2,&DAT_00109b18,0);
   47	  uVar4 = (uint)(lVar6 != 0);
   48	  if (lVar7 != 0) {
   49	    uVar4 = lVar6 != 0 | 2;
   50	  }
   51	  lVar6 = of_find_property(param_2,"combo",0);
   52	  if (lVar6 != 0) {
   53	    uVar4 = uVar4 | 4;
   54	  }
   55	  lVar6 = of_find_property(param_2,&DAT_00109b28,0);
   56	  if (lVar6 != 0) {
   57	    uVar4 = uVar4 | 8;
   58	  }
   59	  lVar6 = of_find_property(param_2,"rgmii",0);
   60	  if (lVar6 != 0) {
   61	    uVar4 = uVar4 | 0x10;
   62	  }
   63	  lVar6 = of_find_property(param_2,"qsfp-plus",0);
   64	  if (lVar6 != 0) {
   65	    uVar4 = uVar4 | 0x40;
   66	    local_5c = 4;
   67	  }
   68	  lVar6 = of_find_property(param_2,"sfp28",0);
   69	  if (lVar6 != 0) {
   70	    uVar4 = uVar4 | 0x80;
   71	  }
   72	  lVar6 = of_find_property(param_2,"sfp56",0);
   73	  if (lVar6 != 0) {
   74	    uVar4 = uVar4 | 0x800;
   75	  }
   76	  lVar6 = of_find_property(param_2,"hidden",0);
   77	  if (lVar6 != 0) {
   78	    uVar4 = uVar4 | 0x100;
   79	  }
   80	  lVar6 = of_find_property(param_2,"qsfp28",0);
   81	  if (lVar6 != 0) {
   82	    uVar4 = uVar4 | 0x200;
   83	    local_5c = 4;
   84	  }
   85	  lVar6 = of_find_property(param_2,"qsfp56",0);
   86	  if (lVar6 != 0) {
   87	    uVar4 = uVar4 | 0x1000;
   88	    local_5c = 4;
   89	  }
   90	  lVar6 = of_find_property(param_2,&DAT_00109b70,0);
   91	  if (lVar6 != 0) {
   92	    uVar4 = uVar4 | 0x400;
   93	    local_5c = local_5c << 1;
   94	  }
   95	  of_property_read_variable_u32_array(param_2,"lane-count",&local_5c,1,0);
   96	  if ((local_5c == 0) || ((local_5c - 1 & local_5c) != 0)) {
   97	                    /* WARNING: Does not return */
   98	    pcVar2 = (code *)SoftwareBreakpoint(0x800,0x108050);
   99	    (*pcVar2)();
  100	  }
  101	  uVar11 = 0;
  102	  do {
  103	    uVar8 = FUN_00102800(param_1,uVar11 + local_60,uVar4,param_3,local_5c,param_2);
  104	    if ((int)uVar8 != 0) {
  105	      return uVar8;
  106	    }
  107	    uVar11 = uVar11 + 1;
  108	  } while (uVar11 < local_5c);
  109	  uVar11 = *(uint *)(*(long *)(param_1 + 0xa0) + 0x10);
  110	  if (uVar11 < 9) {
  111	    if (3 < uVar11) {
  112	LAB_00108078:
  113	      local_60 = local_60 + 1;
  114	      puVar12 = *(undefined8 **)(param_1 + (ulong)local_60 * 8 + 0x528);
  115	      goto joined_r0x00108088;
  116	    }
  117	  }
  118	  else if (uVar11 == 0x16) goto LAB_00108078;
  119	  puVar12 = *(undefined8 **)(param_1 + (ulong)local_60 * 8 + 0x528);
  120	joined_r0x00108088:

===== 0x102800.c 关键行（含 econet,en7523 +8 特判）=====
   60	    *(int *)((long)param_1 + ((ulong)uVar18 + 0xb8) * 4) = param_2;
   61	    *(uint *)((long)param_1 + ((ulong)*(ushort *)(lVar6 + 0x70a) + 0xbc) * 4) = uVar18;
   62	    uVar9 = (ulong)(*(ushort *)(lVar6 + 0x70a) >> 6);
   63	    param_1[uVar9 + 0x5a] = param_1[uVar9 + 0x5a] | 1L << ((ulong)*(ushort *)(lVar6 + 0x70a) & 0x3f)
   64	    ;
   65	    *(int *)(param_1 + 0x59) = (int)param_1[0x59] + 1;
   66	    *(int *)(param_1 + 0x5a8) = (int)param_1[0x5a8] + 1;
   67	    return 0;
   68	  }
   69	  uVar18 = param_3 & 0x100;
   70	  lVar6 = alloc_etherdev_mqs(0x27c0,*(undefined4 *)(*param_1 + 0x388));
   71	  if (lVar6 == 0) {
   72	    return -0xc;
   73	  }
   74	  *(short *)(lVar6 + 0xf88) = (short)param_3;
   75	  *(ushort *)(lVar6 + 0xf8a) = uVar3;
   76	  uVar17 = *(uint *)(param_1[0x14] + 0x10);
   77	  if (uVar17 < 9) {
   78	    if (uVar17 < 4) {
   79	LAB_001028c0:
   80	      *(long **)(lVar6 + 0xf90) = param_1;
   81	      uVar17 = *(uint *)(param_1[0x14] + 0x10);
   82	      goto joined_r0x00102924;
   83	    }
   84	  }
   85	  else if (uVar17 != 0x16) goto LAB_001028c0;
   86	  *(ushort *)(lVar6 + 0xf8a) = uVar3 + 1;
   87	  *(long **)(lVar6 + 0xf90) = param_1;
   88	  uVar17 = *(uint *)(param_1[0x14] + 0x10);
   89	joined_r0x00102924:
   90	  if (uVar17 < 0x34) {
   91	    puVar7 = (uint *)(lVar6 + 0x1000);
   92	    do {
   93	      *puVar7 = uVar18;
   94	      uVar18 = uVar18 + 1;
   95	      puVar7 = puVar7 + 0x10;
   96	    } while (uVar18 != 0x80);
   97	    *(undefined8 *)(lVar6 + 0x3018) = param_6;
   98	    *(undefined8 *)(lVar6 + 0x650) = param_6;
   99	    *(long *)(lVar6 + 0x880) = lVar6;
  100	    *(undefined8 *)(lVar6 + 0x888) = *(undefined8 *)(param_1[0x14] + 0x40);
  101	    *(long *)(lVar6 + 0x8a8) = lVar6;
  102	    *(code **)(lVar6 + 0x8b0) = switch_port_mdio_read;
  103	    *(code **)(lVar6 + 0x8b8) = switch_port_mdio_write;
  104	    iVar5 = of_machine_is_compatible("econet,en7523");
  105	    if (iVar5 != 0) {
  106	      param_2 = param_2 + (uint)(*(int *)(*(long *)(*(long *)(lVar6 + 0xf90) + 0xa0) + 0x10) == 0xe)
  107	                          * 8;
  108	    }
  109	    *(int *)(lVar6 + 0x890) = param_2;
  110	    *(undefined8 *)(lVar6 + 0x898) = 0x1f0000001f;
  111	    *(byte *)(lVar6 + 0x8a0) =
  112	         *(byte *)(lVar6 + 0x8a0) & 0xf8 |
  113	         *(byte *)(lVar6 + 0x8a0) & 3 | (byte)((*(uint *)(param_1[0x14] + 0x1c) & 1) << 2);
  114	    *(code **)(lVar6 + 0x8c0) = switch_port_link_changed;
  115	    memset((void *)(lVar6 + 0xfb0),0xff,0x10);
  116	    *(undefined1 *)(lVar6 + 0x3006) = 0;
  117	    *(byte *)(lVar6 + 0x3010) = *(byte *)(lVar6 + 0x3010) & 0xfe;
  118	    *(undefined4 *)(lVar6 + 0xfa4) = param_5;
  119	    psVar8 = *(short **)(param_1[0x14] + 0x38);
  120	    *(undefined8 *)(lVar6 + 0xb98) = 0;
  121	    *(undefined8 *)(lVar6 + 0xba0) = 0;
  122	    if ((psVar8 == (short *)0x0) || (*psVar8 == -1)) {
  123	      uVar9 = 0xe000000000000000;
  124	      uVar13 = 1;
  125	    }
