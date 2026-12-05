import ast
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

import yaml

from tests import CORE_ROOT, ROOT
from tests.test_docs_examples import DOC_PAIRS


FRONT_MATTER_KEY_ORDER = (
    "layout",
    "title",
    "parent",
    "nav_order",
    "has_children",
    "has_toc",
    "nav_exclude",
)

SITE_ROOT = "/fourier-grx-M4/"

# (path, title, parent, nav_order, has_children, nav_exclude)
PAGE_SPECS = (
    ("docs/hardware.md", "硬件系统", None, 1.5, True, False),
    ("docs/hardware/models.md", "机型与设备参数", "硬件系统", 1, False, False),
    ("docs/hardware/actuation.md", "执行器与传动", "硬件系统", 2, True, False),
    (
        "docs/hardware/actuation/types.md",
        "类型与型号",
        "执行器与传动",
        1,
        False,
        False,
    ),
    (
        "docs/hardware/actuation/transmission.md",
        "传动与换算",
        "执行器与传动",
        2,
        False,
        False,
    ),
    (
        "docs/hardware/actuation/protocol.md",
        "协议与速度前馈",
        "执行器与传动",
        3,
        False,
        False,
    ),
    (
        "docs/hardware/actuation/versions.md",
        "版本记录",
        "执行器与传动",
        4,
        False,
        False,
    ),
    (
        "docs/hardware/task_parameters.md",
        "训练任务的机型参数差异",
        "硬件系统",
        4,
        False,
        False,
    ),
    (
        "docs/hardware/electrical_safety.md",
        "电气与安全链路",
        "硬件系统",
        5,
        False,
        False,
    ),
    ("docs/ioboard.md", "IO Board", "硬件系统", 6, True, False),
    ("docs/en/hardware.md", "Hardware System", None, 1.5, True, True),
    (
        "docs/en/hardware/models.md",
        "Models and Device Parameters",
        "Hardware System",
        1,
        False,
        True,
    ),
    (
        "docs/en/hardware/actuation.md",
        "Actuators and Transmission",
        "Hardware System",
        2,
        True,
        True,
    ),
    (
        "docs/en/hardware/actuation/types.md",
        "Types and Models",
        "Actuators and Transmission",
        1,
        False,
        True,
    ),
    (
        "docs/en/hardware/actuation/transmission.md",
        "Transmission and Conversions",
        "Actuators and Transmission",
        2,
        False,
        True,
    ),
    (
        "docs/en/hardware/actuation/protocol.md",
        "Protocol and Velocity Feedforward",
        "Actuators and Transmission",
        3,
        False,
        True,
    ),
    (
        "docs/en/hardware/actuation/versions.md",
        "Version Records",
        "Actuators and Transmission",
        4,
        False,
        True,
    ),
    (
        "docs/en/hardware/task_parameters.md",
        "Training Parameter Differences by Model",
        "Hardware System",
        4,
        False,
        True,
    ),
    (
        "docs/en/hardware/electrical_safety.md",
        "Electrical and Safety Chain",
        "Hardware System",
        5,
        False,
        True,
    ),
    ("docs/en/ioboard.md", "IO Board", "Hardware System", 6, True, True),
)

HARDWARE_PAIRS = (
    ("docs/hardware.md", "docs/en/hardware.md"),
    ("docs/hardware/models.md", "docs/en/hardware/models.md"),
    ("docs/hardware/actuation.md", "docs/en/hardware/actuation.md"),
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
)

IOBOARD_CHILDREN = {
    "hardware": 1,
    "communication": 2,
    "host_api": 3,
    "battery_led": 4,
    "ota": 5,
    "changelog": 6,
    "troubleshooting": 7,
}

MODEL_CONFIGS = {
    "P1": CORE_ROOT / "config" / "m4l" / "config_M4L_P1_release.yaml",
    "T1": CORE_ROOT / "config" / "m4l" / "config_M4L_T1_release.yaml",
    "T2": CORE_ROOT / "config" / "m4l" / "config_M4L_T2_release.yaml",
}

# Baseline read from the release configs of fourier-grx 4.4.98. Keeping the
# expected values here as well as reading the YAML means a silent change on
# either side (config or documentation) is reported.
BASELINE_MODEL_FACTS = {
    "P1": {
        "control_period": 0.02,
        "fsa_version": "v2_async",
        "upload_frequency": 200,
    },
    "T1": {
        "control_period": 0.01,
        "fsa_version": "v2_async",
        "upload_frequency": 500,
    },
    "T2": {
        "control_period": 0.005,
        "fsa_version": "v3_async",
        "upload_frequency": 500,
    },
}

MODELS_PAGES = {
    "zh": "docs/hardware/models.md",
    "en": "docs/en/hardware/models.md",
}

TASK_PARAMETER_PAGES = {
    "zh": "docs/hardware/task_parameters.md",
    "en": "docs/en/hardware/task_parameters.md",
}

PARAMETER_PAGES = {
    **{f"models-{lang}": path for lang, path in MODELS_PAGES.items()},
    **{f"tasks-{lang}": path for lang, path in TASK_PARAMETER_PAGES.items()},
}

# Links touched by this documentation change. README and the changelogs are
# included so a broken hardware entry point is caught without scanning the
# rest of their historical links.
CROSSLINK_PAGES = (
    "README.md",
    "docs/changelog.md",
    "docs/en/changelog.md",
    "docs/quickstart/firmware_install.md",
    "docs/en/quickstart/firmware_install.md",
    "docs/quickstart/flash_image.md",
    "docs/en/quickstart/flash_image.md",
    "docs/reference/config_file.md",
    "docs/en/reference/config_file.md",
    "docs/rehab.md",
    "docs/en/rehab.md",
    "docs/tasks.md",
    "docs/en/tasks.md",
    "docs/release/actuator.md",
    "docs/en/release/actuator.md",
)

# Pages whose every internal link belongs to this section, including the
# #io-板相关 / #io-board anchors.
IOBOARD_LINK_PAGES = ("docs/ioboard.md", "docs/en/ioboard.md")

