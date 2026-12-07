# mesh 0x89f1 台账行复验上板 Runbook（Boot #53 预留）

- 目标台账行：`WP12S11R10-MESH-SEQNUM`（当前 E，第 1464 行）
- 目标：以**行为等价**方式复验并翻 PASS；**不改任何驱动/后端代码**
- 关联行：`WP12S11R12-MESH`（PASS，第 1472 行；其 note 中“0x89f1 后端未实现”由新行一并更正，旧行不改）
- 依据：`$S/mesh_89f1/recon_20261207.md`（sha256 `a3427b12…`）
- 本 runbook 为 RAM-only；板卡上电与断电纪律、单飞锁、write-sect 0/0 均沿用既有 campaign 规定。

---

## 0. 边界与红线

1. **RAM-only**：工具与模块只放 `/tmp`（tmpfs）或 initrd 成员；不写 flash，不改分区，不动官方文件。
2. **不加载 `m89f1_qemu.ko`**：该模块仅用于 QEMU 合成 switch 端口；上板加载会创建 `switch7` 假设备，禁止。
3. **不改冻结模块**：`switch.ko`、`en7581_fp.ko`、`packet_hook.ko`、`phy_helper.ko`、`mesh.ko` 均保持 Boot #51 交付身份。
4. **不新增内核状态**：0x89f1 的语义是只读 getter；不要试图让 daemon 的 set 请求“成功”（已由 recon §9.2 否决）。
5. **凭据零落盘**：文件传输/登录沿用 campaign 的 `rosenv.sh`/`ros_serial.py` 进程内派生规则；本文件不包含任何口令。
6. **本波不追加台账**：文末草稿仅供后续波次执行；执行前需再次核对证据齐全。

---

## 1. 物料与身份（上板前逐项核对）

| 物料 | 路径（板上） | sha256 | 大小 | 说明 |
|---|---|---|---:|---|
| m89f1（32 位 ARM 静态） | `/tmp/m89f1` | `235107b1314aef11a83c39fb54f0a2e942b34bb5eea03d98b8f1e7e28b018bd3` | 4,215,796 | **主用**；与官方 32 位 daemon 同为 compat ifreq（0x20 B） |
| m89f1.aarch64（64 位静态） | `/tmp/m89f1.aarch64` | `a52e35cec08fbb1373b7850a103f10d5489519e6630da73796db1c41c865a2fe` | 284,464 | 可选；native ifreq（0x28 B）对照 |
| m89f1_probe.ko | `/tmp/m89f1_probe.ko` | `b982b92d235488dc9af143ece2fed465ff20f0dc612500dd5ca8bf6de2e9b741` | 59,624 | kretprobe；vermagic `6.18.60 SMP mod_unload aarch64` |
| kprobe_tracefs_m89f1.sh | `/tmp/kprobe_tracefs_m89f1.sh` | `78a36a675c10009e2bc762f03a51edf1e759f2280b64bbbaa3c7c63b61095cf9` | 2,027 | tracefs 后备（模块不可加载时） |

板端环境身份（必须与 Boot #51 一致）：

| 项 | 期望 |
|---|---|
| 内核 | #147，`Image.gz` sha256 `1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5`；`uname -a` 含 `6.18.60 #147` |
| `switch.ko` | sha256 `678f0e0d5a411cc49843566a5879099691b66d1dbcebfee0603ebe727aa9f039`，549,336 B |
| `en7581_fp.ko` | sha256 `9b87d899dc4f8bf8e383cb7db14ea0dd5f8aa4edf1cc3c73599b973f1eaa6450` |
| `packet_hook.ko` / `phy_helper.ko` | 已加载；`/proc/modules` 中 `switch` 的 refcount ≥1（en7581_fp 引用） |
| `mesh.ko`（仅 daemon 观测需要） | sha256 `f12cb6d77b031159719c316db7a661ae95a527717f913dc310657d69a5f861b4` |
| 拓扑 | lan2 ↔ lan3 短接在位；管理口可用；官方 mesh daemon 可用 |
| 纪律 | `write-sect` 0/0；无 flash 写；断电 ≥32 s 的收尾规定不变 |

---

## 2. 工具上板（RAM-only）

主路径（推荐）：用 campaign 既有 mgmt 通道把 4 个文件传到 `/tmp`，在板上校验：

