// rea decompile_all
// name: nv::Handler::notifyChange
// address: 0x46898
// body: available
// range: 0x46898-0x46b23 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x46930 to 0x34484 nv::Handler::invokeRequestFlushNotifies (external=false, thunk=true, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* nv::Handler::notifyChange(nv::flat_message const&, bool, void*, nv::message const&, bool) */

void __thiscall
nv::Handler::notifyChange
          (Handler *this,flat_message *param_1,bool param_2,void *param_3,message *param_4,
          bool param_5)

{
  bool bVar1;
  int *piVar2;
  undefined4 *puVar3;
  int iVar4;
  int *piVar5;
  byte bVar6;
  undefined4 *puVar7;
  int *piVar8;
  undefined4 *puVar9;
  code *pcVar10;
  int *piVar11;
  message amStack_3c [4];
  code *local_38;
  Handler *local_34;
  message amStack_30 [4];
  undefined1 local_2c;
  undefined1 local_2b;
  
  piVar2 = (int *)FUN_0004b31c(this + 0x4c,&DAT_00088a14);
  if (*piVar2 != piVar2[1]) {
    puVar3 = (undefined4 *)FUN_0004b31c(this + 0x4c,&DAT_00088a14);
    puVar7 = (undefined4 *)puVar3[1];
    bVar1 = false;
    bVar6 = 0;
    puVar3 = (undefined4 *)*puVar3;
    while (puVar7 != puVar3) {
      puVar9 = puVar3 + 1;
      piVar2 = (int *)*puVar3;
      puVar3 = puVar9;
      if ((void *)piVar2[3] == param_3) {
        piVar8 = (int *)piVar2[0x1a];
        if (param_5) {
          while ((piVar8 != *(int **)piVar2[0x1a] &&
                 (piVar8 = (int *)piVar8[1], *(char *)((int)piVar8 + 0x15) != '\0'))) {
            pcVar10 = *(code **)(*(int *)this + 0x8c);
            iVar4 = piVar2[4];
            message::message((message *)&local_38);
            (*pcVar10)(amStack_3c,this,piVar8 + 2,iVar4,(message *)&local_38);
            message::merge((message *)(piVar8 + 4),amStack_3c);
            message::~message(amStack_3c);
            message::~message((message *)&local_38);
            *(undefined1 *)((int)piVar8 + 0x15) = 0;
          }
          FUN_000384c4((message *)&local_38,param_1);
          message::message(amStack_30,param_4);
          local_2b = 0;
LAB_00046990:
          local_2c = param_2;
          FUN_0004f79c(piVar2 + 0x1a,(message *)&local_38);
          FUN_000444ec((message *)&local_38);
        }
        else {
          piVar5 = (int *)*piVar8;
          piVar11 = piVar8;
          do {
            if ((piVar11 == piVar5) ||
               (piVar11 = (int *)piVar11[1], *(char *)((int)piVar11 + 0x15) == '\0'))
            goto LAB_00046a88;
            iVar4 = FUN_000397e4(piVar11 + 2,param_1);
          } while (iVar4 == 0);
          if (piVar8 == piVar11) {
LAB_00046a88:
            FUN_000384c4((message *)&local_38,param_1);
            message::message(amStack_30,param_4);
            local_2b = 1;
            goto LAB_00046990;
          }
          *(bool *)(piVar11 + 5) = param_2;
          message::operator=((message *)(piVar11 + 4),param_4);
        }
        if ((99 < *piVar2) && (iVar4 = FUN_0004051c(piVar2), iVar4 == 100)) {
          bVar6 = bVar6 | 1;
        }
        bVar6 = bVar6 | *(byte *)((int)piVar2 + 0x19);
        bVar1 = true;
      }
    }
    if (bVar6 != 0) {
      invokeRequestFlushNotifies(this);
      return;
    }
    if ((bVar1) && (*(int *)(this + 0x68) == 0)) {
      local_38 = invokeRequestFlushNotifies;
      local_34 = this;
      Timer::Timer((Timer *)amStack_3c,0x14,&local_38);
      Timer::operator=((Timer *)(this + 0x68),(Timer *)amStack_3c);
      Timer::~Timer((Timer *)amStack_3c);
      FUN_00041998(&local_38);
    }
  }
  return;
}

