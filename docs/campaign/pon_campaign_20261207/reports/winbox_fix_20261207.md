# W10-D — WinBox PON 页空白：复现、根因（REA）与官方页修复报告

- 波次：W10-D（2026-12-08）；范围：**服务端 REA + 实现 + 自有 QEMU（真 WinBox 4.5 客户端）**；本波未上板、未触碰 TFTP/继电器/串口/板级锁，未 git。
- 基线：Boot #62（官方 CLI 激活栈）initrd `2fa8a276…`（104,540,316 B，1330 成员）；kernel #149 `5402b2ba…`、DTB `cd34284b…` 不变。
- 用户实况：Boot #62 运行中，WinBox → Interfaces → PON 标签页“没有东西”（页面空白）。
- **判定：WINBOX-FIX-READY**（服务端 + QEMU 机器证据；板上 WinBox 实点为 USER-VISIBLE/PENDING-CREDENTIALS）。
- 修复路线：**路线 (b)** —— 官方 WinBox 客户端原生 PON 页已实测可用（字段 5000 门控被消费、字段填充、双向 set），因此**移除自制 Interfaces→PON 页、恢复官方 JG 资产**；页面改由官方 Ethernet 对话框内的 PON 标签承载（与用户“向官方对齐”裁定一致）。

---

## 0. 一句话结论

空白页的根因不是“字段绑定过期”，而是我方向导对象在 7.26beta7 的 `nv::AMapMirror` 中被判为 **DEAD**：provider 的 getAll 对象消息缺少 `0xfe0013`（dead/inactive）字段，`AMapMirror::notify` 取值缺省返回 -1（非 0）→ `notifyObj(..., dead=true, ...)` →对象被丢弃，表格永远为空；客户端仍在 1.5–2 s 周期 getall。与此同时，官方 `net` 的 PON 对象字段（0x1388 门控 + 0x1389/0x138a/0x13ec–0x13f5）在 WinBox 4.5 的官方 Ethernet 对话框中**原生渲染且双向可写**，故按用户官方平权裁定采用官方页。

---

## 1. 复现与捕获（自有 QEMU，Boot #62 内容）

### 1.1 实例

- 自有 QEMU：`qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2`；kernel #149 `5402b2ba…`；virt DTB `7c1859f6…`；initrd c4 `16adcc3c…`（Boot #62 内容，仅 portinfo 为通用 QEMU 变体）；bootargs 与 Boot #61/62 生产行一致。
- hostfwd：SSH 18684 / dbgsh 18692 / HTTP 18680 / WinBox 8291→18691（另有 18681/18693 字节捕获代理）；socket `/tmp/w10d/*`（AX3 常驻 QEMU 未触碰）。
- 客户端：`C:\Users\hwb\Downloads\WinBox_Windows (1)\WinBox.exe`（产品版本 **4.5**），QEMU 范围凭据按项目 `rosenv.sh` 规则在进程内派生、仅用于本 QEMU 实例、未落盘。
- 说明：`WinBox_Windows\WinBox.exe`（4.0.1）对 7.26beta7 登录即触发 `slots.cpp:9398 Assertion failed`；4.5 正常。客户端二进制不在本波分析范围（按任务规定）。

### 1.2 空白页复现（Boot #62 栈）

- Interfaces 页标签栏（OCR）：`Interface / Interface List / Ethernet / EoIP Tunnel / … / LTE / **PON**`（x≈1198）；点击 PON：**页面仅有空表头与 Find/Filter，无工具栏、无列、无行、无字段**（`d03_pon.png`；双击亦无对象编辑器，`d04_open.png`）。
- 用户症状 1:1 复现。

### 1.3 会话捕获（设备侧解密证据）

