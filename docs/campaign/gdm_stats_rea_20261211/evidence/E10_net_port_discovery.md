# E10 官方 net 如何把接口归入 switch / 取得 port 身份（REA 语料, net sha256 fc7ab1e5…）
# 语料: work/pseudocode_user/nova__bin__net/functions/

## 10.1 FUN_00041dd0 @0x41dd0 —— 每接口初始化：0x89f0/0x89f1 私有 ioctl
  460	  }
  461	  FUN_0002af38(param_1 + 0x80,pcVar6);
  462	  *(int *)(param_1 + 0x94) = *(int *)(param_1 + 0x98);
  463	  FUN_0003d420(param_1);
  464	  if (param_1[0xd4] != (code)0x0) {
  465	    param_1[0xd5] = (code)0x0;
  466	    string::string((string *)&local_1c8,(char *)(*(int *)(param_1 + 0x10) + 0xc));
  467	    FUN_00029dd4(&local_180,&local_1c8,0x89f0);
  468	    *(code **)(param_1 + 0xd8) = local_180;
  469	    string::freeptr();
  470	    if (*(int *)(param_1 + 0xd8) == -1) {
  471	      param_1[0xd4] = (code)0x0;
  472	    }
  473	    else {
  474	      string::string((string *)&local_1c8,(char *)(*(int *)(param_1 + 0x10) + 0xc));
  475	      FUN_00029dd4(&local_180,&local_1c8,0x89f1);
  476	      *(code **)(param_1 + 0xdc) = local_180;
  477	      string::freeptr();
  478	      if (param_1[0xd4] != (code)0x0) {
  479	        *(uint *)(param_1 + 0x20) = *(uint *)(param_1 + 0x20) | 0x800000;
  480	        if ((*(int *)(param_1 + 0xd8) - 4U < 10) &&
  481	           ((0x25fU >> (*(int *)(param_1 + 0xd8) - 4U & 0xff) & 1) != 0)) {
  482	          param_1[0xd5] = (code)0x1;
  483	        }
  484	      }
  485	    }
  486	  }
  487	  iVar16 = *(int *)(param_1 + 0x10);
  488	  iVar2 = *(int *)(iVar16 + 0x40);
  489	  if (iVar2 != 0) {
  490	    *(int *)(param_1 + 0xfc) = iVar2;

## 10.2 FUN_00063410 @0x63410 —— 非 switch 名接口：0x89f1 取 switch 索引，0x89f0 取 switch 类型/variant
   60	          string::freeptr();
   61	          FUN_00021838(local_80 + (0x6c - local_7c));
   62	          *(SecObject **)(((int)local_80 - local_7c) + 0x74) = local_78;
   63	          iVar3 = FUN_00061214((int)local_80 - local_7c,uVar2 & 0xffff);
   64	          if (iVar3 != 0) {
   65	            FUN_00061214((int)local_80 - local_7c,uVar2 >> 0x10);
   66	          }
   67	          if (*(int *)(local_80 + (0x108 - local_7c)) == *(int *)(local_80 + (0x10c - local_7c))) {
   68	            FUN_00049804(local_80 + (0x108 - local_7c),*(int *)(local_80 + (0x74 - local_7c)) << 1);
   69	          }
   70	          SVar9 = (SecObject)(*(byte *)(uVar15 + 0x2c) & 1);
   71	          if (local_80[0x68 - local_7c] != SVar9) {
   72	            local_80[0x68 - local_7c] = SVar9;
   73	            FUN_0005ea54(param_1);
   74	          }
   75	        }
   76	        tree_iterator_base::incr();
   77	      }
   78	    }
   79	    else if (uVar11 < 5) {
   80	      if (uVar11 == 1) {
   81	        local_90 = uVar2;
   82	        local_8c = uVar2;
   83	        string::string((string *)&local_78,__s1);
   84	        local_a4 = nv::ifreqDataIoctl((string *)&local_78,&local_90,0x89f1);
   85	        string::freeptr();
   86	        uVar11 = local_90;
   87	        if (local_a4 != 0) {
   88	          local_88 = *(SecObject **)(param_1 + 0xf4);
   89	          local_84 = 0xc;
   90	          while (local_88 != param_1 + 0xf0) {
   91	            if (uVar11 == *(uint *)(local_88 + (4 - local_84))) {
   92	              local_a4 = 0;
   93	              goto LAB_00063534;
   94	            }
   95	            tree_iterator_base::incr();
   96	          }
   97	          pvVar4 = malloc(0x6ac);
   98	          FUN_00061270();
   99	          *(uint *)((int)pvVar4 + 4) = uVar11;
  100	          nv::ASecMap::add(param_1,SUB41(pvVar4,0));
  101	          local_84 = 0xc;
  102	          local_88 = (SecObject *)((int)pvVar4 + 0xc);
  103	LAB_00063534:
  104	          getBoardName();
  105	          iVar3 = FUN_0004fc88(&local_78,&DAT_0018b160);
  106	          if (iVar3 == -1) {
  107	            bVar16 = false;
  108	          }
  109	          else {
  110	            iVar3 = FUN_0004fc88(&local_78,&LAB_001884ee);
  111	            if (iVar3 == -1) {
  112	              bVar16 = true;
  113	            }
  114	            else {
  115	              bVar16 = false;
  116	            }
  117	          }
  118	          string::freeptr();
  119	          if (bVar16) {
  120	            if (uVar11 == 0) {
  121	              iVar3 = FUN_0002a1fc(local_88 + (0x30 - local_84),"switch1");
  122	              if (iVar3 != 0) {
  123	                string::clear();
  124	              }
  125	              uVar2 = 1;
  126	            }
  127	            else {
  128	              if (uVar11 != 1) goto LAB_0006357c;
  129	              iVar3 = FUN_0002a1fc(local_88 + (0x30 - local_84),"switch2");
  130	              if (iVar3 != 0) {
  131	                string::clear();
  132	              }
  133	            }
  134	          }
  135	          else {
  136	LAB_0006357c:
  137	            uVar2 = uVar11;
  138	          }
  139	          snprintf((char *)&local_78,0x50,"switch%u",uVar2 + 1);
  140	          string::assign((char *)(local_88 + (0x34 - local_84)));
  141	          if (**(int **)(local_88 + (0x30 - local_84)) == 0) {
  142	            string::assign((char *)(local_88 + (0x30 - local_84)));
  143	            FUN_000505f4(param_1,(int)local_88 - local_84,1);
  144	          }
  145	          iVar3 = (int)local_88 - local_84;
  146	          string::string(asStack_94,__s1);
  147	          FUN_00029dd4(&local_80,asStack_94,0x89f0);
  148	          FUN_00063290(iVar3,local_80);
  149	          string::freeptr();
  150	          string::string((string *)&local_80,"SWITCHES: ");
  151	          poVar5 = (ostream *)FUN_000200ac(cout,&local_80);
  152	          poVar5 = (ostream *)operator<<(poVar5,"add ");
  153	          poVar5 = (ostream *)operator<<(poVar5,__s1);
  154	          poVar5 = (ostream *)operator<<(poVar5," id:");
  155	          poVar5 = (ostream *)operator<<(poVar5,uVar11);
  156	          poVar5 = (ostream *)operator<<(poVar5," type:");
  157	          poVar5 = (ostream *)operator<<(poVar5,*(uint *)(local_88 + (0x1c - local_84)));
  158	          endl(poVar5);
  159	          string::freeptr();
  160	          string::string((string *)&local_80,__s1);
  161	          FUN_00029dd4(&local_a0,&local_80,0x89fa);
  162	          local_90 = local_a0;
  163	          local_8c = uStack_9c;
  164	          string::freeptr();
  165	          iVar3 = (int)local_88 - local_84;
  166	          *(uint *)(iVar3 + 0x78) = uVar2 + 0x1000000;
  167	          *(uint *)(iVar3 + 0x74) = local_90;
  168	          iVar3 = FUN_00061214(iVar3,local_8c & 0xffff);
  169	          if (iVar3 != 0) {
  170	            FUN_00061214((int)local_88 - local_84,local_8c._2_2_);
  171	          }
  172	          if (*(int *)(local_88 + (0x108 - local_84)) == *(int *)(local_88 + (0x10c - local_84))) {
  173	            FUN_00049804(local_88 + (0x108 - local_84),*(int *)(local_88 + (0x74 - local_84)) << 1);
  174	          }
  175	          if (local_a4 != 0) {
  176	            iVar10 = (int)local_88 - local_84;
  177	            iVar3 = FUN_000481e0(iVar10 + 0x28,5);
  178	            if (iVar3 != 0) {
  179	              *(undefined2 *)(iVar10 + 0x54) = 0x101;
  180	              FUN_000505f4(param_1,iVar10,1);

## 10.3 FUN_00063410 —— 'switch' 名接口：0x89fa 取端口/能力字段
   46	  
   47	  uVar15 = param_2[2];
   48	  __s1 = (char *)(uVar15 + 0xc);
   49	  uVar2 = memcmp(__s1,"switch",6);
   50	  if (uVar2 == 0) {
   51	    uVar11 = *param_2;
   52	    if (uVar11 == 4) {
   53	      local_80 = *(SecObject **)(param_1 + 0xf4);
   54	      local_7c = 0xc;
   55	      while (local_80 != param_1 + 0xf0) {
   56	        if (uVar15 == *(uint *)(local_80 + (100 - local_7c))) {
   57	          string::string((string *)&local_88,__s1);
   58	          FUN_00029dd4(&local_78,&local_88,0x89fa);
   59	          uVar2 = local_74;
   60	          string::freeptr();
   61	          FUN_00021838(local_80 + (0x6c - local_7c));
   62	          *(SecObject **)(((int)local_80 - local_7c) + 0x74) = local_78;
  245	      }
  246	    }
  247	  }
  248	  iVar3 = memcmp(__s1,&DAT_00190888,3);
  249	  if (iVar3 == 0) {
  250	    uVar2 = *param_2;
  251	    if (uVar2 == 4) {
  252	      if (*(int *)(param_1 + 0x100) == 0) {
  253	        FUN_00067714(*(undefined4 *)(DAT_001d369c + 0x6c8));
  254	        FUN_0006fd8c(*(undefined4 *)(DAT_001d369c + 0x6d4));
  255	        return;
  256	      }
  257	    }
  258	    else if (uVar2 < 5) {
  259	      if (uVar2 == 1) {
  260	        string::string((string *)&local_80,__s1);
  261	        FUN_00029dd4(&local_78,&local_80,0x89f1);
  262	        pSVar13 = local_78;
  263	        string::freeptr();
  264	        if ((pSVar13 != (SecObject *)0xffffffff) &&
  265	           (iVar3 = FUN_0002b06c(param_1,pSVar13), iVar3 != 0)) {
  266	          string::string((string *)&local_80,__s1);
  267	          FUN_00029dd4(&local_78,&local_80,0x89fa);
  268	          pSVar13 = local_78;
  269	          string::freeptr();
  270	          if (*(undefined4 **)(uVar15 + 0x48) != (undefined4 *)0x0) {
  271	            pSVar14 = (SecObject *)**(undefined4 **)(uVar15 + 0x48);
  272	            pSVar8 = (SecObject *)(iVar3 + 0x80);
  273	            pSVar12 = (SecObject *)(*(uint *)(iVar3 + 0x80) & 0xfffffffc);
  274	            pSVar6 = pSVar8;
  275	            while (pSVar12 != (SecObject *)0x0) {
  276	              pSVar17 = pSVar12 + 4;
  277	              pSVar1 = pSVar12;
  278	              if (*(SecObject **)(pSVar12 + *(int *)(iVar3 + 0x90)) < pSVar14) {
  279	                pSVar1 = pSVar6;
  280	                pSVar17 = pSVar12 + 8;
  281	              }
  282	              pSVar6 = pSVar1;
  283	              pSVar12 = *(SecObject **)pSVar17;
  284	            }
  285	            local_88 = pSVar14;
  286	            if ((pSVar8 == pSVar6) || (pSVar14 < *(SecObject **)(pSVar6 + *(int *)(iVar3 + 0x90))))
  287	            {
  288	              local_74 = 0;
  289	              local_80 = pSVar8;
  290	              local_78 = pSVar14;
  291	              pSVar6 = (SecObject *)
  292	                       tree_base::insert_unique(iVar3 + 0x7c,pSVar8,&local_78,FUN_0005e3c8);
  293	            }
  294	            *(uint *)(pSVar6 + 0x10) = uVar15;
  295	            local_78 = pSVar13;
  296	            puVar7 = (undefined4 *)FUN_00034e0c(iVar3 + 0x98,&local_78);
  297	            *puVar7 = pSVar14;
  298	            puVar7 = (undefined4 *)FUN_00034e0c(iVar3 + 0xb4,&local_88);
  299	            *puVar7 = pSVar13;
  300	LAB_00063bcc:
  301	            FUN_0005ea54(param_1);
  302	            return;
  303	          }
  304	        }
  305	      }
  306	      else if (uVar2 == 2) {
  307	        string::string((string *)&local_80,__s1);
  308	        FUN_00029dd4(&local_78,&local_80,0x89f1);
  309	        pSVar13 = local_78;
  310	        string::freeptr();
  311	        if ((pSVar13 != (SecObject *)0xffffffff) &&
  312	           (iVar3 = FUN_0002b06c(param_1,pSVar13), iVar3 != 0)) {
  313	          string::string((string *)&local_80,__s1);
  314	          FUN_00029dd4(&local_78,&local_80,0x89fa);
  315	          pSVar13 = local_78;
  316	          string::freeptr();
  317	          if (*(undefined4 **)(uVar15 + 0x48) != (undefined4 *)0x0) {
  318	            local_78 = (SecObject *)**(undefined4 **)(uVar15 + 0x48);
  319	            tree_base::erase((void *)(iVar3 + 0x7c),(_func_void_tree_node_base_ptr *)&local_78);
  320	            local_78 = (SecObject *)**(undefined4 **)(uVar15 + 0x48);

## 10.4 私有 ioctl 包装：0x89f8/0x89f9 都以接口名字符串定位 netdev
    1	// rea decompile_all
    2	// name: FUN_00060384
    3	// address: 0x60384
    4	// body: available
    5	// range: 0x60384-0x603d3 inclusive
    6	// non_contiguous: false
    7	// provider: Ghidra 12.2 (ghidra)
    8	// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
    9	// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
   10	// pseudocode: provider-specific; not original source
   11	
   12	
   13	undefined4 FUN_00060384(int param_1,undefined4 param_2)
   14	
   15	{
   16	  string asStack_14 [4];
   17	  undefined4 local_10 [2];
   18	  
   19	  string::string(asStack_14,(char *)(*(int *)(param_1 + 100) + 0xc));
   20	  FUN_00029d90(local_10,asStack_14,0x89f8,param_2,0);
   21	  string::freeptr();
   22	  return local_10[0];
   23	}
   24	
    1	// rea decompile_all
    2	// name: FUN_000603d4
    3	// address: 0x603d4
    4	// body: available
    5	// range: 0x603d4-0x60417 inclusive
    6	// non_contiguous: false
    7	// provider: Ghidra 12.2 (ghidra)
    8	// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
    9	// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
   10	// pseudocode: provider-specific; not original source
   11	
   12	
   13	void FUN_000603d4(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)
   14	
   15	{
   16	  undefined4 uStack_1c;
   17	  undefined4 local_18;
   18	  undefined4 uStack_14;
   19	  
   20	  local_18 = 1;
   21	  uStack_1c = param_2;
   22	  uStack_14 = param_4;
   23	  string::string((string *)&uStack_1c,(char *)(*(int *)(param_1 + 100) + 0xc));
   24	  nv::ifreqDataIoctl((string *)&uStack_1c,&local_18,0x89f9);
   25	  string::freeptr();
   26	  return;
   27	}
   28	

## 10.5 结论
 - net **不**按固定 0..N 端口表迭代；它按接口逐个询问内核（0x89f0/0x89f1/0x89fa）来发现 switch 成员关系与身份。
 - 内核只要让某个 netdev 正确回答这些 ioctl，net 就会把它纳入 switch 对象并参与后续统计/寄存器访问。
 - 未定位到 net 的统计填充函数（语料边界；见报告 R-10 挂账）。
