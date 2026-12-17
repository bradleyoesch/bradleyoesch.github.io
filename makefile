VENV := .venv
PYTHON := $(VENV)/bin/python

.PHONY: build check recipe run test

build: $(VENV)/.installed
	$(PYTHON) build.py

check: $(VENV)/.installed
	$(PYTHON) build.py check

recipe:
	./recipes/_bin/new.sh

run: $(VENV)/.installed
	$(PYTHON) build.py serve

test: $(VENV)/.installed-dev
	$(PYTHON) -m unittest discover --start-directory tests

$(VENV)/.installed: requirements.txt
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --quiet --requirement requirements.txt
	touch $@

$(VENV)/.installed-dev: $(VENV)/.installed requirements-dev.txt
	$(PYTHON) -m pip install --quiet --requirement requirements-dev.txt
	touch $@
