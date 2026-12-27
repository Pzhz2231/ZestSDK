"""Validate the declarative audience.page recipe. No script, asset or network hooks."""
import re
import unicodedata

from .contract import fields, integer, require

_RGB = re.compile(r"#[0-9A-Fa-f]{6}")
_MARKUP = re.compile(r"<\s*/?\s*[a-z][^>]*>|(?:java|vb)script\s*:", re.I)
_BIDI = {"LRE", "RLE", "LRO", "RLO", "PDF", "LRI", "RLI", "FSI", "PDI"}
_STAGE = {"silk", "stars", "signal", "ink", "grid", "frame", "halo", "rays"}


def text(value, limit, path):
    require(type(value) is str and 1 <= len(value) <= limit and value.strip() == value,
            path, f"请填 1 至 {limit} 字的单行文字")
    require(any(unicodedata.category(ch)[0] not in "CZ" for ch in value)
            and all(unicodedata.category(ch) not in {"Cc", "Cs", "Zp", "Zl"}
                    and unicodedata.bidirectional(ch) not in _BIDI for ch in value)
            and not _MARKUP.search(value), path, "需要可见的单行纯文本")


def _color(value, path):
    require(type(value) is str and _RGB.fullmatch(value), path, "颜色格式应为 #RRGGBB")


def _choice(value, options, path):
    require(type(value) is str and value in options.split(), path, "可选 " + options)


def _light(rgb):
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(byte / 255) for byte in bytes.fromhex(rgb[1:]))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _design(obj, path):
    has_stage = type(obj) is dict and "stage" in obj
    fields(obj, "height button effect layers" + (" stage" if has_stage else ""), path)
    integer(obj["height"], 140, 360, path + ".height")
    _choice(obj["button"], "soft pill square", path + ".button")
    _choice(obj["effect"], "none stars waves orbit snow", path + ".effect")
    if has_stage:
        stage, field = obj["stage"], path + ".stage"
        fields(stage, "styles color motion strength", field)
        styles = stage["styles"]
        require(type(styles) is list and 1 <= len(styles) <= 3
                and all(type(s) is str and s in _STAGE for s in styles)
                and len(styles) == len(set(styles)), field + ".styles", "需要 1 至 3 种不同背景")
        _choice(stage["motion"], "still soft", field + ".motion")
        _color(stage["color"], field + ".color")
        integer(stage["strength"], 10, 100, field + ".strength")
    layers = obj["layers"]
    require(type(layers) is list and len(layers) <= 16, path + ".layers", "最多 16 层")
    for i, layer in enumerate(layers):
        field = f"{path}.layers[{i}]"
        fields(layer, "kind text x y w h angle size color opacity phase font", field)
        for key, names in (("kind", "text rect line star disc ring"), ("phase", "all wait open result end"),
                           ("font", "sans serif mono")):
            _choice(layer[key], names, field + "." + key)
        if layer["text"] != "":
            text(layer["text"], 60, field + ".text")
        _color(layer["color"], field + ".color")
        for key, low, high in [("x", 0, 330), ("y", 0, 360), ("w", 1, 330), ("h", 1, 360),
                               ("angle", -180, 180), ("size", 10, 80), ("opacity", 0, 100)]:
            integer(layer[key], low, high, field + "." + key)


def _widgets(rows, path):
    require(type(rows) is list and len(rows) <= 4, path, "最多 4 个挂件")
    for i, widget in enumerate(rows):
        field = f"{path}[{i}]"
        fields(widget, "kind phase title items color", field)
        _choice(widget["kind"], "fortune scratch memory beat lantern stamp", field + ".kind")
        _choice(widget["phase"], "wait result end", field + ".phase")
        text(widget["title"], 25, field + ".title")
        _color(widget["color"], field + ".color")
        items = widget["items"]
        require(type(items) is list and 1 <= len(items) <= 8, field + ".items", "需要 1 至 8 条内容")
        for j, value in enumerate(items):
            text(value, 28, f"{field}.items[{j}]")


def audience_page(page, path="audiencePage"):
    require(type(page) is dict, path, "需要观众页对象")
    keys = "title welcome farewell poster background accent ink font motion layout"
    fields(page, keys + "".join(" " + name for name in ("design", "widgets") if name in page), path)
    for name, limit in (("title", 60), ("welcome", 100), ("farewell", 100)):
        text(page[name], limit, path + "." + name)
    for name, options in (("poster", "tide train orbit mist gate radio dawn pulse"),
                          ("layout", "left center"), ("motion", "soft still"), ("font", "sans serif mono")):
        _choice(page[name], options, path + "." + name)
    for name in ("background", "accent", "ink"):
        _color(page[name], path + "." + name)
    for name in ("accent", "ink"):
        low, high = sorted((_light(page["background"]), _light(page[name])))
        require((high + 0.05) / (low + 0.05) >= 4.5, path + "." + name, "与背景的对比度须达到 4.5")
    if "design" in page:
        _design(page["design"], path + ".design")
    if "widgets" in page:
        _widgets(page["widgets"], path + ".widgets")
