"""Render a standalone offline HTML proof of the validated recipe."""
from importlib.resources import files
from .contract import validate, canonical


def module_html(source, dependencies):
    from .contract import build, key
    from .modules import tools
    name = key(source["manifest"])
    inventory = {**dependencies, name:build(source)}
    interfaces = [(name+"#"+k, fn["returns"]) for k,fn in source["provides"].items()]
    interfaces += [(name+"#"+k, s["title"]) for k,s in source["slots"].items()]
    obj = dict(manifest=source["manifest"],tools=tools(name,inventory),interfaces=interfaces)
    base = files(__package__)
    draw = base.joinpath("surface.js").read_text("utf-8").replace("export function ", "function ")
    payload = canonical(obj).decode("utf-8").replace("<", "\\u003c").replace(">", "\\u003e")
    return base.joinpath("preview.html").read_text("utf-8").replace("/*RENDERER*/",draw).replace("/*SOURCE*/",payload)


def html(source, dependencies=None):
    validate(source)
    if source["manifest"]["schemaVersion"]==2:
        return module_html(source,dependencies or {})
    functions = files(__package__).joinpath("render.js").read_text("utf-8")
    sample = canonical(source).decode("utf-8").replace("<", "\\u003c").replace(">", "\\u003e")
    return """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>ZestSDK · 离线试作</title>
<style>
*{box-sizing:border-box}body{margin:6vh auto;padding:0 5%;max-width:1140px;color:#f5f7fd;background:#0c0e14;font:16px/1.65 system-ui,sans-serif}
header,footer{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}
header{color:#8eeccf;letter-spacing:.09em}code,p,footer{color:#a8b2c7}
h1{margin:35px 0 4px;font-size:clamp(24px,5vw,50px);letter-spacing:-.03em}
h1,p,code,li{overflow-wrap:anywhere}canvas{width:100%;display:block;border-radius:20px;background:radial-gradient(ellipse at 60% 100%,#feac6c,transparent 23%),linear-gradient(174deg,#101d49,#4152a4 62%,#e0947c 67%,#152344 68%,#111930)}
button,input{font:inherit;background:#21273a;color:inherit;border:1px solid #44516e;border-radius:9px;padding:8px 14px;margin:6px 0}
button{cursor:pointer;color:#c9f6eb}input{width:min(500px,100%)}footer{margin:18px 0}
ol{background:#161d2d;padding:24px 48px;border-radius:16px}li{padding:8px;color:#e1efff}
</style>
<header><strong>ZestSDK</strong><code id="version"></code></header>
<h1></h1><p id="desc"></p><main></main><footer></footer><p>离线合成输入 · 不连接工程、网络或设备</p>
<script>
""" + functions.replace("export function ", "function ") + """
const src=""" + sample + """
const {manifest:m,recipe:r}=src,q=s=>document.querySelector(s)
q('h1').textContent=m.name
q('#version').textContent=m.publisherId+'/'+m.pluginId+'  ·  '+m.version
q('#desc').textContent=m.summary
const el=tag=>document.createElement(tag)
const action=(name,fn)=>{const b=el('button');b.textContent=name;b.onclick=fn;q('footer').append(b)}
const point=m.extensionPoint
if(point==='audience.page'){
 const p=r.page,card=el('article'),status=el('small'),title=el('h2'),line=el('div'),widgets=el('div')
 Object.assign(card.style,{background:p.background,color:p.ink,textAlign:p.layout,
  fontFamily:{mono:'monospace',serif:'serif',sans:'system-ui'}[p.font],
  maxWidth:'400px',margin:'20px auto',padding:'28px',borderRadius:'20px',overflowWrap:'anywhere'})
 status.style.color=p.accent
 title.textContent=p.title
 card.append(status,title,line,widgets)
 q('main').append(card)
 const note=el('p')
 note.textContent='文字与配色预览，挂件展示样例内容。舞台图层、动效与实际互动由宿主呈现。'
 q('main').append(note)
 const phases={wait:'候场',open:'互动中',result:'结果',end:'谢幕'}
 function show(phase){
  status.textContent=phases[phase]
  line.textContent=phase==='end'?p.farewell:phase==='wait'?p.welcome:phase==='open'?'互动进行中':'结果已公布'
  widgets.replaceChildren()
  for(const widget of p.widgets||[]){
   if(widget.phase!==phase)continue
   const row=el('div')
   row.style.marginTop='18px'
   row.textContent=widget.title+' · '+widget.items.join(' / ')
   widgets.append(row)
  }
 }
 for(const [key,label] of Object.entries(phases))action(label,()=>show(key))
 show('wait')
}else if(point==='visual.caption'||point==='interaction.aggregate'){
 const c=el('canvas');c.width=1280;c.height=720;q('main').append(c)
 const g=c.getContext('2d')
 const reset=()=>g.clearRect(0,0,c.width,c.height)
 if(point==='visual.caption'){
  const input=el('input');input.value='潮声停下之前，我们仍看得见彼此。'
  input.setAttribute('aria-label','试写字幕');input.maxLength=120;q('footer').append(input)
  input.oninput=()=>{reset();caption(g,r,input.value)};input.oninput()
  action('显示',input.oninput)
 }else{
  const draw=a=>{reset();aggregate(g,r,a)}
  action('示例 A · 12 / 5',()=>draw([12,5]));action('示例 B · 3 / 19',()=>draw([3,19]));draw([12,5])
 }
 action('清除图层',reset)
}else{
 const list=el('ol');q('main').append(list)
 const row=text=>{const item=el('li');item.textContent=text;list.append(item)}
 if(point==='agent.dependencies'){
  const run=n=>{list.replaceChildren();for(const c of checkScene(r,{missing:n,empty:0,silent:n,unattended:0,long:12}))row(c.label+' · '+c.value+(c.matched?'  需要核对':'  未触发'))}
  action('完整样例',()=>run(0));action('两个待补项',()=>run(2));run(2)
 }else for(const s of r.scenes)row([s.title,...s.slots.map(t=>t.kind+' '+t.durationMs+' ms'),'导演确认 · '+s.cue].join('  /  '))
}
</script></html>"""
