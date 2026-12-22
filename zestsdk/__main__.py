"""Command line authoring and verification. Writes only to explicit new files."""

import argparse
import json
import sys
from importlib.resources import files
from pathlib import Path
from .contract import MAX_BYTES, Invalid, build, canonical, parse, resolve, validate, verify
from .scaffold import catalog, scaffold

EXAMPLES = ("caption", "echo", "inspect", "sequence")


def read(path):
    with path.open("rb") as handle:
        return parse(handle.read(MAX_BYTES + 1))


def source(path):
    data = read(path)
    if isinstance(data, dict) and "format" in data:
        verify(data)
        return data["source"]
    validate(data)
    return data


def write(path, data):
    with path.open("xb") as file:
        file.write(data)
    print(path)


def inventory(paths, exclude=None):
    items = {}
    for path in paths:
        package = read(path)
        name = verify(package)
        if name in items or name == exclude:
            raise Invalid("DUPLICATE", name, "每个标识仅选择一个版本")
        items[name] = package
    return items


def list_api(api):
    print("ZestSDK · API", api["host"])
    for target, info in api["entries"].items():
        keys = info.get("order", info["inputs"])
        sig = ", ".join(k+" "+info["inputs"][k] for k in keys)
        kind = info["kind"]
        output = info.get("returns", info["view"])
        suffix = " @ "+info["version"] if kind != "native" else ""
        print(f"{target}{suffix}  ({sig}) -> {output}")
        print("  ", kind, "·", info["port"], "·", " + ".join(info["grants"]))


def main():
    cli = argparse.ArgumentParser(prog="python -m zestsdk")
    sub = cli.add_subparsers(dest="command", required=True)
    ls = sub.add_parser("catalog", help="Discover adapters, reusable functions and user-defined slots")
    ls.add_argument("packages", nargs="*", type=Path)
    ls.add_argument("--json", action="store_true", help="Print machine-readable signatures")
    new = sub.add_parser("new", help="Create an editable v2 module from an interface signature")
    new.add_argument("id", help="publisher/plugin")
    new.add_argument("output", type=Path)
    new.add_argument("--using", default="home.tool", help="Native port or publisher/plugin#name")
    new.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Local provider package")
    init = sub.add_parser("init", help="Create a new editable manifest and recipe")
    init.add_argument("example", choices=EXAMPLES)
    init.add_argument("output", type=Path)
    init.add_argument("--author", required=True)
    init.add_argument("--id", required=True)
    for name in ("check", "pack", "preview"):
        parser = sub.add_parser(name)
        parser.add_argument("input", type=Path)
        if name=="preview":
            parser.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Local dependency package")
        if name != "check":
            parser.add_argument("output", type=Path)
    lock = sub.add_parser("lock", help="Check the complete local dependency graph")
    lock.add_argument("packages", nargs="+", type=Path)
    args = cli.parse_args()
    try:
        if args.command == "catalog":
            api = catalog(inventory(args.packages))
            if args.json:
                print(json.dumps(api, ensure_ascii=False, indent=2))
            else:
                list_api(api)
        elif args.command == "new":
            src = scaffold(args.id, args.using, inventory(args.deps))
            write(args.output, (json.dumps(src, ensure_ascii=False, indent=2) + "\n").encode())
        elif args.command == "init":
            if args.author == "zestlab":
                cli.error("zestlab is reserved for bundled examples")
            src = source(files(__package__) / "examples" / (args.example + ".json"))
            src["manifest"].update(publisherId=args.author, pluginId=args.id,
                                   name=args.id, version="0.1.0", license="LicenseRef-Private")
            validate(src)
            write(args.output, (json.dumps(src, ensure_ascii=False, indent=2) + "\n").encode())
        elif args.command == "lock":
            items = inventory(args.packages)
            print(json.dumps(resolve(items, items), indent=2, ensure_ascii=False))
        else:
            src = source(args.input)
            packet = build(src)
            print("OK", verify(packet), src["manifest"]["version"], packet["sha256"])
            if args.command == "pack":
                write(args.output, canonical(packet) + b"\n")
            elif args.command == "preview":
                from .preview import html
                deps = inventory(args.deps, exclude=verify(packet))
                write(args.output, html(src, deps).encode())
    except (Invalid, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
