// evidence_id: ev_a02e846e8c7eb9539a8a59167741bb944fb6ea0ad86fd7073ff9b52861c60961

void skb_bin_update_max_len_cpu(void)

{
  long lVar1;
  undefined8 uVar2;
  
  uVar2 = FUN_00107cc0();
  skb_bin_purge_cpu(0);
  lVar1 = tpidr_el1;
  *(undefined4 *)(&DAT_00128434 + lVar1) = DAT_0011c9c0;
  daif = uVar2;
  return;
}

