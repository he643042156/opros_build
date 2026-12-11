# XG-040G-MD boot flashseed 清洁化（AX3-QEMU 时代遗留 → 干净真机默认）—— seed_clean_20261211

- 文档 ID：`XG040G-SEED-CLEAN`
- 日期：2026-12-11（CST）；主机：ax3lab；范围：**STEP 0 板卡只读**（Boot #86，单飞锁）+ **QEMU 生成/验证**；无板卡写操作、无 commit。
- 上游输入：identity 波 `identity_opros_20261211/identity_opros_20261211.md`（sha `0b86818e…`），当前 seed 孪生对 `8672787e927d1cdad9c07603b8456389a642aed4e9a08b16b4141cb2818b85ee`（14589 B）。
- 规则：S-2（中文交付）、S-6（RAM-only）、S-10（零二进制手术，配置只经官方 CLI + sstore）、R-06（单飞锁）、R-10（哈希）、S-13（负结果/边界如实）。身份保持 `OPROS`；板卡 `192.168.50.136`（lan4）管理可达为硬约束。

---

## 0. 结论摘要

| 项 | 判定 | 一句话 |
|---|---|---|
| STEP 0 管理机制 | **PASS（已查明）** | 管理地址**不在 seed**：来自内核 cmdline `ros.ip=192.168.50.136 ros.netmask=255.255.255.0 ros.gw=192.168.50.1 ros.netif=eth4`，由 compat init 以 SIOCSIFADDR/SIOCADDRT 直接配置在 **eth4（= lan4）**；RouterOS 配置中无 192.168.50.x、无 DHCP client。 |
| 清洁 seed 生成（QEMU，官方 CLI） | **PASS** | 由当前 seed 启动 → 官方 CLI 删除/恢复 → sstore 写出 `cfg.0000` **16784 B，sha256 `76a52420…`**；孪生打包（cfg.0000 与 cfg.0000.dt.bak 同内容）。 |
| 二次启动验证 | **PASS** | 全新 QEMU 两次启动：identity=`OPROS`；`/export` 对设计态**归一化 0-diff**；对旧 seed 恰为预期的 5 处删除/恢复。 |
| 管理可达性保持 | **PASS（机制层）** | seed 不含任何 `/ip address`、`/ip dhcp-client`、`/ip route` 记录，不可能覆盖 eth4 的内核地址；地址赋值与 seed 无关（QEMU 对照证明）。**上板可达性由下一个 FIT 的 Boot 门复核（见 §7）**。 |
| 板卡部署 | **PENDING** | 随下一个 FIT（任务书口径 Boot #85+ 系列；实况板卡当前 Boot #86，故预计 **Boot #87**）成员替换生效；板卡下一次启动必须过 `192.168.50.136` 管理门。 |

---

## 1. STEP 0 —— 板卡只读核查（Boot #86）与**管理机制**结论

### 1.1 执行方式（R-06 / 低速率 / 零转录）

- 连接：ax3lab → `192.168.50.136`；凭据仅 `source ~/.ros_env`（`SSHPASS=$ROS_PASSWORD`，进程内使用，未打印、未抄写）。
- 单飞锁：`flock` `/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock`，**每个探查组一次**持锁并在退出时释放。首组 `lock_acquired=2026-12-11T16:07:21+08:00` → `lock_released=16:07:24`；第二组同样持锁（`probe2_rc=0`）。
- 每次仅在**一次 SSH 登录**内以 `;` 串联全部只读命令；dbgsh（TCP 2222）另作只读内核侧取证（4 次，均只读）。共 2 次 RouterOS 登录。
- 证据：`step0/board_routeros_step0_raw.txt`、`step0/board_routeros_step0b_raw.txt`、`step0/board_dbgsh_step0_raw.txt`、`step0/probe_meta.txt`、脚本 `step0/probe_step0.sh`、`step0/probe_step0b.sh`。

### 1.2 板卡现状（Boot #86，仍为旧 seed）

