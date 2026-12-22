"""Command line authoring and verification. Writes only to explicit new files."""

import argparse
import json
import sys
from pathlib import Path
from .contract import MAX_BYTES, Invalid, build, canonical, parse, resolve, validate, verify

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


def main():
    cli = argparse.ArgumentParser(prog="python -m zestsdk")
    sub = cli.add_subparsers(dest="command", required=True)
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
        if args.command == "init":
            if args.author == "zestlab":
                cli.error("zestlab is reserved for bundled examples")
            src = source(Path(__file__).with_name("examples") / (args.example + ".json"))
            src["manifest"].update(publisherId=args.author, pluginId=args.id,
                                   name=args.id, version="0.1.0", license="LicenseRef-Private")
            validate(src)
            write(args.output, (json.dumps(src, ensure_ascii=False, indent=2) + "\n").encode())
        elif args.command == "lock":
            inventory = {}
            for path in args.packages:
                item = read(path)
                key = verify(item)
                if key in inventory:
                    raise Invalid("DUPLICATE", key, "每个标识仅选择一个版本")
                inventory[key] = item
            print(json.dumps(resolve(inventory, inventory), indent=2, ensure_ascii=False))
        else:
            src = source(args.input)
            packet = build(src)
            print("OK", verify(packet), src["manifest"]["version"], packet["sha256"])
            if args.command == "pack":
                write(args.output, canonical(packet) + b"\n")
            elif args.command == "preview":
                from .preview import html
                deps = {}
                for path in args.deps:
                    item = read(path)
                    key = verify(item)
                    if key in deps or key == verify(packet):
                        raise Invalid("DUPLICATE",key,"每个标识仅选择一个版本")
                    deps[key] = item
                write(args.output, html(src, deps).encode())
    except (Invalid, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