```sh
sha256sum /tmp/m89f1 /tmp/m89f1.aarch64 /tmp/m89f1_probe.ko /tmp/kprobe_tracefs_m89f1.sh
chmod +x /tmp/m89f1 /tmp/m89f1.aarch64 /tmp/kprobe_tracefs_m89f1.sh
```

四个哈希必须与 §1 完全一致；不一致则停止并重新传输，不带着错误物料继续。

备选路径：把 4 个文件作为 initrd 的新增成员（只加成员，不改官方成员），member 名分别为
`ros/m89f1`、`ros/m89f1.aarch64`、`ros/m89f1_probe.ko`、`ros/kprobe_tracefs_m89f1.sh`。
initrd 改动属纯数据新增，仍为 RAM-only；不得替换任何官方成员。

---

## 3. 上板前检查（不改状态，只读）

```sh
uname -a
cat /proc/modules | grep -E '^(switch|en7581_fp|packet_hook|phy_helper|mesh) '
sha256sum /lib/modules/6.18.60/drivers/net/switch.ko 2>/dev/null || true
grep -E 'switch_port_siocdevprivate|switch_ioctl' /proc/kallsyms
cat /sys/kernel/fp_dump 2>/dev/null | head -5
```

判读：

- `switch` 必须在列且被 `en7581_fp` 引用；
- `/proc/kallsyms` 应出现（名字可见即可，地址是否置零不影响名字）：
  - `t switch_port_siocdevprivate [switch]`
  - `T switch_ioctl [switch]`
- 若两个符号都不可见，先不要 insmod 探针模块，直接走 §4 的 tracefs 后备并记录 `kallsyms` 证据。

---

## 4. 加载 kprobe 探针（在 switch.ko 之后）

```sh
insmod /tmp/m89f1_probe.ko
dmesg | grep M89F1 | tail -n 10
```

期望（示例，地址随 KASLR 变化）：

```
M89F1 probe tag=port sym=switch_port_siocdevprivate cmd_arg=3 addr=<addr>
M89F1 probe tag=master sym=switch_ioctl cmd_arg=2 addr=<addr>
M89F1 probe ready port=1 master=1
```

说明：端口处理器签名 `switch_port_siocdevprivate(dev, ifr, data, cmd)`，cmd 在 x3（`cmd_arg=3`）；主设备 `switch_ioctl(dev, ifr, cmd)`，cmd 在 x2（`cmd_arg=2`）。QEMU 已实证该符号解析在不启用 `CONFIG_KALLSYMS_ALL` 的 #147 上可用（`kallsyms_lookup_name()` 会回退到模块符号表）。

失败处置：

- `insmod` 返回 `-ENOENT`/`Unknown symbol`：改用 tracefs 后备（该脚本的 `module:symbol` 语法沿用既有 ppp 战役证据；本波 QEMU 只实测了模块路径，后备路径未实测——执行结果须原样归档）：

```sh
/tmp/kprobe_tracefs_m89f1.sh setup
# 触发后：
/tmp/kprobe_tracefs_m89f1.sh dump
/tmp/kprobe_tracefs_m89f1.sh clear
```

- 必须 `mount -t tracefs nodev /sys/kernel/tracing` 且确认 `kprobe_events` 可写；**禁止**写 `buffer_size_kb`（Boot #23 OOM 教训）。

---

## 5. 建立 mesh 拓扑并触发 daemon

```sh
/interface mesh add name=m89f1a
/interface mesh port add interface=lan2 mesh=m89f1a
/interface mesh port print detail
/interface ethernet print detail where name=lan2
```

期望：

- `port-type=auto`，`active-port-type=ethernet-bridge`（与 Boot #51 同型）；
- `ether1`/`lan2` 详情中 `switch=switchX`；记下 `X`（**实际值以本板为准，0/1 均可能**）。

触发 daemon 的 0x89f1 路径：`/interface mesh port add` 成功后的端口激活/seq 传播会走到 `FUN_0001c190`/`FUN_000153f4`。若探针已加载，dmesg 中应尝试捕获 `cmd=0x89f1` 的调用；若没有捕获，不等于失败（recon §10.4 P5 口径），继续 P1–P4。

---

## 6. 工具执行与期望（核心判据 P1–P3）

