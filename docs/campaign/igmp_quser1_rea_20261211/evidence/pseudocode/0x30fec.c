// rea decompile_all
// name: FUN_00030fec
// address: 0x30fec
// body: available
// range: 0x302f0-0x30363 inclusive
// range: 0x30fec-0x31083 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_00030fec(uint param_1,undefined4 param_2,uint param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  uint uVar2;
  undefined4 local_1020;
  undefined4 local_101c;
  int local_1018;
  undefined1 local_1010 [4072];
  uint local_28;
  uint local_24;
  uint local_20;
  uint local_1c;
  
  puVar1 = DAT_0005b6c0;
  uVar2 = (uint)*(byte *)(param_1 + 0x110);
  if (uVar2 != 0) {
    return;
  }
  local_28 = param_1;
  local_24 = param_2;
  local_20 = param_3;
  local_1c = param_4;
  FUN_00029dd8(DAT_0005b6c0);
  FUN_00029564(*puVar1,0x1a);
  FUN_0002ac94(puVar1 + 1);
  puVar1[1] = FUN_0004e48c;
  puVar1[2] = param_1;
  local_28 = uVar2;
  local_24 = uVar2;
  FUN_0001a1f0(puVar1 + 3);
  puVar1[3] = FUN_00030368;
  puVar1[4] = param_1;
  local_20 = uVar2;
  local_1c = uVar2;
  FUN_0001a1f0(&local_20);
  FUN_0002ac94(&local_28);
  puVar1 = DAT_0005b6c0;
  *(undefined1 *)(param_1 + 0x110) = 1;
  FUN_00029590(&local_1020);
  memset(local_1010,0,0x20);
  local_101c = 0x3010056;
  local_1010[0] = 7;
  local_1018 = puVar1[0xc] + 1;
  local_1020 = 0x20;
  if (local_1018 == 0) {
    local_1018 = 1;
  }
  puVar1[0xc] = local_1018;
  puVar1[0xe] = local_1018;
  nv::Netlink::send((nlmsghdr *)*puVar1);
  return;
}

