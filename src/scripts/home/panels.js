function openPanel(key){
 const pages={
  contact:['Get in touch',`<p>Try a sample request for availability, travel or a custom date. The notes field lets you preview a question.</p><p class="hint">Use sample details. Nothing is sent or saved, and no reply will arrive.</p><a class="button primary" href="booking.html">Preview form ${arrow}</a>`],
  privacy:['Privacy',`<p>The booking preview on this site uses sample details only. Nothing is sent or saved. Reset the form to clear your sample answers.</p><p>Social, streaming and shop links open external websites with their own privacy practices.</p>`],
  terms:['Terms',`<p>This site is intended for adults aged 18 and over. Date requests are for people aged 21 and over. This preview cannot make a reservation or accept a payment.</p><p>Review the <a href="#services" data-expand="service4">deposit and cancellation information</a> and <a href="#etiquette">etiquette</a>.</p><p class="hint">Draft for owner review before publication.</p>`],
 }
 const [title,copy]=pages[key]
 panel.className=key
 panel.innerHTML=`<div class="topline"><h2 id="panelTitle">${title}</h2>${closeBtn}</div>${copy}`
 panel.showModal()
 panel.scrollTop=0
}
panel.onclick=e=>{
 if(e.target!==panel)return
 const r=panel.getBoundingClientRect()
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)panel.close()
}
document.addEventListener('click',e=>{
 const link=e.target.closest('button,a')
 if(!link)return
 const d=link.dataset
 if('close' in d)link.closest('dialog').close()
 else if('menu' in d)openMenu()
 else if(d.info){e.preventDefault();openPanel(d.info)}
 else if(d.group)showGallery(Number(d.group))
 else if(d.index)moveSlide(Number(d.index)-slide)
 else if(d.slide)moveSlide(Number(d.slide))
 else if(d.move)shiftMenu(Number(d.move))
 else if(location.href==='about:srcdoc'&&link.matches('a[href^="booking.html"]')){
  // A sandboxed Studio preview cannot navigate to a sibling file itself.
  e.preventDefault()
  parent.postMessage({previewPage:link.getAttribute('href')},'*')
 }
 else if(link.matches('a[href^="#"]')&&!e.defaultPrevented&&!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey){
  const hash=link.getAttribute('href')
  const id=hash.slice(1)
  if(!sections.includes(id))return
  e.preventDefault()
  if(window===top&&location.hash!==hash)history.pushState(null,'',hash)
  navigate(id,d.expand)
 }
})
document.addEventListener('keydown',e=>{
 if($('#site').hidden||e.ctrlKey||e.metaKey||e.altKey||e.target.matches('input,select,textarea'))return
 if(panel.open)return
 const dir=e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0
 if(dir&&(overview.open||lightbox.open)){
  e.preventDefault()
  if(lightbox.open)moveSlide(dir)
  else{shiftMenu(dir);$('.tile.selected').focus({preventScroll:true})}
 }
})