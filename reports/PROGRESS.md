# PROGRESS (cumulative; session 2 = 2026-11-29)

**Branch:** `phase-a-foundation`. Session 1 (12 commits) is on GitHub; session 2 commits are local until you push the new bundle.
**Verdict:** partial, **28 evidenced of 100** points; **0 earned**. No total /100 and no contract likeness /10 are printed (Shape IoU, 600/700 stems and string render have no accepted evidence).
The measurement author's own tool gives Synthetix Regular **5.9/10**, and the variable font at the matched weights 6.5/10; that is the tool's number, not the contract's likeness.

## What changed in session 2
* New measurement ingested, audited and applied: `reference/measurements_2026-11-28/` (319 entries, 0 unaccounted; 153/153 re-measurements reproduce).
* **CI run #1 on your push FAILED after 11 s.** Cause: my `requirements.txt` pinned `pillow==13.0.0.post1`, which PyPI does not have. Fixed (`pillow==13.0.0`), verified by a real install in a clean venv; not yet re-run on GitHub.
* **I corrected my own session-1 error** (stems/weight): `reports/ERRATA.md`.
* Found that you uploaded the bundle onto `main` (a stray 4.6 MB file) and that `v5-stackra-sans` / `v6-stackra-sans` branches exist (glyph drawings, no font binaries). Neither is changed.

## 1. Steps completed
| step | status |
|---|---|
| 1-4, 6-8, 10 | done in session 1 (unchanged; 4: 28/28 files reproduce, 7: UFO round trip 626/626) |
| 3 | requirements pin fixed (above) |
| 5 CI | red on GitHub (cause fixed, not re-run); every fast-job command passes locally and in a clean venv |
| 9 issues | 76 specs ready, 0 created (needs a token; run `python tools/create_issues.py` in the Codespace) |
| 11 capture protocol | filled: app 14.38.0 (14388010); device model/dpi still unknown |
| 12 re-captures | partial: Regular 3 sizes; Medium 1 size; bold 1 sample (`Dani`, cap 70) |
| 16-18 bitmaps + per-glyph measurement | done: 334 bitmaps + the 79-glyph table (widths at 3 sizes, top, bottom, ink area), verified |
| 19 reject glyphs varying > 3% across sizes | done: l only (5.4 px wide: pixel limited) |
| 21-23 IoU, heatmaps, ranking | provisional (letters median 0.828); plus `reports/session2/PHASE_C_WORKLIST.md` |
| 24-25 SemiBold/Bold, dark mode | partial (see NEEDS) |
| 26 versioned references | done |

## 2. Score table (CONTRACT_98; points earned only when a script's number meets the full-marks rule)
| component | pts | evidence | result |
|---|---|---|---|
| Shape IoU | 20 | `reports/session1/glyph_iou.json` (provisional method D) | NOT MEASURED under the contract |
| Glyph widths | 8 | frozen scorer 68/79 within 1 px; new sub-pixel data (proposal E) 73/79 = 92.4% within 0.5 px at 16 px | FAIL (need 98%) |
| Held-out pair gaps | 10 | frozen scorer 40/49 (81.6%); new data (not held-out verified) 106/107 within 1 px | FAIL on the frozen scorer; would pass on the new data if E is approved |
| Vertical metrics | 5 | frozen scorer 8/9 (Q below baseline); new data: all metrics within 1 px, five glyph bottoms outside 0.5 px (@ 1.99, / 1.44, Q 0.95, ) 0.70, ( 0.63) | FAIL |
| Stems | 7 | 43 probes, 22 within 5%, 14 within 3%; of the 4 rubric families cap stem +2.6% and bar +2.8% pass, lowercase +6.6% and round +6.5% fail | FAIL (Regular); 600/700 NOT MEASURED |
| String render match | 5 | none | NOT MEASURED |
| Font Bakery | 8 | 2 FAIL on all 4 files (nested components uni013F/uni0140/uni1ECB; Mac name records) | FAIL |
| Coverage | 4 | contract gate 3 | PARTIAL |
| Confusables | 5 | default FAIL (I~l 1.00, rn~m 0.75), ss13+zero all 7 pass | evidenced; PASS only if amendment B is approved |
| Kerning review, Engines/OS, Real screens, Name clearance, Legal, Distinct | 5+7+6+4+3+3 | none | NOT DONE / NOT MEASURED |

Evidenced points: widths 8 + pair gaps 10 + vertical 5 + confusables 5 = **28 of 100**. Earned: 0.

## 3. Glyphs touched
None (Phase C not started: rule 5, and amendments D/E decide how IoU and the references are scored). Targets for every glyph: `reference/measurements_2026-11-28/glyph_table.csv`; deltas `reports/session2/glyph_deltas_Regular.csv`; order `reports/session2/PHASE_C_WORKLIST.md`.

## 4. Worst 5 remaining gaps
1. **Shape**: letters median IoU 0.828, 41/52 below 0.88; J 0.35, K 0.55 (provisional); the reference `3` has a flat top.
2. **Uneven stems/diagonals**: `b d p q` +14%, `E F` -7%, `e` crossbar +12%, `Z z` diagonals +31%/+37%, `N` +21%; 21 of 43 probes outside 5% while the reference lowercase stems are uniform.
3. **Round glyphs**: `O o 0` are 3.7% / 3.0% / 1.6% too wide, round overshoot is 33% too small, `i` dot 10% too narrow.
4. **Glyph edges/widths**: hyphen +1.21 px wide and +48% ink; `( )` about +1 px; `J` -0.83 px; `@` `/` `Q` bottoms 1.99 / 1.44 / 0.95 px too high.
5. **Quality gates**: Font Bakery 2 FAIL, CI red until re-run, no engine/device/review evidence. Spacing itself is good (kerning on: 101/107 pairs within 0.5 px); the one disputed baked value is Regular tracking (about -4.8 units, Phase D).

## 5. Blockers
* Push of session 2 and a green CI run (needs you; see NEEDS_FROM_DANIEL.md).
* Amendments A, B, D, E, F need your decision (C withdrawn).
* Phase B still lacks: Medium/SemiBold/Bold at 3 sizes, dark mode as PNG, big digits, the undelivered `...101521` file.

## 6. Next 3 actions
1. Push the session-2 bundle, then read the CI result and fix any step it names.
2. You decide amendments E (adopt the new reference) and D (IoU method).
3. Write DNA specs for `J`, `K`, `O` from the new targets and start Phase C on `J`.
