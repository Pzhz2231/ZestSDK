"""Versioned data contract for a single Zest plugin. Python standard library only."""

import hashlib
import json
import re
import unicodedata

HOST = "1.1.0"
FORMAT = "zest.plugin/1"
MAX_BYTES = 65536
POINTS = {
    "audience.page": ("edit-only", ["audience.page.propose"]),
    "score.arrangement": ("edit-only", ["arrangement.propose"]),
    "interaction.aggregate": ("required", ["aggregate.read", "visual.propose"]),
    "visual.caption": ("required", ["caption.read", "layout.propose"]),
    "agent.dependencies": ("edit-only", ["dependency.status.read"]),
}
CHECKS = ("missing", "silent", "empty", "unattended", "long")
LICENCES = ("Apache-2.0", "MIT", "BSD-3-Clause", "CC0-1.0", "LicenseRef-Private")
SLUG = r"[a-z][a-z0-9-]{0,31}"
ID = re.compile(SLUG + "/" + SLUG)
SEMVER = re.compile(r"(?:0|[1-9][0-9]{0,4})(?:\.(?:0|[1-9][0-9]{0,4})){2}")
SHA = re.compile("[0-9a-f]{64}")


class Invalid(ValueError):
    def __init__(self, code, field, reason):
        self.code = code
        self.field = field
        self.reason = reason
        super().__init__(f"{code}  {field} · {reason}")


def require(ok, field, message, code="FORMAT"):
    if not ok:
        raise Invalid(code, field, message)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def parse(raw):
    """Decode bounded UTF-8 JSON. Reject duplicate keys and non-integer numbers."""
    return _decode(raw, MAX_BYTES)


def _decode(raw, limit):
    def pairs(items):
        obj = dict(items)
        require(len(obj) == len(items), "$", "字段重复")
        return obj

    def bad_number(_):
        raise Invalid("FORMAT", "$", "只接受整数")

    try:
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        require(isinstance(raw, bytes) and 0 < len(raw) <= limit, "$",
                f"文件须为 1 至 {limit} 字节", "BUDGET")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                          parse_constant=bad_number, parse_float=bad_number)
    except Invalid:
        raise
    except (ValueError, RecursionError) as exc:
        raise Invalid("FORMAT", "$", "请检查 UTF-8 编码和 JSON 格式") from exc


def fields(obj, keys, path):
    require(type(obj) is dict, path, "需要对象")
    missing = sorted(set(keys.split()) - set(obj))
    if missing:
        raise Invalid("FORMAT", path + "." + missing[0], "缺少字段")
    require(set(obj) == set(keys.split()), path, "有未定义的字段")


def string(value, limit, path):
    require(type(value) is str and 0 < len(value) <= limit and value.strip() == value
            and not any(unicodedata.category(c) in ("Cc", "Cs", "Cf", "Zl", "Zp")
                        for c in value), path, f"请填 1 至 {limit} 个可见字符，不含首尾空格")


def integer(value, low, high, path):
    require(type(value) is int and low <= value <= high, path, f"请输入 {low} 至 {high} 的整数")


def version(value, path="version"):
    require(isinstance(value, str) and SEMVER.fullmatch(value), path, "需要 x.y.z 版本号")
    return tuple(map(int, value.split(".")))


def interval(value, path):
    require(type(value) is list and len(value) == 2, path, "需要含下限、不含上限的版本区间")
    lo, hi = (version(x, path) for x in value)
    require(lo < hi, path, "版本下限须低于上限")
    return lo, hi


def accepts(value, bounds):
    lo, hi = interval(bounds, "range")
    return lo <= version(value) < hi


def key(manifest):
    return manifest["publisherId"] + "/" + manifest["pluginId"]


def recipe(point, body):
    def color(v, path):
        require(isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v),
                path, "使用六位十六进制颜色")

    def choices(v, options, path):
        require(v in options, path, "可选 " + " / ".join(options))

    if point == "audience.page":
        from .audience import audience_page
        fields(body, "page", "recipe")
        audience_page(body["page"], "recipe.page")
    elif point == "visual.caption":
        fields(body, "style position size ink accent backdrop", "recipe")
        choices(body["style"], ("ribbon", "frame", "line"), "recipe.style")
        choices(body["position"], ("top", "middle", "bottom"), "recipe.position")
        integer(body["size"], 22, 68, "recipe.size")
        for name in ("ink", "accent", "backdrop"):
            color(body[name], "recipe." + name)
    elif point == "interaction.aggregate":
        fields(body, "style colors showValues", "recipe")
        choices(body["style"], ("bars", "dots", "rings"), "recipe.style")
        require(type(body["colors"]) is list and 2 <= len(body["colors"]) <= 12,
                "recipe.colors", "请指定 2 至 12 种颜色")
        for i, v in enumerate(body["colors"]):
            color(v, f"recipe.colors[{i}]")
        require(type(body["showValues"]) is bool, "recipe.showValues", "需要布尔值")
    elif point == "agent.dependencies":
        fields(body, "rules", "recipe")
        require(type(body["rules"]) is list and 1 <= len(body["rules"]) <= 12,
                "recipe.rules", "需要 1 至 12 条检查")
        for i, rule in enumerate(body["rules"]):
            path = f"recipe.rules[{i}]"
            fields(rule, "metric atLeast label", path)
            choices(rule["metric"], CHECKS, path + ".metric")
            integer(rule["atLeast"], 1, 86400, path + ".atLeast")
            string(rule["label"], 54, path + ".label")
    else:
        fields(body, "scenes", "recipe")
        require(type(body["scenes"]) is list and 1 <= len(body["scenes"]) <= 12,
                "recipe.scenes", "需要 1 至 12 场")
        for i, item in enumerate(body["scenes"]):
            path = f"recipe.scenes[{i}]"
            fields(item, "title cue slots", path)
            for field in ("title", "cue"):
                string(item[field], 54, path + "." + field)
                require(not set(item[field]).intersection("/\\"), path + "." + field, "请避免斜杠")
            require(type(item["slots"]) is list and len(item["slots"]) <= 6,
                    path + ".slots", "每场最多 6 条待补轨")
            for j, slot in enumerate(item["slots"]):
                sub = f"{path}.slots[{j}]"
                fields(slot, "kind durationMs", sub)
                choices(slot["kind"], ("image", "video", "audio"), sub + ".kind")
                integer(slot["durationMs"], 1, 86400000, sub + ".durationMs")


