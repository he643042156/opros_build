#!/bin/sh
# 在板内通过 dbgsh 执行：挂载 tracefs，开启 kmem 分配/释放事件
mount -t tracefs tracefs /sys/kernel/tracing 2>/dev/null
cd /sys/kernel/tracing || { echo NO_TRACEFS; exit 1; }
echo 0 > tracing_on
echo > trace 2>/dev/null
echo 65536 > buffer_size_kb
for e in kmalloc kfree kmem_cache_alloc kmem_cache_free; do
  [ -d events/kmem/$e ] && echo 1 > events/kmem/$e/enable
done
echo 1 > tracing_on
echo "TRACE_ON buf=$(cat buffer_size_kb) kmalloc=$(cat events/kmem/kmalloc/enable 2>/dev/null) kfree=$(cat events/kmem/kfree/enable 2>/dev/null) cma=$(cat events/kmem/kmem_cache_alloc/enable 2>/dev/null) cmf=$(cat events/kmem/kmem_cache_free/enable 2>/dev/null)"
