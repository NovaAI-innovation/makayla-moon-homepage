const $=s=>document.querySelector(s)
const titles={home:'Home',platforms:'Platforms',services:'Services',etiquette:'Etiquette'}
const labels={location:'Entry and home location',bio:'Home introduction',gallery:'Gallery subtitle',services:'Services introduction',etiquette:'Etiquette introduction'}
const uid=()=> 'p'+crypto.randomUUID().replaceAll('-','')
const number=i=>String(i+1).padStart(2,'0')
const current=()=>draft.sets[index]
const first=()=>Object.keys(draft.photos)[0]
const root=$('#workspace')
let draft=content,index=0,tab='galleryCms',photoId='p0',db,saveTimer,rev=0,toast,action,adding=false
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
  const req=indexedDB.open('makayla-moon-studio-1',2)
  req.onupgradeneeded=()=>{
   const store=req.result
   if(!store.objectStoreNames.contains('drafts'))store.createObjectStore('drafts')
  }
  req.onerror=()=>ready()
  req.onsuccess=()=>{
   db=req.result
   const done=()=>ready()
   try{
    const read=db.transaction('drafts').objectStore('drafts').get('draft')
    read.onsuccess=()=>{
     if(read.result){
      draft=read.result
      // Remove the retired page and link while preserving the photo library.
      delete draft.links.Support
      delete draft.slots.booking
      delete draft.palettes.booking
     }
     done()
    }
    read.onerror=()=>{db=null;done()}
   }catch{db=null;done()}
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
 <article><h2>Page text</h2><p>Booking text belongs to the separate booking.html page. Edit it in src/content.json and rebuild.</p><div class="fields">${Object.entries(labels).map(([k,v],i)=>field(v,'copy.'+k,draft.copy[k],[38,90,42][i]||320,i>=3)).join('')}</div>
 <h2>Platforms & links</h2><p>Use a full https:// address. Clear a field to hide that link.</p><div class="fields">${Object.entries(draft.links).map(([k,v])=>field(k,'links.'+k,v,1000)).join('')}</div></article>`
}
function changeSession(next,label){
 session=next
 sessionLabel(label)
 syncSignin()
 if(['galleryCms','linksCms','servicesCms'].includes(tab))render()
}
function backups(){
 return `<aside><h2>Backups</h2><p>Anyone can open Studio. Your draft stays in this browser. Keep your backups private.</p></aside>
 <article><h2>Your local draft</h2><p>Keep one Studio tab open at a time. Automatic saves belong to this browser and can disappear if its data is cleared or the file moves. Save a backup before switching browsers or devices.</p>
 <div class="row">${btn('Download backup','save','','solid')}${btn('Restore backup','restore')}</div>
 <h2>Visitor website</h2><p>Preview checks your public collections, page images, alternative text and links. Export homepage downloads index.html with its photos, fonts and styles. Keep booking.html from the same build beside it. Edit booking text in the project source and rebuild. Exporting leaves the live site unchanged.</p>
 <p>Use sample details only. Booking and scheduling are demonstrations. The supplied pictures, captions and stories are placeholders for review.</p>
 <h2>Photography</h2><p>Use JPEG, PNG or WebP. Studio saves a compressed copy up to 1920 pixels on its longest side. Keep the originals separately. Every image increases the download size, so keep each release curated.</p></article>`
}
// Server-managed gallery is separate from the historical local draft/export tools.
const galleryPath='/v1/studio/content/gallery'
const managedGalleryRef=/^managed-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/
let galleryPreviewUrl=''
function releaseGalleryPreview(){
 if(galleryPreviewUrl)URL.revokeObjectURL(galleryPreviewUrl)
 galleryPreviewUrl=''
}
function bindGalleryPreview(box,form,owner,active){
 const src=form.elements.namedItem('src'),button=box.querySelector('#galleryMediaPreview'),photo=box.querySelector('#galleryMediaImage'),notice=box.querySelector('#galleryMediaStatus')
 let generation=0
 const reset=()=>{
  generation++; releaseGalleryPreview(); photo.hidden=true; photo.removeAttribute('src')
  button.hidden=!managedGalleryRef.test(src.value); button.disabled=false; notice.textContent=''
 }
 src.addEventListener('change',reset)
 button.onclick=async()=>{
  const ref=src.value
  if(!managedGalleryRef.test(ref))return
  reset(); const request= generation
  const current=()=>active()&&button.isConnected&&request===generation
  button.disabled=true; notice.textContent='Loading photo…'
  try{
   const response=await signCall('/v1/studio/media/'+ref,{headers:{authorization:'Bearer '+owner.token},cache:'no-store'})
   if(response.status===401&&current())changeSession(null,'Session expired · sign in again')
   if(!response.ok||response.headers.get('content-type')!=='image/webp')throw Error()
   const blob=await response.blob()
   if(!current())return
   galleryPreviewUrl=URL.createObjectURL(blob); photo.src=galleryPreviewUrl
   await photo.decode()
   if(current()){photo.hidden=false;notice.textContent='Photo preview loaded.'}
  }catch{if(current()){reset();notice.textContent='Photo preview unavailable.'}}
  finally{if(current())button.disabled=false}
 }
 return reset
}
function galleryCms(){return '<article><h2>Published gallery</h2><p>Save a draft first, then publish it. Remove unpublishes without deleting history.</p><div id="galleryCmsBox" role="region" aria-label="Gallery editor">'+(session?'Loading…':'Sign in to manage the gallery.')+'</div></article>'}
async function galleryCall(owner,path,method='GET',body){
 const headers={authorization:'Bearer '+owner.token}
 if(body){headers['content-type']='application/json';headers['idempotency-key']=crypto.randomUUID()}
 const response=await signCall(galleryPath+path,{method,headers,...(body?{body:JSON.stringify(body)}:{})})
 const data=await response.json().catch(()=>null)
 if(response.status===401&&session===owner)changeSession(null,'Session expired · sign in again')
 if(!response.ok||!data)throw Error(data?.error?.message||'Gallery request could not be confirmed')
 return data
}
async function loadGalleryCms(message='',selected=''){
 const box=$('#galleryCmsBox'),owner=session
 if(!box||!owner)return
 const active=()=>box.isConnected&&session===owner
 try{
  const result=await galleryCall(owner,'')
  if(!active())return
  if(!Array.isArray(result.data)||!Array.isArray(result.media))throw Error('Invalid gallery response')
  const items=result.data
  releaseGalleryPreview()
  box.innerHTML='<p role="status" id="galleryCmsStatus"></p><label>Item<select id="galleryCmsItem"><option value="">New item</option>'+items.map(r=>'<option value="'+esc(r.slug)+'">'+esc(r.fields.alt)+' · '+(r.published_fields?'published':'draft')+'</option>').join('')+'</select></label><form id="galleryCmsForm"><label>Managed media<select name="src" required><option value="">Choose media</option>'+result.media.map(m=>'<option>'+esc(m)+'</option>').join('')+'</select></label><label>Alt text<input name="alt" required maxlength="500"></label><label>Caption<textarea name="caption" maxlength="2000"></textarea></label><div class="fields">'+['focus_x','focus_y','order'].map((n,i)=>'<label>'+['Focus X (%)','Focus Y (%)','Order'][i]+'<input type="number" name="'+n+'" min="0" max="'+(i===2?1000000:100)+'" step="1" required value="'+(i===2?0:50)+'"></label>').join('')+'</div><div class="row"><button type="submit">Save draft</button><button type="button" id="galleryPublish">Publish saved draft</button><button type="button" id="galleryRemove">Remove from public gallery</button></div></form><button id="galleryMediaPreview" type="button" hidden>Preview managed photo</button><p id="galleryMediaStatus" role="status"></p><img id="galleryMediaImage" alt="Selected managed photo" style="max-width:min(100%,240px);height:auto" hidden>'
  const status=box.querySelector('#galleryCmsStatus'), select=box.querySelector('#galleryCmsItem'),form=box.querySelector('form')
  const resetPreview=bindGalleryPreview(box,form,owner,active)
  status.textContent=message||(!result.media.length?'No approved media references available.':'')
  const current=()=>items.find(r=>r.slug===select.value)
  const fill=()=>{form.reset();const r=current();if(r)for(const [k,v] of Object.entries(r.fields))if(form.elements.namedItem(k))form.elements.namedItem(k).value=v;box.querySelector('#galleryPublish').disabled=!r;box.querySelector('#galleryRemove').disabled=!r;resetPreview()}
  select.onchange=fill;if(items.some(r=>r.slug===selected))select.value=selected;fill()
  const mutate=async(action)=>{
   const r=current(),slug=r?.slug||crypto.randomUUID(),path=r?'/'+encodeURIComponent(slug):''
   const values=Object.fromEntries(new FormData(form));for(const k of ['focus_x','focus_y','order'])values[k]=Number(values[k])
   const body=action==='save'?{slug,revision:r?.revision||0,fields:values}:{revision:r.revision}
   const buttons=[...box.querySelectorAll('button,select,input,textarea')];buttons.forEach(b=>b.disabled=true)
   status.textContent='Working…'
   try{
    await galleryCall(owner,path+(action==='publish'?'/publish':''),action==='save'?(r?'PATCH':'POST'):action==='publish'?'POST':'DELETE',body)
    if(active())await loadGalleryCms(action==='save'?'Draft saved. Public gallery unchanged.':action==='publish'?'Publication confirmed.':'Removal confirmed.',action==='remove'?'':slug)
   }catch(e){if(active()){status.textContent='Change not confirmed: '+e.message;buttons.forEach(b=>b.disabled=false);box.querySelector('#galleryPublish').disabled=!r;box.querySelector('#galleryRemove').disabled=!r}}
  }
  form.onsubmit=e=>{e.preventDefault();mutate('save')}
  box.querySelector('#galleryPublish').onclick=()=>mutate('publish')
  box.querySelector('#galleryRemove').onclick=()=>{if(confirm('Remove this item from the public gallery?'))mutate('remove')}
 }catch(e){if(active()){box.textContent='Gallery could not load: '+e.message+' ';const b=document.createElement('button');b.textContent='Retry';b.onclick=()=>loadGalleryCms();box.append(b)}}
}
// Server-managed public links mirror the Gallery CMS contract: typed fields, revision check, publish gate.
const linksPath='/v1/studio/content/links'
function linksCms(){return '<article><h2>Public links</h2><p>Save a draft first, then publish it. Visitors see published links only. Remove unpublishes without deleting history.</p><div id="linksCmsBox" role="region" aria-label="Links editor">'+(session?'Loading…':'Sign in to manage public links.')+'</div></article>'}
async function linksCall(owner,path,method='GET',body){
 const headers={authorization:'Bearer '+owner.token}
 if(body){headers['content-type']='application/json';headers['idempotency-key']=crypto.randomUUID()}
 const response=await signCall(linksPath+path,{method,headers,...(body?{body:JSON.stringify(body)}:{})})
 const data=await response.json().catch(()=>null)
 if(response.status===401&&session===owner)changeSession(null,'Session expired · sign in again')
 if(!response.ok||!data)throw Error(data?.error?.message||'Links request could not be confirmed')
 return data
}
async function loadLinksCms(message='',selected=''){
 const box=$('#linksCmsBox'),owner=session
 if(!box||!owner)return
 const active=()=>box.isConnected&&session===owner
 try{
  const result=await linksCall(owner,'')
  if(!active())return
  if(!Array.isArray(result.data))throw Error('Invalid links response')
  const items=result.data
  box.innerHTML='<p role="status" id="linksCmsStatus"></p><label>Link<select id="linksCmsItem"><option value="">New link</option>'+items.map(r=>'<option value="'+esc(r.slug)+'">'+esc(r.fields.platform)+' · '+esc(r.fields.username)+' · '+(r.published_fields?'published':'draft')+'</option>').join('')+'</select></label><form id="linksCmsForm"><label>Platform<input name="platform" required maxlength="80"></label><label>Username<input name="username" required maxlength="80"></label><label>Destination (HTTPS)<input name="url" type="url" required maxlength="2000" placeholder="https://…"></label><label>Description<textarea name="description" maxlength="500"></textarea></label><label>Order<input type="number" name="order" min="0" max="1000000" step="1" required value="0"></label><div class="row"><button type="submit">Save draft</button><button type="button" id="linksPublish">Publish saved draft</button><button type="button" id="linksRemove">Remove from public links</button></div></form>'
  const status=box.querySelector('#linksCmsStatus'), select=box.querySelector('#linksCmsItem'),form=box.querySelector('form')
  status.textContent=message
  const current=()=>items.find(r=>r.slug===select.value)
  const fill=()=>{form.reset();const r=current();if(r)for(const [k,v] of Object.entries(r.fields))if(form.elements.namedItem(k))form.elements.namedItem(k).value=v??'';box.querySelector('#linksPublish').disabled=!r;box.querySelector('#linksRemove').disabled=!r}
  select.onchange=fill;if(items.some(r=>r.slug===selected))select.value=selected;fill()
  const mutate=async(action)=>{
   const r=current(),slug=r?.slug||crypto.randomUUID(),path=r?'/'+encodeURIComponent(slug):''
   const values=Object.fromEntries(new FormData(form));values.order=Number(values.order);if(!values.description)values.description=null
   const body=action==='save'?{slug,revision:r?.revision||0,fields:values}:{revision:r.revision}
   const buttons=[...box.querySelectorAll('button,select,input,textarea')];buttons.forEach(b=>b.disabled=true)
   status.textContent='Working…'
   try{
    await linksCall(owner,path+(action==='publish'?'/publish':''),action==='save'?(r?'PATCH':'POST'):action==='publish'?'POST':'DELETE',body)
    if(active())await loadLinksCms(action==='save'?'Draft saved. Public links unchanged.':action==='publish'?'Publication confirmed.':'Removal confirmed.',action==='remove'?'':slug)
   }catch(e){if(active()){status.textContent='Change not confirmed: '+e.message;buttons.forEach(b=>b.disabled=false);box.querySelector('#linksPublish').disabled=!r;box.querySelector('#linksRemove').disabled=!r}}
  }
  form.onsubmit=e=>{e.preventDefault();mutate('save')}
  box.querySelector('#linksPublish').onclick=()=>mutate('publish')
  box.querySelector('#linksRemove').onclick=()=>{if(confirm('Remove this link from the public page?'))mutate('remove')}
 }catch(e){if(active()){box.textContent='Links could not load: '+e.message+' ';const b=document.createElement('button');b.textContent='Retry';b.onclick=()=>loadLinksCms();box.append(b)}}
}
// Server-managed services mirror the Links CMS contract, with the booking-compatibility rules:
// the slug is the stable public id (service-<n>), the id is never reassigned, and price is
// entered in dollars but stored as integer minor units (architecture contract).
const servicesPath='/v1/studio/content/services'
const SERVICE_GROUPS=['local','stay','remote','travel','vip','custom']
function servicesCms(){return '<article><h2>Services</h2><p>Visitors see published services in the site listings. Save a draft first, then publish it. The service ID never changes, so old booking links keep working.</p><div id="servicesCmsBox" role="region" aria-label="Services editor">'+(session?'Loading…':'Sign in to manage services.')+'</div></article>'}
async function servicesCall(owner,path,method='GET',body){
 const headers={authorization:'Bearer '+owner.token}
 if(body){headers['content-type']='application/json';headers['idempotency-key']=crypto.randomUUID()}
 const response=await signCall(servicesPath+path,{method,headers,...(body?{body:JSON.stringify(body)}:{})})
 const data=await response.json().catch(()=>null)
 if(response.status===401&&session===owner)changeSession(null,'Session expired · sign in again')
 if(!response.ok||!data)throw Error(data?.error?.message||'Services request could not be confirmed')
 return data
}
async function loadServicesCms(message='',keep=''){
 const box=$('#servicesCmsBox'),owner=session
 if(!box||!owner)return
 const active=()=>box.isConnected&&session===owner
 try{
  const result=await servicesCall(owner,'')
  if(!active())return
  if(!Array.isArray(result.data))throw Error('Invalid services response')
  const items=result.data.slice().sort((a,b)=>Number(a.fields.service_id)-Number(b.fields.service_id))
  box.innerHTML='<p role="status" id="servicesCmsStatus"></p><label>Service<select id="servicesCmsItem"><option value="">New service</option>'+items.map(r=>'<option value="'+esc(r.slug)+'">#'+esc(String(r.fields.service_id))+' · '+esc(r.fields.name)+' · '+(r.published_fields?'published':'draft')+'</option>').join('')+'</select></label><form id="servicesCmsForm"><label>Service ID (permanent)<input name="service_id" type="number" min="0" max="999" step="1" required></label><label>Name<input name="name" required maxlength="120"></label><label>Group<select name="group" required>'+SERVICE_GROUPS.map(g=>'<option>'+g+'</option>').join('')+'</select></label><label>Duration<input name="duration" maxlength="40" placeholder="e.g. 2 hours or blank"></label><label>Price in dollars (blank = quote only)<input name="price" type="number" min="0" max="1000000" step="0.01" placeholder="250"></label><label>Note<textarea name="note" maxlength="300"></textarea></label><label>Description<textarea name="description" maxlength="4000" required></textarea></label><label>Details<textarea name="details" maxlength="4000" required></textarea></label><div class="fields"><label class="toggle"><input type="checkbox" name="location" checked>Ask for a location</label><label class="toggle"><input type="checkbox" name="timing" checked>Ask for date and time</label><label>Order<input type="number" name="order" min="0" max="1000000" step="1" required value="0"></label></div><div class="row"><button type="submit">Save draft</button><button type="button" id="servicesPublish">Publish saved draft</button><button type="button" id="servicesRemove">Remove from public services</button></div></form>'
  const status=box.querySelector('#servicesCmsStatus'), select=box.querySelector('#servicesCmsItem'), form=box.querySelector('form')
  status.textContent=message
  const current=()=>items.find(r=>r.slug===select.value)
  const fill=()=>{
   form.reset()
   const r=current()
   if(r)for(const [k,v] of Object.entries(r.fields))if(form.elements.namedItem(k))form.elements.namedItem(k).value=v??''
   // Stored minor units are shown back as dollars.
   if(r&&r.fields.price!=null)form.elements.namedItem('price').value=(Number(r.fields.price)/100).toFixed(2)
   box.querySelector('#servicesPublish').disabled=!r
   box.querySelector('#servicesRemove').disabled=!r
   // The id is the public identity carried by booking links: it can be chosen once, never changed.
   form.elements.namedItem('service_id').readOnly=!!r
  }
  // Keep the worked item selected across a reload, so the form holds its fresh revision.
  if(keep&&items.some(r=>r.slug===keep))select.value=keep
  select.onchange=fill;fill()
  const mutate=async(action)=>{
   const r=current()
   let slug=r?.slug
   const values=Object.fromEntries(new FormData(form))
   for(const k of ['service_id','order'])values[k]=Number(values[k])
   values.price=values.price===''?null:Math.round(Number(values.price)*100)
   values.duration=values.duration||null
   values.note=values.note||null
   values.location=values.location==='on'
   values.timing=values.timing==='on'
   if(!r){
    if(!Number.isInteger(values.service_id)||values.service_id<0){status.textContent='Choose a whole-number service ID.';return}
    slug='service-'+values.service_id
   }
   const body=action==='save'?{slug,revision:r?.revision||0,fields:values}:{revision:r.revision}
   const buttons=[...box.querySelectorAll('button,select,input,textarea')];buttons.forEach(b=>b.disabled=true)
   status.textContent='Working…'
   try{
    const path=r?'/'+encodeURIComponent(slug):''
    const [target,method]=action==='save'?[path,r?'PATCH':'POST']:action==='publish'?[path+'/publish','POST']:[path,'DELETE']
    await servicesCall(owner,target,method,body)
    if(active())await loadServicesCms(action==='save'?'Draft saved. Public services unchanged.':action==='publish'?'Publication confirmed.':'Removal confirmed. This ID stays retired.',action==='remove'?'':slug)
   }catch(e){if(active()){status.textContent='Change not confirmed: '+e.message;buttons.forEach(b=>b.disabled=false);box.querySelector('#servicesPublish').disabled=!r;box.querySelector('#servicesRemove').disabled=!r}}
  }
  form.onsubmit=e=>{e.preventDefault();mutate('save')}
  box.querySelector('#servicesPublish').onclick=()=>mutate('publish')
  box.querySelector('#servicesRemove').onclick=()=>{if(confirm('Remove this service from the public site? Existing links to it will show that it is no longer offered.'))mutate('remove')}
 }catch(e){if(active()){box.textContent='Services could not load: '+e.message+' ';const b=document.createElement('button');b.textContent='Retry';b.onclick=()=>loadServicesCms();box.append(b)}}
}
function render(){
 releaseGalleryPreview()
 root.innerHTML=({sets:collections,library,pages,backup:backups,galleryCms,linksCms,servicesCms})[tab]()
 document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-pressed',String(tab===b.dataset.tab)))
 if(tab==='sets')tones()
 if(tab==='galleryCms')loadGalleryCms()
 if(tab==='linksCms')loadLinksCms()
 if(tab==='servicesCms')loadServicesCms()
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
 if(!b||b.disabled||b.getAttribute('aria-disabled')==='true'||adding)return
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
window.addEventListener('message',e=>{
 if(!$('#live').open||e.source!==$('iframe').contentWindow)return
 const href=e.data?.previewPage
 if(typeof href==='string'&&/^booking\.html(?:\?service=\d+)?$/.test(href)){
  window.open(href,'_blank','noopener,noreferrer')
 }
})
$('#close').onclick=()=>$('#live').close()
$('#live').onclose=()=>$('iframe').removeAttribute('srcdoc')
$('#size').onclick=()=>{$('#size').textContent=$('iframe').classList.toggle('phone')?'Full width':'Phone view'}
$('#export').onclick=()=>{
 try{download('index.html','text/html;charset=utf-8',website());notify('Homepage prepared. Keep booking.html beside index.html. Your live site is unchanged.')}catch(e){notify(e.message)}
}
window.addEventListener('beforeunload',e=>{
 if(adding||$('#state').textContent==='Saving…'){e.preventDefault();e.returnValue=true}
})
// Studio sign-in (FR24, FR30). Email one-time code; no password exists anywhere.
// The session token is held in memory only (architecture D4): a reload signs out.
const runtime=(()=>{try{return JSON.parse(document.getElementById('runtime').textContent)||{}}catch(e){return{}}})()
const API_BASE=String(runtime.api||'').replace(/\/+$/,'')
// Sending a code can outlast the short booking timeout; an abort would wrongly report the API unreachable.
const API_TIMEOUT=Math.max(Number(runtime.timeout)||0,15000)
let session=null,signinStep=''
const sessionLabel=t=>{$('#session').textContent=t}
function syncSignin(){
 const b=$('#signin')
 if(!API_BASE){b.hidden=true;sessionLabel(session?'':'Not signed in · no API is configured');return}
 b.hidden=false
 b.textContent=session?'Sign out':'Sign in'
 b.onclick=session?signOut:()=>signUi('')
}
function signUi(note){
 const d=$('#signinbox'),sent=!!signinStep
 d.innerHTML=`<div class="row spread"><h2>Sign in to Studio</h2><button id="closesign">Close ×</button></div>
 <p>Use the email authorised for Studio. A one-time code is sent to it. No password is stored.</p>
 <p id="signnote" role="status"></p>
 <form id="signform">
 <label>Email<input id="signemail" type="email" required autocomplete="username" ${sent?'readonly':''}></label>
 ${sent?'<label>One-time code<input id="signcode" inputmode="numeric" pattern="[0-9]{4,10}" maxlength="10" required autocomplete="one-time-code"></label>':''}
 <button class="gold" id="signgo">${sent?'Verify and open Studio':'Send the code'}</button></form>`
 $('#signnote').textContent=note||''
 d.onclose=()=>{if(!d.open)d.replaceChildren()}
 d.oncancel=()=>{signinStep=''}
 $('#closesign').onclick=()=>{signinStep='';d.close()}
 $('#signform').onsubmit=async e=>{e.preventDefault();await signIn()}
 if(!d.open)d.showModal()
 $(sent?'#signcode':'#signemail').focus()
}
const signCall=(path,init)=>fetch(API_BASE+path,{...init,signal:AbortSignal.timeout(API_TIMEOUT)})

// Check for magic link token on page load
async function handleMagicLink(){
 const url=new URL(window.location.href)
 const tokenHash=url.searchParams.get('token_hash')
 const legacyToken=url.searchParams.get('token')
 const type=url.searchParams.get('type')
 const token=tokenHash || (type==='email' ? legacyToken : null)

 if(token && (tokenHash || type==='email')){
  // Clean the URL
  url.searchParams.delete('token_hash')
  url.searchParams.delete('token')
  url.searchParams.delete('type')
  window.history.replaceState({},'',url.toString())

  try{
   const res=await signCall('/v1/studio/session',{
    method:'POST',
    headers:{'content-type':'application/json'},
    body:JSON.stringify({email:'',magic_token:token})
   })

   const data=await res.json().catch(()=>({}))

   if(res.ok && data.token){
    changeSession({token:data.token,email:data.email},'Signed in as '+data.email)
    return true
   }
  }catch(e){
   console.error('Magic link exchange failed:',e)
  }
 }
 return false
}

function signIn(){
 const go=$('#signgo');go.disabled=true
 const email=$('#signemail').value.trim()
 const currentForm=()=>$('#signinbox').open&&go.isConnected
 const body=signinStep?{email,code:$('#signcode').value.trim()}:{email}
 return signCall('/v1/studio/session',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)})
 .then(async res=>{
  const data=await res.json().catch(()=>({}))
  if(!currentForm())return
  if(res.status===401&&signinStep){$('#signnote').textContent='That code is not valid or has expired. Check the newest message and try again.';return}
  if(!res.ok){
   $('#signnote').textContent=res.status===429?'Too many attempts. Wait a few minutes, then close this and start again.'
    :((data&&data.error&&data.error.message)||'Sign-in was refused.')
   return
  }
  if(!signinStep){signinStep='code';signUi('A magic link was sent. Check your email and click the link, or enter the code below.');$('#signemail').value=email;return}
  if(typeof data.token!=='string'||!data.token.trim()){$('#signnote').textContent='No session received. Please try again.';return}
  signinStep='';$('#signinbox').close()
  changeSession({token:data.token,email:data.email||email},'Signed in as '+(data.email||email))
 })
 .catch(()=>{if(currentForm())$('#signnote').textContent='Could not reach the API. Nothing changed. Check the connection and retry.'})
 .finally(()=>{go.disabled=false})
}
function signOut(){
 const t=session.token
 changeSession(null,'Signed out on this device · local draft only')
 return signCall('/v1/studio/session',{method:'DELETE',headers:{authorization:'Bearer '+t}})
 .catch(()=>null)
}
function signUi(note){
 const d=$('#signinbox'),sent=!!signinStep
 d.innerHTML=`<div class="row spread"><h2>Sign in to Studio</h2><button id="closesign">Close ×</button></div>
 <p>Use the email authorised for Studio. A magic link is sent to it. No password is stored.</p>
 <p id="signnote" role="status"></p>
 <form id="signform">
 <label>Email<input id="signemail" type="email" required autocomplete="username" ${sent?'readonly':''}></label>
 ${sent?'<label>One-time code (optional)<input id="signcode" inputmode="numeric" pattern="[0-9]{4,10}" maxlength="10" autocomplete="one-time-code"></label>':''}
 <button class="gold" id="signgo">${sent?'Verify and open Studio':'Send the magic link'}</button></form>`
 $('#signnote').textContent=note||''
 d.onclose=()=>{if(!d.open)d.replaceChildren()}
 d.oncancel=()=>{signinStep=''}
 $('#closesign').onclick=()=>{signinStep='';d.close()}
 $('#signform').onsubmit=async e=>{e.preventDefault();await signIn()}
 if(!d.open)d.showModal()
 $(sent?'#signcode':'#signemail').focus()
}
sessionLabel('Not signed in')
syncSignin()
// Handle magic link before opening draft
handleMagicLink().then(()=>openDraft())
