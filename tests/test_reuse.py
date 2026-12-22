from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import setlist, tempo
from zestsdk import Invalid, build, catalog, expose, extend, results, scaffold, tools

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples/rehearsal.json"


class Reuse(unittest.TestCase):
    def test_nested_calculation_as_public_function(self):
        src = json.loads(SAMPLE.read_bytes())
        baseline = deepcopy(src)
        new = expose(src, "budget", 2, "overrun")
        self.assertEqual(src,baseline)
        self.assertEqual(new["manifest"],src["manifest"])
        provider = "demo/rehearsal"
        api = {provider:build(new)}
        cap = provider+"#overrun"
        self.assertEqual(catalog(api)["entries"][cap]["order"],["passes","duration","gap","limit"])
        self.assertEqual(tools(provider,{provider:build(src)}),tools(provider,api))
        self.assertEqual(src["contributes"][0]["body"][1]["alert"],new["contributes"][0]["body"][1]["alert"])
        consumer = scaffold("band/plan",cap,api)
        self.assertEqual(tools("band/plan",{**api,"band/plan":build(consumer)})[0]["body"][0]["value"],
                         tools(provider,api)[0]["body"][1]["value"])
        self.assertEqual(new["provides"]["minutes"],src["provides"]["minutes"])

    def test_scene_slot_on_original_adapter(self):
        src = scaffold("band/report","studio.panel")
        first = src["contributes"][0]
        first["body"] = [dict(label="Todo",value=["+","$missing","$empty"],alert=[">","$missing",0])]
        new = expose(src,"main",1,"todo",title="待办")
        self.assertEqual(src["contributes"],new["contributes"])
        self.assertEqual(new["manifest"],src["manifest"])
        self.assertEqual(new["slots"]["todo"]["outputs"],{"todo":["+","$missing","$empty"]})
        shared = extend(new,"mirror","band/report#todo")
        provider = "band/report"
        panels = tools(provider,{provider:build(shared)})
        self.assertEqual(panels[0]["body"][0]["value"],panels[1]["body"][0]["value"])
        self.assertEqual(panels[1]["port"],"studio.panel")

    def test_order_repeat_inputs_and_keep_dependencies(self):
        src = setlist().source()
        deps = {"workshop/tempo":build(tempo().source())}
        original = deepcopy(deps)
        src["contributes"][0]["body"][0]["value"] = [
            ">=", ["call","workshop/tempo#beats","$field.seconds","$field.bpm"], "$field.seconds"]
        new = expose(src,"calc",1,"fast",deps)
        fn = new["provides"]["fast"]
        self.assertEqual(fn["returns"],"boolean")
        self.assertEqual([x["id"] for x in fn["args"]],["seconds","bpm"])
        self.assertEqual(fn["body"][1][1],"workshop/tempo#beats")
        self.assertEqual(new["manifest"],src["manifest"])
        self.assertEqual(deps,original)
        with self.assertRaisesRegex(Invalid,"MIXED_OR_LINKED"):
            expose(src,"timing",1,"mixed",deps)
        with self.assertRaisesRegex(Invalid,"MIXED_OR_LINKED"):
            expose(src,"timing",2,"other",deps)

    def test_blocked_rows_and_checked_names(self):
        src = scaffold("band/show")
        body = src["contributes"][0]["body"]
        body.append(dict(label="Visible",value=5))
        body.append(dict(label="Occasional",value="$field.minutes",when=[">","$field.minutes",1]))
        self.assertEqual([r.get("blocked") for r in results(src)],[None,"CONSTANT","CONDITIONAL"])
        for row,name in [(0,"temp"),(True,"temp"),(1,"main"),(2,"temp"),(3,"temp"),(4,"temp")]:
            with self.assertRaises(Invalid):
                expose(src,"main",row,name)
        self.assertFalse(src["provides"])

    def test_portable_cli(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)
            (path/"cli.pyz").write_bytes(bundle())
            def run(*args):
                return subprocess.run([sys.executable,"-I","cli.pyz","expose",str(SAMPLE),*args],
                                      cwd=path, capture_output=True)
            inputs = json.loads(run("--json").stdout)
            self.assertEqual(inputs[1]["entry"],"budget")
            self.assertEqual(inputs[1]["returns"],"number")
            self.assertEqual(list(path.iterdir()),[path/"cli.pyz"])
            args = ("proposal.json","--entry","budget","--row","2","--as","overrun")
            self.assertEqual(run(*args).returncode,0)
            proposal = (path/"proposal.json").read_bytes()
            self.assertIn("overrun",json.loads(proposal)["provides"])
            self.assertNotEqual(run(*args).returncode,0)
            self.assertEqual(proposal,(path/"proposal.json").read_bytes())
            self.assertNotEqual(run("invalid.json",*args[1:-1],"minutes").returncode,0)
            self.assertFalse((path/"invalid.json").exists())


if __name__ == "__main__":
    unittest.main()
