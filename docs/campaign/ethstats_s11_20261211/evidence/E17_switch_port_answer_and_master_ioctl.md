# E17 冻结 switch.ko 的端口身份应答路径（源码行号）

文件：`/home/free/xg-040g-md/fwdfast_rea/work/kernel149/modsrc/switch/switch_port.c`
（switch.ko 重建源码，运行时为 64 模块集里的 switch.ko）。

```c
  1777	 * switch_port_ioctl_private - vendor private commands 0x89f0..0x89fe.
  1778	 *
  1779	 * The 8-byte argument at ifr->ifr_data is {u32 sub, u32 arg}; most commands
  1780	 * write the result back into its first word.  Command 0x89fe is the
  1781	 * RouterOS sub-command multiplexer, 0x89f0..0x89fd are direct accessors.
  1782	 */
  1783	static int switch_port_ioctl_private(struct net_device *dev,
  1784					     struct ifreq *ifr, int cmd)
  1785	{
  1786		struct switch_port *port = netdev_priv(dev);
  1787		struct switch_mac *mac = port->mac;
  1788		struct switch_type *type;
  1789		u64 desc, payload;
  1790		u32 sub, arg;
  1791	
  1792		if (!mac || !mac->type)
  1793			return -1;
  1794		type = mac->type;
  1795	
  1796		if (!ifr->ifr_data)
  1797			return -EINVAL;
  1798		if (copy_from_user(&desc, ifr->ifr_data, sizeof(desc)))
  1799			return -EINVAL;
  1800		sub = (u32)desc;
  1801		arg = (u32)(desc >> 32);
  1802	
  1803		switch (cmd) {
  1804		case 0x89fe:
  1805			switch (sub) {
  1806			case 0:
  1807				if (!type->ioctl)
  1808					return -EINVAL;
  1809				if (copy_from_user(&payload,
  1810						   (u8 __user *)ifr->ifr_data + 8,
  1811						   sizeof(payload)))
  1812					return -EINVAL;
  1813				return type->ioctl(port, arg >> 24, arg & 0xffff,
  1814						   (u32)payload, (u32)(payload >> 32));
  1815			case 1:
  1816				if (arg & BIT(7))
  1817					port->flags2 |= 1;
  1818				switch_port_sync_stp(port, (arg >> 2) & 0x1f,
  1819						     arg & 3, !((arg >> 7) & 1));
  1820				break;
  1821			case 3:
  1822				switch_port_flush(port, arg);
  1823				break;
  1824			case 4:
  1825			case 5: {
  1826				u32 start = arg & 0xfff;
  1827				u32 end = (arg >> 12) & 0xfff;
  1828				u32 vid;
  1829	
  1830				if (start > end)
  1831					break;
  1832				if (sub == 4) {
  1833					if (!type->port_add_vlan)
  1834						break;
  1835					for (vid = start; vid <= end; vid++) {
  1836						type->port_add_vlan(mac, port, vid,
  1837								    arg >> 24);
  1838						type = mac->type;
  1839						if (!type)
  1840							break;
  1841					}
  1842				} else {
  1843					if (!type->port_del_vlan)
  1844						break;
  1845					for (vid = start; vid <= end; vid++) {
  1846						type->port_del_vlan(mac, port, vid);
  1847						type = mac->type;
  1848						if (!type)
  1849							break;
  1850					}
  1851				}
  1852				break;
  1853			}
  1854			case 6:
  1855				if (!type->port_set_vlan_opts)
  1856					break;
  1857				port->opts = (port->opts & 0xfe00) |
  1858					     (port->opts & 0x1f) |
  1859					     (u16)((arg & 3) << 5) |
  1860					     (u16)(((arg >> 2) & 1) << 7) |
  1861					     (u16)(((arg >> 3) & 1) << 8);
  1862				type->port_set_vlan_opts(port, arg & 3);
  1863				break;
  1864			case 8:
  1865				if (!type->set_opts)
  1866					break;
  1867				port->opts = (port->opts & 0xffe0) |
  1868					     (u16)(arg & 1) |
  1869					     (u16)(((arg >> 5) & 1) << 1) |
  1870					     (u16)(((arg >> 1) & 1) << 2) |
  1871					     (u16)(((arg >> 2) & 1) << 3) |
  1872					     (u16)(((arg >> 3) & 1) << 4);
  1873				type->set_opts(port);
  1874				break;
  1875			case 10: {
  1876				u8 bitmap[16];
  1877	
  1878				if (copy_from_user(bitmap,
  1879						   (void __user *)(unsigned long)arg,
  1880						   sizeof(bitmap)))
  1881					return -EINVAL;
  1882				memcpy(port->iso_bitmap, bitmap, sizeof(bitmap));
  1883				switch_port_set_isolation(port, port->iso_prev);
  1884				break;
  1885			}
  1886			default:
  1887				return -EINVAL;
  1888			}
  1889			break;
  1890		case 0x89fa:
  1891			sub = port->id;
  1892			break;
  1893		case 0x89f5:
  1894			if (type->set_mirror_port)
  1895				type->set_mirror_port(port, sub & 1, (sub >> 1) & 1,
  1896						      arg);
  1897			break;
  1898		case 0x89f4:
  1899			return switch_port_set_isolation(port, sub);
  1900		case 0x89f3:
  1901			if (type->set_bandwidth)
  1902				type->set_bandwidth(port, port->tx_bandwidth, sub);
  1903			port->rx_bandwidth = sub;
  1904			break;
  1905		case 0x89f2:
  1906			if (type->set_bandwidth)
  1907				type->set_bandwidth(port, sub, port->rx_bandwidth);
  1908			port->tx_bandwidth = sub;
  1909			break;
  1910		case 0x89f0:
  1911			sub = mac->variant;
  1912			if (arg && mac->dev &&
  1913			    copy_to_user((void __user *)(unsigned long)arg,
  1914					 mac->dev, 16))
  1915				return -EINVAL;
  1916			break;
  1917		case 0x89f1:
  1918			sub = mac->switch_index;
  1919			break;
  1920		default:
  1921			/* 0x89f6..0x89f9 and 0x89fb..0x89fd echo the descriptor. */
  1922			break;
  1923		}
  1924	
  1925		desc = sub;
```

