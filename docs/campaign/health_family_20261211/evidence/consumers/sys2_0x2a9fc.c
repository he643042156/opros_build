// rea decompile_all
// name: FUN_0002a9fc
// address: 0x2a9fc
// body: available
// range: 0x2a9fc-0x2b38f inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra request terminates its ephemeral database and discards session annotations. The selected target remains open; the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Known provider defect ghidra-9996 (jump-table-flow-references-omitted): Ghidra 12.2 can omit jump-table flow references and emit incorrect decompiler output for clang -O0 x86-64 switches whose case labels start above zero. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/9996 is closed by c93917a622211349998f641de54cfdbe0e0e5bee, milestone 12.2.1, which is not yet released. This limitation is recorded for parsed 12.2 releases whose patch is below 12.2.1, including a zero patch and a suffix, and clears on 12.2.1. REA's verified switch lane compiles with -O2 and does not cover this shape.; Known provider defect ghidra-10154 (jump-table-unrecovered-function-truncated): Ghidra 12.2 leaves an aarch64 switch unrecovered when it is a byte-offset bounded by and-0xff. The function body stops at the indirect branch. Upstream issue https://github.com/NationalSecurityAgency/ghidra/issues/10154 is open and names a Swift -O swift-enum switch; it has no fix commit and no milestone. REA reproduced the unrecovered jump table on the exact 12.2 build with an AArch64 ELF object of that instruction shape. A compare-bounded byte table still recovers. This record stays on every admitted build until a release is known to clear it.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


void FUN_0002a9fc(int param_1,int param_2)

