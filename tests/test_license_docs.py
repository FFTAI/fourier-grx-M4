import unittest
from pathlib import Path

from tests import ROOT


class LicenseDocsTest(unittest.TestCase):
    def test_documentation_license_is_noncommercial(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Attribution-NonCommercial-ShareAlike 4.0 International", text)
        self.assertIn("Commercial use is not permitted", text)
        self.assertIn("Fourier Intelligence Ltd.", text)

    def test_code_license_is_mit(self):
        text = (ROOT / "LICENSE-code").read_text(encoding="utf-8")
        self.assertIn("MIT License", text)
        self.assertIn("Fourier Intelligence Ltd.", text)

    def test_demo_files_do_not_carry_gpl_headers(self):
        demo_files = sorted((ROOT / "demo").rglob("*.py"))
        self.assertTrue(demo_files, "no demo Python files found")

        for path in demo_files:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn(
                "GNU General Public License",
                text,
                f"{path.relative_to(ROOT)} still carries a GPL header",
            )
            self.assertIn(
                "SPDX-License-Identifier: MIT",
                text,
                f"{path.relative_to(ROOT)} must declare the MIT SPDX identifier",
            )

    def test_readme_and_license_pages_describe_both_licenses(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("CC BY-NC-SA 4.0", readme)
        self.assertIn("LICENSE-code", readme)
        self.assertIn("NOTICE.md", readme)

        for relative_path in ("docs/license.md", "docs/en/license.md"):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn("CC BY-NC-SA 4.0", text)
            self.assertIn("MIT", text)

    def test_notice_lists_third_party_and_brand_assets(self):
        text = (ROOT / "NOTICE.md").read_text(encoding="utf-8")
        for expected in ("DocsGPT", "KaTeX", "Inter", "mdit-plugin-katex"):
            self.assertIn(expected, text)
        self.assertIn("Brand assets", text)
        self.assertIn("excluded", text.lower())


if __name__ == "__main__":
    unittest.main()
