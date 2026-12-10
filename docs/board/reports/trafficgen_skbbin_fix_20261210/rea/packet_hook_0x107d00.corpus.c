// rea decompile_all
// name: skb_bin_update_max_len
// address: 0x107d00
// body: available
// range: 0x107d00-0x107ecf inclusive
// range: 0x107ef4-0x107f8f inclusive
// range: 0x107f98-0x107fc7 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x107f8c to 0x108710 FUN_00108710 (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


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

