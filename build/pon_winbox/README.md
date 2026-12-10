# build/pon_winbox — W16-B WinBox/PON 用户态构建工具

本目录只放**构建工具**；provider/trace 的用户态源码在
`../../opros_dev/modules/pon_provider/userspace/`（与共享的
`modules/pon_provider/airoha-pon-provider.h` 契约同仓）。

## build_jg_v16.py — WebFig JG v16 构建器

```bash
python3 build_jg_v16.py
```

- 基线：官方 7.26beta7 served JG（`3adc422f…`，947,187 B）；
- 输出：`roteros-3e6f6c9a5e5e04c1.jg`（`3e6f6c9a…`，950,093 B）+
  `roteros-<unique>.jg.gz`（`cb30268b…`）+ `roteros.info`（`4378f090…`）；
- 断言：反插入逐字节还原官方；对话区 [213900,243400) 官方字节。

## 关联工具（本波提交）

| 工具 | 位置 |
|---|---|
| 四菜单 `.mem` 构建器 / 校验器 | `../memtool/build_four_menus.py`、`../memtool/verify_four_menus.py` |
| initrd 记录级替换/新增 | `../initrd/newc_edit.py`、`../initrd/cpio_inventory.py` |
| FIT #71 ITS | `docs/board/reports/board71_winboxcli_20261210/fit71/boot71.its` |

## provider/trace 构建配方（源码见 opros_dev）

```bash
# provider fix13
arm-linux-gnueabihf-gcc -marm -O2 -fPIC -no-pie -fno-stack-protector \
  -fno-asynchronous-unwind-tables -nostdlib -nostartfiles -nodefaultlibs \
  -Wl,--dynamic-linker=/lib/libc.so -Wl,-e,_start \
  -o pon-provider-fix13 start.S provider_fix13.c \
  -L<7.26 rootfs>/lib -lumsg -luc++ -lc

# trace.so（HDinf_N=4 生产；0/1/oldid 仅 QEMU A/B 用）
arm-linux-gnueabihf-gcc -marm -O2 -fPIC -shared -nostdlib -fno-stack-protector \
  -o trace-4hd.so trace_fix13.c -DHDINF_N=4
```
