from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import subprocess
import sys
import unittest

from bundle import bundle
from zestsdk import Invalid, build, canonical, parse, verify
from zestsdk.designer import html as design
from zestsdk.preview import html


def source():
    path = Path(__file__).resolve().parents[1] / "zestsdk/examples/audience.json"
    return parse(path.read_bytes())


class Audience(unittest.TestCase):
    def test_standalone(self):
        src = source()
        del src["recipe"]["page"]["widgets"]
        saved = deepcopy(src)
        self.assertEqual(verify(parse(canonical(build(src)))), "zestlab/audience")
        self.assertEqual(src, saved)
        page = html(src)
        self.assertIn("p.farewell", page)
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("fetch(", page)

    def test_design_bounds(self):
        page = source()
        layer = dict(kind="text", text="靠岸", x=0, y=0, w=330, h=40, size=30,
                     angle=0, opacity=100, phase="all", font="sans", color="#ffffff")
        stage = dict(styles=["stars", "grid"], color="#FAFAFA", strength=40, motion="soft")
        design_spec = dict(height=260, button="pill", effect="stars", layers=[layer], stage=stage)
        page["recipe"]["page"]["design"] = design_spec
        verify(build(page))
        for obj, key, bad in ((stage, "styles", ["stars", "stars"]), (stage, "styles", [[]]),
                              (layer, "x", -1), (layer, "w", True), (layer, "text", "<b>a</b>"),
                              (design_spec, "layers", [layer] * 17), (design_spec, "height", 361)):
            with self.subTest(key=key):
                old = obj[key]
                obj[key] = bad
                with self.assertRaises(Invalid):
                    build(page)
                obj[key] = old

    def test_bad_fields(self):
        for key, bad in (("ink", "#0f2744"), ("accent", "#123"), ("title", "A\u202eB"),
                         ("welcome", "<script>"), ("farewell", "javascript:alert(1)"),
                         ("poster", "remote"), ("url", "outside"), ("motion", ["still"]),
                         ("widgets", [{}] * 5), ("design", None)):
            with self.subTest(key=key):
                src = source()
                src["recipe"]["page"][key] = bad
                with self.assertRaises(Invalid):
                    build(src)
        for key, bad in (("phase", "open"), ("items", []), ("items", ["x"] * 9),
                         ("kind", "unknown"), ("title", "bad\nlabel")):
            src = source()
            src["recipe"]["page"]["widgets"][0][key] = bad
            with self.assertRaises(Invalid):
                build(src)

    def test_manifest(self):
        for key, bad in (("summary", "<span>text</span>"), ("name", "vbscript:test"),
                         ("dependencies", {"studio/example": ["1.0.0", "2.0.0"]}),
                         ("requiredCapabilities", ["aggregate.read"]), ("offlinePolicy", "required")):
            src = source()
            src["manifest"][key] = bad
            with self.assertRaises(Invalid):
                build(src)

    def test_portable_example(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sdk.pyz").write_bytes(bundle())
            def cli(*args):
                subprocess.run([sys.executable, "-I", "sdk.pyz", *args], cwd=root, check=True,
                               capture_output=True)
            cli("init", "audience", "page.json", "--author", "demo", "--id", "ticket")
            cli("pack", "page.json", "page.zplug")
            cli("preview", "page.zplug", "page.html")
            pkg = parse((root / "page.zplug").read_bytes())
            self.assertEqual(verify(pkg), "demo/ticket")
            self.assertEqual(pkg["source"]["manifest"]["license"], "LicenseRef-Private")
            self.assertIn("audience.page", (root / "page.html").read_text(encoding="utf-8"))
            with self.assertRaisesRegex(Invalid, "preview"):
                design(pkg["source"])
