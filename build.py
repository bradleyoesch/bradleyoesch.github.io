#!/usr/bin/env python3
"""Build the site into _site/ with Python-Markdown, check it, or preview it.

    python build.py          build into _site/
    python build.py check    build, then check that every local link and image resolves,
                             and that every image line has a blank line on either side
    python build.py serve    preview at http://localhost:4000, rebuilding when a source file changes

Every .md file becomes an .html file at the same path: foo/index.md becomes foo/index.html
(served as /foo/) and foo/bar.md becomes foo/bar.html (served as /foo/bar, as GitHub Pages does).
Images and the stylesheet are copied as they are. Everything else, such as scripts, is not published.
"""

import functools
import html
import http.server
import os
import re
import shutil
import sys
import threading
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import markdown

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
SITE_NAME = "Bradley Oesch"
PORT = 4000

# Directories starting with "_" or "." are skipped too.
SKIP_DIRS = {"docs", "node_modules"}
# Repository docs, not pages.
SKIP_FILES = {"README.md", "CLAUDE.md", "AGENTS.md"}
ASSET_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico", ".css"}

# Heading ids, typographic quotes and dashes, tables, and {:attr="value"} attributes,
# as kramdown (the renderer the site used with Jekyll) produced.
# fenced_code is left out because it also rewrites ``` fences inside raw HTML, like the <pre> in recipes/prompts.md.
MARKDOWN_EXTENSIONS = ["attr_list", "tables", "toc", "smarty", "sane_lists"]

TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title}</title>
    <link rel="stylesheet" href="/assets/css/style.css">
  </head>
  <body{body_class}>
    <main>
{content}
    </main>
  </body>
</html>
"""


def source_files():
    """Yield every file under ROOT that is part of the site."""
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(("_", "."))
        )
        for name in sorted(filenames):
            path = Path(dirpath, name)
            if path.relative_to(ROOT).as_posix() in SKIP_FILES:
                continue
            if path.suffix == ".md" or path.suffix in ASSET_SUFFIXES:
                yield path


def split_front_matter(text):
    """Return the simple key: value front matter as a dict, and the rest of the text."""
    match = re.match(r"---\n(.*?)\n?---\n", text, re.DOTALL)
    if not match:
        return {}, text
    meta = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip().strip("\"'")
    return meta, text[match.end():]


def render_page(md, text):
    """Render Markdown text with optional front matter into a full HTML page."""
    meta, body = split_front_matter(text)
    md.reset()
    content = md.convert(body)

    # Like Jekyll on GitHub Pages: the title defaults to the first heading.
    title = meta.get("title") or (html.unescape(md.toc_tokens[0]["name"]) if md.toc_tokens else "")
    full_title = f"{title} | {SITE_NAME}" if title else SITE_NAME

    # The home layout has no <article> wrapper; every other page uses the page layout.
    if meta.get("layout") != "home":
        content = f"<article>\n<div>\n{content}\n</div>\n</article>"

    body_class = f' class="{html.escape(meta["class"])}"' if meta.get("class") else ""
    return TEMPLATE.format(title=html.escape(full_title), body_class=body_class, content=content)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    md = markdown.Markdown(extensions=MARKDOWN_EXTENSIONS)
    pages = 0
    for src in source_files():
        dest = OUT / src.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix == ".md":
            dest.with_suffix(".html").write_text(render_page(md, src.read_text()))
            pages += 1
        else:
            shutil.copy2(src, dest)
    print(f"Built {pages} pages into {OUT.relative_to(ROOT)}/")


def resolve(url_path):
    """Map a URL path to a file in OUT the way GitHub Pages does, or return None."""
    target = OUT / unquote(url_path).lstrip("/")
    for candidate in (target, target / "index.html", target.with_name(target.name + ".html")):
        if candidate.is_file():
            return candidate
    return None


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value)


def unspaced_images():
    """Return image lines in the Markdown sources that lack a blank line on either side.

    Without one, Python-Markdown folds the image into the list item or paragraph next to it.
    """
    found = []
    for src in source_files():
        if src.suffix != ".md":
            continue
        text = re.sub(r"<!--.*?-->", "", src.read_text(), flags=re.DOTALL)
        lines = ["", *text.splitlines(), ""]
        for i, line in enumerate(lines[1:-1], start=1):
            if line.startswith("![") and (lines[i - 1].strip() or lines[i + 1].strip()):
                found.append(f"{src.relative_to(ROOT)}: {line}")
    return found


def check():
    """Check that every local href and src in every page resolves to a built file,
    and that every image line has a blank line on either side."""
    build()
    broken = []
    pages = sorted(OUT.rglob("*.html"))
    for page in pages:
        # A page's URL is its directory with a trailing slash for index.html, else the path.
        rel = page.relative_to(OUT).as_posix()
        page_url = "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
        collector = LinkCollector()
        collector.feed(page.read_text())
        for link in collector.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            path = parts.path if parts.path.startswith("/") else os.path.normpath(
                os.path.join(os.path.dirname(page_url), parts.path)
            )
            if resolve(path) is None:
                broken.append(f"{rel}: {link}")
    print(f"Checked {len(pages)} pages")
    if broken:
        print("Broken links:\n  " + "\n  ".join(broken))
    unspaced = unspaced_images()
    if unspaced:
        print("Images without a blank line on either side:\n  " + "\n  ".join(unspaced))
    if broken or unspaced:
        sys.exit(1)


def snapshot():
    """Return something that changes when a source file is added, removed, or edited."""
    return [(p, p.stat().st_mtime) for p in source_files()]


def serve():
    build()
    lock = threading.Lock()
    state = {"snapshot": snapshot()}

    class Handler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path):
            with lock:
                current = snapshot()
                if current != state["snapshot"]:
                    build()
                    state["snapshot"] = current
            # Folders redirect to a trailing slash and serve index.html, as on GitHub Pages.
            # Like GitHub Pages, /foo/bar also serves foo/bar.html.
            translated = super().translate_path(path)
            if not os.path.exists(translated) and os.path.isfile(translated + ".html"):
                return translated + ".html"
            return translated

    handler = functools.partial(Handler, directory=str(OUT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    print(f"Serving at http://localhost:{PORT}/ (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "build"
    commands = {"build": build, "check": check, "serve": serve}
    if command not in commands:
        sys.exit(__doc__)
    commands[command]()
