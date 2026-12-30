const accounts=content.links
const shapes={
star:'<path fill="currentColor" stroke="none" d="M12 0C13.5 9.5 14.5 10.5 24 12C14.5 13.5 13.5 14.5 12 24C10.5 14.5 9.5 13.5 0 12C9.5 10.5 10.5 9.5 12 0Z"/>',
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
}
function icon(t,n=20,style=''){return '<svg aria-hidden="true" width="'+n+'" height="'+n+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" style="'+style+'">'+shapes[t]+'</svg>'}

const $ = (s,scope=document)=>scope.querySelector(s)
const all = (s,scope=document)=>[...scope.querySelectorAll(s)]
const pad = n=>String(n).padStart(2,'0')
const reduce = matchMedia('(prefers-reduced-motion: reduce)')
const arrow = icon('arr',20)
const hasAccount = name=>Object.hasOwn(accounts,name)&&!!accounts[name]
const external = (name,txt=esc(name))=>!hasAccount(name)?"":`<a href="${esc(accounts[name])}" target="_blank" rel="noopener noreferrer" aria-label="${esc(name)}, opens in a new tab">${txt} ${icon('up',14)}</a>`
const closeBtn = `<button class="round" data-close aria-label="Close">${icon('close')}</button>`
const controls = type=>`<button type="button" class="round prev" data-${type}="-1" aria-label="Previous ${type==='slide'?'photo':'destination'}">${arrow}</button>${type==='move'?'<span class="small" aria-live="polite"></span>':''}<button type="button" class="round" data-${type}="1" aria-label="Next ${type==='slide'?'photo':'destination'}">${arrow}</button>`
const sectionNames={home:'Home',platforms:'Platforms',gallery:'Gallery',services:'Services & rates',etiquette:'Etiquette'}
const sections=Object.keys(sectionNames)
const directory=[
 ['heart','Follow',['Instagram','TikTok','X']],
 ['live','Watch live',['Twitch','Kick','Chaturbate']],
 ['unlock','Subscribe',['Fansly','OnlyFans']],
 ['star','Videos',['Pornhub']],
 ['gift','Gifts & merch',['Wishlist','Shop']]
]
const platformRows=()=>{
 const known=new Set(directory.flatMap(row=>row[2]))
 const other=Object.keys(accounts).filter(name=>!known.has(name)&&hasAccount(name))
 return [...directory,['star','Other platforms',other]].filter(row=>row[2].some(hasAccount))
}
const bookingHref=id=>'booking.html?service='+id
const priceRows=group=>services.filter(s=>s.group===group).map(s=>`<a class="rate" data-choice="${s.id}" href="${bookingHref(s.id)}" aria-label="${esc([s.duration,s.name,priceText(s),serviceNote(s),'Preview request'].filter(Boolean).join(' · '))}"><span>${esc(s.duration||'')}</span><span>${esc(s.name)}</span><span>${priceText(s)}</span>${icon('up',15)}</a>`).join('')
const choice=(id,txt)=>services.some(s=>s.id===id)?`<a class="inline" data-choice="${id}" href="${bookingHref(id)}">${txt} · ${priceText(serviceById(id))} ${arrow}</a>`:''
const depositPolicyLink='<p><a href="#services" data-expand="service4">Deposits &amp; cancellations</a></p>'
// Built per render: the published services collection may replace `services` after load.
const policies=()=>[
 ['In person',`<p>For a first meeting, I love a two-hour date. For three hours or longer, please plan to include a meal. Coffee and cocktail consultations are prepaid in full. The eight and fourteen-hour daytime options cover waking hours.</p>${depositPolicyLink}${priceRows('local')}`],
 ['Extended stays',`<p>From dinner and breakfast to an entire weekend away. Please read my <a href="#etiquette" data-expand="guide2">overnight and travel notes</a> before choosing a stay.</p>${depositPolicyLink}${priceRows('stay')}`],
 ['Travel',`<h4>Drive me to you</h4><p>${driving}</p><h4>Sponsored tours</h4><p>Allow at least four hours together and cover travel. I take care of lodging.</p><h4>Fly me to you</h4><p>Allow at least six hours, from $1,800. Domestic trips are the consideration plus airfare and lodging. International trips are prepaid and include an additional $1,500 for travel and expenses.</p><h4>Travel together</h4><p>${flights} We can plan days together and days apart. Travelling together is for established clients.</p><h4>A special FMTY offering</h4><p>A split-day arrangement counted as a four-day booking. Ask me to work the days around your plans.</p>${depositPolicyLink}${choice(16,'Ask about travel')}`],
 ['Remote',`<p>We can catch up by phone or video. For established clients, a month of messages includes a daily note and a photo by text or email.</p>${priceRows('remote')}`],
 ['Deposits & cancellations',`<p>${deposits}</p><p>${flights}</p><p>${cancellations}</p>`],
 ['Details & options',`<p>I see people aged 21 and over for dates. If you’d like a different length, a couples date or a duo, share what you have in mind.</p><h4>In-date extension — $400/hr</h4><p>If you’re not ready for our date to end, we can extend our time together while in session, if I am available to do so.</p><h4>Incall</h4><p>A hotel incall is available for an additional deposit: $89–120 during the day, $180–250 at night. Once we become trusted and established friends, an incall fee will not be necessary.</p><h4>Couples and duos</h4><p>I do date couples and I do offer duos. For duos, the other provider must be bisexual and/or pansexual. Please reach out for more information.</p>${depositPolicyLink}${choice(18,'Plan something different')}`],
 ['VIP arrangements',`<p>${vipTerms}</p>${choice(17,'Ask about VIP')}`]
]
const etiquette=[
  ['Making a first request',`<p>Try the <a href="booking.html">request preview</a> with sample details. Nothing is sent. Tell me your plans, timing and location. For a first meeting, I handle screening and deposits over email. Once those are complete we can arrange to talk by phone or text.</p><p>Allow time for a reply before making travel plans. I’ll confirm the details with you personally.</p>`],
 ['Before we meet',`<p>Please arrive on time, freshly showered and ready to enjoy our time together. If you’re running behind, let me know. Please avoid arriving early.</p><p>Leave the agreed amount in an unsealed envelope somewhere visible when we meet. In public, a card or a small gift bag works well.</p><p>Your booking is for time and companionship. Respect, mutual consent and clear boundaries matter to me. If you have a particular request, please ask ahead of time.</p>`],
 ['Overnights & travel',`<p>Let me know what you’d like your evening to look like. For multiple nights, please allow six to seven hours of sleep each night. On stays of 24 hours or longer, I need two to three hours of quiet time each day.</p><p>I arrange my own flights. Please review the <a href="#services" data-expand="service2">travel details</a> and <a href="#services" data-expand="service4">deposit policy</a> before finalizing plans.</p>`]
]
const accordion=(rows,id)=>rows.map(([title,copy],i)=>`<details id="${id+i}"><summary><span class="small">${pad(i+1)}</span>${title}<span class="plus"></span></summary><div class="prose">${copy}</div></details>`).join('')
function marker(id){
 const i=sections.indexOf(id)
 const next=sections[i+1]
 return `<div class="marker"><span class="meter small">${pad(i+1)} <i style="--i:${(i+1)/sections.length*100}%"></i> ${pad(sections.length)}</span><a class="scroll small" href="#${next||'home'}">${icon('down',16)} ${next?'Next · '+next:'Back to top'}</a><div class="social">${external('Instagram',icon('ig'))}${external('Twitch',icon('twitch'))}${external('X',icon('x'))}</div></div>`
}