"""Apply reference/measurements_2026-11-28 to a Synthetix font: delta of EVERY comparable quantity in the JSON.
usage: python tools/target_deltas.py [font.ttf] [--wght N] [--tag Regular]
Uses the measurement author's own kit (reference/measurements_2026-11-28/fit_raw_font.py: Face, edges_1d, runs_1d) so font and reference are
measured the same way. Writes reports/session2/deltas_<tag>.json, glyph_deltas_<tag>.csv, gap_deltas_<tag>.csv.
Errors are reported in px at a 16 px font size (cap = 0.70 em = 11.2 px) unless stated. NOT a scorer: nothing here changes a contract number.
Not compared (method not stated in the JSON, so it cannot be applied exactly): diagonal thickness/angles, superellipse exponents."""
import os, sys, json, csv, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MD = os.path.join(ROOT, 'reference/measurements_2026-11-28')
sys.path.insert(0, MD)
import fit_raw_font as F                       # the author's script (reconstructed from the PDF); provides Face / kit
import uharfbuzz as hb
from probes import PROBES
from shape_probes import DIAG, diagonal, superellipse
J = json.load(open(os.path.join(MD, 'pinterest_font_measurements.json')))
PX16 = 16 * 0.70                               # cap height in px at 16 px

ap = argparse.ArgumentParser(); ap.add_argument('font', nargs='?', default=os.path.join(ROOT, 'fonts/ttf/SynthetixUI-Regular.ttf'))
ap.add_argument('--wght', type=float, default=None); ap.add_argument('--tag', default='Regular'); a = ap.parse_args()
f = F.Face(a.font, a.wght)
CAP = float(np.median([f.box(c)['top'] for c in 'EFHILTZ']))      # px at BIG (=1000 px/em)
UNITS_CAP = CAP / F.BIG * f.upm                                  # cap height in font units

def drop(ch): f._cache.pop(ch, None)

# ---------------------------------------------------------------- 1. glyph table (79 glyphs)
glyph_rows = []
for ch, g in J['glyphs'].items():
    if f.cmap.get(ord(ch)) is None: glyph_rows.append(dict(ch=ch, missing=True)); continue
    cov = f.cov(ch); b = f.box(ch)
    w = (b['right'] - b['left']) / CAP; top = b['top'] / CAP; bot = b['bottom'] / CAP; area = float(cov.sum()) / CAP ** 2
    drop(ch)
    glyph_rows.append(dict(ch=ch, cls=('upper' if ch.isupper() else 'lower' if ch.islower() else 'digit' if ch.isdigit() else 'symbol'),
        width=w, width_ref=g['width_over_cap'], width_err_px16=(w - g['width_over_cap']) * PX16, width_err_pct=100 * (w / g['width_over_cap'] - 1),
        ref_std_px16=g['width_std'] * PX16,
        top=top, top_ref=g['top_over_cap'], top_err_px16=(top - g['top_over_cap']) * PX16,
        bottom=bot, bottom_ref=g['bottom_over_cap'], bottom_err_px16=(bot - g['bottom_over_cap']) * PX16,
        area=area, area_ref=g['ink_area_over_cap2'], area_err_pct=100 * (area / g['ink_area_over_cap2'] - 1)))
G = [r for r in glyph_rows if not r.get('missing')]
we = np.array([abs(r['width_err_px16']) for r in G])
glyph_summary = dict(n=len(G), missing=[r['ch'] for r in glyph_rows if r.get('missing')],
    width_within_0_5px16=int((we <= .5).sum()), width_within_1px16=int((we <= 1).sum()), width_mean_abs_px16=float(we.mean()), width_rms_px16=float(np.sqrt((we ** 2).mean())),
    width_signed_mean_px16=float(np.mean([r['width_err_px16'] for r in G])),
    vertical_top_within_0_5px16=int(sum(abs(r['top_err_px16']) <= .5 for r in G)), vertical_bottom_within_0_5px16=int(sum(abs(r['bottom_err_px16']) <= .5 for r in G)),
    worst_width=[(r['ch'], round(r['width_err_px16'], 2)) for r in sorted(G, key=lambda r: -abs(r['width_err_px16']))[:10]],
    worst_top=[(r['ch'], round(r['top_err_px16'], 2)) for r in sorted(G, key=lambda r: -abs(r['top_err_px16']))[:8]],
    worst_area=[(r['ch'], round(r['area_err_pct'], 1)) for r in sorted(G, key=lambda r: -abs(r['area_err_pct']))[:8]])

