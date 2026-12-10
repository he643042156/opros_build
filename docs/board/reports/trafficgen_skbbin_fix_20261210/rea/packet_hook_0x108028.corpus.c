// rea decompile_all
// name: skb_bin_request
// address: 0x108028
// body: available
// range: 0x108028-0x1080c7 inclusive
// range: 0x1080dc-0x108127 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 79602b89f8253ac84d6848c27fc714a3c3601db30a96e32605d504127feed1a8
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x108124 to 0x107d00 skb_bin_update_max_len (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void skb_bin_request(long param_1,int param_2)

{
  long *plVar1;
  int iVar2;
  code *pcVar3;
  char *pcVar4;
  long *plVar5;
  long lVar6;
  uint uVar7;
  ulong uVar8;
  
  if (skb_bin_state == param_1) {
    uVar8 = 0;
  }
  else {
    plVar1 = &skb_bin_state;
    uVar8 = 0;
    uVar7 = 0;
    lVar6 = skb_bin_state;
    do {
      if (lVar6 == 0) {
        plVar5 = plVar1;
        do {
          uVar7 = uVar7 + 1;
          if (uVar7 == 0x20) {
            *plVar1 = param_1;
            *(int *)(plVar1 + 1) = param_2;
            skb_bin_update_max_len(param_1);
            return;
          }
          uVar8 = (ulong)uVar7;
          plVar5 = plVar5 + 2;
        } while (param_1 != *plVar5);
        break;
      }
      uVar7 = (int)uVar8 + 1;
      uVar8 = (ulong)uVar7;
      if (uVar7 == 0x20) {
        return;
      }
      lVar6 = plVar1[2];
      plVar1 = plVar1 + 2;
    } while (param_1 != lVar6);
  }
  if ((&DAT_0011c7c8)[uVar8 * 4] == param_2) {
    if (DAT_0011c7b8 != 0) {
      return;
    }
    pcVar4 = "skb_bin_request: already requested %s %u->%u\n";
    iVar2 = param_2;
  }
  else {
    pcVar4 = "skb_bin_request: already requested with different size %s %u->%u\n";
    iVar2 = (&DAT_0011c7c8)[uVar8 * 4];
  }
  printk(pcVar4,param_1,iVar2,param_2);
                    /* WARNING: Does not return */
  pcVar3 = (code *)SoftwareBreakpoint(0x800,0x1080c8);
  (*pcVar3)();
}

