// rea decompile_all
// name: switch_ioctl_89fe
// address: 0x1894c
// body: available
// range: 0x1894c-0x18a57 inclusive
// range: 0x18ab0-0x18c17 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 5a8093a8075596b0f4069a6ceaf2125ed4f9657a7bccbdbf255153b43c8786a2
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Relocatable MIPS ELF: Ghidra assigns each allocated section an analysis address and applies the object's relocations there. Returned addresses are analysis coordinates, not the addresses a kernel or linker would choose at load time.; Undefined symbols (for example kernel exports used by a module) are placed in Ghidra's EXTERNAL block; their definitions are outside this artifact. inspect_native_load_image reports each relocation with Ghidra's status; HI16 entries report PARTIAL because Ghidra applies them together with their paired LO16.; Soft-float o32: Ghidra's MIPS32 compiler specifications model hard-float o32 only. After analysis REA installs a program-specific `__rea_soft_float` prototype, derived from the default o32 model without its floating-point registers and rules, and assigns it to every function, external function and function-pointer definition whose declared types use float or double, so those values keep their types and use integer registers and stack slots.; Soft-float prototype outcome: 0 functions and 0 function-pointer definitions use __rea_soft_float.; Ghidra analysis was seeded before auto-analysis from /home/free/xg-040g-md/fwdfast_rea/work/mt7621_ref/rea/seeds/switch_mmips.tsv (sha256 df741dbca76ff35a23b84bb487a6dd71f80a8650a5eb1332e532df1c4369de7e: 15 function, 0 code, 0 label entries). Seeded functions, code and names are caller assertions, not Ghidra discoveries.; Seed outcome: 15 functions created, 0 already present, 0 failed; 0 code seeds decoded, 0 failed; 0 labels applied, 0 failed; 0 seeds outside initialized memory.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


undefined4 switch_ioctl_89fe(void)

