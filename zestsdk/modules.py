"""Data-only modules. Link exported functions and author-defined slots at review time."""
import re
import unicodedata
from .contract import (HOST, ID, LICENCES, SLUG, MAX_BYTES, canonical, fields, key, string,
                       require, interval, integer, version)

# Native adapters expose a minimal scalar snapshot. Third-party slots select and
# transform those values. Neither side can introduce an additional host authority.
S = "string"
N = "number"
B = "boolean"
SCENE = dict(missing=N, silent=N, empty=N, unattended=N, long=N, clips=N, tracks=N, controls=N,
             votes=N, position=N, visual=N, music=N, sfx=N)
PORTS = {
    "home.tool": ({}, "panel", ["panel.show"]),
    "studio.panel": (SCENE, "panel", ["scene.metrics.read", "panel.show"]),
    "studio.insert": ({}, "sequence", ["arrangement.propose"]),
    "studio.timeline": (dict(start=N, length=N, gain=N, kind=S), "edit",
                        ["clip.metrics.read", "clip.propose"]),
    "project.export": (dict(SCENE, title=S), "text", ["score.summary.read", "text.propose"]),
    "rehearsal.check": (SCENE, "panel", ["scene.metrics.read", "check.propose"]),
    "program.layer": (dict(elapsed=N, duration=N, progress=N), "canvas", ["clock.read", "layout.propose"]),
    "vote.layer": (dict(letter=S, count=N, total=N, share=N, index=N, options=N),
                   "canvas", ["aggregate.read", "visual.propose"]),
}
LIVE = {"program.layer", "vote.layer"}
ALL = (N, S, B)
OPERATORS = {
    **{op: (N, N, N) for op in ("+", "-", "*", "/", "%", "min", "max")},
    **{op: (N, N) for op in ("round", "floor", "ceil", "abs")},
    **{op: (B, N, N) for op in (">", "<", ">=", "<=")},
    "not": (B, B), "and": (B, B, B), "or": (B, B, B),
}
ITEMS = {
    "rect": dict(x=N, y=N, width=N, height=N, color=S),
    "line": dict(x=N, y=N, x2=N, y2=N, stroke=N, color=S),
    "circle": dict(x=N, y=N, radius=N, color=S),
    "ring": dict(x=N, y=N, radius=N, stroke=N, fraction=N, color=S),
    "text": dict(x=N, y=N, width=N, size=N, value=S, color=S),
}
IDS = re.compile(SLUG)
RESERVED = {"constructor", "prototype", "toString", "valueOf", "hasOwnProperty"}
UNKNOWN = "unresolved"


def slug(value, path):
    require(isinstance(value, str) and IDS.fullmatch(value) and value not in RESERVED,
            path, "请使用小写标识，最多 32 位")


def caps(source):
    grants = set()
    for item in [*source["slots"].values(), *source["contributes"]]:
        if type(item) is dict and type(item.get("port")) is str and item["port"] in PORTS:
            grants.update(PORTS[item["port"]][2])
    return sorted(grants)


def right(value, kind, path):
    if kind == N:
        integer(value, -1000000, 1000000, path)
    elif kind == S:
        string(value, 120, path)
    else:
        require(type(value) is bool, path, "需要布尔值")


def params(defs, values=None):
    require(type(defs) is dict and len(defs) <= 16, "fields", "最多 16 个参数")
    if values is not None:
        require(type(values) is dict and set(values) == set(defs), "fields", "需要逐项确认设置")
    types = {}
    for k, row in defs.items():
        path = "fields." + k
        slug(k, path)
        require(type(row) is dict and row.get("type") in ALL, path, "参数类型无效")
        t = row["type"]
        fields(row, "label type default" + (" min max" if t == N else ""), path)
        string(row["label"], 44, path)
        if t == N:
            right(row["min"], t, path)
            right(row["max"], t, path)
        for value in (row["default"], values[k] if values is not None else row["default"]):
            right(value, t, path)
            if t == N:
                require(row["min"] <= value <= row["max"], path, "参数超出上下限")
        types["field." + k] = (t, "$field." + k)
    return types


