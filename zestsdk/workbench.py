"""Prepare offline, editable starters and existing drafts from the local catalog."""
from copy import deepcopy

from . import __version__
from .author import Plugin
from .contract import build, canonical, key, require, resolve, verify
from .designer import _page
from .modules import Compiler, _compile_with_cost
from .scaffold import catalog, example, next_version


def prepare(inventory=None, *, draft=None):
    """Keep linked sample output separate from the calls in a developer's draft."""
    pool = dict(inventory or {})
    owner = None
    if draft is not None:
        package = build(draft)
        owner = key(draft["manifest"])
        require(draft["manifest"]["schemaVersion"] == 2 and not owner.startswith("zestlab/"),
                "manifest", "请提供自己的版本 2 模块。旧模板请用 design 编辑。")
        if owner in pool:
            require(verify(pool[owner]) == owner and pool[owner]["sha256"] == package["sha256"],
                    owner, "请仅提供依赖文件，组合中有同标识的另一份声明", "DUPLICATE")
        pool[owner] = package
    info = catalog(pool)
    rows = []
    data = dict(version=__version__, host=info["host"], inventory=sorted(pool), rows=rows)
    supported = {}
    closures = {}

    def closure(provider):
        if provider not in closures:
            closures[provider] = resolve([provider], pool)
        return closures[provider]

    def compatible(provider):
        if provider not in supported:
            supported[provider] = all(
                pool[n]["source"]["manifest"]["offlinePolicy"] == "required"
                for n in closure(provider)
            )
        return supported[provider]

    original_ranges = {}
    if owner:
        original_ranges = draft["manifest"]["dependencies"]
        blocked = [n for n in original_ranges if not compatible(n)]
        require(not blocked or draft["manifest"]["offlinePolicy"] != "required",
                owner, "演出声明包含仅供编辑的依赖 " + ", ".join(blocked), "OFFLINE")
        linked, cost = _compile_with_cost(draft, pool)
        data["base"] = dict(source=deepcopy(draft), tools=linked, key=owner, cost=cost, blocked=blocked)
    total = len(canonical(data))
    # Synthetic callers never become part of the downloaded declaration.
    cursor = 0
    while f"sample/start-{cursor}" in pool:
        cursor += 1
    caller = f"sample/start-{cursor}"
    for name, meta in info["entries"].items():
        provider = meta.get("provider")
        own = bool(owner and owner == provider)
        title = meta.get("title", name.split("#")[-1])
        body, fields = example(meta, name)
        via = name if meta["kind"] == "slot" else None
        deps = {}
        if own:
            # A self-reference is resolved against the draft. Never create a self-dependency.
            source = draft
            entry = dict(id="main", port=meta["port"], title=title, body=body, fields=fields)
            if via:
                entry["via"] = via
        else:
            starter = Plugin(caller, "0.1.0", "Draft", "New tool", offline=meta["offline"])
            if provider:
                bounds = original_ranges.get(provider) or [meta["version"], next_version(meta["version"])]
                starter.requires(provider, *bounds)
            starter.add("main", meta["port"], title, body, fields=fields, via=via)
            source = starter.source()
            entry = source["contributes"][0]
            deps = source["manifest"]["dependencies"]
        compiler = Compiler(pool)
        start = compiler.remaining
        linked = compiler.surface(entry, source)
        row = dict(key=name, kind=meta["kind"], entry=entry, tool=linked, grants=meta["grants"],
                   live=meta["offline"], dependencies=deps, cost=start-compiler.remaining,
                   compatible=not provider or own or compatible(provider))
        if provider:
            row["version"] = meta["version"]
        if own:
            row["own"] = True
        elif provider and owner and owner in closure(provider):
            row["cycle"] = True
        total += len(canonical(row))
        require(total <= 4*1024*1024, "interfaces", "接口预览过大，请分开选择提供者", "BUDGET")
        rows.append(row)
    return data


def html(inventory=None, *, draft=None):
    return _page(prepare(inventory, draft=draft), workshop=True)
