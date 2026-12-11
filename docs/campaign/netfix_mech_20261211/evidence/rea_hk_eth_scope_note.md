# REA 检查记录：hk_eth.ko 不是 EN7581 GDM 驱动（item 5 证据选择）

- 对象：官方 7.26beta7 5.6.3 模块树 `rootfs/lib/modules/5.6.3/drivers/net/hk_eth.ko`，
  sha256 `c33cb45828694f5dc02aac3c375a30f9366c4099da502806d89db6da6c830bea` / 127,600 B。
- REA（6.10.1 + Ghidra 12.2，arm64 ELF）：`rea inspect` / `decompile-all`（304 函数），
  `.modinfo` read-bytes 解码：
  `description=NSS Data Plane Network Driver`、`alias=of:N…Cqcom,ess-switch-ipq60xx/ipq807x`、
  `name=hk_eth`、`vermagic=5.6.3 SMP mod_unload aarch64`。
- 结论：hk_eth.ko 是高通 NSS-DP（IPQ60xx/IPQ807x）驱动，**不是** EN7581 GDM 驱动；
  不能作为 GDM ethtool 回调的官方对照。官方 5.6.3 的 EN7581 以太驱动未以模块形式提供
  （推测内置于 vmlinux；本波未对其做逐回调 REA——item 5 按 PONWRT 参考驱动 + DTS 证据实现，
  真机显示留作 board gate）。
- 证据文件：`rea/hk_eth_inspect.json`、`rea/hk_eth_modinfo.json`、`rea/hk_eth_pseudo/`。