def fit(t, expected, path):
    require(t == UNKNOWN or t == expected, path, "需要 " + expected + "，得到 " + t, "TYPE")


def target(name, src, catalog, group, path):
    require(type(name) is str and name.count("#")==1, path, "使用 publisher/plugin#id")
    provider, label = name.split("#")
    slug(label, path)
    m = src["manifest"]
    require(provider == key(m) or provider in m["dependencies"], path, "需声明依赖 " + provider, "MISSING")
    body = src if provider == key(m) else catalog[provider]["source"] if catalog and provider in catalog else None
    if body is None and catalog is None:
        return None, None
    require(body is not None and label in body.get(group, {}), path, "未提供 " + name, "MISSING")
    return body, body[group][label]


class Compiler:
    """Resolve typed, acyclic expressions into a bounded, call-free render plan."""
    def __init__(self, catalog):
        self.catalog = catalog
        self.remaining = 4096
        self.stack = []

    def expr(self, raw, env, src, p, depth=0):
        self.remaining -= 1
        require(self.remaining >= 0 and depth <= 24, p, "表达式超过预算", "BUDGET")
        if type(raw) is str:
            if raw.startswith("$"):
                k = raw[1:]
                if k not in env and self.catalog is None and env.get("*") and k.startswith("slot."):
                    slug(k[5:], p)
                    return UNKNOWN, raw
                require(k in env and k != "*", p, "该入口没有 " + raw, "GRANT")
                return env[k]
            require(len(raw)<=180 and not any(unicodedata.category(c) in ("Cc","Cf","Cs","Zl","Zp")
                                             for c in raw), p, "文本片段最多 180 字")
            return S, raw
        if type(raw) is int:
            right(raw, N, p)
            return N, raw
        if type(raw) is bool:
            return B, raw
        require(type(raw) is list and 2 <= len(raw) <= 14 and type(raw[0]) is str, p, "需要标量或表达式")
        op = raw[0]
        def sub(v, i):
            return self.expr(v, env, src, p+"["+str(i)+"]", depth+1)
        if op == "call":
            provider, fn = target(raw[1], src, self.catalog, "provides", p)
            args = [sub(v, i+2) for i,v in enumerate(raw[2:])]
            if fn is None:
                return UNKNOWN, 0
            require(len(fn["args"])==len(args), p, raw[1]+" 参数数量不符", "TYPE")
            require(raw[1] not in self.stack and len(self.stack)<10, p, "能力调用成环或过深", "CYCLE")
            scope = {}
            for spec,arg in zip(fn["args"],args):
                fit(arg[0],spec["type"],p)
                scope[spec["id"]] = arg
            self.stack.append(raw[1])
            t, result = self.expr(fn["body"], scope, provider, raw[1], depth+1)
            self.stack.pop()
            fit(t,fn["returns"],p)
            # A small input can expand exponentially when reused in nested calls.
            require(size(result)<=512, p, "展开后的能力计算过大", "BUDGET")
            return fn["returns"], result
        args = [sub(v,i+1) for i,v in enumerate(raw[1:])]
        types = [x[0] for x in args]
        if op == "if":
            require(len(args)==3, p, "if 需要条件和两个结果")
            fit(types[0],B,p)
            out = types[1] if types[1]!=UNKNOWN else types[2]
            if out!=UNKNOWN:
                fit(types[2],out,p)
        elif op in ("==","!="):
            require(len(args)==2, p, "需要两个值")
            if types[1]!=UNKNOWN:
                fit(types[0],types[1],p)
            out = B
        elif op == "concat":
            out = S
        else:
            require(op in OPERATORS, p, "不支持运算 " + op[:32])
            out, *ins = OPERATORS[op]
            require(len(types)==len(ins), p, "参数数量不符")
            for t,want in zip(types,ins):
                fit(t,want,p)
        return out, [op,*[x[1] for x in args]]

    def transform(self, item, required, optional, env, src, path):
        require(type(item) is dict and set(required) <= set(item) <= set(required)|set(optional),
                path, "字段应包含 " + " / ".join(required))
        out = {}
        for k, expr in item.items():
            p = path+"."+k
            t, val = self.expr(expr,env,src,p)
            want = required.get(k,optional.get(k))
            if want:
                fit(t,want,p)
            out[k] = val
        return out

    def surface(self, entry, src):
        port, via = entry["port"], entry.get("via")
        base, view, _ = PORTS[port]
        env = {k:(v,"$"+k) for k,v in base.items()}
        if via is not None:
            owner, slot = target(via,src,self.catalog,"slots","via")
            if slot is not None:
                require(slot["port"]==port, "via", "入口与提供方声明不符", "GRANT")
                env = {"slot."+k:self.expr(v,env,owner,via+"."+k) for k,v in slot["outputs"].items()}
            else:
                env = {"*":True}
        env.update(params(entry["fields"]))
        body = entry["body"]
        path = entry["id"]+".body"
        def convert(row, req, opt=None):
            return self.transform(row,req,opt or {},env,src,path)
        if view == "edit":
            require(type(body) is dict and 1<=len(body)<=2, path, "请提出起点或音量调整")
            result = convert(body,{},dict(start=N,gain=N))
        elif view == "text":
            result = convert(body,dict(line=S))
        else:
            require(type(body) is list and 0<len(body)<=(32 if view=="canvas" else 12),
                    path,"图层或条目数量超出范围")
            result = []
            for row in body:
                if view=="panel":
                    result.append(convert(row,dict(label=S,value=None),dict(when=B,alert=B)))
                elif view=="canvas":
                    require(type(row) is dict and type(row.get("shape")) is str and row["shape"] in ITEMS,
                            path,"请选择图形")
                    kind=row["shape"]
                    props = {k:v for k,v in row.items() if k not in ("shape","align")}
                    opts = dict(when=B,opacity=N)
                    if kind=="rect":
                        opts["radius"]=N
                    item = dict(shape=kind, **convert(props,ITEMS[kind],opts))
                    if "align" in row:
                        require(kind=="text" and row["align"] in ("left","center","right"),path,"对齐方式无效")
                        item["align"]=row["align"]
                    result.append(item)
                else:
                    fields(row,"title cue slots",path)
                    item = convert({k:row[k] for k in ("title","cue")},dict(title=S,cue=S))
                    slots = row["slots"]
                    require(type(slots) is list and len(slots)<=6,path,"每场最多六条素材占位")
                    item["slots"] = []
                    for slot in slots:
                        fields(slot,"kind durationMs",path)
                        require(slot["kind"] in ("image","video","audio"),path,"请选择素材类型")
                        item["slots"].append(dict(kind=slot["kind"], **convert(
                            {"durationMs":slot["durationMs"]},dict(durationMs=N))))
                    result.append(item)
        require(size(result)<=2048 and len(canonical(result))<=32768,path,"展开后的输出过大","BUDGET")
        return {**entry, "plugin":key(src["manifest"]), "body": result, "view":view}


