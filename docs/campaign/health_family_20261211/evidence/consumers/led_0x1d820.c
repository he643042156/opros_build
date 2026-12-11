// rea decompile_all
// name: FUN_0001d820
// address: 0x1d820
// body: available
// range: 0x1d820-0x1e433 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Ghidra Listing reports a terminal call at 0x1e1c4 to 0x19fc4 FUN_00019fc4 (external=false, thunk=false, hasNoReturn=false); fallthrough is excluded by Ghidra's flow model. The reason for the terminal flow is not established by this observation.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0001d820(Object *param_1)

{
  undefined1 uVar1;
  bool bVar2;
  DIR *__dirp;
  dirent *pdVar3;
  ostream *poVar4;
  undefined4 uVar5;
  int iVar6;
  Object *pOVar7;
  int iVar8;
  undefined1 *puVar9;
  int iVar10;
  uint uVar11;
  void *pvVar12;
  char *pcVar13;
  int iVar14;
  undefined4 *puVar15;
  int iVar16;
  Object *pOVar17;
  int *piVar18;
  undefined4 *puVar19;
  undefined1 *puVar20;
  Object *pOVar21;
  int *piVar22;
  undefined1 auStack_b8 [12];
  undefined1 *local_ac;
  uint local_a8;
  int *local_a4;
  message local_a0 [4];
  Object *local_9c;
  undefined4 local_98;
  Object *local_94;
  Object *local_90;
  Object *local_8c;
  Object *pOStack_88;
  int local_84;
  undefined1 auStack_80 [4];
  undefined1 *local_7c;
  Object *local_68;
  Object *local_64;
  uint local_48;
  
  __dirp = opendir("/sys/class/leds/");
  if (__dirp != (DIR *)0x0) {
    FUN_0001623c(&local_84);
LAB_0001d84c:
    pdVar3 = readdir(__dirp);
    if (pdVar3 != (dirent *)0x0) {
      pOVar17 = (Object *)(pdVar3->d_name + 8);
      local_94 = pOVar17;
      local_68 = pOVar17;
      pOVar7 = (Object *)FUN_00015548(&local_68);
      local_90 = pOVar7;
      iVar10 = __str_find((char *)pOVar17,(uint)pOVar7,"led",0,3);
      if ((((((iVar10 != -1) && (iVar10 = FUN_00015b84(local_94,local_90,"all-leds",8), iVar10 == 0)
             ) && (iVar10 = FUN_00015b84(local_94,local_90,&DAT_00021568,4), iVar10 == 0)) &&
           ((iVar10 = FUN_00015b84(local_94,local_90,":green",6), iVar10 == 0 &&
            (iVar10 = FUN_00015b84(local_94,local_90,&DAT_0002155b,5), iVar10 == 0)))) &&
          ((iVar10 = FUN_00015c4c(local_94,local_90,"system-",7), iVar10 == 0 &&
           ((iVar10 = FUN_00015c4c(local_94,local_90,"group",5), iVar10 == 0 &&
            (pcVar13 = strstr((char *)pOVar17,"usb"), pcVar13 == (char *)0x0)))))) &&
         (pcVar13 = strstr((char *)pOVar17,"power"), pcVar13 == (char *)0x0)) {
        if (**(int **)(param_1 + 0x1a0) == 0) {
          snprintf((char *)&local_68,0x40,"%s%s/trigger","/sys/class/leds/",(char *)pOVar17);
          string::assign((char *)(param_1 + 0x1a0));
        }
        puVar15 = *(undefined4 **)(param_1 + 0x180);
        puVar19 = *(undefined4 **)(param_1 + 0x17c);
        local_8c = local_94;
        pOStack_88 = local_90;
        for (; puVar15 != puVar19; puVar19 = puVar19 + 1) {
          local_68 = (Object *)((undefined4 *)*puVar19 + 1);
          local_64 = *(Object **)*puVar19;
          if ((pOVar7 == local_64) &&
             (iVar10 = FUN_00015b34(&local_68,local_8c,pOStack_88), iVar10 == 0)) goto LAB_0001d84c;
        }
        string::string((string *)&local_68,(char *)pOVar17);
        tree_base::insert_unique(auStack_b8,(_func_tree_node_base_ptr_void_ptr *)&local_84);
        string::freeptr();
      }
      goto LAB_0001d84c;
    }
    closedir(__dirp);
    local_ac = local_7c;
    iVar10 = 0;
    while (puVar9 = local_ac, local_ac != auStack_80) {
      puVar20 = local_ac + 0xc;
      local_a8 = 0;
      string::string((string *)&local_94,"/sys/class/leds/");
      string::append((string *)&local_94);
      FUN_00015d84(&local_8c,&local_94,"/max_brightness");
      ifstream::ifstream((ifstream *)&local_68,(char *)(local_8c + 4),0);
      string::freeptr();
      string::freeptr();
      if ((local_48 & 5) == 0) {
        operator>>((istream *)&local_68,&local_a8);
      }
      ifstream::~ifstream((ifstream *)&local_68);
      string::string((string *)&local_a4);
      string::string((string *)local_a0);
      string::string((string *)&local_94);
      iVar8 = __str_find((char *)(*(uint **)(puVar9 + 0xc) + 1),**(uint **)(puVar9 + 0xc),'~',0);
      if (iVar8 == -1) {
        FUN_00015d2c(local_a0,puVar20);
        FUN_00015d2c(&local_94,puVar20);
        local_9c = local_94 + 4;
        uVar5 = *(undefined4 *)local_94;
        local_98 = uVar5;
        iVar8 = FUN_00015b84(local_9c,uVar5,":rgb",4);
        if (iVar8 != 0) {
          string::resize((uint)&local_94,(char)uVar5 + -4);
        }
      }
      else {
        string::substr((uint)&local_68,(uint)puVar20);
        string::operator=((string *)local_a0,(string *)&local_68);
        string::freeptr();
        iVar8 = 0;
        string::substr((uint)&local_68,(uint)puVar20);
        string::operator=((string *)&local_a4,(string *)&local_68);
        string::freeptr();
      }
      local_68 = *(Object **)(param_1 + 0xb0);
      while (local_68 != param_1 + 0xac) {
        iVar16 = FUN_00015de8(*(int *)(local_68 + 0x10) + 8,local_a0);
        if ((iVar16 != 0) &&
           (iVar16 = FUN_00015de8(*(int *)(local_68 + 0x10) + 0xc,&local_a4), iVar16 != 0)) {
          iVar14 = *(int *)(local_68 + 0x10);
          *(uint *)(iVar14 + 0x10) = local_a8;
          if (*(char *)(iVar14 + 0x14) == '\0') {
            *(undefined1 *)(iVar14 + 0x14) = 1;
            iVar10 = iVar16;
          }
          else {
            iVar16 = 0;
          }
          if (**(int **)(iVar14 + 0x18) == 0) {
            FUN_00015d2c(iVar14 + 0x18,&local_94);
          }
          if (iVar16 == 0) goto LAB_0001de64;
          pcVar13 = "+";
          goto LAB_0001de10;
        }
        tree_iterator_base::incr();
      }
      pOVar7 = malloc(0x1c);
      memset(pOVar7,0,0x1c);
      *(undefined4 *)(pOVar7 + 4) = 0xffffffff;
      *(undefined ***)pOVar7 = &PTR_FUN_000220dc;
      string::string((string *)(pOVar7 + 8));
      string::string((string *)(pOVar7 + 0xc));
      *(undefined4 *)(pOVar7 + 0x10) = 0;
      pOVar7[0x14] = (Object)0x0;
      string::string((string *)(pOVar7 + 0x18));
      *(uint *)(pOVar7 + 0x10) = local_a8;
      local_8c = pOVar7;
      FUN_00015d2c((string *)(pOVar7 + 8),local_a0);
      iVar10 = 1;
      FUN_00015d2c(pOVar7 + 0x18,&local_94);
      FUN_00015d2c(pOVar7 + 0xc,&local_a4);
      pOVar7[0x14] = (Object)0x1;
      AMap::add((Object *)&local_68,SUB41(param_1,0));
      FUN_0001765c(param_1 + 0x1c4,&local_8c);
      pcVar13 = "++";
LAB_0001de10:
      operator<<((ostream *)cout,pcVar13);
      if (*local_a4 != 0) {
        uVar5 = operator<<((ostream *)cout,'(');
        poVar4 = (ostream *)FUN_00015e40(uVar5,&local_a4);
        operator<<(poVar4,')');
      }
      poVar4 = (ostream *)FUN_00015e40(cout,local_a0);
      poVar4 = (ostream *)operator<<(poVar4,"\t");
      poVar4 = (ostream *)operator<<(poVar4,local_a8);
      endl(poVar4);
LAB_0001de64:
      if (iVar8 == 0) {
        string::string((string *)&local_68,(string *)local_a0);
      }
      else {
        string::substr((uint)&local_68,(uint)local_a0);
      }
      FUN_00017b60(param_1 + 0x160,&local_68);
      string::freeptr();
      string::freeptr();
      string::freeptr();
      string::freeptr();
      tree_iterator_base::incr();
    }
    FUN_00017b6c(&local_84);
    if (iVar10 != 0) {
      param_1[0x1cd] = (Object)0x1;
    }
  }
  if (*(int *)(param_1 + 0x160) == 0) {
    if (param_1[0x1cc] == (Object)0x0) {
      param_1[0x1cc] = (Object)0x1;
      if (*(int *)(param_1 + 0x1ec) != 0) {
        local_68 = *(Object **)(param_1 + 0xb0);
        while (param_1 + 0xac != local_68) {
          iVar10 = *(int *)(local_68 + 0x10);
          pOVar7 = (Object *)(*(uint *)(param_1 + 0x1f0) & 0xfffffffc);
          pOVar17 = param_1 + 0x1f0;
          while (pOVar21 = pOVar17, pOVar17 = pOVar7, pOVar17 != (Object *)0x0) {
            iVar8 = FUN_00015da8(pOVar17 + *(int *)(param_1 + 0x200),iVar10 + 8);
            pOVar7 = *(Object **)(pOVar17 + 4);
            if (iVar8 != 0) {
              pOVar7 = *(Object **)(pOVar17 + 8);
              pOVar17 = pOVar21;
            }
          }
          if ((param_1 + 0x1f0 != pOVar21) &&
             (iVar8 = FUN_00015da8(iVar10 + 8,pOVar21 + *(int *)(param_1 + 0x200)), iVar8 == 0)) {
            FUN_00015d2c(iVar10 + 0x18,pOVar21 + 0x10);
            AMap::changed(param_1,SUB41(iVar10,0));
          }
          tree_iterator_base::incr();
        }
      }
      iVar10 = DAT_00025454;
      poVar4 = (ostream *)operator<<((ostream *)cout,"-leds present-");
      endl(poVar4);
      if ((*(int *)(DAT_00025464 + 0x144) == 0) && (*(int *)(iVar10 + 0x150) == 0)) {
        FUN_0001bbd0(iVar10);
        FUN_0001a6e4(DAT_00025454);
      }
      iVar10 = nv::getUptime();
      *(int *)(param_1 + 0x1d0) = iVar10 + 100;
    }
  }
  else {
    poVar4 = (ostream *)operator<<((ostream *)cout,"waiting for leds: ");
    poVar4 = (ostream *)operator<<(poVar4,*(uint *)(param_1 + 0x160));
    uVar5 = operator<<(poVar4," ");
    poVar4 = (ostream *)FUN_00015e40(uVar5,*(int *)(param_1 + 0x168) + 0xc);
    endl(poVar4);
  }
  iVar10 = DAT_00025464;
  if (param_1[0x1cd] == (Object)0x0) {
LAB_0001e198:
    if (*(int *)(param_1 + 0x160) != 0) goto LAB_0001e1b4;
  }
  else {
    if (*(int *)(param_1 + 0x160) != 0) goto LAB_0001e1b4;
    if (*(int *)(DAT_00025454 + 0x150) == 0) {
      param_1[0x1cd] = (Object)0x0;
      FUN_00017e68(iVar10);
      FUN_0001a6e4(DAT_00025454);
      iVar10 = DAT_00025464;
      FUN_0001623c(&local_84);
      string::string((string *)&local_68,"~",1);
      FUN_00015d84(&local_8c,&local_68,"signal");
      string::freeptr();
      piVar22 = *(int **)(iVar10 + 0x1c8);
      for (piVar18 = *(int **)(iVar10 + 0x1c4); piVar22 != piVar18; piVar18 = piVar18 + 1) {
        puVar9 = (undefined1 *)tree_base::find(&local_84);
        if (auStack_80 == puVar9) {
          FUN_00016034(&local_68,*piVar18);
          iVar10 = __str_find((char *)(local_68 + 4),*(uint *)local_68,(char *)(local_8c + 4),0,
                              *(uint *)local_8c);
          string::freeptr();
          if (iVar10 != -1) {
            FUN_00016c60(&local_68,&local_84,*piVar18 + 0xc);
          }
        }
      }
      string::freeptr();
      if (local_84 != 0) {
        poVar4 = (ostream *)operator<<((ostream *)cout,"r5s init");
        endl(poVar4);
        iVar10 = DAT_00025454;
        uVar1 = DAT_000253dc;
        DAT_000253dc = 1;
        FUN_00019274(&local_a8,&local_84,0);
        iVar8 = DAT_00025464;
        bVar2 = nv::message::has<nv::message_array_id>(&local_a8,0xfe0002);
        if (bVar2) {
          nv::message::operator[]<nv::message_array_id>(&local_94,&local_a8,0xfe0002);
          pOVar17 = local_90;
          pOVar7 = local_94;
          nv::message::get<nv::message_array_id>(&local_68,local_94,local_90);
          iVar14 = (int)local_64 - (int)local_68;
          FUN_00017308(&local_68);
          for (iVar16 = 0; iVar14 >> 3 != iVar16; iVar16 = iVar16 + 1) {
            nv::message::get<nv::message_array_id>(&local_68,pOVar7,pOVar17);
            FUN_00017b38(&local_8c,local_68 + iVar16 * 8);
            FUN_00017308(&local_68);
            nv::message::message(local_a0,(flat_message *)&local_8c);
            FUN_00017130(&local_8c);
            iVar6 = nv::message::get<nv::u32_id>(local_a0,0x10001);
            if (iVar6 == 0x23) {
              nv::message::get<nv::string_id>(&local_68,local_a0,0x10005);
              nv::message::get<nv::string_id>(&local_8c,local_a0,0x10006);
              uVar5 = nv::message::get<nv::u32_id>(local_a0,0xfe0001);
              FUN_00016da0(iVar8,&local_68,&local_8c,uVar5);
              string::freeptr();
              string::freeptr();
            }
            nv::message::~message(local_a0);
          }
        }
        piVar18 = (int *)(DAT_00025464 + 0x1ac);
        local_a4 = *(int **)(DAT_00025464 + 0x1b0);
        while (piVar22 = local_a4, piVar18 != local_a4) {
          local_68 = *(Object **)(iVar10 + 0xb0);
          while (local_68 != (Object *)(iVar10 + 0xac)) {
            if (*(int *)(*(int *)(local_68 + 0x10) + 0x14) == piVar22[3]) goto LAB_0001e420;
            tree_iterator_base::incr();
          }
          string::string((string *)local_a0,(string *)(piVar22 + 4));
          string::push_back((char)local_a0);
          iVar8 = DAT_00025464;
          FUN_00015d84(&local_94,local_a0,"signal");
          FUN_00016be4(&local_68,local_94 + 4,&DAT_00020e52);
          FUN_0001773c(&local_8c,iVar8,&local_68);
          FUN_00017b6c(&local_68);
          string::freeptr();
          if (local_8c == pOStack_88) {
            uVar5 = operator<<((ostream *)cout,"skipping ");
            poVar4 = (ostream *)FUN_00015e40(uVar5,piVar22 + 4);
            endl(poVar4);
          }
          else {
            uVar5 = operator<<((ostream *)cout,"new R5S for ");
            poVar4 = (ostream *)FUN_00015e40(uVar5,piVar22 + 4);
            endl(poVar4);
            pvVar12 = malloc(0x38);
            memset(pvVar12,0,0x38);
            FUN_0001b1d0(pvVar12);
            FUN_0001bb3c((int)pvVar12 + 0x2c,&local_8c);
            *(undefined4 *)((int)pvVar12 + 0xc) = 5;
            *(int *)((int)pvVar12 + 0x14) = piVar22[3];
            FUN_0001a254(pvVar12);
            bVar2 = SUB41(iVar10,0);
            AMap::add((Object *)&local_68,bVar2);
            pvVar12 = malloc(0x38);
            memset(pvVar12,0,0x38);
            FUN_0001b1d0(pvVar12);
            iVar8 = DAT_00025464;
            FUN_00015d84(&local_94,local_a0,"tx-led");
            FUN_00017d10(&local_68,iVar8,&local_94);
            FUN_0001726c((int)pvVar12 + 0x2c,&local_68);
            FUN_000171e4(&local_68);
            string::freeptr();
            *(undefined4 *)((int)pvVar12 + 0xc) = 3;
            *(int *)((int)pvVar12 + 0x14) = piVar22[3];
            FUN_0001a254(pvVar12);
            AMap::add((Object *)&local_68,bVar2);
            pvVar12 = malloc(0x38);
            memset(pvVar12,0,0x38);
            FUN_0001b1d0(pvVar12);
            iVar8 = DAT_00025464;
            FUN_00015d84(&local_94,local_a0,"rx-led");
            FUN_00017d10(&local_68,iVar8,&local_94);
            FUN_0001726c((int)pvVar12 + 0x2c,&local_68);
            FUN_000171e4(&local_68);
            string::freeptr();
            *(undefined4 *)((int)pvVar12 + 0xc) = 2;
            *(int *)((int)pvVar12 + 0x14) = piVar22[3];
            FUN_0001a254(pvVar12);
            AMap::add((Object *)&local_68,bVar2);
          }
          FUN_000171e4(&local_8c);
          string::freeptr();
LAB_0001e420:
          tree_iterator_base::incr();
        }
        FUN_000164d0(iVar10);
        FUN_0001d0a4(iVar10);
        DAT_000253dc = uVar1;
        nv::message::~message((message *)&local_a8);
        *(undefined4 *)(param_1 + 0x1d0) = 0;
      }
      FUN_00017b6c(&local_84);
      goto LAB_0001e198;
    }
  }
  uVar11 = nv::getUptime();
  if (*(uint *)(param_1 + 0x1d0) <= uVar11) {
    return;
  }
LAB_0001e1b4:
  FUN_00019fc4(param_1 + 0x1e0,100);
  return;
}

