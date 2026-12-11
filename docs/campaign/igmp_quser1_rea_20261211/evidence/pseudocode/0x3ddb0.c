// rea decompile_all
// name: FUN_0003ddb0
// address: 0x3ddb0
// body: available
// range: 0x3ddb0-0x3ddf7 inclusive
// range: 0x3ddfc-0x3eb17 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0003eae0 */
/* WARNING: Restarted to delay deadcode elimination for space: register */

message * FUN_0003ddb0(message *param_1,vector *param_2,undefined4 param_3,uint param_4)

{
  bool bVar1;
  message *pmVar2;
  void *pvVar3;
  message *this;
  undefined4 uVar4;
  int iVar5;
  int *piVar6;
  ostream *poVar7;
  int iVar8;
  uint uVar9;
  undefined4 uVar10;
  vector *pvVar11;
  undefined4 *puVar12;
  vector *pvVar13;
  vector *pvVar14;
  void *pvVar15;
  vector *pvVar16;
  message amStack_138 [4];
  vector *local_134;
  int local_130;
  vector *local_12c;
  int local_128;
  undefined4 uStack_124;
  undefined4 uStack_120;
  vector *local_11c;
  vector *local_118;
  int local_10c;
  vector *local_108;
  int iStack_104;
  undefined4 uStack_100;
  undefined4 uStack_fc;
  int local_f8;
  
  if (param_4 < 0x1000a) {
    if (0x10000 < param_4) {
      switch(param_4) {
      case 0x10001:
        uVar9 = nv::message::get<nv::u32_id>(param_3,0xfe0001);
        pvVar11 = (vector *)(*(uint *)(param_2 + 0xac) & 0xfffffffc);
        pvVar13 = param_2 + 0xac;
        while (pvVar14 = pvVar13, pvVar13 = pvVar11, pvVar13 != (vector *)0x0) {
          pvVar11 = *(vector **)(pvVar13 + 4);
          if (*(uint *)(pvVar13 + *(int *)(param_2 + 0xbc)) < uVar9) {
            pvVar11 = *(vector **)(pvVar13 + 8);
            pvVar13 = pvVar14;
          }
        }
        if ((param_2 + 0xac != pvVar14) && (*(uint *)(pvVar14 + *(int *)(param_2 + 0xbc)) <= uVar9))
        {
          iVar8 = *(int *)(pvVar14 + 0x10);
          pmVar2 = (message *)&local_134;
          nv::message::message(pmVar2);
          if (*(char *)(iVar8 + 0x1c) == '\0') {
            nv::message::insert<nv::u32_id>(pmVar2,200,4);
          }
          else {
            FUN_0001f5b8(iVar8,0,&local_134);
            if (*(char *)(iVar8 + 0x32) != '\0') {
              pmVar2 = (message *)FUN_0002c060(iVar8 + 0xc,0);
              nv::message::insert<nv::bool_id>(pmVar2,0xd5,pmVar2);
              FUN_0002b2f0(&local_12c,*(undefined4 *)(iVar8 + 0x10));
              FUN_0004a7a0(&local_12c,0x76,&local_11c,0);
              string::freeptr();
              if (local_10c == 0) {
                nv::message::insert<nv::u32_id>(pmVar2,0xd6,0);
              }
              else {
                pmVar2 = (message *)FUN_0002979c(DAT_0005b5f4);
                if (pmVar2 != (message *)0x0) {
                  nv::message::insert<nv::u32_id>(pmVar2,0xd6,*(undefined4 *)pmVar2);
                  nv::message::insert<nv::be32_id>(pmVar2,0xd7,local_11c);
                }
              }
              if (*(char *)(DAT_0005b5c8 + 0xfc) != '\0') {
                if (local_f8 == 0) {
                  nv::message::insert<nv::u32_id>(pmVar2,0xd8);
                }
                else {
                  pmVar2 = (message *)FUN_0002979c(DAT_0005b5f4,local_f8);
                  if (pmVar2 != (message *)0x0) {
                    nv::message::insert<nv::u32_id>(pmVar2,0xd8,*(undefined4 *)pmVar2);
                    local_12c = local_108;
                    local_128 = iStack_104;
                    uStack_124 = uStack_100;
                    uStack_120 = uStack_fc;
                    nv::message::insert<nv::addr6_id>(pmVar2,0xd9,&local_12c);
                  }
                }
              }
            }
            if (*(int *)(iVar8 + 8) != 0) {
              FUN_0004d178(iVar8,&local_134);
            }
            if (*(int *)(iVar8 + 0xfc) != -1) {
              string::string((string *)&local_11c,"connecting");
              if ((*(int *)(iVar8 + 0x13c) == 0) || (*(int *)(*(int *)(iVar8 + 0x13c) + 0xe4) != 2))
              {
                if (*(int *)(iVar8 + 0x228) == 2) {
                  FUN_0001ba94(&local_11c,iVar8 + 0x140);
                }
              }
              else {
                string::assign((char *)&local_11c);
                nv::message::insert<nv::u32_id>
                          (&local_11c,0xdd,*(byte *)(*(int *)(iVar8 + 0x13c) + 0xee) ^ 1);
              }
              pmVar2 = (message *)&local_11c;
              nv::message::insert<nv::string_id>(pmVar2,0xdc,pmVar2);
              string::freeptr();
            }
          }
          nv::message::insert<nv::u32_id>(pmVar2,0xfe0001,*(undefined4 *)(pvVar14 + 0xc));
          nv::message::insert<nv::u32_id>(pmVar2,0x10001,0xc);
          nv::message::message(param_1,(message *)&local_134);
          pmVar2 = (message *)&local_134;
          goto LAB_0003deec;
        }
        break;
      case 0x10002:
        uVar9 = nv::message::get<nv::u32_id>(param_3,0xfe0001);
        pvVar13 = (vector *)(*(uint *)(param_2 + 0xac) & 0xfffffffc);
        pvVar11 = param_2 + 0xac;
        while (pvVar13 != (vector *)0x0) {
          pvVar16 = pvVar13 + 4;
          pvVar14 = pvVar13;
          if (*(uint *)(pvVar13 + *(int *)(param_2 + 0xbc)) < uVar9) {
            pvVar14 = pvVar11;
            pvVar16 = pvVar13 + 8;
          }
          pvVar11 = pvVar14;
          pvVar13 = *(vector **)pvVar16;
        }
        if ((param_2 + 0xac != pvVar11) && (*(uint *)(pvVar11 + *(int *)(param_2 + 0xbc)) <= uVar9))
        {
          iVar8 = *(int *)(pvVar11 + 0x10);
          if (*(char *)(iVar8 + 0x1c) != '\0') {
            FUN_0002b6f0(iVar8 + 0xc,*(undefined4 *)(iVar8 + 0x20));
          }
LAB_0003e120:
          nv::message::message(param_1);
          return param_1;
        }
        break;
      default:
        goto switchD_0003ddf4_caseD_10003;
      case 0x10007:
        uVar9 = nv::message::get<nv::u32_id>(param_3,0xfe0001);
        pvVar11 = (vector *)(*(uint *)(param_2 + 0xac) & 0xfffffffc);
        pvVar13 = param_2 + 0xac;
        while (pvVar14 = pvVar13, pvVar13 = pvVar11, pvVar13 != (vector *)0x0) {
          pvVar11 = *(vector **)(pvVar13 + 4);
          if (*(uint *)(pvVar13 + *(int *)(param_2 + 0xbc)) < uVar9) {
            pvVar11 = *(vector **)(pvVar13 + 8);
            pvVar13 = pvVar14;
          }
        }
        if ((param_2 + 0xac != pvVar14) && (*(uint *)(pvVar14 + *(int *)(param_2 + 0xbc)) <= uVar9))
        {
          iVar5 = *(int *)(pvVar14 + 0x10);
          local_12c = *(vector **)(pvVar14 + 0xc);
          FUN_000186e0(&local_11c,DAT_0005b5f4 + 0xfc,&local_12c);
          FUN_000316f4(iVar5);
          FUN_000315bc(DAT_0005b5f4,*(int *)(pvVar14 + 0xc));
          iVar8 = FUN_000215d0(DAT_0005b5f4,**(undefined4 **)(iVar5 + 4));
          if (iVar8 != 0) {
            *(uint *)(iVar8 + 0x10) = *(uint *)(iVar8 + 0x10) | 0x80;
            FUN_0004a5dc(DAT_0005b5fc);
          }
          uVar10 = *(undefined4 *)(iVar5 + 0x28);
          FUN_0002b2f0(&local_11c,iVar5);
          local_12c = local_11c + 4;
          local_128 = *(int *)local_11c;
          FUN_0003965c(param_2,iVar5,uVar10);
          string::freeptr();
          local_11c = pvVar14;
          tree_base::erase(param_2 + 0xa8,pvVar14,&LAB_000375e0);
          if ((*(int *)(param_2 + 0xa8) == 0) && (param_2[0xd0] != (vector)0x0)) {
            poVar7 = (ostream *)operator<<((ostream *)cout,"BridgeHandler::dontwatchDevices");
            endl(poVar7);
            FUN_0003845c(param_2 + 0xd4,0);
            FUN_00021d24(&local_11c,0x84,1);
            nv::message::message((message *)&local_134);
            nv::Handler::unsubscribe(param_2,(uint)&local_11c,(message *)0xfe000b);
            nv::message::~message((message *)&local_134);
            FUN_0001a500(&local_11c);
            FUN_00021d24(&local_11c,0x18,1);
            nv::message::message((message *)&local_134);
            nv::Handler::unsubscribe(param_2,(uint)&local_11c,(message *)0xfe000b);
            nv::message::~message((message *)&local_134);
            FUN_0001a500(&local_11c);
            pvVar11 = DAT_0005b5f4;
            if ((*(int *)(DAT_0005b5f4 + 0x124) == 0) ||
               (iVar8 = *(int *)(DAT_0005b5f4 + 0x124) + -1, *(int *)(DAT_0005b5f4 + 0x124) = iVar8,
               iVar8 == 0)) {
              nv::AsyncReget::stop();
              nv::message::message((message *)&local_134);
              FUN_00021d68(&local_11c,0);
              nv::Handler::unsubscribe
                        (pvVar11,(uint)&local_11c,(message *)&Elf32_Ehdr_00010000.e_ident_class);
              FUN_0001a500(&local_11c);
              FUN_00021d68(&local_11c,0);
              nv::Handler::unsubscribe
                        (pvVar11,(uint)&local_11c,(message *)(Elf32_Ehdr_00010000.e_ident_pad + 4));
              FUN_0001a500(&local_11c);
              FUN_00021d68(&local_11c,0);
              nv::Handler::unsubscribe
                        (pvVar11,(uint)&local_11c,(message *)(Elf32_Ehdr_00010000.e_ident_pad + 1));
              FUN_0001a500(&local_11c);
              FUN_00021d68(&local_11c,0);
              nv::Handler::unsubscribe
                        (pvVar11,(uint)&local_11c,
                         (message *)(Elf32_Ehdr_00010000.e_ident_magic_str + 2));
              FUN_0001a500(&local_11c);
              while (*(int *)(pvVar11 + 0xa8) != 0) {
                pvVar13 = *(vector **)(pvVar11 + 0xb0);
                if (*(int *)(*(int *)(pvVar13 + 0x10) + 0x48) != 0) {
                  poVar7 = (ostream *)
                           operator<<((ostream *)cout,
                                      "PortDevHandler::dontwatchDevices BUG has info!!!");
                  endl(poVar7);
                }
                pvVar15 = *(void **)(pvVar13 + 0x10);
                if (pvVar15 != (void *)0x0) {
                  FUN_000241a0(pvVar15);
                  free(pvVar15);
                }
                local_11c = pvVar13;
                tree_base::erase(pvVar11 + 0xa8,pvVar13,&LAB_000200f8);
              }
              tree_base::clear((_func_void_tree_node_base_ptr *)(pvVar11 + 0xe0));
              uVar9 = nv::getLooper();
              nv::Looper::setupLeave(uVar9);
              nv::message::~message((message *)&local_134);
            }
            param_2[0xd0] = (vector)0x0;
          }
          goto LAB_0003e120;
        }
        break;
      case 0x10008:
        uVar9 = nv::message::get<nv::u32_id>(param_3,0xfe0001);
        pvVar13 = (vector *)(*(uint *)(param_2 + 0xac) & 0xfffffffc);
        pvVar11 = param_2 + 0xac;
        while (pvVar13 != (vector *)0x0) {
          pvVar16 = pvVar13 + 4;
          pvVar14 = pvVar13;
          if (*(uint *)(pvVar13 + *(int *)(param_2 + 0xbc)) < uVar9) {
            pvVar14 = pvVar11;
            pvVar16 = pvVar13 + 8;
          }
          pvVar11 = pvVar14;
          pvVar13 = *(vector **)pvVar16;
        }
        if ((param_2 + 0xac == pvVar11) || (uVar9 < *(uint *)(pvVar11 + *(int *)(param_2 + 0xbc))))
        {
          uVar10 = nv::message::get<nv::u32_id>(param_3,100);
          uVar4 = nv::message::get<nv::u32_id>(param_3,0xfe0001);
          local_11c = (vector *)&DAT_00053903;
          local_118 = (vector *)0x0;
          iVar8 = FUN_0003a28c(uVar4,uVar10,&DAT_00053903,0);
          nv::message::get<nv::string_id>
                    ((string *)&local_11c,param_3,0x10006,*(int *)(iVar8 + 4) + 0x38);
          string::operator=((string *)(*(int *)(iVar8 + 4) + 0x38),(string *)&local_11c);
          string::freeptr();
          FUN_00034744((string *)&local_11c);
          FUN_00034a9c(amStack_138,iVar8,param_3,(string *)&local_11c);
          iVar5 = nv::isError(amStack_138,(uint *)0x0,(string *)0x0);
          if (iVar5 == 0) {
            *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + 1;
            local_12c = (vector *)**(undefined4 **)(iVar8 + 4);
            piVar6 = (int *)FUN_0003a5a0(param_2 + 0xa8,&local_12c);
            *piVar6 = iVar8;
            FUN_000339b8(iVar8,(string *)&local_11c,0);
            FUN_0003b148(param_2);
            FUN_00021880(DAT_0005b660,**(undefined4 **)(iVar8 + 4));
            *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + -1;
            FUN_00036ee0(&local_12c,iVar8);
            nv::message::insert<nv::u32_id>(&local_12c,0xfe0001,**(undefined4 **)(iVar8 + 4));
            nv::message::insert<nv::u32_id>(&local_12c,0x10001,0xc);
            nv::message::message(param_1,(message *)&local_12c);
            nv::message::~message((message *)&local_12c);
          }
          else {
            FUN_0002b2f0(&local_12c,iVar8);
            local_134 = local_12c + 4;
            local_130 = *(int *)local_12c;
            FUN_0003965c(param_2,iVar8,uVar10);
            string::freeptr();
            nv::message::message(param_1,amStack_138);
          }
          nv::message::~message(amStack_138);
          goto LAB_0003e2a8;
        }
        uVar10 = 0xfe0007;
        goto LAB_0003e664;
      case 0x10009:
        uVar9 = nv::message::get<nv::u32_id>(param_3,0xfe0001);
        pvVar11 = (vector *)(*(uint *)(param_2 + 0xac) & 0xfffffffc);
        pvVar13 = param_2 + 0xac;
        while (pvVar14 = pvVar13, pvVar13 = pvVar11, pvVar13 != (vector *)0x0) {
          pvVar11 = *(vector **)(pvVar13 + 4);
          if (*(uint *)(pvVar13 + *(int *)(param_2 + 0xbc)) < uVar9) {
            pvVar11 = *(vector **)(pvVar13 + 8);
            pvVar13 = pvVar14;
          }
        }
        pmVar2 = (message *)&local_11c;
        if ((param_2 + 0xac != pvVar14) && (*(uint *)(pvVar14 + *(int *)(param_2 + 0xbc)) <= uVar9))
        {
          pvVar15 = *(void **)(pvVar14 + 0x10);
          iVar8 = nv::message::get<nv::u32_id>(param_3,100,0);
          bVar1 = nv::message::has<nv::u32_id>(param_3,100);
          if ((bVar1) && (iVar8 != *(int *)((int)pvVar15 + 0x28))) {
            pvVar3 = malloc(0x248);
            FUN_00034920(pvVar3,*(undefined4 *)((int)pvVar15 + 4));
            if (iVar8 == 3) {
              AMap::add((Object *)pmVar2,SUB41(DAT_0005b650,0));
            }
            FUN_0001e858((int)pvVar3 + 0x1c,(int)pvVar15 + 0x1c);
            FUN_00034744(pmVar2);
            FUN_00034a9c(amStack_138,pvVar3,param_3,pmVar2);
            local_128 = nv::isError(amStack_138,(uint *)0x0,(string *)0x0);
            if (local_128 == 0) {
              local_134 = *(vector **)(pvVar14 + 0xc);
              FUN_000186e0(&local_12c,DAT_0005b5f4 + 0xfc,&local_134);
              FUN_000316f4(pvVar15);
              FUN_000315bc(DAT_0005b5f4,*(undefined4 *)(pvVar14 + 0xc));
              local_12c = (vector *)&DAT_00053903;
              FUN_0003965c(param_2,pvVar15,*(undefined4 *)((int)pvVar15 + 0x28));
              puVar12 = *(undefined4 **)((int)pvVar3 + 4);
              puVar12[0x12] = pvVar3;
              local_12c = (vector *)*puVar12;
              puVar12 = (undefined4 *)FUN_0003a5a0(param_2 + 0xa8,&local_12c);
              pvVar11 = DAT_0005b5f4;
              *puVar12 = pvVar3;
              *(int *)(pvVar11 + 0x118) = *(int *)(pvVar11 + 0x118) + 1;
              FUN_000339b8(pvVar3,pmVar2,0);
              FUN_00021880(DAT_0005b660,**(undefined4 **)((int)pvVar3 + 4));
              this = amStack_138;
              *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + -1;
              nv::message::~message(this);
              FUN_00031698(pmVar2);
              pvVar15 = pvVar3;
LAB_0003e448:
              FUN_00036ee0(pmVar2,pvVar15);
              nv::message::insert<nv::u32_id>(this,0xfe0001,*(undefined4 *)(pvVar14 + 0xc));
              nv::message::insert<nv::u32_id>(this,0x10001,0xc);
              nv::message::message(param_1,pmVar2);
LAB_0003deec:
              nv::message::~message(pmVar2);
              return param_1;
            }
            if (iVar8 == 3) {
              FUN_00017f4c(DAT_0005b650,*(undefined4 *)((int)pvVar3 + 0x178));
              *(undefined4 *)((int)pvVar3 + 0x178) = 0;
            }
            FUN_0003448c(pvVar3);
            nv::message::message(param_1,amStack_138);
            pmVar2 = amStack_138;
          }
          else {
            FUN_00034744(pmVar2);
            FUN_00034a9c(&local_134,pvVar15,param_3,pmVar2);
            iVar8 = nv::isError((message *)&local_134,(uint *)0x0,(string *)0x0);
            if (iVar8 == 0) {
              *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + 1;
              nv::message::get<nv::string_id>
                        (&local_12c,param_3,0x10006,*(int *)((int)pvVar15 + 4) + 0x38);
              string::operator=((string *)(*(int *)((int)pvVar15 + 4) + 0x38),(string *)&local_12c);
              string::freeptr();
              FUN_000339b8(pvVar15,pmVar2,0);
              this = (message *)&local_134;
              *(int *)(DAT_0005b5f4 + 0x118) = *(int *)(DAT_0005b5f4 + 0x118) + -1;
              nv::message::~message(this);
              FUN_00031698(pmVar2);
              goto LAB_0003e448;
            }
            nv::message::message(param_1,(message *)&local_134);
            pmVar2 = (message *)&local_134;
          }
          nv::message::~message(pmVar2);
LAB_0003e2a8:
          FUN_00031698(&local_11c);
          return param_1;
        }
      }
      uVar10 = 0xfe0004;
      goto LAB_0003e664;
    }
  }
  else if (param_4 == 0xfe000b) {
    nv::message::get<nv::u32_array_id>(&local_12c,param_3,0xff0002);
    FUN_00021d24(&local_11c,0x18,1);
    iVar8 = FUN_00022588(&local_12c,&local_11c);
    FUN_0001a500(&local_11c);
    FUN_0001a500(&local_12c);
    if (iVar8 == 0) {
      nv::message::get<nv::u32_array_id>(&local_12c,param_3,0xff0002);
      FUN_00021d24(&local_11c,0x84,1);
      iVar8 = FUN_00022588(&local_12c,&local_11c);
      FUN_0001a500(&local_11c);
      FUN_0001a500(&local_12c);
      if ((iVar8 != 0) &&
         (uVar9 = nv::message::size<nv::message_array_id>(&local_12c,0xfe0002), uVar9 != 0)) {
        nv::message::get<nv::message_array_id>(&local_11c,param_3,0xfe0002);
        nv::message::message((message *)&local_12c,(flat_message *)local_11c);
        FUN_00037ff4(param_2,&local_12c);
        goto LAB_0003ea7c;
      }
    }
    else {
      uVar9 = nv::message::size<nv::message_array_id>(&local_12c,0xfe0002);
      if (uVar9 != 0) {
        nv::message::get<nv::message_array_id>(&local_11c,param_3,0xfe0002);
        nv::message::message((message *)&local_12c,(flat_message *)local_11c);
        FUN_000380bc(param_2,&local_12c);
LAB_0003ea7c:
        nv::message::~message((message *)&local_12c);
        FUN_00023f18(&local_11c);
      }
    }
  }
switchD_0003ddf4_caseD_10003:
  uVar10 = 0xfe0003;
LAB_0003e664:
  local_118 = (vector *)0x0;
  local_11c = local_118;
  nv::errorMsg(param_1,uVar10,0,0);
  return param_1;
}