SRC_ROOT = CORE_ROOT / "src" / "fourier_grx"
PARAM_SOURCE = SRC_ROOT / "robot" / "m4l" / "fi_robot_m4l_param.py"
FORWARD_WALK_TASK = (
    SRC_ROOT / "task" / "m4l" / "fi_task_m4l_rotary_joint_forward_walk.py"
)
MARK_TIME_TASK = (
    SRC_ROOT / "task" / "m4l" / "fi_task_m4l_rotary_joint_mark_time.py"
)
MOVE_MAX_TASK = (
    SRC_ROOT / "task" / "m4l" / "fi_task_m4l_prismatic_joint_move_max.py"
)
MOVE_MIN_TASK = (
    SRC_ROOT / "task" / "m4l" / "fi_task_m4l_prismatic_joint_move_min.py"
)
MOVE_MAX_ALGORITHM = (
    SRC_ROOT / "algorithm" / "m4l" / "fi_algorithm_m4l_prismatic_joint_move_max.py"
)
MOVE_MIN_ALGORITHM = (
    SRC_ROOT / "algorithm" / "m4l" / "fi_algorithm_m4l_prismatic_joint_move_min.py"
)
STAND_ALGORITHM = (
    SRC_ROOT
    / "algorithm"
    / "m4l"
    / "fi_algorithm_m4l_rotary_joint_stand.py"
)
FORWARD_WALK_ALGORITHM = (
    SRC_ROOT
    / "algorithm"
    / "m4l"
    / "fi_algorithm_m4l_rotary_joint_forward_walk.py"
)
MARK_TIME_ALGORITHM = (
    SRC_ROOT / "algorithm" / "m4l" / "fi_algorithm_m4l_rotary_joint_mark_time.py"
)
HIGH_DAMPING_ALGORITHM = (
    SRC_ROOT
    / "algorithm"
    / "m4l"
    / "fi_algorithm_m4l_rotary_joint_high_damping.py"
)
HIGH_DAMPING_TASK = (
    SRC_ROOT / "task" / "m4l" / "fi_task_m4l_rotary_joint_high_damping.py"
)
TASK_MENU = SRC_ROOT / "task" / "menu" / "fi_task_menu_m4l.py"


def read_front_matter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError(f"{path}: missing front matter")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise AssertionError(f"{path}: unterminated front matter")
    data = yaml.safe_load("\n".join(lines[1:end]))
    if not isinstance(data, dict):
        raise AssertionError(f"{path}: front matter is not a mapping")
    return data


def split_table_row(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


_SEPARATOR_CELL = re.compile(r":?-{3,}:?")


def is_separator_row(cells):
    return bool(cells) and all(
        _SEPARATOR_CELL.fullmatch(cell.replace(" ", "")) for cell in cells
    )


def markdown_tables(text):
    blocks = []
    block = []
    in_fence = False

    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            if block:
                blocks.append(block)
                block = []
            continue
        if in_fence:
            continue
        stripped = line.strip()
        if stripped.startswith("|"):
            block.append(stripped)
        elif block:
            blocks.append(block)
            block = []
    if block:
        blocks.append(block)

    tables = []
    for block in blocks:
        if len(block) < 3:
            continue
        header = split_table_row(block[0])
        separator = split_table_row(block[1])
        if not is_separator_row(separator):
            continue
        rows = [split_table_row(line) for line in block[2:]]
        if any(len(row) != len(header) for row in rows):
            continue
        tables.append((header, rows))
    return tables


def normalized_label(text):
    return re.sub(r"[\s`*_\-/（）()\[\].]+", "", text).lower()


def is_period_label(text):
    label = normalized_label(text)
    return (
        "控制周期" in label
        or "控制频率" in label
        or ("control" in label and ("period" in label or "frequency" in label))
        or label in ("周期", "period")
    )


def is_fsa_label(text):
    label = normalized_label(text)
    if not ("fsa" in label or "协议" in label or "protocol" in label):
        return False
    if is_upload_label(text) and not any(
        marker in label for marker in ("版本", "version", "协议", "protocol")
    ):
        return False
    return True


def is_upload_label(text):
    label = normalized_label(text)
    if "ioboard" in label or "io板" in label:
        return False
    return "上传" in label or "upload" in label or (
        "data" in label and "rate" in label
    )


def models_in_text(text):
    label = normalized_label(text)
    models = set()
    for model in ("P1", "T1", "T2"):
        for alias in (f"m4l{model}", model):
            if alias.lower() in label:
                models.add(model)
    return models


def model_from_text(text):
    models = models_in_text(text)
    return models.pop() if len(models) == 1 else None


def model_columns(header):
    columns = {}
    for index, cell in enumerate(header):
        for model in models_in_text(cell):
            columns.setdefault(model, index)
    return columns


def find_parameter_columns(header):
    columns = {}
    for index, cell in enumerate(header):
        if is_upload_label(cell):
            columns.setdefault("upload", index)
        elif is_fsa_label(cell):
            columns.setdefault("fsa", index)
        elif is_period_label(cell):
            columns.setdefault("period", index)
    if set(columns) == {"period", "fsa", "upload"}:
        return columns
    return None


def parameter_row_kinds(label):
    kinds = set()
    if is_upload_label(label):
        kinds.add("upload")
    if is_fsa_label(label):
        kinds.add("fsa")
    if is_period_label(label):
        kinds.add("period")
    return kinds


def row_model(row):
    models = set()
    for cell in row[:3]:
        models.update(models_in_text(cell))
    return models.pop() if len(models) == 1 else None


def find_parameter_tables(tables):
    """Return every table that carries period/FSA/upload facts for all models.

    Both orientations are recognized, and a combined "FSA / upload" row is
    treated as both facts so a second, contradictory table cannot be skipped.
    """
    found = []
    for index, (header, rows) in enumerate(tables):
        columns = find_parameter_columns(header)
        if columns:
            model_rows = {}
            for row in rows:
                model = row_model(row)
                if model is not None:
                    model_rows.setdefault(model, row)
            if set(model_rows) == {"P1", "T1", "T2"}:
                found.append(
                    {
                        "index": index,
                        "orientation": "models-as-rows",
                        "columns": columns,
                        "model_rows": model_rows,
                    }
                )
            continue

        columns = model_columns(header)
        if set(columns) != {"P1", "T1", "T2"}:
            continue
        parameter_rows = {}
        for row in rows:
            for kind in parameter_row_kinds(row[0]):
                parameter_rows.setdefault(kind, row)
        if parameter_rows:
            found.append(
                {
                    "index": index,
                    "orientation": "models-as-columns",
                    "model_columns": columns,
                    "parameter_rows": parameter_rows,
                }
            )
    return found


SECOND_UNITS = ("seconds", "second", "secs", "sec", "s", "秒")
MILLISECOND_UNITS = ("milliseconds", "millisecond", "ms", "毫秒")
HERTZ_UNITS = ("hertz", "hz", "赫兹")


def number_with_unit(text, value, units):
    number = re.escape(f"{value:g}")
    unit = "|".join(re.escape(item) for item in units)
    pattern = rf"(?<![\d.]){number}\s*(?:{unit})(?![a-z])"
    return re.search(pattern, text.lower()) is not None


def period_matches(text, seconds):
    """Match a period or its frequency, but only when a unit is present."""
    return (
        number_with_unit(text, seconds, SECOND_UNITS)
        or number_with_unit(text, seconds * 1000, MILLISECOND_UNITS)
        or number_with_unit(text, 1 / seconds, HERTZ_UNITS)
    )


def upload_matches(text, hertz):
    return period_matches(text, 1 / hertz)


_FSA_NEGATION_BEFORE = re.compile(
    r"(?:不是|并非|而非|而不是|不再|不支持|未使用|未采用|非|"
    r"not|never|no longer|instead of|except|unlike|rather than)\s*$",
    re.IGNORECASE,
)
_FSA_NEGATION_AFTER = re.compile(
    r"^\s*(?:不适用|不支持|不是|并非|不再|未|"
    r"is\s+not\b|are\s+not\b|was\s+not\b|not\b|isn't|doesn't|never|unsupported)",
    re.IGNORECASE,
)


def fsa_matches(text, version):
    """Match a literal fi_fsa.version, ignoring negated mentions."""
    lowered = text.lower()
    needle = version.lower()
    start = 0
    while True:
        index = lowered.find(needle, start)
        if index < 0:
            return False
        before = lowered[max(0, index - 32):index]
        after = lowered[index + len(needle):index + len(needle) + 32]
        if not _FSA_NEGATION_BEFORE.search(before) and not _FSA_NEGATION_AFTER.search(
            after
        ):
            return True
        start = index + len(needle)


MARKDOWN_LINK = re.compile(
    r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*[\"'])?\s*\)"
)
HTML_LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "//", "#")
ASSET_SUFFIXES = (
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".webp",
    ".pdf",
    ".zip",
    ".bin",
    ".json",
    ".yaml",
    ".yml",
    ".py",
    ".txt",
    ".js",
    ".css",
)


def page_links(text):
    links = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        links.extend(match.group(1).strip() for match in MARKDOWN_LINK.finditer(line))
        links.extend(match.group(1).strip() for match in HTML_LINK.finditer(line))
    return links


def resolve_site_path(target):
    relative = target[len(SITE_ROOT):].strip("/")
    if not relative:
        return [ROOT / "index.md"]
    base = Path(relative)
    candidates = [ROOT / relative]
    if not base.suffix:
        candidates.extend(
            [
                ROOT / f"{relative}.md",
                ROOT / f"{relative}.html",
                ROOT / relative / "index.md",
                ROOT / relative / "index.html",
            ]
        )
    return candidates


def split_link(link):
    path, _, fragment = link.partition("#")
    path = path.split("?", 1)[0].strip()
    return unquote(path), unquote(fragment)


def resolve_link_candidates(page_path, target):
    if target.startswith(SITE_ROOT):
        return resolve_site_path(target)
    if target.startswith("/"):
        return []
    if not target:
        return [ROOT / page_path]
    base = (ROOT / page_path).parent
    candidates = [base / target]
    target_path = Path(target)
    if not target_path.suffix:
        candidates.extend(
            [
                base / f"{target}.md",
                base / f"{target}.html",
                base / target / "index.md",
                base / target / "index.html",
            ]
        )
    return candidates


def kramdown_slug(heading):
    explicit = re.search(r"\{#([^}]+)\}\s*$", heading)
    if explicit:
        return explicit.group(1)
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text).strip("-")


