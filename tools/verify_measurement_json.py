"""Audit of reference/measurements_2026-11-28/pinterest_font_measurements.json (the 'fresh measurement').
Re-measures stems, bars and rounds on the pangram crops that are in the repo (reference/captures/pangram_{A,B,C}.png)
with the SAME area-coverage kit the JSON author ships in fit_raw_font.py (edges_1d / runs_1d, copied verbatim below),
and compares per size (A = L_big, B = L_mid, C = L_small) with the per-size px values stored in the JSON.
A metric is 'reproduced' when |recomputed - JSON| <= 0.15 px (the JSON says one partial pixel per stem edge).
usage: python tools/verify_measurement_json.py   -> reports/session2/measurement_audit.json (+ prints a table)"""
import os, sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import measure_captures as mc
from probes import PROBES
from shape_probes import DIAG, diagonal, superellipse
ROOT = mc.ROOT
J = json.load(open(os.path.join(ROOT, 'reference/measurements_2026-11-28/pinterest_font_measurements.json')))
SIZE_OF = {'A': 2, 'B': 1, 'C': 0}            # index into the JSON's per-size px lists (small, mid, big)

# ---- kit copied verbatim from fit_raw_font.py (JSON author) ----
def edges_1d(p, thr=0.02):
    idx = np.where(p > thr)[0]
    if len(idx) == 0: return None
    i, j = idx[0], idx[-1]
    return i + (1 - min(p[i], 1.0)), j + min(p[j], 1.0)
def runs_1d(p, thr=0.04):
    idx = np.where(p > thr)[0]; out = []
    if len(idx) == 0: return out
    s = prev = idx[0]; segs = []
    for r in idx[1:]:
        if r - prev > 1: segs.append((s, prev)); s = r
        prev = r
    segs.append((s, prev))
    for a, b in segs:
        seg = p[a:b + 1]; out.append(dict(start=a, end=b, mass=float(seg.sum())))
    return out
# ----------------------------------------------------------------

def cov_of(path):
    g = np.array(Image.open(path).convert('L')).astype(float)
    return (255.0 - g) / 255.0                  # text is pure #000000 on #FFFFFF (JSON rendering_facts)

def pick(sh, ch, kind):
    """choose the glyph instance: caps -> the caps line, lowercase -> the alphabet line, digits -> the digit line."""
    G = [g for g in sh['glyphs'] if g['ch'] == ch and not g['tick2']]
    lines = {}
    for g in sh['glyphs']: lines[g['line']] = lines.get(g['line'], 0) + 1
    big = [li for li, n in lines.items() if n >= 14]          # alphabet / caps lines
    if kind == 'upper': G = [g for g in G if g['line'] in big]
    elif kind == 'lower': G = [g for g in G if g['line'] in big]
    elif kind == 'digit': G = [g for g in G if lines[g['line']] >= 10]   # digit / punctuation line
    return G[0] if G else None

def row_runs(cov, g, frac, pad=6, central=False):
    y = int(round(g['top'] + frac * (g['bottom'] - g['top'])))
    x0, x1 = max(int(g['ibox'][0]) - pad, 0), int(g['ibox'][1]) + pad + 1
    rr = runs_1d(cov[y, x0:x1])
    if central and rr:                          # glyphs whose stem is centred (T): ignore slivers of neighbours
        cx = (g['left'] + g['right']) / 2 - x0
        rr = sorted(rr, key=lambda r: abs((r['start'] + r['end']) / 2 + 0.5 - cx))
    return rr
def col_runs(cov, g, frac=0.5, pad=3):
    x = int(round(g['left'] + frac * (g['right'] - g['left'])))
    y0, y1 = max(int(g['ibox'][2]) - pad, 0), int(g['ibox'][3]) + pad + 1
    return runs_1d(cov[y0:y1, x])

