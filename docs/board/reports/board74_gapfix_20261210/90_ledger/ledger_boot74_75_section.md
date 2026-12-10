## Boot #74 — W-INTEG gap-fix full integration（kernel #149，2026-12-10）

- **目的**：W-INTEG gap-fix full integration；RAM-only（S-6）；由 `xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，892 B 行（文件 sha `3c0c6d2724241403e65f2fea8a099204e486714d3b6de3785cb123320de6fd4a`、行 sha `a7b145d2dda4228e2837e78f0f270d8f177c5954b597b72e5e6913c634135ce8`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **结果（FAIL）**：guest 模块数 64 != 26（Boot #67 基线）。
- **证据（如实保留）**：U-Boot prompt=1、tftp_ok=1、tftp_bytes=124890055；banner #149=1、Starting kernel=1、串口 crash=0；provider=1、bound=1、pond=1、OMCI=1、static(pon-provider)=1；guest modules=64、dmesg_crash=0、hasHandler0=1、explicit_id=0、publish=0、republish=0。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot74_20261210_183750.log` **78707 B** sha256 `4dc63da9ad604907c0f2b2ac56dd83baee66df52d0ae2868ef39cb1799dae7d7`；driver 事件 `/home/free/xg-040g-md/logs/board/b74-driver.log`；driver sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*）。


## Boot #75 — W-INTEG gap-fix full integration (Boot #74 re-run; boot-aware module-count gate)（kernel #149，2026-12-10）

- **目的**：W-INTEG gap-fix full integration (Boot #74 re-run; boot-aware module-count gate)；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot74-gapfix.itb` sha256 `0d564a52846f4f5debd4aa7165ada90462d47b7c3f083ba79e95e7a733df683e` / **124890055 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=124890055`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，892 B 行（文件 sha `3c0c6d2724241403e65f2fea8a099204e486714d3b6de3785cb123320de6fd4a`、行 sha `a7b145d2dda4228e2837e78f0f270d8f177c5954b597b72e5e6913c634135ce8`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **行 a 启动健康（PASS）**：banner #149（1）、Starting kernel（1）；串口 crash 行 **0**；`PON data path uses the en7581_fp provider`=1、`PON resources bound to eth5`=1、`airoha-pond started`=1、`OMCI agent started`=1、`static(pon-provider)`=1；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。
- **guest 只读观测（dbgsh, PON R5 只读）**：modules=64; dmesg_crash=0; provider.hasHandler0=1; explicit_id=0; publish=0; republish=0; provider_sha=0442f0641b7c770a5f4c11d8a4271a9c263dd387f5388e397aa01cb0b7812004; version=Linux version 6.18.60 (free@ubuntu) (aarch64-openwrt-linux-musl-gcc (OpenWrt GCC 14.4.0 toolchain-15f71509c9) 14.4.0, GNU ld (GNU Binutils) 2.46.1) #150 SMP Thu Dec 10 18:27:02 CST 2026。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot75_20261210_184646.log` **78734 B** sha256 `cb765236478f3e9c8a925ba8c742fcb7cb59e9831d52e5fb47425373d39082a2`；marker `/home/free/xg-040g-md/logs/board/boot75_20261210_184646.log.marker` sha256 `c47aa0119ddf81821865ee53ec216e3a487f717918e41dcfa387aa68a8e63930`；板卡 **RUNNING**（xg-md-boot74-gapfix.itb，未触发回滚）。
- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `/home/free/xg-040g-md/logs/board/b75-driver.log`；driver/bin sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。
