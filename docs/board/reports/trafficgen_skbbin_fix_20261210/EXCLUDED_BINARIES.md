# 未入 opros_build 仓的二进制工件（哈希见下与 board81/ARTIFACTS.sha256）

以下工件体积大或可由构建/官方 initrd 复现，未随证据提交；哈希与生成方式保留：

| 工件 | sha256 | 大小 | 来源 |
|---|---|---|---|
| FIT xg-md-boot81-skbfix.itb | 7ba1fb1d1d3d06a90d852dcdaf782747ccc9221d21a2b4c663a21f5298c08a65 | 124,903,655 B | mkimage -f board81/fit/boot81.its |
| initrd-boot81-skbfix.cpio | a5ca42a5715514e29f15e47417bad087db2b13c8f113c165eec3bf534557d8d6 | 107,789,088 B | boot74 initrd + 2 成员替换（脚本见报告 §6.1） |
| Image.gz-150 | d1c0de6a76169e263e39bed5274f6f51be3a19871992af4b5c14b2c79d61e8cf | 17,088,567 B | build150 arch/arm64/boot/Image.gz |
| leds-fix-nvmem.dtb | cd34284b5cb124adbef380bf435de08e5f9b21a445096fd618c9c59273cb1244 | 24,213 B | boot74 fit/ |
| 旧 packet_hook.ko | 2d6febbb0283a587e9c41cdc847d81ab7aba5473e0dceca22b92b09771f220b4 | 1,381,048 B | boot74 initrd 成员 |
| 旧 traffic_gen.ko | f40c04473fd3e7ea9e26e9481dc528c58289361ebd86f9f989b3b7e34f144887 | 217,328 B | boot74 initrd 成员 |
| QEMU initrd（新/旧） | a3ef4c2b... / 43b34215... | 3.1 MB | qemu/SHA256SUMS.qemu |
