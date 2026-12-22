"""Build three original plugins with Python. Only the .zplug files go to the host."""
from zestsdk import Plugin


def num(label, value, low, high):
    return dict(type="number", label=label, default=value, min=low, max=high)


def tempo():
    api = Plugin("workshop/tempo", "1.0.0", "拍点接口",
                 "让其他插件在自己的场次工具中使用节拍、时长和待补项。", license="Apache-2.0")
    api.provide("beats", {"seconds": "number", "bpm": "number"}, "number",
                ["round", ["/", ["*", "$seconds", "$bpm"], 60]])
    api.slot("timing", "studio.panel", "排练节奏",
             {"seconds": "$long", "todo": ["+", "$empty", "$missing"]})
    return api


def setlist():
    tool = Plugin("workshop/setlist", "1.0.0", "排练助手",
                  "按自己的速度排节拍，计算时长，导出逐场提示单。", license="Apache-2.0")
    tool.requires("workshop/tempo", "1.0.0", "2.0.0")
    bpm = num("每分钟拍数", 120, 30, 240)
    call = "workshop/tempo#beats"
    tool.add("calc", "home.tool", "时长换算", [
        {"label":"总拍数", "value":["call",call,"$field.seconds","$field.bpm"]},
        {"label":"每拍毫秒", "value":["round",["/",60000,"$field.bpm"]]}
    ], fields={"seconds":num("时长（秒）", 15, 1, 3600), "bpm":bpm})
    tool.add("timing", "studio.panel", "本场节奏", [
        {"label":"预计拍数", "value":["call",call,"$slot.seconds","$field.bpm"]},
        {"label":"待补项", "value":"$slot.todo", "alert":[">","$slot.todo",0]}
    ], fields={"bpm":bpm}, via="workshop/tempo#timing")
    tool.add("insert", "studio.insert", "追加一段节拍练习", [{
        "title":["concat","排练 · ","$field.beats"," 拍"], "cue":"等待导演进下一段",
        "slots":[{"kind":"audio","durationMs":["round",["/",["*",60000,"$field.beats"],"$field.bpm"]]}]
    }], fields={"bpm":bpm,"beats":num("拍数", 16, 1, 512)})
    beat = ["/",60000,"$field.bpm"]
    tool.add("snap", "studio.timeline", "起点对齐最近一拍",
             {"start":["round",["*",beat,["round",["/","$start",beat]]]]}, fields={"bpm":bpm})
    tool.add("sheet", "project.export", "逐场节拍单", {
        "line":["concat","$position","  ","$title","  ·  ",
                ["call",call,"$long","$field.bpm"]," 拍  /  ","$long"," 秒"]
    }, fields={"bpm":bpm})
    tool.add("standby", "rehearsal.check", "长场次提示", [
        {"label":["concat","长于 ","$field.threshold"," 秒"], "value":["concat","$long"," 秒"],
         "alert":[">","$long","$field.threshold"]},
        {"label":"还需绑定的片段","value":"$missing","alert":[">","$missing",0]}
    ], fields={"threshold":num("提醒阈值（秒）", 60, 1, 3600)})
    return tool


def aurora():
    art = Plugin("workshop/aurora", "1.0.0", "航标",
                 "在舞台底部绘制可调进度带，在投票上方按公开占比点亮每组。",
                 license="Apache-2.0", offline=True)
    mint, blue = "#77F7DA", "#258CFF"
    def bar(x, y, w, h, color, r=0):
        return dict(shape="rect", x=x, y=y, width=w, height=h, color=color, radius=r)
    def label(x, y, value, size=24, width=116):
        return dict(shape="text", x=x, y=y, width=width, value=value, size=size, color="#F6FAFF")
    layer = [bar(88,574,1104,92,"#081B37",18),
             label(120,613,"$field.title",31,869),
             label(1050,616,["concat",["round",["*","$progress",100]]," %"])]
    # The author uses a loop. The show runtime receives only the resulting shapes.
    for i in range(24):
        lit = [">=",["*","$progress",24], i+1]
        layer.append(bar(122+i*43,642,36,5,["if",lit,blue if i<12 else mint,"#354866"],2))
    art.add("strip", "program.layer", "舞台进度带", layer,
            fields={"title":dict(type="string",label="段落标题",default="航向未定")})
    art.add("votes", "vote.layer", "选择占比", [
        bar(3,3,194,66,"#102338",12),label(17,29,"$letter"),
        label(65,29,["concat",["round",["*","$share",100]]," %"]),
        bar(17,51,166,5,"#374661",2),
        bar(17,51,["*",166,"$share"],5,["if",[">","$share",["/",1,2]],mint,blue],2)
    ])
    return art


if __name__ == "__main__":
    for factory in (tempo, setlist, aurora):
        p = factory()
        path = factory.__name__ + ".zplug"
        print(path, p.write(path)["sha256"])
