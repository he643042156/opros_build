# SPDX-License-Identifier: GPL-2.0
# QEMU-only synthetic switch port harness for the mesh 0x89f1 kit.
# Links against the frozen switch.ko export set (absolute paths).
obj-m := m89f1_qemu.o

R := /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod
ccflags-y := -I$(R)/switch_work_c6
KBUILD_EXTRA_SYMBOLS := $(R)/switch_work_c6/Module.symvers
export KBUILD_EXTRA_SYMBOLS

KDIR ?= /home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev
CROSS ?= /home/free/xg-040g-md/src/ponwrt/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin/aarch64-openwrt-linux-musl-

all:
	$(MAKE) -C $(KDIR) M=$(CURDIR) ARCH=arm64 CROSS_COMPILE=$(CROSS) modules

clean:
	$(MAKE) -C $(KDIR) M=$(CURDIR) clean
