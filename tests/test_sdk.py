import copy
from pathlib import Path
import unittest

from zestsdk import Invalid, build, parse, verify, canonical, resolve
from zestsdk.preview import html


def sample(name):
    p = Path(__file__).resolve().parents[1] / "zestsdk" / "examples"
    return parse((p / (name + ".json")).read_bytes())


class Contract(unittest.TestCase):
    def test_points(self):
        for name in ("caption", "echo", "inspect", "sequence", "audience"):
            with self.subTest(name=name):
                src = sample(name)
                original = copy.deepcopy(src)
                pkg = build(src)
                self.assertEqual(verify(parse(canonical(pkg))), "zestlab/" + name)
                self.assertIn(src["manifest"]["extensionPoint"], html(src))
                self.assertEqual(src, original)
                src["manifest"]["requiredCapabilities"] = []
                with self.assertRaisesRegex(Invalid, "GRANT"):
                    build(src)

    def test_format_host_and_integrity(self):
        src = sample("caption")
        with self.assertRaisesRegex(Invalid, "HOST"):
            build(src, "2.0.0")
        pkg = build(src)
        src["recipe"]["size"] += 1
        with self.assertRaisesRegex(Invalid, "INTEGRITY"):
            verify(pkg)
        del src["recipe"]["accent"]
        with self.assertRaisesRegex(Invalid, "recipe.accent"):
            build(src)

    def test_graph(self):
        src = sample("echo")
        src["manifest"]["dependencies"] = {"zestlab/caption": ["1.0.0", "2.0.0"]}
        inv = {"zestlab/echo": build(src)}
        with self.assertRaisesRegex(Invalid, "MISSING"):
            resolve(["zestlab/echo"], inv)
        inv["zestlab/caption"] = build(sample("caption"))
        self.assertEqual(list(resolve(["zestlab/echo"], inv)), ["zestlab/caption", "zestlab/echo"])


if __name__ == "__main__":
    unittest.main()