- WinBox 4.5 会话经 mproxy:8291（字节流为加密态，已留 `wb-*.bin`）；**HTTP 侧无请求**（捕获代理仅见我们自己的 curl），JG/菜单经会话通道获取。
- 关键设备侧捕获：自制 provider 在会话期间收到 **18 次 `cmd=0xfe0004`（getall）** 并逐次回复 `sendret=0x1 / reply sent`（`b62stack-pon-provider.log`）。
- provider 自带请求/回复落盘（`/ros/ram/pon-req.bin` 149 B、`pon-rep.bin` 2879 B），已拉取归档：
  - `pon-req.bin` sha256 `cb60097b0f371613a6a921cf68de37bc9628b8e97272ac8dfab24927284b254c`；含命令 `0xfe0004`（偏移 115）。
  - `pon-rep.bin` sha256 `f5b0e4e5d1402afb90b3449be45878e413fa9141e9af88484f10fec0afd4f000`；扫描结果：
    - `0xfe0002`（STD_OBJS 数组）@32；`0xff001e`(u8)=108 @46；`0xfe0001`(u8)=0 @61；`0xfe0010`="pon1" @101；**legacy 字段 `0x1f0` 字符串 @649 等（自制页字段确实在回复中）**；官方 `0x1388` bool @42 等；
    - **`0xfe0013`（dead/inactive）在请求与回复中均为 0 次出现。**

---

## 2. 根因（REA 引用）

REA 工具链：服务器 REA 6.10.1 + Ghidra 12.2（`JAVA_HOME=tools/jdk25`、`GHIDRA_INSTALL_DIR=tools/ghidra_tmp/ghidra_12.2_PUBLIC`）；对象 `libumsg.so` sha256 `e8182610…`、`libubox.so` sha256 `f4900bf4…`、`net` sha256 `fc7ab1e5…`（Ghidra VA，镜像基址 0x10000）。

### 2.1 排除“W10-A 旧字段绑定过期”假说

- provider（Boot #62 `3e4d075f…`）的 getAll 回复**同时**携带 legacy `0x1f0…` 与官方 `0x1388/0x1389/0x138a/0x13ec–0x13f5`（见 1.3 扫描；源码 `build_pon_reply()`）。
- 客户端确实在轮询 program 108 且 provider 有回复；字段绑定不是空表原因。

### 2.2 真正的失败点：AMapMirror 的 DEAD 标志

- `nv::AMapMirror::onGetObjs` @ **0x59558**：要求 `0xfe0002`(STD_OBJS)；缺失即打印 `"CMD_GETALL failed: no STD_OBJS"`（字符串 @0x8bb1e，xref @0x59614）；随后读 `0xfe0003`（默认 -1）作分页续取（字面量池 @0x59718/0x59720 = `0xfe0002`/`0xfe0003`）。我们的回复前者有、后者缺省 -1，分页正常结束。
- `nv::AMapMirror::notify` @ **0x59468**（字面量 @0x5954c–0x59554 = `0xfe0002`、`0xfe0001`、`0xfe0013`）：对数组每个对象取 `0xfe0001`（对象 id）与 `0xfe0013`；`subs r2,r0,#0; movne r2,#1` → 以“值 != 0”作为 `dead` 布尔传给 `notifyObj`。
- `nv::AMapMirror::notifyObj` @ **0x57a28**：`if (param_2 != false) return;`（无既有节点时直接丢弃）；既有节点则 `secmap_node::unlink()`。
- 结论：缺失 `0xfe0013` 时 `get<u32>` 缺省 -1（非 0）→ 对象被判 DEAD → **不进入镜像/表格**。客户端因表空按 autorefresh 持续 getall（与 18 次 `cmd=0xfe0004` 完全吻合）。这是 7.26beta7 与 7.23.8 行为差异点（旧栈未设该字段亦能显示）。
- 参考回复形状 `nv::ASecMap::cmdGetAll` @ **0x62910**：`0xfe0002` 数组元素为 flatten 后的对象；整页结束时插 `0xfe0003=最后对象 id`；`nv::Handler::handleCmd` 的 `0xfe0004` 分支追加 `0xfe0019=getCount()`。`libubox.so` 的 `AMap::cmdAddObj` @ **0x185c8** 校验 `0xff001e` 类型并解析对象 payload。
- 自制页若要修复，最小改动为在对象 payload 顶层插入 `0xfe0013=0`（本波未采用，因改用官方页；配方留档）。

### 2.3 官方原生页假说：**成立**（字段 5000 消费已证）

