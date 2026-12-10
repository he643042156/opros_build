## Boot #71 — W16-B AIROHA-POND page + CLI four levels（kernel #149，2026-12-10）

- **目的**：W16-B AIROHA-POND page + CLI four levels；RAM-only（S-6）；由 `xg_boot.sh boot` 自动执行并记账。
- **镜像**：FIT `xg-md-boot71-w16b.itb` sha256 `df6862854e2354f2f08efdf01abbfe9d0ab2027319743e274bd63ae6d52a4082` / **122169003 B**；TFTP `/srv/tftp/xg-md/`（`tftp_bytes=122169003`），装载 `0x87000000`。
- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392`、行 sha `d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `c1000000000100000000000000`（13 B）；`D0 01` 断电 hold **32 s** → `D0 00`；串口 capture（`WP12I_DRAIN_CR=0`，240 s）。
- **结果（FAIL）**：provider 日志缺 'publish: explicit id inserted' (fix11)。
- **证据（如实保留）**：U-Boot prompt=1、tftp_ok=1、tftp_bytes=122169003；banner #149=1、Starting kernel=1、串口 crash=0；provider=1、bound=1、pond=1、OMCI=1、static(pon-provider)=1；guest modules=26、dmesg_crash=0、hasHandler0=1、explicit_id=0、publish=0、republish=0。
- **串口/终态**：`/home/free/xg-040g-md/logs/board/boot71_20261210_154917.log` **77028 B** sha256 `38abe912377810f560555bd57b554138a2c924aa89d98e1ad6fc1f257c46bca5`；driver 事件 `/home/free/xg-040g-md/logs/board/b71-driver.log`；driver sha256 `48bb160840dab11816c1f2d985525deb0a4ddbcd99cb3cd9228bf957d5115dfb`；write-sect **PENDING-CREDENTIALS**（无 ROS_*）。