用 32 位 ARM 工具（与官方 daemon 同 ABI）：

```sh
/tmp/m89f1 inline lan2 0
/tmp/m89f1 inline lan2 1
/tmp/m89f1 ptr lan2
/tmp/m89f1 ptr switchX
```

| # | 命令 | 期望输出 | 判读 |
|---|---|---|---|
| P1 | `inline lan2 0` | `mode=inline ifname=lan2 value=0 rc=-1 errno=22 abi=32 ifreq_size=32` | 内联值 0 → ifr_data=NULL → `-EINVAL` |
| P2 | `inline lan2 1` | `mode=inline ifname=lan2 value=1 rc=-1 errno=22 abi=32 ifreq_size=32` | 内联小整数 → copy_from_user 失败 → `-EINVAL` |
| P3a | `ptr lan2` | `mode=ptr ifname=lan2 rc=0 errno=0 out0=X out1=0 abi=32 ifreq_size=32` | 8 B 描述符有效；端口 getter 回写 `{switch_index,arg}` |
| P3b | `ptr switchX` | `mode=ptr ifname=switchX rc=0 errno=0 out0=X out1=0 abi=32` | 主设备路径与端口一致 |

补充（可选，用于负面对照与 native ABI）：

```sh
/tmp/m89f1 inline <非 switch 网口> 0     # 期望 rc=-1 errno=95 (EOPNOTSUPP)
/tmp/m89f1 ptr <非 switch 网口>          # 期望 rc=-1 errno=95
/tmp/m89f1.aarch64 inline lan2 0         # 期望 errno=22, abi=64 ifreq_size=40
/tmp/m89f1.aarch64 ptr lan2              # 期望 rc=0 out0=X out1=0, abi=64 ifreq_size=40
```

**判据口径（与 recon 一致）**：

- P1/P2 若返回 95 而不是 22，说明目标网口没有 `ndo_siocdevprivate`（不是 frozen switch 端口），先查 `switch=` 归属，不要误判 PASS；
- P3 的 `out0` 必须等于 CLI 中 `switch=switchX` 的 `X`，且 `out1=0`；端口与主设备两次 `out0` 必须相等；
- `arg` 由用户描述符第二字给出，工具以全零描述符调用，故 `out1=0`；
- **不要**因为 daemon 的 set 请求失败而判 E：这正是官方行为（recon §5/§10）。

---

## 7. kprobe 判读（P5）

工具调用本身必然产生可判读事件：

```sh
dmesg | grep M89F1 | tail -n 80
```

期望（逐条对应 §6）：

```
M89F1 enter tag=port dev=lan2 cmd=0x89f1 ... arg2=0x0
M89F1 ret   tag=port dev=lan2 cmd=0x89f1 rc=-22 (0xffffffea)
M89F1 enter tag=port dev=lan2 cmd=0x89f1 ... arg2=0x1
M89F1 ret   tag=port dev=lan2 cmd=0x89f1 rc=-22 (0xffffffea)
M89F1 enter tag=port dev=lan2 cmd=0x89f1 ... arg2=<user ptr>
M89F1 ret   tag=port dev=lan2 cmd=0x89f1 rc=0
M89F1 enter tag=master dev=switchX cmd=0x89f1 ... arg2=0x89f1
M89F1 ret   tag=master dev=switchX cmd=0x89f1 rc=0
```

daemon 触发（`/interface mesh port add`）的附加期望：出现 `tag=port ... cmd=0x89f1 ... rc=-22` 条目。若没有出现，在证据中写“daemon 路径未观测到”，P5 记为“未观测”，**不因此判 E**（recon §10.4 末段）。

卸载时：

```sh
rmmod m89f1_probe
dmesg | tail -n 3        # M89F1 probe exit hits=<N> rets=<N>
```

命中/返回计数应 ≥ 工具调用次数（每形态 1 次 entry + 1 次 ret）。

---

## 8. 数据面回归（参考 Boot #51，P4）

若本波同时要求数据面复核（默认引用 Boot #51 基线，不重复全量）：

```sh
/ip address add address=192.168.111.1/24 interface=m89f1a
/interface mesh add name=m89f1b
/interface mesh port add interface=lan3 mesh=m89f1b
/ip address add address=192.168.111.2/24 interface=m89f1b
/ping 192.168.111.2 count=5
/interface mesh print detail
/tool sniffer quick interface=lan2
```

