# XG-040G-MD 默认身份 OPROS 重生成（identity_opros_20261211）

日期：2026-12-11　范围：QEMU only（无板卡操作、无 commit）

## 结论

- **PASS**。RAM-only 启动默认 RouterOS 身份 `ax3-lab` → `OPROS`。
- 新 seed 的 `cfg.0000` 与 `cfg.0000.dt.bak` 均为 14589 B，
  sha256 `8672787e927d1cdad9c07603b8456389a642aed4e9a08b16b4141cb2818b85ee`（二者逐字节一致）。
- 由 QEMU 内**官方 CLI** 生成，零二进制手术（未手改 store blob，遵守 S-10）。
- 全新 QEMU 二次启动验证：`/system identity print` → `name: OPROS`；
  `/export` 与旧 seed 启动对比，归一化后**唯一差异为 identity 行**。

## 机制（既有事实，本波复核）

- 身份存于 initrd 的 `flashseed/store/cfg.0000`（二进制 RouterOS 配置存储），
  `cfg.0000.dt.bak` 为同内容孪生备份；每次 RAM-only 启动由 compat init 将
  `/flashseed/store` 提供给 RouterOS store。
- QEMU 内实测：`/flashseed/store/cfg.0000` 与 `/ros/flash/rw/store/cfg.0000`
  为同一 inode（bind），运行中的 live store 即 flashseed 目录（initramfs，RAM）。
- 原 seed 来源为旧 ax3-lab（QEMU 时代）捕获：`cfg.0000` = `cfg.0000.dt.bak`
  = sha256 `b367ad1529dc9ef3a7a0538c73688e4f02370db6602a1999ae94c0ddc58b7606`（18440 B）。
  启动前核验三处字节一致：`/tmp/id_hunt/flashseed/store/`、Boot #84 root、
  oam_tab v16 initrd 成员（全部 b367ad15…）。

## 重生成方法（官方 CLI，零二进制改造）

1. 全栈 QEMU 复用 `oam_tab_20261210_work` 配方：kernel #149
   sha `5402b2ba…e91f651ea`、DTB `7c1859f6…2e049d14`、基线 initrd
   `e221d9ed2eec6e2abb7da880faca6137f5fe33445f902e7e67d8a62b43e0208d`；
   自有实例端口 353xx，另加 virtio-blk 裸盘 `/dev/vda` 用于导出（内核 CONFIG_VIRTIO_BLK=y）。
2. 以当前 seed 启动 RouterOS，SSH（hostfwd 35384）+ pty 驱动登录 admin，
   先记录 `/system identity print` → `name: ax3-lab`。
3. 官方 CLI 执行：`/system identity set name=OPROS`
   （字面 `/system identity set OPROS` 在 RouterOS 命令模式被解析为参数，
   报 `bad parameter OPROS`；属性式 `name=OPROS` 为同一官方 CLI 的规范写法），
   随后 `/system identity print` → `name: OPROS`。
4. sstore 官方提交：运行中 store 发生写盘轮转，新活动文件为 `cfg.0001`
   （14589 B，sha `8672787e…`），原 `cfg.0000` 被移除；`cfg.0000.dt.bak`
   保持原 seed `b367ad15…`。
5. 经 guest 内 `dd` 写 `/dev/vda`、宿主读回的方式导出
   `cfg.0001` / `cfg.0000.dt.bak` / `echosave` / `cchst2`（无 scp/9p 依赖）。
6. 交付打包：把官方生成的活动 store（`8672787e…`）同时放在 provisioning 位名
   `cfg.0000` 与 `cfg.0000.dt.bak`，保持原 seed 的“孪生同内容”不变量；
   仅文件命名/复制，内容零改动。

## 二次启动验证（round-trip）

- 用新 pair 重建 initrd：`qemu/initrd-boot2-opros.cpio`
  sha256 `f664ae5f4c844cbdaf8af381bde7911988f5c5f7b8f30a62e14e64e6cebf0d74`
  （105,017,856 B）；成员 `flashseed/store/cfg.0000` 与 `cfg.0000.dt.bak`
  均为 `8672787e…`（与交付 seed 逐字节一致）。
- 全新 QEMU 启动：`/system identity print` → **`name: OPROS`**。
- `/export` diff（旧 seed 首启 vs 新 seed 启动；导出头时间戳注释行归一化）：

```
 /system identity
-set name=ax3-lab
+set name=OPROS
```

  原始 diff 另含首行 `# 2026-11-18 12:16:34 by RouterOS 7.26beta7` →
  `# 2026-11-18 12:13:58 ...`：导出头时间戳注释（guest 时钟由 store 内时间派生），
  非配置对象。
