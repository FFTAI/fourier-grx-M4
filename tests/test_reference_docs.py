import re
import unittest

import yaml

from tests import ROOT


ERROR_CODE_PAGES = (
    "docs/reference/actuator_error_code.md",
    "docs/en/reference/actuator_error_code.md",
)

REFERENCE_NAV = "_includes/components/grx_reference_nav.html"
REFERENCE_DIRS = ("docs/reference", "docs/en/reference")


class ReferenceDocsConsistencyTest(unittest.TestCase):
    def test_actuator_error_code_values_match_their_bits(self):
        row_pattern = re.compile(
            r"^\|\s*([A-Za-z0-9_]+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|"
            r"\s*(0x[0-9A-Fa-f]+)\s*\|"
        )

        for relative_path in ERROR_CODE_PAGES:
            rows = 0
            text = (ROOT / relative_path).read_text(encoding="utf-8")

            for line in text.splitlines():
                match = row_pattern.match(line)
                if match is None:
                    continue

                name, bit_text, decimal_text, hex_text = match.groups()
                bit = int(bit_text)
                expected = 1 << bit
                rows += 1

                self.assertEqual(
                    int(decimal_text),
                    expected,
                    f"{relative_path}: {name} bit {bit} decimal value must be "
                    f"{expected}",
                )
                self.assertEqual(
                    int(hex_text, 16),
                    expected,
                    f"{relative_path}: {name} bit {bit} hex value must be "
                    f"0x{expected:X}",
                )

            self.assertGreaterEqual(
                rows,
                20,
                f"{relative_path}: expected the full main error-code table",
            )

    def test_doc_version_matches_latest_changelog_entry(self):
        config = yaml.safe_load((ROOT / "_config.yaml").read_text(encoding="utf-8"))
        doc_version = config.get("doc_version")
        self.assertIsNotNone(doc_version, "_config.yaml must declare doc_version")

        changelog_versions = []
        for relative_path in ("docs/changelog.md", "docs/en/changelog.md"):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            versions = re.findall(r"^### (v\d+\.\d+\.\d+)", text, re.MULTILINE)
            self.assertTrue(versions, f"{relative_path}: no versioned entries")
            changelog_versions.append((relative_path, versions[0]))

        for relative_path, latest in changelog_versions:
            self.assertEqual(
                doc_version,
                latest,
                f"{relative_path}: latest entry {latest} does not match "
                f"doc_version {doc_version}",
            )

    def test_every_reference_page_has_a_sidebar_group(self):
        template = (ROOT / REFERENCE_NAV).read_text(encoding="utf-8")
        ranges = []
        for line in template.splitlines():
            if "assign" not in line or "nav_order >=" not in line:
                continue
            match = re.search(r">=\s*([\d.]+).*?<=\s*([\d.]+)", line)
            if match is not None:
                ranges.append((float(match.group(1)), float(match.group(2))))
        self.assertTrue(ranges, f"{REFERENCE_NAV}: no nav_order groups found")

        uncovered = []
        for relative_dir in REFERENCE_DIRS:
            for path in sorted((ROOT / relative_dir).glob("*.md")):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(
                    text.startswith("---\n"),
                    f"{path.relative_to(ROOT)}: missing front matter",
                )
                front_matter = yaml.safe_load(text.split("---", 2)[1])
                nav_order = front_matter.get("nav_order")
                if nav_order is None:
                    continue
                nav_order = float(nav_order)
                if not any(low <= nav_order <= high for low, high in ranges):
                    uncovered.append(f"{path.relative_to(ROOT)} ({nav_order})")

        self.assertEqual(
            uncovered,
            [],
            "reference pages are missing from the sidebar group ranges: "
            + ", ".join(uncovered),
        )


if __name__ == "__main__":
    unittest.main()