- 0x89fa → `port->id`（端口号，来自 DT port-number；econet 家族 +8 特判
  在 switch_port_create 之外）。
- 0x89f0 → `mac->variant`，并把 `mac->dev` 起 16 字节拷给用户；`mac->dev`
  是 master net_device，起始 16 字节即 `name[]`（"switch0"）。
- 0x89f1 → `mac->switch_index`。
- net 在 FUN_00063410 @0x63410 用 0x89f1/0x89f0/0x89fa 建立 switch 端口
  映射；这三个答案仅用于“端口归属/身份”，与统计取值无关。

master 寄存器通道（0x89f8/0x89f9）在同一文件：

```c
  2200				return type->dump2(mac, udata);
  2201			case 0x89fd:
  2202				break;
  2203			case 0x89fa:
  2204				desc[0] = mac->stat_group_count;
  2205				desc[1] = mac->reserved_c0 |
  2206					  (mac->unknown_c4 << 16);
  2207				break;
  2208			case 0x89f9: {	/* register write batch */
  2209				u32 pairs[24][2];
  2210				u32 count = desc[0];
  2211				u32 i;
  2212	
  2213				if (!type->write || !count)
  2214					break;
  2215				if (count > 24) {
  2216					printk("switch: no more than 24 reg writes in one batch\n");
  2217					return -EINVAL;
  2218				}
  2219				if (copy_from_user(pairs, udata + 8,
  2220						   count * sizeof(pairs[0])))
  2221					return -EINVAL;
  2222				for (i = 0; i < count; i++)
  2223					type->write(mac, pairs[i][0], pairs[i][1]);
  2224				break;
  2225			}
  2226			case 0x89f8: {	/* register read batch */
  2227				u32 vals[24];
  2228				u32 start = desc[0];
  2229				u32 count = desc[1];
  2230				u32 addr[2];
  2231				u32 i;
  2232	
  2233				if (!type->read)
  2234					break;
  2235				if (!count) {
  2236					desc[0] = type->read(mac, start);
  2237					break;
  2238				}
  2239				if (count > 24) {
  2240					printk("switch: no more than 10 reg read in one batch\n");
  2241					return -EINVAL;
  2242				}
  2243				if (copy_from_user(addr, udata + 8, sizeof(addr)))
  2244					return -EINVAL;
  2245				for (i = 0; i < count; i++) {
  2246					u32 idx = addr[0] ? count - 1 - i : i;
  2247	
  2248					vals[idx] = type->read(mac, start + i * 4);
  2249				}
  2250				if (copy_to_user((void __user *)(unsigned long)addr[1],
  2251						 vals, count * sizeof(vals[0])))
  2252					return -EINVAL;
  2253				break;
  2254			}
  2255			case 0x89f5: {	/* mirror configuration */
  2256				u32 args[2];
  2257	
  2258				if (!type->set_mirror)
  2259					break;
  2260				if (copy_from_user(args, udata + 8, sizeof(args)))
  2261					return -EINVAL;
  2262				type->set_mirror(mac, args[0], args[1]);
  2263				break;
  2264			}
  2265			case 0x89f0:
  2266				desc[0] = mac->variant;
  2267				break;
  2268			case 0x89f1:
  2269				desc[0] = mac->switch_index;
  2270				break;
  2271			default:
  2272				break;
  2273			}
  2274		}
  2275	
```

结论（S-11 设计裁定依据）：若把 GDM 口伪造为端口 id 8/9/10，net 会把它
们插入 switch 对象端口表；但 net 的 switch 对象统计向量只按 master 的
`stat_group_count`（本板 4：lan2/lan3/lan4/CPU）分配，端口 id 同时被用作
该向量的组索引（FUN_0006bdec CPU 分支 `uVar6 = *(switch+0x74)`），
id≥4 会造成 net 侧越界读风险；而统计值也不会因此出现（统计走 ethtool）。
故本波不注册合成端口 id，见 E18。
