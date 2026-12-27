"""Command line authoring and verification. Writes only to explicit new files."""

import argparse
import json
import sys
from importlib.resources import files
from pathlib import Path
from .contract import MAX_BYTES, Invalid, build, canonical, parse, resolve, validate, verify
from .scaffold import catalog, scaffold
from .composition import extend, interfaces
from .reuse import expose, results
from .revisions import compare, revise
from .kit import MAX_KIT_BYTES, make_kit, parse_kit, report

EXAMPLES = ("caption", "echo", "inspect", "sequence", "audience")


def read(path):
    with path.open("rb") as handle:
        return parse(handle.read(MAX_BYTES + 1))


def read_kit(path):
    with path.open("rb") as handle:
        return parse_kit(handle.read(MAX_KIT_BYTES + 1))


def selected(kit, name):
    if not name and len(kit["roots"]) == 1:
        name = kit["roots"][0]
    if name not in kit["packages"]:
        raise Invalid("SELECT", "--plugin", "请选择包内的一个插件标识")
    return kit["packages"][name]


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


def inventory(paths, exclude=None, *, allow_kit=True):
    items = {}
    for path in paths:
        if allow_kit and path.suffix.lower() == ".zkit":
            group = read_kit(path)["packages"]
        else:
            package = read(path)
            group = {verify(package): package}
        for name, packet in group.items():
            if name in items or name == exclude:
                raise Invalid("DUPLICATE", name, "每个标识仅选择一个版本")
            items[name] = packet
    return items


def print_kit(kit, as_json):
    view = report(kit)
    if as_json:
        print(json.dumps(view, ensure_ascii=False, indent=2))
        return
    print("SHA-256", view["sha256"])
    for item in view["entries"]:
        print("root" if item["root"] else "dependency", item["id"], item["version"], item["license"])
        print("  ", item["sha256"], "·", ", ".join(item["grants"]) or "no host grants")
        for dep, bounds in item["dependencies"].items():
            print("   ->", dep, "[" + ", ".join(bounds) + ")")


