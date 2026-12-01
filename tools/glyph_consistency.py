"""Plan step 19 applied to reference/measurements_2026-11-28: a glyph whose cap-normalised ink width varies by more than 3% across the three
screenshot sizes is REJECTED as a Phase C target until it is re-captured (rule from docs/PLAN_98.md step 19; the 3% is the plan's number, unchanged).
Also reports whether the variation is explained by whole-pixel rendering: a width of w px cannot be known better than about 0.29 px (uniform +-0.5 px),
so narrow glyphs cannot pass at these sizes: they need a larger-scale capture (plan step 12: heading ~70 px cap, big digits ~126 px cap).
usage: python tools/glyph_consistency.py  -> reports/session2/glyph_consistency.json"""
import os, json
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
J = json.load(open(os.path.join(ROOT, 'reference/measurements_2026-11-28/pinterest_font_measurements.json')))
CAP = {'L_small': 44.004, 'L_mid': 48.988, 'L_big': 56.012}
rows = []
for ch, g in J['glyphs'].items():
    rel = g['width_std'] / g['width_over_cap']
    wpx = g['width_px']; w_small = wpx['L_small']
    quant = 0.2887 / w_small * np.sqrt(1.0)                   # relative uncertainty of one width reading at the smallest size (px quantisation)
    rows.append(dict(ch=ch, cls=('upper' if ch.isupper() else 'lower' if ch.islower() else 'digit' if ch.isdigit() else 'symbol'), width_over_cap=g['width_over_cap'], rel_std=rel,
                     width_px_small=w_small, quantisation_rel=quant, rejected=bool(rel > 0.03), explained_by_pixel_quantisation=bool(rel > 0.03 and quant >= 0.5 * rel)))
rej = [r for r in rows if r['rejected']]
by = {}
for r in rows: by.setdefault(r['cls'], [0, 0]); by[r['cls']][0] += 1; by[r['cls']][1] += r['rejected']
out = dict(rule='relative std of width across 3 sizes > 3% -> reject and re-capture', n=len(rows), rejected=len(rej), by_class={k: dict(n=v[0], rejected=v[1]) for k, v in by.items()},
           rejected_glyphs=[dict(ch=r['ch'], rel_std_pct=round(100 * r['rel_std'], 2), width_px_small=r['width_px_small'], pixel_quantisation_explains=r['explained_by_pixel_quantisation']) for r in sorted(rej, key=lambda r: -r['rel_std'])],
           stable_glyphs=[r['ch'] for r in rows if not r['rejected']])
os.makedirs(os.path.join(ROOT, 'reports/session2'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'reports/session2/glyph_consistency.json'), 'w'), indent=1)
print('glyphs %d | rejected (>3%% across sizes): %d | by class %s' % (len(rows), len(rej), out['by_class']))
print('rejected:', ' '.join('%s(%.1f%%)' % (r['ch'], 100 * r['rel_std']) for r in sorted(rej, key=lambda r: -r['rel_std'])))
print('of which explained by whole-pixel quantisation:', ''.join(r['ch'] for r in rej if r['explained_by_pixel_quantisation']))