def metrics_for(sh, cov):
    out = {}
    for key, ch, cls, kind, frac, cen, idx in PROBES:
        g = pick(sh, ch, cls)
        if g is None: continue
        if kind == 'colext':                      # sub-pixel extent of the glyph along a column (author's definition for the hyphen)
            x = int(round(g['left'] + frac * (g['right'] - g['left']))); y0, y1 = max(int(g['ibox'][2]) - 3, 0), int(g['ibox'][3]) + 4
            e = edges_1d(cov[y0:y1, x]); out[key] = e[1] - e[0]; continue
        rr = row_runs(cov, g, frac, central=cen) if kind == 'row' else col_runs(cov, g, frac)
        if len(rr) > (idx if idx >= 0 else -idx - 1): out[key] = rr[idx]['mass']
    return out

def json_px(path, idx):
    o = J
    for k in path.split('.'): o = o[k]
    return o['px'][idx]

def file_consistency():
    """the four delivered files must agree: CSV vs JSON glyph table, JSON internal arithmetic, PDF text layer vs JSON (needs pdftotext; skipped if absent)."""
    import csv, re, shutil, subprocess
    out = {}
    M = {'ink_width/cap (mean of 3 sizes)': 'width_over_cap', 'std': 'width_std', 'top_above_baseline/cap': 'top_over_cap', 'bottom_vs_baseline/cap (neg=below)': 'bottom_over_cap', 'ink_area/cap^2': 'ink_area_over_cap2'}
    PX = {'width_px_small(cap44)': 'L_small', 'width_px_mid(cap49)': 'L_mid', 'width_px_big(cap56)': 'L_big'}
    n = bad = 0
    for r in csv.DictReader(open(os.path.join(ROOT, 'reference/measurements_2026-11-28/glyph_table.csv'))):
        g = J['glyphs'][r['char']]
        for c, k in M.items(): n += 1; bad += abs(float(r[c]) - g[k]) > 5e-5
        for c, k in PX.items(): n += 1; bad += abs(float(r[c]) - g['width_px'][k]) > 5e-3
    out['csv_vs_json'] = dict(values_compared=n, mismatches=int(bad))
    cap = {s['image']: s['cap_px'] for s in J['sizes'] if s['image'] in ('L_small', 'L_mid', 'L_big')}
    dev = max(abs(sum(g['width_px'][k] / cap[k] for k in cap) / 3 - g['width_over_cap']) for g in J['glyphs'].values())
    sample = sum(abs(np.std([g['width_px'][k] / cap[k] for k in cap], ddof=1) - g['width_std']) < 6e-4 for g in J['glyphs'].values())
    out['json_internal'] = dict(max_dev_width_over_cap_vs_mean_px_over_cap=float(dev), width_std_is_sample_std_for=int(sample), of=len(J['glyphs']))
    pdf = os.path.join(ROOT, 'reference/measurements_2026-11-28/originals/pinterest_font_measurements.PDF')
    if shutil.which('pdftotext') and os.path.exists(pdf):
        t = subprocess.run(['pdftotext', '-raw', pdf, '-'], capture_output=True, text=True).stdout; b = open(os.path.join(ROOT, 'reference/measurements_2026-11-28/pinterest_font_measurements.json'), encoding='utf-8').read()
        out['pdf_vs_json'] = dict(identical_ignoring_whitespace=bool(re.sub(r'\s+', '', t) == re.sub(r'\s+', '', b)), numeric_tokens=len(re.findall(r'-?\d+\.?\d*', b)), numeric_multisets_equal=bool(sorted(re.findall(r'-?\d+\.?\d*', t)) == sorted(re.findall(r'-?\d+\.?\d*', b))))
    else: out['pdf_vs_json'] = 'skipped (pdftotext not available)'
    return out

