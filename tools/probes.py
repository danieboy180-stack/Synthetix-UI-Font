"""Shared probe definitions for reference/measurements_2026-11-28 (used by verify_measurement_json.py on the screenshots and by target_deltas.py on fonts).
(json key, glyph, glyph class, 'row'|'col'|'colext' (sub-pixel extent via edges_1d, the author's hyphen definition), fraction of the glyph box from its top / left, take the run nearest the glyph centre, run index)
A probe is only trusted on a font after it reproduced the JSON's own px value on the screenshots (tools/verify_measurement_json.py)."""
PROBES = [
    ('vertical_stems.cap_I', 'I', 'upper', 'row', .50, False, 0), ('vertical_stems.cap_H', 'H', 'upper', 'row', .22, False, 0), ('vertical_stems.cap_E', 'E', 'upper', 'row', .22, False, 0),
    ('vertical_stems.cap_F', 'F', 'upper', 'row', .22, False, 0), ('vertical_stems.cap_L', 'L', 'upper', 'row', .30, False, 0), ('vertical_stems.cap_N', 'N', 'upper', 'row', .50, False, 0),
    ('vertical_stems.cap_T', 'T', 'upper', 'row', .60, True, 0),
    ('vertical_stems.low_l', 'l', 'lower', 'row', .50, False, 0), ('vertical_stems.low_h', 'h', 'lower', 'row', .25, False, 0), ('vertical_stems.low_b', 'b', 'lower', 'row', .25, False, 0),
    ('vertical_stems.low_i', 'i', 'lower', 'row', .75, False, 0), ('vertical_stems.low_d', 'd', 'lower', 'row', .25, False, 0), ('vertical_stems.low_k', 'k', 'lower', 'row', .25, False, 0),
    ('vertical_stems.low_n', 'n', 'lower', 'row', .75, False, 0), ('vertical_stems.low_m', 'm', 'lower', 'row', .75, False, 0), ('vertical_stems.low_p', 'p', 'lower', 'row', .75, False, 0),
    ('vertical_stems.low_q', 'q', 'lower', 'row', .75, False, -1),
    ('vertical_stems.digit_1', '1', 'digit', 'row', .50, False, -1), ('vertical_stems.digit_4', '4', 'digit', 'row', .85, False, 0), ('vertical_stems.sym_excl', '!', 'digit', 'row', .225, False, 0),
    ('horizontal_bars.H_crossbar', 'H', 'upper', 'col', .50, False, 0), ('horizontal_bars.E_top', 'E', 'upper', 'col', .80, False, 0), ('horizontal_bars.E_middle', 'E', 'upper', 'col', .80, False, 1),
    ('horizontal_bars.E_bottom', 'E', 'upper', 'col', .80, False, 2), ('horizontal_bars.F_top', 'F', 'upper', 'col', .80, False, 0), ('horizontal_bars.T_bar', 'T', 'upper', 'col', .15, False, 0),
    ('horizontal_bars.Z_top', 'Z', 'upper', 'col', .30, False, 0), ('horizontal_bars.Z_bottom', 'Z', 'upper', 'col', .70, False, -1),
    ('horizontal_bars.z_top', 'z', 'lower', 'col', .30, False, 0), ('horizontal_bars.z_bottom', 'z', 'lower', 'col', .70, False, -1), ('horizontal_bars.A_crossbar', 'A', 'upper', 'col', .50, False, 1),
    ('horizontal_bars.seven_top', '7', 'digit', 'col', .50, False, 0), ('horizontal_bars.five_top', '5', 'digit', 'col', .70, False, 0), ('horizontal_bars.hyphen_thickness', '-', 'digit', 'colext', .50, False, 0),
    ('horizontal_bars.e_top_arc', 'e', 'lower', 'col', .50, False, 0), ('horizontal_bars.e_crossbar', 'e', 'lower', 'col', .50, False, 1), ('horizontal_bars.e_bottom_arc', 'e', 'lower', 'col', .50, False, 2),
    ('rounds.O.side_thickness', 'O', 'upper', 'row', .50, False, 0), ('rounds.O.top_bottom_thickness', 'O', 'upper', 'col', .50, False, 0),
    ('rounds.o.side_thickness', 'o', 'lower', 'row', .50, False, 0), ('rounds.o.top_bottom_thickness', 'o', 'lower', 'col', .50, False, 0),
    ('rounds.0.side_thickness', '0', 'digit', 'row', .50, False, 0), ('rounds.0.top_bottom_thickness', '0', 'digit', 'col', .50, False, 0)]
