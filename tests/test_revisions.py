"""The previous file and the installed graph must remain usable after a review."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import aurora, setlist, tempo
from zestsdk import Plugin, build, canonical, compare, Invalid, make_kit, revise


class RevisionTest(unittest.TestCase):
    def test_review_reaches_indirect_consumers_and_ignores_unrelated(self):
        old = build(tempo().source())
        next_source = revise(old["source"], "1.1.0")
        next_source["provides"]["pulse"] = next_source["provides"].pop("beats")
        candidate = build(next_source)
        third = Plugin("workshop/show", "1.0.0", "Show", "Uses the assistant")
        third.requires("workshop/setlist", "1.0.0", "2.0.0").provide("one", {}, "number", 1)
        registry = {"workshop/tempo": old, "workshop/setlist": build(setlist().source()),
                    "workshop/show":build(third.source()), "workshop/aurora": build(aurora().source())}
        untouched = deepcopy(registry)
        diff = compare(old, candidate, registry)
        self.assertEqual(registry, untouched)
        self.assertEqual(diff["direction"], "upgrade")
        self.assertEqual([r["id"] for r in diff["checks"]], ["workshop/tempo","workshop/setlist","workshop/show"])
        self.assertTrue(all(r["before"]["ok"] for r in diff["checks"]))
        self.assertEqual([r["after"]["ok"] for r in diff["checks"]], [True,False,False])
        self.assertIn(("function","beats","removed"), [(r["area"],r["key"],r["action"]) for r in diff["changes"]])

    def test_body_field_license_and_version(self):
        old = build(aurora().source())
        draft = revise(old["source"],"1.0.1")
        draft["manifest"]["license"] = "LicenseRef-Private"
        draft["contributes"][0]["fields"]["title"]["default"] = "起航"
        draft["contributes"][0]["body"][0]["x"] = 90
        new = build(draft)
        report = compare(old,new)
        self.assertEqual({(d["area"],d["key"]) for d in report["changes"]},
                         {("field","strip.title"),("body","strip"),("manifest","license")})
        self.assertTrue(report["checks"][0]["after"]["ok"])
        self.assertEqual(compare(new,old)["direction"],"rollback")
        self.assertEqual(compare(old,old)["direction"],"identical")
        draft["manifest"]["version"] = "1.0.0"
        self.assertEqual(compare(old,build(draft))["direction"],"conflict")

    def test_missing_dependency_and_wrong_identity(self):
        old = build(setlist().source())
        new = build(revise(old["source"],"1.0.1"))
        self.assertEqual(compare(old,new)["checks"][0]["after"]["code"], "MISSING")
        with self.assertRaises(Invalid):
            compare(old, build(tempo().source()))
        with self.assertRaises(Invalid):
            compare(old, new, {"workshop/setlist":new})
        with self.assertRaises(Invalid):
            revise(old["source"],"0.9.9")
        builtin = json.loads((Path(__file__).parents[1]/"zestsdk/examples/caption.json").read_bytes())
        with self.assertRaises(Invalid):
            revise(builtin,"1.1.0")

    def test_zip_cli_and_exit_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"cli.pyz").write_bytes(bundle())
            old, consumer = tempo().write(root/"old.zplug"), setlist().write(root/"assistant.zplug")
            group=make_kit(["workshop/setlist"], {"workshop/tempo":old,"workshop/setlist":consumer})
            (root/"band.zkit").write_bytes(canonical(group))
            def run(code, *args):
                result=subprocess.run([sys.executable,"cli.pyz",*args],cwd=root,capture_output=True,text=True)
                self.assertEqual(result.returncode,code,result.stderr)
                return result.stdout
            for number, code in (("1.0.1",0),("2.0.0",2)):
                path = number+".json"
                run(0,"revise","old.zplug",path,"--version",number)
                run(1,"revise","old.zplug",path,"--version","3.0.0")
                result=json.loads(run(code,"diff","old.zplug",path,"--with","band.zkit","--strict","--json"))
                self.assertEqual(result["after"],number)
                self.assertEqual(result["checks"][1]["after"]["ok"],not code)
                self.assertIn("workshop/setlist", run(0,"diff","old.zplug",path,"--with","assistant.zplug"))
            self.assertEqual(json.loads((root/"old.zplug").read_bytes()),old)