def heading_slugs(path):
    slugs = set()
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            slugs.add(kramdown_slug(match.group(2)))
    return slugs


def is_hardware_target(path):
    lowered = path.lower()
    return "docs/hardware" in lowered or "docs/ioboard" in lowered


class HardwareDocsStructureTest(unittest.TestCase):
    def assert_page_spec(self, spec):
        path, title, parent, nav_order, has_children, nav_exclude = spec
        page = ROOT / path
        self.assertTrue(page.is_file(), f"missing documentation page: {path}")

        front_matter = read_front_matter(page)
        self.assertEqual(
            front_matter.get("layout"), "default", f"{path}: layout must be 'default'"
        )
        self.assertEqual(front_matter.get("title"), title, f"{path}: wrong title")

        if parent is None:
            self.assertNotIn("parent", front_matter, f"{path}: unexpected parent")
        else:
            self.assertEqual(
                front_matter.get("parent"), parent, f"{path}: wrong parent"
            )

        self.assertAlmostEqual(
            float(front_matter.get("nav_order")),
            float(nav_order),
            places=6,
            msg=f"{path}: wrong nav_order",
        )
        self.assertEqual(
            bool(front_matter.get("has_children")),
            has_children,
            f"{path}: wrong has_children",
        )
        self.assertEqual(
            bool(front_matter.get("nav_exclude")),
            nav_exclude,
            f"{path}: wrong nav_exclude",
        )

        keys = list(front_matter)
        expected_order = [key for key in FRONT_MATTER_KEY_ORDER if key in keys]
        self.assertEqual(
            keys,
            expected_order,
            f"{path}: front matter keys must follow "
            f"{' / '.join(FRONT_MATTER_KEY_ORDER)}",
        )

    def test_hardware_section_pages_match_structure(self):
        for spec in PAGE_SPECS:
            with self.subTest(path=spec[0]):
                self.assert_page_spec(spec)

    def test_new_pages_are_registered_in_doc_pairs(self):
        for chinese_path, english_path in HARDWARE_PAIRS:
            self.assertIn(
                (chinese_path, english_path),
                DOC_PAIRS,
                f"{chinese_path} and {english_path} must be checked as a pair",
            )

    def test_hardware_pages_track_current_source_version(self):
        pyproject = CORE_ROOT / "pyproject.toml"
        self.assertTrue(
            pyproject.is_file(),
            f"missing source pyproject {pyproject}; set FOURIER_GRX_ROOT to "
            "the fourier-grx checkout",
        )
        match = re.search(
            r'^version\s*=\s*"([^"]+)"',
            pyproject.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        self.assertIsNotNone(match, "source pyproject has no project version")
        version = match.group(1)

        for chinese_path, english_path in HARDWARE_PAIRS:
            for relative_path in (chinese_path, english_path):
                text = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertIn(
                    version,
                    text,
                    f"{relative_path} must declare the current implementation "
                    f"baseline {version}",
                )
                self.assertNotIn(
                    "4.4.97",
                    text,
                    f"{relative_path} still carries the previous 4.4.97 baseline",
                )

    def test_ioboard_keeps_original_paths_and_children(self):
        for prefix, index_parent in (
            ("docs/ioboard", "硬件系统"),
            ("docs/en/ioboard", "Hardware System"),
        ):
            is_english = prefix.startswith("docs/en/")
            index = ROOT / f"{prefix}.md"
            self.assertTrue(index.is_file(), f"missing {prefix}.md")
            self.assertEqual(
                read_front_matter(index).get("parent"),
                index_parent,
                f"{prefix}.md: wrong parent",
            )

            actual_children = {
                child.stem for child in (ROOT / prefix).glob("*.md")
            }
            self.assertEqual(
                actual_children,
                set(IOBOARD_CHILDREN),
                f"{prefix}: expected exactly the 7 IO Board child pages",
            )

            for name, nav_order in IOBOARD_CHILDREN.items():
                child = ROOT / prefix / f"{name}.md"
                front_matter = read_front_matter(child)
                self.assertEqual(
                    front_matter.get("parent"),
                    "IO Board",
                    f"{child.relative_to(ROOT)}: parent must stay 'IO Board'",
                )
                self.assertAlmostEqual(
                    float(front_matter.get("nav_order")),
                    float(nav_order),
                    places=6,
                    msg=f"{child.relative_to(ROOT)}: wrong nav_order",
                )
                self.assertEqual(
                    bool(front_matter.get("nav_exclude")),
                    is_english,
                    f"{child.relative_to(ROOT)}: English pages must set "
                    "nav_exclude, Chinese pages must not",
                )


class HardwareModelsParametersTest(unittest.TestCase):
    def load_config_facts(self, model):
        path = MODEL_CONFIGS[model]
        self.assertTrue(
            path.is_file(),
            f"missing source config {path}; set FOURIER_GRX_ROOT to the "
            "fourier-grx checkout",
        )
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        return {
            "control_period": float(config["robot"]["control_period"]),
            "fsa_version": str(config["fi_fsa"]["version"]),
            "upload_frequency": float(config["fi_fsa"]["data_upload_frequency"]),
        }

    def test_release_configs_match_expected_baseline(self):
        for model, expected in BASELINE_MODEL_FACTS.items():
            with self.subTest(model=model):
                facts = self.load_config_facts(model)
                self.assertAlmostEqual(
                    facts["control_period"],
                    expected["control_period"],
                    places=6,
                    msg=f"{model}: control_period changed",
                )
                self.assertEqual(
                    facts["fsa_version"],
                    expected["fsa_version"],
                    f"{model}: fi_fsa.version changed",
                )
                self.assertAlmostEqual(
                    facts["upload_frequency"],
                    expected["upload_frequency"],
                    places=6,
                    msg=f"{model}: fi_fsa.data_upload_frequency changed",
                )

    def test_matching_helpers_require_units_and_reject_negated_versions(self):
        self.assertTrue(period_matches("0.02 s", 0.02))
        self.assertTrue(period_matches("20 ms", 0.02))
        self.assertTrue(period_matches("50 Hz", 0.02))
        self.assertFalse(period_matches("0.02", 0.02))
        self.assertTrue(fsa_matches("use `v2_async`", "v2_async"))
        self.assertFalse(fsa_matches("not v2_async", "v2_async"))
        self.assertFalse(fsa_matches("v2_async 不适用", "v2_async"))
        self.assertFalse(fsa_matches("v2_async is not used", "v2_async"))

    def test_every_matching_parameter_table_is_returned(self):
        table = """
| Item | P1 | T1 | T2 |
|---|---|---|---|
| Control period | 0.02 s | 0.01 s | 0.005 s |
| FSA library version | v2_async | v2_async | v3_async |
| Data upload | 200 Hz | 500 Hz | 500 Hz |
"""
        matches = find_parameter_tables(markdown_tables(table + "\n" + table))
        self.assertEqual(len(matches), 2, "a second parameter table was skipped")

    def assert_model_fact(self, page_path, model, fact, cell, facts):
        if fact == "period":
            self.assertTrue(
                period_matches(cell, facts["control_period"]),
                f"{page_path}: {model} control period is {cell!r}, expected "
                f"{facts['control_period']:g} s",
            )
        elif fact == "fsa":
            self.assertTrue(
                fsa_matches(cell, facts["fsa_version"]),
                f"{page_path}: {model} fi_fsa.version is {cell!r}, expected "
                f"{facts['fsa_version']}",
            )
        else:
            self.assertTrue(
                upload_matches(cell, facts["upload_frequency"]),
                f"{page_path}: {model} upload frequency is {cell!r}, expected "
                f"{facts['upload_frequency']:g} Hz",
            )

    def test_all_parameter_tables_match_release_configs(self):
        for page_name, relative_path in PARAMETER_PAGES.items():
            page_path = ROOT / relative_path
            self.assertTrue(page_path.is_file(), f"missing {relative_path}")
            tables = markdown_tables(page_path.read_text(encoding="utf-8"))
            matches = find_parameter_tables(tables)
            self.assertTrue(
                matches,
                f"{relative_path}: no table lists control period, "
                "fi_fsa.version or upload frequency for P1, T1 and T2",
            )

            for match in matches:
                label = f"{page_name} table {match['index']}"
                if match["orientation"] == "models-as-rows":
                    cells = {
                        model: {
                            fact: row[column]
                            for fact, column in match["columns"].items()
                        }
                        for model, row in match["model_rows"].items()
                    }
                else:
                    cells = {
                        model: {
                            fact: row[match["model_columns"][model]]
                            for fact, row in match["parameter_rows"].items()
                        }
                        for model in ("P1", "T1", "T2")
                    }
                for model, model_cells in cells.items():
                    facts = self.load_config_facts(model)
                    for fact, cell in model_cells.items():
                        self.assert_model_fact(
                            f"{label} ({match['orientation']})",
                            model,
                            fact,
                            cell,
                            facts,
                        )


class HardwareDocsLinksTest(unittest.TestCase):
    def test_new_pages_links(self):
        for relative_path in HARDWARE_PAIRS:
            for page_path in relative_path:
                page = ROOT / page_path
                self.assertTrue(page.is_file(), f"missing {page_path}")
                is_english = "/en/" in page_path
                text = page.read_text(encoding="utf-8")

                for link in page_links(text):
                    with self.subTest(page=page_path, link=link):
                        self.check_link(
                            page_path,
                            link,
                            allow_relative=False,
                            check_language=True,
                            chinese_page=not is_english,
                        )

    def test_crosslinks_to_hardware(self):
        for page_path in CROSSLINK_PAGES:
            page = ROOT / page_path
            self.assertTrue(page.is_file(), f"missing {page_path}")
            for link in page_links(page.read_text(encoding="utf-8")):
                path, _ = split_link(link)
                if not path or not is_hardware_target(path):
                    continue
                with self.subTest(page=page_path, link=link):
                    self.check_link(page_path, link, allow_relative=True)

        for page_path in IOBOARD_LINK_PAGES:
            page = ROOT / page_path
            self.assertTrue(page.is_file(), f"missing {page_path}")
            for link in page_links(page.read_text(encoding="utf-8")):
                with self.subTest(page=page_path, link=link):
                    self.check_link(page_path, link, allow_relative=False)

    def check_link(
        self,
        page_path,
        link,
        *,
        allow_relative,
        check_language=False,
        chinese_page=False,
    ):
        target, fragment = split_link(link)
        if target.startswith(EXTERNAL_PREFIXES):
            return
        if not target and not fragment:
            return

        if not target:
            candidates = [ROOT / page_path]
        elif target.startswith(SITE_ROOT):
            candidates = resolve_site_path(target)
        elif target.startswith("/"):
            self.fail(
                f"{page_path}: internal link {link!r} must use {SITE_ROOT}..."
            )
        else:
            if not allow_relative:
                if target.lower().endswith(ASSET_SUFFIXES):
                    return
                self.fail(
                    f"{page_path}: relative link {link!r} must use {SITE_ROOT}..."
                )
            candidates = resolve_link_candidates(page_path, target)

        existing = [candidate for candidate in candidates if candidate.is_file()]
        self.assertTrue(
            existing,
            f"{page_path}: link target does not exist: {link!r}",
        )
        target_path = existing[0]

        if check_language and target.startswith(SITE_ROOT):
            relative = target[len(SITE_ROOT):].lstrip("/")
            if relative == "docs" or relative.startswith("docs/"):
                in_english_docs = (
                    relative == "docs/en" or relative.startswith("docs/en/")
                )
                if chinese_page and in_english_docs:
                    self.fail(
                        f"{page_path}: Chinese page links to English target "
                        f"{link!r}"
                    )
                if not chinese_page and not in_english_docs:
                    self.fail(
                        f"{page_path}: English page links to non-English target "
                        f"{link!r}"
                    )

        if fragment and target_path.suffix.lower() == ".md":
            self.assertIn(
                fragment.lower(),
                heading_slugs(target_path),
                f"{page_path}: anchor {fragment!r} does not match a heading in "
                f"{target_path.relative_to(ROOT)}",
            )


def array_literal(node):
    if isinstance(node, ast.Call):
        function = node.func
        if isinstance(function, ast.Attribute):
            name = function.attr
        elif isinstance(function, ast.Name):
            name = function.id
        else:
            return None
        if name != "array" or not node.args:
            return None
        node = node.args[0]
    if isinstance(node, (ast.List, ast.Tuple)):
        values = []
        for item in node.elts:
            if not isinstance(item, ast.Constant) or isinstance(item.value, bool):
                return None
            if not isinstance(item.value, (int, float)):
                return None
            values.append(float(item.value))
        return values
    if isinstance(node, ast.Constant) and not isinstance(node.value, bool):
        if isinstance(node.value, (int, float)):
            return float(node.value)
    return None


def parse_param_classes(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    classes = {}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        attributes = {}
        for statement in node.body:
            if (
                isinstance(statement, ast.Assign)
                and len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Name)
            ):
                value = array_literal(statement.value)
                if value is not None:
                    attributes[statement.targets[0].id] = value
        bases = [base.id for base in node.bases if isinstance(base, ast.Name)]
        classes[node.name] = (attributes, bases)
    return classes


def resolve_class_value(classes, class_name, attribute, seen=None):
    seen = set() if seen is None else seen
    if class_name in seen or class_name not in classes:
        raise KeyError(f"{class_name}.{attribute}")
    seen.add(class_name)
    attributes, bases = classes[class_name]
    if attribute in attributes:
        return attributes[attribute]
    for base in bases:
        if base in classes:
            try:
                return resolve_class_value(classes, base, attribute, seen)
            except KeyError:
                continue
    raise KeyError(f"{class_name}.{attribute}")


def function_values(path, function_name, attribute):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node.name != function_name:
            continue
        for statement in ast.walk(node):
            if (
                isinstance(statement, ast.Assign)
                and len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Attribute)
                and statement.targets[0].attr == attribute
            ):
                value = array_literal(statement.value)
                if isinstance(value, float):
                    return [value]
                if value is not None:
                    return value
    raise AssertionError(f"{path}: {function_name} has no assignment to {attribute}")


