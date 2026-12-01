"""How far is the FROZEN scorer reference (reference/report_reference.json: whole-pixel boxes at cap 49) from the 2026-11-28 sub-pixel measurement?
Evidence for amendment E. Reads only repo files. -> reports/session2/frozen_vs_new.json"""
import os, json
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
rr = json.load(open(os.path.join(ROOT, 'reference/report_reference.json'))); J = json.load(open(os.path.join(ROOT, 'reference/measurements_2026-11-28/pinterest_font_measurements.json')))
CAP = [s['cap_px'] for s in J['sizes'] if s['image'] == 'L_mid'][0]
w = []
for grp in ('uppercase', 'lowercase', 'digits', 'punct'):
    for ch, v in rr[grp].items():
        if ch in J['glyphs']: w.append((ch, (v['W'] / 49.0 - J['glyphs'][ch]['width_over_cap']) * CAP))
g = []
for grp in ('pair_gaps_upper', 'pair_gaps_lower'):
    for pair, v in rr[grp].items():
        if pair in J['ink_gaps_over_cap']: g.append((pair, v['gap'] - J['ink_gaps_over_cap'][pair]['mean'] * CAP, J['ink_gaps_over_cap'][pair]['std'] * CAP))
def st(rows, i): e = np.array([r[i] for r in rows]); return dict(n=len(e), mean_px=float(e.mean()), rms_px=float(np.sqrt((e ** 2).mean())), over_1px=int((abs(e) > 1).sum()), over_0_5px=int((abs(e) > .5).sum()), max_px=float(abs(e).max()))
out = dict(unit='px at cap %.3f (the frozen reference is whole pixels at cap 49)' % CAP, widths=st(w, 1), pair_gaps=st(g, 1), new_data_gap_spread_across_3_sizes_px=float(np.mean([r[2] for r in g])),
           worst_widths=sorted(((c, round(e, 2)) for c, e in w), key=lambda t: -abs(t[1]))[:8], worst_gaps=sorted(((p, round(e, 2)) for p, e, _ in g), key=lambda t: -abs(t[1]))[:8])
json.dump(out, open(os.path.join(ROOT, 'reports/session2/frozen_vs_new.json'), 'w'), indent=1); print(json.dumps(out))
