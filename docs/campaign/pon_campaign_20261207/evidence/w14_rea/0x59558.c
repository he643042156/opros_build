// rea decompile_all
// name: nv::AMapMirror::onGetObjs
// address: 0x59558
// body: available
// range: 0x59558-0x5970f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00059664 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* nv::AMapMirror::onGetObjs(nv::message const&) */

void nv::AMapMirror::onGetObjs(message *param_1)

{
  message *pmVar1;
  bool bVar2;
  code *pcVar3;
  ostream *poVar4;
  undefined4 uVar5;
  int iVar6;
  nv *in_r1;
  string *in_r3;
  message amStack_24 [4];
  code *local_20;
  message *local_1c;
  
  param_1[0xb0] = (message)0x0;
  *(undefined4 *)(param_1 + 0xb4) = 0xffffffff;
  pcVar3 = (code *)isError(in_r1,(message *)0x0,(uint *)0x0,in_r3);
  if (pcVar3 == (code *)0x0) {
    bVar2 = message::has<nv::message_array_id>();
    if (bVar2) {
      notify(param_1);
      iVar6 = message::get<nv::u32_id>();
      if (iVar6 != -1) {
        message::message(amStack_24);
        message::insert<nv::u32_array_id>(amStack_24,0xff0001,param_1 + 0xa8);
        message::insert<nv::u32_id>(amStack_24,0xff0007,0xfe0004);
        message::insert<nv::u32_id>(amStack_24,0xfe0003,iVar6);
        local_20 = onGetObjs;
        local_1c = param_1;
        uVar5 = Handler::postMessage((Handler *)param_1,amStack_24,&local_20,6000);
        *(undefined4 *)(param_1 + 0xb4) = uVar5;
        FUN_00049c1c(&local_20);
        message::~message(amStack_24);
        return;
      }
      cleanupDead((AMapMirror *)param_1);
      local_20 = pcVar3;
      local_1c = (message *)pcVar3;
      vector_base::swap_raw((vector_base *)&local_20);
      pmVar1 = local_1c;
      param_1[0xd8] = (message)0x1;
      for (pcVar3 = local_20; (message *)pcVar3 != pmVar1; pcVar3 = pcVar3 + 8) {
        FUN_00041d38(pcVar3);
      }
      FUN_00051bf0(&local_20);
      return;
    }
    dbg();
    poVar4 = (ostream *)FUN_000432bc(&local_20);
    poVar4 = (ostream *)::operator<<(poVar4,"CMD_GETALL failed: no STD_OBJS");
    endl(poVar4);
  }
  else {
    dbg();
    poVar4 = (ostream *)FUN_000432bc(amStack_24);
    uVar5 = ::operator<<(poVar4,"CMD_GETALL failed: ");
    getError((message *)&local_20);
    poVar4 = (ostream *)FUN_00043258(uVar5,&local_20);
    endl(poVar4);
    string::freeptr();
  }
  string::freeptr();
  return;
}