- 官方 JG（未改）Ethernet map 页含隐藏门控字段 `b1388`（=5000）与 `on:'pon'` 的 PON 标签/字段（`s1389/u138a/s13ec–s13f5`；解压 JG 内偏移 ~222677/214296）。
- 官方 `net`（program 0x14）在 iface getall 中为 PON 对象插入 `0x1388` exists 与 `0x13ec…` 等（REA：`FUN_0003f3e8` getall、`FUN_0004052c` set、`FUN_000e7470` monitor；W10-C 报告已列，产物 `w10c_rea/net_a|b_funcs/`）。
- QEMU 实测（Boot #62 栈与 Boot #63 栈均验证）：WinBox 4.5 打开 `Interfaces → sfp1` 以太网对话框，**官方 PON 标签出现并被 0x1388 门控点亮**，字段由 net 自身对象状态填充：
  - Status=`starting-onu`（QEMU virtio carrier up、无 OLT 的诚实状态）；Vendor ID=`QCOM`；Serial Number=`0012347D`；Registration ID=`0012347D`；SW=`v7.99`；HW=`v1.1`；OMCC=`177 (v1.1-ext)`；OLT Max MTU 空（无 OLT）。
- 双向：WinBox PON 标签把 LOID 改为 `w10db63loid` → Apply → 官方 CLI `/interface ethernet pon print detail` 回读 `loid="w10db63loid"`（既有 Phase-B 会话 `t02_applied.png` 亦证）。CLI `set 0 equipment-id=W10DB63EQ` 后 `print detail` 回读一致。
- 因此官方页面无需自制 provider：**net 以自己的 PonTrex 对象状态服务 WinBox（Ethernet iface getall），并非代理到我们的 provider**；CLI 与 WinBox 走同一官方 set 路径。

---

## 3. 修复（Boot #63 initrd）

- 基线：Boot #62 生产 initrd `2fa8a276…`（104,540,316 B，1330 成员）。
- 变更（精确 3 处，其余 1327 成员逐字节不变）：
  1) 替换 `ros/home/web/webfig/roteros.info` → 官方内容（116 B，sha256 `75dd8dae…`；`unique: roteros-570de9d592d71b24.jg`，`size: 947350`）；
  2) 符号链接 `ros/home/web/webfig/roteros.jg.gz` → `roteros-570de9d592d71b24.jg.gz`（官方 JG 本体 sha256 `95d80d1f…`，947,350 B，随官方 rootfs 原本就在 initrd 内）；
  3) 删除自制 `ros/home/web/webfig/roteros-49b6827495d96165.jg.gz`（115,168 B，sha256 `fd362f85…`，W10-A 注入页）。
- 生产 initrd：`initrd-boot63.cpio` sha256 **`7872fb02553ad8bc3e28b81844a9105ff2294308429b6fabffde0e089cbfe4fa`**，104,424,984 B，**1329 成员**。
- 官方文件零修改：官方 JG/roteros.info 为官方资产，本次只是恢复官方引用关系；provider `3e4d075f…`、omcimain `e53e2624…`、trace.so `7a384562…`、pon-launch `bae20198…`、主 DB `77810ccc…`、loader/mproxy/libumsg 均保留（官方页不再使用自制 provider，但按任务“Boot #62 基线 + WinBox 修复”不扩大删除面；后续清理可选）。
- 运行时 `/ram/gum.list` 由 roteros.info 重新生成：Boot #63 实测为官方行（size 947350、unique 570de9），自制页不再出现在任何菜单。

---

## 4. QEMU WinBox 验证（Boot #63）

- 测试 initrd：`initrd-boot63-qemu.cpio` sha256 **`cf161100aebfc413b41ceed0905244423d059266c3798de8b87ca36580f41fab`**（= 生产 initrd 仅 portinfo 成员换成通用 `6281e27c…`；生产为板级 `ed8b6625…`；1329/1329 成员，差异仅 1，见 `initrd_hash_parity_b63.json`）。
- 启动健康：`Linux 6.18.60 #149`；net 于 ~19 s 连接 omcimain（`misc check_ready`）；dmesg/串口 0 Oops/BUG/panic；loadavg 0.06。
- **WinBox 4.5**（真客户端 GUI/OCR 自动化）：
  - Interfaces 页：**自制 PON 标签已消失**（标签栏仅官方类型页）；官方 Type 标签正常。
  - Ethernet 对话框（sfp1）：标签 `General / SFP / PON / Ethernet / Loop Protect / Overall Stats / Rx Stats / Tx Stats / Status / Traffic`；**PON 标签打开并填充**：Status=`starting-onu`、OLT Max MTU 空、PLOAM Password/LOID/LOID Password（可选行）、Vendor ID=`QCOM`、Serial Number=`0012347D`、Equipment ID、Registration ID=`0012347D`、SW=`v7.99`、HW=`v1.1`、OMCC=`177 (v1.1-ext)`（`m02_pon_tab.png`、`b01_pon.png`、`c04_applied.png`）。
  - 双向：PON 标签 LOID=`w10db63loid` → Apply → 官方 CLI 回读 `loid="w10db63loid"`（`c04_applied.png` + CLI 输出）。
  - 其他组件无回归：Interfaces 表、Ethernet 对话框全部标签、SSH/HTTP/WebFig（`roteros.info` 200 官方内容）。
