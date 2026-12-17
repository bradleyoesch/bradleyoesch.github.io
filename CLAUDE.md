# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

Bradley Oesch's personal website, live at `pages.bradleyoesch.com`. `build.py` renders every Markdown file to HTML with Python-Markdown, and `.github/workflows/pages.yml` deploys the result to GitHub Pages when `main` is pushed. `docs/static-site-alternatives.md` explains why this replaced Jekyll.

## Development Commands

* `make run` - serves the site at `http://localhost:4000` and rebuilds when a file changes (refresh the browser; there is no live reload)
* `make build` - builds the site into `_site/` (not committed)
* `make check` - builds, then fails if any local link or image is broken. The deploy workflow runs the same check, so run it before committing content changes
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
* Markdown is rendered by Python-Markdown, which is stricter than kramdown about lists:
  * Nested lists use 4-space indents
  * A list needs a blank line before it when it follows a paragraph line
  * Avoid blank lines between items of one list, because they wrap the neighboring items in `<p>` and add spacing
* Unicode fractions are used (⅛ ¼ ⅓ ½ ⅔ ¾), not decimal or spelled-out fractions
* Template sections (Prepare/Cook or Bake/Post-cook or Post-bake) are kept or removed as appropriate for the recipe