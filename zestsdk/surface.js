// Evaluates linked scalar expressions. No property traversal, script source or IO.
function invalid(reason='插件数据不可用'){throw Error(reason)}
function scalar(v){
 if(typeof v==='number'&&Number.isFinite(v)&&Math.abs(v)<=1e12||typeof v==='string'&&v.length<=512||typeof v==='boolean')return v
 return invalid('计算结果缺失或超过范围')
}
function value(expr,env,limit){
 if(--limit.left<0)return invalid('表达式超过预算')
 if(!Array.isArray(expr)){
  if(typeof expr==='string'&&expr.startsWith('$')){
   const k=expr.slice(1)
   if(!Object.hasOwn(env,k))return invalid('缺少所需数据')
   return scalar(env[k])
  }
  return scalar(expr)
 }
 const [op,...xs]=expr
 const sub=e=>value(e,env,limit)
 if(op==='if')return sub(xs[0])?sub(xs[1]):sub(xs[2])
 if(op==='and')return sub(xs[0])&&sub(xs[1])
 if(op==='or')return sub(xs[0])||sub(xs[1])
 const args=xs.map(sub),[a,b]=args
 switch(op){
  case '+':return scalar(a+b)
  case '-':return scalar(a-b)
  case '*':return scalar(a*b)
  case '/':return scalar(a/b)
  case '%':return scalar(a%b)
  case 'round':return Math.round(a)
  case 'floor':return Math.floor(a)
  case 'ceil':return Math.ceil(a)
  case 'abs':return Math.abs(a)
  case 'max':return Math.max(a,b)
  case 'min':return Math.min(a,b)
  case '==':return a===b
  case '!=':return a!==b
  case '>':return a>b
  case '<':return a<b
  case '>=':return a>=b
  case '<=':return a<=b
  case 'not':return !a
  case 'concat':return scalar(args.join(''))
  default:return invalid()
 }
}

export function defaults(tool){
 return Object.fromEntries(Object.entries(tool.fields).map(([k,r])=>[k,r.default]))
}

export function evaluate(tool,input={},params=defaults(tool)){
 const env={...input},limit={left:4096}
 for(const [id,def] of Object.entries(tool.fields)){
  const v=params[id]
  if(typeof v!==def.type||def.type==='number'&&(!Number.isSafeInteger(v)||v<def.min||v>def.max)||
     def.type==='string'&&(!v.trim()||v!==v.trim()||[...v].length>120||/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]/u.test(v)))return invalid('请核对「'+def.label+'」的取值')
  env['field.'+id]=v
 }
 const run=e=>value(e,env,limit)
 const make=row=>{
  if(row.when!==undefined&&!run(row.when))return null
  const obj={}
  for(const [k,v] of Object.entries(row))if(k!=='when'){
   obj[k]=k==='slots'?v.map(make):run(v)
  }
  return obj
 }
 const items=Array.isArray(tool.body)?tool.body.map(make).filter(Boolean):make(tool.body)
 if(tool.view==='sequence'){
  for(const row of items){
   for(const s of [row.title,row.cue])if(!s.trim()||[...s].length>54||/[\/\\\p{Cc}]/u.test(s))return invalid('场景或确认点名称无效')
   for(const x of row.slots)if(!Number.isSafeInteger(x.durationMs)||x.durationMs<1||x.durationMs>86400000)return invalid('请核对素材时长')
  }
 }
 if(tool.view==='edit'){
  for(const [k,v] of Object.entries(items)){
   if(!Number.isSafeInteger(v)||v<0||v>(k==='gain'?200:86400000-input.length))return invalid('建议的起点或音量超出范围')
  }
 }
 return items
}

// Draw into a host-owned, disposable 2D surface. Clip each contribution to its bounds.
export function drawLayers(ctx,tool,env,settings){
 const rows=evaluate(tool,env,settings)
 for(const item of rows){
  const {x,y,shape,color,radius=0,stroke=1,width=0,height=0,opacity=100}=item
  if(!/^#[0-9a-f]{6}$/i.test(color)||Object.values(item).some(v=>typeof v==='number'&&Math.abs(v)>8192)||
     width<0||height<0||radius<0||stroke<=0||stroke>128||opacity<0||opacity>100)return invalid('请核对图形的坐标、颜色与大小')
  ctx.save()
  try{
   ctx.globalAlpha=opacity/100
   ctx.fillStyle=color;ctx.strokeStyle=color;ctx.lineWidth=stroke
   ctx.beginPath()
   if(shape==='rect'){ctx.roundRect(x,y,width,height,radius);ctx.fill()}
   else if(shape==='line'){ctx.moveTo(x,y);ctx.lineTo(item.x2,item.y2);ctx.stroke()}
   else if(shape==='circle'){ctx.arc(x,y,radius,0,2*Math.PI);ctx.fill()}
   else if(shape==='ring'){
    const fraction=Math.max(0,Math.min(item.fraction,1))
    ctx.arc(x,y,radius,-Math.PI/2,Math.PI*(2*fraction-.5));ctx.stroke()
   }else if(shape==='text'){
    if(item.size<6||item.size>200||width<1)return invalid('请核对文字大小与宽度')
    ctx.font='600 '+item.size+'px system-ui,sans-serif'
    ctx.textAlign=item.align||'left'
    ctx.textBaseline='middle'
    ctx.fillText(item.value,x,y,width)
   }
  }finally{ctx.restore()}
 }
 return rows.length
}

export function drawProgram(ctx,tool,settings,elapsed,duration){
 ctx.save()
 try{
  ctx.scale(ctx.canvas.width/1280,ctx.canvas.height/720)
  return drawLayers(ctx,tool,{elapsed,duration,progress:duration?Math.min(1,elapsed/duration):0},settings)
 }finally{ctx.restore()}
}

export function drawVote(ctx,tool,settings,counts){
 if(!Array.isArray(counts)||counts.length<2||counts.length>12||!counts.every(n=>Number.isSafeInteger(n)&&n>=0))return
 const total=counts.reduce((n,v)=>n+v,0),options=counts.length
 const scale=Math.min(1,1120/(200*options))
 ctx.save()
 try{
  ctx.scale(ctx.canvas.width/1280,ctx.canvas.height/720)
  ctx.translate(640-options*100*scale,44-36*scale)
  ctx.scale(scale,scale)
  counts.forEach((count,i)=>{
   ctx.save()
   try{
    ctx.translate(i*200,0)
    ctx.beginPath();ctx.rect(0,0,200,72);ctx.clip()
    drawLayers(ctx,tool,{count,total,options,index:i,letter:String.fromCharCode(i+65),share:total?count/total:0},settings)
   }finally{ctx.restore()}
  })
 }finally{ctx.restore()}
}

// The fields are created by the trusted host. Input changes only update the preview.
export function fieldsFor(root,tool,initial,update){
 const read={}
 root.replaceChildren()
 for(const [id,d] of Object.entries(tool.fields)){
  const label=document.createElement('label'),el=document.createElement('input')
  const v=initial?.[id]??d.default
  label.textContent=d.label
  el.name=id
  el.type={boolean:'checkbox',string:'text',number:'number'}[d.type]
  if(d.type==='boolean')el.checked=v
  else el.value=v
  if(d.type==='number'){el.min=d.min;el.max=d.max;el.step=1}
  if(d.type==='string')el.maxLength=120
  read[id]=()=>d.type==='boolean'?el.checked:d.type==='number'?el.valueAsNumber:el.value
  el.addEventListener('input',update)
  label.append(el);root.append(label)
 }
 return ()=>Object.fromEntries(Object.entries(read).map(([k,fn])=>[k,fn()]))
}
