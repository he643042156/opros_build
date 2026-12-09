# PON Phase B 实施报告(2026-12-07)

> 归档说明(主 agent):本文件由主 agent 依实现子 agent(W8-PhaseB)交付消息代为落盘——该 agent 平台写权限受阻无法直接创建 .md;正文为子 agent 原始交付内容,证据原件在 `$W/evidence/`。归档时点:Boot #58 派发前。

**判定:PHASEB-QEMU-READY**(B9 板证 runbook 就绪;B10 PPE/FOE 按设计后置)。

关键工件(服务器 `$W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/phaseb_20261207`):
- `en7581_fp_work_lag/en7581_fp.ko` sha256 `23d7e14934698e82ce6362dde94cf1f8aee03795a5045c78bdad8a009b906df3`
- PON 模块:core `9bee641b…`、en7572 `80123708…`、xpon `d1dd4c56…`(vermagic `6.18.60 SMP mod_unload aarch64`,0 未解析)
- initrd `impl/initrd-phaseb-pon.cpio` `ecc92144…`(104,316,208 B,1326 成员;9 替换 + 20 新增;其余 1298 raw 逐字节一致)
- FIT:`fit/xg-md-phaseb-pon-k149-validation.itb` `e1a9b9a6…`(生产 FDT 不变)与 `fit/xg-md-phaseb-pon-k149-leds.itb` `7ded0e58…`(B7 LED 生产候选,DTB `53353bb1…`);布局 PASS
- 补丁:`impl/en7581_phaseb.patch` `ade8531b…`、`impl/xpon_phaseb.patch` `57de2a1d…`、`impl/frontend_phaseb.patch` `16618152…`、`impl/compat_init_phaseb.patch` `28767d2e…`
- Windows 镜像 171 文件 0-diff(manifest `_sync/R08_sync_20261207_phaseb/sync_manifest.sha256` `b100e772…`)
- 内核 #149 未动;`Module.symvers` 不变 `b2d2f7c8…`;无板卡/git/TFTP 操作。

## 1. 依据基线

设计 `design_20261207.md` sha256 `4890c384…`(955 行,全读)。内核 #149 `Image.gz 5402b2ba…`;生产 FDT `83ba0217…`;Boot #57 initrd 基座 `266056d7…`;官方 `.mem 77810ccc…`;`Module.symvers b2d2f7c8…`;工具链 OpenWrt GCC 14.4.0 musl。厂商 patch 922/925/608 哈希分别为 `84f4bc9f…`/`766eec77…`/`e368e535…`;#149 `include/linux/airoha-eth.h` `eea74c19…`。

## 2. B1 契约与寄存器证据

- provider 7 函数逐项对齐 #149 `airoha_eth.c`:configure 4270-4283、replace_flows 4215-4268(提交 4194-4213)、configure_epon 4285-4305、xmit_control 4160-4191、stats 4307-4322、register/unregister 4324-4380;tag 合成 2895-3035;PON RX 分支 890-1140;open/stop 2368-2490。
- QDMA1 资源:DT `reg-names fe/qdma0/qdma1`、10 interrupts 中索引 4..7 = GIC 38/58/59/60;32 RX 环、4 TX 环、2 TX 完成队列;`qdma1-buf` 16 MiB + 1 KiB payload。
- GDM2 转发 → `FE_PSE_PORT_CDM2(5)`(证据 `airoha_ppe.c:99` qdma_id?CDM2:CDM1;`airoha_dev_set_qdma()` QDMA1=WAN);帧长 60..l2mtu+FCS;open 清 `GDM_STAG_EN`(对齐 `airoha_eth.c:2416-2424`);FE init 已有 GDM2 RDM ack/chn valid、`CDM_FWD_CFG(2).OAM_QSEL=15`。
- PPE/NPU 关闭,首版不写 FOE;`XFP_MAC_RST` 由 en7581_hw_reset 释放,PCS 复位归 pcs-airoha(待证 P-B-03)。

## 3. B2–B6 实现

