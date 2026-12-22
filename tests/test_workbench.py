"""The starter is usable in a standalone SDK bundle, with no installed plugins."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import tempo, setlist
from zestsdk import build, canonical, extend, Invalid, make_kit, Plugin, scaffold, tools
from zestsdk.modules import PORTS
from zestsdk.workbench import html, prepare


class Workbench(unittest.TestCase):
    def test_same_entries_as_the_cli(self):
        catalog = prepare()
        self.assertEqual({row["key"] for row in catalog["rows"]}, set(PORTS))
        for row in catalog["rows"]:
            with self.subTest(port=row["key"]):
                draft = scaffold("sample/start-0", row["key"])
                self.assertEqual(draft["manifest"]["requiredCapabilities"], sorted(row["grants"]))
                self.assertEqual(row["live"], draft["manifest"]["offlinePolicy"] == "required")
                expected = tools("sample/start-0", {"sample/start-0": build(draft)})[0]
                self.assertEqual({**expected, "title": row["tool"]["title"]}, row["tool"])
                self.assertTrue(row["compatible"])

    def test_local_functions_slots_and_preview(self):
        inventory = {"workshop/tempo": build(tempo().source())}
        before = deepcopy(inventory)
        data = prepare(inventory)
        entries = {row["key"]:row for row in data["rows"]}
        fn = entries["workshop/tempo#beats"]
        self.assertFalse(fn["compatible"])
        self.assertEqual(fn["entry"]["body"][0]["value"],
                         ["call", "workshop/tempo#beats", "$field.seconds", "$field.bpm"])
        self.assertNotEqual(fn["entry"]["body"], fn["tool"]["body"])
        self.assertEqual(fn["dependencies"], {"workshop/tempo":["1.0.0","1.0.1"]})
        slot = entries["workshop/tempo#timing"]
        self.assertEqual(slot["entry"]["via"], slot["key"])
        self.assertEqual(slot["entry"]["body"][0]["value"], "$slot.seconds")
        self.assertNotEqual(slot["entry"]["body"], slot["tool"]["body"])
        self.assertEqual(inventory, before)

    def test_only_complete_providers_and_serialized_data(self):
        with self.assertRaisesRegex(Invalid,"MISSING"):
            html({"workshop/setlist": build(setlist().source())})
        src = tempo().source()
        title = 'Timing & notes <A>'
        src["slots"]["timing"]["title"] = title
        page = html({"workshop/tempo":build(src)})
        self.assertNotIn(title, page)
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("import {", page)
        self.assertEqual(page.count("<script"), 1)
        self.assertNotIn("¤{", page)
        self.assertNotIn("__ZESTMARK__", page)

    def test_resume_own_interfaces_preserves_author_source(self):
        src = tempo().source()
        before = deepcopy(src)
        data = prepare(draft=src)
        self.assertEqual(data["base"]["source"], before)
        self.assertEqual(data["base"]["tools"], [])
        self.assertGreater(data["base"]["cost"], 0)
        own = {row["key"]:row for row in data["rows"] if row.get("own")}
        self.assertEqual(set(own), {"workshop/tempo#beats","workshop/tempo#timing"})
        for name, row in own.items():
            self.assertEqual(row["dependencies"], {})
            expected = extend(src,"main",name,title=row["entry"]["title"])
            self.assertEqual(row["entry"], expected["contributes"][0])
            self.assertEqual(row["tool"], tools("workshop/tempo",{"workshop/tempo":build(expected)})[0])
        data["base"]["source"]["manifest"]["name"] = "另一稿"
        self.assertEqual(src, before)

    def test_existing_range_and_external_compatibility(self):
        src = setlist().source()
        provider = tempo().source()
        provider["manifest"]["version"] = "1.1.2"
        inv = {"workshop/tempo":build(provider)}
        before = deepcopy((src,inv))
        data = prepare(inv,draft=src)
        self.assertEqual(data["base"]["blocked"], ["workshop/tempo"])
        self.assertEqual(len(data["base"]["tools"]),6)
        row = next(row for row in data["rows"] if row["key"]=="workshop/tempo#beats")
        self.assertEqual(row["dependencies"],{"workshop/tempo":["1.0.0","2.0.0"]})
        self.assertEqual(row["version"],"1.1.2")
        self.assertEqual((src,inv),before)
        with self.assertRaisesRegex(Invalid,"MISSING"):
            prepare(draft=src)
        src["manifest"]["offlinePolicy"] = "required"
        with self.assertRaisesRegex(Invalid,"OFFLINE"):
            prepare(inv,draft=src)

    def test_draft_conflict_and_reverse_dependency(self):
        src = tempo().source()
        wrapper = Plugin("sample/wrapper","1.0.0","Wrapper","Depends on the draft")
        wrapper.requires("workshop/tempo","1.0.0","2.0.0")
        wrapper.provide("quick",{}, "number",["call","workshop/tempo#beats",48,100])
        items = {"sample/wrapper":build(wrapper.source()),"workshop/tempo":build(src)}
        data = prepare(items,draft=src)
        cyclic = [row["key"] for row in data["rows"] if row.get("cycle")]
        self.assertEqual(cyclic, ["sample/wrapper#quick"])
        src = deepcopy(src)
        src["manifest"]["version"] = "1.0.1"
        with self.assertRaisesRegex(Invalid,"DUPLICATE"):
            prepare(items,draft=src)

    def test_open_saved_source_and_package_with_portable_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base / "sdk.pyz").write_bytes(bundle())
            (base / "原稿.json").write_bytes(canonical(setlist().source()))
            setlist().write(base/"saved.zplug")
            tempo().write(base/"tempo.zplug")
            def resume(name, output, *args):
                return subprocess.run([sys.executable,"-I","sdk.pyz","workbench",output,
                                       "--draft",name,*args],cwd=base,capture_output=True)
            self.assertIn(b"MISSING", resume("原稿.json", "missing.html").stderr)
            self.assertFalse((base/"missing.html").exists())
            for source, page in [("原稿.json","from-json.html"),("saved.zplug","from-pack.html")]:
                before = (base/source).read_bytes()
                result = resume(source,page,"--with","tempo.zplug")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((base/source).read_bytes(),before)
            self.assertEqual((base/"from-json.html").read_bytes(),(base/"from-pack.html").read_bytes())

    def test_fresh_bundle_and_kit(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base / "sdk.pyz").write_bytes(bundle())
            deps = {"workshop/tempo":build(tempo().source()),"workshop/setlist":build(setlist().source())}
            kit = make_kit(["workshop/setlist"],deps)
            (base/"workshop.zkit").write_bytes(canonical(kit))
            def generate(output):
                return subprocess.run([sys.executable,"-I","sdk.pyz","workbench",output,
                                       "--with","workshop.zkit"],cwd=base,capture_output=True)
            page = base/"开始创作.html"
            result = generate(page.name)
            self.assertEqual(result.returncode, 0, result.stderr)
            content = page.read_text("utf-8")
            prefix = "const data=JSON.parse("
            line = next(s for s in content.splitlines() if s.startswith(prefix))
            self.assertEqual(json.loads(json.loads(line[len(prefix):-1])), prepare(deps))
            self.assertNotEqual(generate(page.name).returncode, 0)
            self.assertEqual(content, page.read_text("utf-8"))
            self.assertNotEqual(generate("invalid.json").returncode, 0)
            self.assertFalse((base/"invalid.json").exists())
