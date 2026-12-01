# ERRATA (session 1 statements that session 2 shows to be wrong)

## E1. Weight / stem conclusions (reports/session1/SCREENSHOT_MEASUREMENTS.md, reports/PROGRESS.md of session 1, AMENDMENTS proposal C)
**Said:** the reference is monolinear (vertical/horizontal stem 0.997); Synthetix Regular vertical stems are 11-18% too heavy; 5 of 10 stems within 5%; Medium/SemiBold stems "differ by glyph".
**Cause:** my stem code summed coverage only inside a 50%-threshold bounding box, dropping faint edge pixels. Reference stems came out 3-7% too thin (`l` 0.1099 vs the correct 0.1166, `I` 0.1157 vs 0.1239). The author's kit (`runs_1d`, threshold 0.04) keeps them; it reproduces 153/153 of its own numbers on the same pixels.
**Correct:** reference cap stems 0.1239, horizontal bars 0.1196 (V/H 1.036), lowercase stems 0.1166 (uniform). Synthetix Regular: cap stem +2.6% (`I`), bars +2.8%, lowercase `l` +6.6%, `O` side +6.5%. The real problem is **uneven stems inside Synthetix**: `b d p q` about +14%, `E F` about -7%, `e` crossbar +12%, `Z z` diagonals +31%/+37%, `N` diagonal +21%. 22 of 43 stem/bar/round probes are within 5%, 14 within 3% (`reports/session2/TARGET_DELTAS.md`).
**Status of proposal C:** withdrawn (its evidence was wrong); its intent (same method for reference and font) is now implemented by `tools/probes.py` and folded into proposal E.

## E2. Weight axis table (session 1)
Superseded. With the author's tool: variable `wght` 483 matches the Pinterest medium stem (cap stem -0.5%) and `wght` 583 the bold/semibold stem (-0.6%). Static Medium is +3.3%, SemiBold +2.4%.

## E3. Session-1 PROGRESS.md score-table row "Stems"
Replace "same-method re-measure: 5/10 within 5%, 3/10 within 3%, Regular only" by: Regular, 43 probes, 22 within 5%, 14 within 3%; the four rubric families: cap stem +2.6% (within 3%), horizontal bar +2.8% (within 3%), lowercase stem +6.6%, round +6.5% (outside): 2 of 4 within 3% = FAIL. 600/700 still NOT MEASURED (Medium is one size, Bold one sample).

## E4. Not affected
Vertical proportions, glyph widths, Font Bakery results, UFO round trip, IoU numbers, reproducibility findings, CI findings.
