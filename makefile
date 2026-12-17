VENV := .venv
PYTHON := $(VENV)/bin/python

.PHONY: build check preview recipe run setup

recipe:
	./recipes/new.sh

# Python build (see docs/static-site-alternatives.md)

build: $(VENV)/.installed
	$(PYTHON) build.py

check: $(VENV)/.installed
	$(PYTHON) build.py check

preview: $(VENV)/.installed
	$(PYTHON) build.py serve

$(VENV)/.installed: requirements.txt
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --quiet --requirement requirements.txt
	touch $@

# Jekyll build (needs Ruby 2.7 or newer)

run:
	bundle exec jekyll serve --livereload

setup:
	./setup.sh