def function_calls(path, function_name):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    calls = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == function_name:
            for statement in ast.walk(node):
                if isinstance(statement, ast.Call) and isinstance(
                    statement.func, ast.Attribute
                ):
                    calls.add(statement.func.attr)
    return calls


def class_method_values(path, class_name, method_name, attribute):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name != class_name:
            continue
        for method in node.body:
            if not isinstance(method, ast.FunctionDef) or method.name != method_name:
                continue
            for statement in ast.walk(method):
                if (
                    isinstance(statement, ast.Assign)
                    and len(statement.targets) == 1
                    and isinstance(statement.targets[0], ast.Attribute)
                    and statement.targets[0].attr == attribute
                ):
                    value = array_literal(statement.value)
                    if isinstance(value, float):
                        return [value]
                    if value is not None:
                        return value
    raise AssertionError(
        f"{path}: {class_name}.{method_name} has no assignment to {attribute}"
    )


def condensed(values):
    if not values:
        return []
    if all(value == values[0] for value in values):
        return [values[0]]
    return [values[0], values[1]]


def doc_numbers(text):
    return [float(value) for value in re.findall(r"\d+(?:\.\d+)?", text)]


def pd_set_key(text):
    label = normalized_label(text)
    for key in ("buttery", "soft", "medium", "hard", "rock"):
        if key in label:
            return key
    if "base" in label or "起步" in label:
        return "base"
    return None


