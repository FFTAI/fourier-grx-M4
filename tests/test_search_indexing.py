import re
import unittest

from tests import ROOT


class SearchIndexingTest(unittest.TestCase):
    def test_robots_disallows_all_crawlers(self):
        text = (ROOT / "robots.txt").read_text(encoding="utf-8")
        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertIn("User-agent: *", lines)
        self.assertIn("Disallow: /", lines)

    def test_pages_set_noindex(self):
        pattern = re.compile(
            r'<meta\s+name="robots"\s+content="[^"]*noindex[^"]*">',
            re.IGNORECASE,
        )
        for relative_path in (
            "_includes/head_custom.html",
            "demo/gait-editor/index.html",
        ):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertRegex(text, pattern, relative_path)


if __name__ == "__main__":
    unittest.main()
