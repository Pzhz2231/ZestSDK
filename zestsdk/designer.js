// Edits a copy of an already validated source. Resolved expressions stay separate.
import {caption,aggregate,checkScene} from './render.js'
import {evaluate,drawLayers,drawVote} from './surface.js'

const paths={
 undo:'M9 5 4 10l5 5M4 10h10a6 6 0 0 1 0 12h-3',redo:'m15 5 5 5-5 5m5-5H10a6 6 0 0 0 0 12h3',
 close:'M6 6l12 12M6 18 18 6',save:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
 apply:'M4 12l5 5L20 6',eye:'M2 12q10-14 20 0-10 14-20 0M9 12a3 3 0 1 1 6 0 3 3 0 1 1-6 0',
 up:'m6 14 6-6 6 6',down:'m6 10 6 6 6-6',add:'M12 5v14M5 12h14',
 duplicate:'M9 9h11v11H9zM5 14H3V3h11v2',remove:'M5 6h14M9 6V3h6v3m-8 0 1 15h8l1-15M10 10v7m4-7v7',
 text:'M5 7V4h14v3M12 4v16m-4 0h8',rect:'M4 5h16v14H4z',line:'M4 19 20 5',
 circle:'M4 12a8 8 0 1 1 16 0 8 8 0 1 1-16 0',ring:'M8 19a8 8 0 1 1 8 0',
 list:'M4 5h2m3 0h11M4 12h2m3 0h11M4 19h2m3 0h11',layers:'m3 8 9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5',
 plus:'M5 12h14m-7-7v14',minus:'M5 12h14',wide:'M3 5h18v14H3zM6 8h12v8H6z',reset:'M6 6a9 9 0 1 1-3 6M5 2v5h6',
}
const labels={rect:'矩形',text:'文字',line:'直线',circle:'圆形',ring:'圆环'}
const titles={'visual.caption':'字幕','interaction.aggregate':'分组可视化','agent.dependencies':'检查规则','score.arrangement':'场次序列'}
const inputs={missing:2,silent:1,empty:1,unattended:0,long:48,clips:6,tracks:4,controls:3,votes:1,
 position:2,visual:2,music:1,sfx:1,title:'第二场',start:1750,length:5000,gain:80,kind:'video'}
const metrics={missing:'缺件数',silent:'静音轨数',empty:'空轨数',unattended:'缺少确认',long:'场景秒数'}
const clone=v=>structuredClone(v)
const encoded=v=>JSON.stringify(v)
const bytes=v=>new TextEncoder().encode(v).length
const dyn=v=>Array.isArray(v)||typeof v==='string'&&v[0]==='$'
const el=(host,tag,cls='',text)=>{
 const n=document.createElement(tag)
 if(cls)n.className=cls
 if(text!=null)n.textContent=text
 host.append(n);return n
}
function icon(host,name){
 const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),path=document.createElementNS(ns,'path')
 svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true')
 path.setAttribute('d',paths[name]);svg.append(path);host.append(svg)
}
function button(host,title,fn,symbol,cls='',show=true){
 const b=el(host,'button',cls);b.type='button';b.title=title;b.setAttribute('aria-label',title)
 if(symbol)icon(b,symbol)
 if(show)el(b,'span','',title)
 b.onclick=fn
 return b
}
function options(host,name,values,current,onchange){
 const select=el(host,'select')
 select.setAttribute('aria-label',name)
 for(const [k,t] of Object.entries(values))el(select,'option','',t).value=k
 select.value=current
 select.onchange=()=>onchange(select.value)
 return select
}
const small=(p,t)=>el(p,'p','hint',t)
const label=(p,t)=>el(p,'h3','',t)
const inline=p=>el(p,'div','inline')
const setPressed=(b,v)=>b.setAttribute('aria-pressed',String(v))
const fit=(v,min,max)=>Math.max(min,Math.min(max,v))
const isText=(v,max,strict=true)=>typeof v==='string'&&(!strict||!!v.trim()&&v===v.trim())&&
 [...v].length<=max&&!/[\p{Cc}\p{Cf}\p{Cs}\p{Zl}\p{Zp}]/u.test(v)
const validVersion=v=>/^(?:0|[1-9]\d{0,4})(?:\.(?:0|[1-9]\d{0,4})){2}$/.test(v)
const showValue=v=>typeof v==='number'&&!Number.isInteger(v)?String(+v.toFixed(4)):String(v)
const isShape=v=>Object.hasOwn(labels,v)
const references=(val,id)=>val==='$field.'+id||!!(val&&typeof val==='object'&&Object.values(val).some(v=>references(v,id)))