def print_changes(report):
    def short(value):
        text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        return text if len(text) <= 78 else text[:75] + "..."

    print(report["id"], report["before"], "→", report["after"], report["direction"])
    for row in report["changes"]:
        print(" ", row["action"], row["area"], row["key"])
        if row["action"] != "added":
            print("    -", short(row["before"]))
        if row["action"] != "removed":
            print("    +", short(row["after"]))
    for row in report["checks"]:
        print(row["id"])
        for step in ("before", "after"):
            item = row[step]
            print(" ", step, "OK" if item["ok"] else " · ".join(item[k] for k in ("code", "field", "reason")))
    print("Local declarations only. Recheck project locks, settings and output separately.")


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
    ls.add_argument("--draft", type=Path, help="Include interfaces declared in this local v2 draft")
    ls.add_argument("--json", action="store_true", help="Print machine-readable signatures")
    bench = sub.add_parser("workbench", help="Create an offline visual starter with local plugin interfaces")
    bench.add_argument("output", type=Path, help="A new .html file")
    bench.add_argument("--draft", type=Path, help="Continue a local v2 JSON or .zplug without overwriting it")
    bench.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Local plugin package or kit")
    new = sub.add_parser("new", help="Create an editable v2 module from an interface signature")
    new.add_argument("id", help="publisher/plugin")
    new.add_argument("output", type=Path)
    new.add_argument("--using", default="home.tool", help="Native port or publisher/plugin#name")
    new.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Local provider package")
    add = sub.add_parser("add", help="Append an editable contribution to a v2 draft")
    add.add_argument("input", type=Path)
    add.add_argument("output", type=Path)
    add.add_argument("--entry", required=True, help="A unique local entry ID")
    add.add_argument("--using", required=True, help="Native port or publisher/plugin#name")
    add.add_argument("--title", help="Title in the host")
    add.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Dependency package or kit")
    give = sub.add_parser("expose", help="List panel rows or extract one reusable calculation or scene slot")
    give.add_argument("input", type=Path)
    give.add_argument("output", nargs="?", type=Path, help="A new draft file. Omit to list candidates")
    give.add_argument("--entry", help="Existing contribution ID")
    give.add_argument("--row", type=int, help="Result row within the contribution, starting at 1")
    give.add_argument("--as", dest="name", help="New public function or slot ID")
    give.add_argument("--title", help="Optional title for a scene slot")
    give.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Dependency package or kit")
    give.add_argument("--json", action="store_true", help="List machine-readable rows")
    init = sub.add_parser("init", help="Create a new editable manifest and recipe")
    init.add_argument("example", choices=EXAMPLES)
    init.add_argument("output", type=Path)
    init.add_argument("--author", required=True)
    init.add_argument("--id", required=True)
    for name, description in {
        "check": "Check one source or plugin package",
        "pack": "Write a new .zplug from a declaration",
        "preview": "Render a standalone HTML preview",
        "design": "Generate an offline visual editor with editable JSON export",
    }.items():
        parser = sub.add_parser(name, help=description)
        parser.add_argument("input", type=Path)
        if name in ("preview", "design"):
            parser.add_argument("--plugin", help="Select a plugin from a .zkit input")
            parser.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Local dependency package")
        if name != "check":
            parser.add_argument("output", type=Path)
    revision = sub.add_parser("revise", help="Start a new version of your own plugin")
    revision.add_argument("input", type=Path)
    revision.add_argument("output", type=Path)
    revision.add_argument("--version", required=True)
    diff = sub.add_parser("diff", help="Compare versions and compile local consumers before and after")
    diff.add_argument("before", type=Path)
    diff.add_argument("after", type=Path)
    diff.add_argument("--with", dest="packages", action="append", type=Path, default=[])
    diff.add_argument("--json", action="store_true")
    diff.add_argument("--strict", action="store_true", help="Exit 2 unless moving forward with both graphs resolved")
    lock = sub.add_parser("lock", help="Check the complete local dependency graph")
    lock.add_argument("packages", nargs="+", type=Path)
    kit = sub.add_parser("kit", help="Pack public .zplug files with exact, local dependencies")
    kit.add_argument("output", type=Path)
    kit.add_argument("roots", nargs="+", type=Path, help="Top-level plugins")
    kit.add_argument("--with", dest="deps", type=Path, action="append", default=[], help="Required .zplug")
    inspect = sub.add_parser("inspect", help="Check a .zkit and show the dependency-first review order")
    inspect.add_argument("input", type=Path)
    inspect.add_argument("--expect", help="Compare an independently obtained kit content SHA-256")
    inspect.add_argument("--json", action="store_true")
    extract = sub.add_parser("extract", help="Write one original plugin from a .zkit to a new file")
    extract.add_argument("input", type=Path)
    extract.add_argument("output", type=Path)
    extract.add_argument("--plugin", help="Required for multiple root plugins")
    args = cli.parse_args()
    try:
        if args.command == "workbench":
            from . import workbench
            if args.output.suffix.lower() != ".html":
                cli.error("Choose a new .html output path")
            draft = source(args.draft) if args.draft else None
            write(args.output, workbench.html(inventory(args.deps), draft=draft).encode())
        elif args.command == "revise":
            draft = revise(source(args.input), args.version)
            output = (json.dumps(draft, ensure_ascii=False, indent=2) + "\n").encode()
            write(args.output, output if len(output) <= MAX_BYTES else canonical(draft) + b"\n")
        elif args.command == "diff":
            changes = compare(build(source(args.before)), build(source(args.after)), inventory(args.packages))
            if args.json:
                print(json.dumps(changes, ensure_ascii=False, indent=2))
            else:
                print_changes(changes)
            if args.strict and (changes["direction"] != "upgrade" or
                                any(not row["before"]["ok"] or not row["after"]["ok"] for row in changes["checks"])):
                return 2
        elif args.command == "kit":
            if args.output.suffix.lower() != ".zkit":
                cli.error("Choose an output file ending in .zkit")
            roots = inventory(args.roots, allow_kit=False)
            deps = inventory(args.deps, allow_kit=False)
            overlap = sorted(roots.keys() & deps.keys())
            if overlap:
                raise Invalid("DUPLICATE", overlap[0], "主插件不需要再列为依赖")
            kit = make_kit(list(roots), {**roots, **deps})
            write(args.output, canonical(kit) + b"\n")
            print_kit(kit, False)
        elif args.command == "inspect":
            kit = read_kit(args.input)
            if args.expect is not None and args.expect != kit["sha256"]:
                raise Invalid("INTEGRITY", "--expect", "与另行取得的组合内容摘要不一致")
            print_kit(kit, args.json)
        elif args.command == "extract":
            packet = selected(read_kit(args.input), args.plugin)
            write(args.output, canonical(packet) + b"\n")
        elif args.command == "catalog":
            local = inventory(args.packages)
            api = interfaces(source(args.draft), local) if args.draft else catalog(local)
            if args.json:
                print(json.dumps(api, ensure_ascii=False, indent=2))
            else:
                list_api(api)
        elif args.command == "expose":
            src, deps = source(args.input), inventory(args.deps)
            if args.output is None:
                if any(v is not None for v in (args.entry,args.row,args.name,args.title)):
                    cli.error("Choose a new output path before specifying --entry, --row or --as")
                rows = results(src,deps)
                if args.json:
                    print(json.dumps(rows,ensure_ascii=False,indent=2))
                else:
                    if not rows:
                        print("No result rows in this draft.")
                    for row in rows:
                        label = row["entry"]+" / "+str(row["row"])+" · "+row["label"]
                        if "blocked" in row:
                            print(label,"·",row["blocked"])
                        else:
                            inputs = ", ".join(v["id"]+" "+v["type"] for v in row["inputs"])
                            print(label,"·",row["kind"],"("+inputs+") -> "+row["returns"])
            else:
                if args.json or not args.entry or args.row is None or not args.name:
                    cli.error("Use --entry ID --row N --as NAME for a new draft. Omit --json")
                draft = expose(src,args.entry,args.row,args.name,deps,title=args.title)
                output = (json.dumps(draft,ensure_ascii=False,indent=2)+"\n").encode()
                write(args.output, output if len(output)<=MAX_BYTES else canonical(draft)+b"\n")
                print("Draft only ·",validate(draft)+"#"+args.name,"· original tools unchanged")
        elif args.command == "add":
            src = source(args.input)
            draft = extend(src, args.entry, args.using, inventory(args.deps), title=args.title)
            original, current = src["manifest"], draft["manifest"]
            extra = sorted(set(current["requiredCapabilities"]) - set(original["requiredCapabilities"]))
            payload = (json.dumps(draft, ensure_ascii=False, indent=2) + "\n").encode()
            write(args.output, payload if len(payload) <= MAX_BYTES else canonical(draft) + b"\n")
            print("Draft only ·", args.entry, "·", current["offlinePolicy"])
            print("Additional declared capabilities:", ", ".join(extra) or "none")
            for name in sorted(current["dependencies"].keys() - original["dependencies"].keys()):
                print("Requires", name, "[" + ", ".join(current["dependencies"][name]) + ")")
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
        elif args.command in ("preview", "design") and args.input.suffix.lower() == ".zkit":
            from . import preview, designer
            html = designer.html if args.command == "design" else preview.html
            if args.deps:
                cli.error("Use the exact dependencies inside the .zkit")
            kit = read_kit(args.input)
            packet = selected(kit, args.plugin)
            name = verify(packet)
            deps = {k: v for k, v in kit["packages"].items() if k != name}
            write(args.output, html(packet["source"], deps).encode())
        else:
            if getattr(args, "plugin", None):
                cli.error("--plugin selects a plugin inside a .zkit")
            src = source(args.input)
            packet = build(src)
            print("OK", verify(packet), src["manifest"]["version"], packet["sha256"])
            if args.command == "pack":
                write(args.output, canonical(packet) + b"\n")
            elif args.command in ("preview", "design"):
                from . import preview, designer
                html = designer.html if args.command == "design" else preview.html
                deps = inventory(args.deps, exclude=verify(packet))
                write(args.output, html(src, deps).encode())
    except (Invalid, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
