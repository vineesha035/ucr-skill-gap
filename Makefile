.PHONY: test run dashboard collect
test:
	python -m pytest -q
run:
	python -m skillgap run
dashboard:
	streamlit run streamlit_app.py
collect:
	python scripts/2026-11-09-collect-daily.py
