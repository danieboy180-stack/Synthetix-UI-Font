#!/usr/bin/env python3
"""
fit_raw_font.py  -  measure a raw font against the Pinterest measurements and print the settings that make it match.
usage:
  python fit_raw_font.py MyFont.ttf                       # static font, regular target
  python fit_raw_font.py MyVar.ttf --target medium        # variable font: finds the wght that matches the medium stem
  python fit_raw_font.py MyFont.otf --json recipe.json    # also write the recipe as JSON
needs: pip install fonttools pillow numpy
reads: pinterest_font_measurements.json (same folder)
"""
import sys, json, argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
HERE = os.path.dirname(os.path.abspath(__file__))
CANVAS, BASE_Y, BASE_X, BIG = 2200, 1500, 500, 1000            # render big so pixel noise is negligible
# ---------------------------------------------------------------- tiny measuring kit (same maths as the screenshot pass)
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
class Face:
    def __init__(self, path, wght=None):
        self.path = path
        self.tt = TTFont(path)
        self.variable = 'fvar' in self.tt
        self.wght = wght
        if self.variable and wght is not None:
            from fontTools.varLib import instancer
            self.tt = instancer.instantiateVariableFont(TTFont(path), {'wght': wght}, inplace=False)
        self.upm = self.tt['head'].unitsPerEm
        self.cmap = self.tt.getBestCmap(); self.gs = self.tt.getGlyphSet(); self.hmtx = self.tt['hmtx']
        # raster face
        self.pil = ImageFont.truetype(path, BIG)
        if self.variable and wght is not None:
            try: self.pil.set_variation_by_axes([wght])
            except Exception:
                import io; b = io.BytesIO(); self.tt.save(b); b.seek(0); self.pil = ImageFont.truetype(b, BIG)
        self._cache = {}
    def cov(self, ch):
        if ch in self._cache: return self._cache[ch]
        im = Image.new('L', (CANVAS, CANVAS), 0); ImageDraw.Draw(im).text((BASE_X, BASE_Y), ch, font=self.pil, fill=255, anchor='ls')
        a = np.asarray(im, float) / 255; self._cache[ch] = a; return a
    def box(self, ch):
        a = self.cov(ch); ex = edges_1d(a.max(0)); ey = edges_1d(a.max(1))
        return dict(left=ex[0] - BASE_X, right=ex[1] - BASE_X, top=BASE_Y - ey[0], bottom=BASE_Y - ey[1])
    def adv_lsb(self, ch):
        g = self.cmap.get(ord(ch));
        if g is None: return None
        bp = BoundsPen(self.gs); self.gs[g].draw(bp)
        xmin = bp.bounds[0] if bp.bounds else 0
        return self.hmtx[g][0], xmin
def measure_font(f):
    m = {}
    cap = np.median([f.box(c)['top'] for c in 'EFHILTZ']); m['cap_px_at_1000'] = cap
    m['x_height'] = np.median([f.box(c)['top'] for c in 'xzvwyu']) / cap
    m['ascender'] = np.median([f.box(c)['top'] for c in 'bdhkl']) / cap
    m['descender_p_q'] = np.median([-f.box(c)['bottom'] for c in 'pq']) / cap
    m['digit_height'] = np.median([f.box(c)['top'] for c in '4571']) / cap
    m['round_overshoot'] = np.median([f.box(c)['top'] - cap for c in 'OCGS']) / cap
    I = f.cov('I'); mid = int(BASE_Y - cap / 2); r = runs_1d(I[mid]); m['cap_stem'] = r[0]['mass'] / cap
    l = f.cov('l'); b = f.box('l'); r = runs_1d(l[int(BASE_Y - b['top'] * 0.5)]); m['lower_stem'] = r[0]['mass'] / cap
    H = f.cov('H'); bx = f.box('H'); col = int(BASE_X + (bx['left'] + bx['right']) / 2); r = runs_1d(H[:, col]); m['h_bar'] = r[0]['mass'] / cap
    O = f.cov('O'); bo = f.box('O'); row = int(BASE_Y - (bo['top'] + bo['bottom']) / 2); r = runs_1d(O[row]); m['O_side'] = r[0]['mass'] / cap
    colO = int(BASE_X + (bo['left'] + bo['right']) / 2); r = runs_1d(O[:, colO]); m['O_top'] = r[0]['mass'] / cap
    m['O_width_over_height'] = (bo['right'] - bo['left']) / (bo['top'] - bo['bottom'])
    return m
