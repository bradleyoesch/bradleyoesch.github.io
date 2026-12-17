"""Browser test for the copy link on recipes/prompts.md.

Run with `make test`. Playwright drives the installed Google Chrome, so no browser download is needed.
"""
import functools
import html
import http.server
import sys
import threading
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

# Hides navigator.clipboard, as over plain HTTP, and records what the fallback copies.
NO_CLIPBOARD = """
Object.defineProperty(Navigator.prototype, "clipboard", { get: () => undefined });
const original = document.execCommand.bind(document);
document.execCommand = (command, ...rest) => {
  const area = document.activeElement;
  if (command === "copy") {
    window.copied = area.value.slice(area.selectionStart, area.selectionEnd);
  }
  return original(command, ...rest);
};
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def expected_prompt():
    source = (ROOT / "recipes/prompts.md").read_text()
    return html.unescape(source[source.index("<pre>\n") + len("<pre>\n"):source.index("</pre>")])


class CopyButtonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        handler = functools.partial(QuietHandler, directory=str(build.OUT))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.origin = f"http://127.0.0.1:{cls.server.server_port}"
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()

    def open_prompts(self, context):
        page = context.new_page()
        page.goto(f"{self.origin}/recipes/prompts.html")
        return page

    def test_copy_link_shows_pointer_cursor(self):
        page = self.open_prompts(self.browser.new_context())
        copy = page.get_by_text("copy", exact=True)
        self.assertEqual(copy.evaluate("el => el.tagName"), "SPAN")
        copy.hover()
        self.assertEqual(copy.evaluate("el => getComputedStyle(el).cursor"), "pointer")
        page.context.close()

    def test_copies_prompt_with_clipboard_api(self):
        context = self.browser.new_context()
        context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)
        page = self.open_prompts(context)

        page.get_by_text("copy", exact=True).click()
        page.get_by_text("copied", exact=True).wait_for(timeout=1000)
        self.assertEqual(page.evaluate("navigator.clipboard.readText()"), expected_prompt())
        self.assertFalse(page.locator("details").evaluate("d => d.open"), "copy should not open the details")

        page.get_by_text("copy", exact=True).wait_for(timeout=3000)
        context.close()

    def test_copy_does_not_close_open_details(self):
        context = self.browser.new_context()
        context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)
        page = self.open_prompts(context)

        page.get_by_text("Recipe Converter").click()
        page.get_by_text("copy", exact=True).click()
        page.get_by_text("copied", exact=True).wait_for(timeout=1000)
        self.assertTrue(page.locator("details").evaluate("d => d.open"))
        context.close()

    def test_copies_prompt_without_clipboard_api(self):
        context = self.browser.new_context()
        context.add_init_script(NO_CLIPBOARD)
        page = self.open_prompts(context)

        page.get_by_text("copy", exact=True).click()
        page.get_by_text("copied", exact=True).wait_for(timeout=1000)
        self.assertEqual(page.evaluate("window.copied"), expected_prompt())
        self.assertEqual(page.locator("textarea").count(), 0, "fallback should remove its textarea")
        context.close()


if __name__ == "__main__":
    unittest.main()