| 命令 | 关键输出 |
|---|---|
| `/system identity print` | `name: ax3-lab`（Boot #86 的 FIT 仍是旧 seed；identity 波交付晚于 #86 启动） |
| `/ip address print detail` | 仅 `0 I ;;; lab address=10.0.2.15/24 interface=*2 actual-interface=*2`（**INVALID**） |
| `/ip dhcp-client print detail` | **空** |
| `/ip route print detail` | 仅 `0 Is ;;; lab dst-address=0.0.0.0/0 gateway=10.0.2.2`（INACTIVE/STATIC） |
| `/ip ssh print` | `known-hosts-validation: no`、`host-key-type: rsa`、fingerprint `SHA256:cFkC164w…` |
| `/system resource irq rps print detail` | 仅 `0 interface=*2` |
| `/system logging action print detail` | disk action `disk-file-name="flash/log"`（built-in 动作，`*` 标记） |
| `/system logging print detail` | 规则仅 `info/error/warning→memory`、`critical→echo`；**无任何规则消费 disk 动作** |
| `/interface print detail` | `ether2`(default-name ether1/eth0)、`ether3`(default-name ether2/eth1)、`lan2/3/4`、`pon1`(eth5)、`lo`；**lan4 ifname=`eth4`**，MAC `02:DD:57:D4:B6:A4` |
| `/system routerboard print` | `model: xg-040g-md`、`firmware-type: ipq4000` |
| `/system resource print` | `total-memory: 512.0MiB`、`cpu-count: 4`、`write-sect-since-reboot: 0`、`write-sect-total: 0` |

### 1.3 管理机制（硬约束对象）——**不是 seed 配置项**

dbgsh 内核侧（只读）：

```
/proc/cmdline: ... ros.netif=eth4 ros.cpuhide=1 ros.norename=1 ros.dbgsh=2222
               ros.ip=192.168.50.136 ros.netmask=255.255.255.0 ros.gw=192.168.50.1 ...
ip -4 addr:   12: eth4: ... inet 192.168.50.136/24 brd 192.168.50.255 scope global eth4
ip route:     192.168.50.0/24 dev eth4 proto kernel scope link src 192.168.50.136
```

结论链：

1. 板卡 RouterOS 配置里**没有** 192.168.50.136：`/ip address` 仅有无效的 10.0.2.15/24，`/ip dhcp-client` 为空，`/ip route` 仅有无效/非活动的 lab 默认路由。
2. 地址/前缀/网关来源于**内核 cmdline 的 `ros.ip/ros.netmask/ros.gw` + `ros.netif=eth4`**；compat init 在 RouterOS 启动前直接对 netdev 做 `SIOCSIFADDR`/`SIOCADDRT`（源码：`opros_build/build/compat/compat_init.c` 的 `configure_net_addr()`，默认值 10.0.2.15/10.0.2.2 仅 QEMU 用；真机由 bootargs 覆盖）。
3. 因此“保持管理可达”在 seed 侧等价于：**seed 中不得出现任何会覆盖 eth4 内核地址/链路的 `/ip address`、`/ip route`、DHCP client 配置**；部署侧必须保持 FIT 的 bootargs/DTS 不变。清洁 seed 满足该条件（§5、§6）。

### 1.4 STEP 0 额外揭示的板卡运行时项（非 seed 项，见 §8）

板卡 `/export` 比 seed 多出：`/ip settings set ipv4-high-fragment-thresh=32.0MiB`、`/ipv6 settings set max-neighbor-entries=16384 min-neighbor-entries=4096 soft-max-neighbor-entries=8192`、`/interface ethernet` 两处改名（ether1→ether2、ether2→ether3）。经上述取证判定为**真机运行时硬件适配**，不是 seed 内容（§8.1）。

---

## 2. 官方默认值取证（全新 store 的 QEMU 首启，bootF）

为把“恢复官方默认”落到证据而非猜测，制作**无 store** initrd（从 identity 验证 initrd `f664ae5f…` 删除 `flashseed/store/{cfg.0000,cfg.0000.dt.bak,cchst2,echosave}`，其余字节不变）：

- `qemu/initrd-noStore.cpio` sha256 `4d67f197d0dde889713b16430f17f1a1fb31d74a9aa2256ace8c8bf8bf843e87`（104,920,536 B）。
- 全新 QEMU 首启（同一 kernel #149 `5402b2ba…`、DTB `7c1859f6…`），官方 CLI 观察（`transcripts/bootF.json`）：

| 项 | 官方内置默认值 |
|---|---|
| `/system identity` | `name: xg`（**不是** ax3-lab/OPROS；清洁 seed 显式保持 OPROS） |
| `/ip ssh` | `known-hosts-validation: yes`、`host-key-type: ed25519`、host-key-size 2048、strong-crypto no、forwarding no |
| `/system logging action` | disk 动作 `disk-file-name="log"`（非 `flash/log`、非 `disk/log`） |
| `/system logging` | info/error/warning→memory、critical→echo（与板卡一致） |
| `/export` | **空**（仅头部与 `#error exporting "/tool/traffic-generator" (timeout)`），证明上述即默认、无额外首启配置 |