def compare(m, J):
    V = J['vertical_metrics']; S = J['vertical_stems']; B = J['horizontal_bars']; R = J['rounds']['O']
    target = [  # name, font value, pinterest value, tolerance (relative) that still looks identical
        ('x_height',   m['x_height'],   V['x_height']['design_estimate'], 0.015),
        ('ascender',   m['ascender'],   V['ascender']['design_estimate'], 0.015),
        ('descender_p_q', m['descender_p_q'], V['descender_p_q'] ['design_estimate'], 0.04),
        ('digit_height', m['digit_height'], 1.0, 0.015),
        ('round_overshoot', m['round_overshoot'], V['cap_overshoot_top'] ['design_estimate'], 0.5),
        ('cap_stem',   m['cap_stem'],   None,
0.04),
        ('lower_stem', m['lower_stem'], None,
0.05),
        ('h_bar',      m['h_bar'],      None,
0.05),
        ('O_side',     m['O_side'],     None,
0.05),
        ('O_top',      m['O_top'],      None,
0.05),
        ('O_width_over_height', m['O_width_over_height'], R['outer_superellipse']['width_over_height'], 0.02)]
    return target
def width_error(f, J):
    errs = {}
    cap = f.box('H')['top']
    for ch, g in J['glyphs'].items():
        if not (ch.isalnum()): continue
        if f.cmap.get(ord(ch)) is None: continue
        b = f.box(ch); w = (b['right'] - b['left']) / cap
        errs[ch] = (w - g['width_over_cap']) / g['width_over_cap']
    return errs
def fit_tracking(f, J, size_per_cap):
    """least-squares letter-spacing (px per glyph) from the measured ink-left positions of every word/alphabet sequence"""
    ts = []; res = []
    for s in J['layout_sequences']:
        txt = s['text'];
        if len(txt) < 3 or any(f.adv_lsb(c) is None for c in txt): continue
        S = s['cap_px'] * size_per_cap                       # font size in px that gives the measured cap height
        pos = []; acc = 0.0; x0 = None
        for i, c in enumerate(txt):
            adv, xmin = f.adv_lsb(c)
            left = acc + xmin
            if x0 is None: x0 = left
            pos.append((left - x0) * S / f.upm); acc += adv
        pos = np.array(pos); meas = np.array(s['left_px']); i = np.arange(len(txt))
        r = meas - pos; t = float((i * r).sum() / (i * i).sum()); ts.append(t / S)
        res.append(np.sqrt(np.mean((r - i * t) ** 2)) / s['cap_px'])
    return float(np.median(ts)), float(np.median(res)), len(ts)