// Return source and a separate preview copy. Registering a plugin is outside the editor.
export function design(host,source,tools=[],actions={}){
 const start=clone({src:source,linked:tools}),original=encoded(source)
 const initial=Number.isInteger(actions.startAt)&&source.contributes?.[actions.startAt]?actions.startAt:0
 let doc=clone(start),tool=initial,index=0,section='设计',compare=false,drag=null,busy=false
 let err='',ticket='',lastWrite=original,position=0.58,focusVote=0,overview=false
 let counts=[12,27,8,16],scene={...inputs},copy='夜色将至，灯光沿着海岸亮起。',background='coast'
 const past=[],future=[]
 const base=el(host,'div','zd')
 base.tabIndex=-1;base.lang='zh-CN'
 const head=el(base,'header'),brand=el(head,'div','brand')
 el(brand,'i');el(brand,'strong','','ZestSDK')
 const heading=el(head,'div','file'),name=el(heading,'b'),version=el(heading,'span')
 const history=el(head,'div','history')
 const undo=button(history,'撤销',()=>travel(past,future),'undo','',false)
 const redo=button(history,'重做',()=>travel(future,past),'redo','',false)
 const reference=button(history,'看原稿',()=>{compare=!compare;render();reference.focus()},'eye')
 const save=button(head,'下载源码',download,'save',actions.apply?'':'primary')
 const apply=actions.apply?button(head,'带回声明',accept,'apply','primary'):null
 const close=actions.close?button(head,'关闭设计器',quit,'close','',false):null
 const main=el(base,'main'),rail=el(main,'nav'),selector=el(rail,'div','selector')
 const tree=el(rail,'div','tree'),stack=el(rail,'div','stack')
 const stage=el(main,'section','stage'),bar=el(stage,'div','bar')
 const work=el(stage,'div','work'),frame=el(work,'div','frame')
 const backdrop=el(frame,'canvas','backdrop');backdrop.width=1280;backdrop.height=720
 const canvas=el(frame,'canvas','art'),ctx=canvas.getContext('2d')
 const outline=el(frame,'div','outline')
 const report=el(work,'div','report')
 const controls=el(stage,'div','samples')
 const panel=el(main,'aside'),tabs=el(panel,'div','tabs'),form=el(panel,'div','form')
 const bottom=el(base,'footer'),msg=el(bottom,'span'),footer=el(bottom,'span','scope','本机草稿 · 合成输入')
 msg.setAttribute('role','status')
 const active=()=>compare?start:doc
 const meta=()=>active().src.manifest
 const entry=()=>active().src.contributes?.[tool]
 const point=()=>entry()?.port||meta().extensionPoint
 const recipe=()=>active().src.recipe
 const kind=()=>active().linked[tool]?.view||point()||'api'
 const isCanvas=()=>kind()==='canvas'
 const isVote=()=>point()==='vote.layer'
 const editableCanvas=()=>isCanvas()&&!(isVote()&&overview)&&!compare
 const list=()=>entry()?.body??recipe()?.scenes??recipe()?.rules
 const rows=()=>Array.isArray(list())?list():[]
 const paired=()=>entry()?[entry().body,active().linked[tool].body]:[list()]
 const dirty=()=>encoded(doc.src)!==lastWrite
 const status=(s='',bad=false)=>{msg.textContent=s;msg.classList.toggle('error',bad)}
 const snapshot=()=>({doc:clone(doc),tool,index,section})
 function remember(snap){
  past.push(snap);if(past.length>36)past.shift()
  future.length=0
 }
 function change(fn,origin=null,rebuild=true){
  if(compare||drag||busy)return
  const old=snapshot()
  fn()
  if(encoded(old.doc.src)!==encoded(doc.src)){
   if(!origin||origin!==ticket)remember(old)
   ticket=origin
  }
  if(rebuild)render()
  else{
   const title=selector.querySelector('strong')
   if(title&&entry())title.textContent=entry().title
   if(entry()&&selector.querySelector('select'))selector.querySelector('select').selectedOptions[0].textContent=entry().title
   updateList();paint()
  }
 }
 function travel(from,to){
  if(!from.length||busy||drag||compare)return
  to.push(snapshot())
  const keep=base.getRootNode().activeElement
  ;({doc,tool,index,section}=from.pop())
  render()
  if(!base.contains(base.getRootNode().activeElement)||keep?.disabled)base.focus({preventScroll:true})
 }
 function valid(){
  const m=meta()
  if(!isText(m.name,44)||!isText(m.summary,160)||!validVersion(m.version))return '请核对插件名称、简介与版本'
  if(bytes(encoded(active().src))>65536-192)return '声明超出大小限制，请精简后再保存'
  if(bytes(encoded(active().linked))>98304)return '展开后的功能过多，请减少重复行'
  const size=v=>v&&typeof v==='object'?1+Object.values(v).reduce((n,v)=>n+size(v),0):1
  if(active().linked.some(t=>bytes(encoded(t.body))>32768||size(t.body)>2048))return '当前输出超出预算，请精简后再保存'
  for(const slot of Object.values(active().src.slots||{}))if(!isText(slot.title,54))return '请填写入口名称'
  for(const item of active().src.contributes||[]){
   if(!isText(item.title,54))return '请填写功能名称'
   for(const d of Object.values(item.fields)){
    if(!isText(d.label,44)||d.type==='string'&&!isText(d.default,120))return '请核对参数名称和默认内容'
    if(d.type==='number'&&!(d.min<=d.default&&d.default<=d.max))return '默认值须在上下限之内'
   }
  }
  if(recipe()?.scenes?.some(s=>[s.title,s.cue].some(v=>!isText(v,54)||/[\/\\]/.test(v))))return '请填写场名和确认点，避免使用斜杠'
  if(recipe()?.rules?.some(r=>!isText(r.label,54)))return '请填写检查名称'
  return ''
 }
 function state(){
  name.textContent=meta().name;name.title=meta().name
  version.textContent=(compare?'原稿':dirty()?'有改动':'本地')+' · v'+meta().version
  undo.disabled=compare||!past.length;redo.disabled=compare||!future.length
  setPressed(reference,compare)
  reference.querySelector('span').textContent=compare?'回到编辑':'看原稿'
  reference.setAttribute('aria-label',reference.querySelector('span').textContent)
  save.disabled=compare||!!err||busy
  if(apply)apply.disabled=save.disabled
  panel.inert=rail.inert=compare
  base.classList.toggle('comparing',compare)
 }
 function download(){
  if(checkBlocked())return
  const src=encoded(doc.src),pretty=JSON.stringify(doc.src,null,2)+'\n'
  const a=el(base,'a');a.hidden=true
  a.href=URL.createObjectURL(new Blob([bytes(pretty)<=65536?pretty:src],{type:'application/json'}))
  a.download=meta().pluginId+'-'+meta().version+'.json'
  a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  lastWrite=src;state();status('已生成 JSON 草稿 · 请用 check 校验后再打包')
 }
 const checkBlocked=()=>compare||busy||drag||!!err
 async function accept(){
  if(checkBlocked())return
  busy=true;base.inert=true
  try{await actions.apply(clone(doc.src),clone(doc.linked))}
  catch(e){status(e.message,true)}
  finally{base.inert=false;busy=false}
 }
 function quit(){
  if(busy)return
  if(drag){finish(true);return}
  if(dirty()&&!confirm('有改动尚未下载或带回声明，关闭并丢弃这些改动？'))return
  actions.close?.()
 }
 function before(e){if(dirty()){e.preventDefault();e.returnValue=''}}
 window.addEventListener('beforeunload',before)
 // A local backdrop is deliberately separate from the transparent output layer.
 function coast(){
  const g=backdrop.getContext('2d')
  const grad=g.createLinearGradient(600,0,625,720)
  for(const [stop,color] of [[0,'#131735'],[.34,'#384a92'],[.53,'#9a89b8'],[.644,'#ffc58b'],[.65,'#625f91'],[1,'#121b38']])grad.addColorStop(stop,color)
  g.fillStyle=grad;g.fillRect(0,0,1280,720)
  const sun=g.createRadialGradient(855,415,32,855,420,390)
  sun.addColorStop(0,'#ffbe79ee');sun.addColorStop(.45,'#f1877865');sun.addColorStop(1,'#f96c6600')
  g.fillStyle=sun;g.fillRect(0,0,1280,460)
  g.fillStyle='#ffe2ae';g.beginPath();g.arc(855,419,39,0,Math.PI*2);g.fill()
  let seed=4821
  const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647}
  for(let n=0;n<115;n++){
   const x=1280*rand(),y=310*rand(),r=.25+rand()**4*1.4
   g.fillStyle='rgba(225,232,255,'+(.45+rand()*.42-y/640)+')'
   g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()
  }
  const rock=(pts,color)=>{
   g.fillStyle=color;g.beginPath()
   let [x,y]=pts[0];g.moveTo(x,y)
   for(const [a,b] of pts.slice(1)){
    for(let k=0;k<1;k+=.045)g.lineTo(x+(a-x)*k,y+(b-y)*k-rand()*3.5)
    x=a;y=b
   }
   g.closePath();g.fill()
  }
  rock([[0,297],[73,341],[147,337],[210,385],[303,326],[380,392],[470,410],[526,392],[615,441],[668,444],[722,466],[0,466]],'#464878')
  rock([[922,466],[975,449],[1017,427],[1047,438],[1186,369],[1280,381],[1280,466]],'#544773')
  rock([[0,386],[130,355],[262,422],[334,414],[408,453],[557,475],[0,475]],'#2c335b')
  for(let n=0;n<1800;n++){
   const y=rand(),x=n%4===0?855+(rand()-.5)*(80+y*220):rand()*1280
   g.fillStyle=Math.abs(x-850)<62+y*84?'#ffc28f5c':'#bbb7f620'
   g.fillRect(x,467+y*y*253,rand()*(11+y*50),.6+y*1.45)
  }
  rock([[1280,312],[1232,351],[1178,381],[1150,408],[1111,411],[1062,456],[997,477],[939,484],[1280,498]],'#262743')
  rock([[0,427],[51,418],[117,488],[195,510],[226,546],[332,583],[388,622],[528,660],[618,720],[0,720]],'#121931')
  rock([[1280,455],[1194,482],[1127,573],[1002,645],[871,720],[1280,720]],'#10172e')
  g.fillStyle='#101731';g.fillRect(1078,357,7,96);g.fillRect(1070,356,23,6);g.fillRect(1073,341,17,4)
  g.fillStyle='#ffd3a2';g.fillRect(1076,345,11,10)
  const light=g.createRadialGradient(1080,350,0,1080,350,54)
  light.addColorStop(0,'#ffd29b88');light.addColorStop(1,'#ffd29b00')
  g.fillStyle=light;g.fillRect(1026,295,110,110)
 }
 function select(i){
  if(compare||busy)return
  index=i;section='设计';updateList();inspect();paint()
  tree.querySelector('[aria-pressed=true]')?.scrollIntoView({block:'nearest'})
 }
 function slots(){
  selector.replaceChildren()
  label(selector,'功能')
  const choices=active().src.contributes||[]
  if(choices.length>1){
   options(selector,'切换功能',Object.fromEntries(choices.map((t,i)=>[i,t.title])),String(tool),value=>{
    tool=+value;index=0;section='设计';overview=false;render()
    selector.querySelector('select')?.focus()
   })
  }else el(selector,'strong','',entry()?.title||titles[point()]||'共享接口')
  el(selector,'code','',entry()?.via||point()||meta().publisherId+'/'+meta().pluginId)
 }
 function layerName(row){
  if(row.shape){
   if(row.shape==='rect'&&!dyn(row.x)&&!dyn(row.y))return '矩形  ·  '+row.x+', '+row.y
   if(row.shape==='text'&&typeof row.value==='string'&&!dyn(row.value))return row.value||'空文字'
   if(row.shape==='text'&&typeof row.value==='string')return entry().fields[row.value.slice(7)]?.label||labels.text
   return labels[row.shape]
  }
  const text=row.title??row.label
  return dyn(text)?'动态标题':text||'未命名'
 }
 function updateList(rebuild=false){
  const items=rows(),drawing=isCanvas(),limit=drawing?32:12
  if(rebuild||tree.childElementCount!==items.length){
   tree.replaceChildren();stack.replaceChildren()
   if(!items.length){
    const summary=el(tree,'div','desc')
    label(summary,'当前插件')
    small(summary,meta().summary)
    for(const [k,v] of Object.entries(active().src.provides||{}))el(summary,'code','',k+' → '+v.returns)
    for(const k of Object.keys(active().src.slots||{}))el(summary,'code','',k)
    return
   }
   const order=Array.from(items.keys())
   if(drawing)order.reverse()
   for(const i of order){
    const b=button(tree,'',()=>select(i),items[i].shape||'list','leaf')
    b.dataset.index=i
    el(b,'code','',String(i+1).padStart(2,'0'))
   }
   const move=dir=>change(()=>{
    for(const dest of paired())dest.splice(index+dir,0,dest.splice(index,1)[0])
    index+=dir
   })
   const delta=drawing?1:-1
   const moveUp=button(stack,'上移',()=>move(delta),'up','',false)
   const moveDown=button(stack,'下移',()=>move(-delta),'down','',false)
   moveUp.dataset.move=delta;moveDown.dataset.move=-delta
   button(stack,'复制一份',()=>change(()=>{
    for(const dest of paired())dest.splice(index+1,0,clone(dest[index]))
    index++
   }),'duplicate','',false).disabled=items.length>=limit
   button(stack,'移除',()=>change(()=>{
    for(const dest of paired())dest.splice(index,1)
    index=Math.max(0,Math.min(index,items.length-1))
   }),'remove','',false).disabled=items.length===1
  }
  for(const b of tree.querySelectorAll('button')){
   const i=Number(b.dataset.index),row=items[i]
   const caption=layerName(row)
   b.querySelector('span').textContent=caption
   b.title=caption;b.setAttribute('aria-label',caption+' '+(i+1))
   setPressed(b,index===i)
   const art=b.querySelector('svg')
   if(drawing&&!dyn(row.color)&&/^#[\da-f]{6}$/i.test(row.color))art.style.fill=row.color.toLowerCase()
   else art.style.fill=''
  }
  for(const b of stack.querySelectorAll('[data-move]'))b.disabled=!items[index+Number(b.dataset.move)]
 }
 function addShape(shape){
  if(!isCanvas()||!isShape(shape)||rows().length>=32)return
  const small=isVote(),x=small?100:640,y=small?36:360,color='#80edcf'
  const w=small?120:340,h=small?40:96
  const item={shape,x,y,color,...{
   rect:{x:x-w/2,y:y-h/2,width:w,height:h,radius:small?8:16},
   circle:{radius:small?16:48},line:{x:x-w/2,x2:x+w/2,y2:y,stroke:small?2:5},
   ring:{radius:small?22:54,stroke:small?5:10,fraction:entry().via?1:small?'$share':'$progress'},
   text:{width:small?180:720,size:small?18:48,value:'新的文字',align:'center',color:'#ffffff'},
  }[shape]}
  change(()=>{
   for(const dest of paired())dest.push(clone(item))
   index=rows().length-1;section='设计';overview=false
  })
 }
 function toolBar(){
  bar.replaceChildren()
  if(isCanvas()){
   for(const [key,title] of Object.entries(labels))button(bar,'添加'+title,()=>addShape(key),key,'',false).disabled=compare||rows().length>=32
  }else el(bar,'span','',kind()==='api'?'接口签名':'预览结果')
  el(bar,'i','spacer')
  if(isCanvas()||['visual.caption','interaction.aggregate'].includes(kind())){
   options(bar,'预览背景',{coast:'暮色海岸',dark:'深色',light:'浅色',alpha:'透明网格'},background,v=>{background=v;paint()})
  }else el(bar,'code','','LOCAL / 01')
 }
 function showSamples(){
  controls.replaceChildren()
  const vote=isVote()
  if(point()==='program.layer'){
   const clock=el(controls,'code'),slide=el(controls,'input')
   slide.type='range';slide.min=0;slide.max=15000;slide.step=1;slide.value=Math.round(position*15000)
   slide.setAttribute('aria-label','预览时间')
   const update=()=>{clock.textContent=(position*15).toFixed(2)+' s'}
   slide.oninput=()=>{position=slide.valueAsNumber/15000;update();paint()}
   update();el(controls,'code','','15.00 s')
  }else if(vote||kind()==='interaction.aggregate'){
   if(vote)options(controls,'查看选项',{all:'整屏预览',0:'选项 A',1:'选项 B',2:'选项 C',3:'选项 D'},overview?'all':String(focusVote),v=>{
    overview=v==='all';if(!overview)focusVote=Number(v);paint()
   })
   for(let i=0;i<counts.length;i++){
    const t=String.fromCharCode(65+i)
    const l=el(controls,'label','',t),input=el(l,'input')
    input.type='number';input.min=0;input.max=999;input.value=counts[i];input.setAttribute('aria-label',t+' 票数')
    input.oninput=()=>{if(input.validity.valid&&input.value!==''){counts[i]=input.valueAsNumber;paint()}}
    input.onblur=()=>{input.value=counts[i]}
   }
  }else if(kind()==='visual.caption'){
   const input=el(controls,'input')
   input.value=copy;input.maxLength=120;input.setAttribute('aria-label','试写字幕')
   input.oninput=()=>{copy=input.value;paint()}
   el(controls,'code','','仅供预览')
  }else if(['home.tool','studio.insert','score.arrangement'].includes(point())||kind()==='api'){
   el(controls,'span','',entry()?'修改参数默认值可预览输出':'声明式数据 · 不连接演出')
  }else for(const [title,v] of [['短场次',{long:12,missing:0,silent:0,empty:0,start:1750}],['长场次',{long:132,missing:3,silent:2,empty:2,start:4280}]]){
   const b=button(controls,title,()=>{Object.assign(scene,v);showSamples();paint()})
   setPressed(b,scene.long===v.long)
  }
 }

 // Controls keep references into the draft only until a structural change.
 // Edit matching literals by location. Never flatten a linked call into its sampled value.
 function control(parent,text,value,set,cfg={}){
  const box=el(parent,'label','control'+(cfg.half?' half':''))
  el(box,'span','',text)
  const opts=cfg.options
  if(opts)return options(box,text,opts,String(value),v=>change(()=>set(v)))
  const input=el(box,'input')
  input.setAttribute('aria-label',text)
  input.type=cfg.color?'color':typeof value==='boolean'?'checkbox':typeof value==='number'?'number':'text'
  if(input.type==='checkbox')input.checked=value
  else input.value=value
  if(cfg.key)input.dataset.prop=cfg.key
  if(input.type==='number'){input.min=cfg.min??-1000000;input.max=cfg.max??1000000;input.step=1}
  if(input.type==='text')input.maxLength=(cfg.length||180)*2
  if(cfg.color)el(box,'code','hex',value.toUpperCase())
  input.oninput=()=>{
   const val=input.type==='number'?input.valueAsNumber:input.type==='checkbox'?input.checked:input.value
   const reason=(!input.validity.valid||input.type==='number'&&!Number.isInteger(val))?
    '请填写 '+input.min+' 至 '+input.max+' 之间的整数':
    typeof val==='string'&&!isText(val,cfg.length||180,false)?'请检查文本长度与不可见字符':
    cfg.literal&&dyn(val)?'首字符 $ 用于数据引用，请改用参数绑定':''
   if(reason){
    input.setAttribute('aria-invalid','true');err=reason;status(err,true);state();return
   }
   input.removeAttribute('aria-invalid')
   if(cfg.color)box.querySelector('code').textContent=val.toUpperCase()
   value=val
   change(()=>set(val),input,false)
  }
  input.onblur=()=>{
   ticket=''
   if(input.hasAttribute('aria-invalid')){
    input.value=value;input.removeAttribute('aria-invalid');paint()
    status('无效输入未写入，保留上次有效值',true)
   }
  }
  return input
 }
 function chip(p,title,raw){
  const b=el(p,'details','binding')
  el(b,'summary','',title+'  ·  ƒ  '+(typeof raw==='string'?raw:raw[0]==='call'?raw[1]:raw[0]))
  el(b,'code','',encoded(raw))
 }
 function property(p,targets,k,title,cfg={}){
  const raw=targets[0][k]??cfg.fallback
  if(raw===undefined)return
  if(entry()&&dyn(raw)){
   chip(p,title,raw)
   if(typeof raw==='string'&&raw.startsWith('$field.')){
    const id=raw.slice(7),d=entry().fields[id]
    if(d)fieldControl(p,d,id)
   }
   return
  }
  const literal=!!entry()&&typeof raw==='string'
  control(p,title,raw,v=>{for(const obj of targets)obj[k]=v},{...cfg,key:k,literal})
  if(cfg.bind&&entry()&&Object.keys(entry().fields).length<16){
   const bind=button(p,'把'+title+'设为参数',()=>change(()=>{
    let n=1
    while(Object.hasOwn(entry().fields,'input-'+n))n++
    const id='input-'+n
    entry().fields[id]={type:typeof raw,label:title,default:targets[0][k]??raw}
    if(typeof raw==='number')Object.assign(entry().fields[id],{min:cfg.min??0,max:cfg.max??8192})
    for(const obj of targets)obj[k]='$field.'+id
    section='参数'
   }),'add','quiet')
   if(literal){
    const field=p.querySelector('[data-prop="'+k+'"]')
    const allowed=()=>{bind.disabled=!isText(field.value,120)||dyn(field.value)}
    field.addEventListener('input',allowed);allowed()
   }
  }
 }
 function fieldControl(p,d,id){
  const cfg=d.type==='number'?{min:d.min,max:d.max}:{length:120}
  const title='默认值 · '+d.label
  return control(p,title,d.default,v=>{d.default=v},cfg)
 }
 function fields(){
  if(!entry()){small(form,'当前功能没有可调参数。');return}
  const defs=entry().fields
  if(kind()==='panel'){
   button(form,'新增数字参数',()=>change(()=>{
    let n=1
    while(Object.hasOwn(defs,'number-'+n))n++
    defs['number-'+n]={type:'number',label:'数值 '+n,min:0,max:10000,default:1}
   }),'plus','quiet').disabled=Object.keys(defs).length>=16
   small(form,'在设计中添加计算行即可引用数字参数。')
  }else if(!Object.keys(defs).length)small(form,isCanvas()?'可在设计中将固定文字或字号设为参数。':'此功能未声明参数。')
  for(const [id,d] of Object.entries(entry().fields)){
   const part=el(form,'section','part')
   el(part,'code','',id+' / '+d.type)
   control(part,'参数名称',d.label,v=>{d.label=v},{length:44})
   let value
   if(d.type==='number'){
    control(part,'下限',d.min,v=>{d.min=v;value.min=v},{half:true})
    control(part,'上限',d.max,v=>{d.max=v;value.max=v},{half:true})
   }
   value=fieldControl(part,d,id)
   if(!references(entry().body,id))button(part,'移除未使用参数',()=>change(()=>{delete defs[id]}),'remove','quiet')
  }
 }
 function about(){
  const m=meta()
  label(form,'插件信息')
  el(form,'code','',m.publisherId+'/'+m.pluginId)
  control(form,'名称',m.name,v=>{m.name=v},{length:44})
  control(form,'简介',m.summary,v=>{m.summary=v},{length:160})
  control(form,'版本号',m.version,v=>{m.version=v},{length:17})
  button(form,'递增修订号',()=>change(()=>{
   const parts=m.version.split('.').map(Number)
   if(validVersion(m.version)&&parts[2]<99999){parts[2]++;m.version=parts.join('.')}
  }),'plus','quiet')
  if(entry())control(form,'功能名称',entry().title,v=>{entry().title=v},{length:54})
  label(form,'许可与宿主能力')
  small(form,m.license+' · '+m.offlinePolicy)
  for(const grant of m.requiredCapabilities)el(form,'code','',grant)
  const deps=Object.entries(m.dependencies)
  if(deps.length)label(form,'依赖')
  for(const [key,bounds] of deps)el(form,'code','',key+' ['+bounds.join(', ')+')')
  small(form,'标识、许可与能力沿用原声明。修改已交付的插件时请提高版本号。')
 }
 function layer(targets){
  const item=targets[0],shape=item.shape
  label(form,labels[shape]+'  /  '+String(index+1).padStart(2,'0'))
  const attr=(k,title,cfg)=>property(form,targets,k,title,cfg)
  if(shape==='text')attr('value','文字内容',{bind:true})
  attr('color','颜色',{color:typeof item.color==='string'&&/^#[\da-f]{6}$/i.test(item.color)})
  const coord={min:-8192,max:8192,half:true}
  attr('x','X',coord);attr('y','Y',coord)
  attr('x2','终点 X',coord);attr('y2','终点 Y',coord)
  attr('width','宽度',{min:shape==='text'?1:0,max:8192,half:true})
  attr('height','高度',{min:0,max:8192,half:true})
  attr('radius',shape==='rect'?'圆角':'半径',{min:0,max:8192,half:true,fallback:shape==='rect'?0:undefined})
  attr('stroke','描边',{min:1,max:128,half:true})
  if(shape==='text'){
   attr('align','对齐',{options:{left:'左对齐',center:'居中',right:'右对齐'},fallback:'left'})
   attr('size','字号',{min:6,max:200,bind:true})
  }
  attr('fraction','占比',{min:0,max:1})
  attr('opacity','不透明度 %',{min:0,max:100,fallback:100})
  attr('when','显示条件')
 }
 function properties(){
  const v=kind(),r=recipe(),item=entry()
  if(v==='api'){
   label(form,'对外提供的能力')
   for(const [k,fn] of Object.entries(active().src.provides))chip(form,k,['返回 '+fn.returns,fn.body])
   for(const [k,slot] of Object.entries(active().src.slots))control(form,k+' · 入口名称',slot.title,v=>{slot.title=v},{length:54})
   small(form,'此插件供其他插件引用。打开调用方可预览实际效果。');return
  }
  if(v==='visual.caption'){
   label(form,'字幕样式')
   const attr=(k,t,cfg)=>property(form,[r],k,t,cfg)
   attr('style','样式',{options:{ribbon:'飘带',frame:'边框',line:'下划线'}})
   attr('position','位置',{options:{top:'上方',middle:'居中',bottom:'下方'}})
   attr('size','字号',{min:22,max:68})
   for(const [k,t] of Object.entries({ink:'文字',accent:'强调',backdrop:'衬底'}))attr(k,t,{color:true})
   return
  }
  if(v==='interaction.aggregate'){
   label(form,'分组样式')
   property(form,[r],'style','样式',{options:{bars:'水平条',dots:'点阵',rings:'圆环'}})
   property(form,[r],'showValues','显示数值')
   r.colors.forEach((color,i)=>control(form,'配色 '+(i+1),color,v=>{r.colors[i]=v},{color:true}));return
  }
  const dest=paired().map(body=>Array.isArray(body)?body[index]:body)
  const attr=(k,t,cfg)=>property(form,dest,k,t,cfg)
  if(isCanvas()){layer(dest);return}
  if(v==='sequence'||v==='score.arrangement'){
   label(form,'场次 '+(index+1))
   attr('title','场景名称',{length:54});attr('cue','导演确认点',{length:54})
   dest[0].slots.forEach((slot,i)=>{
    const targets=dest.map(x=>x.slots[i])
    const header=inline(form)
    el(header,'b','','素材位 '+(i+1))
    button(header,'移除素材位 '+(i+1),()=>change(()=>{for(const d of dest)d.slots.splice(i,1)}),'remove','quiet',false)
    property(form,targets,'kind','类型',{options:{video:'视频',image:'图片',audio:'音频'}})
    property(form,targets,'durationMs','时长 ms',{min:1,max:item?1000000:86400000})
   })
   button(form,'新增素材位',()=>change(()=>{for(const d of dest)d.slots.push({kind:'video',durationMs:5000})}),'add','quiet').disabled=dest[0].slots.length>=6
  }else if(v==='agent.dependencies'){
   label(form,'检查项')
   attr('metric','检查范围',{options:metrics});attr('atLeast','触发下限',{min:1,max:86400});attr('label','提示',{length:54})
  }else if(v==='edit'){
   label(form,'时间轴建议')
   attr('gain','音量 %',{min:0,max:200});attr('start','起点 ms',{min:0,max:1000000})
  }else if(v==='text'){
   label(form,'导出格式');attr('line','文本行')
  }else{
   label(form,'结果行 '+(index+1))
   attr('label','显示名称');attr('value','值')
   attr('alert','高亮提醒');attr('when','显示条件')
   button(form,'添加计算行',()=>formula(), 'plus','quiet').disabled=rows().length>=12
  }
  if(item?.via)small(form,'来自 '+item.via)
 }
 function inspect(){
  tabs.replaceChildren();form.replaceChildren()
  if(!entry()&&section==='参数')section='设计'
  for(const title of entry()?['设计','参数','插件']:['设计','插件']){
   const b=button(tabs,title,()=>{section=title;inspect();tabs.querySelector('[aria-pressed=true]').focus()})
   setPressed(b,section===title)
  }
  if(section==='插件')about()
  else if(section==='参数')fields()
  else properties()
  form.scrollTop=0
 }

 function formula(){
  form.replaceChildren();label(form,'添加计算行')
  small(form,'选用当前功能的数字参数，或填入一个整数。')
  const title=el(form,'input');title.setAttribute('aria-label','计算行名称');title.value='新计算'
  const numbers=Object.entries(entry().fields).filter(([,field])=>field.type==='number')
  const available=Object.fromEntries(numbers.map(([k,v])=>['$field.'+k,v.label]))
  function operand(text,n){
   const box=el(form,'div','part')
   const menu=options(box,text,{...available,number:'固定数字'},numbers[n]?'$field.'+numbers[n][0]:'number',reveal)
   const input=el(box,'input');input.type='number';input.step=1;input.min=-1000000;input.max=1000000;input.value=n+1
   input.setAttribute('aria-label',text+'常量')
   function reveal(){input.hidden=menu.value!=='number'}
   reveal()
   return ()=>input.hidden?menu.value:input.validity.valid&&input.value!==''?input.valueAsNumber:null
  }
  const left=operand('左值',0),op=options(form,'运算',{'+':'加  +','-':'减  −','*':'乘  ×','/':'除  ÷',min:'取小值',max:'取大值'},'+',()=>{}),right=operand('右值',1)
  const demo=el(form,'output')
  const controls=inline(form)
  button(controls,'取消',inspect)
  const insert=button(controls,'加入结果',()=>change(()=>{
   for(const dest of paired())dest.push({label:title.value,value:[op.value,left(),right()]})
   index=rows().length-1
  }),null,'primary')
  function sync(){
   const a=left(),b=right();insert.disabled=true
   if(!isText(title.value,180)||title.value.startsWith('$')){demo.textContent='请检查名称';return}
   if(a==null||b==null){demo.textContent='请输入有效整数';return}
   try{
    const [res]=evaluate({...entry(),body:[{value:[op.value,a,b]}]})
    demo.textContent='预览　'+showValue(res.value)
    insert.disabled=false
   }catch{demo.textContent='请检查数字，除数不能为零'}
  }
  for(const node of form.querySelectorAll('input,select')){
   node.addEventListener('input',sync);node.addEventListener('change',sync)
  }
  sync();title.select()
 }
 let boxes=[]
 function sampleEnv(){
  if(!isVote())return {progress:position,elapsed:Math.round(position*15000),duration:15000}
  const count=counts[focusVote],total=counts.reduce((a,b)=>a+b,0)
  return {count,total,index:focusVote,options:counts.length,share:total?count/total:0,letter:String.fromCharCode(65+focusVote)}
 }
 function bounds(r){
  if(!r)return null
  const {shape,x,y,x2,y2,width:width0,height,radius,size,stroke=1}=r
  if(shape==='rect')return [x,y,width0,height]
  if(shape==='text'){
   ctx.font='600 '+size+'px system-ui,sans-serif'
   const width=Math.min(width0,ctx.measureText(r.value).width)
   return [x-(r.align==='center'?width/2:r.align==='right'?width:0),y-size*.63,width,size*1.26]
  }
  if(shape==='line')return [Math.min(x,x2)-stroke/2,Math.min(y,y2)-stroke/2,Math.abs(x2-x)+stroke,Math.abs(y2-y)+stroke]
  const d=radius+(shape==='ring'?stroke/2:0)
  return [x-d,y-d,d*2,d*2]
 }
 function draw(){
  const cell=isVote()&&!overview,W=cell?200:1280,H=cell?72:720,s=cell?6:1
  frame.style.setProperty('--aspect',W+'/'+H)
  frame.style.setProperty('--factor',String(W/H))
  frame.dataset.back=background
  canvas.width=W*s;canvas.height=H*s
  canvas.tabIndex=editableCanvas()?0:-1
  canvas.setAttribute('aria-label',isCanvas()?'插件画布，方向键移动选中图层':'样式预览')
  canvas.classList.toggle('movable',editableCanvas())
  if(kind()==='visual.caption')caption(ctx,recipe(),copy)
  else if(kind()==='interaction.aggregate')aggregate(ctx,recipe(),counts)
  else{
   const t={...entry(),body:active().linked[tool].body,view:'canvas'}
   if(isVote()&&overview){drawVote(ctx,t,undefined,counts);return}
   const env=sampleEnv()
   ctx.scale(s,s)
   drawLayers(ctx,t,env)
   if(!editableCanvas())return
   boxes=t.body.map(row=>bounds(evaluate({...t,body:[row]},env)[0]))
   if(boxes[index]){
    const [x,y,w,h]=boxes[index]
    Object.assign(outline.style,{left:x/W*100+'%',top:y/H*100+'%',width:w/W*100+'%',height:h/H*100+'%'})
    outline.hidden=false
   }
  }
 }
 function results(){
  const item=entry(),v=kind()
  const list=el(report,'div','summary')
  const pre=el(list,'div','eyebrow');icon(pre,'layers');el(pre,'span','',point()||'INTERFACES')
  el(list,'h2','',item?.title||meta().name)
  const pair=(k,value,warn)=>{
   const n=el(list,'div','value'+(warn?' warn':''))
   el(n,'span','',k);el(n,'strong','',showValue(value))
  }
  if(v==='api'){
   for(const [k,fn] of Object.entries(active().src.provides))pair(k+' ('+fn.args.map(a=>a.id).join(', ')+')',fn.returns)
   for(const [k,slot] of Object.entries(active().src.slots))pair(k,slot.title)
   return
  }
  if(v==='agent.dependencies'){
   for(const row of checkScene(recipe(),scene))pair(row.label,row.value+(row.matched?' · 待核对':' · 未触发'),row.matched)
   return
  }
  const output=item?evaluate({...active().linked[tool],fields:item.fields},scene):recipe().scenes
  if(v==='panel'){
   for(const r of output)pair(r.label,r.value,r.alert)
   if(!output.length)small(list,'当前样例未触发任何条目。')
  }else if(v==='text')pair('文本行',output.line)
  else if(v==='edit')for(const [k,val] of Object.entries(output))pair(k==='gain'?'音量 %':'起点 ms',scene[k]+' → '+val)
  else for(const row of output)pair(row.title+' · '+row.cue,row.slots.map(s=>s.kind+' '+s.durationMs+' ms').join(' / ')||'无素材位')
 }
 function paint(){
  const visual=isCanvas()||['visual.caption','interaction.aggregate'].includes(kind())
  frame.hidden=!visual;report.hidden=visual;outline.hidden=true;boxes=[]
  report.replaceChildren()
  err=valid()
  try{
   if(visual)draw()
   else results()
  }catch(error){
   err=err||error.message;ctx.clearRect(0,0,canvas.width,canvas.height)
   outline.hidden=true;boxes=[]
  }
  const tip=compare?'正在查看原稿，点「回到编辑」继续':
   editableCanvas()?(!boxes[index]?'当前条件下未显示此图层':canMove()?'拖动或用方向键移动 · Shift × 10 · Esc 取消':'位置由公式驱动，可在参数或源文件中调整'):
   isVote()?'选择单个选项即可移动图层':'仅改当前草稿 · 未安装或启用'
  status(err||tip,!!err)
  footer.textContent=(visual?(isVote()&&!overview?'200 × 72':'1280 × 720')+'  ·  ':'')+'合成预览'
  state()
 }
 function render(){
  ticket=null
  index=fit(index,0,Math.max(0,rows().length-1))
  slots();updateList(true);toolBar();showSamples();inspect();paint()
  const leaf=tree.querySelector('[aria-pressed=true]')
  if(leaf)leaf.scrollIntoView({block:'nearest'})
 }
 function canMove(){
  const row=rows()[index]
  return editableCanvas()&&row&&['x','y','x2','y2'].every(k=>row[k]===undefined||typeof row[k]==='number')
 }
 function coordinate(e){
  const r=canvas.getBoundingClientRect()
  return [(e.clientX-r.left)/r.width*(isVote()?200:1280),(e.clientY-r.top)/r.height*(isVote()?72:720)]
 }
 function moveBy(row,dx,dy){
  for(const axis of ['x','y']){
   const keys=[axis,axis+'2'].filter(k=>row[k]!==undefined)
   const values=keys.map(k=>row[k])
   const delta=fit(Math.round(axis==='x'?dx:dy),-8192-Math.min(...values),8192-Math.max(...values))
   for(const k of keys){
    for(const target of paired())target[index][k]=row[k]+delta
    const prop=form.querySelector('[data-prop="'+k+'"]')
    if(prop)prop.value=row[k]+delta
   }
  }
  paint()
 }
 canvas.onpointerdown=e=>{
  if(!editableCanvas()||e.button!==0||drag)return
  const [x,y]=coordinate(e)
  const hit=boxes.map((b,i)=>b&&b[0]-2<=x&&x<=b[0]+b[2]+2&&b[1]-2<=y&&y<=b[1]+b[3]+2?i:-1).filter(i=>i>=0)
  if(!hit.length)return
  select(hit.at(-1))
  canvas.focus({preventScroll:true})
  if(!canMove())return
  drag={snap:snapshot(),item:clone(rows()[index]),x,y,id:e.pointerId}
  canvas.setPointerCapture(e.pointerId)
 }
 canvas.onpointermove=e=>{
  if(e.pointerId!==drag?.id)return
  const [x,y]=coordinate(e)
  moveBy(drag.item,x-drag.x,y-drag.y)
 }
 function finish(cancel){
  if(!drag)return
  const {snap,id}=drag;drag=null
  if(canvas.hasPointerCapture(id))canvas.releasePointerCapture(id)
  if(cancel){doc=snap.doc;inspect()}
  else if(encoded(snap.doc.src)!==encoded(doc.src))remember(snap)
  paint()
 }
 canvas.onpointerup=e=>{if(e.pointerId===drag?.id)finish(false)}
 canvas.onlostpointercapture=canvas.onpointercancel=e=>{if(e.pointerId===drag?.id)finish(true)}
 base.onkeydown=e=>{
  if(e.isComposing)return
  if(e.key==='Escape'&&drag){e.preventDefault();e.stopPropagation();finish(true);return}
  if(e.target.matches('input,select,textarea'))return
  if((e.ctrlKey||e.metaKey)&&['z','y'].includes(e.key.toLowerCase())){
   e.preventDefault()
   if(e.shiftKey||e.key.toLowerCase()==='y')travel(future,past)
   else travel(past,future)
  }
  const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}[e.key]
  if(e.target===canvas&&delta&&canMove()&&!drag){
   e.preventDefault()
   remember(snapshot());moveBy(clone(rows()[index]),...delta.map(v=>v*(e.shiftKey?10:1)))
  }
 }
 coast();render()
 return {quit,dispose(){window.removeEventListener('beforeunload',before);base.remove()}}
}