{
  int iVar1;
  ostream *poVar2;
  undefined4 uVar3;
  FILE *__stream;
  size_t sVar4;
  int *piVar5;
  size_t sVar6;
  int iVar7;
  char *pcVar8;
  int iVar9;
  uint uVar10;
  size_t sVar11;
  size_t sVar12;
  dirent *__ptr;
  bool bVar13;
  undefined1 auStack_240 [4];
  uint local_23c;
  uint local_238;
  undefined1 *local_234;
  undefined1 *local_230;
  int local_22c;
  dirent **local_224;
  int local_220;
  undefined4 *local_21c;
  undefined4 *local_218;
  undefined4 *local_214;
  undefined4 local_210;
  undefined4 *local_20c;
  undefined4 local_208;
  char *local_204;
  undefined4 local_200;
  char *local_1fc;
  undefined4 local_1f8;
  char *local_1f4;
  char local_1f0 [4];
  ushort local_1ec;
  undefined1 local_1ea;
  char *local_1e8 [16];
  int local_1a8;
  int local_1a4;
  char acStack_128 [260];
  
  sprintf(acStack_128,"/sys/class/hwmon/hwmon%d/",param_2);
  local_22c = scandir(acStack_128,&local_224,(__selector *)0x0,(__cmp *)&LAB_00024488);
  if (local_22c < 0) {
    return;
  }
  local_230 = auStack_240;
  string::string((string *)&local_214);
  string::string((string *)&local_20c);
  sprintf((char *)&local_1a8,"%s/%s",acStack_128,"name");
  string::string((string *)local_1e8,(char *)&local_1a8);
  local_204 = local_1e8[0] + 4;
  local_200 = *(undefined4 *)local_1e8[0];
  iVar1 = FUN_0001bbc8(local_204,local_200);
  string::freeptr();
  if ((iVar1 == 0) || (iVar1 = FUN_00025fb8(&local_1a8,local_1e8,0x20), iVar1 < 1)) {
LAB_0002abc4:
    sprintf((char *)&local_1a8,"%s/%s",acStack_128,"name");
    string::string((string *)local_1e8,(char *)&local_1a8);
    local_1fc = local_1e8[0] + 4;
    local_1f8 = *(undefined4 *)local_1e8[0];
    iVar1 = FUN_0001bbc8(local_1fc,local_1f8);
    string::freeptr();
    if ((iVar1 == 0) || (iVar1 = FUN_00025fb8(&local_1a8,local_1e8,0x40), iVar1 < 1))
    goto LAB_0002ab88;
    local_1f4 = (char *)0x5f6e6166;
    local_1f0[0] = 'i';
    local_1f0[1] = '2';
    local_1f0[2] = 'c';
    local_1f0[3] = '_';
    local_1ec = 0x6272;
    local_1ea = 0;
    iVar1 = strncmp((char *)local_1e8,(char *)&local_1f4,10);
    if (iVar1 != 0) goto LAB_0002ab88;
    string::assign((char *)&local_214);
    sVar11 = 0x7000;
    string::assign((char *)&local_20c);
  }
  else {
    local_1f4 = (char *)0x386d7473;
    local_1f0[0] = '-';
    local_1f0[1] = 'f';
    local_1f0[2] = 'a';
    local_1f0[3] = 'n';
    local_1ec = local_1ec & 0xff00;
    iVar1 = strncmp((char *)local_1e8,(char *)&local_1f4,8);
    if (iVar1 != 0) goto LAB_0002abc4;
    sVar11 = 0x1800;
    string::assign((char *)&local_214);
    string::assign((char *)&local_20c);
  }
  poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
  uVar3 = operator<<(poVar2,": controller found in ");
  string::string((string *)&local_1a8,acStack_128);
  poVar2 = (ostream *)FUN_0001b844(uVar3,&local_1a8);
  endl(poVar2);
  string::freeptr();
  local_234 = auStack_240 + -sVar11;
  __stream = fopen((char *)(local_214 + 1),"r");
  if (__stream == (FILE *)0x0) {
    poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
    uVar3 = operator<<(poVar2,": read from ");
    poVar2 = (ostream *)FUN_0001b844(uVar3,&local_214);
    pcVar8 = " failed";
LAB_0002ab80:
    poVar2 = (ostream *)operator<<(poVar2,pcVar8);
  }
  else {
    sVar4 = fread(auStack_240 + -sVar11,1,sVar11,__stream);
    fclose(__stream);
    bVar13 = sVar11 == sVar4;
    sVar6 = sVar11 - sVar4;
    if ((int)sVar11 > (int)sVar4) {
      bVar13 = sVar4 == 0;
      sVar6 = sVar4;
    }
    if (bVar13 || (int)sVar6 < 0 != ((int)sVar11 <= (int)sVar4 && SBORROW4(sVar11,sVar4))) {
      poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
      poVar2 = (ostream *)operator<<(poVar2,": invalid upgrade file size: ");
    }
    else {
      sprintf((char *)&local_1a8,"%s/%s",acStack_128,"upgrade");
      string::string((string *)local_1e8,(char *)&local_1a8);
      local_1f4 = local_1e8[0] + 4;
      local_1f0 = *(char (*) [4])local_1e8[0];
      iVar1 = FUN_0001bbc8(local_1f4,local_1f0);
      string::freeptr();
      if (iVar1 == 0) {
        poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
        uVar3 = operator<<(poVar2,": \"upgrade\" file not found in ");
        string::string((string *)local_1e8,acStack_128);
        poVar2 = (ostream *)FUN_0001b844(uVar3,local_1e8);
        endl(poVar2);
        string::freeptr();
        goto LAB_0002ab88;
      }
      iVar1 = 5;
      local_238 = sVar11 / 0x1024;
      sVar11 = sVar4;
      sVar4 = 0;
      do {
        sVar6 = open((char *)&local_1a8,1);
        if ((int)sVar6 < 0) {
          poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
          poVar2 = (ostream *)operator<<(poVar2,": failed to open \"upgrade\" file;");
          endl(poVar2);
          sleep(1);
          sVar4 = sVar6;
        }
        else {
          sVar12 = 0;
          uVar10 = local_238;
          for (; sVar11 != sVar12; sVar11 = sVar11 - sVar4) {
            if (uVar10 == 0) goto LAB_0002ad8c;
            local_23c = uVar10;
            sVar4 = write(sVar6,local_234 + sVar12,sVar11);
            if ((int)sVar4 < 0) {
              piVar5 = __errno_location();
              iVar7 = *piVar5;
              poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
              poVar2 = (ostream *)operator<<(poVar2,": fw write error, rc==");
              poVar2 = (ostream *)operator<<(poVar2,-iVar7);
              endl(poVar2);
              sVar4 = -iVar7;
              goto LAB_0002ad8c;
            }
            sVar12 = sVar12 + sVar4;
            uVar10 = local_23c - 1;
          }
          sVar4 = sVar11;
LAB_0002ad8c:
          close(sVar6);
        }
        if (sVar4 == sVar11 || sVar4 == 0xffffffe4) {
          if (sVar4 == sVar11) {
            poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
            pcVar8 = ": fw upgrade OK;";
            goto LAB_0002ab80;
          }
          break;
        }
        iVar1 = iVar1 + -1;
      } while (iVar1 != 0);
      poVar2 = (ostream *)FUN_0001ba5c(&local_20c);
      poVar2 = (ostream *)operator<<(poVar2,": fw upgrade error, rc==");
    }
    poVar2 = (ostream *)operator<<(poVar2,sVar4);
  }
  endl(poVar2);
LAB_0002ab88:
  iVar1 = 0;
  string::freeptr();
  string::freeptr();
  do {
    if (iVar1 == local_22c) {
      free(local_224);
      return;
    }
    __ptr = local_224[iVar1];
    pcVar8 = __ptr->d_name + 8;
    iVar7 = sscanf(pcVar8,"fan%d",&local_220);
    if (iVar7 == 1) {
      if (-1 < local_220) {
        iVar7 = FUN_00026e20("smart-psu",param_2,local_220,"fan");
        if (iVar7 == 0) {
          iVar7 = param_1 + 0x68;
          goto LAB_0002af30;
        }
        iVar7 = *(int *)(param_1 + 0xb8);
        for (iVar9 = 0; iVar9 != *(int *)(param_1 + 0xbc) - iVar7 >> 3; iVar9 = iVar9 + 1) {
          if ((*(int *)(iVar7 + 4 + iVar9 * 8) == local_220) &&
             (param_2 == *(int *)(iVar7 + iVar9 * 8))) goto LAB_0002aef8;
        }
        local_1a4 = local_220;
        local_1a8 = param_2;
        FUN_00027070(param_1 + 0xb8,&local_1a8);
      }
      goto LAB_0002aef8;
    }
    iVar7 = strcmp(pcVar8,"fan_state");
    if (iVar7 == 0) {
      iVar7 = param_1 + 0x80;
      goto LAB_0002af30;
    }
    iVar7 = sscanf(pcVar8,"in%d",&local_220);
    if (iVar7 == 1) {
      if (-1 < local_220) {
        iVar7 = FUN_00026e20("psu",param_2,local_220,"in");
        if (((((iVar7 == 0) &&
              (iVar7 = FUN_00026e20(&DAT_0004b71a,param_2,local_220,"in"), iVar7 == 0)) &&
             (iVar7 = FUN_00026e20(&DAT_0004b71f,param_2,local_220,"in"), iVar7 == 0)) &&
            ((iVar7 = FUN_00026e20(&DAT_0004b724,param_2,local_220,"in"), iVar7 == 0 &&
             (iVar7 = FUN_00026e20("board",param_2,local_220,"in"), iVar7 == 0)))) &&
           ((iVar7 = FUN_00026e20("poe-out",param_2,local_220,"in"), iVar7 == 0 &&
            (iVar7 = FUN_00026e20("poe-in",param_2,local_220,"in"), iVar7 == 0)))) {
          iVar7 = FUN_00026e20("system",param_2,local_220,"in");
          if ((iVar7 == 0) && (iVar7 = FUN_00026e20("voltage",param_2,local_220,"in"), iVar7 == 0))
          goto LAB_0002aef8;
          iVar7 = param_1 + 0xb0;
        }
        else {
          sprintf((char *)&local_1a8,"/sys/class/hwmon/hwmon%d/in%d_min",param_2,local_220);
          sprintf((char *)local_1e8,"/sys/class/hwmon/hwmon%d/in%d_max",param_2,local_220);
          string::string((string *)&local_21c,(char *)&local_1a8);
          local_214 = local_21c + 1;
          local_210 = *local_21c;
          iVar9 = FUN_0001bbc8(local_214,local_210);
          iVar7 = 0;
          if (iVar9 != 0) {
            string::string((string *)&local_218,(char *)local_1e8);
            local_20c = local_218 + 1;
            local_208 = *local_218;
            iVar7 = FUN_0001bbc8(local_20c,local_208);
            string::freeptr();
          }
          string::freeptr();
          if (iVar7 == 0) {
            iVar7 = param_1 + 0x48;
          }
          else {
            iVar7 = param_1 + 0x78;
          }
        }
LAB_0002af30:
        FUN_000270e4(iVar7);
      }
    }
    else {
      iVar7 = sscanf(pcVar8,"curr%d",&local_220);
      if (iVar7 == 1) {
        if ((-1 < local_220) &&
           ((iVar7 = FUN_00026e20("psu",param_2,local_220,&DAT_0004b73e), iVar7 != 0 ||
            (iVar7 = FUN_00026e20("poe-out",param_2,local_220,&DAT_0004b73e), iVar7 != 0)))) {
          iVar7 = param_1 + 0x50;
          goto LAB_0002af30;
        }
      }
      else {
        iVar7 = sscanf(pcVar8,"temp%d",&local_220);
        if (iVar7 == 1) {
          if (-1 < local_220) {
            iVar7 = FUN_00026e20("cpu",param_2,local_220,"temp");
            if (iVar7 == 0) {
              iVar7 = FUN_00026e20("pcie-switch",param_2,local_220,"temp");
              if (iVar7 == 0) {
                iVar7 = FUN_00026e20("switch",param_2,local_220,"temp");
                if (iVar7 == 0) {
                  iVar7 = FUN_00026e20(&DAT_0004b756,param_2,local_220,"temp");
                  if (iVar7 == 0) {
                    iVar7 = FUN_00026e20("temperature",param_2,local_220,"temp");
                    if (iVar7 == 0) {
                      iVar7 = FUN_00026e20(&DAT_0004b765,param_2,local_220,"temp");
                      if (iVar7 == 0) {
                        iVar7 = FUN_00026e20(&DAT_0004b76a,param_2,local_220,"temp");
                        if ((iVar7 == 0) &&
                           (iVar7 = FUN_00026e20("smart-psu",param_2,local_220,"temp"), iVar7 == 0))
                        {
                          FUN_00029788(&local_1a8);
                          iVar7 = FUN_0001af80(&local_1a8,&DAT_0004b76f);
                          string::freeptr();
                          if ((iVar7 == 0) || (iVar7 = FUN_0001bed4(), iVar7 != 0)) {
                            iVar7 = param_1 + 0x58;
                            goto LAB_0002af30;
                          }
                        }
                      }
                      else {
                        iVar7 = FUN_0001bed4();
                        if (iVar7 != 0) {
                          iVar7 = param_1 + 0xa0;
                          goto LAB_0002af30;
                        }
                      }
                      goto LAB_0002aef8;
                    }
                    iVar7 = param_1 + 0x98;
                  }
                  else {
                    FUN_00029788(&local_1a8);
                    iVar7 = FUN_0001af80(&local_1a8,"crs304-ac5");
                    string::freeptr();
                    if ((iVar7 != 0) && (iVar7 = FUN_0001bed4(), iVar7 == 0)) goto LAB_0002aef8;
                    iVar7 = param_1 + 0x88;
                  }
                }
                else {
                  iVar7 = param_1 + 0x90;
                }
              }
              else {
                iVar7 = param_1 + 0xa8;
              }
            }
            else {
              iVar7 = param_1 + 0x60;
            }
            goto LAB_0002af30;
          }
        }
        else {
          iVar7 = sscanf(pcVar8,"pwm%d",&local_220);
          if ((iVar7 == 1) && (-1 < local_220)) {
            FUN_000270e4(param_1 + 0x70,param_2);
            *(undefined1 *)(param_1 + 0xc) = 1;
          }
        }
      }
    }
LAB_0002aef8:
    iVar1 = iVar1 + 1;
    free(__ptr);
  } while( true );
}