def parse_pd_doc_table(text):
    for header, rows in markdown_tables(text):
        labels = [normalized_label(cell) for cell in header]
        p1_kp = next(
            (i for i, label in enumerate(labels) if "p1" in label and "kp" in label),
            None,
        )
        p1_kd = next(
            (i for i, label in enumerate(labels) if "p1" in label and "kd" in label),
            None,
        )
        t1_kp = next(
            (
                i
                for i, label in enumerate(labels)
                if "t1" in label and "kp" in label and "p1" not in label
            ),
            None,
        )
        t1_kd = next(
            (
                i
                for i, label in enumerate(labels)
                if "t1" in label and "kd" in label and "p1" not in label
            ),
            None,
        )
        if None in (p1_kp, p1_kd, t1_kp, t1_kd):
            continue
        result = {}
        for row in rows:
            key = pd_set_key(row[0])
            if key is not None and key not in result:
                result[key] = {
                    "P1": (doc_numbers(row[p1_kp]), doc_numbers(row[p1_kd])),
                    "T1": (doc_numbers(row[t1_kp]), doc_numbers(row[t1_kd])),
                }
        if set(result) == {"base", "buttery", "soft", "medium", "hard", "rock"}:
            return result
    return None


def parse_pid_doc_table(text):
    for header, rows in markdown_tables(text):
        columns = model_columns(header)
        if not {"P1", "T1"} <= set(columns):
            continue
        result = {}
        for row in rows:
            label = normalized_label(row[0])
            if "positioncontrolkp" in label:
                key = "position_kp"
            elif "velocitycontrolkp" in label:
                key = "velocity_kp"
            elif "velocitycontrolki" in label:
                key = "velocity_ki"
            else:
                continue
            result[key] = (
                doc_numbers(row[columns["P1"]]),
                doc_numbers(row[columns["T1"]]),
            )
        if set(result) == {"position_kp", "velocity_kp", "velocity_ki"}:
            return result
    return None


def model_row_values(text, tokens):
    normalized_tokens = [normalized_label(token) for token in tokens]
    for header, rows in markdown_tables(text):
        columns = model_columns(header)
        if set(columns) != {"P1", "T1", "T2"}:
            continue
        for row in rows:
            label = normalized_label(row[0])
            if all(token in label for token in normalized_tokens):
                return {model: row[columns[model]] for model in ("P1", "T1", "T2")}
    return None


