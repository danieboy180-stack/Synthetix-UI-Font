"""Diagonal and superellipse probes for reference/measurements_2026-11-28, shared by verify_measurement_json.py (screenshots) and target_deltas.py (fonts).
Both are applied to a 0..1 coverage array and a glyph box {top, bottom, left, right} in array pixel coordinates (edge coordinates, y down).
DIAG: thickness = mean horizontal run mass * cos(angle), angle = atan(|slope|) of the stroke centre line over a row range. The row range / run index per glyph was
calibrated on the screenshots against the JSON's own numbers (never against the font); X and x are NOT reproduced (crossing strokes) and are not applied.
SUPERELLIPSE: n minimising sum((|x/a|^n + |y/b|^n - 1)^2) over the outer (and inner) boundary points at 50% coverage, centred on the box centre."""
import math
import numpy as np
DIAG = {'V': (.25, .5, 0, 'mean'), 'A': (.2, .8, 1, 'mean'), 'N': (.25, .5, 1, 'mean'), 'Z': (.3, .7, -1, 'mid'), 'W': (.25, .5, 0, 'mean'), 'Y': (.1, .4, 0, 'mean'), 'v': (.25, .5, 0, 'mid'), 'z': (.25, .5, -1, 'mid')}

def _runs(p, thr=0.04):
    idx = np.where(p > thr)[0]; out = []
    if len(idx) == 0: return out
    s = prev = idx[0]; segs = []
    for r in idx[1:]:
        if r - prev > 1: segs.append((s, prev)); s = r
        prev = r
    segs.append((s, prev))
    return [dict(start=a, end=b, mass=float(p[a:b + 1].sum())) for a, b in segs]

def diagonal(cov, box, ch, pad=4):
    lo, hi, idx, mode = DIAG[ch]; x0, x1 = max(int(box['left']) - pad, 0), int(box['right']) + pad + 1
    ys = []; cx = []; ms = []
    for y in range(int(math.ceil(box['top'] + lo * (box['bottom'] - box['top']))), int(math.floor(box['top'] + hi * (box['bottom'] - box['top']))) + 1):
        rr = _runs(cov[y, x0:x1])
        if len(rr) > (idx if idx >= 0 else -idx - 1):
            r = rr[idx]; seg = cov[y, x0 + r['start']:x0 + r['end'] + 1]
            ys.append(y + .5); cx.append((seg * np.arange(r['start'], r['end'] + 1)).sum() / seg.sum() + .5 + x0); ms.append(r['mass'])
    ys, cx, ms = map(np.array, (ys, cx, ms))
    ang = math.degrees(math.atan(abs(np.polyfit(ys, cx, 1)[0])))
    return ang, (ms.mean() if mode == 'mean' else ms[len(ms) // 2]) * math.cos(math.radians(ang))

def _cross(p, thr=.5):
    """sub-pixel positions where the 1-D coverage profile crosses thr (edge coordinates)."""
    out = []
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        if (a - thr) * (b - thr) < 0: out.append(i + .5 + (thr - a) / (b - a))
    return out

def superellipse(cov, box, inner=False, pad=3):
    """fit n for the outer boundary (or the counter boundary) of a round glyph. returns dict(n, width_over_height, half_w, half_h, rms)"""
    x0, x1 = max(int(box['left']) - pad, 0), int(box['right']) + pad + 1; y0, y1 = max(int(box['top']) - pad, 0), int(box['bottom']) + pad + 1
    pts = []
    for y in range(y0, y1):
        c = _cross(cov[y, x0:x1])
        if inner:
            if len(c) >= 4: pts += [(x0 + c[1], y + .5), (x0 + c[2], y + .5)]
        elif len(c) >= 2: pts += [(x0 + c[0], y + .5), (x0 + c[-1], y + .5)]
    for x in range(x0, x1):
        c = _cross(cov[y0:y1, x])
        if inner:
            if len(c) >= 4: pts += [(x + .5, y0 + c[1]), (x + .5, y0 + c[2])]
        elif len(c) >= 2: pts += [(x + .5, y0 + c[0]), (x + .5, y0 + c[-1])]
    P = np.array(pts); xmin, xmax, ymin, ymax = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()
    cx, cy, a, b = (xmin + xmax) / 2, (ymin + ymax) / 2, (xmax - xmin) / 2, (ymax - ymin) / 2
    u, v = np.abs(P[:, 0] - cx) / a, np.abs(P[:, 1] - cy) / b
    best = min((float(((u ** n + v ** n - 1) ** 2).sum()), n) for n in np.arange(1.5, 4.0001, .005))
    n = best[1]; r = (u ** n + v ** n) ** (1 / n); rms = float(np.sqrt(np.mean(((1 / r - 1) * np.hypot(P[:, 0] - cx, P[:, 1] - cy)) ** 2)))
    return dict(n=float(n), width_over_height=float(a / b), half_w=float(a), half_h=float(b), rms_px=rms)
