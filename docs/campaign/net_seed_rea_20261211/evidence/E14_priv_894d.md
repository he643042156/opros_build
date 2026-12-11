# E14 私有 ioctl 0x894d（0x89xx 中段，非 0x89f0 窗口）

## net 调用点（官方 net = 本文目标）
- `0x41dd0.c:486-496`：`iVar16=*(param_1+0x10)`（netdev），`iVar2=*(iVar16+0x40)`；
  `local_190=*(iVar16+0x40)`；`FUN_0002c2c4(iVar16,local_1a0,0x894d)`；
  成功 `param_1[0xf0]=1`，失败路径 `goto`。
- `0x410f0.c:80-86`：iface 切 `param_2+0xf0` 标志后，
  `memset(&local_a8,0,0x20); local_98=*(param_2+0xf4);`
  `FUN_0002c2c4(*(param_2+0x10),&local_a8,0x894d)`；失败打印 `nv::failedMsg(...)` 并跳过后续。
- `FUN_0002c2c4` = `nv::ifreqIoctl`（`0x2c2c4.c:14-28`，原始 request 透传）。
- 全语料 0x894x 常量：0x8946×12、0x8947×1、0x8948×1、0x8949×1、0x894c×2（SIOCGSKNS）、0x894d×2。
  0x8947/48/49 为标准 MII 访问，我方 switch 端口/switch0 有回答；0x894d 无标准定义。

## 厂商内核 5.6.3（`work/kernel726/pseudo_core`，REA 语料 profile 79602b89…）
`functions/0x62c2d0.c`（dev_ifsioc，L117-132）：
```
if (param_3 == 0x894d) {
  if ((dev->flags & IFF_?) == 0) return -ENODEV;
  if (netdev_ops[+0x80] == NULL) return -EOPNOTSUPP;
  iVar6 = netdev_ops[+0x80](dev, *(u32 *)(ifr + 0x10));
  if (iVar6) return iVar6;
  if (dev->priv_flags & 1) call_netdevice_notifiers(0x23, dev);
  return 0;
}
```
即：**厂商内核在 dev_ioctl 层为 0x894d 增加了专门 case**（上游 5.6/6.18 均无），
转发到 netdev_ops 的某个回调（offset +0x80）并携带 ifr 的第一个 u32；成功且设备
priv_flags bit0 置位时触发一次 netdevice notifier（0x23）。

## 我方 6.18 / 模块
- `grep -rln '0x894d' work/kernel149/linux-6.18.60-151-src/net work/kernel149/linux-6.18.60-151-src/drivers/net` → **无命中**；
- `work/kernel149/modsrc`（switch/en7581_fp/phy_helper/packet_hook）→ **无命中**；
- 上游 `include/uapi/linux/sockios.h` 无 0x894d 定义（0x894c=SIOCGSKNS，0x8953=SIOCDARP）；
- 6.18 的 dev_ioctl 对 <0x89f0 的未知 cmd 不会落到 ndo_do_ioctl/ndo_siocdevprivate，
  故 net 的 0x894d 在现内核返回 -EOPNOTSUPP。

## 判定
- **GAP 候选**（kernel 私有 cmd 缺失）：消费链明确（2 个净站点），官方语义由厂商内核 case 证实；
  该 cmd 的目标回调语义（netdev_ops+0x80）与 net 侧意图需继续 REA 才能定严重度。
- 不在 0x89f0..0x89fe 定义窗口内；修复必须在内核 dev_ioctl 侧加 vendor case（不能靠模块）。
