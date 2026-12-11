# E11 更正：net 的 0x3080/0x3088-0x309c 序列是 S17 ACL/队列表访问，不是端口 MIB
# 语料: 0x6de58.c / 0x6de90.c / 0x6ea3c.c / 0x71f04.c

## 11.1 FUN_0006de58 @0x6de58（写 0x3080 + 轮询 0x4000000 完成位）
    1	// rea decompile_all
    2	// name: FUN_0006de58
    3	// address: 0x6de58
    4	// body: available
    5	// range: 0x6de58-0x6de8f inclusive
    6	// non_contiguous: false
    7	// provider: Ghidra 12.2 (ghidra)
    8	// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
    9	// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
   10	// pseudocode: provider-specific; not original source
   11	
   12	
   13	undefined4 FUN_0006de58(int *param_1,undefined4 param_2,int param_3,int param_4,uint param_5)
   14	
   15	{
   16	  uint uVar1;
   17	  ostream *poVar2;
   18	  char *pcVar3;
   19	  int iVar4;
   20	  undefined4 uStack_14;
   21	  
   22	  FUN_000603d4(param_2,0x3080,param_5 | param_3 << 0x1b | param_4 << 0x14 | 0x80000000);
   23	  iVar4 = 0;
   24	  uStack_14 = param_2;
   25	  do {
   26	    uVar1 = FUN_00060384(param_2,0x3080);
   27	    if (-1 < (int)uVar1) {
   28	      if ((uVar1 & 0x4000000) == 0) {
   29	        return 1;
   30	      }
   31	      (**(code **)(*param_1 + 0x108))(&uStack_14,param_1);
   32	      poVar2 = (ostream *)FUN_000200ac(cout,&uStack_14);
   33	      pcVar3 = "op failed";
   34	      goto LAB_0006de30;
   35	    }
   36	    iVar4 = iVar4 + 1;
   37	  } while (iVar4 != 1000);
   38	  (**(code **)(*param_1 + 0x108))(&uStack_14,param_1);
   39	  poVar2 = (ostream *)FUN_000200ac(cout,&uStack_14);
   40	  pcVar3 = "op timeout";
   41	LAB_0006de30:
   42	  poVar2 = (ostream *)operator<<(poVar2,pcVar3);
   43	  endl(poVar2);
   44	  string::freeptr();
   45	  return 0;
   46	}
   47	

## 11.2 FUN_0006de90 @0x6de90（先写 0x3088..0x309c 六个参数，再写 0x3080）
    1	// rea decompile_all
    2	// name: FUN_0006de90
    3	// address: 0x6de90
    4	// body: available
    5	// range: 0x6dda8-0x6de4b inclusive
    6	// range: 0x6de90-0x6df3f inclusive
    7	// non_contiguous: true
    8	// provider: Ghidra 12.2 (ghidra)
    9	// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
   10	// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
   11	// pseudocode: provider-specific; not original source
   12	
   13	
   14	undefined4
   15	FUN_0006de90(int *param_1,undefined4 param_2,int param_3,int param_4,int param_5,undefined4 *param_6
   16	            )
   17	
   18	{
   19	  uint uVar1;
   20	  ostream *poVar2;
   21	  char *pcVar3;
   22	  int iVar4;
   23	  undefined1 auStack_a0 [128];
   24	  
   25	  FUN_000603d4(param_2,0x3088,*param_6);
   26	  FUN_000603d4(param_2,0x308c,param_6[1]);
   27	  FUN_000603d4(param_2,0x3090,param_6[2]);
   28	  FUN_000603d4(param_2,0x3094,param_6[3]);
   29	  FUN_000603d4(param_2,0x3098,param_6[4]);
   30	  FUN_000603d4(param_2,0x309c,param_6[5]);
   31	  FUN_000603d4(param_2,0x3080,
   32	               param_3 + param_4 * 0x80 | param_5 << 0x14 | (uint)(param_5 == 0) << 0x10 |
   33	               0x80000000);
   34	  iVar4 = 0;
   35	  do {
   36	    uVar1 = FUN_00060384(param_2,0x3080);
   37	    if (-1 < (int)uVar1) {
   38	      if ((uVar1 & 0x4000000) == 0) {
   39	        return 1;
   40	      }
   41	      (**(code **)(*param_1 + 0x108))(auStack_a0 + 0x8c,param_1);
   42	      poVar2 = (ostream *)FUN_000200ac(cout,auStack_a0 + 0x8c);
   43	      pcVar3 = "op failed";
   44	      goto LAB_0006de30;
   45	    }
   46	    iVar4 = iVar4 + 1;
   47	  } while (iVar4 != 1000);
   48	  (**(code **)(*param_1 + 0x108))(auStack_a0 + 0x8c,param_1);
   49	  poVar2 = (ostream *)FUN_000200ac(cout,auStack_a0 + 0x8c);
   50	  pcVar3 = "op timeout";
   51	LAB_0006de30:
   52	  poVar2 = (ostream *)operator<<(poVar2,pcVar3);
   53	  endl(poVar2);
   54	  string::freeptr();
   55	  return 0;
   56	}
   57	