# ---------------------------------------------------------------- 2. stems / bars / rounds / i-dot, same probes as tools/verify_measurement_json.py
def probe(ch, kind, frac, central=False, idx=0):
    cov = f.cov(ch); b = f.box(ch)
    if kind == 'colext':
        x = int(round(F.BASE_X + b['left'] + frac * (b['right'] - b['left']))); e = F.edges_1d(cov[:, x]); drop(ch); return (e[1] - e[0]) / CAP
    if kind == 'row':
        y = int(round(F.BASE_Y - b['top'] + frac * (b['top'] - b['bottom']))); r = F.runs_1d(cov[y])
        if central and r:
            cx = F.BASE_X + (b['left'] + b['right']) / 2; r = sorted(r, key=lambda z: abs((z['start'] + z['end']) / 2 + .5 - cx))
    else:
        x = int(round(F.BASE_X + b['left'] + frac * (b['right'] - b['left']))); r = F.runs_1d(cov[:, x])
    v = r[idx]['mass'] / CAP if len(r) > (idx if idx >= 0 else -idx - 1) else None
    drop(ch); return v
stem_rows = []
for key, ch, cls, kind, frac, cen, idx in PROBES:
    o = J
    for k in key.split('.'): o = o[k]
    if f.cmap.get(ord(ch)) is None: continue
    v = probe(ch, kind, frac, cen, idx)
    if v is None: continue
    stem_rows.append(dict(metric=key, font=v, ref=o['mean'], err_pct=100 * (v / o['mean'] - 1), ref_std_pct=100 * o['std'] / o['mean']))
# i dot
ci = f.cov('i'); sg = F.runs_1d(ci.max(1), thr=.04); drop('i')
dot = {}
if len(sg) >= 2:
    d0, s0 = sg[0], sg[1]
    cols = F.edges_1d(ci[d0['start']:d0['end'] + 1].max(0))
    dot = dict(height=(d0['end'] - d0['start'] + 1) / CAP, width=(cols[1] - cols[0]) / CAP, gap_to_stem=(s0['start'] - d0['end'] - 1) / CAP)
dot_rows = [dict(metric='i_dot.' + k, font=dot[k], ref=J['i_dot'][k]['mean'], err_pct=100 * (dot[k] / J['i_dot'][k]['mean'] - 1)) for k in dot]
# diagonals (8 glyphs reproduced on the screenshots; X and x are not applied) and superellipse fits for O o 0
diag_rows = []
for ch in DIAG:
    if f.cmap.get(ord(ch)) is None: continue
    cov = f.cov(ch); b = f.box(ch); box = dict(top=F.BASE_Y - b['top'], bottom=F.BASE_Y - b['bottom'], left=F.BASE_X + b['left'], right=F.BASE_X + b['right'])
    ang, th = diagonal(cov, box, ch); drop(ch); j = J['diagonals'][ch]
    diag_rows.append(dict(metric='diagonals.%s' % ch, thickness=th / CAP, thickness_ref=j['thickness']['mean'], thickness_err_pct=100 * (th / CAP / j['thickness']['mean'] - 1), angle=ang, angle_ref=j['angle_from_vertical_deg_mean'], angle_err_deg=ang - j['angle_from_vertical_deg_mean']))
audit = json.load(open(os.path.join(ROOT, 'reports/session2/measurement_audit.json'))) if os.path.exists(os.path.join(ROOT, 'reports/session2/measurement_audit.json')) else {}
se_rows = []
for ch in 'Oo0':
    if f.cmap.get(ord(ch)) is None: continue
    cov = f.cov(ch); b = f.box(ch); box = dict(top=F.BASE_Y - b['top'], bottom=F.BASE_Y - b['bottom'], left=F.BASE_X + b['left'], right=F.BASE_X + b['right'])
    for inner in (False, True):
        r = superellipse(cov, box, inner=inner); key = '%s.%s' % (ch, 'inner' if inner else 'outer'); j = J['rounds'][ch]['%s_superellipse' % ('inner' if inner else 'outer')]
        mine_ref = audit.get('superellipse_my_method', {}).get(key, {})
        se_rows.append(dict(metric='superellipse.' + key, n=r['n'], n_ref_same_method=mine_ref.get('n_mine'), n_ref_json=j['exponent_n_mean'], wh=r['width_over_height'], wh_ref=j['width_over_height'],
                            half_w_over_cap=r['half_w'] / CAP, half_w_ref=j['half_width_over_cap'], half_h_over_cap=r['half_h'] / CAP, half_h_ref=j['half_height_over_cap']))
    drop(ch)
