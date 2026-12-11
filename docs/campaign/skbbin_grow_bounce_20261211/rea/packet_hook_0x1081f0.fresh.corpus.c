// evidence_id: ev_9d160ae078243d2680a130c17381b45c53889bcb74433ced40716481ea17b453

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void skb_bin_purge_cpu(void)

{
  long lVar1;
  long *plVar2;
  int iVar3;
  long lVar4;
  long *plVar5;
  
  lVar4 = tpidr_el1;
  skb_queue_purge(&per_cpu_skb_bin + lVar4);
  plVar5 = *(long **)(&DAT_00126418 + lVar4);
  while ((plVar5 != (long *)(&DAT_00126418 + lVar4) && (plVar5 != (long *)0x0))) {
    *(int *)(&DAT_00126428 + lVar4) = *(int *)(&DAT_00126428 + lVar4) + -1;
    lVar1 = *plVar5;
    plVar2 = (long *)plVar5[1];
    *plVar5 = 0;
    plVar5[1] = 0;
    *(long **)(lVar1 + 8) = plVar2;
    *plVar2 = lVar1;
    kmem_cache_free(_skbuff_head_cache);
    plVar5 = *(long **)(&DAT_00126418 + lVar4);
  }
  iVar3 = *(int *)(&DAT_00128430 + lVar4);
  while (iVar3 != 0) {
    *(uint *)(&DAT_00128430 + lVar4) = iVar3 - 1U;
    kfree(*(undefined8 *)(&per_cpu_skb_bin + lVar4 + (ulong)(iVar3 - 1U) * 8 + 0x30));
    iVar3 = *(int *)(&DAT_00128430 + lVar4);
  }
  return;
}

