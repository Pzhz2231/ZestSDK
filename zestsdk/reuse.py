"""Turn an existing visible result into a typed capability without adding host access."""
from copy import deepcopy

from .composition import _owner
from .contract import build, canonical, require
from .modules import PORTS, Compiler, params, slug, tools


def _variables(expr):
    if type(expr) is str and expr.startswith("$"):
        yield expr
    elif type(expr) is list:
        for child in expr[2 if expr[0] == "call" else 1:]:
            yield from _variables(child)


def _unfield(expr):
    if type(expr) is str and expr.startswith("$field."):
        return "$"+expr[7:]
    if type(expr) is list:
        return [_unfield(child) for child in expr]
    return expr


def _row(src, item, idx, row, pool):
    """Only lift declared expressions. Do not copy values from a scene or a compiled dependency."""
    label = row["label"]
    info = dict(entry=item["id"], title=item["title"], port=item["port"], row=idx,
                label=label if type(label) is str and not label.startswith("$") else "#"+str(idx),
                highlight="alert" in row)
    expr = row["value"]
    refs = list(dict.fromkeys(_variables(expr)))
    native = PORTS[item["port"]][0]
    if "when" in row:
        return dict(info, blocked="CONDITIONAL")
    if not refs:
        return dict(info, blocked="CONSTANT")
    if all(r.startswith("$field.") for r in refs):
        if len(refs) > 12:
            return dict(info, blocked="INPUT_LIMIT")
        if len(src["provides"]) >= 16:
            return dict(info, blocked="FUNCTION_LIMIT")
        kind = "function"
        env = params(item["fields"])
    elif not item.get("via") and all(r[1:] in native for r in refs):
        if len(src["slots"]) >= 8:
            return dict(info, blocked="SLOT_LIMIT")
        kind = "slot"
        env = {k:(t, "$"+k) for k,t in native.items()}
    else:
        return dict(info, blocked="MIXED_OR_LINKED")
    result,_ = Compiler(pool).expr(expr,env,src,item["id"]+".value")
    inputs = [dict(id=r.split(".",1)[-1] if kind=="function" else r[1:],type=env[r[1:]][0]) for r in refs]
    return dict(info,kind=kind,inputs=inputs,returns=result,expression=deepcopy(expr))


def results(source, inventory=None):
    """List 1-based panel rows, including reasons for ineligible ones."""
    owner = _owner(source)
    pool = {**(inventory or {}),owner:build(source)}
    tools(owner,pool)
    return [_row(source,item,i,row,pool) for item in source["contributes"]
            if PORTS[item["port"]][1]=="panel" for i,row in enumerate(item["body"],1)]


def expose(source, entry, row, name, inventory=None, *, title=None):
    """Write a new declaration only if every existing resolved tool is unchanged."""
    owner = _owner(source)
    slug(name,"name")
    taken = set(source["provides"]) | set(source["slots"]) | {c["id"] for c in source["contributes"]}
    require(name not in taken,"name","标识已用于其他功能、函数或接口","DUPLICATE")
    require(type(row) is int and row>=1,"row","行号从 1 开始")
    match = next((r for r in results(source,inventory) if r["entry"]==entry and r["row"]==row),None)
    require(match is not None,"row","未找到该功能的结果行","MISSING")
    require("blocked" not in match,"row","当前结果无法单独提取",match.get("blocked","FORMAT"))
    draft = deepcopy(source)
    if match["kind"]=="function":
        require(title is None,"title","计算函数使用接口标识，请省略 title")
        item = next(c for c in draft["contributes"] if c["id"]==entry)
        target = item["body"][row-1]
        args = match["inputs"]
        draft["provides"][name] = dict(args=args,returns=match["returns"],body=_unfield(target["value"]))
        target["value"] = ["call",owner+"#"+name,*["$field."+arg["id"] for arg in args]]
    else:
        draft["slots"][name] = dict(port=match["port"],title=name if title is None else title,
                                    outputs={name:match["expression"]})
    def compiled(src):
        return canonical(tools(owner,{**(inventory or {}),owner:build(src)}))
    require(source["manifest"]==draft["manifest"] and compiled(source)==compiled(draft),
            "result","原有功能或声明范围会变化，请保留原稿","CONFLICT")
    return draft
