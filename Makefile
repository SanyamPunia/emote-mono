PYTHON = .venv/bin/python

.PHONY: setup fetch build check serve

setup:
	uv venv --python 3.12 .venv
	uv pip install -p .venv -r requirements.txt

fetch:
	$(PYTHON) fetch.py

build:
	$(PYTHON) build.py

# The combined gate: rebuild, then shape every shortcode and the controls.
check: build
	$(PYTHON) check.py

PORT ?= 8765

serve: build
	cd site && python3 -m http.server $(PORT)
