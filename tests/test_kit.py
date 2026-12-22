from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import bundle
from examples.workshop import tempo, setlist, aurora
from zestsdk import build, canonical, Invalid, make_kit, parse_kit, verify
from zestsdk.kit import report


def sample():
    packets = [build(f().source()) for f in (setlist, tempo)]
    return {verify(p):p for p in packets}


class Kit(unittest.TestCase):
    def test_closure_and_readable_plan(self):
        files = sample()
        baseline = deepcopy(files)
        roots = ["workshop/setlist"]
        kit = make_kit(roots, files)
        again = make_kit(roots, dict(reversed(list(files.items()))))
        self.assertEqual(canonical(kit), canonical(again))
        received = parse_kit(canonical(kit))
        self.assertEqual(received["packages"], baseline)
        self.assertEqual(files, baseline)
        first, second = report(received)["entries"]
        self.assertEqual((first["id"], first["root"]), ("workshop/tempo", False))
        self.assertEqual(second["dependencies"][first["id"]], ["1.0.0", "2.0.0"])
        self.assertIn("clip.propose", second["grants"])

    def test_missing_private_and_unrelated(self):
        files = sample()
        root = "workshop/setlist"
        with self.assertRaisesRegex(Invalid, "MISSING"):
            make_kit([root], {root:files[root]})
        with self.assertRaisesRegex(Invalid, "UNUSED"):
            make_kit([root], {**files, "workshop/aurora":build(aurora().source())})
        private = tempo().source()
        private["manifest"]["license"] = "LicenseRef-Private"
        with self.assertRaisesRegex(Invalid, "PRIVATE"):
            make_kit([root], {**files, "workshop/tempo":build(private)})
        with self.assertRaisesRegex(Invalid, "DUPLICATE"):
            make_kit([root,root], files)
        kit = make_kit([root], files)
        kit["packages"]["workshop/tempo"] = build(tempo().source() | {"manifest":{
            **tempo().source()["manifest"], "version":"1.0.1"}})
        with self.assertRaisesRegex(Invalid, "INTEGRITY"):
            parse_kit(canonical(kit))

    def test_portable_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base/"sdk.pyz").write_bytes(bundle())
            def cli(*args, ok=True):
                p = subprocess.run([sys.executable, "-I", "sdk.pyz", *args],
                                   cwd=base, capture_output=True)
                self.assertEqual(p.returncode, 0 if ok else 1, p.stderr)
                return p.stdout
            for fn in (tempo, setlist, aurora):
                fn().write(base/(fn.__name__+".zplug"))
            cli("kit", "演出.zkit", "setlist.zplug", "--with", "tempo.zplug")
            data = json.loads(cli("inspect", "演出.zkit", "--json"))
            self.assertEqual(len(data["entries"]), 2)
            cli("inspect", "演出.zkit", "--expect", data["sha256"])
            cli("inspect", "演出.zkit", "--expect", "0"*64, ok=False)
            cli("kit", "演出.zkit", "aurora.zplug", ok=False)
            cli("kit", "other.zkit", "setlist.zplug", ok=False)
            self.assertFalse((base/"other.zkit").exists())
            cli("preview", "演出.zkit", "tool.html")
            self.assertIn("workshop/setlist", (base/"tool.html").read_text(encoding="utf-8"))
            cli("extract", "演出.zkit", "dep.zplug", "--plugin", "workshop/tempo")
            self.assertEqual((base/"dep.zplug").read_bytes(), (base/"tempo.zplug").read_bytes())
            cli("kit", "two.zkit", "setlist.zplug", "aurora.zplug", "--with", "tempo.zplug")
            cli("preview", "two.zkit", "fail.html", ok=False)
            cli("preview", "two.zkit", "art.html", "--plugin", "workshop/aurora")
            self.assertIn(b"workshop/tempo#beats", cli("catalog", "two.zkit"))
            cli("new", "demo/a", "a.json", "--using", "workshop/tempo#beats", "--with", "two.zkit")
            cli("preview", "a.json", "a.html", "--with", "two.zkit")
            self.assertFalse((base/"fail.html").exists())


if __name__ == "__main__":
    unittest.main()
