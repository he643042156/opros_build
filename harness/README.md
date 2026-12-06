# harness/ — QEMU 预验证与门禁

本目录是实验环境 QEMU/harness 的**可运行脚本快照**；生成镜像/initrd、串口原始日志、
证据目录均不随仓库提供。拆分后 `wp12merge_gate` **源码**在
`opros_dev/tests/wp12merge_gate/`，本目录只保留薄 runner。

## 1. 目录

| 路径 | 内容 |
|---|---|
| `qemu/run.sh` | 通用 QEMU 启动/停止/串口控制（参数化） |
| `qemu/wp12ag_run.sh` | wp12ag 阶段启动器 |
| `qemu/wp12c19r_run.sh` | C19/bonding 门禁启动器（含镜像身份校验） |
| `qemu/wp12c40_dbg_run.sh` | Boot #40 调试启动器 |
| `qemu/ros_dbgsh.py` | guest Linux root shell（dbgsh）客户端 |
| `qemu/ros_nl_dump.py` | Netlink 注册/消息转储（`--gz`/环境变量） |
| `qemu/serial-hold.py` | 串口 socket 保持/转发 |
| `qemu/bootargs.qemu`、`qemu/insmod.qemu` | 启动参数与预载模块列表 |
| `qemu/m3/` | 里程碑 3 引导/追踪/probe 工具 |
| `gate/run_gate.sh` | `wp12merge_gate.ko` 薄封装：调用 `opros_dev/tests/` 源码，`COMMON` 指向 `opros_fwdfast/modules` |
| `fixtures/` | `virt-qemu-2g2c.dtb`（QEMU virt 2G/2C fixture，sha `7c1859f6…`） |

## 2. 未随仓库提供的 harness 组件（credscan 后剔除）

以下历史工具因包含凭据值或凭据读取/派生逻辑，按零容忍纪律不进入仓库：
`m2/` 里程碑 2 PPPoE harness、`m3b/` CHR 差分（含硬编码 lab 口令）、`ros_serial.py`、
`validate_milestone1.sh`、`rosenv.sh`。需要 CLI 自动化时使用自己的安全凭据注入。

## 3. 运行前置

- 内核 `Image.gz`（#147 基线
  `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5`）；
- 基线 initrd（用户自备官方 rootfs 转制；见 `build/initrd/`）；
- `qemu-system-aarch64`（`-M virt`，cortex-a53，2G/2C）；
- 通用模块与平台后端已按 `opros_build/README.md` 构建。

## 4. 启动与门禁

```bash
export KDIR=<patched kernel tree>
export INITRD=<patched initrd.cpio>
export QEMU_DIR=$PWD/harness/qemu
$QEMU_DIR/wp12c19r_run.sh start
$QEMU_DIR/wp12c19r_run.sh status

# merge gate（构建 wp12merge_gate.ko；源码在 opros_dev）
KDIR="$KDIR" TOOLCHAIN="$TOOLCHAIN" ./harness/gate/run_gate.sh
```

Boot #50/#51 的合并门禁记录为 **gate 12/12、cli1 23/23、cli0 22/22、hub 66/66，
0 FAIL**（证据在 `docs/board/reports/board32_wp12c50/`、`board33_wp12c51/`）。

## 5. 路径纪律

所有脚本使用 `KDIR`/`INITRD`/`QEMU_DIR`/`TOOLCHAIN` 等环境变量或相对路径；
`/home/free` 只允许作为文档历史引文。`CHECK_ONLY=1 ./harness/gate/run_gate.sh`
可只做路径解析。
