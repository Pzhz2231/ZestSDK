from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import tempo
from zestsdk import Plugin, Invalid, build, catalog, scaffold, tools, verify
from zestsdk.modules import PORTS
from zestsdk.preview import html


class Discovery(unittest.TestCase):
    def test_all_ports(self):
        entries = catalog()["entries"]
        self.assertEqual(set(entries), set(PORTS))
        for port, info in entries.items():
            with self.subTest(port=port):
                src = scaffold("demo/tool", port)
                self.assertEqual(sorted(info["grants"]), src["manifest"]["requiredCapabilities"])
                self.assertEqual(src["manifest"]["license"], "LicenseRef-Private")
                self.assertIn(port, html(src))

    def test_generated_consumers(self):
        p = build(tempo().source())
        inv = {verify(p):p}
        before = deepcopy(inv)
        entries = catalog(inv)["entries"]
        fn, slot = "workshop/tempo#beats", "workshop/tempo#timing"
        self.assertEqual(entries[fn]["order"], ["seconds", "bpm"])
        self.assertEqual(entries[slot]["inputs"], {"seconds":"number", "todo":"number"})
        for name in (fn, slot):
            src = scaffold("demo/new", name, inv)
            self.assertEqual(src["manifest"]["dependencies"], {"workshop/tempo":["1.0.0", "1.0.1"]})
            item = src["contributes"][0]
            plan, = tools("demo/new", {**inv, "demo/new": build(src)})
            if name == fn:
                self.assertEqual(item["body"][0]["value"], ["call",fn,"$field.seconds","$field.bpm"])
                self.assertNotIn('"call"',json.dumps(plan))
            else:
                self.assertEqual(item["via"], slot)
                self.assertIn("$long", json.dumps(plan))
        self.assertEqual(inv, before)
        with self.assertRaisesRegex(Invalid, "MISSING"):
            scaffold("demo/tool", fn)
        with self.assertRaisesRegex(Invalid, "DUPLICATE"):
            scaffold("workshop/tempo", fn, inv)

    def test_independent_api(self):
        provider = Plugin("maker/tracks", "0.3.4", "Example", "Example")
        provider.provide("note", {"ok": "boolean", "line": "string"}, "string", ["if", "$ok", "$line", "—"])
        provider.slot("caption", "studio.panel", "Notes", {"detail":["call","maker/tracks#note",
                                                                       [">","$visual",0],"Image"]})
        inv = {"maker/tracks":build(provider.source())}
        self.assertEqual(catalog(inv)["entries"]["maker/tracks#caption"]["inputs"], {"detail":"string"})
        for symbol in ("note", "caption"):
            src = scaffold("demo/other", "maker/tracks#"+symbol, inv)
            self.assertIn("demo/other", html(src, inv))

    def test_portable_cli_from_empty_directory(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            data = bundle()
            self.assertEqual(data, bundle())
            (base/"sdk.pyz").write_bytes(data)
            def cli(*args, ok=True):
                proc = subprocess.run([sys.executable,"-I","sdk.pyz",*args], cwd=base, capture_output=True)
                self.assertEqual(proc.returncode, 0 if ok else 1, proc.stderr)
                return proc.stdout
            tempo().write(base/"tempo.zplug")
            api = json.loads(cli("catalog","tempo.zplug","--json"))
            self.assertIn("workshop/tempo#beats", api["entries"])
            cli("new","mine/beat","beat.json","--using","workshop/tempo#beats","--with","tempo.zplug")
            before = (base/"beat.json").read_bytes()
            cli("new","mine/new","beat.json",ok=False)
            self.assertEqual((base/"beat.json").read_bytes(),before)
            cli("pack","beat.json","beat.zplug")
            cli("preview","beat.zplug","beat.html","--with","tempo.zplug")
            cli("init","caption","caption.json","--author","demo","--id","caption")
            cli("preview","caption.json","caption.html")
            for name,renderer,key in [("caption","function caption(", "visual.caption"),
                                      ("beat","function evaluate(", "$field.seconds")]:
                page = (base/(name+".html")).read_text(encoding="utf-8")
                self.assertTrue(renderer in page and key in page)
                self.assertFalse("/*SOURCE*/" in page or "/*RENDERER*/" in page)