该 bootF 的 bootargs 未含 `ros.ip`，console 明确 `compat: netdev eth0 10.0.2.15 netmask 255.255.255.0 gw 10.0.2.2` —— 再次证明管理地址来自 compat init/bootargs，而非 RouterOS seed。

---

## 3. 设计表：KEEP / REMOVE / RESTORE-OFFICIAL-DEFAULT

| # | 对象（当前 seed 值） | 判定 | 依据 |
|---|---|---|---|
| 1 | `/system identity set name=ax3-lab` → identity 波已为 `OPROS` | **KEEP OPROS** | 用户指令身份保持 OPROS；官方默认是 `xg`（bootF 证据），不回落默认。 |
| 2 | `/ip ssh set host-key-type=rsa known-hosts-validation=no` 中的 `known-hosts-validation=no` | **RESTORE 官方默认 `yes`** | bootF 官方默认=yes；板卡管理是**入向** SSH（RouterOS 作服务端），不依赖 RouterOS 作客户端时的 known-hosts 校验；STEP 0 未见任何依赖。 |
| 3 | `/ip ssh` 中的 `host-key-type=rsa` | **KEEP（范围外，记录待用户决策）** | 任务书仅点名恢复 known-hosts-validation；官方默认是 `ed25519`。改 host-key-type 会触发主机密钥更换，超出本波授权范围，故保持 rsa 并在 §8.3 挂账。 |
| 4 | `/ip route add comment=lab dst-address=0.0.0.0/0 gateway=10.0.2.2` | **REMOVE** | 旧 ax3-lab QEMU 时代默认路由；板卡上 INACTIVE/STATIC，且不参与管理（板卡仅有内核 on-link 路由）。 |
| 5 | `/system logging action set 1 disk-file-name=flash/log` | **REMOVE → 恢复默认 `log`** | 板卡日志规则全部指向 memory/echo，**disk 动作无消费者**；RAM-only 下无持久化意义；bootF 官方默认="log"。恢复后 `/system logging action` 段从 `/export` 消失。 |
| 6 | `/ip address add address=10.0.2.15/24 comment=lab interface=*2` | **REMOVE** | 旧 ax3-lab QEMU 时代地址；板卡 INVALID；与 lan4/eth4 管理地址无关。 |
| 7 | `/system resource irq rps add disabled=no interface=*2` | **REMOVE** | 旧 QEMU 时代 RPS 绑定；`*2` 在真机无效。 |
| 8 | `/ip dhcp-client`（seed 中不存在） | **KEEP 缺失** | STEP 0 板卡 DHCP client 为空；管理非 DHCP，192.168.50.136 由 bootargs 静态注入（§1.3）。 |
| 9 | 管理机制（`ros.ip/ros.netmask/ros.gw/ros.netif=eth4` + compat init） | **KEEP byte-exactly（seed 侧表现为“零配置”）** | 不属于 RouterOS 配置对象；清洁 seed 不含任何 address/route/dhcp，天然不干扰 eth4 内核地址。部署不得改 bootargs/DTS。 |
| 10 | `/ip settings ipv4-high-fragment-thresh=32.0MiB`、`/ipv6 settings …`、`/interface ethernet` 改名 | **OUT-OF-SEED（无 seed 动作）** | 真机运行时硬件适配，见 §8.1；不烘入 QEMU 生成的 seed，避免把板卡特定硬件调优冻结进可移植 seed。 |
| 11 | `/tool/traffic-generator` 导出超时错误 | **忽略（非 seed 项）** | 既有 roscompat 行为，ride roscompat 修复；不属配置对象。 |

CLI 采用（官方 console，bootA 实际执行，`transcripts/bootA_apply_cmds.json`）：

```
/ip route remove [find where comment="lab"]
/ip address remove [find where comment="lab"]
/system resource irq rps remove [find]
/system logging action set 1 disk-file-name=log
/ip ssh set known-hosts-validation=yes
/system identity set name=OPROS
```

---

## 4. STEP 2 —— 官方路径重生成（QEMU，零二进制手术）

