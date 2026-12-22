"""Combine native and user-defined contributions in a new, independent draft."""
from copy import deepcopy
from .contract import build, require, resolve, validate
from .modules import caps, slug
from .scaffold import catalog, example, next_version


def _owner(source):
    name = validate(source)
    require(source["manifest"]["schemaVersion"] == 2 and not name.startswith("zestlab/"),
            "manifest", "请选择自己维护的模块声明（schemaVersion 2）")
    return name


def interfaces(source, inventory=None):
    """Show the draft's own signatures in place of any previously installed revision."""
    owner = _owner(source)
    inventory = {} if inventory is None else inventory
    installed = catalog(inventory)
    pool = {**inventory, owner:build(source)}
    # Older installed consumers may still require the previous version. Keep
    # them out of this draft's graph. Review them independently with diff.
    closure = resolve([owner], pool)
    local = catalog({name:pool[name] for name in closure})
    entries = {name:info for name,info in installed["entries"].items()
               if info.get("provider") != owner}
    entries.update(local["entries"])
    return {"host":local["host"], "entries":entries, "draft":owner}


def extend(source, entry, using, inventory=None, *, title=None):
    """Append one function, slot or native tool without editing an installed release."""
    options = interfaces(source, inventory)
    owner = options["draft"]
    slug(entry, "entry")
    existing = set(source["provides"]) | set(source["slots"]) | {c["id"] for c in source["contributes"]}
    require(entry not in existing, "entry", "标识已用于其他功能、函数或接口", "DUPLICATE")
    require(len(source["contributes"]) < 12, "entry", "一份声明最多包含 12 项功能", "BUDGET")
    require(type(using) is str and using in options["entries"], "using", "找不到所选入口，请核对依赖", "MISSING")
    info = options["entries"][using]
    draft = deepcopy(source)
    m = draft["manifest"]
    provider = info.get("provider")
    if provider and provider != owner and provider not in m["dependencies"]:
        m["dependencies"][provider] = [info["version"], next_version(info["version"])]
    if info["offline"]:
        m["offlinePolicy"] = "required"
    body, fields = example(info, using)
    name = title if title is not None else info.get("title",entry)
    item = dict(id=entry, port=info["port"], title=name, body=body, fields=fields)
    if info["kind"] == "slot":
        item["via"] = using
    draft["contributes"].append(item)
    m["requiredCapabilities"] = caps(draft)
    pool = {**(inventory or {}), owner:build(draft)}
    pins = resolve([owner],pool)
    if m["offlinePolicy"] == "required":
        for dep in pins:
            require(pool[dep]["source"]["manifest"]["offlinePolicy"] == "required",
                    dep, "该依赖仅限编辑阶段，请将舞台图层放在独立的演出插件中", "OFFLINE")
    return draft
