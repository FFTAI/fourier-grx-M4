import csv
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import ROOT

CORE_JS = ROOT / "demo" / "gait-editor" / "core.js"
GJS = shutil.which("gjs")

MODELS = ("m4", "m4l")
PRESETS = ("stand", "forward", "harmonic", "dsp_hl", "mark_time")
FREQUENCY = 200
LOOP_SAMPLE_COUNT = 800
NON_LOOP_SAMPLE_COUNT = 801

_REPORT_CACHE: dict[tuple[str, str, bool], dict] = {}


def run_core(script_body: str) -> str:
    """Run a snippet against the real gait-editor core.js and return its stdout."""

    if GJS is None:
        raise unittest.SkipTest("gjs is required to exercise demo/gait-editor/core.js")

    script = f"""
const GLib = imports.gi.GLib;
const [ok, bytes] = GLib.file_get_contents({json.dumps(str(CORE_JS))});
if (!ok) throw new Error("unable to read core.js");
(0, eval)(new TextDecoder().decode(bytes));
const core = globalThis.GaitCore;
{script_body}
"""
    result = subprocess.run(
        [GJS, "-c", script],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(
            f"gait editor core failed\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result.stdout


def build_report(model: str, preset: str, loop: bool = True) -> dict:
    """Validate and export one model/preset with the real core.js."""

    key = (model, preset, loop)
    cached = _REPORT_CACHE.get(key)
    if cached is not None:
        return cached

    loop_literal = "true" if loop else "false"
    body = f"""
const state = core.createState({json.dumps(model)}, {json.dumps(preset)});
const validation = core.validateState(state, {json.dumps(model)}, {FREQUENCY});
const jsonText = core.buildJSON(state, {json.dumps(model)}, {FREQUENCY}, {{loop: {loop_literal}}});
const csvText = core.buildCSV(state, {json.dumps(model)}, {FREQUENCY}, {{loop: {loop_literal}}});
print(JSON.stringify({{validation: validation, json: jsonText, csv: csvText}}));
"""
    report = json.loads(run_core(body))
    _REPORT_CACHE[key] = report
    return report


@unittest.skipUnless(GJS is not None, "gjs is not installed")
class GaitEditorFormatCompatibilityTest(unittest.TestCase):
    def test_validate_state_has_no_errors(self):
        for model in MODELS:
            for preset in PRESETS:
                with self.subTest(model=model, preset=preset):
                    validation = build_report(model, preset)["validation"]
                    self.assertEqual(validation["errors"], [])
                    self.assertEqual(validation["sampleCount"], LOOP_SAMPLE_COUNT)

    def test_dsp_hl_preset_data_and_loop_closure(self):
        body = """
const presets = core.presetList();
const state = core.createState("m4l", "dsp_hl");
const report = { presets: presets, curves: {} };
for (const key of ["left_hip", "left_knee", "right_hip", "right_knee"]) {
  const curve = state.curves[key];
  const values = curve.map((point) => point.v);
  report.curves[key] = {
    n: curve.length,
    first: curve[0].v,
    last: curve[curve.length - 1].v,
    min: Math.min(...values),
    max: Math.max(...values)
  };
}
print(JSON.stringify(report));
"""
        report = json.loads(run_core(body))
        preset_ids = [preset["id"] for preset in report["presets"]]
        self.assertIn("dsp_hl", preset_ids)
        self.assertEqual(
            report["presets"][preset_ids.index("dsp_hl")]["name"],
            "DSP-HL 步态",
        )

        curves = report["curves"]
        for key, entry in curves.items():
            with self.subTest(joint=key):
                self.assertEqual(entry["n"], 15)
                self.assertAlmostEqual(entry["first"], entry["last"], places=9)

        self.assertLess(curves["left_hip"]["min"], -0.40)
        self.assertGreater(curves["left_hip"]["max"], 0.12)
        self.assertGreater(curves["left_knee"]["max"], 0.80)
        self.assertLess(curves["left_knee"]["min"], 0.01)
        self.assertGreater(curves["right_knee"]["max"], 0.80)

    def test_forward_preset_tracks_reference_mean_inside_band(self):
        body = """
const state = core.createState("m4", "forward");
const report = {};
for (const key of ["left_hip", "left_knee", "right_hip", "right_knee"]) {
  const curve = state.curves[key];
  const band = core.referenceBand(key);
  let centerError = 0;
  let outside = 0;
  for (let i = 0; i <= 100; i += 1) {
    const p = i / 100;
    const value = core.evaluateCurve(curve, p);
    let j = 0;
    while (j < band.length - 2 && p > band[j + 1].p) {
      j += 1;
    }
    const ratio = (p - band[j].p) / (band[j + 1].p - band[j].p);
    const lo = band[j].lo + (band[j + 1].lo - band[j].lo) * ratio;
    const hi = band[j].hi + (band[j + 1].hi - band[j].hi) * ratio;
    const mid = (lo + hi) / 2;
    centerError = Math.max(centerError, Math.abs(value - mid) * 180 / Math.PI);
    const gap = value < lo ? lo - value : value > hi ? value - hi : 0;
    outside = Math.max(outside, gap * 180 / Math.PI);
  }
  report[key] = { centerError: centerError, outside: outside, points: curve.length };
}
print(JSON.stringify(report));
"""
        report = json.loads(run_core(body))
        for key, entry in report.items():
            with self.subTest(joint=key):
                self.assertEqual(entry["points"], 15)
                self.assertLess(entry["centerError"], 2.0)
                self.assertLess(entry["outside"], 0.1)

    def test_json_exports_load_at_loader_level_for_both_models(self):
        from fourier_grx.tool.fi_trajectory import (
            GAIT_FORMAT,
            GAIT_FORMAT_VERSION,
            M4L_ROTARY_JOINT_NAMES,
            load_trajectory,
        )

        for model in MODELS:
            for preset in PRESETS:
                with self.subTest(model=model, preset=preset):
                    payload = json.loads(build_report(model, preset)["json"])

                    self.assertEqual(payload["format"], GAIT_FORMAT)
                    self.assertEqual(payload["version"], GAIT_FORMAT_VERSION)
                    self.assertEqual(payload["model"]["id"], model)
                    self.assertTrue(payload["loop"])
                    self.assertEqual(payload["units"], {"rotary": "rad"})
                    self.assertEqual(payload["sample_count"], LOOP_SAMPLE_COUNT)

                    joints = payload["joints"]
                    self.assertEqual(len(joints), 4)
                    self.assertEqual(
                        [joint["name"] for joint in joints],
                        list(M4L_ROTARY_JOINT_NAMES),
                    )
                    for joint in joints:
                        self.assertEqual(joint["kind"], "rotary")
                        self.assertEqual(joint["unit"], "rad")

                    joint_keys = [joint["key"] for joint in joints]
                    samples = payload["samples"]
                    self.assertEqual(len(samples), LOOP_SAMPLE_COUNT)
                    for sample in samples:
                        self.assertEqual(list(sample["positions"]), joint_keys)
                        self.assertEqual(len(sample["positions"]), 4)

                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory) / f"gait-{model}-{preset}.json"
                        path.write_text(json.dumps(payload), encoding="utf-8")
                        trajectory = load_trajectory(path)

                    self.assertEqual(trajectory.format, GAIT_FORMAT)
                    self.assertEqual(trajectory.version, GAIT_FORMAT_VERSION)
                    self.assertEqual(trajectory.model_id, model)
                    self.assertTrue(trajectory.loop)
                    self.assertEqual(trajectory.joint_names, M4L_ROTARY_JOINT_NAMES)
                    self.assertEqual(
                        trajectory.position.shape,
                        (LOOP_SAMPLE_COUNT + 1, 4),
                    )
                    self.assertTrue(
                        (trajectory.position[-1] == trajectory.position[0]).all()
                    )
                    self.assertEqual(trajectory.time[-1], 4.0)

    def test_csv_exports_have_four_joint_columns(self):
        from fourier_grx.tool.fi_trajectory import M4L_ROTARY_JOINT_NAMES, load_trajectory

        for model in MODELS:
            for preset in PRESETS:
                with self.subTest(model=model, preset=preset):
                    text = build_report(model, preset)["csv"]
                    rows = list(csv.reader(io.StringIO(text)))

                    self.assertEqual(rows[0], ["time_s", *M4L_ROTARY_JOINT_NAMES])
                    self.assertEqual(len(rows[0]), 5)
                    self.assertEqual(len(rows), LOOP_SAMPLE_COUNT + 1)
                    for row in rows[1:]:
                        self.assertEqual(len(row), 5)

                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory) / f"gait-{model}-{preset}.csv"
                        path.write_text(text, encoding="utf-8")
                        trajectory = load_trajectory(path)

                    self.assertFalse(trajectory.loop)
                    self.assertEqual(trajectory.joint_names, M4L_ROTARY_JOINT_NAMES)
                    self.assertEqual(trajectory.position.shape, (LOOP_SAMPLE_COUNT, 4))

    def test_loop_true_and_false_sample_counts_use_n_and_n_plus_one(self):
        for model in MODELS:
            with self.subTest(model=model):
                loop_payload = json.loads(build_report(model, "stand", loop=True)["json"])
                self.assertTrue(loop_payload["loop"])
                self.assertEqual(loop_payload["sample_count"], LOOP_SAMPLE_COUNT)
                self.assertEqual(len(loop_payload["samples"]), LOOP_SAMPLE_COUNT)
                self.assertEqual(loop_payload["samples"][0]["phase"], 0.0)
                self.assertAlmostEqual(
                    loop_payload["samples"][-1]["phase"],
                    1.0 - 1.0 / LOOP_SAMPLE_COUNT,
                )

                non_loop_payload = json.loads(build_report(model, "stand", loop=False)["json"])
                self.assertFalse(non_loop_payload["loop"])
                self.assertEqual(non_loop_payload["sample_count"], NON_LOOP_SAMPLE_COUNT)
                self.assertEqual(len(non_loop_payload["samples"]), NON_LOOP_SAMPLE_COUNT)
                self.assertEqual(
                    non_loop_payload["sample_count"],
                    loop_payload["sample_count"] + 1,
                )
                self.assertEqual(non_loop_payload["samples"][0]["phase"], 0.0)
                self.assertEqual(non_loop_payload["samples"][-1]["phase"], 1.0)
                self.assertEqual(non_loop_payload["actual_duration_s"], 4.0)


if __name__ == "__main__":
    unittest.main()
