'use strict'
// Booking page logic: renders the shared 3-step form, preselects ?service=N.
const content=JSON.parse(document.querySelector('#content').textContent)
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const $=(s,scope=document)=>scope.querySelector(s)
const all=(s,scope=document)=>[...scope.querySelectorAll(s)]
const pad=n=>String(n).padStart(2,'0')
const reduce=matchMedia('(prefers-reduced-motion: reduce)')

$('#bookingIntro').textContent=content.copy.booking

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
const arrow='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12H22M15 5L22 12L15 19"/></svg>'

function formMarkup(){
 return `<div class="testnote">Preview only. Use sample details. Nothing is sent or saved. <button type="button" id="example">Fill example</button></div>
 <ol class="steps">${['Plans','Contact','Review'].map((x,i)=>`<li>${pad(i+1)} &nbsp;${x}</li>`).join('')}</ol>
 <form id="request" method="post" autocomplete="off">
 <fieldset><legend>Your plans</legend>
 <label>Service<select id="service" required><option value="">Choose a service</option>${rates.map((r,i)=>`<option value="${i}">${optionName(i)}</option>`).join('')}</select></label>
 <div class="pair" id="places"><label>City<input id="city" required placeholder="Edmonton"></label><label>Location<select id="place" required><option value="">Choose a location</option><option>Incall · My location</option><option>Outcall · Your location</option><option>To be arranged</option></select></label></div>
 <div class="pair" id="when"><label>Preferred date<input type="date" id="date" required></label><label>Time in Edmonton<input type="time" id="time" required></label></div>
 <label>Additional details <span>Optional</span><textarea id="notes" placeholder="Plans, alternative dates or questions" maxlength="800" rows="3"></textarea></label>
 <div class="actions"><button class="button primary">Continue ${arrow}</button><a href="index.html#services" class="inline">View rates</a></div>
 </fieldset>
 <fieldset disabled hidden><legend>How to reach you</legend>
 <div class="pair"><label>Full name<input required id="fullName" placeholder="Your name"></label><label>Pronouns <span>Optional</span><input id="pronouns" placeholder="Your pronouns"></label></div>
 <label>Email address<input required type="email" id="mail" placeholder="you@example.com"></label>
 <label>Have we met?<select id="met"><option>First meeting</option><option>Returning client</option></select></label>
 <p class="hint" id="first">For a first meeting, I handle screening and deposits over email.</p>
 <div class="pair" id="methods" hidden><label>Preferred contact<select id="channel"><option>Email</option><option>Phone call</option><option>Text message</option></select></label><label id="phonewrap" hidden>Phone number<input type="tel" id="phone" required></label></div>
 <div class="actions"><button class="button primary">Review request ${arrow}</button><button class="inline" type="button" data-step="0">Back</button></div></fieldset>
 <fieldset disabled hidden><legend>Review your details</legend><dl id="summary"></dl>
 <div class="actions"><button class="button primary" id="submitBtn">Preview receipt ${arrow}</button><button class="inline" type="button" data-step="1">Edit details</button></div></fieldset>
 </form>
 <div class="result" hidden tabindex="-1"><p class="kicker">Sample receipt · MM–024</p><h3>Awaiting review</h3><p>This is how a received request would appear. No email was sent and no time has been reserved.</p><div class="actions"><button type="button" class="inline" id="reset">Start over</button><a class="button" href="./">Return to the site</a></div></div>`
}

function initRequest(preselect){
 const form=$('#request'), fields=all('fieldset',form)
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
   all('.steps li').forEach((li,i)=>{
    if(i===n)li.setAttribute('aria-current','step')
    else li.removeAttribute('aria-current')
   })
   $('.steps').hidden=form.hidden=n===3
   $('.result').hidden=n!==3
   if(n===2)review()
   sync()
   if(focus){
     const target=n===3?$('.result'):fields[n]
     target.tabIndex=-1;target.focus({preventScroll:true})
     target.scrollIntoView({behavior:reduce.matches?'instant':'smooth',block:'start'})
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
 go(0,false)
 if(preselect!=null && rates[preselect]){
   $('#service').value=String(preselect)
   sync()
 }
}

const host=$('#formHost')
host.innerHTML=formMarkup()
const params=new URLSearchParams(location.search)
const preselect=params.get('service')!==null?Number(params.get('service')):null
initRequest(preselect)