def time_table_value(text, tokens):
    normalized_tokens = [normalized_label(token) for token in tokens]
    for header, rows in markdown_tables(text):
        labels = [normalized_label(cell) for cell in header]
        seconds = next(
            (
                i
                for i, label in enumerate(labels)
                if label in ("秒", "seconds", "second", "s")
            ),
            None,
        )
        if seconds is None:
            continue
        for row in rows:
            label = normalized_label(row[0])
            if all(token in label for token in normalized_tokens):
                values = doc_numbers(row[seconds])
                if values:
                    return values[0]
    return None


def load_energy_cells(text, forward_tokens, march_tokens):
    for header, rows in markdown_tables(text):
        labels = [normalized_label(cell) for cell in header]
        if not any(
            "负载检测" in label or "loaddetection" in label for label in labels
        ):
            continue
        columns = model_columns(header)
        if set(columns) != {"P1", "T1", "T2"}:
            continue
        result = {}
        for row in rows:
            label = normalized_label(row[0])
            if "forward" not in result and all(
                normalized_label(token) in label for token in forward_tokens
            ):
                result["forward"] = {
                    model: row[columns[model]] for model in ("P1", "T1", "T2")
                }
            if "march" not in result and all(
                normalized_label(token) in label for token in march_tokens
            ):
                result["march"] = {
                    model: row[columns[model]] for model in ("P1", "T1", "T2")
                }
        if set(result) == {"forward", "march"}:
            return result
    return None


def contact_cells(text):
    for header, rows in markdown_tables(text):
        columns = model_columns(header)
        if set(columns) != {"P1", "T1", "T2"}:
            continue
        for row in rows:
            label = normalized_label(row[0])
            if "接触力矩阈值" in label or "contacteffortthreshold" in label:
                return {model: row[columns[model]] for model in ("P1", "T1", "T2")}
    return None


