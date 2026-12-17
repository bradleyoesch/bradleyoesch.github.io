# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

Jekyll-based GitHub Pages site for Bradley Oesch's personal website, live at `pages.bradleyoesch.com`. Deploys automatically when changes are pushed to `main`.

## Development Commands

* `make setup` - one-time install of Jekyll dependencies via bundler
* `make run` - starts dev server at `http://localhost:4000` with live reload
* `make recipe` - interactive script to create a new recipe (prompts for title, creates directory, copies template, adds to index under "Uncategorized")

## Recipe System

### Adding a recipe

`make recipe` handles scaffolding, but after creating a recipe you still need to:
1. Fill out `recipes/<recipe-dir>/index.md` using the template format
2. Add a `hero.jpg` image to the recipe directory (or comment out the image line)
3. Move the entry in `recipes/index.md` from `## Uncategorized` to the correct `###` category (Breakfast, Marinades, Meals, Desserts, Drinks), then delete the `## Uncategorized` heading if it is empty

### Replacing a recipe

Replacing a recipe means swapping in a new version of the same dish while keeping its directory, URL, and index entry. Never delete the old version:
1. Rename the current `index.md` to `index-yyyymmdd.md` in the same directory, using the date it is being replaced (today)
2. Write the new version as `index.md`
3. Keep `hero.jpg` unless there is a new image

`make recipe` with an existing title and answering `y` does step 1 and copies the template into a new `index.md`. Never use or reintroduce `index-v1.md`-style names.

### Recipe index format

Categories in `recipes/index.md` use `###` headings (not `##`). `new.sh` appends new entries under a `## Uncategorized` heading at the bottom, creating it if missing. Entries within each category are alphabetically sorted.

### Recipe content conventions

* Ingredients are bolded inline within instructions (e.g., `**4 large eggs**`)
* Measurements include both volume and weight where applicable (e.g., `1 cup (200g)`)
  * The table in `recipes/weights.md` is the only source of conversion numbers. Change numbers there, not in this file or the script
  * Check conversion math with `python3 recipes/convert.py <ingredient> <amount>` (e.g., `flour 151g` or `butter "2 T"`), which reads that table
* Ingredient names follow `recipes/consistency.md` (e.g., `kosher salt`, `neutral oil`)
* Unicode fractions are used (⅛ ¼ ⅓ ½ ⅔ ¾), not decimal or spelled-out fractions
* Template sections (Prepare/Cook or Bake/Post-cook or Post-bake) are kept or removed as appropriate for the recipe