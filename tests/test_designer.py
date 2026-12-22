"""Portable, self-contained visual authoring with a separate editable source."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import aurora, setlist, tempo
from zestsdk import build, Invalid, make_kit, canonical, tools
from zestsdk.designer import html
from zestsdk.modules import PORTS
from zestsdk.scaffold import scaffold


def payload(page):
    line = next(s for s in page.splitlines() if s.startswith("const data=JSON.parse("))
    return json.loads(json.loads(line[len("const data=JSON.parse("):-1]))


class Designer(unittest.TestCase):
    def test_all_native_adapters(self):
        for port in PORTS:
            with self.subTest(port=port):
                src = scaffold("example/show", port)
                # Ordinary punctuation in names stays in data, not markup.
                src["manifest"]["name"] = 'Stage <A> & "B"'
                before = deepcopy(src)
                page = html(src)
                self.assertNotIn(src["manifest"]["name"], page)
                self.assertNotIn("import {", page)
                self.assertIn("default-src 'none'", page)
                self.assertEqual(page.count("<script"), 1)
                self.assertEqual(payload(page)["source"], before)
                self.assertEqual(src, before)
                self.assertEqual(payload(page)["tools"][0]["port"], port)

    def test_keep_calls_in_source(self):
        src = setlist().source()
        dependency = build(tempo().source())
        inventory = {"workshop/tempo": dependency}
        before = deepcopy(inventory)
        with self.assertRaisesRegex(Invalid, "MISSING"):
            html(src)
        data = payload(html(src, inventory))
        self.assertEqual(src["contributes"][0]["body"][0]["value"][0], "call")
        self.assertEqual(data["source"], src)
        self.assertEqual(tools("workshop/setlist", {**inventory,"workshop/setlist": build(src)}),
                         data["tools"])
        self.assertNotEqual(data["tools"][0]["body"], src["contributes"][0]["body"])
        self.assertEqual(inventory, before)

    def test_zipapp_and_new_files_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/"tools.pyz").write_bytes(bundle())

            def cli(*args, ok=True):
                result = subprocess.run([sys.executable, "-I", "tools.pyz", *args],
                                        cwd=p, capture_output=True)
                self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)

            for sample in ("caption","echo","inspect","sequence"):
                cli("init", sample, "sample-"+sample+".json", "--author", "local", "--id", sample)
                cli("design", "sample-"+sample+".json", sample+".html")
                self.assertEqual(payload((p/(sample+".html")).read_text("utf-8"))["tools"], [])
            src = aurora().source()
            kit = make_kit(["workshop/aurora"], {"workshop/aurora":build(src)})
            (p/"one.zkit").write_bytes(canonical(kit))
            cli("design","one.zkit","编辑器.html")
            old = (p/"编辑器.html").read_text("utf-8")
            self.assertEqual(payload(old)["source"], src)
            cli("design","sample-caption.json","编辑器.html",ok=False)
            self.assertEqual((p/"编辑器.html").read_text("utf-8"), old)
            self.assertEqual((p/"one.zkit").read_bytes(), canonical(kit))