- 基准 initrd：`identity_opros_20261211/qemu/initrd-boot2-opros.cpio`（sha `f664ae5f4c844cbdaf8af381bde7911988f5c5f7b8f30a62e14e64e6cebf0d74`），其 `flashseed/store/cfg.0000` 与 `.dt.bak` 均为当前 seed `8672787e…`（与任务书输入逐字节一致）。
- QEMU：kernel #149 sha `5402b2ba…e91f651ea`、DTB `7c1859f6…`、2G/2C、自有端口 35485(SSH)/35493(dbgsh)、MAC `52:54:00:12:34:7b`、virtio-blk 裸盘导出（`qemu/run_qemu.sh`、`evidence/bootA-cmd.txt`）。
- 官方 CLI 应用 §3 的 6 条命令（均无 failure/bad parameter 回显，输出为空）；`/export` 设计态：

```
/ip ssh
set host-key-type=rsa
/system identity
set name=OPROS
#error exporting "/tool/traffic-generator" (timeout)
```

- sstore 提交：活动 store 为 `/flashseed/store/cfg.0000`，**16784 B**，sha256 `76a52420e3319843b0f255c8a2f9f5c791d212bdbcfdef870667cdc4aad488d5`；旧 `.dt.bak` 仍为 `8672787e…`。
- 导出：guest 内 `dd if=/flashseed/store/cfg.0000 of=/dev/vda bs=4096 conv=fsync`，宿主读回前 16784 B，sha256 与 guest 侧一致（`evidence/bootA-storeout.img`）。
- 打包：按 identity 波同法把**官方生成的活动 store 原样**同时放到 provisioning 位名 `cfg.0000` 与 `cfg.0000.dt.bak`（孪生同内容不变量；仅文件命名/复制，内容零改动）。

**新 seed 对（交付）**：

| 文件 | 大小 | sha256 |
|---|---|---|
| `seed/cfg.0000` | 16784 B | `76a52420e3319843b0f255c8a2f9f5c791d212bdbcfdef870667cdc4aad488d5` |
| `seed/cfg.0000.dt.bak` | 16784 B | `76a52420e3319843b0f255c8a2f9f5c791d212bdbcfdef870667cdc4aad488d5` |

---

## 5. STEP 3 —— 二次启动验证（全新 QEMU，两次）

- 验证 initrd：`qemu/initrd-bootB-seedclean.cpio` sha256 `2385ecd47e9bba6f73635c687ef9a39f7880baef8a269fad16e8c50c52f63372`（105,022,240 B）；cpio 成员核验：`flashseed/store/cfg.0000` 与 `.dt.bak` 均 `76a52420…`（`echosave` 保持基线 `e1cf579c…`，`cchst2` `ac1ee3d5…`）。
- 启动 B（端口 35486/35494）与重复启动 B2（35487/35495）：`/system identity print` → **`name: OPROS`**；`/ip ssh print` → `known-hosts-validation: yes`、`host-key-type: rsa`；`/system logging action print detail` → `disk-file-name="log"`；`/ip address`/`/ip route`/`/system resource irq rps`/`/ip dhcp-client` 均为空。
- **归一化 diff（仅导出头时间戳注释行归一）**：

  - 设计态（bootA 应用后）vs 新 seed 首启（bootB）：**0-diff**
    （`evidence/diff_design_vs_final.norm.diff` 为空文件；两侧归一化 sha 同为 `096c3554…`）。
  - 旧 seed（`8672787e…`，取 identity 波 boot2 同 seed 导出 `identity_boot2.json#/export`）vs 新 seed：**恰为预期变更**（`evidence/diff_oldseed_vs_newseed.norm.diff`）：

```
--- oldseed
+++ newseed
@@ -4,15 +4,7 @@
 # model = xg-040g-md
 # serial number = 
 /ip ssh
-set host-key-type=rsa known-hosts-validation=no
-/ip route
-add comment=lab dst-address=0.0.0.0/0 gateway=10.0.2.2
+set host-key-type=rsa
 /system identity
 set name=OPROS
-/system logging action
-set 1 disk-file-name=flash/log
 #error exporting "/tool/traffic-generator" (timeout)
-/ip address
-add address=10.0.2.15/24 comment=lab interface=*2 network=10.0.2.0
-/system resource irq rps
-add disabled=no interface=*2
```