- 官方 CLI（SSH，官方语义）：`/interface ethernet pon print`（NAME/LOID/VENDOR-ID/SERIAL-NUMBER/REGISTRATION-ID/SW/HW/OMCC 列 + `0 sfp1 …` 行）、`print detail/value-list/terse`、`monitor 0 once`（`status: restarting-onu / onu-state: UNKNOWN`，诚实非 online）、`set 0 vendor-id=TOOLONG` → 官方校验拒绝、`set 0 equipment-id=W10DB63EQ` 回读、`/interface ethernet print detail` 显示 PON 字段。
- SW-13：48 探针；absent=40 / empty=0 / table=0；对照 `definitelynotamenu → bad command name`；与 W10-C 基线逐探针分类 **0 差异**；S1 七菜单输出 **逐字节相同**；`Console has crashed`=0。
- TAB-15：15/15 前缀通过（基线补全 token 全包含；`/interface ethernet pon` 8 tokens）。
- 崩溃：本实例 0 crash。

---

## 5. Boot #63 FIT 与 runbook

### 5.1 镜像

| 项 | 值 |
|---|---|
| 描述 | `xg-md-boot63-w10d-officialwinbox` |
| FIT | `xg-md-boot63-w10d.itb` sha256 **`e16ddea41a50d1728a5375fce2b2c332e195c83007963b09c218ef6eefe879cf`** / **121,539,103 B** |
| kernel | #149 `5402b2ba…`（17,088,104 B；FIT 提取逐字节核验） |
| DTB | `cd34284b…`（24,213 B；leds-fix-nvmem，未改；FIT 提取逐字节核验） |
| initrd | `7872fb02…`（104,424,984 B；FIT 提取逐字节核验） |
| 布局 | fit_end `0x8e3e8a1f`（距 FDT `0x8fc00000` 余 **25,261,537 B**）；ramdisk_end `0x96396618`（距 `0xA0000000` 余 **164,010,472 B**）；`fit_layout_boot63.json` `5a7ef0fd…` |
| 建议 TFTP | `/srv/tftp/xg-md/xg-md-boot63-w10d.itb`（由主 agent 放置；本波未触碰 TFTP） |

### 5.2 启动（R-06 全流程；RAM-only）

1) 单飞锁、身份核验、relay `C0 01`、断电 ≥32 s、串口 capture-only。
2) U-Boot **瞬态** bootargs：逐字复用 Boot #61 959 B 行（`ae88032f…`/行 `d6a2c608…`；含 22 模块行、`ros.bg=…,/usr/sbin/pon-launch`、`ros.insmodpon=…`、`ros.insmodpondelay=45`），**不 saveenv、不写 flash**。
3) `tftpboot 0x87000000 xg-md/xg-md-boot63-w10d.itb` → 断言 `Bytes transferred = 121539103` → `bootm 0x87000000`。
4) 串口核对：`#149` banner；`compat: D1 debugfs…`；`PON resources bound to eth5`；provider `PON objects present after ~Ns (timer); state acquire`；0 Oops/BUG。
5) WebFig 资产（dbgsh/HTTP）：`roteros.info` sha `75dd8dae…`、`roteros.jg.gz -> roteros-570de9d592d71b24.jg.gz`（`95d80d1f…`）、自制 JG 不存在、`/ram/gum.list` 官方行；HTTP 200 同哈希。
6) WinBox（**USER-VISIBLE，凭据门**）：Interfaces → `pon1` → PON 标签；预期 Status 为诚实非 online（carrier down 时 `waiting-for-link-up`，若 carrier up 无 OLT 可能 `restarting-onu/configuring-onu`），身份/QCOM/v7.99/v1.1/OMCC 等来自官方 net 对象；Apply 双向以 CLI 回读复核。
7) 官方 CLI（**PENDING-CREDENTIALS**）：`/interface ethernet pon print/detail/value-list/terse`、`set`、`monitor 0 once`（行名预期 `pon1`）。
8) SW-13 48 探针 / TAB-15 / S1 七菜单：QEMU 已绿（本报告 §4）；板上复跑仍凭据门。
9) `write-sect-since-reboot=0` / `write-sect-total=0`：PENDING-CREDENTIALS；RAM-only 成立。
10) 回滚：断电 ≥32 s → TFTP 启动 Boot #62 FIT `xg-md-boot62-w10c.itb` sha256 `791c2ed5…` → `bootm`；**板卡保持 RUNNING**。

