import base64
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

from tests import ROOT


CHROMIUM = shutil.which("chromium-browser") or shutil.which("chromium")
WIDGET = Path(
    os.environ.get(
        "DOCSGPT_WIDGET_PATH",
        ROOT / "assets" / "vendor" / "docsgpt" / "browser.js",
    )
)
KATEX_CSS = ROOT / "assets" / "vendor" / "docsgpt" / "katex.min.css"


def render_streamed_answer(answer: str) -> str:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, _format, *args):
            pass

        def do_GET(self):
            if self.path == "/":
                body = b"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><link rel="stylesheet" href="/katex.min.css"></head>
<body><div id="docsgpt-chatbot"></div><script src="/widget.js"></script>
<script>
const controller = renderDocsGPTWidget("docsgpt-chatbot", {
  apiHost: location.origin,
  defaultOpen: true,
  persistConversations: false,
  poweredBy: false,
  showSources: false
});
controller.on("answer_completed", () => {
  document.documentElement.dataset.answerCompleted = "true";
  const recordMathFont = () => {
    const formula = document.querySelector(".katex");
    if (!formula) {
      setTimeout(recordMathFont, 0);
      return;
    }
    document.fonts.ready.then(() => {
      document.documentElement.dataset.mathFont = getComputedStyle(formula).fontFamily;
      document.documentElement.dataset.mathFontLoaded = Array.from(document.fonts).some(
        font => font.family === "KaTeX_Main" && font.status === "loaded"
      ) ? "true" : "false";
    });
  };
  recordMathFont();
});
controller.ask("Render the formula");
</script></body></html>"""
                content_type = "text/html; charset=utf-8"
            elif self.path == "/widget.js":
                body = WIDGET.read_bytes()
                content_type = "text/javascript; charset=utf-8"
            elif self.path == "/katex.min.css" and KATEX_CSS.is_file():
                body = KATEX_CSS.read_bytes()
                content_type = "text/css; charset=utf-8"
            elif self.path.startswith("/fonts/") and KATEX_CSS.is_file():
                font = KATEX_CSS.parent / self.path.lstrip("/")
                if not font.is_file():
                    self.send_error(404)
                    return
                body = font.read_bytes()
                content_type = "font/woff2"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if self.path != "/stream":
                self.send_error(404)
                return
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.end_headers()
            for offset in range(0, len(answer), 7):
                frame = {"type": "answer", "answer": answer[offset : offset + 7]}
                self.wfile.write(f"data: {json.dumps(frame)}\n\n".encode())
            self.wfile.write(b'data: {"type":"end"}\n\n')

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    CHROMIUM,
                    "--headless=new",
                    "--no-sandbox",
                    "--disable-gpu",
                    "--disable-dev-shm-usage",
                    "--disable-background-networking",
                    "--no-first-run",
                    "--proxy-server=direct://",
                    "--proxy-bypass-list=*",
                    f"--user-data-dir={directory}",
                    "--virtual-time-budget=5000",
                    "--dump-dom",
                    f"http://127.0.0.1:{server.server_port}/",
                ],
                text=True,
                capture_output=True,
                timeout=60,
                check=False,
            )
        if result.returncode != 0:
            raise AssertionError(f"Chromium failed: {result.stderr}")
        return result.stdout
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class DocsGPTAssetIntegrationTest(unittest.TestCase):
    def test_project_loads_self_hosted_math_assets(self):
        config = (ROOT / "_config.yaml").read_text(encoding="utf-8")
        head = (ROOT / "_includes" / "head_custom.html").read_text(encoding="utf-8")
        self.assertIn('script_url: "/assets/vendor/docsgpt/browser.js"', config)
        self.assertIn("katex.min.css", head)
        self.assertTrue(WIDGET.is_file())
        self.assertTrue(KATEX_CSS.is_file())
        self.assertTrue((KATEX_CSS.parent / "fonts" / "KaTeX_Main-Regular.woff2").is_file())

    def test_project_enables_widget_image_attachments(self):
        config = yaml.safe_load((ROOT / "_config.yaml").read_text(encoding="utf-8"))
        template = (ROOT / "_includes" / "docsgpt_chatbot.html").read_text(encoding="utf-8")
        self.assertEqual(
            config["docsgpt"]["allowed_file_extensions"],
            [".png", ".jpg", ".jpeg", ".webp"],
        )
        self.assertIn("docsgpt_allowed_file_extensions = docsgpt.allowed_file_extensions", template)
        self.assertIn(
            "allowedFileExtensions: {{ docsgpt_allowed_file_extensions | jsonify }}",
            template,
        )
        self.assertIn(b"allowedFileExtensions", WIDGET.read_bytes())

    def test_script_integrity_matches_vendored_bundle(self):
        integrity = "sha384-" + base64.b64encode(
            hashlib.sha384(WIDGET.read_bytes()).digest()
        ).decode()
        config = (ROOT / "_config.yaml").read_text(encoding="utf-8")
        build_info = json.loads(
            (KATEX_CSS.parent / "build-info.json").read_text(encoding="utf-8")
        )
        self.assertIn(f'script_integrity: "{integrity}"', config)
        self.assertEqual(
            build_info.get("assets", {}).get("browser.js", {}).get("sha384"),
            integrity,
        )

    def test_rebuild_metadata_is_complete(self):
        patch = (KATEX_CSS.parent / "math-support.patch").read_text(encoding="utf-8")
        build_info = json.loads(
            (KATEX_CSS.parent / "build-info.json").read_text(encoding="utf-8")
        )
        self.assertIn("extensions/react-widget/package-lock.json", patch)
        self.assertEqual(build_info.get("node_version"), "22.16.0")
        self.assertEqual(build_info.get("install_command"), "npm ci")
        self.assertEqual(build_info.get("build_command"), "npm run build")

    def test_runtime_font_is_self_hosted(self):
        bundle = WIDGET.read_bytes()
        head = (ROOT / "_includes" / "head_custom.html").read_text(encoding="utf-8")
        font = KATEX_CSS.parent / "fonts" / "inter-latin-wght-normal.woff2"
        self.assertNotIn(b"https://cdn.jsdelivr.net/npm/@fontsource-variable/inter", bundle)
        self.assertIn("inter-latin-wght-normal.woff2", head)
        self.assertTrue(font.is_file())

    def test_bundle_does_not_reference_missing_source_map(self):
        self.assertNotIn(b"sourceMappingURL=browser.js.map", WIDGET.read_bytes())


@unittest.skipUnless(CHROMIUM, "Chromium is not installed")
class DocsGPTMathTest(unittest.TestCase):
    def test_streamed_latex_brackets_render_as_katex(self):
        answer = (
            "Fourier coefficients:\n\n"
            "\\[\nq(\\phi)=a_0+\\sum_{k=1}^{K} b_k\\sin(2\\pi k\\phi)\n\\]"
        )
        dom = render_streamed_answer(answer)
        self.assertIn('data-answer-completed="true"', dom)
        self.assertIn('class="katex-display"', dom)
        self.assertIn("<math", dom)
        self.assertIn('data-math-font="KaTeX_Main', dom)
        self.assertIn('data-math-font-loaded="true"', dom)

    def test_streamed_dollar_math_renders_as_katex(self):
        answer = (
            "Euler: $e^{i\\pi}+1=0$.\n\n"
            "$$\n\\frac{\\partial f}{\\partial x}=2x\n$$"
        )
        dom = render_streamed_answer(answer)
        self.assertIn('data-answer-completed="true"', dom)
        self.assertIn('class="katex"', dom)
        self.assertIn('class="katex-display"', dom)

    def test_same_line_display_math_renders_as_katex(self):
        for opening, closing in (("\\[", "\\]"), ("$$", "$$")):
            with self.subTest(delimiter=opening):
                answer = f"Formula: {opening}x^2{closing}"
                dom = render_streamed_answer(answer)
                self.assertIn('data-answer-completed="true"', dom)
                self.assertIn('class="katex-display"', dom)
                self.assertIn("<math", dom)


if __name__ == "__main__":
    unittest.main()
