// rea decompile_all
// name: FUN_000156bc
// address: 0x156bc
// body: available
// range: 0x156bc-0x158ff inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined4 FUN_000156bc(void)

{
  AHolder *this;
  int iVar1;
  __blksize_t _Var2;
  int local_644;
  undefined1 local_640 [4];
  int *local_63c;
  __blksize_t local_610;
  undefined **local_5d8 [42];
  undefined **local_530 [326];
  
  nv::Looper::Looper((Looper *)local_5d8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
  local_5d8[0] = &PTR_FUN_00016a90;
  local_530[0] = &PTR_LAB_00016b5c;
  nv::Looper::ensure((uint)local_5d8);
  local_640 = (undefined1  [4])FUN_000153fc;
  local_63c = (int *)0x0;
  nv::Runner::addSighandler(local_530,0x11,1,local_640);
  if ((local_640 == (undefined1  [4])0x0) && (local_63c != (int *)0x0)) {
    (**(code **)(*local_63c + 0xc))();
  }
  this = malloc(0x108);
  string::string((string *)local_640,"/nova/store/watchdog");
  AHolder::AHolder(this,(string *)local_640);
  *(undefined ***)this = &PTR_FUN_000168e8;
  string::freeptr();
  *(undefined ***)this = &PTR_FUN_000169bc;
  *(undefined4 *)(this + 0xb4) = 400;
  *(undefined4 *)(this + 0xbc) = 0xffffffff;
  this[0xb8] = (AHolder)0x0;
  memset(this + 0xc0,0,0x10);
  *(undefined4 *)(this + 0xe0) = 0xffffffff;
  *(undefined4 *)(this + 0xd0) = 0;
  *(undefined4 *)(this + 0xd4) = 0;
  *(undefined4 *)(this + 0xd8) = 30000;
  *(undefined4 *)(this + 0xdc) = 0x3c;
  *(undefined4 *)(this + 0xe4) = 0;
  string::string((string *)&local_644,"/nova/logs/backtrace.log");
  string::string((string *)(this + 0xe8),(string *)&local_644);
  iVar1 = stat((char *)(local_644 + 4),(stat *)local_640);
  _Var2 = -1;
  if (-1 < iVar1) {
    _Var2 = local_610;
  }
  *(__blksize_t *)(this + 0xec) = _Var2;
  string::freeptr();
  DAT_00018334 = this + 0xf0;
  *(undefined4 *)(this + 0xf0) = 0xffffffff;
  *(undefined4 *)(this + 0xfc) = 0xffffffff;
  this[0xf4] = (AHolder)0x0;
  *(undefined4 *)(this + 0xf8) = 0;
  this[0x100] = (AHolder)0x0;
  *(undefined4 *)(this + 0x104) = 0;
  DAT_00018308 = this;
  nv::Looper::addHandler((uint)local_5d8,(Handler *)0x1);
  (**(code **)(*(int *)DAT_00018308 + 0xc0))();
  local_640 = (undefined1  [4])FUN_00016024;
  local_63c = (int *)0x0;
  nv::ThinRunner::addTimer(local_530,1,local_640);
  FUN_00013984(local_640);
  nv::Looper::run();
  local_5d8[0] = &PTR_FUN_00016a90;
  local_530[0] = &PTR_LAB_00016b5c;
  nv::Looper::~Looper((Looper *)local_5d8);
  return 0;
}

