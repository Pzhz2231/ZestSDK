"""Produce an offline source editor from a validated declaration, never plugin code."""
from importlib.resources import files

from .contract import build, canonical, key, Invalid
from .modules import tools


def html(source, dependencies=None):
    package = build(source)
    name = key(source["manifest"])
    if source["manifest"]["publisherId"] == "zestlab":
        raise Invalid("RESERVED", "manifest.publisherId", "请先用 init 创建个人副本")
    if source["manifest"].get("extensionPoint") == "audience.page":
        raise Invalid("FORMAT", "manifest.extensionPoint", "请编辑观众页 JSON，再用 preview 查看效果")
    linked = tools(name, {**(dependencies or {}), name: package})
    return _page({"source": source, "tools": linked})


def _page(payload, *, workshop=False):
    """Embed only reviewed SDK UI files. The input is serialized as data."""
    data = canonical(payload).decode()
    for char in "<>&":
        data = data.replace(char, "\\u%04x" % ord(char))
    assets = files(__package__)

    def module(file):
        text = assets.joinpath(file).read_text("utf-8")
        return "\n".join(line for line in text.splitlines() if not line.startswith("import "))

    js = "\n".join(module(x) for x in ("render.js", "surface.js", "designer.js"))
    css = assets.joinpath("designer.css").read_text("utf-8")
    title = "插件设计器"
    launch = 'design(document.querySelector("main"),data.source,data.tools)'
    if workshop:
        title = "离线开发工作台"
        js += "\n" + module("workbench.js")
        css += "\n" + assets.joinpath("workbench.css").read_text("utf-8")
        launch = 'workbench(document.querySelector("main"),data)'
    return """<!doctype html><html lang="zh-CN">
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>ZestSDK · """ + title + """</title>
<style>body{margin:0;background:#101116}body>main{height:100dvh}""" + css + """</style>
<main></main><script type="module">
""" + js + """
const data=JSON.parse(""" + canonical(data).decode() + """)
""" + launch + """
</script></html>"""