判据同 Boot #51：双向 ICMP 5/5；mesh stats/FDB 增长；sniffer 见 0x9aaa；daemon 存活；`dmesg` 无 oops/WARN。0x9aaa 的 seq 来自 mesh.ko FDB `seq_tx`，与 0x89f1 无关（recon §6.2）。

---

## 9. 证据归档（后续波次）

`$S/mesh_89f1/accept_<boot>/`：

- `cli_transcript.txt`：§3/§5/§6/§8 的命令与输出
- `m89f1.out`：两种形态 × 两种 ABI 的完整输出
- `kprobe_trace.txt`：`dmesg | grep M89F1` 原文
- `dmesg.txt`、`/proc/kallsyms` 片段、模块身份 `sha256sum`
- `ledger_append.json`：§10 草稿（由后续波次填写实际 time/evidence_dir 后追加）
- `SHA256SUMS`、`SHA256SUMS.check`

---

## 10. 台账追加草稿（**本波不追加**）

append-only 追加同 id 新行（latest-by-id 生效）；旧行 1464/1472 不改：

```json
{"id": "WP12S11R10-MESH-SEQNUM", "path": "interface/mesh (0x89f1)", "action": "Boot #53 mesh 0x89f1 行为等价复验（REA 前提修正后）", "applicability": "Y", "status": "PASS", "note": "官方 0x89f1 语义=switch_index 只读 getter（端口 switch_port_ioctl_private、主设备 switch_ioctl；REA ev_02104010…/ev_917778b5…），不是 mesh local-seqnum setter；官方 daemon 的内联 seqnum 参数在 compat ifreq +0x10 被 get_user_ifreq 解释为 ifr_data 指针，官方与我方均 -EINVAL(22) 且被 daemon perror 容忍；核内无 seqnum 状态、无 TX 副作用（0x9aaa seq 来自 mesh.ko FDB seq_tx）。后端 delta=0，frozen switch.ko 已逐指令一致。板级：m89f1 inline lan2 0/1 => rc=-1 errno=22；ptr lan2/switchX => rc=0 out={switch_index,0}（两路径一致，out0=X）；kprobe 观测 cmd=0x89f1 到达且 ret=-22/0；数据面同 Boot #51。原 WP12S11R12-MESH note 中“0x89f1 后端未实现”表述以此行为等价结论更正。", "failures": [], "ops": 0, "time": "<board-wave-time>", "campaign": "726", "batch": "WP12S11R10", "evidence_dir": "$S/mesh_89f1/accept_<boot>"}
```

---

## 11. 收尾（RAM-only）

```sh
rmmod m89f1_probe 2>/dev/null
rm -f /tmp/m89f1 /tmp/m89f1.aarch64 /tmp/m89f1_probe.ko /tmp/kprobe_tracefs_m89f1.sh
rm -f /tmp/kprobe_events.bak 2>/dev/null
# 确认无 flash 变化、无残留：
# - 由 campaign 既有 cleanup 脚本执行；write-sect 仍 0/0
```

不加载 qemu harness、不写 flash、不保留 /tmp 之外的文件。

---

## 12. 异常处置速查

| 现象 | 含义 | 处置 |
|---|---|---|
| `inline lan2` 返回 95 | lan2 无 `ndo_siocdevprivate`，不是 switch 端口 | 查 `switch=` 归属；换正确端口；不要判 PASS |
| `inline lan2` 返回 19 | 名字不存在/接口未就绪 | 查 CLI 名称与 netdev 列表 |
| `ptr` 返回 14 (EFAULT) | 描述符地址不可读（工具/ABI 问题） | 确认用的是 §1 的二进制；重跑 |
| `ptr` 返回 0 但 `out0≠X` | switch_index 与命名不符 | 记录实际值，回报调查；不强行改代码 |
| 探针 insmod `-ENOENT` | 符号不可见/被内联 | tracefs 后备；仍不行则记录并标记待证 |
| daemon 无 0x89f1 条目 | 纯以太网 mesh 路径未执行该调用 | 记录“未观测”，P5 不判失败 |
| dmesg 出现 oops/WARN | 异常 | 立即停止，保存串口/dmesg，按 campaign 事故流程 |

---

（完）