def validate(src, host=HOST):
    """Validate a source document and return its publisher-qualified ID."""
    if type(src) is dict and type(src.get("manifest")) is dict and src["manifest"].get("schemaVersion")==2:
        from .modules import compile_module
        try:
            compile_module(src, host=host)
        except UnicodeError as exc:
            raise Invalid("FORMAT","$","无效字符") from exc
        return key(src["manifest"])
    fields(src, "manifest recipe", "$")
    m = src["manifest"]
    fields(m, "schemaVersion publisherId pluginId version name summary extensionPoint "
           "requiredCapabilities hostApiRange dependencies offlinePolicy license", "manifest")
    require(type(m["schemaVersion"]) is int and m["schemaVersion"] == 1,
            "manifest.schemaVersion", "需要版本 1")
    for field in ("pluginId", "publisherId"):
        require(type(m[field]) is str and re.fullmatch(SLUG, m[field]),
                "manifest." + field, "以小写字母开头，最多 32 位，可使用数字与连字符")
    version(m["version"], "manifest.version")
    lo, hi = interval(m["hostApiRange"], "manifest.hostApiRange")
    require(lo <= version(host) < hi, "manifest.hostApiRange", "不支持当前宿主 " + host, "HOST")
    string(m["name"], 44, "manifest.name")
    string(m["summary"], 160, "manifest.summary")
    require(m["license"] in LICENCES, "manifest.license", "未支持的许可标识")
    point = m["extensionPoint"]
    require(isinstance(point, str) and point in POINTS, "manifest.extensionPoint", "未知扩展点")
    mode, caps = POINTS[point]
    require(m["offlinePolicy"] == mode, "manifest.offlinePolicy", "该扩展点要求 " + mode)
    grants = m["requiredCapabilities"]
    require(type(grants) is list and all(type(g) is str for g in grants)
            and sorted(grants) == sorted(caps), "manifest.requiredCapabilities",
            "该扩展点仅接受 " + ", ".join(caps), "GRANT")
    deps = m["dependencies"]
    require(type(deps) is dict and len(deps) <= 12, "manifest.dependencies", "最多 12 项依赖")
    for name, bounds in deps.items():
        require(isinstance(name, str) and ID.fullmatch(name) and name != key(m),
                "manifest.dependencies", "请使用其他插件的 publisher/plugin 标识")
        interval(bounds, "manifest.dependencies." + name)
    if point == "audience.page":
        from .audience import text
        require(not deps, "manifest.dependencies", "观众页必须是独立插件")
        text(m["name"], 44, "manifest.name")
        text(m["summary"], 160, "manifest.summary")
    recipe(point, src["recipe"])
    try:
        require(len(canonical(src)) <= MAX_BYTES - 192, "$", "包体超限", "BUDGET")
    except UnicodeError as exc:
        raise Invalid("FORMAT", "$", "无效字符") from exc
    return key(m)


def build(source, host=HOST):
    validate(source, host)
    return {"format": FORMAT, "source": source, "sha256": digest(source)}


def verify(package, host=HOST):
    fields(package, "format source sha256", "$")
    require(package["format"] == FORMAT, "format", "需要 " + FORMAT)
    src = package["source"]
    name = validate(src, host)
    require(package["sha256"] == digest(src), "sha256", "内容与摘要不符，请重新打包", "INTEGRITY")
    return name


def resolve(roots, inventory, host=HOST):
    """Resolve exact installed versions. Never choose a replacement or fetch a dependency."""
    result, active = {}, set()

    def walk(name, bounds, trail):
        path = " → ".join([*trail, name])
        require(name not in active, path, "依赖成环", "CYCLE")
        require(len(trail) < 12, path, "依赖层级过深", "BUDGET")
        require(name in inventory, path, "缺少已启用的依赖", "MISSING")
        pkg = inventory[name]
        require(verify(pkg, host) == name, path, "依赖标识不符", "INTEGRITY")
        m = pkg["source"]["manifest"]
        if bounds:
            require(accepts(m["version"], bounds), path, "需要 [" + ", ".join(bounds)
                    + ")，当前为 " + m["version"], "VERSION")
        if name in result:
            return
        require(len(result) + len(active) < 64, path, "依赖图过大", "BUDGET")
        active.add(name)
        for dep, interval_ in sorted(m["dependencies"].items()):
            walk(dep, interval_, [*trail, name])
        active.remove(name)
        if m["schemaVersion"] == 2:
            from .modules import compile_module
            compile_module(pkg["source"], inventory, host)
        result[name] = {"version": m["version"], "sha256": pkg["sha256"],
                        "grants": sorted(m["requiredCapabilities"])}

    for root in sorted(set(roots)):
        walk(root, None, [])
    return result
