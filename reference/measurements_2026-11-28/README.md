# Measurement set 2026-11-28 (second, independent measurement of Pinterest Sans UI text)

Delivered by Daniel on 2026-11-29. **Additive**: it does not replace any frozen input (`reference/report_reference.json`, `pinterest-sans-measured.json`, `v3-reports/glyph_table.json` stay locked by `reports/scorer.lock.json`). Whether it becomes the scorer's reference is amendment E in `reports/AMENDMENTS.md`, decided by Daniel.

## What it is
* Target: Pinterest Android app **14.38.0 (14388010)** (About screen, 2026-11-28), light theme, native pixels, grayscale antialiasing, text #000000 on #FFFFFF.
* Primary sources (per the JSON): the same three pangram sheets already in `reference/captures/` (cap height 44.004 / 48.988 / 56.012 px). Weights and colours come from UI screens.
* One source the JSON cites was **not delivered**: `Screenshot_20261128-101521_Pinterest.jpg`. The dark-mode source is a JPEG that the JSON itself calls resampled and vertically distorted (colours only).
* Content: vertical metrics, 20 vertical stems, 18 horizontal bars, round-glyph thicknesses and superellipse fits (O, o, 0), 10 diagonals, i dot, 79 glyphs (widths at three sizes, top, bottom, ink area), 107 ink-gap pairs (9 across a word space), colours, three weights, 35 layout sequences.

## Files
| file | bytes | sha256 (first 16) |
|---|---|---|
| `pinterest_font_measurements.json` | 56806 | `8fb90ffa746e1415` |
| `glyph_table.csv` | 4896 | `4120d74bae7a3c48` |
| `fit_raw_font.py` | 11580 | `b80cf8c4d146b515` |
| `originals/annotated_curves_strokes_weights.png` | 209884 | `6a632025b6b8017d` |
| `originals/annotated_specimen_light.png` | 244836 | `4f071ad513c52978` |
| `originals/fit_raw_font.PDF` | 34079 | `3265fc35f3cd71a7` |
| `originals/pinterest_font_measurements.PDF` | 144567 | `38394ea18a31ac46` |
| `originals/pinterest_font_measurements_json.bak` | 56806 | `8fb90ffa746e1415` |

`pinterest_font_measurements.json` is byte-identical to the delivered `pinterest_font_measurements_json.bak`. `fit_raw_font.py` was **reconstructed** from the PDF (exact character coordinates give the 4-space indentation; wrapped lines are rejoined by the 77-column wrap rule; non-breaking spaces became spaces; `'--measurements'` and `font-variation-settings` were split after a hyphen and glued). It parses and runs. The only information the PDF cannot give is the exact number of spaces at four wrap points inside printed strings (cosmetic alignment of the printed table); no computation depends on them.

## Audit (reports/session2/MEASUREMENT_AUDIT.md has the detail)
* files agree: CSV vs JSON 632 values, 0 mismatches; PDF text identical to the JSON (2518 numbers); JSON arithmetic consistent.
* **153 of 153** re-measurements of stems, bars, rounds and diagonals on the repo's crops reproduce the JSON (median 0.004 px, max 0.097 px); diagonal angles within 0.91 deg; superellipse exponents within 0.023.
* colours: 8 of 8 sampled colours exact; Medium re-measured 0.1506 (JSON 0.1507); Bold `D` stem 13.176 px (JSON 13.18).
* every entry is accounted for: `python tools/check_measurement_coverage.py` (319 entries, 0 unaccounted).

## Limits to keep in mind
* Medium: six labels, all at the **same** cap height (44.0 px): one size, not six. Bold/semibold: **one** sample (`Dani`, cap 70 px). Neither satisfies "real references at three sizes".
* Advances are whole pixels and flat edges snap to pixels: a gap has an inherent spread of about 0.42 px at cap 49.
* The author's width and tracking rows compare with REGULAR data; they are not meaningful for the medium/bold targets.
* Not applied: diagonals X and x (crossing strokes, probe does not reproduce).

## Tools that use it
`tools/verify_measurement_json.py` (audit), `tools/verify_private_ui_screens.py` (weights, colours; needs the private screenshots), `tools/target_deltas.py` (Synthetix vs every entry), `tools/run_fit.py` (the author's fit on every shipped font), `tools/glyph_consistency.py` (plan step 19), `tools/check_measurement_coverage.py`, `tools/build_match_profile.py` (CSS), `tools/compare_frozen_reference.py`.
