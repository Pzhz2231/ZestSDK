"""Compare two verified declarations and recompile a supplied local consumer graph."""
from copy import deepcopy
from .contract import Invalid, build, canonical, resolve, validate, verify, version


def revise(source, number):
    """Return a new source. Intentionally never republish or edit the previous object."""
    validate(source)
    manifest = source["manifest"]
    if manifest["publisherId"] == "zestlab":
        raise Invalid("RESERVED", "publisherId", "请用 init 派生内置示例，选择自己的作者和插件标识")
    if version(number) <= version(manifest["version"]):
        raise Invalid("VERSION", "version", "新草稿需要高于原版本的版本号")
    draft = deepcopy(source)
    draft["manifest"]["version"] = number
    build(draft)
    return draft


def _snapshot(source):
    # Stable IDs capture renames and order separately. Compare expression trees as
    # canonical JSON so that e.g. boolean true and numeric 1 stay distinguishable.
    m = source["manifest"]
    out = {}
    for key in ("schemaVersion", "extensionPoint", "hostApiRange", "offlinePolicy", "license", "name", "summary"):
        if key in m:
            out["manifest", key] = m[key]
    for key in m["requiredCapabilities"]:
        out["capability", key] = True
    for name, bounds in m["dependencies"].items():
        out["dependency", name] = bounds
    if "recipe" in source:
        for name, setting in source["recipe"].items():
            out["recipe", name] = setting
    for key, fn in source.get("provides", {}).items():
        out["function", key] = dict(args=fn["args"], returns=fn["returns"])
        out["formula", key] = fn["body"]
    for key, slot in source.get("slots", {}).items():
        out["slot", key] = dict(port=slot["port"], outputs=slot["outputs"])
        out["title", key] = slot["title"]
    entries = source.get("contributes", [])
    if entries:
        out["order", "contributes"] = [it["id"] for it in entries]
    for entry in entries:
        key = entry["id"]
        out["entry", key] = dict(port=entry["port"], via=entry.get("via"))
        out["title", key] = entry["title"]
        out["body", key] = entry["body"]
        for name, definition in entry["fields"].items():
            out["field", key+"."+name] = definition
    return out


def _check(name, packets):
    try:
        resolve([name], packets)
        return dict(ok=True)
    except Invalid as err:
        return dict(ok=False, code=err.code, field=err.field, reason=err.reason)


def compare(before, after, inventory=None):
    """Review a proposed replacement with exact packages. Never alters the inventory."""
    key = verify(before)
    if verify(after) != key:
        raise Invalid("ID", "manifest", "请选择同一发布者和插件标识的两个版本")
    old = before["source"]["manifest"]["version"]
    new = after["source"]["manifest"]["version"]
    direction = ("identical" if before["sha256"] == after["sha256"] else
                 "conflict" if old == new else "upgrade" if version(new) > version(old) else "rollback")
    existing = dict({} if inventory is None else inventory)
    for name, package in existing.items():
        if verify(package) != name:
            raise Invalid("ID", name, "依赖标识不一致")
    if key in existing and existing[key]["sha256"] != before["sha256"]:
        raise Invalid("DUPLICATE", key, "对照范围内已有不同的基准版本")
    existing[key] = before
    candidate = {**existing, key: after}
    # Include only callers affected by this replacement, including transitive ones.
    involved = {key}
    while True:
        more = {name for name, packet in existing.items() if name not in involved
                and involved.intersection(packet["source"]["manifest"]["dependencies"])}
        if not more:
            break
        involved.update(more)
    checks = [dict(id=name, before=_check(name, existing), after=_check(name, candidate))
              for name in [key, *sorted(involved - {key})]]
    left, right = (_snapshot(x["source"]) for x in (before, after))
    changes = []
    for item in sorted(left.keys() | right.keys()):
        if item in left and item in right and canonical(left[item]) == canonical(right[item]):
            continue
        kind, name = item
        changes.append(dict(area=kind, key=name,
                            action="added" if item not in left else "removed" if item not in right else "changed",
                            before=left.get(item), after=right.get(item)))
    return dict(id=key, direction=direction, before=old, after=new,
                oldDigest=before["sha256"], newDigest=after["sha256"],
                changes=changes, checks=checks)
