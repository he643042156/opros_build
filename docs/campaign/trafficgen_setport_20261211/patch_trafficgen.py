#!/usr/bin/env python3
"""Apply the SET_PORT official-ABI fix to traffic_gen.c.

Line-range edits anchored on unique source lines; preserves the file's
line endings.  Run with -I on the server (input is our own repo source).
"""
import sys

SRC = sys.argv[1]
DST = sys.argv[2]

with open(SRC, "rb") as f:
    data = f.read()
eol = b"\r\n" if b"\r\n" in data[:400] else b"\n"
text = data.decode("latin-1")
lines = text.split(eol.decode("latin-1"))
# lines have no endings; last element is "" if file ends with newline

def find(pred, start=0, what=""):
    for i in range(start, len(lines)):
        if pred(lines[i]):
            return i
    raise SystemExit("anchor not found: " + what)

def replace_range(a, b, new_lines, what):
    lines[a:b + 1] = new_lines

# ---------------------------------------------------------------- 1. defines
i = find(lambda l: l.startswith('#define TG_NAME'), what="TG_NAME")
if any(l.startswith('#define TG_BIN_NAME') for l in lines):
    raise SystemExit("TG_BIN_NAME already present")
lines[i + 1:i + 1] = [
    '/*',
    ' * Vendor skb_bin request name: REA 0x103280 rodata string, referenced by',
    ' * traffic_gen_ioctl 0x1017a0.  The misc device keeps TG_NAME.',
    ' */',
    '#define TG_BIN_NAME\t\t"trafficgen"',
]

# ---------------------------------------------------------------- 2. struct
a = find(lambda l: l.startswith('struct tg_port_cfg {'), what="struct start")
b = find(lambda l: l.strip() == '__u32\tframe_len;', a, what="struct frame_len")
replace_range(a, b, [
    'struct tg_port_cfg {',
    '\t/*',
    '\t * Vendor traffic_gen_ioctl 0x101430 request prefix (32-bit fields):',
    '\t *\t+0x00\tmode (0 removes the slot; nonzero stores it)',
    '\t *\t+0x04\tifindex (ldr w1,[x23,#0x4] @0x1016b0)',
    '\t *\t+0x08\tslot, must be < 0x32 (ldr w21,[x23,#0x8] @0x1016c0)',
    '\t *\t+0x10\tframe_len (ldr w2,[x23,#0x10] @0x101724)',
    '\t */',
    '\t__u32\tmode;',
    '\t__s32\tifindex;',
    '\t__u32\tslot;',
    '\t__u32\tframe_len;',
], "struct prefix")

# ------------------------------------------- 3. from_user memset + decode
a = find(lambda l: l.startswith('static int tg_port_cfg_from_user('), what="from_user")
i = find(lambda l: l.strip() == 'u8 *raw;', a, what="u8 *raw;")
lines[i + 1:i + 1] = [
    '',
    '\tmemset(cfg, 0, sizeof(*cfg));',
]
a = find(lambda l: 'offsets recovered from the vendor builder chain' in l, what="decode comment")
b = find(lambda l: l.strip().startswith('cfg->random_seed'), a, what="random_seed")
replace_range(a, b, [
    '\t/*',
    '\t * Vendor request prefix (REA instruction evidence, 0x101430):',
    '\t *\t0x1016b0 ldr w1,[x23,#0x4]\tifindex',
    '\t *\t0x1016c0 ldr w21,[x23,#0x8]\tslot',
    '\t *\t0x1016e0 ldr w1,[x23,#0x0]\tmode',
    '\t *\t0x101724 ldr w2,[x23,#0x10]\tframe_len',
    '\t * The previous decode used a non-vendor layout here; the builder',
    '\t * header-template mapping (vendor cfg+0x28/+0x2c) stays a recorded',
    '\t * residual, so the remaining L2/L3 builder fields are zeroed.',
    '\t */',
    '\tcfg->mode\t\t= *(u32 *)(raw + 0x00);',
    '\tcfg->ifindex\t\t= *(s32 *)(raw + 0x04);',
    '\tcfg->slot\t\t= *(u32 *)(raw + 0x08);',
    '\tcfg->frame_len\t\t= *(u32 *)(raw + 0x10);',
], "decode block")