def stem_for_wght(path, w):
    f = Face(path, w); return measure_font(f)['cap_stem']
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('font'); ap.add_argument('--target', default='regular', choices=['regular', 'medium', 'bold'])
    ap.add_argument('--wght', type=float, default=None, help='force a wght value on a variable font'); ap.add_argument('--json'); ap.add_argument('--measurements', default=os.path.join(HERE, 'pinterest_font_measurements.json'))
    a = ap.parse_args(); J = json.load(open(a.measurements))
    want_stem = {'regular': J['weights']['regular']['cap_stem_over_cap'], 'medium': J['weights']['medium']['cap_stem_over_cap'], 'bold': J['weights'] ['bold_or_semibold']['cap_stem_over_cap']}[a.target]
    f = Face(a.font); wght = a.wght
    if f.variable and wght is None:
        ax = [x for x in f.tt['fvar'].axes if x.axisTag == 'wght']
        if ax:
            lo, hi = ax[0].minValue, ax[0].maxValue; best = None
            for w in np.linspace(lo, hi, 13):
                e = abs(stem_for_wght(a.font, float(w)) - want_stem)
                if best is None or e < best[0]: best = (e, float(w))
            lo2, hi2 = max(lo, best[1] - (hi - lo) / 12), min(hi, best[1] + (hi - lo) / 12)
            for w in np.linspace(lo2, hi2, 9):
                e = abs(stem_for_wght(a.font, float(w)) - want_stem)
                if e < best[0]: best = (e, float(w))
            wght = best[1]; f = Face(a.font, wght)
    m = measure_font(f); cap_frac = m['cap_px_at_1000'] / BIG        # cap height as a fraction of the em
    # stems/bars/rounds targets depend on the weight chosen
    scale = want_stem / J['weights']['regular']['cap_stem_over_cap']
    rows = compare(m, J)
    fixed = {'cap_stem': want_stem, 'lower_stem': S_low(J) * scale, 'h_bar': B_bar(J) * scale, 'O_side': R_side(J) * scale, 'O_top': R_top(J) * scale}
    lines = []; pens = []
    for name, val, tgt, tol in rows:
        tgt = fixed.get(name, tgt); err = (val - tgt) / tgt
        pens.append(min(1.0, abs(err) / (tol * 2))); lines.append((name, val, tgt, err, tol))
    werr = width_error(f, J); wrms = float(np.sqrt(np.mean([e * e for e in werr.values()]))) if werr else None
    pens.append(min(1.0, wrms / 0.08) if wrms is not None else 1.0)
    trk, trk_res, nseq = fit_tracking(f, J, 1.0 / cap_frac / f.upm * f.upm / 1.0 if False else (1.0 / cap_frac))
    pens.append(min(1.0, trk_res / 0.02))
    score = 10 * (1 - float(np.mean(pens)))
    print(f"\nfont: {os.path.basename(a.font)}   target weight: {a.target}" + (f"   wght = {wght:.0f}" if wght is not None else ''))
    print(f"cap height = {cap_frac:.4f} em   (x-height {m['x_height']*cap_frac:.4f} em)\n")
    print(f"{'metric':22s}{'this font':>11s}{'Pinterest':>11s}{'error':>9s} verdict")
    for name, val, tgt, err, tol in lines:
        print(f"{name:22s}{val:11.4f}{tgt:11.4f}{err*100:8.1f}%   {'ok' if abs(err) <= tol else 'visible difference'}")
    if wrms is not None:
        worst = sorted(werr.items(), key=lambda kv: -abs(kv[1]))[:6]
        print(f"{'glyph ink widths':22s}{'':11s}{'':11s}{wrms*100:8.1f}%   rms over {len(werr)} glyphs; worst: " + ', '.join(f"{c} {e*100:+.0f}%" for c, e in worst))
    print(f"{'letter-spacing':22s}{trk:11.4f} em   fitted from {nseq} measured words/alphabets, residual {trk_res*100:.1f}% of cap")
    print(f"\nMATCH SCORE  {score:.1f} / 10   (each metric loses points linearly up to twice its 'looks identical' tolerance)")
    print("\nSETTINGS")
    for k in ('L_small', 'L_mid', 'L_big'):
        sz = next(s for s in J['sizes'] if s['image'] == k)
        print(f"  screenshot scale {k:8s} cap {sz['cap_px']:6.2f}px  -> font-size {sz['cap_px']/cap_frac:6.2f}px   letter-spacing {trk:+.4f}em ({trk*sz['cap_px']/cap_frac:+.2f}px)")
    print(f"  CSS:  font-size: calc(var(--pinterest-cap-px) / {cap_frac:.4f});  letter-spacing: {trk:+.4f}em;" + (f"  font-variation-settings: 'wght' {wght:.0f};" if wght is not None else ''))
    if not f.variable:
        d = (want_stem - m['cap_stem']) * cap_frac
        print(f"  static font: stem differs by {d*100:+.2f}% of the em -> to match, thicken/thin every stroke by {d/2*100:+.2f}% em per side (e.g. -webkit-text-stroke / path offset), or pick the weight whose cap_stem is closest to {want_stem:.4f}")
    if a.json:
        json.dump(dict(font=os.path.basename(a.font), target=a.target, wght=wght, cap_height_em=cap_frac, letter_spacing_em=trk, score=score,
                       metrics={n: dict(font=v, pinterest=t, error=e) for n, v, t, e, _ in lines}, glyph_width_rms_error=wrms), open(a.json, 'w'), indent=1)
def S_low(J): return J['vertical_stems']['low_l']['mean']
def B_bar(J): return J['horizontal_bars']['H_crossbar']['mean']
def R_side(J): return J['rounds']['O']['side_thickness']['mean']
def R_top(J): return J['rounds']['O']['top_bottom_thickness']['mean']
if __name__ == '__main__': main()
