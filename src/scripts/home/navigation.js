const overview=$('#overview'),lightbox=$('#lightbox'),panel=$('#panel')
let active='home',selected=2,collection=0,slide=0
function navigate(id,expand){
 const target=document.getElementById(id)
 if(!sections.includes(id))return
 const viaMenu=overview.open
 if(panel.open)panel.close()
 if(viaMenu)overview.close()
 if(lightbox.open)lightbox.close()
 const detail=expand&&document.getElementById(expand)
 if(detail)detail.open=true
 const animate=!reduce.matches
 target.focus({preventScroll:true})
 const far=Math.abs(target.getBoundingClientRect().y)>1.2*Math.max(innerHeight,1)
 const dest=(detail||target)
 const y=window.scrollY+dest.getBoundingClientRect().top-(detail?parseFloat(getComputedStyle(detail).scrollMarginTop)||0:0)
 window.scrollTo({top:y,behavior:animate&&!viaMenu&&!far?'smooth':'instant'})
}
function openMenu(){
 selected=active==='home'?2:Math.max(0,sections.indexOf(active))
 overview.innerHTML=`<div class="topline">${homeMark()}${closeBtn}</div>
 <div class="menuInner"><h2 id="exploreTitle">Explore <em>my world</em></h2>
 <div class="tiles">${sections.map((id,i)=>`<a href="#${id}" class="tile" aria-label="${sectionNames[id]}">${picture(id,true,'tile')}<span class="tileTitle"><span class="small">${pad(i+1)}</span>${sectionNames[id]}</span><span class="round">${icon('up')}</span></a>`).join('')}</div>
 <div class="controls">${controls('move')}</div>
 <div class="extras">${external('Shop')}</div></div>`
 overview.showModal()
 overview.scrollTop=0
 refreshMenu()
 all('.tile').forEach((t,i)=>{
  t.onfocus=()=>{selected=i;refreshMenu()}
  t.onpointerenter=e=>{if(e.pointerType==='mouse'&&innerWidth>760){selected=i;refreshMenu()}}
 })
 swipe($('.tiles'),shiftMenu)
}
function shiftMenu(offset){selected=(selected+offset+sections.length)%sections.length;refreshMenu()}
function refreshMenu(){
 light(overview,pageId(sections[selected]),'night')
 all('.tile').forEach((tile,i)=>{
  let d=i-selected
  if(innerWidth<=760){
   const middle=Math.floor(sections.length/2)
   d=(d+sections.length+middle)%sections.length-middle
  }
  tile.style.setProperty('--d',d)
  tile.style.setProperty('--s',1-Math.min(2,Math.abs(d))*.12)
  tile.classList.toggle('selected',d===0)
  tile.style.zIndex=sections.length-Math.abs(d)
 })
 $('.controls span',overview).textContent=pad(selected+1)+' / '+pad(sections.length)
}
function swipe(target,move){
 let start
 target.ontouchstart=e=>start=e.touches.length===1?e.touches[0]:null
 target.ontouchend=e=>{
  if(!start)return
  const dx=e.changedTouches[0].clientX-start.clientX,dy=e.changedTouches[0].clientY-start.clientY
  if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.4)move(dx>0?-1:1)
  start=null
 }
}