# ---------------------------------------------------------- 4. bin_prepare
a = find(lambda l: l.startswith('static int tg_bin_prepare(u32 frame_len)'), what="bin_prepare")
b = find(lambda l: l.startswith('static long tg_ioctl('), a, what="tg_ioctl")
# keep the comment block before the function: cut only the function body,
# replace_range(a, b-1) would eat blank lines; find closing brace of body
end = find(lambda l: l == '}', a, what="bin_prepare close")
# function body spans a..end; replace including it, preserve trailing lines
new_fn = [
    'static int tg_bin_prepare(u32 frame_len)',
    '{',
    '\tstruct net_device *dev = tg_rx_dev_get();',
    '\tu32 cap = READ_ONCE(skb_bin_state.max_len);',
    '\tu32 l2mtu, mtu;',
    '\tint ret = 0;',
    '',
    '\tif (!dev) {',
    '\t\t/* adaptation: vendor skips all checks without a dev_state */',
    '\t\tif (frame_len <= cap)',
    '\t\t\tgoto out;',
    '\t\trtnl_lock();',
    '\t\tif (tg_bin_len)',
    '\t\t\tskb_bin_release(TG_BIN_NAME);',
    '\t\ttg_bin_len = frame_len;',
    '\t\tpr_info("traffic_gen_set_stream: bigger dummy mtu %u\\n",',
    '\t\t\ttg_bin_len);',
    '\t\tskb_bin_request(TG_BIN_NAME, (int)tg_bin_len + 0xe);',
    '\t\trtnl_unlock();',
    '\t\tgoto out;',
    '\t}',
    '',
    '\t/* vendor 0x101720/0x10172c: l2mtu short-circuits the mtu growth */',
    '\tl2mtu = READ_ONCE(dev->l2mtu);',
    '\tif (l2mtu) {',
    '\t\tif (l2mtu + 0xe < frame_len) {',
    '\t\t\tpr_info("traffic_gen_set_stream: too big packet for %s\\n",',
    '\t\t\t\tdev->name);',
    '\t\t\tret = -EINVAL;',
    '\t\t}',
    '\t\tgoto out;',
    '\t}',
    '',
    '\tmtu = READ_ONCE(dev->mtu);',
    '\t/* vendor 0x101748/0x101758/0x101764: within bin and mtu+0xe */',
    '\tif (frame_len <= cap && frame_len <= mtu + 0xe)',
    '\t\tgoto out;',
    '',
    '\t/* vendor 0x101768: grow only when dev->mtu exceeds the record */',
    '\tif (mtu > tg_bin_len) {',
    '\t\trtnl_lock();',
    '\t\tif (tg_bin_len)',
    '\t\t\tskb_bin_release(TG_BIN_NAME);',
    '\t\ttg_bin_len = mtu;',
    '\t\tpr_info("traffic_gen_set_stream: bigger dummy mtu %u\\n",',
    '\t\t\ttg_bin_len);',
    '\t\tskb_bin_request(TG_BIN_NAME, (int)tg_bin_len + 0xe);',
    '\t\trtnl_unlock();',
    '\t\tcap = READ_ONCE(skb_bin_state.max_len);',
    '\t}',
    '',
    '\t/* vendor 0x1017b0/0x1017c0: still too big -> -EINVAL (0xffffffea) */',
    '\tif (frame_len > cap || frame_len > mtu + 0xe) {',
    '\t\tpr_info("traffic_gen_set_stream: too big packet for %s\\n",',
    '\t\t\tdev->name);',
    '\t\tret = -EINVAL;',
    '\t}',
    'out:',
    '\tif (dev)',
    '\t\tdev_put(dev);',
    '\treturn ret;',
    '}',
]
replace_range(a, end, new_fn, "bin_prepare body")

# ------------------------------------------------------------- 5. SET_PORT
a = find(lambda l: l.strip() == 'case TG_IOC_SET_PORT: {', what="SET_PORT")
b = find(lambda l: l.strip() == 'case TG_IOC_GET_STATS: {', a, what="GET_STATS")
# the case block ends with '\t}' on the line b-2 (blank line then next case)
end = b - 1
while lines[end].strip() == '':
    end -= 1
