.PHONY: all build tokens verify clean-check
all: build tokens verify
build:
	python build/build_static.py && python build/build_variable_export.py
tokens:
	python tokens/build_tokens.py
verify:
	python tools/check_regression.py && python tools/run_checks.py && python tools/confusables.py && python tools/engine_parity.py chromium && python tools/contract_check.py
clean-check:
	python tools/check_reproducible.py

# second measurement (2026-11-28): everything in reports/session2 from the repo's files
session2:
	python tools/verify_measurement_json.py > /dev/null
	python tools/glyph_consistency.py
	python tools/target_deltas.py fonts/ttf/SynthetixUI-Regular.ttf --tag Regular > /dev/null
	python tools/run_fit.py
	python tools/make_session2_reports.py
	python tools/build_match_profile.py > /dev/null
	python tools/compare_frozen_reference.py > /dev/null
	python tools/check_measurement_coverage.py
.PHONY: session2