- 反向对照：boot1 官方 set 后的 `/export` 与 boot2 `/export` 归一化后 **0-diff**
  （原始仅时间戳行不同），证明新 seed 精确复现 set 后的运行态。
- 首启 store 稳定性：boot2 首启对 `cfg.0000` 做结构化重写
  （14589 → 15201 B，sha `4f3a69ba…`），但其字符串集合与交付 seed **0 新增**；
  `.dt.bak` 保持 `8672787e…`，`cchst2` 不变 `ac1ee3d5…`，`echosave` 由系统再生为
  `2ae06f7b…`。该首启重写对原 seed 同样存在（18440 → 20892，`864f0ae8…`），
  身份与 `/export` 不受影响。

## seed 内容清单（/export 顶层对象；本波除 identity 外未改动）

- `/ip ssh`：`set host-key-type=rsa known-hosts-validation=no`
- `/ip route`：`add comment=lab dst-address=0.0.0.0/0 gateway=10.0.2.2`
  （静态；当前 I/INACTIVE）
- `/system identity`：`set name=OPROS`（本波唯一变更）
- `/system logging action`：`set 1 disk-file-name=flash/log`
- `/ip address`：`add address=10.0.2.15/24 comment=lab interface=*2 network=10.0.2.0`
  （静态；当前 I/INVALID）
- `/system resource irq rps`：`add disabled=no interface=*2`
- 导出时 `/tool/traffic-generator` 超时（`#error exporting ...`，既有行为）。
- 头信息：`software id = IEMK-2YU4`、`model = xg-040g-md`、`serial number =`（空）。

说明：10.0.2.15/24、默认路由 10.0.2.2、irq-rps `*2` 均为旧 ax3-lab（QEMU 时代）遗留配置；
原 seed 已含 QEMU 硬件缓存串（`a003c00.virtio_mmio0`、MAC `52:54:00:12:34:56`），
新 store 另含本次 harness 的 `a003e00.virtio_mmio0`/MAC `52:54:00:12:34:7b`。
是否 rebase 由用户后续决定；本波未改。

## 部署（下一个 FIT，Boot #85+）

- Boot #84（在飞）保持旧 seed；新 seed 随下一个 FIT 构建（Boot #85+）生效。
- FIT 装配时按 cpio 成员路径替换两个文件：
  - `flashseed/store/cfg.0000` ← 本目录 `seed/cfg.0000`
  - `flashseed/store/cfg.0000.dt.bak` ← 本目录 `seed/cfg.0000.dt.bak`
  - 两者相同：sha256 `8672787e927d1cdad9c07603b8456389a642aed4e9a08b16b4141cb2818b85ee`（14589 B）。
- 其他 `flashseed` 文件（`cchst2`/`echosave`/`logs/` 等）无需替换：
  boot2 用旧 `echosave` 启动成功，系统自行再生（`2ae06f7b…`）。
- 首启时 store 的结构化重写属正常现象（原 seed 同样发生），identity 与 `/export` 不受影响。

## 证据与哈希

- `seed/cfg.0000`、`seed/cfg.0000.dt.bak`：`8672787e…`（14589 B）；`seed/SHA256SUMS`。
- `qemu/initrd-boot2-opros.cpio`：`f664ae5f…`（验证用新 seed initrd）。
- `evidence/live_pre_cfg.0000`：`864f0ae8…`（boot1 set 前 live store，20892 B）。
- `evidence/new_cfg_active`：`8672787e…`（boot1 set 后官方活动 store，14589 B）。
- `evidence/new_dt.bak`：`b367ad15…`；`evidence/new_echosave`：`2ae06f7b…`；`evidence/new_cchst2`：`ac1ee3d5…`。
- `evidence/boot2_postboot_cfg.0000`：`4f3a69ba…`（boot2 首启后 store 重写形态，15201 B）。
- `evidence/export_diff_before_vs_boot2.txt`（归一化，仅 identity 行）及 `_raw.txt`（另含头时间戳）。
- `evidence/boot1-cmd.txt` / `boot2-cmd.txt`：kernel/DTB/initrd sha 与本实例参数；`boot1-console.log` / `boot2-console.log`。
- `transcripts/identity_before.json`、`identity_set.json`（字面形式失败记录）、`identity_set2.json`（成功）、`identity_boot2.json`、`inventory_boot2.json` 及 raw。
- 目录级 `SHA256SUMS` 覆盖以上全部交付物。

## 环境与清理

- 自有 QEMU：boot1 pid 1251302、boot2 pid 1265772；验证完成后均已停止，未触碰其他常驻 QEMU（pid 905549）。
- 全程未进行板卡操作、未写 flash、未 commit。
