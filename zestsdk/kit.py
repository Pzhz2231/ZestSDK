"""A portable set of existing .zplug declarations. No paths, scripts, grants or project data."""
from .contract import (ID, MAX_BYTES, _decode, canonical, digest, fields,
                       require, resolve)

KIT_FORMAT = "zest.plugin-kit/1"
MAX_KIT_BYTES = 1_000_000


def plan(roots, packages):
    """Check the exact closure, including version ranges, linkage, and redistribution flags."""
    require(type(roots) is list and 0 < len(roots) <= 64 and
            all(type(k) is str and ID.fullmatch(k) for k in roots), "roots", "请指定主插件")
    require(len(roots) == len(set(roots)), "roots", "主插件标识重复", "DUPLICATE")
    require(type(packages) is dict and 0 < len(packages) <= 64, "packages", "需要 1 至 64 个插件")
    pins = resolve(roots, packages)
    require(set(packages) == set(pins), "packages", "请移除未被引用的文件，或将其明确列为主插件", "UNUSED")
    for name in pins:
        packet = packages[name]
        require(len(canonical(packet)) <= MAX_BYTES, name, "单件包体超限", "BUDGET")
        require(packet["source"]["manifest"]["license"] != "LicenseRef-Private",
                name, "仅供私用，不能打入交接包", "PRIVATE")
    return pins


def make_kit(roots, packages):
    """Assemble a deterministic kit from explicit root IDs and a closed inventory."""
    plan(roots, packages)
    content = dict(format=KIT_FORMAT, roots=sorted(roots), packages=packages)
    result = dict(**content, sha256=digest(content))
    require(len(canonical(result)) + 1 <= MAX_KIT_BYTES, "packages", "组合包过大，请按用途分开交接", "BUDGET")
    return result


def parse_kit(raw):
    """Read and independently resolve a kit. The checksum is not an author signature."""
    item = _decode(raw, MAX_KIT_BYTES)
    fields(item, "format roots packages sha256", "$")
    require(item["format"] == KIT_FORMAT, "format", "需要 " + KIT_FORMAT)
    checked = make_kit(item["roots"], item["packages"])
    require(item["roots"] == checked["roots"] and item["sha256"] == checked["sha256"],
            "sha256", "插件组合与摘要不符，请核对原文件", "INTEGRITY")
    return checked


def report(kit):
    """Describe a checked kit in dependency-first order, without copying the source."""
    roots, packages = kit["roots"], kit["packages"]
    pins = plan(roots, packages)
    entries = []
    for name, pin in pins.items():
        m = packages[name]["source"]["manifest"]
        entries.append(dict(id=name, name=m["name"], root=name in roots, license=m["license"],
                            dependencies=m["dependencies"], **pin))
    return dict(sha256=kit["sha256"], roots=roots, entries=entries)
