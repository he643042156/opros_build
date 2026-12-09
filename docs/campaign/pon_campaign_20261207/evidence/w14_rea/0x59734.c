// rea decompile_all
// name: nv::AMapMirror::refresh
// address: 0x59734
// body: available
// range: 0x59734-0x59877 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x5985c to 0x343d0 nv::AMapMirror::cleanupDead (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0005977c */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* nv::AMapMirror::refresh() */

void __thiscall nv::AMapMirror::refresh(AMapMirror *this)

{
  bool bVar1;
  ostream *poVar2;
  undefined4 uVar3;
  int iVar4;
  message amStack_24 [4];
  message amStack_20 [4];
  undefined1 auStack_1c [4];
  AMapMirror *local_18;
  int local_14;
  
  local_18 = *(AMapMirror **)(this + 0xe0);
  local_14 = 8;
  while( true ) {
    if (this + 0xdc == local_18) break;
    local_18[0x14 - local_14] = (AMapMirror)0x1;
    tree_iterator_base::incr();
  }
  iVar4 = -1;
  do {
    message::message(amStack_20);
    message::insert<nv::u32_array_id>(amStack_20,0xff0001,this + 0xa8);
    if (iVar4 != -1) {
      message::insert<nv::u32_id>(amStack_20,0xfe0003,iVar4);
    }
    Handler::exchangeCmd(amStack_24,(uint)this,(uint)amStack_20);
    bVar1 = message::has<nv::message_array_id>(amStack_24,0xfe0002);
    if (!bVar1) {
      dbg();
      poVar2 = (ostream *)FUN_000432bc(auStack_1c);
      uVar3 = ::operator<<(poVar2,"refresh CMD_GETALL failed: ");
      getError((message *)&local_18);
      poVar2 = (ostream *)FUN_00043258(uVar3,&local_18);
      endl(poVar2);
      string::freeptr();
      string::freeptr();
    }
    notify((message *)this);
    iVar4 = message::get<nv::u32_id>(amStack_24,0xfe0003,0xffffffff);
    message::~message(amStack_24);
    message::~message(amStack_20);
  } while (iVar4 != -1);
  cleanupDead(this);
  return;
}

