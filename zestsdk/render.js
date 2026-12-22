// Trusted, fixed renderers. Plugins supply validated data only.
// The host supplies an isolated drawing surface, never DOM or application state.
function card(ctx,x,y,w,h,r,color){
 ctx.fillStyle=color
 ctx.beginPath()
 ctx.roundRect(x,y,w,h,r)
 ctx.fill()
}

export function caption(ctx,recipe,text){
 if(!text)return
 const {size,position,ink,accent,backdrop,style}=recipe
 const y={top:112,middle:360,bottom:604}[position]
 const rows=Array.from(text).slice(0,120)
 ctx.save()
 try{
  ctx.scale(ctx.canvas.width/1280,ctx.canvas.height/720)
  ctx.textAlign='center'
  ctx.textBaseline='middle'
  ctx.font='600 '+size+'px system-ui, sans-serif'
  const label=rows.join('')
  const lines=ctx.measureText(label).width>1090?
   [rows.slice(0,Math.ceil(rows.length/2)).join(''),rows.slice(Math.ceil(rows.length/2)).join('')]:[label]
  const w=Math.min(1168,Math.max(...lines.map(v=>ctx.measureText(v).width),150)+84)
  const h=size*1.22*lines.length+32,x=(1280-w)/2,t=y-h/2
  card(ctx,x,t,w,h,style==='ribbon'?h/2:8,backdrop+'eb')
  if(style==='frame'){
   for(const [px,py,side,down] of [[x,t,1,1],[x+w,t+h,-1,-1]]){
    ctx.beginPath()
    ctx.moveTo(px,py+down*22)
    ctx.lineTo(px,py)
    ctx.lineTo(px+side*46,py)
    ctx.strokeStyle=accent
    ctx.lineWidth=4
    ctx.stroke()
   }
  }else if(style==='line')card(ctx,x+20,t+h-4,w-40,4,2,accent)
  else for(const nx of [x+23,x+w-33])card(ctx,nx,y-5,10,10,5,accent)
  ctx.fillStyle=ink
  lines.forEach((line,i)=>ctx.fillText(line,640,y+(i-(lines.length-1)/2)*size*1.22,w-78))
 }finally{ctx.restore()}
}

// Only counts the host already made public are accepted. No participant data.
export function aggregate(ctx,recipe,counts){
 if(!Array.isArray(counts)||counts.length<2||counts.length>12||
    !counts.every(x=>Number.isSafeInteger(x)&&x>=0))return
 const total=counts.reduce((a,b)=>a+b,0)
 const w=Math.min(1120,counts.length*202),left=(1280-w)/2,span=w/counts.length
 ctx.save()
 try{
  ctx.scale(ctx.canvas.width/1280,ctx.canvas.height/720)
  card(ctx,left,12,w,62,18,'#0c152af2')
  ctx.textBaseline='middle'
  ctx.textAlign='center'
  counts.forEach((count,i)=>{
   const color=recipe.colors[i%recipe.colors.length]
   const share=total?count/total:0
   const x=left+span*(i+.5),y=43
   const letter=String.fromCharCode(65+i)
   ctx.font='bold 18px system-ui,sans-serif'
   ctx.fillStyle=color
   ctx.fillText(letter,x-span*.34,y)
   if(recipe.style==='rings'){
    ctx.lineWidth=5
    for(const [progress,stroke] of [[1,'#34425a'],[share,color]]){
     ctx.beginPath()
     ctx.arc(x,y,19,-Math.PI/2,(progress*2-.5)*Math.PI)
     ctx.strokeStyle=stroke
     ctx.stroke()
    }
   }else{
    const width=span*.43,n=Math.min(9,Math.floor(width/7))
    if(recipe.style==='dots'){
     for(let j=0;j<n;j++)card(ctx,x-width/2+j*width/n,y-3,6,6,3,j<Math.round(n*share)?color:'#35425c')
    }else{
     card(ctx,x-width/2,y-4,width,8,4,'#35425c')
     if(share)card(ctx,x-width/2,y-4,width*share,8,4,color)
    }
   }
   if(recipe.showValues){
    ctx.fillStyle='#fff'
    ctx.fillText(String(count),x+span*.34,y,span*.22)
   }
  })
 }finally{ctx.restore()}
}

export function checkScene(recipe,metrics){
 return recipe.rules.map(({metric,atLeast,label})=>{
  const value=metrics[metric]
  return {metric,label,value,matched:Number.isFinite(value)?value>=atLeast:null}
 })
}
