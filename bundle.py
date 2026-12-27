"""Build an offline, reproducible Python CLI archive from this checkout."""
import argparse
import hashlib
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
FILES = ("__init__.py", "__main__.py", "contract.py", "audience.py", "author.py", "modules.py",
         "scaffold.py", "revisions.py", "composition.py", "reuse.py", "kit.py", "preview.py", "preview.html", "surface.js", "render.js",
         "designer.py", "designer.js", "designer.css", "workbench.py", "workbench.js", "workbench.css")
RECIPES = ("caption", "echo", "inspect", "sequence", "audience")


def bundle():
    # Include only named toolkit files, even when the project contains local drafts.
    entries = {"__main__.py": b"from zestsdk.__main__ import main\nraise SystemExit(main())\n"}
    paths = ["LICENSE", "NOTICE", *("zestsdk/"+name for name in FILES),
             *("zestsdk/examples/"+name+".json" for name in RECIPES)]
    for path in paths:
        entries[path] = (ROOT / path).read_bytes()
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, content in sorted(entries.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return data.getvalue()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="New .pyz path")
    path = cli.parse_args().output
    if path.suffix != ".pyz":
        cli.error("Choose an output file ending in .pyz")
    data = bundle()
    with path.open("xb") as stream:
        stream.write(data)
    print(hashlib.sha256(data).hexdigest(), path)
