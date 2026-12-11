# E18 合成端口 id 8/9/10 的越界风险（不注册的工程依据）

1. net 的 switch 对象在 FUN_00063410 @0x63410（"switch" 名接口 update 分支）
   用 master 的 0x89fa 返回的 `stat_group_count` 分配统计向量：
   `FUN_00049804(switch + 0x108, stat_group_count << 1)`（当前+上一份，
   每元素 0x3f0）。本板 `stat_group_count = 4`（lan2/lan3/lan4 + hidden CPU
   各一次，switch_port.c:2499）。
2. 端口对象 get 路径 FUN_0006bdec @0x6bdec 的 CPU 分支把
   `*(switch + 0x74)`（0x89fa 端口 id）直接当组索引传给
   FUN_00036914(switch_block, fd, msg, group)。若 GDM 口应答 id 8/9/10，
   该索引落在 4 组向量之外。
3. 即便不触发该路径，net 也会把 GDM netdev 当作可配置 switch 端口，向它们
   发 0x89fe/0x89f2/0x89f3 等配置 ioctl；后端未实现，会产生用户可见错误。
4. 统计目标已由 ethtool 通道达成（E14），注册端口模型不会增加统计值。

裁定：不实现端口模型注册与 0x89f8 地址翻译；以 S-11 目标（全部 6 口有
统计值）与 R-01（官方二进制行为为准）为准，采用官方 net 真实通道。
如未来官方 net 或 SDK 需要端口模型，应以真实 switch_port 对象（具有对应
stat group）注册，而不是伪造 id。
