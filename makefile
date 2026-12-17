VENV := .venv
PYTHON := $(VENV)/bin/python

.PHONY: build check recipe run

build: $(VENV)/.installed
	$(PYTHON) build.py

check: $(VENV)/.installed
	$(PYTHON) build.py check

recipe:
	./recipes/_bin/new.sh

run: $(VENV)/.installed
	$(PYTHON) build.py serve

$(VENV)/.installed: requirements.txt
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --quiet --requirement requirements.txt
	touch $@
