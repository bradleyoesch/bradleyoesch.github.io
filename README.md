# Pages

Built with `build.py` ([Python-Markdown][python-markdown]) and hosted on [GitHub Pages][github-pages].

Live at [pages.bradleyoesch.com][live-url].

## Development

Needs Python 3. The first `make` command creates a `.venv` and installs `requirements.txt`.

### Run locally
```bash
make run
```

The site will be available at `http://localhost:4000`. It rebuilds when a file changes, so refresh the browser to see edits.

### Build and check
```bash
make build   # build the site into _site/
make check   # build, then fail on broken local links or images, or images without blank lines around them
make test    # run the browser tests in tests/ (needs Google Chrome)
```

Pushing to `main` runs `.github/workflows/pages.yml`, which runs the same check as `make check` and deploys `_site/` to GitHub Pages.

## Drivetone

Added playlists and stuff to [/drivetone][drivetone].

## Recipes

Recipes live under [/recipes][recipes].

To create a new recipe, run the recipe script and follow the prompts.

```bash
make recipe
```

This creates a directory under `/recipes`.

1. Update `/recipes/<recipe-path>/index.md`
1. Add image at `/recipes/<recipe-path>/hero.jpg`
1. Update recipe index page at `/recipes/index.md`

[drivetone]: /drivetone
[github-pages]: https://pages.github.com/
[live-url]: http://pages.bradleyoesch.com/
[python-markdown]: https://python-markdown.github.io/
[recipes]: /recipes