if lines[end].strip() != '}':
    raise SystemExit("SET_PORT end not found: " + repr(lines[end]))
new_case = [
    '\tcase TG_IOC_SET_PORT: {',
    '\t\tstruct tg_port_cfg cfg;',
    '\t\tstruct tg_builder *b;',
    '\t\tstruct tg_port_state *ps;',
    '\t\tu32 slot;',
    '',
    '\t\t/* vendor 0x101430: the 0x3d0 request carries mode/ifindex/slot */',
    '\t\tret = tg_port_cfg_from_user(&cfg, uarg);',
    '\t\tif (ret)',
    '\t\t\treturn ret;',
    '\t\t/* vendor 0x1016c4: slot must be < 0x32, else -EINVAL */',
    '\t\tslot = cfg.slot;',
    '\t\tif (slot >= TG_STREAM_SLOTS)',
    '\t\t\treturn -EINVAL;',
    '',
    '\t\t/* vendor 0x1016f4: mode 0 removes the slot, no size checks */',
    '\t\tif (!cfg.mode) {',
    '\t\t\tmutex_lock(&tg_lock);',
    '\t\t\tps = &tg_port_states[slot];',
    '\t\t\tmemset(&tg_ports[slot], 0, sizeof(tg_ports[slot]));',
    '\t\t\ttg_builder_init(&tg_builders[slot], &tg_ports[slot]);',
    '\t\t\tps->slot = 0xff;',
    '\t\t\tps->expected_seq = 0;',
    '\t\t\tmutex_unlock(&tg_lock);',
    '\t\t\ttg_port_set_dev(ps, 0);',
    '\t\t\ttg_rearm();',
    '\t\t\treturn 0;',
    '\t\t}',
    '',
    '\t\t/* vendor 0x1016fc: an already valid slot is rejected */',
    '\t\tmutex_lock(&tg_lock);',
    '\t\tif (tg_ports[slot].mode) {',
    '\t\t\tmutex_unlock(&tg_lock);',
    '\t\t\tpr_info("traffic_gen_set_stream: already valid\\n");',
    '\t\t\treturn -EINVAL;',
    '\t\t}',
    '\t\tmutex_unlock(&tg_lock);',
    '',
    '\t\t/* vendor 0x101430: grow/reject before the stream is stored */',
    '\t\tret = tg_bin_prepare(cfg.frame_len);',
    '\t\tif (ret)',
    '\t\t\treturn ret;',
    '',
    '\t\tmutex_lock(&tg_lock);',
    '\t\tps = &tg_port_states[slot];',
    '\t\tret = tg_ring_alloc(ps);',
    '\t\tif (ret) {',
    '\t\t\tmutex_unlock(&tg_lock);',
    '\t\t\treturn ret;',
    '\t\t}',
    '\t\ttg_ports[slot] = cfg;',
    '\t\tb = &tg_builders[slot];',
    '\t\ttg_builder_init(b, &cfg);',
    '\t\tps->slot = (u8)slot;',
    '\t\tps->expected_seq = 0;',
    '\t\t/* vendor builder+0x08 / +0x43c */',
    '\t\tb->stream = ps->slot;',
    '\t\tb->seq = 1;',
    '\t\tif ((int)slot + 1 > tg_nr_ports)',
    '\t\t\ttg_nr_ports = slot + 1;',
    '\t\tmutex_unlock(&tg_lock);',
    '',
    '\t\ttg_port_set_dev(ps, cfg.ifindex);',
    '\t\ttg_rearm();',
    '\t\treturn 0;',
    '\t}',
]
replace_range(a, end, new_case, "SET_PORT case")

# ------------------------------------------------- 6. request/release name
out = eol.decode("latin-1").join(lines)
out = out.replace('skb_bin_release(TG_NAME)', 'skb_bin_release(TG_BIN_NAME)')
out = out.replace('skb_bin_request(TG_NAME', 'skb_bin_request(TG_BIN_NAME')

with open(DST, "wb") as f:
    f.write(out.encode("latin-1"))
print("wrote", DST, "eol=", repr(eol.decode("latin-1")), "lines=", len(lines))
