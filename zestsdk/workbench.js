// A local workspace combines templates prepared by the same typed SDK as the CLI.
// Keep originals and resolved views separate. Nothing from a provider becomes markup.
function workbench(host,payload){
 const native={
  'home.tool':['独立工具','用自己的参数与公式计算结果。','M5 7h14M5 12h14M5 17h14M10 4v6m5-1v6m-7-1v6'],
  'studio.panel':['场次面板','在 Studio 显示当前场的素材和轨道统计。','M3 4h18v16H3zM9 4v16m3-11h6m-6 4h5'],
  'studio.insert':['编排提案','设计一段带素材位和导演确认点的场次。','M3 5h7v6H3zM14 13h7v6h-7zM6 11v5h5m4-10h6m-3-3v6'],
  'studio.timeline':['片段调整','为选中的片段提出起点或音量建议。','M3 5h9v5H3zM9 14h12v5H9zM16 2v20'],
  'project.export':['逐场导出','按场次生成可供编导核对的文本。','M4 3h10l5 5v4m-4 9H4V3m10 0v6h5M9 16h12m-4-4 4 4-4 4'],
  'rehearsal.check':['排练检查','列出缺失、静音和等待项，给导演提示。','M4 6l2 2 4-5m3 3h7M4 14l2 2 4-5m3 3h7M4 21h16'],
  'program.layer':['主画面图层','在画布上排字和绘图，跟随场内时间变化。','M12 3 2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5'],
  'vote.layer':['投票图层','用公开票数或占比设计每个选项的画面。','M4 20V12h4v8zM10 20V4h4v16zM16 20V8h4v12z']
 }
 const wb=el(host,'section','wb')
 const iconFor=path=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="'+path+'"/></svg>'
 wb.innerHTML=`<header><div class="wbWord"><svg class="wbMark" viewBox="0 0 542 542" aria-hidden="true"><defs><linearGradient id="z" x1="0" y1="540" x2="472" y2="-42" gradientUnits="userSpaceOnUse">
      <stop stop-color="#0026fa"/><stop offset=".34" stop-color="#056fff"/><stop offset=".65" stop-color="#0fbdff"/><stop offset="1" stop-color="#acffda"/>
    </linearGradient>
    <linearGradient id="a" x2=".1" y2="1">
      <stop stop-color="#1639a9"/><stop offset=".33" stop-color="#159cf2"/><stop offset="1" stop-color="#0762ff"/>
    </linearGradient>
    <linearGradient id="b" x1=".7" x2=".4" y2="1">
      <stop stop-color="#27cafa"/><stop offset=".65" stop-color="#047dff"/><stop offset="1" stop-color="#042795"/>
    </linearGradient></defs><g><path fill="url(#a)" d="M0 267 C0 301 34 322 63 301 C176 216 303 190 371 75 H274 C232 121 144 159 77 197 L0 235Z"/>
      <path fill="url(#b)" d="M542 275 C542 241 508 220 479 241 C366 326 239 352 171 467 H268 C310 421 398 383 465 345 L542 307Z"/>
      <path fill="url(#z)" d="M0 270 V39 Q0 0 39 0 H503 C528 0 546 20 541 48 C520 162 392 249 293 301 C203 348 140 396 99 465 H465 V286 C465 256 476 232 504 232 C525 232 542 249 542 272 V503 Q542 542 503 542 H39 C14 542 -4 522 1 494 C22 380 150 293 249 241 C339 194 402 146 443 77 H77 V256 C77 286 66 310 38 310 C17 310 0 293 0 270Z"/>
    </g></svg><strong>Zest<span>SDK</span></strong><span class="wbVersion"></span></div>
 <div class="wbState"><i></i> 本机工作台</div></header>
 <section class="wbHero"><div><small>PLUGIN WORKBENCH</small><h1>做一个自己的插件</h1>
 <p>选择功能，组合接口。在设计器里用示例数据预览，随时下载 JSON 源码。</p></div>
 <svg class="wbWave" viewBox="0 -25 460 186" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="wg"><stop stop-color="#2f70ff" stop-opacity="0"/><stop offset=".48" stop-color="#529aff"/><stop offset="1" stop-color="#6fe4d8"/></linearGradient></defs></svg></section>
 <div class="wbBody">
 <section class="wbCatalog"><div class="wbHead"><h2>功能目录</h2><label>${iconFor('M16 16l5 5M3 10a7 7 0 1 0 14 0 7 7 0 1 0-14 0')}
 <input type="search" aria-label="搜索功能或接口" placeholder="搜索功能或接口" autocomplete="off"></label></div>
 <section data-pool="own"><h3>本稿提供的接口</h3><div class="wbChoices"></div></section>
 <section data-pool="local"><h3>来自本地插件</h3><div class="wbChoices"></div></section>
 <section data-pool="native"><h3>ZestLab 宿主入口</h3><div class="wbChoices"></div></section>
 <p data-no hidden>没找到匹配项。可以试试接口名或作者标识。</p>
 <details><summary>如何接入自己定义的接口？</summary>
 <p>新建此页面时用 <code>--with</code> 指定已校验的提供方包及其依赖。还可以从自己设计的结果行提取函数。</p>
 <pre>python3 -m zestsdk workbench desk.html --with provider.zplug
python3 -m zestsdk expose draft.json</pre></details>
 </section>
 <aside><div class="wbHead"><h2>插件草稿</h2><code class="wbDraft"></code></div>
 <label>名称<input data-display autocomplete="off" value="我的舞台工具" maxlength="44"></label>
 <label>作者 / 插件标识<input data-key autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="65" value="demo/my-tool"></label>
 <small data-identity>使用自己的小写标识，可包含数字和连字符。</small>
 <section class="wbSelected"><div class="wbHead"><b>已选功能</b><small aria-live="polite" data-count></small></div><ol></ol></section>
 <details class="wbReview"><summary>声明与依赖</summary><div data-grants></div></details>
 <div class="wbActions"><p class="wbWarn" role="alert" hidden></p>
 <button type="button" class="wbGo">进入设计器 ${iconFor('M4 12h16m-7-7 7 7-7 7')}</button>
 <button type="button" class="wbSave">下载 JSON 草稿</button></div>
 <small>草稿仅留在本页。下载后请用 SDK 校验。本页不安装插件，也不连接演出。</small></aside>
 </div><footer>ZestSDK　/　开发者预览　 ·　本地合成数据</footer>`
 const q=s=>wb.querySelector(s)
 for(let i=0;i<26;i++){
  const path=document.createElementNS('http://www.w3.org/2000/svg','path')
  path.setAttribute('d','M0 '+(70+i*2)+' C127 '+(45-i*3)+' 135 '+(179+i)+' 245 '+(76-i*1.8)+' S395 '+(125+i*3)+' 486 '+(30+i*1.7))
  path.setAttribute('fill','none');path.setAttribute('stroke','url(#wg)');path.setAttribute('stroke-opacity',String(.45+i*.015))
  q('.wbWave').append(path)
 }
 q('.wbVersion').textContent='v'+payload.version
 const display=q('[data-display]'),author=q('[data-key]'),query=q('[type=search]')
 const go=q('.wbGo'),save=q('.wbSave'),warning=q('.wbWarn'),policy=q('[data-grants]')
 const selected=new Set(),edits=new Map(),cards=[]
 const base=payload.base?clone(payload.base):null
 const fixed=base?.source.contributes.length||0
 let meta=base?.source.manifest||null,pending=false
 const used=new Set()
 if(base){
  author.value=base.key;author.readOnly=true;display.value=meta.name
  q('.wbHero h1').textContent='继续编辑插件'
  q('.wbHero p').textContent='原有功能已保留。可从目录添加新功能，或直接打开设计器修改。'
  q('[data-identity]').textContent='沿用原标识与许可 · '+meta.license
  q('.wbSelected b').textContent='功能列表'
  q('.wbSave').textContent='另存 JSON 草稿'
  for(const id of [...Object.keys(base.source.provides),...Object.keys(base.source.slots),
   ...base.source.contributes.map(item=>item.id)])used.add(id)
 }
 function unique(name){
  let id=name
  for(let i=2;used.has(id);i++)id=name+'-'+i
  used.add(id)
  return id
 }
 const parts=payload.rows.map((row,i)=>{
  const local=row.kind!=='native',port=row.entry.port
  const [name,help,path]=native[port]
  const title=local?row.entry.title:name
  const id=unique(local?'service-'+(i+1):port.replace('.','-'))
  const part={...row,id,title}
  const pool=row.own?'own':local?'local':'native'
  const area=q('[data-pool="'+pool+'"] .wbChoices')
  const b=el(area,'button','wbTile')
  b.type='button';b.dataset.using=row.key;b.setAttribute('aria-pressed','false')
  const top=el(b,'span','wbTileTitle')
  top.innerHTML=iconFor(local?'M8 8l-5 4 5 4m8-8 5 4-5 4M14 4l-4 16':path)
  el(top,'b','',title);el(top,'i','','+')
  el(b,'code','',row.key)
  const hint=(row.kind==='function'?'计算函数':'自定义接口')+'　/　'+name
  const desc=row.cycle?'已依赖本稿，无法反向引用':row.own?hint:local?hint+'　·　v'+row.version:help
  el(b,'span','wbDesc',desc)
  if(row.own&&row.kind==='function'){
   const fn=base.source.provides[row.key.split('#')[1]]
   el(b,'code','wbSignature','('+fn.args.map(arg=>arg.id).join(', ')+') → '+fn.returns)
  }
  b.onclick=()=>{
   if(selected.has(part))selected.delete(part)
   else if(fixed+selected.size<12)selected.add(part)
   changed()
  }
  cards.push({b,term:[row.key,title,name,desc].join(' ').toLowerCase()})
  return part
 })
 function changed(){pending=true;sync()}
 function search(){
  const term=query.value.trim().toLowerCase()
  for(const {b,term:match} of cards)b.hidden=!match.includes(term)
  for(const section of wb.querySelectorAll('[data-pool]'))section.hidden=!section.querySelector('button:not([hidden])')
  q('[data-no]').hidden=cards.some(c=>!c.b.hidden)
 }
 function buildDraft(){
  const id=author.value.trim(),name=display.value.trim()
  if(!/^[a-z][a-z0-9-]{0,31}\/[a-z][a-z0-9-]{0,31}$/.test(id)||id.startsWith('zestlab/')||id.split('/').some(s=>/^(constructor|prototype)$/.test(s)))
   throw Error('标识示例 band/harbor。两段分别以小写字母开头，长度不超过 32。请使用自己的作者标识。')
  if(base?id!==base.key:payload.inventory.includes(id))throw Error(base?'请保留原稿的插件标识。':'此标识已用于随页提供的插件，请使用新的标识。')
  if(!isText(name,44))throw Error('请填写 1 到 44 字的插件名称。')
  const list=[...selected],live=list.find(r=>r.live)||base?.source.manifest.offlinePolicy==='required'&&{key:'本稿的演出配置'}
  if(live&&base?.blocked.length)throw Error(base.blocked.join('、')+' 仅限编辑使用，请将演出图层放在独立插件里。')
  const editor=list.find(r=>!r.compatible)
  if(live&&editor)throw Error(editor.key+' 仅供编辑使用。请与 '+live.key+' 分开制作。')
  if(list.reduce((n,r)=>n+r.cost,base?.cost||0)>4096)throw Error('组合的计算量过大，请减少功能。')
  const [publisherId,pluginId]=id.split('/')
  const source=base?clone(base.source):{manifest:{schemaVersion:2,publisherId,pluginId,
   license:'LicenseRef-Private',dependencies:{},hostApiRange:[payload.host,'2.0.0'],
   requiredCapabilities:[],offlinePolicy:'edit-only'},contributes:[],provides:{},slots:{}}
  const {manifest,contributes}=source,linked=base?clone(base.tools):[]
  manifest.name=name;manifest.version=meta?.version||'0.1.0'
  manifest.summary=meta?.summary||'为演出定制的本机工具。'
  if(live)manifest.offlinePolicy='required'
  if(list.length){
   Object.assign(manifest.dependencies,...list.map(s=>s.dependencies))
   if(Object.keys(manifest.dependencies).length>12)throw Error('直接依赖最多 12 项，请减少提供者。')
   manifest.requiredCapabilities=[...new Set([...manifest.requiredCapabilities,...list.flatMap(s=>s.grants)])].sort()
  }
  for(const part of list){
   const edit=edits.get(part.key),title=edit?.entry.title||part.title
   contributes.push({...clone(edit?.entry||part.entry),id:part.id,title})
   linked.push({...clone(edit?.tool||part.tool),id:part.id,title,plugin:id})
  }
  if(bytes(encoded(source))>65536-192||bytes(encoded(linked))>98304)throw Error('数据超出设计器预算，请拆分功能。')
  return {source,linked}
 }
 function sync(){
  const count=fixed+selected.size
  q('[data-count]').textContent=count+' / 12'
  q('.wbDraft').textContent='v'+(meta?.version||'0.1.0')
  cards.forEach(({b},i)=>{
   const chosen=selected.has(parts[i])
   b.setAttribute('aria-pressed',String(chosen));b.querySelector('i').textContent=chosen?'✓':'+'
   b.disabled=!!parts[i].cycle||(!chosen&&count>=12)
  })
  const ul=q('.wbSelected ol')
  ul.replaceChildren()
  for(const [index,existing] of (base?.source.contributes||[]).entries()){
   const item=el(ul,'li','wbOriginal')
   const link=el(item,'button','wbEdit')
   link.setAttribute('type','button')
   link.setAttribute('aria-label','编辑 '+existing.title+' · '+existing.id)
   link.onclick=()=>open(index)
   el(link,'span','',existing.title)
   el(link,'code','',existing.id+' · '+existing.port)
   el(item,'small','','原有')
  }
  if(!count)el(ul,'li','wbHelp',base?'当前只提供接口。选择本稿的函数或接口，即可添加一个使用它的功能。':'从目录选一项或多项，按选择顺序编排。')
  for(const part of selected){
   const item=el(ul,'li')
   const title=edits.get(part.key)?.entry.title||part.title
   const info=el(item,'span','',title)
   el(info,'code','',part.key)
   const remove=el(item,'button','','×')
   remove.type='button';remove.setAttribute('aria-label','移除 '+title)
   remove.onclick=()=>{
    selected.delete(part);changed()
    const source=cards[parts.indexOf(part)].b
    ;(source.hidden?query:source).focus()
   }
  }
  policy.replaceChildren()
  q('.wbReview').hidden=!count&&!base
  warning.hidden=true
  try{
   const {manifest:m}=buildDraft().source
   el(policy,'p','',m.license+' · '+(m.offlinePolicy==='required'?'须核对演出锁':'仅供编辑'))
   el(policy,'code','',m.requiredCapabilities.join('  ·  ')||'无需宿主能力')
   if(base){
    const added=m.requiredCapabilities.filter(c=>!base.source.manifest.requiredCapabilities.includes(c))
    if(added.length)el(policy,'p','wbDelta','新增能力 · '+added.join('  ·  '))
   }
   for(const [provider,v] of Object.entries(m.dependencies))el(policy,'code','',provider+' ['+v.join(', ')+')')
  }catch(err){warning.textContent=err.message;warning.hidden=false}
  go.disabled=save.disabled=(!count&&!base)||!warning.hidden
  for(const b of ul.querySelectorAll('.wbEdit'))b.disabled=go.disabled
 }
 function download(){
  const data=buildDraft().source
  const pretty=JSON.stringify(data,null,2)+'\n'
  const a=el(wb,'a');a.hidden=true
  a.href=URL.createObjectURL(new Blob([bytes(pretty)<=65536?pretty:encoded(data)],{type:'application/json'}))
  a.download=data.manifest.pluginId+'-'+data.manifest.version+(base?'.draft':'')+'.json'
  a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  pending=false
 }
 function open(startAt=null){
  const {source,linked}=buildDraft()
  const chosen=[...selected]
  const pos=window.scrollY
  wb.hidden=true
  window.scrollTo(0,0)
  const editor=design(host,source,linked,{
   startAt,
   apply(src,compiled){
    if(base){
     base.source.contributes=src.contributes.slice(0,fixed)
     base.tools=compiled.slice(0,fixed)
     base.source.slots=src.slots
    }
    chosen.forEach((item,i)=>edits.set(item.key,{entry:src.contributes[fixed+i],tool:compiled[fixed+i]}))
    meta=src.manifest;display.value=meta.name;pending=true
    close()
   },close
  })
  function close(){
   editor.dispose();wb.hidden=false;sync()
   window.scrollTo(0,pos)
   const previous=Number.isInteger(startAt)?q('ol').querySelectorAll('.wbEdit')[startAt]:go
   ;(previous||go).focus({preventScroll:true})
  }
  host.querySelector('.zd').focus()
 }
 go.onclick=()=>open();save.onclick=download
 query.oninput=search;author.oninput=display.oninput=changed
 window.addEventListener('beforeunload',e=>{if(pending){e.preventDefault();e.returnValue=''}})
 search();sync()
}
