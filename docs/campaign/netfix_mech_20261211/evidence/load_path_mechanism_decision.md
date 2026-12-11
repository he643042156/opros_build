# LOAD-PATH MECHANISM DECISION（XG040G-NETFIX-MECH item 2/4）

- 日期：2026-12-11（CST）
- 结论先行：**官方机制 = libumsg 按 net T2 路径表构造 `/lib/modules/<uname>/<path>` 并 insmod，
  官方 rootfs 以精确路径放真实 .ko；无 /sbin/modprobe、无 modprobe 用 modules.dep。
  我方服务进程 chroot 到 /ros，因此 net 的有效路径是 `/ros/lib/modules/6.18.60/<path>`。
  修复 = 精确路径放置（+既有根命名空间别名），不引入 modprobe、不跑 depmod。**

## E1 官方 rootfs：精确路径模块文件

`work/rootfs/lib/modules/5.6.3/` 下（sha256）：

| net 请求路径 | 官方件 | 证据 |
|---|---|---|
| kernel/net/sched/sch_codel.ko | 9,896 B | `ls -l` 2026-12-11 采集 |
| kernel/net/sched/sch_cake.ko | 26,200 B | 同上 |
| kernel/net/bridge/netfilter/ebt_ip.ko | 4,760 B | 同上 |
| kernel/net/netfilter/xt_mac.ko | 3,824 B | 同上 |
| kernel/net/netfilter/xt_tcpmss.ko | 4,496 B | 同上 |
| kernel/net/netfilter/xt_helper.ko | 5,184 B | 同上 |
| kernel/net/netfilter/xt_realm.ko | 3,736 B | 同上 |
| kernel/net/ipv6/netfilter/ip6t_NPT.ko | 5,368 B | 同上 |

即：官方模块树与 net T2（`0x1d2cb0`）请求路径逐字对应，没有“别名层”。

## E2 官方 rootfs：没有 modprobe 依赖链

- `/sbin/modprobe`、`/bin/modprobe`：不存在。
- `/lib/modules/5.6.3/modules.dep`：不存在；仅有 `modules.dep.system`（166 行，
  纯文本提示件，不含 modprobe 依赖格式；不参与路径解析）。
- 结论：官方不用 depmod/modprobe 解决 net 的模块加载；用 T1/T2 表 + libumsg。

## E3 net 侧机制（seed REA 引证）

`net_seed_rea_20261211.md`（sha256 `163fc785ff8e4f87704ae401c3155cff9028a71e530389e0390c0fe810dd773b`）：

- T1 模块组描述表 `0x1d2a58`（29×0x14）+ T2 路径数组 `0x1d2cb0`（126 槽，94 个不同 .ko 路径）。
- 装载器 `FUN_0002d9a8`：按组惰性 insmod；`FUN_000293ec(path,args)` → libumsg insmod。
- libumsg `insmod`（`lib__libumsg.so/0x52c40.c`、`0x52a6c.c`）：
  `"/lib/modules/" + uname.release + "/" + path`；先 `nv::findFile` 搜 `/pckg`。
- qdisc kind switch `FUN_00096a04`：case 8 → 组 0x1a（sch_codel）；case 10 → 0x1c（sch_cake）。

## E4 我方执行上下文：loader 在 /ros chroot 内（决定性证据）

`opros_build/build/compat/compat_init.c`：

- 行 3272：`if (chroot("/ros") != 0)` —— 在 exec `/nova/bin/loader` 前 chroot。
- 行 2323-2325 注释：`load_module_list` 在 chroot 前运行（`/ros` 前缀解析）。
- QEMU 运行态实证（kernel #153 + netfix initrd）：`/proc/752/root -> /ros`、
  `/proc/752/comm = net`（`evidence/qemu/t0_boot.txt`）。

因此 net 的 `/lib/modules/6.18.60/<path>` 依次解析为 `/ros/lib/modules/6.18.60/<path>`。
seed REA E12 以 **initramfs 根命名空间** 解析 `/lib/modules/...`，把 14 个 ebt 匹配模块判为
NO；在 /ros 命名空间下它们本来就存在（`ros/lib/modules/6.18.60/kernel/net/bridge/netfilter/ebt_*.ko`
均为真实文件）。本波以 QEMU 官方 CLI 桥过滤规则实测：**14/14 由 net 成功加载**（t4c PASS）。

## E5 决定与实施

| 项 | 原状态 | 修复（精确路径放置，官方机制） |
|---|---|---|
| sch_codel | 全树无件 | 新编译 `kernel/net/sched/sch_codel.ko` 放 `ros/lib/modules/6.18.60/kernel/net/sched/` + 根别名 |
| sch_cake | 仅 `ros/.../net/sched/sch_cake.ko` | chroot 内相对符号链接 `kernel/net/sched/sch_cake.ko -> ../../../net/sched/sch_cake.ko` + 根别名 |
| xt_tcpmss/helper/realm、ip6t_NPT | 全树无件 | 新编译后精确路径放置 + 根别名 |
| 14×ebt_* | chroot 路径已存在；根命名空间无别名 | 补根别名（预 chroot 消费者/字面缺口），chroot 路径不动 |
| xt_mac | 仅 `ros/.../net/netfilter/xt_mac.ko` | chroot 内相对链接 `kernel/net/netfilter/xt_mac.ko -> ../../../net/netfilter/xt_mac.ko` + 根别名 |

- **不新增 modprobe、不运行 depmod**；`modules.dep/modules.dep.system` 仅按 LED 波惯例追加
  提示行（信息性，非加载机制）。
- 可复现装配：`build/assemble_netfix.py`（输入/输出全哈希钉死），产出
  `initrd/initrd-netfix-k153.cpio`（sha256 `6a3c763abc58e6a9210917c2a3b47c3554b9d71b686199f48a1ad0dc94820290`）。
