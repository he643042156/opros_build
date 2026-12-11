# E01 基线、REA 执行与限制（net_seed_rea_20261211）

## 目标
- `/home/free/xg-040g-md/fwdfast_rea/work/rootfs/nova/bin/net`
- sha256 `fc7ab1e5a2ac23ad363a9239bd15ca71440932f12adda264653d894be9029c95`
- ELF32 ARM EABI5 ET_EXEC，image base `0x10000`，1,846,012 B
- REA 语料 `work/pseudocode_user/nova__bin__net`：Ghidra 12.2，profile
  `67e3bc83b458364f47c21914d4f0910455aae88f169cf3764eab6198aa637fe5`，
  inventory 8,329 / written 7,669，target_sha256 与目标一致。

## 内核/镜像基线
- 内核 #151 `.config` sha256 `ebc22197ec9d3fd758ae716f1cdf6891e3db7d5b366e6c28d8d7af78daaacd66`
  （#152 = #151 + MFC 补丁；配置无 delta，见 `mfc_scrate_20261211.md`）。
- Boot #84 FIT `/srv/tftp/xg-md/xg-md-boot84-vlanmfc.itb`
  sha256 `c2147adef8be44bc5efb1cdeb55efbbe292e413e58853c6cd5cf0b57315911f8`
  （kernel 17,092,634 B / fdt 24,213 B / ramdisk 108,028,640 B）。
- ramdisk 成员（`dumpimage -T flat_dt -p 2`）：1,684 条目；576 个 .ko；
  280 个唯一相对路径；193 条 lib/modules 别名（符号链接）；
  `modules.dep` 1,541 B / 35 条；`/sbin` 仅 `tc`；无 `/pckg` 顶层目录。

## REA 6.10.1（服务器端）执行记录
| 操作 | 结果 |
|---|---|
| `rea inspect-native-load-image net --json` | `image_base=0x10000`，`language_id=ARM:LE:32:v8`，mappings 完整（`evidence/rea_load_image.json`，成功） |
| `rea xrefs net 0x186e9f --json` | 唯一入引用 `0x1d2cd0`；evidence `ev_d047cec5df812021f3a23d1d4b758a39e7df411dfe6e45645d8365bc8efddd84`（`evidence/rea_xrefs_sch_pcq.json`，成功，耗时 5m17s） |
| `rea read-bytes net 0x1d2a58 --length 0x44c --json` | VALIDATION_ERROR（length 需要十进制） |
| `rea read-bytes net 0x1d2a58 --length 1100 --json`（并行双发） | provider_timeout（330 s 启动期限；两份并发 Ghidra 导入相互争用） |
| `rea read-bytes … --length 1100`（600 s 期限重试） | **成功**：evidence `ev_5188ff764894156c817bc4f346b8fd8927b1ef177100e92b074533d073820e32`，1100/1100 B；与制品同区间逐字节一致（sha256 `e8f26c82…`） |

限制：每次 CLI 调用从零导入 Ghidra（无 checkpoint/project 复用），单次约 5–6 min；
分析面结论以语料（同一 provider/profile 的 decompile-all）+ 制品字节解析 + 成功 xrefs 交叉闭合，
不把失败的 read-bytes 当成任何结论依据。