- **B2**:新增 `en7581_fp_work_lag/en7581_pon.c`;共享头 `fwdfast_kmod/pon_provider/airoha-pon-provider.h` `13991cfd…`;`struct en7581_pon` 内嵌 fp(RCU flow table + `flow_lock` + EPON tag + link_ops/priv + stats);`owns_netdev` 指针身份;`en7581_pon_provider_get()` 仅在 `pon.ready` 且 `PON_QDMA` 已置位时返回 ops(否则 NULL→xpon EPROBE_DEFER)。
- **B3**:`en7581_qdma.c/h` 按引擎参数化(init_one/cleanup_one/start_one/stop_one);每引擎独立 dummy NAPI dev;QDMA1 失败不拖垮 LAN,provider 保持未就绪。
- **B4**:`en7581_txrx.c` 对 QDMA1 描述符分流到 `en7581_pon_rx_desc()`;SPORT 0x02..0x04;CRC/RUNT/LONG 仅计数(OMCI 44/48 B runt 语义);OAM 位或 `match_control` 命中→raw PDU skb→`rx_control`;数据→`napi_build_skb`+`eth_type_trans`+`napi_gro_receive`;DROP/MORE/长度非法计 `rx_descriptors_dropped`。
- **B5**:`ndo_start_xmit` + `ndo_fast_path_xmit` 双入口;数据 tag `CHAN=TCONT/QUEUE=qid%8/SP_TAG=GEM(非 EPON)`,msg1 `NBOQ/FPORT=GDM2/METER=0x7f/ACNT=0x1f`;控制 OMCI `SP_TAG/MIC_IDX/NBOQ=0`、EPON `CHAN/NBOQ`、NO_DROP;补 ETH_ZLEN;skb 路径保留 CHECKSUM_PARTIAL/TSO 位;注册后 `fast_path_update_stats(eth5)`;open/stop 调 `link_ops->start/stop`,carrier 由 xpon 控制;TX 完成以 `b->pon` 计入 provider 统计且不调 `switch_tx`。
- **B6**:xpon 增加 `prov` 与 7 个薄封装;probe `symbol_get(en7581_pon_provider_get)`,devm action 仅在 get 成功后 `symbol_put`;符号缺失回退内建符号;调用点覆盖 main/ploam/epon/diagnostics/omci/oam;omci/oam 增加 xpon 回指;`modules.dep.system` 追加三行(xpon 依赖 core + en7581_fp)。
- 变更记录 CHG-PB-01..07 全部包含在 `impl/en7581_phaseb.patch`(`ade8531b…`)。

## 4. B7 兼容层 / DT / FIT

- compat_init:新增 `ros.insmodpon`(62 B)+ `ros.insmodpondelay`(默认 45);删除 late 列表后的 eth5 30 s 自动 ifup,netdev 生命周期交 launcher(先 down→set mode/identity→up)。
- init 可复现性:用 `aarch64-linux-gnu-gcc 13.3.0 -static -O2 -Wall -I/home/free/ros-fwd/tools compat_init.c roscli.c` 重建 Boot #57 源得 `f659b641…` 逐字节一致;Phase B init `343dc269…` 同时含 option-layout 两条日志与 pon insmod 日志。
- LED:生产 DTB 三个 `pon0-*` 等长替换为 `eth5-*`(15 B),新 DTB `53353bb1…`;dtc 语义 diff 恰 3 行。
- FIT:validation(生产 FDT `83ba0217…`)`e1a9b9a6…`;leds 生产候选(`53353bb1…`)`7ded0e58…`;布局 fit_end `0x8E3CE186`(距 FDT 余 25,370,233 B)、ramdisk_end `0x9637BD2F`(距 DRAM 顶余 164,119,248 B),PASS。未放 TFTP、未启动。

## 5. 构建与 ABI

- 全部对 #149 构建;`Module.symvers` 前后均 `b2d2f7c8…`(备份逐字节一致);新导出仅模块自身:`en7581_pon_provider_get EXPORT_SYMBOL_GPL`。
- 模块哈希/vermagic/依赖见 `evidence/build_abi_tables.txt`(`dc943a84…`)。
- 导入解析:en7581_fp 187 undefined/0 unresolved;core 10/0;en7572 38/0;xpon 141/0。xpon 保留 7 个内建回退符号未定义引用和 `en7581_pon_provider_get` 字符串(symbol_get)。

## 6. initrd 证明

基座 `266056d7…`;输出 `ecc92144…`(104,316,208 B / 1326 成员)。9 替换:init、三件 PON 模块×2 库视图、en7581_fp 真实 payload、modules.dep.system;20 新增:6 目录 + 6 扁平模块视图 + ponctl/airoha-pond/pondctl/libgcc_s + 2 固件 + pon.conf + pon-launch。其余 1298 条目 raw 逐字节不变(工具内置断言 + 独立抽样)。**双修复保留**:`.mem=77810ccc…`,init `343dc269…` 含 option-layout 修复;Boot #57 其余成员不变。预算:insmod 216 B 不变;insmodpon 62 B;ros.bg 71 B。

