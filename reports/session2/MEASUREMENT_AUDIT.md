# Audit of the 2026-11-28 measurement

Every check is a script in `tools/`; numbers come from `reports/session2/*.json`.

| # | check | result |
|---|---|---|
| 1 | JSON `.bak` vs the 83-page PDF | identical ignoring whitespace, 2518 numeric tokens equal |
| 2 | `glyph_table.csv` vs JSON glyph section | 632 values, 0 mismatches (my first attempt compared nothing because of long column names; fixed and counted) |
| 3 | JSON internal arithmetic | `width_over_cap` = mean(px/cap) within 0.00011; `width_std` is the sample std for 79/79 |
| 4 | stems, bars, rounds, diagonals re-measured on the repo's pangram crops with the author's own kit | 153/153 within 0.15 px, median 0.0035, max 0.097 px; angles 0.91 deg; exponents 0.023 |
| 5 | vertical metrics vs my session-1 independent measurement | x-height .7110 vs .7109, ascender 1.0406 vs 1.0406, descender .2423 vs .2424 |
| 6 | glyph widths vs my session-1 independent measurement | 76 of 79 within 0.016 cap; the other 3 (`"`, `)`, `/`) are errors of my session-1 tool |
| 7 | colours on the screenshots | 8/8 exact; dark secondary text #979795 is not confirmable from a JPEG |
| 8 | Medium and Bold | Medium 0.1506 (JSON 0.1507); Bold D stem 13.176 px (JSON 13.18) |
| 9 | frozen scorer reference vs this data | frozen widths are whole pixels: mean +0.29 px, rms 0.54 px, 8/79 off by more than 1 px, 21 by more than 0.5 px; gaps rms 0.59 px, 5/50 over 1 px, 23 over 0.5 px |
| 10 | step 19 (variation across sizes over 3%) | 1 of 79 glyphs rejected: l (3.97%); explained by its 5.5 px width |

## Things that are weak in the data (not wrong, but limits)
* source file `…101521_Pinterest.jpg` cited by the JSON was not delivered; dark mode is a distorted JPEG
* Medium = one size; Bold = one sample
* hyphen thickness uses a different definition (sub-pixel extent, not coverage sum) and has the largest spread (5%)
* X and x diagonals cannot be reproduced; they are excluded

## Mistakes of mine that this audit exposed (corrected in reports/ERRATA.md)
1. Session-1 stem numbers were biased 3-7% low (edge pixels below 50% were dropped). The conclusions drawn from them were wrong.
2. A first CSV comparison matched no columns and "passed".
3. My audit probe for the `T` stem picked a neighbour's edge; fixed by choosing the run nearest the glyph centre.
