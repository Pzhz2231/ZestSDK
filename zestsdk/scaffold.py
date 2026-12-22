"""Discover linked extension points and turn a selected signature into editable data."""
from .author import Plugin
from .contract import HOST, ID, build, require, resolve, version
from .modules import Compiler, LIVE, PORTS, tools


def catalog(inventory=None):
    """Describe the native adapters and the public signatures of local packages."""
    inventory = {} if inventory is None else inventory
    pins = resolve(inventory, inventory)
    entries = {}

    def register(name, kind, port, inputs, *, owner=None, **details):
        _, view, grants = PORTS[port]
        row = dict(kind=kind, port=port, view=view, inputs=inputs, grants=list(grants),
                   offline=port in LIVE, **details)
        if owner:
            row.update(provider=owner, version=pins[owner]["version"], sha256=pins[owner]["sha256"])
        entries[name] = row

    for port, (inputs, _, _) in PORTS.items():
        register(port, "native", port, dict(inputs))
    for owner in sorted(pins):
        doc = inventory[owner]["source"]
        for name, fn in sorted(doc.get("provides", {}).items()):
            # Order is explicit, including when a JSON serializer sorts keys.
            register(owner+"#"+name, "function", "home.tool",
                     {arg["id"]:arg["type"] for arg in fn["args"]},
                     owner=owner, order=[arg["id"] for arg in fn["args"]], returns=fn["returns"])
        for name, slot in sorted(doc.get("slots", {}).items()):
            port = slot["port"]
            env = {k:(t, "$"+k) for k,t in PORTS[port][0].items()}
            compiler = Compiler(inventory)
            public = owner+"#"+name
            outputs = {k:compiler.expr(v, env, doc, public+"."+k)[0] for k,v in sorted(slot["outputs"].items())}
            register(public, "slot", port, outputs, owner=owner, title=slot["title"])
    return {"host":HOST, "entries":entries}


def next_version(text):
    parts = list(version(text))
    for i in range(2, -1, -1):
        if parts[i] < 99999:
            parts[i] += 1
            return ".".join(map(str, parts))
        parts[i] = 0
    require(False, "version", "当前版本已到上限，无法生成兼容区间", "VERSION")


def field(name, kind):
    spec = dict(label=name, type=kind)
    if kind == "number":
        return dict(spec, default=1, min=-1000000, max=1000000)
    return dict(spec, default=True if kind == "boolean" else name)


def example(info, target):
    """Select concrete example outputs from the signature, never evaluate its code."""
    kind, view, port = info["kind"], info["view"], info["port"]
    if kind == "function":
        args = info["order"]
        call = ["call", target, *["$field."+k for k in args]]
        return [dict(label=target.split("#")[1], value=call)], {k:field(k,info["inputs"][k]) for k in args}
    prefix = "$slot." if kind == "slot" else "$"
    inputs = {k:prefix+k for k in info["inputs"]}
    fields = {}
    if view == "panel":
        if not inputs:
            fields["minutes"] = dict(label="Minutes", type="number", default=2, min=1, max=1440)
            return [dict(label="Seconds", value=["*", "$field.minutes", 60])], fields
        return [dict(label=k, value=v) for k,v in list(inputs.items())[:12]], fields
    if view == "text":
        return dict(line=["concat", next(iter(inputs.values()))]), fields
    if view == "sequence":
        return [dict(title="Cue 1", cue="GO", slots=[dict(kind="audio", durationMs=3000)])], fields
    if view == "edit":
        fields["gain"] = dict(label="Gain (%)", type="number", default=80, min=0, max=200)
        return dict(gain="$field.gain"), fields
    if port == "vote.layer":
        # Each option has a separate 200 by 72 drawing surface.
        text = (["concat", "$letter", "   ", "$count"] if kind == "native"
                else ["concat", next(iter(inputs.values()))])
        return [dict(shape="rect", x=3, y=4, width=194, height=64, radius=12, color="#11253F"),
                dict(shape="text", x=100, y=36, align="center", width=172,
                     color="#CAFAEF", size=32, value=text)], fields
    sample = "$elapsed" if kind == "native" else next(iter(inputs.values()))
    return [dict(shape="text", x=48, y=80, width=640, size=32, value=["concat",sample],
                 color="#CAFAEF")], fields


def scaffold(plugin_id, using="home.tool", inventory=None):
    """Make an editable, private v2 source for one adapter, function or named slot."""
    inventory = {} if inventory is None else inventory
    require(isinstance(plugin_id, str) and ID.fullmatch(plugin_id) and not plugin_id.startswith("zestlab/"),
            "id", "使用自己的 publisher/plugin 标识，zestlab 保留给内置示例")
    require(plugin_id not in inventory, "id", "请给新插件选择独立的标识", "DUPLICATE")
    entries = catalog(inventory)["entries"]
    require(isinstance(using, str) and using in entries, "using", "找不到所选入口，请先核对已提供的包", "MISSING")
    item = entries[using]
    title = plugin_id.split("/")[1]
    draft = Plugin(plugin_id, "0.1.0", title, "Uses "+using, offline=item["offline"])
    if "provider" in item:
        draft.requires(item["provider"], item["version"], next_version(item["version"]))
    body, fields = example(item, using)
    draft.add("main", item["port"], title, body, fields=fields,
              via=using if item["kind"] == "slot" else None)
    src = draft.source()
    tools(plugin_id, {**inventory, plugin_id:build(src)})
    return src
