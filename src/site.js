const accounts=content.links
const shapes={
moon:'<path fill="currentColor" stroke="none" d="M14 .8A10.7 10.7 0 1 0 22.6 16 9.9 9.9 0 0 1 14 .8Z"/><path fill="currentColor" stroke="none" d="M18 1.5Q18 7 22.5 7.5Q18 7.5 18 13Q17.5 7.5 13.5 7.5Q17.5 7 18 1.5Z"/>',
star:'<path fill="currentColor" stroke="none" d="M12 0C13.5 9.5 14.5 10.5 24 12C14.5 13.5 13.5 14.5 12 24C10.5 14.5 9.5 13.5 0 12C9.5 10.5 10.5 9.5 12 0Z"/>',
grid:'<rect x="2.75" y="2.75" width="7" height="7"/><rect x="14.25" y="2.75" width="7" height="7"/><rect x="2.75" y="14.25" width="7" height="7"/><rect x="14.25" y="14.25" width="7" height="7"/>',
close:'<path d="M4 4 20 20M4 20 20 4"/>',
arr:'<path d="M1 12H22M15 5L22 12L15 19"/>',
down:'<path d="M12 1V22M5 15L12 22L19 15"/>',
up:'<path d="M4 20L20 4M5 4H20V19"/>',
x:'<path d="M3 3H8L21 21H16Z M21 3L14 11M10 14L3 21" stroke-width="1.9"/>',
ig:'<g stroke-width="1.8"><rect x="2" y="2" width="20" height="20" rx="5.8"/><circle cx="12" cy="12" r="4.8"/><circle cx="18" cy="6.25" r=".65" fill="currentColor"/></g>',
twitch:'<path d="M4 2H22V15L17 20H12L8 23V20H3V5ZM10 7V13M16 7V13" stroke-width="2.2"/>',
heart:'<path d="M12 21C6 16 2 13 2 8A5.4 5.4 0 0 1 12 5.7 5.4 5.4 0 0 1 22 8C22 13 18 16 12 21Z"/>',
live:'<circle cx="12" cy="12" r="2.2"/><path d="M7 7Q3 12 7 17M17 7Q21 12 17 17M4 4Q-2 12 4 20M20 4Q26 12 20 20"/>',
unlock:'<rect x="4" y="10" width="16" height="12" rx="2"/><path d="M7 10V7A5 5 0 0 1 17 7M12 15V17"/>',
gift:'<rect x="2" y="8" width="20" height="5" rx="1"/><path d="M4 13V22H20V13M12 8V22M12 8C3 9 4 1 7 2Q10 2 12 8C21 9 20 1 17 2Q14 2 12 8Z"/>',
menu:'<path d="M2 7H22M6 16H22"/>'
}
function icon(t,n=20,style=''){return '<svg aria-hidden="true" width="'+n+'" height="'+n+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" style="'+style+'">'+shapes[t]+'</svg>'}
const orbit='<svg class="orbit" viewBox="0 0 480 150" fill="none" overflow="visible"><g transform="rotate(-11,240,75)"><ellipse cx="240" cy="75" rx="231" ry="55" stroke="#f5d394" opacity=".55" stroke-width=".85" stroke-dasharray="210 70 100 170 1000"/><path fill="#ffe3ae" d="M454 39Q455 55 466 56Q455 57 454 73Q453 57 442 56Q453 55 454 39Z"/><path fill="#fbe4b0" d="M472 30Q472 37 477 37Q472 37 472 44Q472 37 467 37Q472 37 472 30Z"/></g></svg>'

const $ = (s,scope=document)=>scope.querySelector(s)
const all = (s,scope=document)=>[...scope.querySelectorAll(s)]
const pad = n=>String(n).padStart(2,'0')
const reduce = matchMedia('(prefers-reduced-motion: reduce)')
const brand = `<a class="brand" href="#home" aria-label="Makayla Moon home">Makayla ${icon('moon',24)} Moon</a>`
const arrow = icon('arr',20)
const external = (name,txt=name)=>!accounts[name]?"":`<a href="${esc(accounts[name])}" target="_blank" rel="noopener noreferrer" aria-label="${name}, opens in a new tab">${txt} ${icon('up',14)}</a>`
const closeBtn = `<button class="round" data-close aria-label="Close">${icon('close')}</button>`
const controls = type=>`<button type="button" class="round prev" data-${type}="-1" aria-label="Previous ${type==='slide'?'photo':'destination'}">${arrow}</button>${type==='move'?'<span class="small" aria-live="polite"></span>':''}<button type="button" class="round" data-${type}="1" aria-label="Next ${type==='slide'?'photo':'destination'}">${arrow}</button>`
const support=accounts.Support?external('Support','View support options'):''
const sections = ['home','platforms','gallery','services','etiquette',...(support?['payments']:[]),'letters']
const sectionName=id=>({letters:'Moon Letters',services:'Services & rates',platforms:'Platforms',home:'Home',gallery:'Gallery',etiquette:'Etiquette'})[id]
const tiles = sections.filter(id=>id!=='payments')
const directory=[
 ['heart','Follow',['Instagram','TikTok','X']],
 ['live','Watch live',['Twitch','Kick','Chaturbate']],
 ['unlock','Subscribe',['Fansly','OnlyFans']],
 ['star','Videos',['Pornhub']],
 ['gift','Gifts & merch',['Wishlist','Shop']]
]
const priceRows=group=>services.filter(s=>s.group===group).map(s=>`<button type="button" class="rate" data-choice="${s.id}" aria-label="${esc([s.duration,s.name,priceText(s),serviceNote(s),'Preview request'].filter(Boolean).join(' · '))}"><span>${s.duration}</span><span>${esc(s.name)}</span><span>${priceText(s)}</span>${icon('up',15)}</button>`).join('')
const choice=(id,txt)=>`<button type="button" class="inline" data-choice="${id}">${txt} · ${priceText(serviceById(id))} ${arrow}</button>`
const paymentLink='<p><a href="#services" data-expand="service4">Deposits &amp; cancellations</a></p>'
const policies = [
 ['In person',`<p>For a first meeting, I love a two-hour date. For three hours or longer, please plan to include a meal. Coffee and cocktail consultations are prepaid in full. The eight and fourteen-hour daytime options cover waking hours.</p>${paymentLink}${priceRows('local')}`],
 ['Extended stays',`<p>From dinner and breakfast to an entire weekend away. Please read my <a href="#etiquette" data-expand="guide2">overnight and travel notes</a> before choosing a stay.</p>${paymentLink}${priceRows('stay')}`],
 ['Travel',`<h4>Within driving distance</h4><p>${driving}</p><h4>Sponsored tours</h4><p>Allow four hours together and cover travel. I take care of lodging.</p><h4>Flights</h4><p>Allow at least six hours, airfare and separate lodging if required. I’ll confirm the rate for your itinerary.</p><h4>International visits</h4><p>${flights} We can plan days together and days apart.</p>${paymentLink}${choice(16,'Ask about travel')}`],
 ['Remote',`<p>We can catch up by phone or video. For established clients, a month of messages includes a daily note and a photo by text or email.</p>${priceRows('remote')}`],
 ['Deposits & cancellations',`<p>${deposits}</p><p>${flights}</p><p>${cancellations}</p>`],
 ['Details & options',`<p>I see people aged 21 and over for dates. If you’d like a different length, a couples date or a duo, share what you have in mind. Extensions are $400 per hour, subject to availability.</p>${paymentLink}${choice(18,'Plan something different')}`],
 ['VIP arrangements',`<p>${vipTerms}</p>${choice(17,'Ask about VIP')}`]
]
const etiquette=[
  ['Making a first request',`<p>Try the <a href="booking.html">request preview</a> with sample details. Nothing is sent. Tell me your plans, timing and location. For a first meeting, I handle screening and deposits over email. Once those are complete we can arrange to talk by phone or text.</p><p>Allow time for a reply before making travel plans. I’ll confirm the details with you personally.</p>`],
 ['Before we meet',`<p>Please arrive on time, freshly showered and ready to enjoy our time together. If you’re running behind, let me know. Please avoid arriving early.</p><p>Leave the agreed amount in an unsealed envelope somewhere visible when we meet. In public, a card or a small gift bag works well.</p><p>Your booking is for time and companionship. Respect, mutual consent and clear boundaries matter to me. If you have a particular request, please ask ahead of time.</p>`],
 ['Overnights & travel',`<p>Let me know what you’d like your evening to look like. For multiple nights, please allow six to seven hours of sleep each night. On stays of 24 hours or longer, I need two to three hours of quiet time each day.</p><p>I arrange my own flights. Please review the <a href="#services" data-expand="service2">travel details</a> and <a href="#services" data-expand="service4">deposit policy</a> before finalizing plans.</p>`]
]
const accordion=(rows,id)=>rows.map(([title,copy],i)=>`<details id="${id+i}"><summary><span class="small">${pad(i+1)}</span>${title}<span class="plus"></span></summary><div class="prose">${copy}</div></details>`).join('')
const marker=(i)=>`<div class="marker"><span class="meter small">${pad(i+1)} <i style="--i:${(i+1)/sections.length*100}%"></i> ${pad(sections.length)}</span><a class="scroll small" href="#${sections[i+1]||'home'}">${icon('down',16)} ${i===0?'Scroll to explore':i===sections.length-1?'Back to top':'Next · '+(sections[i+1]==='payments'?'support':sections[i+1])}</a><div class="social">${external('Instagram',icon('ig'))}${external('Twitch',icon('twitch'))}${external('X',icon('x'))}</div></div>`
const exploreButton = `<button class="explore small" aria-label="Explore" data-menu>${icon('grid',16)}<span>Explore</span></button>`
function layout(){
 return `<a class="skip" href="#home">Skip to content</a>
  <header><nav aria-label="Primary"><div>${exploreButton}<a href="#gallery">Gallery</a><a href="#platforms">Platforms</a></div>${brand}<div><a href="#services">Services</a><a href="#etiquette">Etiquette</a><a class="book" href="#payments">Support ${icon('up',15)}</a></div></nav></header>
 <main>
 <section id="home" class="forest stage" tabindex="-1">
 <div class="heroPic">${picture('home',true)}</div>
 <div class="heroText reveal"><p class="kicker">${esc(content.copy.location)}</p>
 <h1>Makayla<em><span class="crescent"></span>Moon${orbit}</em></h1>
 <p class="bio">${esc(content.copy.bio)}</p>
 <div class="actions"><button data-menu class="button primary">Explore my world ${arrow}</button><a class="button" href="#gallery">View gallery</a></div></div>
 ${marker(0)}</section>
 <section id="platforms" class="forest stage" tabindex="-1"><div class="platformPic">${picture('platforms')}</div>
 <div class="directory reveal"><p class="kicker">Platforms</p><h2>Find me <em>online</em></h2>
 ${directory.filter(row=>row[2].some(n=>accounts[n])).map(([ic,title,links])=>`<div class="linkRow"><h3>${icon(ic,21)}${title}</h3><div>${links.map(n=>external(n)).join('')}</div></div>`).join('')}
 </div>${marker(1)}</section>
 ${galleryMarkup()}
  <section id="services" class="editorial" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin">${picture('services')}<p class="small">Edmonton &nbsp; / &nbsp; Available for travel</p></div></div>
  <div class="reading"><p class="kicker">Services & rates</p><h2>Time <em>together</em></h2><p class="intro">${esc(content.copy.services)}</p>${accordion(policies,'service')}<a class="button primary" href="booking.html">Preview a request ${arrow}</a></div></div>${marker(3)}</section>
  <section id="etiquette" class="editorial reverse" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin">${picture('etiquette')}<p class="small">Makayla Moon &nbsp; / &nbsp; Etiquette</p></div></div><div class="reading"><p class="kicker">Etiquette</p><h2>Before <em>we meet</em></h2><p class="intro">${esc(content.copy.etiquette)}</p>${accordion(etiquette,'guide')}<a class="button primary" href="booking.html">Preview a request ${arrow}</a></div></div>${marker(4)}</section>
  ${support?`<section id="payments" class="editorial" tabindex="-1"><div class="columns"><div class="reading"><p class="kicker">Support</p><h2>Show <em>support</em></h2>
  <p class="intro">${support}</p>
  </div></div>${marker(5)}</section>`:''}
 <section id="letters" class="editorial reverse" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin">${picture('letters')}<p class="small">Moon Letters &nbsp; / &nbsp; News &amp; offers</p></div></div>
 <div class="reading"><p class="kicker">News &amp; offers</p><h2>Moon <em>Letters</em></h2>
 <p class="intro">A note from me when a new collection lands, with occasional news and offers. No noise, and you can leave whenever you like.</p>
 <p class="hint lettersNote">Preview only. Use sample details. Nothing is sent or saved. For email or text options, see the <a href="newsletter.html">signup page</a>.</p>
 <form id="lettersForm" autocomplete="off" novalidate>
 <label>Email address<input type="email" id="letterEmail" placeholder="you@example.com" maxlength="254" autocomplete="email" required></label>
 <label class="consent"><input type="checkbox" id="letterConsent" required><span>I agree to receive the Makayla Moon newsletter with new collections, announcements and offers. I can unsubscribe at any time. <a href="#letters" data-info="privacy">Privacy</a>.</span></label>
 <div class="actions"><button class="button primary">Preview signup ${arrow}</button><a href="#gallery" class="inline">See the collections</a></div>
 </form>
 <div class="result" id="lettersResult" hidden tabindex="-1"><p class="kicker lettersFrom">Moon Letters</p><h3>Preview complete</h3><p>Nothing was sent to <b data-mail></b>. No subscription was created. A live signup would require confirmation within 24 hours.</p><div class="actions"><button type="button" class="inline" id="lettersReset">Use a different email</button></div></div>
 </div></div>${marker(sections.indexOf('letters'))}</section>
 </main>
 <footer><a class="brand" href="#home">${insignia}Makayla Moon</a><div>${external('Shop')}<a href="#letters">Moon Letters</a><button data-info="contact">Contact</button><button data-info="privacy">Privacy</button><button data-info="terms">Terms</button></div><div><button id="leave">Exit</button></div></footer>`
}
function initLetters(){
 const form=$('#lettersForm'), result=$('#lettersResult')
 if(!form)return
 const mail=$('#letterEmail'), consent=$('#letterConsent')
 mail.oninput=()=>mail.setCustomValidity('')
 form.onsubmit=e=>{
  e.preventDefault()
  const value=mail.value.trim()
  if(!value||!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value)){
   mail.setCustomValidity('Enter an email address like you@example.com')
   mail.reportValidity()
   return
  }
  mail.setCustomValidity('')
  if(!consent.checked){
   consent.setCustomValidity('Please agree to receive Moon Letters')
   consent.reportValidity()
   return
  }
  consent.setCustomValidity('')
  result.querySelector('[data-mail]').textContent=value
  form.hidden=true
  result.hidden=false
  result.focus({preventScroll:true})
 }
 $('#lettersReset').onclick=()=>{
  form.reset()
  result.querySelector('[data-mail]').textContent=''
  result.hidden=true
  form.hidden=false
  mail.focus({preventScroll:true})
 }
}
const overview=$('#overview'),lightbox=$('#lightbox'),panel=$('#panel')
let active='home',selected=2,collection=0,slide=0
function navigate(id,expand){
 if(id==='payments'&&!support)id='letters'
 const target=document.getElementById(id)
 if(!sections.includes(id))return
 const viaMenu=overview.open
 if(panel.open)panel.close()
 if(viaMenu)overview.close()
 if(lightbox.open)lightbox.close()
 const detail=expand&&document.getElementById(expand)
 if(detail)detail.open=true
 if(window===top && location.hash!=='#'+id)history.pushState(null,'','#'+id)
 const animate=!reduce.matches
 target.focus({preventScroll:true})
 const far=Math.abs(target.getBoundingClientRect().y)>1.2*Math.max(innerHeight,1)
 const dest=(detail||target)
 const y=window.scrollY+dest.getBoundingClientRect().top-(detail?parseFloat(getComputedStyle(detail).scrollMarginTop)||0:0)
 window.scrollTo({top:y,behavior:animate&&!viaMenu&&!far?'smooth':'instant'})
}
function openMenu(){
 selected=active==='home'?2:Math.max(0,tiles.indexOf(active))
 overview.innerHTML=`<div class="topline">${brand}${closeBtn}</div>
 <div class="menuInner"><h2 id="exploreTitle">Explore <em>my world</em></h2>
 <div class="tiles">${tiles.map((id,i)=>`<a href="#${id}" class="tile" aria-label="${sectionName(id)}">${picture(id,true,'tile')}<span class="tileTitle"><span class="small">${pad(i+1)}</span>${sectionName(id)}</span><span class="round">${icon('up')}</span></a>`).join('')}</div>
 <div class="controls">${controls('move')}</div>
 <div class="extras">${support?'<a href="#payments">Support</a>':''}${external('Shop')}</div></div>`
 overview.showModal()
 overview.scrollTop=0
 refreshMenu()
 all('.tile').forEach((t,i)=>{
  t.onfocus=()=>{selected=i;refreshMenu()}
  t.onpointerenter=e=>{if(e.pointerType==='mouse'&&innerWidth>760){selected=i;refreshMenu()}}
 })
 swipe($('.tiles'),shiftMenu)
}
function shiftMenu(offset){selected=(selected+offset+tiles.length)%tiles.length;refreshMenu()}
function refreshMenu(){
 light(overview,pageId(tiles[selected]),'night')
 all('.tile').forEach((tile,i)=>{
  let d=i-selected
  if(innerWidth<=760){
   const middle=Math.floor(tiles.length/2)
   d=(d+tiles.length+middle)%tiles.length-middle
  }
  tile.style.setProperty('--d',d)
  tile.style.setProperty('--s',1-Math.min(2,Math.abs(d))*.12)
  tile.classList.toggle('selected',d===0)
  tile.style.zIndex=tiles.length-Math.abs(d)
 })
 $('.controls span',overview).textContent=pad(selected+1)+' / '+pad(tiles.length)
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
function openPanel(key){
 const pages={
  contact:['Get in touch',`<p>Try a sample request for availability, travel or a custom date. The notes field lets you preview a question.</p><p class="hint">Use sample details. Nothing is sent or saved, and no reply will arrive.</p><a class="button primary" href="booking.html">Preview form ${arrow}</a>`],
  privacy:['Privacy',`<p>The booking and email previews on this site use sample details only. Nothing is sent or saved. Reset the form to clear your sample answers.</p><p>On the separate <a href="newsletter.html">signup page</a>, check whether the form is a local preview or an active signup. Review the sender and privacy information before sharing contact details.</p><p>Social, streaming and shop links open external websites with their own privacy practices.</p>`],
  terms:['Terms',`<p>This site is intended for adults aged 18 and over. Date requests are for people aged 21 and over. This preview cannot make a reservation or accept a payment.</p><p>Review the <a href="#services" data-expand="service4">deposit and cancellation information</a> and <a href="#etiquette">etiquette</a>.</p><p class="hint">Draft for owner review before publication.</p>`],
  schedule:['Choose a time',`<p>Sample availability after approval. Times shown in Edmonton time. No calendar is connected.</p><div class="slots">${['Friday · 5:30 pm','Saturday · 2:00 pm','Sunday · 6:30 pm'].map(t=>`<button aria-pressed="false">${t}</button>`).join('')}</div><p role="status" class="hint">Select a sample time.</p><button class="button primary" id="hold" disabled>Preview confirmation</button>`]
 }
 const [title,copy]=pages[key]
 panel.className=key
 panel.innerHTML=`<div class="topline"><h2 id="panelTitle">${title}</h2>${closeBtn}</div>${copy}`
 panel.showModal()
 panel.scrollTop=0
 if(key==='schedule'){
  const status=$('[role=status]',panel),hold=$('#hold')
  all('.slots button').forEach(btn=>btn.onclick=()=>{
   all('.slots button').forEach(el=>el.setAttribute('aria-pressed',String(btn===el)))
   status.textContent=btn.textContent+' selected.'
   hold.disabled=false
   hold.onclick=()=>{
    status.textContent='Sample confirmation for '+btn.textContent+'. No time was reserved. Choose another time to try again.'
    hold.disabled=true
   }
  })
 }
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
 else if(link.matches('a[href^="#"]')){
  e.preventDefault()
  navigate(link.hash.slice(1),d.expand)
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
 if(!$('#site').hidden)navigate(location.hash==='#payments'?'payments':sections.includes(location.hash.slice(1))?location.hash.slice(1):'home')
}
window.addEventListener('popstate',followHash)
window.addEventListener('scroll',track,{passive:true})
window.addEventListener('resize',()=>{if(overview.open)refreshMenu();track()})
function revealSite(){
 $('#site').innerHTML=layout()
 $('#entry').hidden=true
 $('#site').hidden=false
 $('#leave').onclick=()=>{
  if(window===top)history.replaceState(null,'',location.href.split('#')[0])
  $('#site').replaceChildren()
  $('#site').hidden=true
  $('#entry').hidden=false
  $('#enter').focus()
 }
 all('[data-choice]').forEach(btn=>btn.onclick=()=>{location.href='booking.html?service='+btn.dataset.choice})
 setupScenes()
 initLetters()
 followHash()
 track()
}
