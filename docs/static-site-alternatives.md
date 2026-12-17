# Alternatives to Jekyll for this site

## Recommendation

Replace Jekyll with `build.py`, a single Python script that renders every page with [Python-Markdown](https://python-markdown.github.io/), and deploy it to GitHub Pages with a GitHub Actions workflow.

* It needs Python 3 and one pure-Python package (`markdown`, which has no dependencies of its own).
* The Markdown files stay where they are. Six files needed whitespace-only edits.
* URLs do not change, because the output has the same layout as Jekyll's.
* The script is about 200 lines and has no configuration file or template language to learn.

The prototype is on this branch: `build.py`, `requirements.txt`, the `build`, `check`, and `preview` targets in `makefile`, and `.github/workflows/pages.yml`.

## What "simple" means here

I weighed the options in this order:

1. No Ruby, and as few installed tools and packages as possible.
2. The Markdown content stays as it is, apart from mechanical edits.
3. Local preview is one command.
4. Someone who reads the build in a year can understand all of it.
5. GitHub Pages hosting and the `pages.bradleyoesch.com` domain stay.

Build speed and features such as tags, feeds, and pagination did not count, because the site does not use them.

## Options compared

| Option | What you install | Content changes | Notes |
| --- | --- | --- | --- |
| **Python script with Python-Markdown** (recommended) | Python 3 (already used by `convert.py`) and one package in a project `.venv` | Whitespace in six files | Python-Markdown handles raw HTML blocks the way kramdown does, so `<details>` and `<pre>` in `prompts.md` render unchanged. Its `attr_list` extension reads `{:width="600px"}` as is. |
| Python script with markdown-it-py | Python 3 and two packages (`markdown-it-py`, `mdit-py-plugins`) | `{:width=...}` becomes `{width=...}` in 22 files | CommonMark accepts 3-space list indents, but CommonMark ends a raw HTML block at the first blank line, which breaks `prompts.md`. |
| Pandoc | The `pandoc` binary (not installed here) | `{:width=...}` becomes `{width=...}` in 22 files | Pandoc only converts files. A shell script still has to walk the folders, apply a template, pick titles, and copy images, so it ends up as large as `build.py`, in shell. |
| Hugo | The `hugo` binary | Move pages into `content/`. Rewrite the image attributes. Rewrite layouts as Go templates. | Hugo removes raw HTML unless you set `markup.goldmark.renderer.unsafe`. The config, templates, and content layout follow Hugo's conventions, which take time to relearn later. |
| Zola | The `zola` binary | Add `+++` front matter to every page. Move pages into `content/`. | Zola requires front matter in every page, and most pages here have none. Templates use Tera. |
| Eleventy | Node.js and an npm dependency tree in `node_modules` | `{:width=...}` needs a markdown-it plugin or an edit | Eleventy handles pages without front matter and folder URLs well. It is the closest framework fit, but it adds a Node toolchain and lockfile to a site with no JavaScript. |
| Client-side rendering | Nothing to build | None | GitHub Pages serves `recipes/banana-bread/` only if it contains an `index.html`, so every folder still needs an HTML file, or a single-page router with a `404.html` workaround. Pages are blank without JavaScript and search engines see no content. |
| Keep Jekyll and install a newer Ruby | Ruby 2.7 or newer, Bundler, and the gems | None | This is the only option with no migration. GitHub builds the live site with its own Jekyll 3.10 and plugin set, not the Jekyll 4.3 in `Gemfile`, so local and live builds already differ. You declined a Homebrew Ruby for now. |

## How the prototype works

`python build.py` walks the repository and writes `_site/`, which `.gitignore` already ignores.

* Each `.md` file becomes an `.html` file at the same path.
  * `recipes/chili/index.md` becomes `recipes/chili/index.html`, served at `/recipes/chili/`.
  * `recipes/weights.md` becomes `recipes/weights.html`, served at `/recipes/weights`.
* Pages get the same HTML shell as `_layouts/default.html` and `page.html`.
  * `index.md` keeps `layout: home`, which drops the `<article>` wrapper.
  * Front matter `class: drivetone` becomes the `<body>` class.
  * The `<title>` is the front matter `title`, or else the first heading, followed by ` | Bradley Oesch`. This matches the live titles on every page.
* Images and the stylesheet are copied. `assets/css/style.scss` is written as `style.css` with its empty front matter removed.
* These are not published: directories starting with `_` or `.`, `docs/`, `README.md`, `CLAUDE.md`, `recipes/template.md`, and every file that is not Markdown, an image, or CSS (so no `.sh`, `.py`, or `makefile`).

Commands:

* `make build` builds `_site/`. It creates `.venv` and installs `requirements.txt` the first time.
* `make preview` builds and serves the site at `http://localhost:4000`. It rebuilds when a source file is added, edited, or removed. Refresh the browser to see changes (there is no live reload).
  * The preview server redirects folder URLs to a trailing slash and serves `/foo/bar` from `foo/bar.html`, as GitHub Pages does.
* `make check` builds the site and fails if any page links to a local page or image that does not exist. The workflow runs it before each deploy.

## How I verified it

* Built all 34 pages and fetched the same 34 URLs from the live site (all returned 200).
* Compared the HTML inside `<main>` of every page with the live HTML, ignoring attribute order and whitespace.
  * 31 pages match.
  * `lemon-pound-cake` now has one fewer stray `<p>` than live, because I removed two blank lines inside its list.
  * `peanut-butter-miso-cookies` (an unfinished draft) wraps a different item of a scratch list in `<p>`.
  * `weights` lacks Rouge's `language-plaintext highlighter-rouge` class on inline code. No CSS uses it.
* Compared `<title>` on every page: all match.
* `make check`: every relative link and image resolves except one that is also broken on the live site (see Risks).
* Requested pages, folder redirects, extensionless URLs, images, and CSS from `make preview` with curl, and added, edited, and removed a page to confirm rebuilds.
* Took headless Chrome screenshots of `/drivetone/` (dark background, image grid) and `/recipes/carnitas/` (fonts, hero image).

## Migration steps

1. Fix or remove the `hero.jpg` image line in `recipes/peanut-butter-miso-cookies/index.md`, so `make check` passes. The image does not exist, and the live page shows it broken.
2. Merge this branch's `build.py`, `requirements.txt`, `makefile`, Markdown fixes, and `.github/workflows/pages.yml` into `main`, but do not push yet.
3. In GitHub, open the repository's **Settings > Pages**. Under **Build and deployment > Source**, change **Deploy from a branch** to **GitHub Actions**.
4. On the same page, confirm that **Custom domain** still shows `pages.bradleyoesch.com` and **Enforce HTTPS** is still on. With an Actions deploy, GitHub uses this setting, not the `CNAME` file. DNS does not change.
5. Push `main`. The **Deploy site** workflow builds, checks, and deploys. You can also start it from the **Actions** tab with **Run workflow**.
6. Check the live site, then delete the Jekyll files listed below.

Do steps 3 and 5 close together. I did not verify what GitHub serves between switching the source and the first successful workflow deploy. If you push the workflow before step 3, GitHub's built-in Jekyll build still runs and deploys, and I expect the workflow's deploy job to fail.

If you want to stop here for a while, use `make preview` locally and leave GitHub as it is. GitHub keeps building with Jekyll, and the two outputs match on 31 of 34 pages.

## Risks

* **Markdown differences from kramdown.** Python-Markdown is stricter in four places. These caused all the content edits on this branch:
  * Nested lists need 4-space indents. kramdown also accepted 3 spaces (`eggnog-snickerdoodles`, the archived `banana-bread/index-20261217.md`).
  * A list needs a blank line before it when it follows a paragraph line (`peanut-butter-miso-cookies`).
  * A blank line between list items wraps the neighboring items in `<p>`, which adds spacing (`lemon-pound-cake`, `pumpkin-spice-roll-cookies`).
  * An ordered item at the same indent as bullet items does not start a new list. In `thai-basil-stir-fry`, I indented "Mix in ground pork" to 8 spaces, which reproduces the live nesting under "½ tsp water". Check that this nesting is what you want.
* **Fenced code blocks are off.** The `fenced_code` extension rewrote the three-backtick fences inside the `<pre>` in `prompts.md`, so the build does not enable it. A recipe that uses a three-backtick fence outside raw HTML would render as inline code.
* **Heading ids.** Python-Markdown makes the same ids as kramdown for the current headings. Duplicate headings on one page get `_1` instead of kramdown's `-1`. No page links to a heading id today.
* **SEO tags removed.** The live `<head>` has jekyll-seo-tag output: canonical URL, Open Graph and Twitter tags, JSON-LD, and the description "Github pages". The prototype keeps only `<title>`. Add tags to `TEMPLATE` in `build.py` if you want them.
* **CSS nesting.** Jekyll's Sass flattened the two `&:hover` rules in `style.scss` into `a:hover, ...`. The prototype serves them as native CSS nesting, which current browsers support. On a full migration, flatten them by hand.
* **Fewer published files.** The live site also serves `/README`, `/CLAUDE`, `/recipes/template`, `/setup.sh`, `/makefile`, `/recipes/new.sh`, and (once pushed) `/recipes/convert.py`. These URLs will return 404. A new kind of file, such as a PDF, is not published until its suffix is added to `ASSET_SUFFIXES` in `build.py`.
* **Deploys stop on broken links.** `make check` runs before every deploy. A missing image blocks the deploy until it is fixed.
* **Folder links need a server.** Links such as `./chili` resolve through the server's folder redirect, as they do on GitHub Pages. They do not work when you open `_site/` files directly with `file://`. Use `make preview`.

## Files to delete on a full migration

* `Gemfile`, `_config.yml`, `_layouts/`, `_includes/`, and `setup.sh`.
* The Jekyll `run` and `setup` targets in `makefile`. Rename `preview` to `run`.
* `.sass-cache/`, `.jekyll-cache/`, `.jekyll-metadata`, and `Gemfile.lock` in `.gitignore`.
* `CNAME`, optionally. GitHub ignores it for Actions deploys, and keeping it does no harm.

Also on a full migration:

* Rename `assets/css/style.scss` to `style.css`, remove its front matter, flatten the two nested rules, and delete the `.scss` branch in `build.py`.
* Update the development commands in `README.md` and `CLAUDE.md`.