# round contrast and O proportions
m = F.measure_font(f); f._cache.clear()
vertical = [dict(metric=k, font=float(v), ref=float(r), err_pct=100 * (float(v) / float(r) - 1)) for k, v, r in [
    ('x_height', m['x_height'], J['vertical_metrics']['x_height']['design_estimate']), ('ascender', m['ascender'], J['vertical_metrics']['ascender']['design_estimate']),
    ('descender_p_q', m['descender_p_q'], J['vertical_metrics']['descender_p_q']['design_estimate']),
    ('cap_overshoot_top', m['round_overshoot'], J['vertical_metrics']['cap_overshoot_top']['design_estimate']),
    ('O_width_over_height', m['O_width_over_height'], J['rounds']['O']['outer_superellipse']['width_over_height'])]]
def med(chars, key): return float(np.median([f.box(c)[key] for c in chars if f.cmap.get(ord(c)) is not None]))
vm = J['vertical_metrics']
for name, val in [('descender_g_j_y', -med('gjy', 'bottom') / CAP), ('digit_height', med('4571', 'top') / CAP), ('cap_overshoot_bottom', -med('OCGS', 'bottom') / CAP),
                  ('lower_overshoot_top', med('oces', 'top') / CAP - m['x_height']), ('lower_overshoot_bottom', -med('oces', 'bottom') / CAP),
                  ('line_pitch', (f.tt['hhea'].ascent - f.tt['hhea'].descent + f.tt['hhea'].lineGap) / UNITS_CAP)]:   # line_pitch: font default line height / cap (a CSS/token decision, informational)
    vertical.append(dict(metric=name, font=float(val), ref=float(vm[name]['design_estimate']), err_pct=100 * (float(val) / float(vm[name]['design_estimate']) - 1)))
f._cache.clear()

# ---------------------------------------------------------------- 3. ink gaps (107 pairs incl. across a word space) via HarfBuzz, kerning on/off
hbf = hb.Font(hb.Face(open(a.font, 'rb').read())) if not f.variable else None
bounds = {}
def bb(g):
    if g not in bounds:
        from fontTools.pens.boundsPen import BoundsPen
        p = BoundsPen(f.gs); f.gs[g].draw(p); bounds[g] = p.bounds
    return bounds[g]
def gap_units(text, kern):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(hbf, buf, {'kern': kern, 'liga': False})
    x = 0; boxes = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        g = f.tt.getGlyphName(info.codepoint); boxes.append((x + pos.x_offset, g)); x += pos.x_advance
    (xa, ga), (xb, gb) = boxes[0], boxes[-1]
    return (xb + bb(gb)[0]) - (xa + bb(ga)[2])
gap_rows = []
if hbf is not None:
    for key, v in J['ink_gaps_over_cap'].items():
        space = key.endswith('|space'); pair = key[:-6] if space else key
        if len(pair) != 2 or any(f.cmap.get(ord(c)) is None for c in pair): continue
        txt = pair[0] + ' ' + pair[1] if space else pair
        gap_rows.append(dict(pair=key, n_adv=2 if space else 1, ref=v['mean'], ref_std=v['std'], on=gap_units(txt, True), off=gap_units(txt, False)))
def fit_ls(rows, field):
    n = np.array([r['n_adv'] for r in rows], float); g = np.array([r[field] for r in rows], float); t = np.array([r['ref'] for r in rows], float) * UNITS_CAP
    return float((n * (t - g)).sum() / (n * n).sum())                # letter-spacing in font units per glyph advance
def gap_stats(rows, field, L):
    e = np.array([((r[field] + r['n_adv'] * L) / UNITS_CAP - r['ref']) * PX16 for r in rows])
    return dict(rms_px16=float(np.sqrt((e ** 2).mean())), mean_px16=float(e.mean()), within_0_5=int((abs(e) <= .5).sum()), within_1=int((abs(e) <= 1).sum()), n=len(e))
gap_summary = {}
if gap_rows:
    for fld in ('on', 'off'):
        L = fit_ls(gap_rows, fld)
        gap_summary['kern_' + fld] = dict(as_shipped=gap_stats(gap_rows, fld, 0.0), best_letter_spacing_units_per_1000=L, best_letter_spacing_em=L / f.upm, with_best_ls=gap_stats(gap_rows, fld, L))
    gap_summary['reference_noise_px16_mean_std'] = float(np.mean([r['ref_std'] for r in gap_rows]) * PX16)
    for r in gap_rows: r['err_on_px16'] = (r['on'] / UNITS_CAP - r['ref']) * PX16; r['err_off_px16'] = (r['off'] / UNITS_CAP - r['ref']) * PX16
    gap_summary['worst_kern_on'] = [(r['pair'], round(r['err_on_px16'], 2)) for r in sorted(gap_rows, key=lambda r: -abs(r['err_on_px16']))[:10]]
    sp = [r for r in gap_rows if r['pair'].endswith('|space')]
    if sp: gap_summary['across_space'] = dict(n=len(sp), mean_err_on_px16=float(np.mean([r['err_on_px16'] for r in sp])), mean_err_off_px16=float(np.mean([r['err_off_px16'] for r in sp])))