## 11.3 调用者 FUN_0006ea3c：打印 'rule:'/'mask:'/'acco:'（ACL 表遍历）
   20	  undefined4 uVar5;
   21	  undefined4 uVar6;
   22	  uint uVar7;
   23	  uint uVar8;
   24	  undefined4 uStack_20;
   25	  undefined4 uStack_1c;
   26	  
   27	  uStack_20 = param_3;
   28	  uStack_1c = param_4;
   29	  iVar1 = FUN_00062aa4(*(undefined4 *)(DAT_001d369c + 0x6b8),param_4,DAT_001d369c,param_4,param_1,
   30	                       param_2);
   31	  if (iVar1 != 0) {
   32	    uVar7 = 0x1ff;
   33	    (**(code **)(*param_1 + 0x108))(&uStack_1c,param_1);
   34	    poVar2 = (ostream *)FUN_000200ac(cout,&uStack_1c);
   35	    poVar2 = (ostream *)operator<<(poVar2,"dump");
   36	    endl(poVar2);
   37	    string::freeptr();
   38	    uVar8 = 0xffffffff;
   39	    while( true ) {
   40	      iVar3 = FUN_0006de58(param_1,iVar1,3,0,uVar7);
   41	      if (((iVar3 == 0) || (uVar4 = FUN_00060384(iVar1,0x3080), (uVar4 & 0x10000) == 0)) ||
   42	         (uVar7 = uVar4 & 0x3ff, (int)uVar7 <= (int)uVar8)) break;
   43	      poVar2 = (ostream *)operator<<((ostream *)cout,"   ");
   44	      poVar2 = (ostream *)operator<<(poVar2,uVar7);
   45	      endl(poVar2);
   46	      if ((uVar4 & 0x380) == 0) {
   47	        uVar5 = operator<<((ostream *)cout,"ext ctrl:");
   48	        uVar6 = FUN_00060384(iVar1,(uVar7 + 0xc80) * 4);
   49	        s((char *)&uStack_20,&DAT_0018b901,uVar6);
   50	        poVar2 = (ostream *)FUN_000200ac(uVar5,&uStack_20);
   51	        uVar5 = operator<<(poVar2,", mdst:");
   52	        uVar6 = FUN_00060384(iVar1,(uVar7 + 0x2a000) * 0x10);
   53	        s((char *)&uStack_1c,&DAT_0018b901,uVar6);
   54	        poVar2 = (ostream *)FUN_000200ac(uVar5,&uStack_1c);
   55	        endl(poVar2);
   56	        string::freeptr();
   57	        string::freeptr();
   58	      }
   59	      iVar3 = FUN_0006de58(param_1,iVar1,2,0,uVar7);
   60	      if (iVar3 == 0) break;
   61	      uVar5 = operator<<((ostream *)cout,"rule: ");
   62	      FUN_0006e9d8(&uStack_1c,param_1,iVar1);
   63	      poVar2 = (ostream *)FUN_000200ac(uVar5,&uStack_1c);
   64	      endl(poVar2);
   65	      string::freeptr();
   66	      iVar3 = FUN_0006de58(param_1,iVar1,2,1,uVar7);
   67	      if (iVar3 == 0) break;
   68	      uVar5 = operator<<((ostream *)cout,"mask: ");
   69	      FUN_0006e9d8(&uStack_1c,param_1,iVar1);
   70	      poVar2 = (ostream *)FUN_000200ac(uVar5,&uStack_1c);
   71	      endl(poVar2);
   72	      string::freeptr();
   73	      iVar3 = FUN_0006de58(param_1,iVar1,2,2,uVar7);
   74	      if (iVar3 == 0) break;
   75	      uVar5 = operator<<((ostream *)cout,"acco: ");
   76	      FUN_0006e9d8(&uStack_1c,param_1,iVar1);
   77	      poVar2 = (ostream *)FUN_000200ac(uVar5,&uStack_1c);
   78	      endl(poVar2);
   79	      string::freeptr();
   80	      uVar8 = uVar7;
   81	    }
   82	    (**(code **)(*param_1 + 0x108))(&uStack_1c,param_1);
   83	    poVar2 = (ostream *)FUN_000200ac(cout,&uStack_1c);
   84	    poVar2 = (ostream *)operator<<(poVar2,"dump done");
   85	    endl(poVar2);

## 11.4 调用者 FUN_00071f04：'loaded %u rules' + 写 0x3064=0xf / 0x3060=0x3c（ACL 控制）
   20	  uint uVar5;
   21	  uint uVar6;
   22	  undefined4 *puVar7;
   23	  int iVar8;
   24	  int local_40;
   25	  int local_3c;
   26	  
   27	  iVar4 = DAT_001d369c;
   28	  iVar1 = FUN_00062aa4(*(undefined4 *)(DAT_001d369c + 0x6b8),param_4);
   29	  if ((iVar1 != 0) && (*(int *)(iVar1 + 0x1c) != 9)) {
   30	    iVar4 = *(int *)(iVar4 + 0x6d4);
   31	    tree_base::clear((_func_void_tree_node_base_ptr *)(iVar4 + 0x15ec));
   32	    tree_base::clear((_func_void_tree_node_base_ptr *)(iVar4 + 0x1608));
   33	    local_40 = *(int *)(iVar4 + 0x15d4);
   34	    local_3c = 0xc;
   35	    while (iVar4 + 0x15d0 != local_40) {
   36	      iVar8 = local_40 - local_3c;
   37	      FUN_00082598(iVar8);
   38	      *(undefined4 *)(iVar8 + 0x84) = 0;
   39	      *(undefined4 *)(iVar8 + 0x88) = 0xffffffff;
   40	      *(undefined4 *)(iVar8 + 0x8c) = 0xffffffff;
   41	      tree_iterator_base::incr();
   42	    }
   43	    tree_base::clear((_func_void_tree_node_base_ptr *)(param_1 + 0x4a));
   44	    FUN_000603d4(iVar1,0x3064,0xf);
   45	    FUN_000603d4(iVar1,0x3060,0x3c);
   46	    local_40 = 0;
   47	    local_3c = param_4;
   48	    puVar2 = (undefined4 *)FUN_000777c8(param_1 + 0x43,&local_40);
   49	    uVar5 = 0;
   50	    for (puVar7 = (undefined4 *)*puVar2; puVar2 != puVar7; puVar7 = (undefined4 *)*puVar7) {
   51	      uVar6 = uVar5;
   52	      if (*(char *)((int)puVar7 + -0x11) == '\0') {
   53	        uVar6 = uVar5 + 1;
   54	        FUN_000708d0(param_1,iVar1,puVar7 + -0xc,uVar5);
   55	      }
   56	      uVar5 = uVar6;
   57	    }
   58	    local_40 = 1;
   59	    local_3c = param_4;
   60	    puVar2 = (undefined4 *)FUN_000777c8(param_1 + 0x43,&local_40);
   61	    for (puVar7 = (undefined4 *)*puVar2; puVar2 != puVar7; puVar7 = (undefined4 *)*puVar7) {
   62	      uVar6 = uVar5;
   63	      if (*(char *)((int)puVar7 + -0x11) == '\0') {
   64	        uVar6 = uVar5 + 1;
   65	        FUN_000708d0(param_1,iVar1,puVar7 + -0xc,uVar5);
   66	      }
   67	      uVar5 = uVar6;
   68	    }
   69	    (**(code **)(*param_1 + 0x108))(&local_40,param_1);
   70	    poVar3 = (ostream *)FUN_000200ac(cout,&local_40);
   71	    poVar3 = (ostream *)operator<<(poVar3,"loaded ");
   72	    poVar3 = (ostream *)operator<<(poVar3,uVar5);
   73	    poVar3 = (ostream *)operator<<(poVar3," rules");
   74	    endl(poVar3);
   75	    string::freeptr();
   76	    if (uVar5 < 0x80) {
   77	      memset(&local_40,0,0x18);
   78	      FUN_0006de90(param_1,iVar1,uVar5,0,2,&local_40);
   79	      FUN_0006de90(param_1,iVar1,uVar5,1,2,&local_40);
   80	      FUN_0006de90(param_1,iVar1,uVar5,2,2,&local_40);
   81	      FUN_0006de90(param_1,iVar1,uVar5,3,2,&local_40);
   82	      FUN_0006de58(param_1,iVar1,1,0,uVar5);
   83	      FUN_0006de58(param_1,iVar1,1,0,uVar5 + 0x80);
   84	      FUN_0006de58(param_1,iVar1,1,0,uVar5 + 0x100);
   85	      FUN_0006de58(param_1,iVar1,1,0,uVar5 + 0x180);
   86	    }
   87	  }
   88	  return;
   89	}
   90	

## 11.5 结论与影响
 - 这组寄存器访问实现 ACL 规则装载/导出，不是每端口 MIB 计数器读取。
 - 因此“net 每端口扩展统计经 0x3080/0x3088-0x309c MIB 序列读取”的旧表述不成立（旧报告 §2.2 需要更正）。
 - 不改写结论主线：net 没有任何 SIOCETHTOOL GSTATS 路径（旧报告的 12/12 枚举仍成立），内核私有寄存器通道仍是唯一可能的扩展统计来源；
   但 net 侧具体统计读取点仍未在语料中定位（R-10）。
