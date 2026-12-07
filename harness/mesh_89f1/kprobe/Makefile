# SPDX-License-Identifier: GPL-2.0
# External kretprobe module for the mesh 0x89f1 re-acceptance kit.
# Absolute-path build against the #147 production kernel tree.
obj-m := m89f1_probe.o

KDIR ?= /home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev
CROSS ?= /home/free/xg-040g-md/src/ponwrt/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin/aarch64-openwrt-linux-musl-

all:
	$(MAKE) -C $(KDIR) M=$(CURDIR) ARCH=arm64 CROSS_COMPILE=$(CROSS) modules

clean:
	$(MAKE) -C $(KDIR) M=$(CURDIR) clean
