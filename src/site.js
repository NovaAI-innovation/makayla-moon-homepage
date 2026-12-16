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
const controls = type=>`<button type="button" class="round prev" data-${type}="-1" aria-label="Previous">${arrow}</button><span class="small" aria-live="polite"></span><button type="button" class="round" data-${type}="1" aria-label="Next">${arrow}</button>`
const sections = ['home','platforms','gallery','services','etiquette','letters']
const tiles = ['home','platforms','gallery','services','letters']
const directory=[
 ['heart','Follow',['Instagram','TikTok','X']],
 ['live','Watch live',['Twitch','Kick','Chaturbate']],
 ['unlock','Subscribe',['Fansly','OnlyFans']],
 ['star','Videos',['Pornhub']],
 ['gift','Gifts & merch',['Wishlist','Shop']]
]
const rates=[
 ['30 min','Coffee or cocktail',250],['1 hour','Meet & Greet',500],['90 min','Stay Awhile',800],
 ['2 hours','The Ideal Rendezvous',900],['3 hours','Call Me Baby',1400],['4 hours','The Sweet Spot',1800],
 ['6 hours','The Real Deal',2700],['8 hours','Day Soirée',3600],['14 hours','Day to Remember',4400],
 ['14 hours','Overnight',4400],['24 hours','Full Night & Day',6000],['48 hours','Weekend',9000],
 ['3 days','Three Days',11000],['4 days','Four Days',13500],['1 hour','Phone or video call',300],
 ['30 days','Texting subscription',350],['','Travel inquiry'],['','VIP inquiry'],['','Custom request']
]
const dollars=n=>'$'+n.toLocaleString('en-CA')
const optionName=i=>rates[i][1]+(rates[i][0]?' · '+rates[i][0]:'')
const priceRows=(a,b)=>rates.slice(a,b).map(([time,name,value],j)=>`<button type="button" class="rate" data-choice="${a+j}" aria-label="Request ${optionName(a+j)}"><span>${time}</span><span>${name}</span><span>${dollars(value)}</span>${icon('up',15)}</button>`).join('')
const choice=(n,txt)=>`<button type="button" class="inline" data-choice="${n}">${txt} ${arrow}</button>`
const policies = [
 ['In person',`<p>For a first meeting, I love a two-hour date. For three hours or longer, please plan to include a meal. Choose a duration to start your request.</p>${priceRows(0,9)}<p>Coffee and cocktail consultations are prepaid. The eight and fourteen-hour daytime options cover waking hours.</p>`],
 ['Extended stays',`<p>From dinner and breakfast to an entire weekend away. Please read my <a href="#etiquette" data-expand="guide2">overnight and travel notes</a> before choosing a stay.</p>${priceRows(9,14)}`],
 ['Travel',`<h4>Within driving distance</h4><p>I travel up to four hours from Edmonton for dates of three hours or more. Please arrange a location. Travel is $100 for a one to two-hour drive and otherwise listed at $200.</p><h4>Tours & flights</h4><p>For a sponsored tour, allow four hours together and cover travel. I take care of lodging. For flights, allow at least six hours, airfare and separate lodging if required. I’ll confirm the rate for your itinerary.</p><p>International visits and travelling together are for established clients. International trips include an additional $1,500 for travel and expenses. We can plan days together and days apart.</p>${choice(16,'Ask about travel')}`],
 ['Remote',`<p>We can catch up by phone or video. For established clients, a month of messages includes a daily note and a photo by text or email.</p>${priceRows(14,16)}`],
 ['Deposits & cancellations',`<p>Local Edmonton dates require a 20% deposit. Domestic fly-in dates require 50%, and international travel is prepaid.</p><p>If I cancel, I return the full deposit. For cancellations 24–48 hours before a date, a deposit may be carried forward. At least three days ahead, half can be refunded or the deposit applied to a new date. Please ask me about other time windows before making plans.</p>`],
 ['Details & options',`<p>I see people aged 21 and over for dates. If you’d like a different length, a couples date or a duo, share what you have in mind. Extensions are $400 per hour, subject to availability.</p><p>A hotel incall may require an additional deposit of $89–120 by day or $180–250 at night. This may be waived for established clients.</p>${choice(18,'Plan something different')}`],
 ['VIP arrangements',`<p>Monthly or quarterly arrangements include priority scheduling. They are prepaid, do not renew automatically and cannot be applied to existing dates.</p><p>Use your VIP time within 30 days. I may be able to offer a seven-day extension in an emergency. Arrangements are non-refundable.</p>${choice(17,'Ask about VIP')}`]
]
const etiquette=[
  ['Making a first request',`<p>Please start with the <a href="pay-card.html">request form</a>. Tell me your plans, timing and location. For a first meeting, I handle screening and deposits over email. Once those are complete we can arrange to talk by phone or text.</p><p>Allow time for a reply before making travel plans. I’ll confirm the details with you personally.</p>`],
 ['Before we meet',`<p>Please arrive on time, freshly showered and ready to enjoy our time together. If you’re running behind, let me know. Please avoid arriving early.</p><p>Leave the agreed amount in an unsealed envelope somewhere visible when we meet. In public, a card or a small gift bag works well.</p><p>Your booking is for time and companionship. Respect, mutual consent and clear boundaries matter to me. If you have a particular request, please ask ahead of time.</p>`],
 ['Overnights & travel',`<p>Let me know what you’d like your evening to look like. For multiple nights, please allow six to seven hours of sleep each night. On stays of 24 hours or longer, I need two to three hours of quiet time each day.</p><p>I arrange my own flights. Please review the <a href="#services" data-expand="service2">travel details</a> and <a href="#services" data-expand="service4">deposit policy</a> before finalizing plans.</p>`]
]
const accordion=(rows,id)=>rows.map(([title,copy],i)=>`<details id="${id+i}"><summary><span class="small">${pad(i+1)}</span>${title}<span class="plus"></span></summary><div class="prose">${copy}</div></details>`).join('')
const marker=(i)=>`<div class="marker"><span class="meter small">${pad(i+1)} <i style="--i:${(i+1)/sections.length*100}%"></i> ${pad(sections.length)}</span><a class="scroll small" href="#${sections[i+1]||'home'}">${icon('down',16)} ${i===0?'Scroll to explore':i===sections.length-1?'Back to top':'Next · '+sections[i+1]}</a><div class="social">${external('Instagram',icon('ig'))}${external('Twitch',icon('twitch'))}${external('X',icon('x'))}</div></div>`
const exploreButton = `<button class="explore small" aria-label="Explore" data-menu>${icon('grid',16)}<span>Explore</span></button>`
function layout(){
 return `<a class="skip" href="#home">Skip to content</a>
  <header><nav aria-label="Primary"><div>${exploreButton}<a href="#gallery">Gallery</a><a href="#platforms">Platforms</a></div>${brand}<div><a href="#services">Services</a><a href="#etiquette">Etiquette</a><a class="book" href="pay-card.html">Support ${icon('up',15)}</a></div></nav></header>
 <main>
 <section id="home" class="forest stage" tabindex="-1">
 <div class="heroPic">${picture(0,'',true)}</div>
 <div class="heroText reveal"><p class="kicker">${esc(content.copy.location)}</p>
 <h1>Makayla<em><span class="crescent"></span>Moon${orbit}</em></h1>
 <p class="bio">${esc(content.copy.bio)}</p>
 <div class="actions"><button data-menu class="button primary">Explore my world ${arrow}</button><a class="button" href="#gallery">View gallery</a></div></div>
 ${marker(0)}</section>
 <section id="platforms" class="forest stage" tabindex="-1"><div class="platformPic">${picture(1)}</div>
 <div class="directory reveal"><p class="kicker">Platforms</p><h2>Find me <em>online</em></h2>
 ${directory.filter(row=>row[2].some(n=>accounts[n])).map(([ic,title,links])=>`<div class="linkRow"><h3>${icon(ic,21)}${title}</h3><div>${links.map(n=>external(n)).join('')}</div></div>`).join('')}
 </div>${marker(1)}</section>
 ${galleryMarkup()}
  <section id="services" class="editorial" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin">${picture(3)}<p class="small">Edmonton &nbsp; / &nbsp; Available for travel</p></div></div>
  <div class="reading"><p class="kicker">Services & rates</p><h2>Time <em>together</em></h2><p class="intro">${esc(content.copy.services)}</p>${accordion(policies,'service')}<a class="button primary" href="pay-card.html">Request a date ${arrow}</a></div></div>${marker(3)}</section>
  <section id="etiquette" class="editorial reverse" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin">${picture(7)}<p class="small">Makayla Moon &nbsp; / &nbsp; Etiquette</p></div></div><div class="reading"><p class="kicker">Etiquette</p><h2>Before <em>we meet</em></h2><p class="intro">${esc(content.copy.etiquette)}</p>${accordion(etiquette,'guide')}<a class="button primary" href="pay-card.html">Start a request ${arrow}</a></div></div>${marker(4)}</section>
  <section id="payments" class="editorial" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin">${picture(4)}<p class="small">Support &nbsp; / &nbsp; Choose your way</p></div></div><div class="reading"><p class="kicker">Support</p><h2>Choose <em>how</em></h2>
  <p class="intro">Back an initiative or simply show you care. Pick the way that works for you.</p>
  <div class="actions" style="margin-top:26px"><a class="button primary" href="pay-card.html">Card ${arrow}</a><a href="pay-crypto.html" class="inline">On-chain</a></div><p class="hint" style="margin-top:20px">Preview only. No payment is taken in this version.</p></div></div>${marker(5)}</section>
 <section id="letters" class="editorial reverse" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin"><span class="portraitSlot" data-page="letters"></span><p class="small">Moon Letters &nbsp; / &nbsp; News &amp; offers</p></div></div>
 <div class="reading"><p class="kicker">Newsletter</p><h2>Moon <em>Letters</em></h2>
 <p class="intro">A note from me when a new collection lands, with occasional news and offers. No noise, and you can leave whenever you like.</p>
 <form id="lettersForm" autocomplete="off" novalidate>
 <label>Email address<input type="email" id="letterEmail" placeholder="you@example.com" maxlength="254" autocomplete="email" required></label>
 <label class="consent"><input type="checkbox" id="letterConsent" required><span>I agree to receive the Makayla Moon newsletter with new collections, announcements and offers. I can unsubscribe at any time. <a href="#letters" data-info="privacy">Privacy</a>.</span></label>
 <div class="actions"><button class="button primary">Join the list ${arrow}</button><a href="#gallery" class="inline">See the collections</a></div>
 <p class="hint lettersNote">Preview only. Nothing is sent or saved. Each subscription would be confirmed by email, and links would expire in 24 hours. Text messages and the full opt-in flow are on the <a href="newsletter.html">signup page</a>.</p>
 </form>
 <div class="result" id="lettersResult" hidden tabindex="-1"><p class="kicker lettersFrom">Moon Letters</p><h3>You’re on the list</h3><p>A confirmation note would arrive at <b data-mail></b>. Open its link within 24 hours to confirm. Nothing was sent in this preview.</p><div class="actions"><button type="button" class="inline" id="lettersReset">Use a different email</button></div></div>
 </div></div>${marker(6)}</section>
 </main>
 <footer>${brand}<div>${external('Shop')}<a href="#letters">Newsletter</a><a href="studio.html">Studio</a><button data-info="contact">Contact</button><button data-info="privacy">Privacy</button><button data-info="terms">Terms</button></div><div><button id="leave">Exit</button></div></footer>`
}
function formMarkup(){
 return `<div class="testnote">Preview only. Use sample details. Nothing is sent or saved. <button type="button" id="example">Fill example</button></div>
 <ol class="steps">${['Plans','Contact','Review'].map((x,i)=>`<li>${pad(i+1)} &nbsp;${x}</li>`).join('')}</ol>
 <form id="request" method="post" autocomplete="off">
 <fieldset><legend>Your plans</legend>
 <label>Service<select id="service" required><option value="">Choose a service</option>${rates.map((r,i)=>`<option value="${i}">${optionName(i)}</option>`).join('')}</select></label>
 <div class="pair" id="places"><label>City<input id="city" required placeholder="Edmonton"></label><label>Location<select id="place" required><option value="">Choose a location</option><option>Incall · My location</option><option>Outcall · Your location</option><option>To be arranged</option></select></label></div>
 <div class="pair" id="when"><label>Preferred date<input type="date" id="date" required></label><label>Time in Edmonton<input type="time" id="time" required></label></div>
 <label>Additional details <span>Optional</span><textarea id="notes" placeholder="Plans, alternative dates or questions" maxlength="800" rows="2"></textarea></label>
 <div class="actions"><button class="button primary">Continue ${arrow}</button><a href="#services" class="inline">View rates</a></div>
 </fieldset>
 <fieldset disabled hidden><legend>How to reach you</legend>
 <div class="pair"><label>Full name<input required id="fullName" placeholder="Your name"></label><label>Pronouns <span>Optional</span><input id="pronouns" placeholder="Your pronouns"></label></div>
 <label>Email address<input required type="email" id="mail" placeholder="you@example.com"></label>
 <label>Have we met?<select id="met"><option>First meeting</option><option>Returning client</option></select></label>
 <p class="hint" id="first">For a first meeting, I handle screening and deposits over email.</p>
 <div class="pair" id="methods" hidden><label>Preferred contact<select id="channel"><option>Email</option><option>Phone call</option><option>Text message</option></select></label><label id="phonewrap" hidden>Phone number<input type="tel" id="phone" required></label></div>
 <div class="actions"><button class="button primary">Review request ${arrow}</button><button class="inline" type="button" data-step="0">Back</button></div></fieldset>
 <fieldset disabled hidden><legend>Review your details</legend><dl id="summary"></dl>
 <div class="actions"><button class="button primary">Preview receipt ${arrow}</button><button class="inline" type="button" data-step="1">Edit details</button></div></fieldset>
 </form>
 <div class="result" hidden tabindex="-1"><p class="kicker">Sample receipt · MM–024</p><h3>Awaiting review</h3><p>This is how a received request would appear. No email was sent and no time has been reserved.</p><div class="actions"><button type="button" class="button primary" data-info="schedule">Preview scheduling ${arrow}</button><button type="button" class="inline" id="reset">Start over</button></div></div>`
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
  result.hidden=true
  form.hidden=false
  mail.focus({preventScroll:true})
 }
}
function initRequest(){
 const form=$('#request')
 if(!form){
  all('[data-choice]').forEach(btn=>btn.onclick=()=>{ location.href='booking.html?service='+btn.dataset.choice })
  return
 }
 const fields=all('fieldset',form)
 let step=0
 const val=id=>$('#'+id).value.trim()
 const show=(id,flag)=>{
   const box=$('#'+id)
   box.hidden=!flag
   all('input,select',box).forEach(i=>i.disabled=!flag)
 }
 function sync(){
   const type=Number(val('service')), first=$('#met').selectedIndex===0
   show('places',![14,15,17].includes(type))
   show('when',![15,17].includes(type))
   show('methods',!first)
   show('first',first)
   show('phonewrap',!first&&val('channel')!=='Email')
   $('#date').min=new Date().toLocaleDateString('sv-SE',{timeZone:'America/Edmonton'})
 }
 function review(){
   const list=$('#summary')
   list.replaceChildren()
   const items=[['Service',optionName(val('service'))],['Location',$('#places').hidden?'':val('city')+' · '+val('place')],['Preference',$('#when').hidden?'':val('date')+' · '+val('time')+' Edmonton time'],['Notes',val('notes')],['Name',[val('fullName'),val('pronouns')].filter(Boolean).join(' · ')],['Email',val('mail')],['Contact',$('#methods').hidden?'First meeting · Email':val('channel')+($('#phonewrap').hidden?'':' · '+val('phone'))]]
   for(const [label,value] of items){
    if(!value)continue
    for(const [tag,text] of [['dt',label],['dd',value]]){
      const el=document.createElement(tag);el.textContent=text;list.append(el)
    }
   }
 }
 function go(n,focus=true){
   step=n
   fields.forEach((f,i)=>f.disabled=f.hidden=i!==n)
   all('.steps li').forEach((li,i)=>li.classList.toggle('active',i===n))
   $('.steps').hidden=form.hidden=n===3
   $('.result').hidden=n!==3
   if(n===2)review()
   sync()
   if(focus){
     const target=n===3?$('.result'):fields[n]
     target.tabIndex=-1;target.focus({preventScroll:true})
     $('.testnote').scrollIntoView({block:'start'})
   }
 }
 form.addEventListener('submit',e=>{e.preventDefault();go(step+1)})
 form.addEventListener('change',sync)
 all('[data-step]').forEach(b=>b.onclick=()=>go(Number(b.dataset.step)))
 $('#example').onclick=()=>{
   if(!val('service')) $('#service').value='1'
   for(const [key,value] of Object.entries({date:new Date(Date.now()+14*86400000).toISOString().slice(0,10),time:'17:30',city:'Edmonton',fullName:'Alex Example',mail:'alex@example.invalid',phone:'555 0100'})) $('#'+key).value=value
   $('#place').selectedIndex=3
   go(step===3?0:step,false)
   $('#example').textContent='Example filled'
 }
 $('#reset').onclick=()=>{form.reset();$('#example').textContent='Fill example';go(0)}
 all('[data-choice]').forEach(btn=>btn.onclick=()=>{
   $('#service').value=btn.dataset.choice;go(0,false);navigate('booking')
 })
 go(0,false)
}
const overview=$('#overview'),lightbox=$('#lightbox'),panel=$('#panel')
let active='home',selected=2,collection=0,slide=0
function navigate(id,expand,origin){
 const target=document.getElementById(id)
 if(!sections.includes(id))return
 entering=true
 setTimeout(()=>entering=false,400)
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
 // Lock to the section top. Direct scrollTo of the section's offsetTop is
 // exact; scrollIntoView + snap fight each other and stall between sections.
 // Adjacent hops animate smoothly; long jumps go instant (snap catches up).
 const dest=(detail||target)
 const y=dest.offsetTop-(detail?Math.round(parseFloat(getComputedStyle(detail).scrollMarginTop)||0):0)
 window.scrollTo({top:y,behavior:animate&&!viaMenu&&!far?'smooth':'instant'})
 if(animate&&(viaMenu||far)){
  const from=origin||'50% 45%'
  // Opacity-only: a transform on the snapped section shifts its snap
  // position (observed as a 77px drift) — never scale a scroll child.
  target.animate([{opacity:.4},{opacity:1}],{duration:420,easing:'cubic-bezier(.22,.84,.26,1)'})
 }
}
function openMenu(){
 selected=active==='home'?2:Math.max(0,tiles.indexOf(active))
 overview.innerHTML=`<div class="topline">${brand}${closeBtn}</div>
 <div class="menuInner"><div class="crescent"></div><h2 id="exploreTitle">Explore <em>my world</em></h2>
 <div class="tiles">${tiles.map((id,i)=>`<a href="#${id}" class="tile">${picture(i,'',true)}<span class="tileTitle"><span class="small">${pad(i+1)}</span>${id}</span><span class="round">${icon('up')}</span></a>`).join('')}</div>
 <div class="controls">${controls('move')}</div>
 <div class="extras"><a href="#letters">Newsletter</a><a href="#etiquette">Etiquette</a>${external('Shop')}</div></div>`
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
 light(overview,pageId(selected),"night")
 all('.tile').forEach((tile,i)=>{
  let d=i-selected
  if(innerWidth<=760)d=(d+7)%5-2
  tile.style.setProperty('--d',d)
  tile.style.setProperty('--s',1-Math.min(2,Math.abs(d))*.12)
  tile.classList.toggle('selected',d===0)
  tile.style.zIndex=5-Math.abs(d)
 })
 $('.controls span',overview).textContent=pad(selected+1)+' / 05'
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
  contact:['Get in touch',`<p>For availability, travel or a custom request, start with the booking form. You can add a question in the notes field.</p><p class="hint">Preview only. Please use sample details.</p><a class="button primary" href="booking.html">View form ${arrow}</a>`],
  privacy:['Privacy',`<p>This preview keeps your sample answers in the open page. It does not submit the form or save your details. Use “Start over” after the receipt or exit to clear the form.</p><p>Social, streaming and shop links open external websites with their own privacy practices.</p><p class="hint">Draft space for the live site’s collection, retention and deletion policy.</p>`],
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
  const r=link.getBoundingClientRect()
  navigate(link.hash.slice(1),d.expand,link.classList.contains('tile')?`${r.x+r.width/2}px ${r.y+r.height/2}px`:null)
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
 if(!$('#site').hidden)navigate(sections.includes(location.hash.slice(1))?location.hash.slice(1):'home')
}
window.addEventListener('popstate',followHash)
window.addEventListener('scrollend',()=>{
 if(entering)return
 const y=window.scrollY
 const id=sections.map(s=>[s,document.getElementById(s).offsetTop]).reduce((best,[s,o])=>Math.abs(y-o)<Math.abs(best[1]-y)?[s,o]:best,[sections[0],document.getElementById(sections[0]).offsetTop])
 const box=document.getElementById(id[0])
 const rect=box.getBoundingClientRect()
 if(Math.abs(rect.top)>2)window.scrollTo({top:id[1],behavior:'instant'})
})
window.addEventListener('scroll',track,{passive:true})
window.addEventListener('resize',()=>{if(overview.open)refreshMenu();track()})
let entering=false
function setEntering(flag){entering=flag}
window.setEntering=setEntering
$('#enter').onclick=()=>{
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
 initRequest()
 setupScenes()
 initLetters()
 const lettersSlot=$('#letters .portraitSlot')
 if(lettersSlot){const set=sets[1]||sets[0],id=(set&&set.photos[1])||(set&&set.photos[0]);if(id)lettersSlot.outerHTML=imageTag(id)}
 followHash()
 track()
}
$('#exit').onclick=()=>{
 $('.welcome').hidden=true
 $('.preview').hidden=true
 $('#entry').classList.remove('forest')
 $('#entry').insertAdjacentHTML('beforeend','<button class="button" id="return">Return to age check</button>')
 $('#return').focus()
 $('#return').onclick=()=>{
  $('#return').remove()
  $('.welcome').hidden=$('.preview').hidden=false
  $('#entry').classList.add('forest')
  $('#enter').focus()
 }
}