- 首启 store 结构化重写（预期，identity 波同现象）：活动 `cfg.0000` 16784 → **17396 B**（bootB `cdba0d54…`；bootB2 `3d20bb66…`，逐次因 echosave/startcount 再生而内容不同，大小与语义稳定）；`cfg.0000.dt.bak` 保持交付 `76a52420…`；`cchst2` `ac1ee3d5…`；`echosave` 系统再生（B `115a2ae2…`，B2 `2ae06f7b…`）。两次 `/export` 均与设计 0-diff，identity 均 OPROS。
- 证据：`transcripts/bootB.json`、`transcripts/bootB2.json`、`evidence/bootB2_store_cmdline_addr.txt`、`evidence/export_newseed_final.rsc`。

---

## 6. 管理机制保持性论证（硬约束）

1. **机制不在 seed**：板卡管理地址 192.168.50.136/24 与 on-link 路由由 cmdline `ros.ip/ros.netmask/ros.gw/ros.netif=eth4` + compat init 在 RouterOS 启动前设置（§1.3）。
2. **seed 无覆盖项**：新 seed `/export` 不含 `/ip address`、`/ip dhcp-client`、`/ip route` 任何记录（§5），因此不存在“RouterOS 配置把 eth4 地址/路由撤掉”的路径。
3. **与 seed 无关的对照**：bootB 的 QEMU cmdline 无 `ros.ip`，内核 eth0 仍获得 compat 默认 `10.0.2.15/24` + connected route，而 RouterOS 配置为空 —— 地址注入完全由 bootargs/compat 完成，seed 只承载 RouterOS 配置。
4. **上板门**：部署后必须在下一个 Boot 实测 192.168.50.136（§7），作为机制保持的最终判定。

---

## 7. 部署说明（下一个 FIT；Boot #85+ 系列 / 实况预计 Boot #87）

- 生效方式：下一个 FIT 装配时，仅按 cpio 成员路径替换 initrd（ramdisk）内两个文件：
  - `flashseed/store/cfg.0000` ← `seed/cfg.0000`
  - `flashseed/store/cfg.0000.dt.bak` ← `seed/cfg.0000.dt.bak`
  - 两者同内容：sha256 `76a52420e3319843b0f255c8a2f9f5c791d212bdbcfdef870667cdc4aad488d5`（16784 B）。
- 其余一律不动：kernel/fdt/ITS、`flashseed` 其它成员（`cchst2`/`echosave`/`logs/` 等，由系统再生）、以及 **U-Boot 瞬态 bootargs（`ros.ip=192.168.50.136 ros.netmask=255.255.255.0 ros.gw=192.168.50.1 ros.netif=eth4`）与 DTS** —— 这是管理可达机制的载体，任何构建脚本不得改动/覆盖。
- 板卡现状提示：当前 Boot #86 仍为旧 seed（identity `ax3-lab`）；本波交付的 clean seed 尚未上板，不能把 #86 现状当作交付态。
- **Boot 门（强制）**：使用 clean seed 的下一次启动（任务书称 Boot #85+ 门；实况为下一个 FIT，预计 Boot #87）必须验证：
  1. `ping -c 3 192.168.50.136` 3/3；TCP 22/8291 开放；SSH 管理登录成功（走 lan4/eth4）。
  2. dbgsh：`/proc/cmdline` 仍含 `ros.ip=192.168.50.136` 与 `ros.netif=eth4`；`ip -4 addr` 中 `eth4` 为 `192.168.50.136/24`。
  3. RouterOS：`/system identity print`=`OPROS`；`/export` 与本报告设计态一致（无 lab 残留）；`/ip dhcp-client print` 为空。
  4. 失败回退：串口恢复 / 重新 TFTP 上一 FIT（RAM-only，不写 flash、不 saveenv），并将该 Boot 记为 FAIL 后回滚本 seed。

---

## 8. 未纳入 seed 的观察项 / 边界（S-13）

### 8.1 真机运行时硬件适配项（非 seed，预期复现）

`/ip settings set ipv4-high-fragment-thresh=32.0MiB`、`/ipv6 settings set max-neighbor-entries=16384 min-neighbor-entries=4096 soft-max-neighbor-entries=8192`、`/interface ethernet` 的 ether1→ether2 / ether2→ether3 改名。判定依据：

- 板卡 initrd 与 QEMU initrd 的官方用户态与 seed **逐字节相同**（`ros/nova/lib/console/1073741824.mem` `77810ccc…`、`ros/nova/bin/net` `fc7ab1e5…`、`loader` `50089c18…`、`sstore` `7d748854…`、`flashseed/defconf-custom` `41e184b0…`、`rosmode.msg` `1551d5e4…`、seed `b367ad15…`），排除 initrd 内容差异；
- 同一 seed 的 QEMU 启动无这些项；全新 store 的 QEMU 首启 `/export` 为空；板卡（512 MiB/4 CPU）每次 RAM-only 启动都稳定出现（write-sect 0/0），且自 board30/31 起的历次板卡导出均有它们；
- 这不是 QEMU 时代遗留，而是官方 RouterOS 在真机硬件上运行时的适配写入；**不烘入 seed**、也不从板卡删除，下一次真机启动会照常复现。

