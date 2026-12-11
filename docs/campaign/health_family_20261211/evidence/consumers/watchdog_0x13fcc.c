// rea decompile_all
// name: FUN_00013fcc
// address: 0x13fcc
// body: available
// range: 0x13fcc-0x1416b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


uint FUN_00013fcc(undefined4 *param_1,uint param_2)

{
  int iVar1;
  undefined4 uVar2;
  function *pfVar3;
  undefined4 uVar4;
  string asStack_34 [4];
  code *local_30;
  undefined4 local_2c;
  code *local_28;
  undefined4 local_24;
  code *local_20;
  undefined4 *local_1c;
  
  string::string((string *)&local_28,"/proc/sys/kernel/softlockup_panic");
  s((char *)&local_20,&DAT_000162f6,param_2);
  local_30 = local_20 + 4;
  local_2c = *(undefined4 *)local_20;
  nv::writeFile((string *)&local_28,local_30,local_2c,0);
  string::freeptr();
  string::freeptr();
  string::string(asStack_34,"/proc/sys/kernel/hung_task_panic");
  s((char *)&local_20,&DAT_000162f6,param_2);
  local_28 = local_20 + 4;
  local_24 = *(undefined4 *)local_20;
  nv::writeFile(asStack_34,local_28,local_24,0);
  string::freeptr();
  string::freeptr();
  if (*(byte *)(param_1 + 1) != param_2) {
    local_1c = param_1;
    if (param_2 != 0) {
      iVar1 = open("/dev/watchdog",1);
      param_1[2] = iVar1;
      if (iVar1 == -1) {
        nv::failedMsg(&local_20,"failed to enable watchdog timer",0x1f);
        nv::message::operator=((message *)&DAT_00018304,(message *)&local_20);
        nv::message::~message((message *)&local_20);
        return 0;
      }
      uVar4 = *param_1;
      *(undefined1 *)(param_1 + 1) = 1;
      uVar2 = nv::getRunner();
      local_20 = FUN_00013f78;
      nv::ThinRunner::addTimer(uVar2,uVar4,&local_20);
      FUN_00013984(&local_20);
      write(param_1[2],&DAT_00016328,1);
      return param_2;
    }
    *(undefined1 *)(param_1 + 1) = 0;
    pfVar3 = (function *)nv::getRunner();
    local_20 = FUN_00013f78;
    nv::ThinRunner::removeTimer(pfVar3);
    FUN_00013984(&local_20);
    write(param_1[2],&LAB_0001632a,1);
    fsync(param_1[2]);
    close(param_1[2]);
  }
  return 1;
}