def main():
    caps = {c['id']: c for c in json.load(open(os.path.join(ROOT, 'reference/captures/captures.json')))['captures']}
    rows = []; angles = {}; se = {}
    for sid in ('C', 'B', 'A'):
        sh = mc.measure_sheet(caps[sid]); cov = cov_of(os.path.join(ROOT, caps[sid]['file']))
        for k, v in metrics_for(sh, cov).items():
            jp = json_px(k, SIZE_OF[sid]); rows.append(dict(sheet=sid, metric=k, json_px=jp, recomputed_px=v, diff_px=v - jp))
        for ch in DIAG:                                         # diagonals: thickness per size (px), angle (deg, JSON gives the mean only)
            cls = 'upper' if ch.isupper() else 'lower'; g = pick(sh, ch, cls); box = dict(top=g['top'], bottom=g['bottom'], left=g['left'], right=g['right'])
            ang, th = diagonal(cov, box, ch); jp = J['diagonals'][ch]['thickness']['px'][SIZE_OF[sid]]
            rows.append(dict(sheet=sid, metric='diagonals.%s.thickness' % ch, json_px=jp, recomputed_px=th, diff_px=th - jp)); angles.setdefault(ch, []).append(ang)
        capx = sh['vertical']['cap_px']
        for ch, cls in (('O', 'upper'), ('o', 'lower'), ('0', 'digit')):
            g = pick(sh, ch, cls); box = dict(top=g['top'], bottom=g['bottom'], left=g['left'], right=g['right'])
            for inner in (False, True): se.setdefault('%s.%s' % (ch, 'inner' if inner else 'outer'), []).append(superellipse(cov, box, inner=inner))
    d = np.array([abs(r['diff_px']) for r in rows])
    summary = dict(n=len(rows), reproduced_within_0_15px=int((d <= 0.15).sum()), within_0_30px=int((d <= 0.30).sum()), median_abs_diff_px=float(np.median(d)), max_abs_diff_px=float(d.max()),
                   worst=sorted(rows, key=lambda r: -abs(r['diff_px']))[:6])
    os.makedirs(os.path.join(ROOT, 'reports/session2'), exist_ok=True)
    ang_rows = {ch: dict(mine=float(np.mean(v)), json=J['diagonals'][ch]['angle_from_vertical_deg_mean'], diff=float(np.mean(v) - J['diagonals'][ch]['angle_from_vertical_deg_mean'])) for ch, v in angles.items()}
    se_rows = {}
    for key, v in se.items():
        ch, which = key.split('.'); j = J['rounds'][ch]['%s_superellipse' % which]
        se_rows[key] = dict(n_mine=float(np.mean([x['n'] for x in v])), n_json=j['exponent_n_mean'], wh_mine=float(np.mean([x['width_over_height'] for x in v])), wh_json=j['width_over_height'],
                            half_w_over_cap_mine=float(np.mean([x['half_w'] / s_['vertical']['cap_px'] for x, s_ in zip(v, [mc.measure_sheet(caps[i]) for i in ('C', 'B', 'A')])])), half_w_over_cap_json=j['half_width_over_cap'])
    summary['diagonal_angle_max_abs_diff_deg'] = float(max(abs(r['diff']) for r in ang_rows.values())); summary['superellipse_n_max_abs_diff'] = float(max(abs(r['n_mine'] - r['n_json']) for r in se_rows.values()))
    fc = file_consistency(); print(json.dumps(fc))
    json.dump(dict(summary=summary, file_consistency=fc, rows=rows, diagonal_angles=ang_rows, superellipse_my_method=se_rows), open(os.path.join(ROOT, 'reports/session2/measurement_audit.json'), 'w'), indent=1)
    print('%-34s %5s %9s %11s %8s' % ('metric', 'sheet', 'JSON px', 'recomputed', 'diff'))
    for r in sorted(rows, key=lambda r: (r['metric'], r['sheet'])): print('%-34s %5s %9.3f %11.3f %+8.3f' % (r['metric'], r['sheet'], r['json_px'], r['recomputed_px'], r['diff_px']))
    print(json.dumps({k: v for k, v in summary.items() if k != 'worst'}))
    return summary

if __name__ == '__main__':
    main()
