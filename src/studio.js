const $=s=>document.querySelector(s)
const titles={home:'Home',platforms:'Platforms',services:'Services',etiquette:'Etiquette',booking:'Booking'}
const labels={location:'Entry and home location',bio:'Home introduction',gallery:'Gallery subtitle',services:'Services introduction',etiquette:'Etiquette introduction',booking:'Booking introduction'}
const uid=()=> 'p'+crypto.randomUUID().replaceAll('-','')
const number=i=>String(i+1).padStart(2,'0')
const current=()=>draft.sets[index]
const first=()=>Object.keys(draft.photos)[0]
const root=$('#workspace')
let draft=content,index=0,tab='sets',photoId='p0',db,saveTimer,rev=0,toast,action,adding=false
const state=t=>$('#state').textContent=t
function notify(text){
 clearTimeout(toast)
 $('#notice').textContent=text
 $('#notice').hidden=false
 toast=setTimeout(()=>$('#notice').hidden=true,5500)
}
function dirty(){
 const version=++rev
 clearTimeout(saveTimer)
 if(!db){state('Memory only · save a backup');return}
 state('Saving…')
 saveTimer=setTimeout(()=>{
  try{
   const tx=db.transaction('drafts','readwrite')
   tx.oncomplete=()=>{if(rev===version)state('Saved locally')}
   tx.onabort=()=>state('Save failed · back up now')
   tx.objectStore('drafts').put(draft,'draft')
  }catch{state('Save failed · back up now')}
 },180)
}
function openDraft(){
 try{
  const req=indexedDB.open('makayla-moon-studio-1',1)
  req.onupgradeneeded=()=>req.result.createObjectStore('drafts')
  req.onerror=()=>ready()
  req.onsuccess=()=>{
   db=req.result
   const read=db.transaction('drafts').objectStore('drafts').get('draft')
   read.onsuccess=()=>{if(read.result)draft=read.result;ready()}
   read.onerror=()=>{db=null;ready()}
  }
 }catch{ready()}
}
function ready(){
 state(db?'Local draft':'Memory only · save a backup')
 photoId=first()
 render()
}
function download(name,type,body){
 const url=URL.createObjectURL(new Blob([body],{type}))
 const a=document.createElement('a')
 a.href=url;a.download=name;a.click()
 setTimeout(()=>URL.revokeObjectURL(url),30000)
}
function backup(){download('Moon-Studio-'+new Date().toISOString().slice(0,10)+'.json','application/json',JSON.stringify(draft))}
function check(ok,message='This file is not a compatible Studio backup.'){if(!ok)throw new Error(message)}
const textValue=s=>typeof s==='string'&&s.length<=2000
const validLink=s=>{try{return s===''||(/^https:\/\//i.test(s)&&new URL(s).protocol==='https:')}catch{return false}}
// Construct a fresh model. Unknown properties, IDs, URL schemes and markup never become trusted code.
function validate(d,publishing=false){
 check(d?.version===1&&Array.isArray(d.sets)&&d.sets.length)
 const out={version:1,slots:{},palettes:{},copy:{},links:{},sets:[],photos:{}}
 for(const k of Object.keys(labels)){
  check(textValue(d.copy[k]))
  out.copy[k]=d.copy[k]
 }
 for(const k of Object.keys(content.links)){
  const v=d.links[k]
  check(textValue(v))
  if(publishing)check(validLink(v),'Check the '+k+' link under Pages & links. Use https:// or leave it blank.')
  out.links[k]=v
 }
 if(publishing)check(Object.values(out.links).some(Boolean),'Add at least one platform link in Pages & links.')
 const ref=id=>{
  check(typeof id==='string'&&/^p[a-f0-9]{1,40}$/.test(id)&&Object.hasOwn(d.photos,id))
  if(out.photos[id])return id
  const {src,alt,caption,x,y}=d.photos[id]
  check(typeof src==='string'&&/^data:image\/(webp|jpeg|png);base64,[a-z0-9+/]+=*$/i.test(src))
  check([x,y].every(n=>Number.isInteger(n)&&n>=0&&n<=100)&&textValue(alt)&&textValue(caption))
  if(publishing)check(alt.trim(),'Add alternative text in Photo library for '+(caption||'each public photo')+'.')
  out.photos[id]={src,alt,caption,x,y}
  return id
 }
 for(const k of Object.keys(titles)){
  out.slots[k]=ref(d.slots[k])
  check(Object.hasOwn(themes,d.palettes[k]))
  out.palettes[k]=d.palettes[k]
 }
 for(const {title,story,visible,theme,photos} of d.sets){
  if(publishing&&!visible)continue
  check(Array.isArray(photos)&&textValue(title)&&textValue(story)&&typeof visible==='boolean'&&Object.hasOwn(themes,theme))
  if(publishing)check(title.trim()&&photos.length,'Each public collection needs a title and at least one photo. You can also mark it as a draft.')
  out.sets.push({title,story,visible,theme,photos:photos.map(ref)})
 }
 check(out.sets.length,'Choose at least one public collection.')
 if(!publishing)Object.keys(d.photos).forEach(ref)
 return out
}
function website(){
 const data=validate(draft,true)
 return template.replace('@@DATA@@',()=>JSON.stringify(data).replaceAll('<','\\u003c'))
}
function label(c){return esc(c.title||'Untitled')}
function pic(id){
 if(!id)return '<span class="empty">Add a cover</span>'
 const p=draft.photos[id]
 return `<img src="${p.src}" alt="${esc(p.alt)}" loading="lazy" style="object-position:${p.x}% ${p.y}%">`
}
const field=(name,key,value,limit=120,multi=false)=>`<label>${name}${multi?`<textarea rows="3" maxlength="${limit}" data-key="${key}">${esc(value)}</textarea>`:`<input maxlength="${limit}" data-key="${key}" value="${esc(value)}">`}</label>`
const btn=(name,key,i='',cl='',disabled=false)=>`<button class="${cl}" data-act="${key}" data-id="${i}" ${disabled?'disabled':''}>${name}</button>`
function stack(){
 return `<aside><div class="row"><h2>Collections</h2>${btn('+ New','new')}</div><p>First public set leads the gallery.</p>
 ${draft.sets.map((s,i)=>`<button class="setTab" data-act="set" data-id="${i}" aria-pressed="${i===index}">${pic(s.photos[0])}<span><small>${number(i)} &nbsp; ${s.visible?'Public':'Draft'} · ${s.photos.length} photos</small><b>${label(s)}</b></span></button>`).join('')}</aside>`
}
const optionsFor=choice=>Object.entries(themes).map(([id,[name]])=>`<option value="${id}" ${id===choice?'selected':''}>${name}</option>`).join('')
function collections(){
 const s=current()
 return `${stack()}<article>
 <div class="row spread"><div class="row"><label class="toggle"><input type="checkbox" data-key="visible" ${s.visible?'checked':''}>Include in website</label></div>
 <div class="row">${btn('Move up','up','','',!index)}${btn('Down','down','','',index===draft.sets.length-1)}${btn('Remove','removeSet','','danger',draft.sets.length===1)}</div></div>
 <div class="design"><div class="poster" id="poster">${pic(s.photos[0])}<div><small>Collection ${number(index)}</small><h2 id="coverTitle">${label(s)}</h2></div></div>
 <div>${field('Collection title','title',s.title,44)}${field('Opening story','story',s.story,240,true)}
 <label>Colour direction<select data-key="theme">${optionsFor(s.theme)}</select></label>
 <div id="tones"></div></div></div>
 <div class="row spread"><h3>Photographs</h3><div class="row">${btn('From library','choose')}${btn('+ Upload','add','','solid')}</div></div>
 <p>The first photo is the cover. Change captions and focus in the library.</p>
 <div class="film">${s.photos.map((id,i)=>`<div class="frame">${pic(id)}<div><small>${i===0?'Cover':number(i)}</small><b>${esc(draft.photos[id].caption||'Untitled')}</b></div>
 <div class="row">${btn('Edit','edit',id)}${i?btn('Set cover','cover',i):''}${i?btn('←','left',i):''}${i<s.photos.length-1?btn('→','right',i):''}${btn('Detach','detach',i,'danger')}</div></div>`).join('')}</div>
 <p>Draft collections stay out of exports. Shared images still appear wherever they are assigned to a public collection or page.</p></article>`
}
async function tones(){
 const target=$('#tones'),s=current()
 if(!target||!s.photos.length)return
 const stats=await sample(draft.photos[s.photos[0]])
 const {hue,opposite}=palette(s.theme,stats)
 target.innerHTML=`<div class="row"><i style="background:hsl(${hue} 40% 31%)"></i><i style="background:hsl(${opposite} 58% 69%)"></i> ${hue}° / ${opposite}°</div>
 <p>${s.theme==='auto'?'Each frame uses its own pair.':'Fixed hues with light drawn from each frame.'} ${stats.h===null?'Neutral cover.':'Cover hue '+stats.h+'°.'}</p>`
}
function uses(id){
 return [...Object.keys(titles).filter(k=>draft.slots[k]===id).map(k=>titles[k]),...draft.sets.filter(s=>s.photos.includes(id)).map(s=>s.title||'Untitled')]
}
function grid(kind){
 return `<div class="grid">${Object.keys(draft.photos).map((id,i)=>`<button data-act="${kind}" data-id="${id}" aria-label="Photo ${number(i)} ${esc(draft.photos[id].caption)}" aria-pressed="${kind==='select'&&photoId===id}">${pic(id)}<small>${number(i)}</small></button>`).join('')}</div>`
}
function library(){
 const p=draft.photos[photoId]
 return `<aside><div class="row spread"><h2>Library</h2>${btn('+ Upload','upload','','solid')}</div><p>${Object.keys(draft.photos).length} photos · Select to edit</p>${grid('select')}</aside>
 <article><div class="row spread"><h2>Photo details</h2><div class="row">${btn('Replace photo','replace')}${btn('Remove','deletePhoto','','danger',!!uses(photoId).length)}</div></div>
 <p>Changes apply everywhere this image appears. Unassign it before removal.</p>
 <div class="design"><div class="crop">${pic(photoId)}</div><div>
 ${field('Caption','caption',p.caption,100)}${field('Alternative text','alt',p.alt,200,true)}
 <div class="row">${['x','y'].map((k,i)=>`<label>${i?'Vertical':'Horizontal'} focus<input type="range" min="0" max="100" value="${p[k]}" data-key="${k}"></label>`).join('')}</div>
 <div class="wide">${pic(photoId)}</div>
 <p>Used in ${esc(uses(photoId).join(' · ')||'no pages or collections')}</p>
 ${btn('Back to collection','set',index)}</div></div></article>`
}
function pages(){
 return `<aside><h2>Page images</h2><p>Used on the page and in Explore. Choose a colour pair for each page. Gallery follows the featured collection.</p>${Object.entries(titles).map(([k,v])=>`<div class="pageSlot"><button class="setTab" data-act="slot" data-id="${k}">${pic(draft.slots[k])}<span><b>${v}</b><small>Change photo ↗</small></span></button><select aria-label="${v} colour direction" data-key="palettes.${k}">${optionsFor(draft.palettes[k])}</select></div>`).join('')}</aside>
 <article><h2>Page text</h2><div class="fields">${Object.entries(labels).map(([k,v],i)=>field(v,'copy.'+k,draft.copy[k],[38,90,42][i]||320,i>=3)).join('')}</div>
 <h2>Platforms & links</h2><p>Use a full https:// address. Clear a field to hide that link.</p><div class="fields">${Object.entries(draft.links).map(([k,v])=>field(k,'links.'+k,v,1000)).join('')}</div></article>`
}
function backups(){
 return `<aside><h2>Backups</h2><p>Keep Studio and your backups private. Both contain unpublished material.</p></aside>
 <article><h2>Your local draft</h2><p>Keep one Studio tab open at a time. Automatic saves belong to this browser and can disappear if its data is cleared or the file moves. Save a backup before switching browsers or devices.</p>
 <div class="row">${btn('Download backup','save','','solid')}${btn('Restore backup','restore')}</div>
 <h2>Visitor website</h2><p>Preview checks your public collections, page images, alternative text and links. Export website downloads one HTML file with photos, fonts and styles embedded. The newsletter signup is included in the page itself. Signups need the newsletter server. Exporting leaves the live site unchanged.</p>
 <p>Use sample details only. Booking, scheduling and email are demonstrations. The supplied pictures, captions and stories are placeholders for review.</p>
 <h2>Photography</h2><p>Use JPEG, PNG or WebP. Studio saves a compressed copy up to 1920 pixels on its longest side. Keep the originals separately. Every image increases the download size, so keep each release curated.</p></article>`
}
function render(){
 root.innerHTML=({sets:collections,library,pages,backup:backups})[tab]()
 document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-pressed',String(tab===b.dataset.tab)))
 if(tab==='sets')tones()
}
function switchTab(k){tab=k;render();scrollTo(0,0)}
function pick(slot){
 action=slot
 $('#picker').innerHTML=`<div class="row spread"><h2>${slot?'Choose a page image':'Add to collection'}</h2>${btn('Close ×','closePicker')}</div>${grid('pick')}`
 $('#picker').showModal()
}
function move(list,i,j){list.splice(j,0,...list.splice(i,1))}
function upload(kind){
 action=kind
 const input=$('#upload')
 input.multiple=kind!=='replace'
 input.value=''
 input.click()
}
async function importPhoto(file){
 check(['image/jpeg','image/png','image/webp'].includes(file.type),'Select a JPEG, PNG or WebP file.')
 const bitmap=await createImageBitmap(file)
 const scale=Math.min(1,1920/Math.max(bitmap.width,bitmap.height))
 const c=document.createElement('canvas')
 c.width=Math.max(1,Math.round(bitmap.width*scale));c.height=Math.max(1,Math.round(bitmap.height*scale))
 const g=c.getContext('2d')
 g.fillStyle='#10241c';g.fillRect(0,0,c.width,c.height)
 g.drawImage(bitmap,0,0,c.width,c.height)
 bitmap.close()
 const src=c.toDataURL('image/webp',.87)
 check(src.startsWith('data:image/'),'Unable to read photo.')
 return {src,caption:'',alt:'',x:50,y:50}
}
$('#upload').onchange=async e=>{
 const files=Array.from(e.target.files)
 if(!files.length)return
 const mode=action
 if(mode==='replace'&&!confirm('Replace the photo in every assignment? The caption, alternative text and focus will reset.'))return
 adding=true;document.body.inert=true
 let failed=0,added=[]
 for(const [i,file] of files.entries()){
  state(`Reading ${i+1} of ${files.length}`)
  try{
   const p=await importPhoto(file)
   const id=mode==='replace'?photoId:uid()
   draft.photos[id]=p
   if(mode==='add')current().photos.push(id)
   added.push(id)
  }catch{failed++}
 }
 adding=false;document.body.inert=false
 if(added.length){
  photoId=added[0]
  dirty();render()
 }else state('Upload failed')
 notify(`${added.length} loaded. ${failed?failed+' unreadable files. ':''}Add alternative text in Photo library before export.`)
}
$('#restore').onchange=async e=>{
 const file=e.target.files[0]
 if(!file)return
 try{
  const data=validate(JSON.parse(await file.text()))
  state('Checking backup…')
  for(const p of Object.values(data.photos))(await mini(p,16)).close()
  state(db?'Local draft':'Memory only · save a backup')
  if(!confirm('Replace this local draft with the backup? Save the current draft first if you need it.'))return
  draft=data;photoId=first();index=0;dirty();switchTab('sets');notify('Backup restored.')
 }catch{state('Restore failed');notify('Unable to restore. Choose a valid Moon Studio JSON backup.')}
}
document.addEventListener('input',e=>{
 const el=e.target,k=el.dataset.key
 if(!k)return
 const v=el.type==='checkbox'?el.checked:el.type==='range'?Number(el.value):el.value
 if(k.includes('.')){
  const [group,key]=k.split('.')
  draft[group][key]=v
 }else if(tab==='sets'){
  current()[k]=v
  if(k==='title'){
   $('#coverTitle').textContent=v||'Untitled'
   $('.setTab[aria-pressed=true] b').textContent=v||'Untitled'
  }
  if(k==='visible')$('aside').outerHTML=stack()
  if(k==='theme')tones()
 }else{
  const p=draft.photos[photoId]
  p[k]=v
  if(k==='x'||k==='y')document.querySelectorAll('.crop img,.wide img,.grid [aria-pressed=true] img').forEach(img=>img.style.objectPosition=`${p.x}% ${p.y}%`)
 }
 dirty()
})
document.addEventListener('click',e=>{
 const b=e.target.closest('button')
 if(!b||b.disabled||adding)return
 const {act,id,tab:dest}=b.dataset,n=Number(id),s=current()
 if(dest)return switchTab(dest)
 switch(act){
  case 'set':index=n;return switchTab('sets')
  case 'new':draft.sets.push({title:'New collection',theme:'auto',story:'',photos:[],visible:false});index=draft.sets.length-1;scrollTo(0,0);break
  case 'removeSet':
   if(draft.sets.length<=1||!confirm('Remove this collection? Photos remain in the library.'))return
   draft.sets.splice(index,1);index=Math.min(index,draft.sets.length-1);break
  case 'up':move(draft.sets,index,index-1);index--;break
  case 'down':move(draft.sets,index,index+1);index++;break
  case 'cover':move(s.photos,n,0);break
  case 'left':move(s.photos,n,n-1);break
  case 'right':move(s.photos,n,n+1);break
  case 'detach':s.photos.splice(n,1);break
  case 'select':case 'edit':photoId=id;return switchTab('library')
  case 'slot':return pick(id)
  case 'choose':return pick(null)
  case 'closePicker':return $('#picker').close()
  case 'pick':
   if(action)draft.slots[action]=id
   else if(!s.photos.includes(id))s.photos.push(id)
   else {$('#picker').close();return notify('This photograph is already in the collection.')}
   $('#picker').close();break
  case 'deletePhoto':
   if(uses(photoId).length||!confirm('Permanently remove this unassigned image from this local library?'))return
   delete draft.photos[photoId];photoId=first();break
  case 'add':case 'upload':case 'replace':return upload(act)
  case 'save':return backup()
  case 'restore':$('#restore').value='';return $('#restore').click()
  default:return
 }
 dirty();render()
})
$('#preview').onclick=()=>{
 try{$('iframe').srcdoc=website();$('#live').showModal()}catch(e){notify(e.message)}
}
$('#close').onclick=()=>$('#live').close()
$('#live').onclose=()=>$('iframe').removeAttribute('srcdoc')
$('#size').onclick=()=>{$('#size').textContent=$('iframe').classList.toggle('phone')?'Full width':'Phone view'}
$('#export').onclick=()=>{
 try{download('Makayla-Moon-Editorial.html','text/html;charset=utf-8',website());notify('Website file prepared. Your live site is unchanged.')}catch(e){notify(e.message)}
}
window.addEventListener('beforeunload',e=>{
 if(adding||$('#state').textContent==='Saving…'){e.preventDefault();e.returnValue=true}
})
openDraft()