{
  code *pcVar1;
  undefined4 uVar2;
  uint uVar3;
  undefined4 *__s;
  size_t sVar4;
  int iVar5;
  int unaff_s0;
  uint uVar6;
  uint uVar7;
  int unaff_s2;
  int unaff_gp;
  undefined8 uVar8;
  undefined4 uStack00000018;
  undefined4 in_stack_0000001c;
  undefined1 uStack000000d8;
  undefined1 uStack000000e1;
  undefined4 uStack000000e4;
  uint in_stack_000000e8;
  uint in_stack_000000f0;
  
  switch(uStack000000e4) {
  case 0:
    iVar5 = *(int *)(unaff_s0 + (in_stack_000000e8 >> 0x10 & 0xff) * 4 + 0xa34);
    if (iVar5 == 0) {
      return 0xffffffea;
    }
    if (*(int *)(*(int *)(*(int *)(iVar5 + 0x684) + 0x6c) + 0xdc) == 0) {
      return 0xffffffea;
    }
    __s = &uStack00000018;
    if (((*(int *)(unaff_s2 + 0x10) + 0x10U | *(int *)(unaff_s2 + 0x10) + 8U) &
        *(uint *)(unaff_gp + 0x14)) == 0) {
      sVar4 = 8;
      uVar8 = __copy_user(&uStack00000018);
      iVar5 = (int)((ulonglong)uVar8 >> 0x20);
      if (sVar4 == 0) {
        uVar2 = (**(code **)(*(int *)(*(int *)(iVar5 + 0x684) + 0x6c) + 0xdc))
                          (iVar5,in_stack_000000e8 >> 0x18,in_stack_000000e8 & 0xffff,uStack00000018
                          );
        return uVar2;
      }
      __s = (undefined4 *)(((int)uVar8 - sVar4) + 8);
    }
    else {
      sVar4 = 8;
    }
    memset(__s,0,sVar4);
    return 0xffffffea;
  default:
    goto LAB_0001880c;
  case 2:
    if (((in_stack_000000e8 + 4 | in_stack_000000e8) & *(uint *)(unaff_gp + 0x14)) != 0) {
      memset(&uStack00000018,0,4);
      return 0xffffffea;
    }
    sVar4 = 4;
    iVar5 = __copy_user(&uStack00000018);
    if (sVar4 != 0) {
      memset((void *)((iVar5 - sVar4) + 4),0,sVar4);
      return 0xffffffea;
    }
    *(undefined4 *)(unaff_s0 + 0x3368) = uStack00000018;
    pcVar1 = *(code **)(*(int *)(unaff_s0 + 0x5cc) + 0x5c);
    if (pcVar1 == (code *)0x0) break;
    (*pcVar1)(unaff_s0 + 0x560,unaff_s0 + 0x3368);
    uVar3 = *(uint *)(unaff_s2 + 0x10);
    goto LAB_00018a5c;
  case 4:
  case 5:
    iVar5 = *(int *)(unaff_s0 + 0x5cc);
    if (*(int *)(iVar5 + 0x6c) != 0) {
      uVar3 = (in_stack_000000e8 & 0xffffff) >> 0xc;
      uVar7 = in_stack_000000e8 & 0xfff;
      if (uVar7 <= uVar3) {
        uVar6 = in_stack_000000e8 >> 0x18;
        if (uStack000000e4 == 4) {
          while( true ) {
            in_stack_000000f0 = uVar6;
            (**(code **)(iVar5 + 0x6c))(unaff_s0 + 0x560,0,uVar7);
            if (uVar3 == uVar7) break;
            iVar5 = *(int *)(unaff_s0 + 0x5cc);
            uVar7 = uVar7 + 1 & 0xffff;
            uVar6 = in_stack_000000f0;
          }
        }
        else {
          while( true ) {
            (**(code **)(iVar5 + 0x70))(unaff_s0 + 0x560,0,uVar7);
            if (uVar3 == uVar7) break;
            iVar5 = *(int *)(unaff_s0 + 0x5cc);
            uVar7 = uVar7 + 1 & 0xffff;
          }
        }
      }
    }
    break;
  case 7:
    pcVar1 = *(code **)(*(int *)(unaff_s0 + 0x5cc) + 0x78);
    if (pcVar1 != (code *)0x0) {
      uVar3 = (in_stack_000000e8 & 0xffffff) >> 0xc;
      uVar6 = in_stack_000000e8 & 0xfff;
      uVar7 = in_stack_000000e8 >> 0x18;
      if (uVar6 <= uVar3) {
        while( true ) {
          in_stack_000000f0 = uVar7;
          (*pcVar1)(unaff_s0 + 0x560,uVar7,uVar6);
          if (uVar6 == uVar3) break;
          uVar6 = uVar6 + 1 & 0xffff;
          pcVar1 = *(code **)(*(int *)(unaff_s0 + 0x5cc) + 0x78);
          uVar7 = in_stack_000000f0;
        }
      }
    }
    break;
  case 9:
    pcVar1 = *(code **)(*(int *)(unaff_s0 + 0x5cc) + 0x60);
    if (pcVar1 != (code *)0x0) {
      (*pcVar1)(unaff_s0 + 0x560,in_stack_000000e8);
    }
    break;
  case 0xb:
    if (*(int *)(*(int *)(unaff_s0 + 0x5cc) + 0x98) != 0) {
      sVar4 = 9;
      if (((*(int *)(unaff_s2 + 0x10) + 0x11U | *(int *)(unaff_s2 + 0x10) + 8U) &
          *(uint *)(unaff_gp + 0x14)) != 0) {
        memset(&uStack000000d8,0,9);
        return 0xffffffea;
      }
      __copy_user();
      if (sVar4 != 0) {
        memset(&uStack000000e1 + -sVar4,0,sVar4);
        return 0xffffffea;
      }
      mutex_lock(unaff_s0 + 0x3388);
      (**(code **)(*(int *)(unaff_s0 + 0x5cc) + 0x98))
                (unaff_s0 + 0x560,&uStack000000d8,&uStack00000018);
      mutex_unlock(unaff_s0 + 0x3388);
      uVar3 = *(int *)(unaff_s2 + 0x10) + 8;
      iVar5 = 0x18;
      if (((*(int *)(unaff_s2 + 0x10) + 0x20U | uVar3) & *(uint *)(unaff_gp + 0x14)) != 0) {
        return 0xffffffea;
      }
      __copy_user(uVar3,&uStack00000018);
      if (iVar5 != 0) {
        return 0xffffffea;
      }
    }
  }
  uVar3 = *(uint *)(unaff_s2 + 0x10);
LAB_00018a5c:
  iVar5 = 8;
  if (((uVar3 + 8 | uVar3) & *(uint *)(unaff_gp + 0x14)) == 0) {
    __copy_user(uVar3,&uStack000000e4);
    uVar2 = 0xffffffea;
    if (iVar5 == 0) {
      uVar2 = 0;
    }
    return uVar2;
  }
LAB_0001880c:
  return 0xffffffea;
}

