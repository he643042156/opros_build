#!/bin/sh
# 在板内通过 dbgsh 执行：关闭 tracing，按 call_site 聚合“窗口内分配且未释放”的字节数
cd /sys/kernel/tracing || { echo NO_TRACEFS; exit 1; }
echo 0 > tracing_on
for e in kmalloc kfree kmem_cache_alloc kmem_cache_free; do
  [ -d events/kmem/$e ] && echo 0 > events/kmem/$e/enable
done
echo "TRACE_LINES=$(wc -l < trace 2>/dev/null)"
echo "PERCPU_STATS:"
cat per_cpu/cpu0/stats 2>/dev/null | grep -E "overrun|commit|entries" | head -4
echo "LEAK_TOP (bytes count call_site):"
awk '
{
  cs=""; ptr=""; ba="";
  n=split($0, tok, " ");
  for (i=1; i<=n; i++) {
    if (index(tok[i], "call_site=") > 0) cs=substr(tok[i], index(tok[i], "call_site=")+10);
    else if (index(tok[i], "ptr=") > 0) ptr=substr(tok[i], index(tok[i], "ptr=")+4);
    else if (index(tok[i], "bytes_alloc=") > 0) ba=substr(tok[i], index(tok[i], "bytes_alloc=")+12);
  }
  if (ptr == "") next;
  if (ba != "") { size[ptr]=ba; site[ptr]=cs; na++; }
  else { if (ptr in size) { delete size[ptr]; nf++; } }
}
END {
  for (p in size) { leak[site[p]] += size[p]; cnt[site[p]]++; }
  for (s in leak) printf "%d %d %s\n", leak[s], cnt[s], s;
}' trace 2>/dev/null | sort -rn | head -25
echo "TEXT_TAIL:"
echo "ALLOC_EVENTS=$(awk "/bytes_alloc=/ {c++} END{print c+0}" trace 2>/dev/null)"
echo "KFREE_EVENTS=$(awk "/kfree:/ {c++} END{print c+0}" trace 2>/dev/null)"
