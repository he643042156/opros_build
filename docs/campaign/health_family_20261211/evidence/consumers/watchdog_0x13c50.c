// rea decompile_all
// name: FUN_00013c50
// address: 0x13c50
// body: available
// range: 0x13c50-0x13d63 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x13cbc to 0x13730 <EXTERNAL>::endl (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Ghidra Listing reports a terminal call at 0x13d28 to 0x1340c <EXTERNAL>::exit (external=false, thunk=true, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. This records Ghidra's FunctionManager flag, not an independent verification that the callee cannot return.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_00013c50(__pid_t *param_1)

{
  ostream *poVar1;
  __pid_t _Var2;
  uint uVar3;
  undefined4 uVar4;
  int __fd;
  int iVar5;
  char *local_5c;
  undefined1 **local_58;
  undefined4 local_54;
  undefined1 *local_50;
  __pid_t *local_4c;
  
  *(undefined1 *)(param_1 + 1) = 1;
  if (0 < *param_1) {
    return;
  }
  if (param_1[2] == 0) {
    poVar1 = (ostream *)operator<<((ostream *)cout,"generating autosupout...");
    endl(poVar1);
    rename("/var/pckg/autosupout.rif","/var/pckg/autosupout.old.rif");
    _Var2 = fork();
    *param_1 = _Var2;
    if (_Var2 < 0) {
      poVar1 = (ostream *)operator<<((ostream *)cerr,"fork failed");
      endl(poVar1);
      return;
    }
    if (_Var2 == 0) {
      __fd = 3;
      do {
        iVar5 = __fd + 1;
        close(__fd);
        __fd = iVar5;
      } while (iVar5 != 0x400);
      local_5c = "AUTOLOG=1";
      local_54 = 0;
      local_58 = &local_50;
      uVar3 = nv::getFreeMemory((uint *)0x0);
      snprintf((char *)&local_50,0x40,"FREEMEM=%d",uVar3 / 1000);
      execve("/nova/bin/logmaker",(char **)&DAT_00016808,&local_5c);
                    /* WARNING: Subroutine does not return */
      exit(1);
    }
    *(undefined1 *)(param_1 + 1) = 0;
    uVar4 = nv::getRunner();
    local_50 = &LAB_00013d94;
    local_4c = param_1;
    _Var2 = nv::ThinRunner::addTimer(uVar4,60000,&local_50);
    FUN_00013984(&local_50);
    param_1[2] = _Var2;
  }
  return;
}

