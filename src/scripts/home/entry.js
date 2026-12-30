function track(){
 if($('#site').hidden)return
 active=sections.filter(id=>$('#'+id).getBoundingClientRect().top<innerHeight*.38).pop()||'home'
 $('header').classList.toggle('scrolled',scrollY>30)
 all('nav a').forEach(a=>{
  if(a.hash==='#'+active)a.setAttribute('aria-current','location')
  else a.removeAttribute('aria-current')
 })
}
function followHash(){
 if($('#site').hidden)return
 const id=location.hash.slice(1)
 if(sections.includes(id))return navigate(id)
 if(window===top)history.replaceState(null,'','#home')
 navigate('home')
}
window.addEventListener('popstate',followHash)
window.addEventListener('scroll',track,{passive:true})
window.addEventListener('resize',()=>{if(overview.open)refreshMenu();track()})
function paintSite(){
 $('#site').innerHTML=layout()
 setupScenes()
 followHash()
 track()
 renderCollectionState()
}
function revealSite(){
 rememberAge()
 if(window===top)history.scrollRestoration='manual'
 $('#entry').hidden=true
 $('#site').hidden=false
 paintSite()
 // Gentle crossfade instead of an instant swap; reduced motion paints at once.
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches)requestAnimationFrame(()=>requestAnimationFrame(()=>$('#site').classList.add('revealed')))
 // The chapter markup exists only after paintSite(), so rebind on every paint.
 $('#leave').onclick=()=>{
  forgetAge()
  if(window===top)history.replaceState(null,'',location.href.split('#')[0])
  $('#site').classList.remove('revealed')
  $('#site').replaceChildren()
  $('#site').hidden=true
  $('#entry').hidden=false
  $('#enter').focus()
 }
 // Collections load only after age confirmation. The seed is already on screen;
 // live data replaces it, and a failure leaves the seed with a stated reason.
 loadCollections().then(()=>{
  if($('#site').hidden)return
  if(['live','empty'].includes(collectionState.sets)||collectionState.links==='live'||collectionState.services==='live')paintSite()
  else renderCollectionState()
 })
}
$('#location').textContent=content.copy.location
openSite=revealSite
if(waitingForSite){dismissGate(false);openSite()}
else if(ageConfirmed()){dismissGate(false);openSite()}