### 5.3 板上验收要点

- 期望：26 模块、0 crash；主 DB `77810ccc…`、`/init` `a1ec8a3a…`、provider `3e4d075f…`、omcimain `e53e2624…`、launcher `bae20198…`、trace `7a384562…`、portinfo `ed8b6625…`；webfig 三件套如 §5.2-5；GUI：官方 Ethernet 对话框 PON 标签可见且非空。

---

## 6. 豁免与边界

- 本波不改官方二进制/主 DB/内核/DTB；只改我方 initrd 的 webfig 引用关系（官方资产恢复）。
- 自制页按用户官方平权裁定移除；其 bug 修复配方（`0xfe0013=0`）仅留档，未实施。
- WinBox 4.0.1 与 7.26beta7 的客户端断言（slots.cpp:9398）不在设备侧、不分析客户端二进制；使用 4.5。

---

## 7. 待证

1. 板上 Boot #63 启动/健康/WebFig 资产（本波未上板；FIT 待主 agent 送往 TFTP 与真机）。
2. 板上 WinBox PON 标签实点与状态词汇（USER-VISIBLE / PENDING-CREDENTIALS）；QEMU 已给机器证据。
3. 板上官方 CLI 行（`pon1`、print/set/monitor）与 write-sect（PENDING-CREDENTIALS，沿用 Boot #62 口径）。
4. 自制 Interfaces→PON 页不再提供；若未来需要该 UX，按 §2.2 在对象 payload 顶层补 `0xfe0013=0` 可闭环（需新波次验证）。
5. provider/trace.so 仍加载但官方页不再使用；清理属可选后续波次（不影响本修复）。
6. OLT Max MTU 空/OLT 相关字段受无 OLT 环境限制（诚实缺省，非缺陷）。

---

## 8. 证据索引（$W = $S/pon_campaign/winbox_fix_20261207_work）

- 复现：`evidence/d02_interfaces.png`（自制 PON 标签存在）、`evidence/d03_pon.png`（空白页）、`evidence/d04_open.png`；`evidence/b62stack-capture-console.log`、`evidence/b62stack-pon-provider.log`（18× cmd=0xfe0004）。
- 根因字节：`evidence/pon-req.bin`（`cb60097b…`）、`evidence/pon-rep.bin`（`f5b0e4e5…`）；`evidence/initrd_hash_parity_b63.json`。
- 原生页证据：`evidence/n02_dialog.png`（Boot #62 栈官方 PON 标签）、`evidence/t02_applied.png`（WinBox→CLI LOID）、`evidence/m01_dialog.png`、`evidence/m02_pon_tab.png`、`evidence/b01_pon.png`、`evidence/c04_applied.png`。
- Boot #63：`evidence/b63-qemu-console.log`（`f7053775…`）、`evidence/b63-guest-state.txt`（`ffcd7abd…`）、`evidence/b63_sw13*.json`、`evidence/b63_tab15*.json`。
- FIT：`fit/{boot63.its, xg-md-boot63-w10d.itb, initrd-boot63.cpio, initrd-boot63-qemu.cpio, Image.gz-k149, leds-fix-nvmem.dtb, fit_layout_boot63.json, mkimage_boot63.log}` + `SHA256SUMS`。
- REA：`libumsg.so e8182610`（AMapMirror 0x59558/0x59468/0x57a28、ASecMap 0x62910）、`libubox.so f4900bf4`（AMap 0x185c8）、`net fc7ab1e5`（`FUN_0003f3e8/0004052c/000e7470`）。

（完）
