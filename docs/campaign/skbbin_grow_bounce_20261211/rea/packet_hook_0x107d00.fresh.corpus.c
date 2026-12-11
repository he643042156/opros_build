// evidence_id: ev_e4f88b5f702ed1015304b0be3d726b84e1fcd932cfdca1f9781ab540a82b176a

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void skb_bin_update_max_len(long param_1)

{
  undefined *puVar1;
  code *pcVar2;
  uint uVar3;
  uint uVar4;
  long lVar5;
  ulong uVar6;
  uint *puVar8;
  uint *puVar7;
  ulong uVar9;
  long *plVar10;
  ulong uVar11;
  
  DAT_0011c7b8 = DAT_0011c7b8 + 1;
  plVar10 = &skb_bin_state;
  uVar3 = 0x5ee;
  puVar7 = &DAT_0011c7c8;
  do {
    puVar8 = puVar7 + 4;
    if (uVar3 < *puVar7) {
      uVar3 = *puVar7;
    }
    puVar7 = puVar8;
  } while ((ulong *)puVar8 != &DAT_0011c9c8);
  lVar5 = __kmalloc((ulong)((uVar3 + 0x3f & 0xffffffc0) + 0x40) + 0x140,0xcc0);
  if (lVar5 == 0) {
    printk("skb_bin_update_max_len: kmalloc failed\n");
                    /* WARNING: Does not return */
    pcVar2 = (code *)SoftwareBreakpoint(0x800,0x107d80);
    (*pcVar2)();
  }
  uVar4 = ksize();
  uVar3 = uVar4 - 0x180;
  kfree(lVar5);
  if (uVar3 <= DAT_0011c9c0) {
    DAT_0011c7b8 = DAT_0011c7b8 + -1;
    return;
  }
  printk("skb_bin_update_max_len: %u->%u\n",DAT_0011c9c0,uVar3);
  do {
    lVar5 = *plVar10;
    if (lVar5 != 0 && param_1 != lVar5) {
      printk("skb_bin_update_max_len: close %s\n",lVar5);
      dev_close(lVar5);
    }
    plVar10 = plVar10 + 2;
  } while ((uint *)plVar10 != &DAT_0011c9c0);
  lVar5 = (ulong)uVar4 - 1;
  DAT_0011c9c0 = uVar3;
  if ((lVar5 != 0) && ((ulong)uVar4 != 1L << ((ulong)(0x40 - (int)LZCOUNT(lVar5)) & 0x3f))) {
    printk("skb_bin_update_max_len: buf len not power of 2: %u\n",uVar4);
                    /* WARNING: Does not return */
    pcVar2 = (code *)SoftwareBreakpoint(0x800,0x107ebc);
    (*pcVar2)();
  }
  DAT_0011c9c8 = (ulong)(uVar4 - 1);
  uVar11 = 0xffffffff;
  while( true ) {
    uVar6 = cpumask_next(uVar11,&__cpu_online_mask);
    uVar11 = uVar6 & 0xffffffff;
    if (_nr_cpu_ids <= (uint)uVar6) break;
    uVar9 = -(uVar11 >> 0x1f) & 0xffffffe000000000 | uVar11 << 5;
    *(undefined8 *)(&DAT_0011e9e0 + uVar9) = 0xfffffffe0;
    puVar1 = &DAT_0011e9e8 + uVar9;
    *(undefined **)puVar1 = puVar1;
    *(undefined **)(&DAT_0011e9f0 + uVar9) = puVar1;
    *(code **)(&DAT_0011e9f8 + uVar9) = skb_bin_update_max_len_cpu;
    queue_work_on(uVar6,_system_wq);
  }
  uVar11 = 0xffffffff;
  while (uVar6 = cpumask_next(uVar11,&__cpu_online_mask), (uint)uVar6 < _nr_cpu_ids) {
    uVar11 = uVar6 & 0xffffffff;
    flush_work(&DAT_0011e9e0 +
               (-(uVar6 >> 0x1f & 1) & 0xffffffe000000000 | (uVar6 & 0xffffffff) << 5));
  }
  lVar5 = sp_el0;
  *(int *)(lVar5 + 0x10) = *(int *)(lVar5 + 0x10) + 0x200;
  FUN_00108710(0,lVar5,1);
  return;
}