# ---------------------------------------------------------------- 4. layout sequences: the author's no-kern fit + a kerning-aware variant
trk, trk_res, nseq = F.fit_tracking(f, J, 1.0 / (CAP / F.BIG))
trk_kern = None
if hbf is not None:
    ts = []; rs = []
    for s in J['layout_sequences']:
        txt = s['text']
        if len(txt) < 3 or any(f.cmap.get(ord(c)) is None for c in txt): continue
        buf = hb.Buffer(); buf.add_str(txt); buf.guess_segment_properties(); hb.shape(hbf, buf, {'kern': True, 'liga': False})
        x = 0; lefts = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            g = f.tt.getGlyphName(info.codepoint); lefts.append(x + pos.x_offset + bb(g)[0]); x += pos.x_advance
        S = s['cap_px'] / (CAP / F.BIG); pred = (np.array(lefts) - lefts[0]) * S / f.upm; meas = np.array(s['left_px']); i = np.arange(len(txt)); r = meas - pred
        t = float((i * r).sum() / (i * i).sum()); ts.append(t / S); rs.append(np.sqrt(np.mean((r - i * t) ** 2)) / s['cap_px'])
    trk_kern = dict(letter_spacing_em=float(np.median(ts)), residual_pct_of_cap=100 * float(np.median(rs)), n=len(ts))
layout = dict(author_no_kerning=dict(letter_spacing_em=trk, residual_pct_of_cap=100 * trk_res, n=nseq), kerning_aware=trk_kern)

out = dict(font=os.path.relpath(a.font, ROOT), wght=a.wght, tag=a.tag, cap_units=UNITS_CAP, glyph_summary=glyph_summary, stems_bars_rounds=stem_rows, i_dot=dot_rows, diagonals=diag_rows, superellipse=se_rows, vertical=vertical, gaps=gap_summary, layout=layout,
           not_compared='diagonals X and x (crossing strokes: the JSON method is not reproducible), line pitch (a CSS decision), hyphen_length (equals the hyphen glyph width, compared in the glyph table)')
os.makedirs(os.path.join(ROOT, 'reports/session2'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'reports/session2/deltas_%s.json' % a.tag), 'w'), indent=1, default=float)
with open(os.path.join(ROOT, 'reports/session2/glyph_deltas_%s.csv' % a.tag), 'w', newline='') as fh:
    cols = ['ch', 'cls', 'width', 'width_ref', 'width_err_px16', 'width_err_pct', 'ref_std_px16', 'top', 'top_ref', 'top_err_px16', 'bottom', 'bottom_ref', 'bottom_err_px16', 'area', 'area_ref', 'area_err_pct']
    w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore'); w.writeheader(); [w.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}) for r in G]
if gap_rows:
    with open(os.path.join(ROOT, 'reports/session2/gap_deltas_%s.csv' % a.tag), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['pair', 'n_adv', 'ref', 'ref_std', 'on', 'off', 'err_on_px16', 'err_off_px16'], extrasaction='ignore'); w.writeheader(); [w.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}) for r in gap_rows]
print(json.dumps(dict(glyph=glyph_summary, gaps={k: v for k, v in gap_summary.items() if k != 'worst_kern_on'}, layout=layout), indent=1, default=float))
print('STEMS/BARS/ROUNDS (font vs reference, % error):'); [print('  %-34s font %.4f  ref %.4f  %+5.1f%%  (ref spread %.1f%%)' % (r['metric'], r['font'], r['ref'], r['err_pct'], r['ref_std_pct'])) for r in stem_rows]
print('DIAGONALS:'); [print('  %-12s thickness %+5.1f%%  angle %+5.1f deg' % (r['metric'], r['thickness_err_pct'], r['angle_err_deg'])) for r in diag_rows]
print('SUPERELLIPSE:'); [print('  %-24s n %.3f (ref same method %s, json %.3f)  w/h %.4f vs %.4f' % (r['metric'], r['n'], ('%.3f' % r['n_ref_same_method']) if r['n_ref_same_method'] else '-', r['n_ref_json'], r['wh'], r['wh_ref'])) for r in se_rows]
print('I-DOT / VERTICAL:'); [print('  %-34s font %.4f  ref %.4f  %+5.1f%%' % (r['metric'], r['font'], r['ref'], r['err_pct'])) for r in dot_rows + vertical]
