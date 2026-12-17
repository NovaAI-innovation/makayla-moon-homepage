$('#location').textContent=content.copy.location
const sets=content.sets
function pageId(page){
 if(page==='gallery')return sets[0].photos[0]
 if(page==='letters'){
  const photos=(sets[1]||sets[0]).photos
  return photos[1]||photos[0]
 }
 return content.slots[page]
}
function imageTag(id,eager=false,variant='src'){
 const p=content.photos[id]
 const defer=variant==='portrait'&&p.thumb
 const src=esc(defer?p.thumb:p[variant]||p.src)
 return `<img src="${src}"${defer?` data-original="${esc(p.src)}"`:''} alt="${esc(p.alt)}" style="object-position:${p.x}% ${p.y}%" loading="${eager?'eager':'lazy'}" decoding="async">`
}
function picture(page,eager=false,variant=eager?'src':'portrait'){return imageTag(pageId(page),eager,variant)}
const targets=new WeakMap()
async function light(node,id,theme){
 const key=id+theme
 targets.set(node,key)
 const stats=await sample(content.photos[id])
 if(targets.get(node)!==key)return
 const {hue,opposite,light,glow}=palette(theme,stats)
 node.style.setProperty('--field',`hsl(${hue} 39% ${light}%)`)
 node.style.setProperty('--aura',`hsl(${opposite} 58% ${glow}% / .44)`)
 node.style.setProperty('--ink',`hsl(${opposite} 60% 81%)`)
 node.style.setProperty('--accent',`hsl(${opposite} 62% 31%)`)
 node.style.setProperty('--shine',`hsl(${stats.h??hue} 45% 57% / .23)`)
 node.dataset.theme=theme
}
function setupScenes(){
 const observer=new IntersectionObserver(entries=>{
  for(const e of entries)if(e.isIntersecting){
   const node=e.target
   if(node.dataset.original){
    node.src=node.dataset.original
    delete node.dataset.original
    observer.unobserve(node)
    continue
   }
   if(node.id==='gallery'){
    if(!$('#cover').hasAttribute('data-current'))feature(0)
    observer.unobserve(node)
    continue
   }
   const slot=node.id==='payments'?'booking':node.id
   const theme=content.palettes[slot]
   light(node,content.slots[slot],theme)
   observer.unobserve(node)
  }
 },{rootMargin:'240px'})
 all('img[data-original]').forEach(img=>observer.observe(img))
 for(const slot of Object.keys(content.slots)){
  const node=document.getElementById(slot==='booking'?'payments':slot)
  if(node)observer.observe(node)
 }
 all('.issue').forEach((btn,i)=>{
  btn.onfocus=()=>feature(i)
  btn.onpointerenter=e=>{if(e.pointerType==='mouse')feature(i)}
 })
 observer.observe($('#gallery'))
}
function galleryMarkup(){
 return `<section id="gallery" class="stage forest" tabindex="-1">
 <div class="spread"><div class="catalogue">
 <p class="kicker">${esc(content.copy.gallery)}</p><h2>The <em>Gallery</em></h2>
 <div class="issues">${sets.map((s,i)=>`<button class="issue" data-group="${i}" aria-label="View ${esc(s.title)}">
 <span class="small">${pad(i+1)}</span>${imageTag(s.photos[0],false,'thumb')}<span>${esc(s.title)}</span><span class="small">${pad(s.photos.length)} ${s.photos.length===1?'frame':'frames'}</span>${icon('up',20)}</button>`).join('')}</div></div>
 <button id="cover" aria-label="View featured collection" data-group="0"></button></div>${marker(2)}</section>`
}
function feature(i){
 const cover=$('#cover'),s=sets[i]
 if(cover.dataset.current===String(i))return
 cover.dataset.current=cover.dataset.group=i
 const count=s.photos.length+(s.photos.length===1?' photograph':' photographs')
 cover.setAttribute('aria-label','View '+s.title+' · '+count)
 cover.innerHTML=`${imageTag(s.photos[0])}<span class="coverFoot"><span><span class="small">${i===0?'Featured':'Collection '+pad(i+1)} · ${count}</span><strong>${esc(s.title)}</strong><span class="excerpt">${esc(s.story.split(/(?<=[.!?])\s/)[0])}</span></span><span class="round">${icon('up')}</span></span>`
 all('.issue').forEach((b,j)=>{
   b.classList.toggle('chosen',i===j)
   b.setAttribute('aria-current',String(i===j))
 })
 light($('#gallery'),s.photos[0],s.theme)
}
function showGallery(index){
 collection=index;slide=0
 const s=sets[index]
 feature(index)
 lightbox.innerHTML=`<div class="topline"><span class="brand">${insignia}Makayla Moon</span>${closeBtn}</div>
 <div class="story"><div class="fullFrame"></div><div class="byline">
 <p class="kicker">Collection ${pad(index+1)}</p>
 <h2>${esc(s.title)}</h2><p class="synopsis">${esc(s.story)}</p>
 <p class="photoCount small" aria-live="polite"></p>
 <div class="thumbs">${s.photos.map((id,i)=>`<button data-index="${i}" aria-label="Show photograph ${i+1}">${imageTag(id,false,'thumb')}</button>`).join('')}</div>
 ${sets.length>1?`<button class="nextStory small">Next collection · ${esc(sets[(index+1)%sets.length].title)} ${arrow}</button>`:''}</div></div>
 <div class="foot"><div class="legend" aria-live="polite"></div><div class="controls">${controls('slide')}</div></div>`
 if(!lightbox.open)lightbox.showModal()
 else $('[data-close]',lightbox).focus()
 lightbox.scrollTop=0
 if(sets.length>1)$('.nextStory').onclick=()=>showGallery((index+1)%sets.length)
 swipe($('.fullFrame'),moveSlide)
 moveSlide(0)
}
function moveSlide(delta){
 const s=sets[collection],ids=s.photos
 slide=(slide+delta+ids.length)%ids.length
 const id=ids[slide],photo=content.photos[id]
 $('.fullFrame').innerHTML=imageTag(id,true)
 $('.fullFrame img').style.objectPosition='center'
 $('.legend').textContent=photo.caption
 $('.photoCount',lightbox).textContent='Photo '+(slide+1)+' of '+ids.length
 all('.controls button',lightbox).forEach(b=>b.hidden=ids.length<2)
 all('.thumbs button').forEach((el,i)=>{
  el.setAttribute('aria-pressed',String(i===slide))
  if(i===slide){
   const box=el.parentElement
   box.scrollLeft=el.offsetLeft-(box.clientWidth-el.offsetWidth)/2
  }
 })
 light(lightbox,id,s.theme)
}
