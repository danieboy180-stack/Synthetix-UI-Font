"""Run the measurement author's fit_raw_font.py (reference/measurements_2026-11-28/fit_raw_font.py, reconstructed verbatim from the PDF) on every shipped
Synthetix font and store the exact output. Static: Regular->regular, Medium->medium, SemiBold->bold target. Variable: all three targets (wght search).
Writes reports/session2/fit/<font>_<target>.txt and .json and reports/session2/fit/SUMMARY.json.
NOTE: the author's width and tracking rows compare against REGULAR specimen data, so for the medium/bold targets only the stem/bar/round rows are meaningful."""
import os, sys, io, json, contextlib, functools
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); MD = os.path.join(ROOT, 'reference/measurements_2026-11-28')
sys.path.insert(0, MD)
import fit_raw_font as F
F.stem_for_wght = functools.lru_cache(maxsize=None)(F.stem_for_wght)        # same maths; the wght search is shared between targets
OUT = os.path.join(ROOT, 'reports/session2/fit'); os.makedirs(OUT, exist_ok=True)
JOBS = [('fonts/ttf/SynthetixUI-Regular.ttf', 'regular'), ('fonts/ttf/SynthetixUI-Medium.ttf', 'medium'), ('fonts/ttf/SynthetixUI-SemiBold.ttf', 'bold'),
        ('fonts/variable/SynthetixUI[wght].ttf', 'regular'), ('fonts/variable/SynthetixUI[wght].ttf', 'medium'), ('fonts/variable/SynthetixUI[wght].ttf', 'bold')]
summary = []
for rel, target in JOBS:
    stem = os.path.basename(rel).replace('.ttf', '').replace('[wght]', '-VF'); base = os.path.join(OUT, '%s_%s' % (stem, target))
    sys.argv = ['fit_raw_font.py', os.path.join(ROOT, rel), '--target', target, '--measurements', os.path.join(MD, 'pinterest_font_measurements.json'), '--json', base + '.json']
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): F.main()
    open(base + '.txt', 'w').write(buf.getvalue())
    r = json.load(open(base + '.json')); m = r['metrics']
    summary.append(dict(font=stem, target=target, wght=r['wght'], cap_height_em=r['cap_height_em'], letter_spacing_em_no_kerning=r['letter_spacing_em'], match_score_author=r['score'],
                        cap_stem_err_pct=100 * m['cap_stem']['error'], lower_stem_err_pct=100 * m['lower_stem']['error'], h_bar_err_pct=100 * m['h_bar']['error'], O_side_err_pct=100 * m['O_side']['error'],
                        glyph_width_rms_pct=100 * r['glyph_width_rms_error']))
    print('%-26s target %-8s wght %-6s cap %.4f em  ls(no kern) %+.4f em  cap_stem %+5.1f%%  score %.1f/10' % (stem, target, r['wght'], r['cap_height_em'], r['letter_spacing_em'], summary[-1]['cap_stem_err_pct'], r['score']))
json.dump(summary, open(os.path.join(OUT, 'SUMMARY.json'), 'w'), indent=1)