## 7. QEMU(4 次自有实例,S-5)

run1/run2 全量:26 模块(23 基线+3 PON)全部 Live;`/init=343dc269`、`.mem=77810ccc`、PON 模块哈希命中;45 s `compat: pon insmod now`;launcher 8.9 s 启动、129 s `timeout after 120s: eth5 xpon/omci0 absent…`;loader/mproxy 运行;0 Oops/BUG/Call trace;option 修复日志仍在。run3/run4 chroot 用户态:`ponctl 0.2.0 --help`、`airoha-pond 0.3.0 --help`、`pondctl 0.3.0 --help` 均 RC=0;`ponctl --device eth5 status --json` 干净失败 RC=1(`PON device 'eth5' was not found or has no xpon binding`)。范围限制:QEMU virt 无 EN7581/xpon 设备节点,provider 真机绑定、QDMA1/GDM2/前端/PCS/中断不可验证。

## 8. Boot #58 runbook(要点)

推荐镜像 `xg-md-phaseb-pon-k149-leds.itb`(`7ded0e58…`,121,430,399 B;满足 LED 验收);备选 validation(fdt 不变,LED 不绑定)。R-06:单飞锁、身份核验、relay `C0 01`、断电≥32 s、串口 capture-only、U-Boot **瞬态** setenv、不 saveenv、`tftpboot 0x87000000` 断言传输字节、`bootm`。bootargs 在生产 Boot #56/#57 已证行上追加:

`ros.bg=…,/usr/sbin/pon-launch`、`ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko`、`ros.insmodpondelay=45`(其余 insmod/insmodlate/delay/netif=eth4/dbgsh=2222/ip 等不变)。

验收:26 模块、0 Oops;`QDMA1 ready/started`;`eth5 ready … QDMA1 provider ready`;`PON data path uses the en7581_fp provider`;`PON resources bound to eth5`;omci0/oam0、sysfs xpon、genl xpon;LED triggers `eth5-*`(LOS 亮、registration/online 灭);launcher 自检与 `airoha-pond started`;`ponctl mode/identity set` + sysfs 回读;`ponctl status --json` 诚实 LOS/no-sync(lifecycle=wait-optical-signal、optical_signal=false、rx_power=-40、未注册);`pondctl status/events`;官方 `PON@pon1` 仍在、`waiting-for-link-up`;基线模块/桥/mesh/ovpn 回归;write-sect 0/0;结束保持 RUNNING。失败回退 boot54(断电/重启→tftpboot 生产 FIT→bootm)。

## 9. 待证

P-B-01 QDMA1/GDM2 真机寄存器序列;P-B-02 PON 下行 RX(无 OLT,CDM2 转发为代码级推断);P-B-03 复位归属/时序;P-B-04 BOSA 型号(EN7572 先验);P-B-05 provider 真机运行期绑定;P-B-06 LED 绑定依赖 leds FIT;P-B-07 PPE/FOE(B10 后置);P-B-08 菜单(后置)。

## 10. 合规

官方文件零修改;`$K` 未构建/未改,无需 scratch 内核补丁;冻结模块未触碰;initrd/FIT 未上板未写 flash;无 git、无凭据、无板卡/relay/串口/锁/TFTP 启动操作。

## 11. 主要文件路径

服务器 `$W/` 下:`impl/{en7581_phaseb.patch,xpon_phaseb.patch,frontend_phaseb.patch,compat_init_phaseb.patch,init-phaseb,pon-launch,pon-launch.c,pon.conf,initrd-phaseb-pon.cpio,spec.txt,phaseb_patch_initrd.py}`;`fit/{*.itb,dtb-phaseb-leds.dtb,fit_layout_check_phaseb.json,Image.gz-k149,prod-83ba0217.dtb}`;`evidence/{build_abi_tables.txt,initrd_proof.txt,dtb_leds_semantic.diff,qemu/*}`;新模块源 `fwdfast_kmod/{pon_provider,pon_xpon_src,pon_frontend_src}`。Windows 镜像 `E:\project\ipq_router\XG-040G-MD\fwdfast\fwdfast_kmod` 已同步 171/171 OK。

(完)
