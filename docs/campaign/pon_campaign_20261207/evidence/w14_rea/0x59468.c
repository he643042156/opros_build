// rea decompile_all
// name: nv::AMapMirror::notify
// address: 0x59468
// body: available
// range: 0x59468-0x5954b inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x59548 to 0x347f0 nv::AMapMirror::notifyObj (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* nv::AMapMirror::notify(nv::message const&) */

void nv::AMapMirror::notify(message *param_1)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  message *in_r1;
  int in_r2;
  int in_r3;
  uint uVar4;
  message amStack_1c [4];
  int local_18;
  int local_14;
  
  local_18 = in_r2;
  local_14 = in_r3;
  bVar1 = message::has<nv::message_array_id>();
  if (bVar1) {
    message::get<nv::message_array_id>(&local_18);
    for (uVar4 = 0; uVar4 < (uint)(local_14 - local_18 >> 3); uVar4 = uVar4 + 1) {
      message::message(amStack_1c,(flat_message *)(local_18 + uVar4 * 8));
      uVar2 = message::get<nv::u32_id>(amStack_1c,0xfe0001);
      iVar3 = message::get<nv::u32_id>(amStack_1c,0xfe0013);
      notifyObj((AMapMirror *)param_1,uVar2,iVar3 != 0,amStack_1c);
      message::~message(amStack_1c);
    }
    FUN_00039e80(&local_18);
    return;
  }
  uVar4 = message::get<nv::u32_id>();
  iVar3 = message::get<nv::u32_id>();
  notifyObj((AMapMirror *)param_1,uVar4,iVar3 != 0,in_r1);
  return;
}

