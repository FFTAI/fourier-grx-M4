import ast
import unittest
from pathlib import Path

from tests import ROOT


DOC_PAIRS = [
    (
        "docs/reference/communication.md",
        "docs/en/reference/communication.md",
    ),
    (
        "docs/reference/task_lifecycle.md",
        "docs/en/reference/task_lifecycle.md",
    ),
    (
        "docs/tasks/rotary_joint_auto_calibrate.md",
        "docs/en/tasks/rotary_joint_auto_calibrate.md",
    ),
    (
        "docs/tasks/rotary_joint_manual_calibrate.md",
        "docs/en/tasks/rotary_joint_manual_calibrate.md",
    ),
    (
        "docs/integrations/eeg_bci.md",
        "docs/en/integrations/eeg_bci.md",
    ),
    (
        "docs/hardware.md",
        "docs/en/hardware.md",
    ),
    (
        "docs/hardware/models.md",
        "docs/en/hardware/models.md",
    ),
    (
        "docs/hardware/actuation.md",
        "docs/en/hardware/actuation.md",
    ),
    (
        "docs/hardware/actuation/types.md",
        "docs/en/hardware/actuation/types.md",
    ),
    (
        "docs/hardware/actuation/transmission.md",
        "docs/en/hardware/actuation/transmission.md",
    ),
    (
        "docs/hardware/actuation/protocol.md",
        "docs/en/hardware/actuation/protocol.md",
    ),
    (
        "docs/hardware/actuation/versions.md",
        "docs/en/hardware/actuation/versions.md",
    ),
    (
        "docs/hardware/task_parameters.md",
        "docs/en/hardware/task_parameters.md",
    ),
    (
        "docs/hardware/electrical_safety.md",
        "docs/en/hardware/electrical_safety.md",
    ),
    (
        "docs/ioboard.md",
        "docs/en/ioboard.md",
    ),
    (
        "docs/ioboard/hardware.md",
        "docs/en/ioboard/hardware.md",
    ),
    (
        "docs/ioboard/communication.md",
        "docs/en/ioboard/communication.md",
    ),
    (
        "docs/ioboard/host_api.md",
        "docs/en/ioboard/host_api.md",
    ),
    (
        "docs/ioboard/battery_led.md",
        "docs/en/ioboard/battery_led.md",
    ),
    (
        "docs/ioboard/ota.md",
        "docs/en/ioboard/ota.md",
    ),
    (
        "docs/ioboard/changelog.md",
        "docs/en/ioboard/changelog.md",
    ),
    (
        "docs/ioboard/troubleshooting.md",
        "docs/en/ioboard/troubleshooting.md",
    ),
    (
        "docs/release/actuator.md",
        "docs/en/release/actuator.md",
    ),
]


def fenced_blocks(text):
    blocks = []
    language = None
    code_lines = []

    for line in text.splitlines():
        if line.startswith("```"):
            if language is None:
                language = line[3:].strip()
                code_lines = []
            else:
                blocks.append((language, "\n".join(code_lines)))
                language = None
                code_lines = []
            continue

        if language is not None:
            code_lines.append(line)

    return blocks, language is None


class DocumentationExamplesTest(unittest.TestCase):
    def test_modified_docs_have_balanced_fences_and_valid_python(self):
        for chinese_path, english_path in DOC_PAIRS:
            python_block_counts = []

            for relative_path in (chinese_path, english_path):
                with self.subTest(path=relative_path):
                    text = (ROOT / relative_path).read_text(encoding="utf-8")
                    blocks, balanced = fenced_blocks(text)
                    self.assertTrue(
                        balanced,
                        f"unclosed code fence in {relative_path}",
                    )

                    python_blocks = [
                        code for language, code in blocks
                        if language.lower() in ("python", "py")
                    ]
                    python_block_counts.append(len(python_blocks))
                    for index, code in enumerate(python_blocks):
                        try:
                            ast.parse(code)
                        except SyntaxError as error:
                            self.fail(
                                f"invalid Python block {index} in "
                                f"{relative_path}: {error}"
                            )

            self.assertEqual(
                python_block_counts[0],
                python_block_counts[1],
                f"Python example count differs for {chinese_path}",
            )


if __name__ == "__main__":
    unittest.main()