### 8.2 QEMU 设备缓存残留（交付 seed 内，已记录）

交付 store 的 `net/devices` 缓存仍含 QEMU 虚拟设备串（`a003e00.virtio_mmio0`、MAC `52:54:00:12:34:7b`；历史 `a003c00.virtio_mmio0`/`52:54:00:12:34:56` 亦在）。理由与现状：由官方 sstore 在 QEMU harness 内写入；官方 CLI 无法删除“幽灵缓存设备”，二进制手术被 S-10 禁止；真机已验证可容忍同类条目（板卡 live store `cfg.0001` 仍保留 `a003c00.virtio_mmio0`/`52:54:00:12:34:56` 且运行正常）。如需清零，需另立波次在真机以官方方式重建 store（本波未授权）。**用户决策项。**

### 8.3 `host-key-type=rsa`

保持 rsa（非官方默认 ed25519，§2）。任务书仅授权恢复 `known-hosts-validation`；改 host-key-type 会更换 SSH 主机密钥，影响面超出本波，记录待用户裁定。

### 8.4 其它

- `/tool/traffic-generator` 导出超时：roscompat 既有行为，非 seed 项。
- 板卡 `/ip service`（ssh/winbox/api 等默认启用状态）不是导出对象，非 seed 项。
- 板卡 identity 仍 `ax3-lab` 仅因 Boot #86 FIT 旧于 identity 交付；clean seed 自带 `OPROS`。

---

## 9. 证据与哈希（详见本目录 `SHA256SUMS`）

| 类别 | 文件 | sha256（前缀） |
|---|---|---|
| 新 seed 对 | `seed/cfg.0000`、`seed/cfg.0000.dt.bak` | `76a52420…`（16784 B，二者同） |
| 验证 initrd | `qemu/initrd-bootB-seedclean.cpio` | `2385ecd4…`（105,022,240 B） |
| 空 store initrd | `qemu/initrd-noStore.cpio` | `4d67f197…`（104,920,536 B） |
| STEP 0 | `step0/board_routeros_step0_raw.txt` / `…step0b_raw.txt` / `board_dbgsh_step0_raw.txt` | `0c899b50…` / `88b55246…` / `92f86a27…` |
| 旧 seed 参照导出 | `evidence/export_oldseed_ref.rsc` | `d5c95a2a…` |
| 设计态导出 | `evidence/export_design_bootA.rsc` | `d068a45b…` |
| 新 seed 首启导出 | `evidence/export_newseed_final.rsc` | `53ddc264…` |
| 设计 vs 首启 diff | `evidence/diff_design_vs_final.norm.diff` | 空文件（0-diff） |
| 旧 vs 新 itemized diff | `evidence/diff_oldseed_vs_newseed.norm.diff` | `5b349a3c…` |
| 生成导出磁盘 | `evidence/bootA-storeout.img` | `dce8993e…` |
| B2 store/cmdline/eth4 证据 | `evidence/bootB2_store_cmdline_addr.txt` | `590ce57a…` |
| 驱动/脚本 | `qemu/*.py`、`qemu/run_qemu.sh`、`step0/*.sh` | 见 SHA256SUMS |

说明：QEMU harness 的 ros_pty 会话日志因二进制模式写入失败而为空，已删除；权威捕获为各 `boot*.json`/`*_raw.txt`（见 `transcripts/HARNESS_NOTES.txt`）。旧 seed 的前置导出取自 identity 波同 seed（`8672787e…`）的 `identity_boot2.json#/export`，与 bootA 前置状态一致。

---

## 10. 环境与清理

- 本波 QEMU：bootF pid 1333327、bootA pid 1340458、bootB pid 1344185、bootB2 pid 1350265；均在取证后停止，端口 3548x/3549x 已释放。
- 未触碰其它常驻 QEMU（pid 905549 AX3-NPK、1291501 gb1a、1299901 roscompat4631）。
- STEP 0 之外无任何板卡操作；未写 flash/NAND/UBI；未 `saveenv`；未 commit。
