from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import tempo, setlist
from zestsdk import Invalid, build, extend, interfaces, scaffold, tools


class Composition(unittest.TestCase):
    def test_reuse_own_signature_without_installing(self):
        old=tempo().source()
        copy=deepcopy(old)
        one=extend(old,"counter","workshop/tempo#beats",title="每分钟拍数")
        two=extend(one,"panel","workshop/tempo#timing")
        self.assertEqual(old,copy)
        self.assertEqual(two["manifest"]["dependencies"],{})
        self.assertEqual(two["contributes"][1]["via"],"workshop/tempo#timing")
        self.assertEqual([row["port"] for row in tools("workshop/tempo",{"workshop/tempo":build(two)})],
                         ["home.tool","studio.panel"])
        self.assertEqual(len(one["contributes"]),1)
        self.assertEqual(two["contributes"][0],one["contributes"][0])
        self.assertEqual(interfaces(two)["draft"],"workshop/tempo")

    def test_keep_author_range_and_detect_editor_only_dependency(self):
        deps={"workshop/tempo":build(tempo().source())}
        draft=setlist().source()
        combined=extend(draft,"desk","workshop/tempo#beats",deps)
        self.assertEqual(combined["manifest"]["dependencies"],{"workshop/tempo":["1.0.0","2.0.0"]})
        self.assertEqual(draft["contributes"],combined["contributes"][:-1])
        with self.assertRaisesRegex(Invalid,"OFFLINE"):
            extend(combined,"voters","vote.layer",deps)
        stage=extend(scaffold("studio/stage"),"voters","vote.layer")
        self.assertEqual(stage["manifest"]["offlinePolicy"],"required")
        self.assertEqual(set(stage["manifest"]["requiredCapabilities"]),{"panel.show","aggregate.read","visual.propose"})
        with self.assertRaisesRegex(Invalid,"OFFLINE"):
            extend(stage,"bpm","workshop/tempo#beats",deps)

    def test_replaced_provider_and_conflicts(self):
        prior=tempo().source()
        changed=deepcopy(prior)
        changed["manifest"]["version"]="2.0.0"
        changed["provides"]["pulses"]=changed["provides"].pop("beats")
        consumers={"workshop/tempo":build(prior),"workshop/setlist":build(setlist().source())}
        api=interfaces(changed,consumers)["entries"]
        self.assertIn("workshop/tempo#pulses",api)
        self.assertNotIn("workshop/tempo#beats",api)
        with self.assertRaisesRegex(Invalid,"DUPLICATE"):
            extend(prior,"beats","home.tool")
        with self.assertRaisesRegex(Invalid,"MISSING"):
            extend(changed,"new","workshop/tempo#beats",consumers)
        with self.assertRaisesRegex(Invalid,"MISSING"):
            extend(scaffold("studio/new"),"adder","studio/other#x")

    def test_combination_via_portable_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"sdk.pyz").write_bytes(bundle())
            tempo().write(root/"tempo.zplug")
            def cli(*args):
                result=subprocess.run([sys.executable,"sdk.pyz",*args],cwd=root,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                return result.stdout
            cli("new","studio/cues","source.json","--using","home.tool")
            info=cli("add","source.json","beat.json","--entry","bpm","--using","workshop/tempo#beats","--with","tempo.zplug")
            self.assertIn("workshop/tempo",info)
            cli("add","beat.json","draft.json","--entry","status","--using","workshop/tempo#timing","--with","tempo.zplug")
            draft=json.loads((root/"draft.json").read_bytes())
            self.assertEqual(list(draft["manifest"]["dependencies"]),["workshop/tempo"])
            self.assertEqual([r["id"] for r in draft["contributes"]],["main","bpm","status"])
            cli("design","draft.json","editor.html","--with","tempo.zplug")
            cli("pack","draft.json","draft.zplug")
            cli("lock","draft.zplug","tempo.zplug")
