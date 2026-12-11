# E19 本波 REA/语料执行记录（R-07/R-10）

工具：服务器端 REA 6.10.1 + Ghidra 12.2（PATH/JAVA_HOME/GHIDRA_INSTALL_DIR
按项目脚本设定），目标 net sha256 `fc7ab1e5…`。

| 操作 | 结果 |
|---|---|
| 既有语料 `work/pseudocode_user/nova__bin__net`（7669 函数，decompile-index target sha 一致） | 统计路径主证据（E14/E16） |
| `rea read-bytes net 0x1af1a0 --length 256` | MediaTek SwitchOps vtable，evidence `ev_ece7fafd02fb87b2800dd1e9a22138c506b07dab1f35cb3bcc719c9b9f965e0c` |
| `rea read-bytes net 0x1af000 --length 4608` | 全部 SwitchOps/端口类 vtable，evidence `ev_9779f609b42749e4b0c5b5473f0a083fb509a557d27fbeab86e29b95bec30854` |
| `rea decompile-all net --address-start 0x8d000 --address-end 0x92100` | 124 函数导出；确认端口类方法为限速/配置，无 MIB 统计 |
| `rea function net 0x8d688` | 负结果：Ghidra 未在纯 vtable 引用地址建函数（no procedure），已记录（R-10） |
| `grep FUN_00060384` 全语料 | 0x89f8 调用点枚举（E16.1） |

限制（R-10）：
- vtable 中 0x8dc38/0x8dc64/0x8dc94/0x8d5e8/0x8d688/0x8e80c 等仅由数据表
  引用，Ghidra 自动分析未建函数，REA CLI 亦拒绝强制分析；本波不需要这些
  方法，未继续（不影响统计路径结论）。
- 统计路径结论由三层闭合：net 反编译（GSSET_INFO/GSTATS + 0x44c+idx）、
  冻结 switch.ko 源码（0x7e / 0x3f0 块）、板上既有现象（lan2-4 有值、
  GDM 口空白）。板级最终复核在 Boot #83。
