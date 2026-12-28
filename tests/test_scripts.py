"""Run with: python3 -m unittest discover tests"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = sorted((ROOT / "examples").glob("*.html"))


def run(script, *args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, args)], capture_output=True, text=True)


def deck(folder, slide, css=""):
    text = (ROOT / "templates" / "deck.html").read_text()
    text = text.replace("/* 4. This deck. */", css)
    text = re.sub(r"(<main class=\"deck\">).*?(</main>)", lambda m: m[1] + slide + m[2], text, flags=re.S)
    path = Path(folder) / "deck.html"
    path.write_text(text)
    return path


class Scripts(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def test_examples_pass_check(self):
        for example in EXAMPLES:
            with self.subTest(example.name):
                result = run("deck.py", "check", example)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_finds_each_fault(self):
        at = '<p style="position:absolute;left:{}px;top:{}px;font-size:{}px;{}">Some words here</p>'
        faults = {
            "runs off": at.format(1800, 100, 60, "white-space:nowrap"),
            "minimum is": at.format(100, 100, 14, ""),
            "contrast": at.format(100, 100, 40, "color:#ccc"),
            "overlaps": at.format(100, 100, 40, "") + at.format(110, 110, 40, ""),
            "cut off": '<div style="height:20px;overflow:hidden;font-size:40px">Some<br>words</div>',
        }
        for message, body in faults.items():
            with self.subTest(message):
                result = run("deck.py", "check", deck(self.dir.name, f'<section class="slide">{body}</section>'))
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(message, result.stdout)

    def test_pdf_has_one_page_per_slide(self):
        for example in EXAMPLES:
            with self.subTest(example.name):
                result = run("deck.py", "pdf", example, "-o", Path(self.dir.name) / "out.pdf")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                slides = example.read_text().count('<section class="slide')
                self.assertIn(f"{slides} pages", result.stdout)

    def test_pptx_keeps_text_and_notes(self):
        source = deck(self.dir.name, '<section class="slide"><h1 style="font-size:90px">A claim</h1><aside class="notes">Say this</aside></section>')
        for flag in ([], ["--editable"]):
            with self.subTest(flag):
                pptx, out = Path(self.dir.name) / "a.pptx", Path(self.dir.name) / "a.json"
                self.assertEqual(run("deck.py", "pptx", source, "-o", pptx, *flag).returncode, 0)
                self.assertEqual(run("pptx_import.py", pptx, "-o", out).returncode, 0)
                slide = json.loads(out.read_text())["slides"][0]
                self.assertEqual(slide["notes"], "Say this")
                self.assertTrue((out.parent / slide["images"][0]["path"]).exists())
                self.assertEqual([p["text"] for p in slide["paragraphs"]], ["A claim"] if flag else [])

    def test_editable_pptx_does_not_replace_the_exact_one(self):
        source = deck(self.dir.name, '<section class="slide"><h1>A</h1></section>')
        self.assertEqual(run("deck.py", "pptx", source).returncode, 0)
        exact = source.with_suffix(".pptx").read_bytes()
        self.assertEqual(run("deck.py", "pptx", source, "--editable").returncode, 0)
        self.assertEqual(source.with_suffix(".pptx").read_bytes(), exact)
        self.assertTrue(source.with_name("deck-editable.pptx").exists())

    def test_missing_package_gives_venv_commands(self):
        # -S hides installed packages. The commands differ in and out of a virtual environment, but both end the same way.
        source = deck(self.dir.name, '<section class="slide"><h1>A</h1></section>')
        result = subprocess.run([sys.executable, "-S", str(ROOT / "scripts" / "deck.py"), "pdf", str(source)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing package: playwright", result.stderr)
        self.assertIn("-m pip install playwright python-pptx pillow", result.stderr)

    def test_pptx_lists_its_notes_master(self):
        # Keynote and Quick Look refuse to open the file without this entry.
        from pptx import Presentation
        out = Path(self.dir.name) / "a.pptx"
        run("deck.py", "pptx", deck(self.dir.name, '<section class="slide"><h1>A</h1><aside class="notes">B</aside></section>'), "-o", out)
        self.assertIn("notesMasterIdLst", Presentation(str(out)).part._element.xml)


if __name__ == "__main__":
    unittest.main()
