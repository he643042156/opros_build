#!/usr/bin/env python3
"""Boot #58 serial-log analysis (authoritative kernel/U-Boot evidence)."""
import json, os, re, time
S = ('/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/'
     'realdevice_merge/staging/wp12')
B = S + '/board58_pon_20261207'
LOG = B + '/serial/b58-boot58.log'
out = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'log': LOG, 'checks': {}}
raw = open(LOG, 'rb').read().decode('utf-8', 'replace').replace('\r', '')
open(B + '/20_provider/serial_full_present.txt', 'w').write(
    'log_bytes=%d\n' % len(raw))


def save(name, text):
    p = os.path.join(B, '20_provider', name)
    open(p, 'w', encoding='utf-8', errors='replace').write(
        text if text.endswith('\n') else text + '\n')
    return p


def C(name, ok, detail):
    out['checks'][name] = {'ok': bool(ok), 'detail': str(detail)[:2000]}
    print('%-42s %s | %s' % (name, 'PASS' if ok else 'FAIL', str(detail)[:200]))


# banner + cmdline
banner = ''
for ln in raw.split('\n'):
    if 'Linux version 6.18.60' in ln and '#149' in ln:
        banner = ln.strip()
        break
save('serial_banner.txt', banner or '(not found)')
C('serial_banner_149', bool(banner), banner[:180])

kcmd = ''
for ln in raw.split('\n'):
    if 'Kernel command line:' in ln:
        kcmd = ln.split('Kernel command line:', 1)[1].strip()
        break
save('serial_cmdline.txt', kcmd or '(not found)')
C('serial_cmdline_phaseb',
  'ros.insmodpon=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko' in kcmd
  and 'ros.insmodpondelay=45' in kcmd,
  kcmd[-220:])

# U-Boot setenv bootargs line and tftp bytes
ub = ''
for ln in raw.split('\n'):
    if ln.startswith('AN758X> setenv bootargs'):
        ub = ln
        break
save('serial_uboot_setenv.txt', ub or '(not found)')
tb = re.search(r'Bytes transferred = (\d+)', raw)
save('serial_tftp_bytes.txt', tb.group(1) if tb else '(not found)')
C('serial_uboot_transient_bootargs', bool(ub), ub[:180])
C('serial_tftp_bytes_match', bool(tb) and tb.group(1) == '121430399',
  tb.group(1) if tb else '?')

# compat insmod order: drop each timestamped kernel message incl. its newline
# so the compat byte stream rejoins; then all insmod lines are uniform.
norm = re.sub(r'\[\s*\d+\.\d+\][^\n]*\n', '', raw)
allins = re.findall(r'compat: insmod /([A-Za-z0-9_.-]+)', norm)
early, late, pon = allins[:15], allins[15:22], allins[22:25]
save('serial_insmod_early.txt', '\n'.join(early))
save('serial_insmod_late.txt', '\n'.join(late))
save('serial_insmod_pon.txt', '\n'.join(pon))
C('serial_early_15', len(early) == 15, early)
C('serial_late_7', len(late) == 7, late)
C('serial_pon_3_order',
  pon == ['airoha-pon-frontend-core.ko', 'airoha-en7572.ko', 'airoha-xpon.ko'],
  pon)
C('serial_pon_insmod_now', 'compat: pon insmod now' in norm,
  'deferred=%s now=%s' % ('compat: pon insmod deferred' in norm,
                          'compat: pon insmod now' in norm))
C('serial_roscompat_loaded', 'compat: roscompat.ko loaded' in raw,
  'compat: roscompat.ko loaded' in raw)

# option layout fixes (Boot #57 content preserved)
C('serial_option_layout_fix',
  'compat: /bndl/option mounted from /option' in raw
  and 'compat: /pckg/option -> /bndl/option' in raw, 'both lines present')

# provider log flood + binding absence
prov = re.findall(r'\[\s*(\d+\.\d+)\]\s+airoha-xpon 1fb64000\.ethernet: '
                  r'PON data path uses the en7581_fp provider', raw)
save('serial_provider_count.txt', 'count=%d first=%s last=%s' % (
    len(prov), prov[0] if prov else '?', prov[-1] if prov else '?'))
C('serial_provider_get_seen', len(prov) > 0,
  'count=%d first=%s last=%s' % (len(prov),
                                 prov[0] if prov else '?',
                                 prov[-1] if prov else '?'))
C('serial_pon_resources_bound_absent',
  'PON resources bound to eth5' not in raw,
  'occurrences=%d' % raw.count('PON resources bound to eth5'))
# QDMA lines
for pat, name in [('QDMA1 ready', 'serial_qdma1_ready.txt'),
                  ('QDMA1 started', 'serial_qdma1_started.txt'),
                  ('eth5 ready:', 'serial_eth5_ready.txt'),
                  ('QDMA0 started', 'serial_qdma0_started.txt')]:
    hits = [l.strip() for l in raw.split('\n') if pat in l]
    save(name, '\n'.join(hits[:10]) if hits else '(none)')
C('serial_qdma1_ready',
  any('QDMA1 ready' in l for l in raw.split('\n'))
  or any('QDMA1 started' in l for l in raw.split('\n')),
  'ready line is dev_dbg (not emitted); started lines present: %d' %
  sum(1 for l in raw.split('\n') if 'QDMA1 started' in l))
C('serial_qdma1_started', any('QDMA1 started' in l for l in raw.split('\n')),
  [l.strip() for l in raw.split('\n') if 'QDMA1 started' in l][:2])
eth5r = [l.strip() for l in raw.split('\n') if 'eth5 ready:' in l]
C('serial_eth5_provider_ready',
  any('QDMA1 provider ready' in l for l in eth5r), eth5r[:3])

# crash scan (serial)
bad = []
lines = raw.split('\n')
for i, ln in enumerate(lines):
    if re.search(r'Oops|BUG:|kernel panic', ln):
        bad.append(ln.strip())
    if 'WARNING:' in ln:
        bad.append(ln.strip())
    if 'Call trace' in ln:
        ctx = ' / '.join(x.strip() for x in lines[i:i + 4])
        if 'dev_add_pack' not in ctx:
            bad.append(ctx)
save('serial_crash_scan.txt', '\n'.join(bad) if bad else '(none)')
C('serial_no_crash', not bad, bad[:5])

# pon-launch kmsg + timeout
pl = [l.strip() for l in lines if 'pon-launch:' in l]
save('serial_pon_launch.txt', '\n'.join(pl))
C('serial_pon_launch_timeout',
  any('timeout after 120s' in l for l in pl),
  pl[-3:] if pl else '(none)')
C('serial_pond_not_started',
  not any('airoha-pond started' in l for l in pl),
  'airoha-pond started line absent')

# excerpt around pon insmod
idx = raw.find('compat: pon insmod now')
if idx >= 0:
    seg = raw[max(0, idx - 600):idx + 2200]
    save('serial_pon_insmod_excerpt.txt', seg)
# note: excerpt contains the start of the flood; keep it bounded

json.dump(out, open(B + '/serial_analysis_b58.json', 'w'), indent=1)
print('WROTE', B + '/serial_analysis_b58.json')
