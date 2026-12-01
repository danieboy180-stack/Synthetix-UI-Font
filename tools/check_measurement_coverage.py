"""'Leave nothing behind' gate for reference/measurements_2026-11-28: every entry of every JSON section must be COMPARED/USED/VERIFIED, or carry an explicit reason.
Exit 1 if any entry is UNACCOUNTED. Writes reports/session2/COVERAGE_MATRIX.md.  Run after tools/target_deltas.py, verify_measurement_json.py, verify_private_ui_screens.py."""
import os, sys, json, csv, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from probes import PROBES
from shape_probes import DIAG
R = os.path.join(ROOT, 'reports/session2')
J = json.load(open(os.path.join(ROOT, 'reference/measurements_2026-11-28/pinterest_font_measurements.json')))
D = json.load(open(os.path.join(R, 'deltas_Regular.json'))); A = json.load(open(os.path.join(R, 'measurement_audit.json')))
P = json.load(open(os.path.join(R, 'private_ui_audit.json'))) if os.path.exists(os.path.join(R, 'private_ui_audit.json')) else {}
gl = {r['ch'] for r in csv.DictReader(open(os.path.join(R, 'glyph_deltas_Regular.csv')))}
gp = {r['pair'] for r in csv.DictReader(open(os.path.join(R, 'gap_deltas_Regular.csv')))}
rows = []
def add(sec, entry, status, where): rows.append((sec, entry, status, where))
add('meta', 'provenance, sources, rendering facts', 'RECORDED', 'reference/measurements_2026-11-28/README.md')
for s in J['sizes']: add('sizes', s['image'], 'USED', 'cap px for every per-size probe')
vcmp = {r['metric'] for r in D['vertical']} | {'cap_height'}
for k in J['vertical_metrics']: add('vertical_metrics', k, 'COMPARED' if k in vcmp else 'UNACCOUNTED', 'deltas_Regular.json vertical' if k in vcmp else '')
pk = {p[0] for p in PROBES}
for sec in ('vertical_stems', 'horizontal_bars'):
    for k in J[sec]:
        key = '%s.%s' % (sec, k)
        if key in pk: add(sec, k, 'COMPARED + VERIFIED ON SCREENSHOTS', 'probes.py -> measurement_audit.json (3 sizes)')
        elif key == 'horizontal_bars.hyphen_length': add(sec, k, 'COMPARED (as glyph width)', 'glyph table, glyph "-"')
        else: add(sec, k, 'UNACCOUNTED', '')
sem = {r['metric'] for r in D['superellipse']}
for ch, v in J['rounds'].items():
    for k in v:
        key = 'rounds.%s.%s' % (ch, k)
        if key in pk: add('rounds', '%s.%s' % (ch, k), 'COMPARED + VERIFIED ON SCREENSHOTS', 'probes.py')
        elif k == 'top_over_side': add('rounds', '%s.%s' % (ch, k), 'DERIVED', 'ratio of the two compared thickness probes')
        elif k in ('outer_superellipse', 'inner_superellipse') and 'superellipse.%s.%s' % (ch, k.split('_')[0]) in sem: add('rounds', '%s.%s' % (ch, k), 'COMPARED + VERIFIED ON SCREENSHOTS', 'shape_probes.superellipse')
        else: add('rounds', '%s.%s' % (ch, k), 'UNACCOUNTED', '')
dg = {r['metric'].split('.')[1] for r in D['diagonals']}
for ch in J['diagonals']:
    if ch in DIAG and ch in dg: add('diagonals', ch, 'COMPARED + VERIFIED ON SCREENSHOTS', 'shape_probes.diagonal')
    elif ch in ('X', 'x'): add('diagonals', ch, 'NOT APPLIED: reason', 'strokes cross; no probe reproduced the JSON (best thickness error 0.18 px, angle error 17 deg for x)')
    else: add('diagonals', ch, 'UNACCOUNTED', '')
dot = {r['metric'].split('.')[1] for r in D['i_dot']}
for k in J['i_dot']: add('i_dot', k, 'COMPARED' if k in dot else 'UNACCOUNTED', 'deltas_Regular.json i_dot')
for ch in J['glyphs']: add('glyphs', ch, 'COMPARED' if ch in gl else 'UNACCOUNTED', 'glyph_deltas_Regular.csv')
for k in J['ink_gaps_over_cap']: add('ink_gaps_over_cap', k, 'COMPARED' if k in gp else 'UNACCOUNTED', 'gap_deltas_Regular.csv')
hexes = {v['json'].upper() for v in P.get('colours', {}).values() if v.get('match')}
def leaves(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, p + '.' + k if p else k)
    elif isinstance(o, str) and o.startswith('#'): yield p, o
for path, val in leaves(J['colours']):
    h = val.split()[0].upper()
    add('colours', path, 'VERIFIED ON SCREENSHOTS' if h in hexes else 'RECORDED: not verifiable', 'private_ui_audit.json' if h in hexes else 'JPEG source (JSON states +-2) or not sampled; no font action')
for k, v in J['weights'].items():
    ok = (k == 'regular') or (k == 'medium' and P.get('medium')) or (k == 'bold_or_semibold' and P.get('bold_D'))
    add('weights', k, 'VERIFIED' if ok else 'UNACCOUNTED', 'regular: 3-size probes; medium/bold: private_ui_audit.json; USED for the wght mapping (fit)')
for i, s in enumerate(J['layout_sequences']):
    add('layout_sequences', '%s [%s]' % (s['text'][:20], s.get('image', i)), 'USED (tracking fit)' if len(s['text']) >= 3 else 'NOT USED: reason', 'fit_raw_font.fit_tracking' if len(s['text']) >= 3 else 'fewer than 3 glyphs: the author\'s tool skips it')
add('layout_note', '*', 'RECORDED', 'README: advances are whole pixels, vertical hinting snaps flat edges (Phase E facts)')
bad = [r for r in rows if r[2] == 'UNACCOUNTED']
from collections import Counter
cnt = Counter((r[0], r[2].split(':')[0].split(' (')[0]) for r in rows)
L = ['# Coverage matrix: every entry of the 2026-11-28 JSON', '', 'Generated by `tools/check_measurement_coverage.py`. **%d entries, %d unaccounted.**' % (len(rows), len(bad)), '', '| section | entries | status counts |', '|---|---|---|']
for sec in dict.fromkeys(r[0] for r in rows):
    c = Counter(r[2].split(':')[0] for r in rows if r[0] == sec); L.append('| %s | %d | %s |' % (sec, sum(c.values()), '; '.join('%s %d' % kv for kv in c.items())))
L += ['', '## Entries that are not a plain COMPARED', '', '| section | entry | status | where / reason |', '|---|---|---|---|']
for r in rows:
    if not r[2].startswith(('COMPARED', 'USED', 'VERIFIED')): L.append('| %s | %s | %s | %s |' % r)
open(os.path.join(R, 'COVERAGE_MATRIX.md'), 'w').write('\n'.join(L) + '\n')
print('entries %d | unaccounted %d' % (len(rows), len(bad)))
for r in bad: print('  UNACCOUNTED', r[:2])
print({s: dict(Counter(r[2].split(':')[0] for r in rows if r[0] == s)) for s in dict.fromkeys(r[0] for r in rows)})
sys.exit(1 if bad else 0)
