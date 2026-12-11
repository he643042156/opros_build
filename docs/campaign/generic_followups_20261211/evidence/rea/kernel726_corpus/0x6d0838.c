// rea decompile_all
// name: FUN_006d0838
// address: 0x6d0838
// body: available
// range: 0x6d0838-0x6d0d9b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


int FUN_006d0838(undefined8 param_1,long param_2,undefined4 *param_3,int param_4,undefined4 param_5,
                undefined8 param_6)

{
  long lVar1;
  bool bVar2;
  long *plVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  long lVar7;
  undefined8 uVar8;
  long *plVar9;
  ulong *puVar10;
  int *piVar11;
  long *plVar12;
  long *plVar13;
  long *plVar14;
  long *plVar15;
  long unaff_x25;
  uint *puVar16;
  undefined8 local_10;
  long *plStack_8;
  
  local_10 = CONCAT44(*param_3,param_3[1]);
  lVar7 = FUN_006d2c88(param_2,&local_10,param_5);
  if (lVar7 != 0) {
    FUN_006ce4ac();
    iVar4 = FUN_006d29c8(param_2,lVar7,param_3[7],param_6);
    if (iVar4 != 0) {
      FUN_006cddc0(&DAT_00bd2cf8);
      return iVar4;
    }
    uVar8 = FUN_006d299c(param_2,*(undefined2 *)(param_3 + 2));
    *(undefined8 *)(lVar7 + 0x10) = uVar8;
    if (param_4 == 0) {
      *(uint *)(lVar7 + 0x18) = *(uint *)(lVar7 + 0x18) | 1;
    }
    *(long *)(lVar7 + 0x50) = jiffies;
    FUN_006cddc0(&DAT_00bd2cf8);
    FUN_006ce880(param_1,0,lVar7,*(undefined4 *)(param_2 + 0x28));
    FUN_006cf410(param_2,lVar7,0x18);
    return 0;
  }
  if ((param_3[1] != 0) && ((param_3[1] & 0xf0) != 0xe0)) {
    return -0x16;
  }
  plVar9 = (long *)kmem_cache_alloc(DAT_0090ac40,0xdc0);
  if (plVar9 == (long *)0x0) {
    return -0xc;
  }
  *(undefined4 *)(plVar9 + 8) = 0;
  lVar7 = jiffies;
  plVar9[9] = 0;
  plVar9[0x10] = (long)FUN_006cdeac;
  plVar9[4] = lVar7 + -0x12d;
  *(undefined4 *)(plVar9 + 0xb) = 1;
  iVar4 = FUN_006d29c8(param_2,plVar9,param_3[7],param_6);
  if (iVar4 != 0) {
    call_rcu(plVar9 + 0xe,FUN_006cdeac);
    return iVar4;
  }
  *(undefined4 *)((long)plVar9 + 0x8c) = *param_3;
  *(undefined4 *)(plVar9 + 0x11) = param_3[1];
  lVar7 = FUN_006d299c(param_2,*(undefined2 *)(param_3 + 2));
  plVar9[2] = lVar7;
  if (param_4 == 0) {
    *(uint *)(plVar9 + 3) = *(uint *)(plVar9 + 3) | 1;
  }
  plVar9[10] = jiffies;
  plVar12 = plVar9 + 0x11;
  lVar7 = param_2 + 0x80;
  puVar16 = *(uint **)(param_2 + 0x80);
  local_10 = lVar7;
  plStack_8 = plVar12;
  uVar5 = FUN_006ce388(lVar7,puVar16,plVar9);
  if (puVar16[1] == 0) {
    puVar10 = (ulong *)(puVar16 + (ulong)uVar5 * 2 + 0x10);
  }
  else {
    puVar10 = (ulong *)rht_bucket_nested_insert(lVar7,puVar16,uVar5);
  }
  if (puVar10 == (ulong *)0x0) {
    iVar4 = -0xc;
  }
  else {
    FUN_006ce45c();
    FUN_006ce4e8(puVar10);
    if (*(long *)(puVar16 + 0xc) == 0) {
      iVar4 = 0x10;
      plVar14 = (long *)((ulong)puVar10 | 1);
      if (1 < *puVar10) {
        plVar14 = (long *)(*puVar10 & 0xfffffffffffffffe);
      }
      plVar3 = plVar14;
      plVar15 = (long *)0x0;
      while (plVar13 = plVar3, ((ulong)plVar13 & 1) == 0) {
        if ((plVar12 != (long *)0x0) &&
           (iVar6 = FUN_006cdad8(&local_10,(long)plVar13 - (ulong)*(ushort *)(param_2 + 0x96)),
           iVar6 == 0)) {
          plVar9[1] = (long)plVar13;
          *plVar9 = *plVar13;
          if (plVar15 == (long *)0x0) {
            *puVar10 = (ulong)plVar9;
            __local_bh_enable_ip(0x6d0b5c,0x200);
          }
          else {
            *plVar15 = (long)plVar9;
            FUN_006cebf8(puVar10);
          }
          goto LAB_006d0b24;
        }
        iVar4 = iVar4 + -1;
        plVar15 = plVar13;
        plVar3 = (long *)*plVar13;
      }
      if (0 < iVar4) {
        if (*(uint *)(param_2 + 0x8c) <= *(uint *)(param_2 + 0x104)) {
          FUN_006cebf8(puVar10);
          iVar4 = -7;
          goto LAB_006d0a68;
        }
        if ((*(uint *)(param_2 + 0x104) <= *puVar16) ||
           ((*(uint *)(param_2 + 0x98) != 0 && (*(uint *)(param_2 + 0x98) <= *puVar16)))) {
          *plVar9 = (long)plVar14;
          plVar9[1] = 0;
          FUN_006ce780(param_2 + 0x104);
          *puVar10 = (ulong)plVar9;
          __local_bh_enable_ip(0x6d0b94,0x200);
          if (((*puVar16 >> 2) * 3 < *(uint *)(param_2 + 0x104)) &&
             ((*(uint *)(param_2 + 0x98) == 0 || (*puVar16 < *(uint *)(param_2 + 0x98))))) {
            queue_work_on(0x80,system_wq,param_2 + 0xc0);
          }
          goto LAB_006d0b24;
        }
      }
    }
    FUN_006cebf8(puVar10);
    iVar4 = rhashtable_insert_slow(lVar7,plVar12,plVar9);
    if (iVar4 == 0) {
LAB_006d0b24:
      plVar12 = *(long **)(param_2 + 0x110);
      plVar9[0xc] = param_2 + 0x108;
      plVar9[0xd] = (long)plVar12;
      *plVar12 = (long)(plVar9 + 0xc);
      *(long **)(param_2 + 0x110) = plVar9 + 0xc;
      FUN_006ce470();
      plVar12 = *(long **)(param_2 + 0x60);
      do {
        lVar7 = (long)(plVar12 + -0xc);
        if (lVar7 == param_2) {
          bVar2 = false;
          lVar7 = unaff_x25;
LAB_006d0c38:
          if ((long *)(param_2 + 0x60) == *(long **)(param_2 + 0x60)) {
            del_timer(param_2 + 0x38);
          }
          FUN_006cddc0(&DAT_00bd2cf4);
          if (bVar2) {
            while ((plVar12 = *(long **)(lVar7 + 0x28), (long *)(lVar7 + 0x28) != plVar12 &&
                   (plVar12 != (long *)0x0))) {
              *(int *)(lVar7 + 0x38) = *(int *)(lVar7 + 0x38) + -1;
              lVar1 = *plVar12;
              plVar14 = (long *)plVar12[1];
              *plVar12 = 0;
              plVar12[1] = 0;
              *(long **)(lVar1 + 8) = plVar14;
              *plVar14 = lVar1;
              if (*(byte *)(plVar12[0x19] + (ulong)*(ushort *)((long)plVar12 + 0xbc)) < 0x10) {
                piVar11 = (int *)skb_pull(plVar12,0x14);
                iVar4 = FUN_006d2f78(param_2,plVar12,plVar9,piVar11 + 4);
                if (iVar4 < 1) {
                  *(undefined2 *)(piVar11 + 1) = 2;
                  *piVar11 = 0x24;
                  skb_trim(plVar12,0x24);
                  piVar11[4] = -0x5a;
                  piVar11[5] = 0;
                  piVar11[6] = 0;
                  piVar11[7] = 0;
                  piVar11[8] = 0;
                }
                else {
                  *piVar11 = ((int)plVar12[0x19] + (int)plVar12[0x18]) - (int)piVar11;
                }
                rtnl_unicast(plVar12,param_1,*(undefined4 *)((long)plVar12 + 0x34));
              }
              else {
                FUN_006d0598(param_1,param_2,plVar12[2],plVar12,plVar9,0);
              }
            }
            call_rcu(lVar7 + 0x70,FUN_006cdeac);
          }
          FUN_006ce880(param_1,2,plVar9,*(undefined4 *)(param_2 + 0x28));
          FUN_006cf410(param_2,plVar9,0x18);
          return 0;
        }
        if ((*(int *)((long)plVar12 + 0x2c) == *(int *)((long)plVar9 + 0x8c)) &&
           (*(int *)(plVar12 + 5) == (int)plVar9[0x11])) {
          bVar2 = true;
          FUN_006cd8f4(plVar12);
          FUN_006ce708(param_2 + 0x11c);
          goto LAB_006d0c38;
        }
        plVar12 = (long *)*plVar12;
        unaff_x25 = lVar7;
      } while( true );
    }
  }
LAB_006d0a68:
  printk(&DAT_0090048b,iVar4);
  call_rcu(plVar9 + 0xe,FUN_006cdeac);
  return iVar4;
}