def high_damping_registration_models(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        if node.name != "TaskM4LRotaryJointHighDamping":
            continue
        models = set()
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            for argument in decorator.args:
                if (
                    isinstance(argument, ast.Attribute)
                    and isinstance(argument.value, ast.Name)
                    and argument.value.id == "RobotName"
                ):
                    models.add(argument.attr)
        return models
    return set()


def has_t2_firmware_caveat(text):
    for block in re.split(r"\n\s*\n", text):
        lowered = block.lower()
        if "v3" not in lowered:
            continue
        if "固件" not in block and "firmware" not in lowered:
            continue
        if (
            "pd" not in lowered
            and "前馈" not in block
            and "feedforward" not in lowered
        ):
            continue
        if re.search(
            r"待确认|待验证|未确认|尚待|pending|to be confirmed|"
            r"remain(?:s)? to be confirmed|not confirmed|needs? confirmation|"
            r"requires? (?:on-robot )?(?:validation|confirmation)",
            lowered,
        ):
            return True
    return False


EIGHTEEN_NEWTON = re.compile(r"18(?:\.0)?\s*N(?![a-zA-Z·])")
NEGATED_BEFORE = re.compile(
    r"不能读成|不能写成|不是|并非|而非|而不是|not\b|cannot|never|must not|"
    r"rather than",
    re.IGNORECASE,
)


def unnegated_18n(text):
    for match in EIGHTEEN_NEWTON.finditer(text):
        before = text[max(0, match.start() - 24):match.start()]
        after = text[match.end():match.end() + 24]
        if NEGATED_BEFORE.search(before):
            continue
        if re.search(r"^\s*[（(“\"]?\s*(?:不是|并非|not\b|cannot)", after, re.I):
            continue
        return match.group(0)
    return None


PD_SOURCE_ATTRS = {
    "base": ("algo_rotary_pd_kp", "algo_rotary_pd_kd"),
    "buttery": ("algo_rotary_pd_kp_buttery", "algo_rotary_pd_kd_buttery"),
    "soft": ("algo_rotary_pd_kp_soft", "algo_rotary_pd_kd_soft"),
    "medium": ("algo_rotary_pd_kp_medium", "algo_rotary_pd_kd_medium"),
    "hard": ("algo_rotary_pd_kp_hard", "algo_rotary_pd_kd_hard"),
    "rock": ("algo_rotary_pd_kp_rock", "algo_rotary_pd_kd_rock"),
}

PD_BASELINE = {
    "P1": {
        "base": ([250.0] * 4, [25.0] * 4),
        "buttery": ([100.0] * 4, [10.0] * 4),
        "soft": ([200.0] * 4, [20.0] * 4),
        "medium": ([350.0] * 4, [25.0] * 4),
        "hard": ([500.0] * 4, [45.0, 30.0, 45.0, 30.0]),
        "rock": (
            [5000.0, 2500.0, 5000.0, 2500.0],
            [120.0, 60.0, 120.0, 60.0],
        ),
    },
    "T1": {
        "base": ([350.0] * 4, [35.0, 25.0, 35.0, 25.0]),
        "buttery": ([100.0] * 4, [10.0] * 4),
        "soft": ([200.0] * 4, [20.0] * 4),
        "medium": ([500.0] * 4, [30.0] * 4),
        "hard": ([1000.0] * 4, [60.0] * 4),
        "rock": (
            [5000.0, 2500.0, 5000.0, 2500.0],
            [120.0, 60.0, 120.0, 60.0],
        ),
    },
}
PD_BASELINE["T2"] = PD_BASELINE["T1"]

PID_SOURCE_ATTRS = {
    "position_kp": "algo_rotary_position_control_kp",
    "velocity_kp": "algo_rotary_velocity_control_kp",
    "velocity_ki": "algo_rotary_velocity_control_ki",
}

PID_BASELINE = {
    "P1": {
        "position_kp": [6.0] * 4,
        "velocity_kp": [0.06] * 4,
        "velocity_ki": [0.03] * 4,
    },
    "T1": {
        "position_kp": [10.0] * 4,
        "velocity_kp": [0.10] * 4,
        "velocity_ki": [0.05] * 4,
    },
}
PID_BASELINE["T2"] = PID_BASELINE["T1"]

REPLICA_TIME_BASELINE = {"P1": 0.10, "T1": 0.10, "T2": 0.0}

ENERGY_BASELINE = {
    "P1": {"forward": 50.0, "march": 70.0},
    "T1": {"forward": 30.0, "march": 70.0},
    "T2": {"forward": 30.0, "march": 70.0},
}

CONTACT_BASELINE = {"P1": 5.5, "T1": 6.0, "T2": 6.0}

TIME_CONSTANT_SPECS = (
    (
        "load_power_tau",
        0.19,
        ("负载功率低通", "load-power low-pass"),
        (
            (FORWARD_WALK_ALGORITHM, "load_detect_power_filter_tau"),
            (MARK_TIME_ALGORITHM, "load_detect_power_filter_tau"),
        ),
    ),
    (
        "load_pd_ramp_tau",
        2.0,
        ("负载 PD 爬升", "load PD ramp"),
        (
            (FORWARD_WALK_ALGORITHM, "load_pd_ramp_tau"),
            (MARK_TIME_ALGORITHM, "load_pd_ramp_tau"),
        ),
    ),
    (
        "motion_to_stand_period",
        5.0,
        ("站立插值", "stand interpolation"),
        ((STAND_ALGORITHM, "motion_to_stand_period"),),
    ),
    (
        "warm_up_period",
        0.2,
        ("站立 warm-up", "stand warm-up"),
        ((STAND_ALGORITHM, "warm_up_period"),),
    ),
    (
        "settle_period",
        0.2,
        ("站立稳定确认", "stand settle confirmation"),
        ((STAND_ALGORITHM, "settle_period"),),
    ),
    (
        "settle_timeout_period",
        2.5,
        ("站立稳定超时", "stand settle timeout"),
        ((STAND_ALGORITHM, "settle_timeout_period"),),
    ),
    (
        "motion_to_target_period",
        120.0,
        ("扫掠运动最长时长", "maximum sweep duration"),
        (
            (MOVE_MAX_ALGORITHM, "motion_to_target_period"),
            (MOVE_MIN_ALGORITHM, "motion_to_target_period"),
        ),
    ),
    (
        "joint_reach_required_period",
        0.2,
        ("接触到位累计", "contact-arrival accumulation"),
        (
            (MOVE_MAX_ALGORITHM, "joint_reach_required_period"),
            (MOVE_MIN_ALGORITHM, "joint_reach_required_period"),
        ),
    ),
    (
        "joint_reach_velocity_only_period",
        25.0,
        ("纯速度备用判据", "velocity-only fallback"),
        (
            (MOVE_MAX_ALGORITHM, "joint_reach_velocity_only_period"),
            (MOVE_MIN_ALGORITHM, "joint_reach_velocity_only_period"),
        ),
    ),
)

TASK_SOURCE_FILES = (
    PARAM_SOURCE,
    FORWARD_WALK_TASK,
    MARK_TIME_TASK,
    MOVE_MAX_TASK,
    MOVE_MIN_TASK,
    MOVE_MAX_ALGORITHM,
    MOVE_MIN_ALGORITHM,
    STAND_ALGORITHM,
    FORWARD_WALK_ALGORITHM,
    MARK_TIME_ALGORITHM,
    HIGH_DAMPING_ALGORITHM,
    HIGH_DAMPING_TASK,
    TASK_MENU,
)


class HardwareTaskParametersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        missing = [str(path) for path in TASK_SOURCE_FILES if not path.is_file()]
        if missing:
            raise AssertionError(
                "missing fourier-grx source files (set FOURIER_GRX_ROOT): "
                + ", ".join(missing)
            )
        cls.param_classes = parse_param_classes(PARAM_SOURCE)

    def source_value(self, model, attribute):
        return resolve_class_value(self.param_classes, f"RobotM4L{model}Param", attribute)

    def test_six_pd_sets_match_source_and_both_pages(self):
        parsed = {}
        for language, relative_path in TASK_PARAMETER_PAGES.items():
            page = ROOT / relative_path
            table = parse_pd_doc_table(page.read_text(encoding="utf-8"))
            self.assertIsNotNone(table, f"{relative_path}: PD table not found")
            parsed[language] = table

        for model in ("P1", "T1", "T2"):
            for set_name, (kp_attr, kd_attr) in PD_SOURCE_ATTRS.items():
                kp_values = self.source_value(model, kp_attr)
                kd_values = self.source_value(model, kd_attr)
                expected = PD_BASELINE[model][set_name]
                self.assertEqual(kp_values, expected[0], f"{model} {set_name} kp")
                self.assertEqual(kd_values, expected[1], f"{model} {set_name} kd")

        for language, table in parsed.items():
            for set_name in PD_SOURCE_ATTRS:
                self.assertEqual(
                    table[set_name]["P1"],
                    (
                        condensed(self.source_value("P1", PD_SOURCE_ATTRS[set_name][0])),
                        condensed(self.source_value("P1", PD_SOURCE_ATTRS[set_name][1])),
                    ),
                    f"{language} {set_name}: P1 table values",
                )
                self.assertEqual(
                    table[set_name]["T1"],
                    (
                        condensed(self.source_value("T1", PD_SOURCE_ATTRS[set_name][0])),
                        condensed(self.source_value("T1", PD_SOURCE_ATTRS[set_name][1])),
                    ),
                    f"{language} {set_name}: T1/T2 table values",
                )
        self.assertEqual(parsed["zh"], parsed["en"], "PD table differs by language")

    def test_position_pid_matches_source_and_both_pages(self):
        parsed = {}
        for language, relative_path in TASK_PARAMETER_PAGES.items():
            table = parse_pid_doc_table((ROOT / relative_path).read_text(encoding="utf-8"))
            self.assertIsNotNone(table, f"{relative_path}: PID table not found")
            parsed[language] = table

        for model in ("P1", "T1", "T2"):
            for key, attribute in PID_SOURCE_ATTRS.items():
                values = self.source_value(model, attribute)
                self.assertEqual(values, PID_BASELINE[model][key], f"{model} {key}")

        for language, table in parsed.items():
            for key, attribute in PID_SOURCE_ATTRS.items():
                self.assertEqual(
                    table[key][0],
                    condensed(self.source_value("P1", attribute)),
                    f"{language} {key}: P1 table values",
                )
                self.assertEqual(
                    table[key][1],
                    condensed(self.source_value("T1", attribute)),
                    f"{language} {key}: T1/T2 table values",
                )
        self.assertEqual(parsed["zh"], parsed["en"], "PID table differs by language")

    def test_replica_time_and_t2_firmware_caveat(self):
        for model, expected in REPLICA_TIME_BASELINE.items():
            value = self.source_value(model, "algo_gait_ff_replica_time")
            self.assertAlmostEqual(value, expected, places=6, msg=f"{model} replica time")

        parsed = {}
        for language, relative_path in TASK_PARAMETER_PAGES.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            cells = model_row_values(text, ("algo_gait_ff_replica_time",))
            self.assertIsNotNone(cells, f"{relative_path}: replica-time row not found")
            parsed[language] = {
                model: doc_numbers(cell) for model, cell in cells.items()
            }
            self.assertTrue(
                has_t2_firmware_caveat(text),
                f"{relative_path}: T2 v3 feedforward firmware semantics must "
                "remain explicitly unconfirmed",
            )
        for language, values in parsed.items():
            for model in ("P1", "T1", "T2"):
                self.assertEqual(
                    values[model],
                    [REPLICA_TIME_BASELINE[model]],
                    f"{language}: {model} algo_gait_ff_replica_time",
                )
        self.assertEqual(parsed["zh"], parsed["en"], "replica time differs by language")

    def test_energy_thresholds_match_source_and_both_pages(self):
        forward_p1 = function_values(
            FORWARD_WALK_TASK, "_apply_robot_param_m4lp1",
            "joint_measured_energy_threshold",
        )
        forward_t1 = function_values(
            FORWARD_WALK_TASK, "_apply_robot_param_m4lt1",
            "joint_measured_energy_threshold",
        )
        march_p1 = function_values(
            MARK_TIME_TASK, "_apply_robot_param_m4lp1",
            "joint_measured_energy_threshold",
        )
        march_t1 = function_values(
            MARK_TIME_TASK, "_apply_robot_param_m4lt1",
            "joint_measured_energy_threshold",
        )
        self.assertEqual(forward_p1, [50.0])
        self.assertEqual(forward_t1, [30.0])
        self.assertEqual(march_p1, [70.0])
        self.assertEqual(march_t1, [70.0])
        self.assertIn(
            "_apply_robot_param_m4lt1",
            function_calls(FORWARD_WALK_TASK, "_apply_robot_param_m4lt2"),
        )
        self.assertIn(
            "_apply_robot_param_m4lt1",
            function_calls(MARK_TIME_TASK, "_apply_robot_param_m4lt2"),
        )

        parsed = {}
        for language, relative_path in TASK_PARAMETER_PAGES.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            cells = load_energy_cells(
                text,
                ("前向行走",) if language == "zh" else ("forward walking",),
                ("原地踏步",) if language == "zh" else ("marching in place",),
            )
            self.assertIsNotNone(cells, f"{relative_path}: energy table not found")
            parsed[language] = {
                row: {
                    model: doc_numbers(cell)
                    for model, cell in values.items()
                }
                for row, values in cells.items()
            }
            for row, values in cells.items():
                for cell in values.values():
                    self.assertIn("j", cell.lower(), f"{relative_path}: missing J unit")

        for language, table in parsed.items():
            for row in ("forward", "march"):
                for model in ("P1", "T1", "T2"):
                    self.assertEqual(
                        table[row][model],
                        [ENERGY_BASELINE[model][row]],
                        f"{language}: {row} threshold for {model}",
                    )
        self.assertEqual(parsed["zh"], parsed["en"], "energy table differs by language")

    def test_contact_thresholds_match_source_and_both_pages(self):
        for path in (MOVE_MAX_ALGORITHM, MOVE_MIN_ALGORITHM):
            self.assertEqual(
                function_values(path, "__init__", "joint_reach_required_effort"),
                [6.0] * 4,
                f"{path.name}: baseline contact effort",
            )
        for path, class_name in (
            (MOVE_MAX_TASK, "TaskM4LP1PrismaticJointMoveMax"),
            (MOVE_MIN_TASK, "TaskM4LP1PrismaticJointMoveMin"),
        ):
            self.assertEqual(
                class_method_values(
                    path, class_name, "register", "joint_reach_required_effort"
                ),
                [5.5] * 4,
                f"{path.name}: P1 contact effort override",
            )

        parsed = {}
        for language, relative_path in TASK_PARAMETER_PAGES.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            cells = contact_cells(text)
            self.assertIsNotNone(cells, f"{relative_path}: contact table not found")
            parsed[language] = {
                model: doc_numbers(cell) for model, cell in cells.items()
            }
            for cell in cells.values():
                self.assertIn("nm", cell.lower(), f"{relative_path}: missing Nm unit")
        for language, values in parsed.items():
            for model in ("P1", "T1", "T2"):
                self.assertEqual(
                    values[model],
                    [CONTACT_BASELINE[model]],
                    f"{language}: contact threshold for {model}",
                )
        self.assertEqual(parsed["zh"], parsed["en"], "contact table differs by language")

    def test_high_damping_registration_and_gains(self):
        menu_text = TASK_MENU.read_text(encoding="utf-8")
        match = re.search(
            r"TASK_ROTARY_JOINT_HIGH_DAMPING\s*=\s*(\d+)", menu_text
        )
        self.assertIsNotNone(match, "high-damping task ID not found")
        self.assertEqual(match.group(1), "4600")

        self.assertEqual(
            high_damping_registration_models(HIGH_DAMPING_TASK),
            {"M4LT2"},
            "4600 must be registered for M4LT2 only",
        )
        task_files = [
            path
            for path in (SRC_ROOT / "task" / "m4l").glob("*.py")
            if "self.task_key = TaskMenuM4L.TASK_ROTARY_JOINT_HIGH_DAMPING"
            in path.read_text(encoding="utf-8")
        ]
        self.assertEqual(task_files, [HIGH_DAMPING_TASK])

        kp = function_values(
            HIGH_DAMPING_ALGORITHM, "__init__", "pd_control_kp_real_robot"
        )
        kd = function_values(
            HIGH_DAMPING_ALGORITHM, "__init__", "pd_control_kd_real_robot"
        )
        self.assertEqual(kp, [0.001] * 4)
        self.assertEqual(kd, [20.0] * 4)

        for language, relative_path in TASK_PARAMETER_PAGES.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn("4600", text, f"{relative_path}: missing 4600")
            if language == "zh":
                self.assertRegex(text, r"仅\s*T2|只在\s*M4LT2|只.*M4LT2.*注册")
            else:
                self.assertRegex(
                    text, r"T2 only|only\s+.*M4LT2|registered only in the M4LT2"
                )
            self.assertRegex(
                text, r"kp\s*=\s*0\.001", f"{relative_path}: missing kp=0.001"
            )
            self.assertRegex(
                text, r"kd\s*=\s*20(?:\.0)?", f"{relative_path}: missing kd=20"
            )

    def test_time_constants_match_source_and_both_pages(self):
        parsed = {}
        for language, relative_path in TASK_PARAMETER_PAGES.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            values = {}
            for name, expected, tokens, sources in TIME_CONSTANT_SPECS:
                value = time_table_value(text, (tokens[0] if language == "zh" else tokens[1],))
                self.assertIsNotNone(value, f"{relative_path}: missing {name} row")
                self.assertAlmostEqual(
                    value, expected, places=6, msg=f"{relative_path}: {name} value"
                )
                values[name] = value
            parsed[language] = values

        for name, expected, _, sources in TIME_CONSTANT_SPECS:
            for path, attribute in sources:
                values = function_values(path, "__init__", attribute)
                self.assertAlmostEqual(
                    values[0],
                    expected,
                    places=6,
                    msg=f"{path.name}: {attribute}",
                )
        self.assertEqual(parsed["zh"], parsed["en"], "time constants differ by language")

    def test_eighteen_newton_is_not_stated_as_thrust(self):
        for relative_path in [path for pair in HARDWARE_PAIRS for path in pair]:
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            found = unnegated_18n(text)
            self.assertIsNone(
                found,
                f"{relative_path}: 18.0 must not be stated as an unqualified "
                f"{found} thrust value",
            )


if __name__ == "__main__":
    unittest.main()
