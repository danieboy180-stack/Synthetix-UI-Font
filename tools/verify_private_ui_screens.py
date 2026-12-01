"""Verify the JSON's colours and the Medium / Bold weight numbers on the PRIVATE UI screenshots (reference/captures_private/, git-ignored: they show account text).
Only numbers are written (reports/session2/private_ui_audit.json); anyone holding the originals can re-run this. Not CI-reproducible by design.
Medium: initials of six menu labels (cap stem / cap, same kit as the JSON). Bold: the D of the profile name. Colours: median of patches / extreme pixels."""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
from verify_measurement_json import edges_1d, runs_1d, J, ROOT
P = os.path.join(ROOT, 'reference/captures_private')
def need(fn):
    p = os.path.join(P, fn)
    if not os.path.exists(p): sys.exit('missing private capture: %s (see reference/README.md)' % fn)
    return p
cov = lambda p: (255 - np.array(Image.open(p).convert('L')).astype(float)) / 255
out = {}
# ---- Medium
c = cov(need('Screenshot_20261031-125657_Pinterest.png'))
ink = (c[:, 30:1000] >= .5).sum(1) > 0; bands = []; s = None
for y, v in enumerate(ink):
    if v and s is None: s = y
    if (not v) and s is not None: bands.append((s, y - 1)); s = None
labels = [('Profile visibility', 4, 'P'), ('Refine your recommendations', 5, 'R'), ('Notifications', 9, 'N'), ('Privacy and data', 10, 'P'), ('Reports and violations center', 11, 'R'), ('Labs', 12, 'L')]
rows = []
for name, bi, ch in labels:
    y0, y1 = bands[bi]
    sub = c[y0 - 3:y1 + 4, 30:400] >= .5; lab, n = ndi.label(sub, structure=np.ones((3, 3))); sl = sorted(ndi.find_objects(lab), key=lambda t: t[1].start)[0]
    gx0, gx1, gy0 = sl[1].start + 30, sl[1].stop - 1 + 30, sl[0].start + y0 - 3
    e = edges_1d(c[gy0 - 3:sl[0].stop + y0 + 1, gx0 + 4]); cap = e[1] - e[0]; top = gy0 - 3 + e[0]
    y = int(round(top + {'P': .85, 'R': .85, 'N': .8, 'L': .5}[ch] * cap)); stem = runs_1d(c[y, gx0 - 4:gx1 + 6])[0]['mass']
    rows.append(dict(label=name, initial=ch, cap_px=round(cap, 2), stem_px=round(stem, 3), stem_over_cap=round(stem / cap, 4)))
v = [r['stem_over_cap'] for r in rows]
out['medium'] = dict(rows=rows, mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), json=J['weights']['medium']['cap_stem_over_cap'], note='all six labels render at the same cap height (%s px): effectively ONE size' % sorted({r['cap_px'] for r in rows}))
# ---- Bold: D of the profile name
c = cov(need('Screenshot_20261031-125547_Pinterest.png'))
sub = c[400:500, 400:700] >= .5; lab, n = ndi.label(sub, structure=np.ones((3, 3))); comps = sorted([(s_[1].start + 400, s_[1].stop - 1 + 400, s_[0].start + 400, s_[0].stop - 1 + 400) for s_ in ndi.find_objects(lab) if s_[0].stop - s_[0].start > 20])
x0, x1, y0, y1 = comps[0]; e = edges_1d(c[y0 - 3:y1 + 4, x0 + 30]); cap = e[1] - e[0]
stem = runs_1d(c[int(round(y0 - 3 + e[0] + .5 * cap)), x0 - 4:x1 + 6])[0]['mass']
out['bold_D'] = dict(cap_px_edges=round(cap, 2), cap_px_box=int(y1 - y0 + 1), stem_px=round(stem, 3), json_stem_px=13.18, json_ratio=J['weights']['bold_or_semibold']['cap_stem_over_cap'], stem_over_cap_box=round(stem / (y1 - y0 + 1), 4))
# ---- colours
def patch(path, pts, r=6):
    im = np.array(Image.open(path).convert('RGB')); return ['#%02X%02X%02X' % tuple(np.median(im[y - r:y + r, x - r:x + r].reshape(-1, 3), 0).astype(int)) for x, y in pts]
L = need('Screenshot_20261031-125547_Pinterest.png'); a = np.array(Image.open(L).convert('RGB')).astype(int); sc = a.shape[1] / 1402
dark = lambda reg: '#%02X%02X%02X' % tuple(reg.reshape(-1, 3)[reg.reshape(-1, 3).sum(1).argmin()])
D = need('Screenshot_20261128-101540_Pinterest.jpg'); ad = np.array(Image.open(D).convert('RGB')).astype(int)
out['colours'] = {'avatar_fill': (patch(L, [(int(120 * sc), int(420 * sc))])[0], '#FF8F8F'), 'grey_button': (patch(L, [(int(90 * sc), int(1030 * sc))])[0], '#E5E5E0'), 'red_create': (patch(L, [(int(570 * sc), int(1950 * sc))])[0], '#E60023'),
    'text_secondary_light': (dark(a[int(520 * sc):int(580 * sc), int(420 * sc):int(770 * sc)]), '#62625B'), 'text_primary_light': (dark(a[int(780 * sc):int(830 * sc), int(70 * sc):int(1200 * sc)]), '#000000'),
    'dark_sheet_background': (patch(D, [(700, 1800)])[0], '#32332D'), 'dark_top_bar': (patch(D, [(700, 200)])[0], '#121210'),
    'dark_text': ('#%02X%02X%02X' % tuple(ad[860:1360, 60:1330].reshape(-1, 3)[ad[860:1360, 60:1330].reshape(-1, 3).sum(1).argmax()]), '#FFFFFF')}
out['colours'] = {k: dict(measured=v[0], json=v[1], match=(v[0] == v[1])) for k, v in out['colours'].items()}
os.makedirs(os.path.join(ROOT, 'reports/session2'), exist_ok=True); json.dump(out, open(os.path.join(ROOT, 'reports/session2/private_ui_audit.json'), 'w'), indent=1)
print('medium mean %.4f sd %.4f (JSON %.4f) | bold D stem %.3f px (JSON 13.18) | colours matching: %d of %d' % (out['medium']['mean'], out['medium']['sd'], out['medium']['json'], out['bold_D']['stem_px'], sum(v['match'] for v in out['colours'].values()), len(out['colours'])))