def size(tree):
    # Short circuit rather than constructing a full expansion just to count it.
    work=[tree]
    count=0
    while work and count<=2048:
        node=work.pop()
        count+=1
        if type(node) is list:
            work.extend(node)
        elif type(node) is dict:
            work.extend(node.values())
    return count

def compile_module(src, catalog=None, host=HOST):
    return _compile_with_cost(src, catalog, host)[0]


def _compile_with_cost(src, catalog, host=HOST):
    """Use the same expression budget when reopening a draft for composition."""
    fields(src,"manifest provides slots contributes","$")
    m=src["manifest"]
    fields(m,"schemaVersion publisherId pluginId version name summary requiredCapabilities "
             "hostApiRange dependencies offlinePolicy license","manifest")
    require(type(m["schemaVersion"]) is int and m["schemaVersion"]==2,"manifest.schemaVersion","需要版本 2")
    for k in ("publisherId","pluginId"):
        slug(m[k],"manifest."+k)
    version(m["version"],"manifest.version")
    lo,hi=interval(m["hostApiRange"],"manifest.hostApiRange")
    require((1,1,0)<=lo<=version(host)<hi,"manifest.hostApiRange","模块需要宿主 1.1.0 或更高的兼容版本","HOST")
    string(m["name"],44,"manifest.name")
    string(m["summary"],160,"manifest.summary")
    require(m["license"] in LICENCES,"manifest.license","许可标识无效")
    deps=m["dependencies"]
    require(type(deps) is dict and len(deps)<=12,"manifest.dependencies","最多 12 个直接依赖")
    for k,b in deps.items():
        require(type(k) is str and ID.fullmatch(k) and k!=key(m),"manifest.dependencies","依赖标识无效")
        interval(b,"manifest.dependencies."+k)
    functions,slots,items = src["provides"],src["slots"],src["contributes"]
    require(type(functions) is dict and len(functions)<=16 and type(slots) is dict and len(slots)<=8
            and type(items) is list and len(items)<=12 and (functions or slots or items),
            "$","需要 1–16 个能力、1–8 个自定义入口或 1–12 个功能")
    require(m["offlinePolicy"] in ("required","edit-only"),"manifest.offlinePolicy","需要 required 或 edit-only")
    grants=m["requiredCapabilities"]
    require(type(grants) is list and all(type(x) is str for x in grants) and sorted(grants)==caps(src),
            "manifest.requiredCapabilities","请逐项核对最小能力集 "+", ".join(caps(src)),"GRANT")
    require(len(canonical(src))<=MAX_BYTES-192,"$","包体超限","BUDGET")
    compiler=Compiler(catalog)
    initial=compiler.remaining
    names=set()
    def claim(label):
        slug(label,"id")
        require(label not in names,"id","同一个包中标识必须唯一")
        names.add(label)

    # Validate all signatures before resolving forward references.
    for name, fn in functions.items():
        claim(name)
        fields(fn,"args returns body",name)
        require(fn["returns"] in ALL and type(fn["args"]) is list and len(fn["args"])<=12,
                name,"需要返回类型和 0–12 个参数")
        ids=set()
        for arg in fn["args"]:
            fields(arg,"id type",name)
            slug(arg["id"],name)
            require(arg["type"] in ALL and arg["id"] not in ids,name,"参数类型或标识无效")
            ids.add(arg["id"])
    for name,fn in functions.items():
        env={arg["id"]:(arg["type"],"$"+arg["id"]) for arg in fn["args"]}
        t,_=compiler.expr(fn["body"],env,src,name)
        fit(t,fn["returns"],name)
    def port(row):
        value=row["port"]
        require(type(value) is str and value in PORTS,"port","请选择宿主连接位置")
        if value in LIVE:
            require(m["offlinePolicy"]=="required","manifest.offlinePolicy","演出功能必须锁定版本","GRANT")
        return value
    for name,slot in slots.items():
        claim(name)
        fields(slot,"port title outputs",name)
        string(slot["title"],54,name)
        native,_,_=PORTS[port(slot)]
        env={k:(t,"$"+k) for k,t in native.items()}
        out=slot["outputs"]
        require(type(out) is dict and 0<len(out)<=16,name,"请声明 1–16 个入口输出")
        for k,v in out.items():
            slug(k,name)
            compiler.expr(v,env,src,name)
    tools=[]
    for item in items:
        fields(item,"id title port fields body"+(" via" if type(item) is dict and "via" in item else ""),"contributes")
        claim(item["id"])
        string(item["title"],54,item["id"])
        port(item)
        if "via" in item:
            require(type(item["via"]) is str,"via","请选择入口")
        tools.append(compiler.surface(item,src))
    require(len(canonical(tools))<=98304,"contributes","编译后内容超过预算","BUDGET")
    return tools, initial-compiler.remaining


def tools(name, inventory):
    """Compile a complete dependency closure before handing any views to a host."""
    from .contract import resolve
    resolve([name], inventory)
    src=inventory[name]["source"]
    if src["manifest"]["schemaVersion"]==1:
        return []
    return compile_module(src,inventory)
