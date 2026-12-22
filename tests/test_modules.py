import json
import unittest
from zestsdk import HOST, Plugin, Invalid, build, resolve, tools, verify
from zestsdk.preview import html
from examples.workshop import tempo, setlist, aurora


def packaged(*plugins):
    data = [build(plugin.source()) for plugin in plugins]
    return {verify(pkg):pkg for pkg in data}


class Modules(unittest.TestCase):
    def test_link_independent_modules(self):
        inventory = packaged(tempo(),setlist(),aurora())
        pins = resolve(["workshop/setlist"],inventory)
        self.assertEqual(list(pins), ["workshop/tempo","workshop/setlist"])
        plans = tools("workshop/setlist",inventory)
        self.assertEqual(len(plans), 6)
        self.assertEqual(plans[1]["via"], "workshop/tempo#timing")
        self.assertNotIn('"call"', json.dumps(plans))
        self.assertIn("$long", json.dumps(plans[1]))
        self.assertNotIn("$slot.", json.dumps(plans[1]))
        self.assertIn("studio.timeline",html(setlist().source(),inventory))
        self.assertEqual([p["port"] for p in tools("workshop/aurora",inventory)],["program.layer","vote.layer"])
        self.assertEqual(HOST,"1.1.0")

    def test_from_scratch(self):
        plugin=Plugin("av/show","1.0.0","Cue","Quick conversion").add(
            "duration","home.tool","Total minutes",[dict(label="Minutes",value=["/",120,60])])
        self.assertEqual(verify(build(plugin.source())),"av/show")
        self.assertEqual(plugin.source()["manifest"]["requiredCapabilities"],["panel.show"])

    def test_dependency_contracts(self):
        name = "workshop/setlist"
        with self.assertRaisesRegex(Invalid,"MISSING"):
            tools(name,packaged(setlist()))
        bad = tempo()
        bad.data["slots"]["timing"]["outputs"].pop("seconds")
        with self.assertRaisesRegex(Invalid,"GRANT"):
            tools(name,packaged(bad,setlist()))
        changed=tempo()
        changed.data["manifest"]["version"]="2.0.0"
        with self.assertRaisesRegex(Invalid,"VERSION"):
            resolve([name],packaged(changed,setlist()))
        with self.assertRaisesRegex(Invalid,"HOST"):
            build(tempo().source(),"1.0.0")

    def test_invalid_types_permissions_and_cycles(self):
        source=aurora().source()
        source["manifest"]["requiredCapabilities"].remove("clock.read")
        with self.assertRaisesRegex(Invalid,"GRANT"):
            build(source)
        plugin=tempo()
        plugin.provide("self",{},"number",["call","workshop/tempo#self"])
        with self.assertRaisesRegex(Invalid,"CYCLE"):
            plugin.source()
        author=setlist()
        author.data["contributes"][0]["body"][0]["value"][2]="invalid"
        with self.assertRaisesRegex(Invalid,"TYPE"):
            tools("workshop/setlist",packaged(tempo(),author))
        editor=Plugin("av/hi","1.0.0","Hi","Demo").add(
            "clock","studio.panel","Clock",[dict(label="Duration",value="$elapsed")])
        with self.assertRaisesRegex(Invalid,"GRANT"):
            editor.source()
