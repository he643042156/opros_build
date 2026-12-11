#!/usr/bin/env python3
"""Analysis for the Boot #82 idle SUnreclaim drift time series (read-only)."""
import csv
import json
import math
import os
import re
import sys

DIR = '/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/slab_drift_20261211'
TSV = os.path.join(DIR, 'samples.tsv')
RAW = os.path.join(DIR, 'raw_samples.log')
OUT_JSON = os.path.join(DIR, 'analysis.json')


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0 or syy == 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def slope(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def load_samples():
    rows = []
    with open(TSV) as f:
        for d in csv.DictReader(f, delimiter='\t'):
            rows.append(d)
    return rows


def load_raw_mem():
    """Parse raw_samples.log; return list of mem dicts per sample index."""
    if not os.path.exists(RAW):
        return []
    mems = []
    cur = None
    sample_re = re.compile(r'^--- sample (\d+) ')
    with open(RAW, errors='replace') as f:
        for ln in f:
            m = sample_re.match(ln)
            if m:
                if cur is not None:
                    mems.append(cur)
                cur = {}
                continue
            if cur is not None:
                mm = re.match(r'^([A-Za-z_]+):\s+(\d+)\s+kB$', ln.strip())
                if mm:
                    cur[mm.group(1)] = int(mm.group(2))
    if cur is not None:
        mems.append(cur)
    return mems


def main():
    rows = load_samples()
    raw_mems = load_raw_mem()
    rec = []
    for i, d in enumerate(rows):
        r = {
            'ts': d.get('timestamp'),
            'uptime': num(d.get('uptime_s')),
            'sun': num(d.get('SUnreclaim_kB')),
            'mavail': num(d.get('MemAvailable_kB')),
            'slab': num(d.get('Slab_kB')),
            'ct': num(d.get('conntrack_lines')),
            'rx': num(d.get('rx_bytes_total')),
            'tx': num(d.get('tx_bytes_total')),
            'mods': num(d.get('modules')),
            'crash': num(d.get('dmesg_crash')),
        }
        if i < len(raw_mems):
            r['mem'] = raw_mems[i]
        rec.append(r)
    good = [r for r in rec if None not in (r['uptime'], r['sun'], r['mavail'])]
    res = {'sample_count': len(rec), 'usable_count': len(good)}
    if len(good) >= 2:
        t = [r['uptime'] for r in good]
        sun = [r['sun'] for r in good]
        mav = [r['mavail'] for r in good]
        slab = [r['slab'] for r in good]
        res['window'] = {
            'start_ts': good[0]['ts'], 'end_ts': good[-1]['ts'],
            'start_uptime_s': t[0], 'end_uptime_s': t[-1],
            'duration_s': t[-1] - t[0],
            'duration_h': (t[-1] - t[0]) / 3600.0,
        }
        res['sun_start_kB'] = sun[0]
        res['sun_end_kB'] = sun[-1]
        res['sun_delta_kB'] = sun[-1] - sun[0]
        res['sun_slope_kB_s'] = slope(t, sun)
        res['sun_slope_first_last_kB_s'] = (sun[-1] - sun[0]) / (t[-1] - t[0])
        res['mavail_start_kB'] = mav[0]
        res['mavail_end_kB'] = mav[-1]
        res['mavail_delta_kB'] = mav[-1] - mav[0]
        res['mavail_slope_kB_s'] = slope(t, mav)
        res['slab_start_kB'] = slab[0]
        res['slab_end_kB'] = slab[-1]
        res['slab_delta_kB'] = slab[-1] - slab[0]
        res['slab_slope_kB_s'] = slope(t, slab)
        # per-interval deltas
        iv = []
        for a, b in zip(good, good[1:]):
            dt = b['uptime'] - a['uptime']
            iv.append({
                'from': a['ts'], 'to': b['ts'], 'dt_s': dt,
                'd_sun_kB': b['sun'] - a['sun'],
                'd_mavail_kB': b['mavail'] - a['mavail'],
                'd_ct': (b['ct'] - a['ct']) if None not in (a['ct'], b['ct']) else None,
                'd_rx': (b['rx'] - a['rx']) if None not in (a['rx'], b['rx']) else None,
                'd_tx': (b['tx'] - a['tx']) if None not in (a['tx'], b['tx']) else None,
                'sun_rate_kB_s': (b['sun'] - a['sun']) / dt if dt else None,
            })
        res['intervals'] = iv
        rates = [x['sun_rate_kB_s'] for x in iv if x['sun_rate_kB_s'] is not None]
        if rates:
            res['interval_rate_min'] = min(rates)
            res['interval_rate_max'] = max(rates)
            res['interval_rate_mean'] = sum(rates) / len(rates)
            res['interval_rate_median'] = sorted(rates)[len(rates) // 2]
            half = len(rates) // 2
            if half >= 1:
                res['interval_rate_first_half_mean'] = sum(rates[:half]) / half
                res['interval_rate_second_half_mean'] = sum(rates[half:]) / (len(rates) - half)
            res['rate_trend_vs_index_kB_s_per_interval'] = slope(list(range(len(rates))), rates)
        # correlations
        lv_ct = [(r['ct'], r['sun']) for r in good if None not in (r['ct'], r['sun'])]
        if len(lv_ct) >= 3:
            res['pearson_ct_vs_sun'] = pearson([x[0] for x in lv_ct], [x[1] for x in lv_ct])
        d_pairs = [(x['d_ct'], x['d_sun_kB']) for x in iv if x['d_ct'] is not None]
        if len(d_pairs) >= 3:
            res['pearson_dct_vs_dsun'] = pearson([p[0] for p in d_pairs], [p[1] for p in d_pairs])
        drx = [(x['d_rx'], x['d_sun_kB']) for x in iv if x['d_rx'] is not None]
        if len(drx) >= 3:
            res['pearson_drx_vs_dsun'] = pearson([p[0] for p in drx], [p[1] for p in drx])
        dtx = [(x['d_tx'], x['d_sun_kB']) for x in iv if x['d_tx'] is not None]
        if len(dtx) >= 3:
            res['pearson_dtx_vs_dsun'] = pearson([p[0] for p in dtx], [p[1] for p in dtx])
        # mem detail slopes from raw
        detail = {}
        if raw_mems:
            idx = list(range(min(len(raw_mems), len(rec))))
            tt = [rec[i]['uptime'] for i in idx if rec[i]['uptime'] is not None]
            if len(tt) == len(idx) and len(tt) >= 2:
                for key in ('SReclaimable', 'MemFree', 'KernelStack', 'PageTables', 'VmallocUsed', 'Percpu', 'Cached', 'Shmem'):
                    ys = [raw_mems[i].get(key) for i in idx]
                    if all(y is not None for y in ys):
                        detail[key] = {
                            'start_kB': ys[0], 'end_kB': ys[-1],
                            'delta_kB': ys[-1] - ys[0],
                            'slope_kB_s': slope(tt, ys),
                        }
        res['mem_detail'] = detail
        if good[-1]['ct'] is not None:
            res['ct_start'] = good[0]['ct']
            res['ct_end'] = good[-1]['ct']
        if good[-1]['rx'] is not None:
            res['rx_delta_bytes'] = good[-1]['rx'] - good[0]['rx']
            res['tx_delta_bytes'] = good[-1]['tx'] - good[0]['tx']
        res['mods'] = sorted(set(int(r['mods']) for r in good if r['mods'] is not None))
        res['dmesg_crash_values'] = sorted(set(int(r['crash']) for r in good if r['crash'] is not None))
    with open(OUT_JSON, 'w') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    # human summary
    if len(good) >= 2:
        print('samples=%d usable=%d window %s -> %s (%.1f min, uptime %.0f -> %.0f s)'
              % (res['sample_count'], res['usable_count'], res['window']['start_ts'],
                 res['window']['end_ts'], res['window']['duration_s'] / 60.0,
                 res['window']['start_uptime_s'], res['window']['end_uptime_s']))
        print('SUnreclaim %d -> %d kB (delta %+d kB), slope %.3f kB/s (first-last %.3f kB/s)'
              % (res['sun_start_kB'], res['sun_end_kB'], res['sun_delta_kB'],
                 res['sun_slope_kB_s'], res['sun_slope_first_last_kB_s']))
        print('MemAvailable %d -> %d kB (delta %+d kB), slope %.3f kB/s'
              % (res['mavail_start_kB'], res['mavail_end_kB'], res['mavail_delta_kB'],
                 res['mavail_slope_kB_s']))
        print('Slab %d -> %d kB (delta %+d kB), slope %.3f kB/s'
              % (res['slab_start_kB'], res['slab_end_kB'], res['slab_delta_kB'],
                 res['slab_slope_kB_s']))
        if 'interval_rate_mean' in res:
            print('interval rates kB/s: min %+.2f max %+.2f mean %+.2f median %+.2f'
                  % (res['interval_rate_min'], res['interval_rate_max'],
                     res['interval_rate_mean'], res['interval_rate_median']))
            print('first-half mean %+.2f / second-half mean %+.2f kB/s; trend %.3f kB/s per interval'
                  % (res['interval_rate_first_half_mean'], res['interval_rate_second_half_mean'],
                     res.get('rate_trend_vs_index_kB_s_per_interval') or 0.0))
        print('ct %s -> %s (delta %s); rx d=%s B; tx d=%s B; modules %s; crash %s'
              % (res.get('ct_start'), res.get('ct_end'),
                 (res.get('ct_end', 0) - res.get('ct_start', 0)) if None not in (res.get('ct_start'), res.get('ct_end')) else 'NA',
                 res.get('rx_delta_bytes'), res.get('tx_delta_bytes'), res['mods'], res['dmesg_crash_values']))
        print('pearson: ct~sun %s, dct~dsun %s, drx~dsun %s, dtx~dsun %s'
              % (res.get('pearson_ct_vs_sun'), res.get('pearson_dct_vs_dsun'),
                 res.get('pearson_drx_vs_dsun'), res.get('pearson_dtx_vs_dsun')))
        for k, v in res.get('mem_detail', {}).items():
            print('memdetail %-12s %7d -> %7d kB (delta %+7d, slope %+.3f kB/s)'
                  % (k, v['start_kB'], v['end_kB'], v['delta_kB'], v['slope_kB_s']))
        for x in res['intervals']:
            print('  %s -> %s  dSUn %+6d kB (%+.2f kB/s)  dMAv %+6d kB  dCT %s  dRX %s  dTX %s'
                  % (x['from'], x['to'], x['d_sun_kB'], x['sun_rate_kB_s'] or 0.0,
                     x['d_mavail_kB'], x['d_ct'], x['d_rx'], x['d_tx']))
    else:
        print('insufficient samples: %d' % len(good), file=sys.stderr)
        return 2
    print('analysis_json=' + OUT_JSON)
    return 0


if __name__ == '__main__':
    sys.exit(main())
