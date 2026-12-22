"""Prepare offline, editable starters from the actual local SDK catalog."""
from . import __version__
from .author import Plugin
from .contract import canonical, require, resolve
from .designer import _page
from .modules import Compiler
from .scaffold import catalog, example, next_version


def prepare(inventory=None):
    """Keep linked sample output separate from the calls in a developer's draft."""
    inventory = {} if inventory is None else inventory
    info = catalog(inventory)
    rows = []
    total = 0
    runtime = {}
    # This identifier exists only while compiling the example caller.
    cursor = 0
    while f"sample/start-{cursor}" in inventory:
        cursor += 1
    owner_id = f"sample/start-{cursor}"
    for key, meta in info["entries"].items():
        owner = meta.get("provider")
        title = meta.get("title",key.split("#")[-1])
        draft = Plugin(owner_id, "0.1.0", "Draft", "New tool", offline=meta["offline"])
        if owner:
            draft.requires(owner,meta["version"],next_version(meta["version"]))
            if owner not in runtime:
                runtime[owner] = all(inventory[n]["source"]["manifest"]["offlinePolicy"] == "required"
                                     for n in resolve([owner],inventory))
        body, fields = example(meta,key)
        draft.add("main",meta["port"],title,body,fields=fields,via=key if meta["kind"]=="slot" else None)
        source = draft.source()
        entry = source["contributes"][0]
        compiler = Compiler(inventory)
        start = compiler.remaining
        linked = compiler.surface(entry,source)
        row = dict(key=key,kind=meta["kind"],entry=entry,tool=linked,grants=meta["grants"],
                   live=meta["offline"],dependencies=source["manifest"]["dependencies"],
                   cost=start-compiler.remaining,compatible=not owner or runtime[owner])
        total += len(canonical(row))
        require(total<=4*1024*1024, "interfaces", "接口预览过大，请分开选择提供者", "BUDGET")
        rows.append(row)
    return dict(version=__version__, host=info["host"], inventory=sorted(inventory),rows=rows)


def html(inventory=None):
    return _page(prepare(inventory),workshop=True)
