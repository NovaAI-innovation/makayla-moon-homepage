// Booking page logic: renders the shared 3-step form, preselects ?service=N.
const content=JSON.parse(document.querySelector('#content').textContent)
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const $=(s,scope=document)=>scope.querySelector(s)
const all=(s,scope=document)=>[...scope.querySelectorAll(s)]
const pad=n=>String(n).padStart(2,'0')
const reduce=matchMedia('(prefers-reduced-motion: reduce)')

// Only explicitly approved public EmailJS identifiers can enable sending.
const EMAIL_CONFIG=JSON.parse(document.getElementById('emailConfig').textContent)
const SEND_ENABLED=!!EMAIL_CONFIG
// One field must not be able to forge a header line: control characters and repeated
// whitespace are collapsed and the length is capped.
const singleLine=(text,cap)=>String(text??'').replace(/[\u0000-\u001f\u007f]+/g,' ').replace(/\s+/g,' ').trim().slice(0,cap)

$('#bookingIntro').textContent=SEND_ENABLED?'Send your details to Makayla for her to review. A request does not reserve a time.':content.copy.booking
$('#bookingTitle').innerHTML=SEND_ENABLED?'Send a <em>request</em>':'Preview a <em>request</em>'

const arrow='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12H22M15 5L22 12L15 19"/></svg>'
// FR8: the eight date lengths offered by the deployed booking form.
const LENGTHS=['Half Hour','1 Hour','2 Hours','3 Hours','Half Day (4-6 hours)','Full Day (8+ hours)','Overnight','Weekend']

function formMarkup(){
 return `<div class="testnote">${SEND_ENABLED?"Requests are sent to Makayla. Use your real details.":"Preview only. Use sample details. Nothing is sent or saved."} ${SEND_ENABLED?'':'<button type="button" id="example">Fill example</button>'}</div>
 <ol class="steps">${['Plans','Contact','Review'].map((x,i)=>`<li>${pad(i+1)} &nbsp;${x}</li>`).join('')}</ol>
 <form id="request" method="post">
 <fieldset><legend>Your plans</legend>
 <label>Service<select id="service" required aria-describedby="selection"><option value="">Choose a service</option>${services.map(s=>`<option value="${s.id}">${esc(optionName(s))}</option>`).join('')}</select></label>
 <p id="selection" role="status" hidden></p>
 <p id="goneService" role="status" hidden></p>
 <div class="terms"></div>
 <details id="rates"><summary>View all rates<span class="plus"></span></summary>
 <ul>${services.map(s=>`<li>${esc(serviceSummary(s))}</li>`).join('')}</ul></details>
 <label id="flexible" class="consent" hidden><input type="checkbox" id="questionOnly">I have a question. Timing and location are still open.</label>
 <div class="pair" id="places"><label>City<input id="city" required placeholder="Edmonton"></label><label>Location<select id="place" required><option value="">Choose a location</option><option>Incall · My location</option><option>Outcall · Your location</option><option>To be arranged</option></select></label></div>
 <label id="lengthWrap"><span id="lengthLabel">Date length</span><select id="dateLength"><option value="">Choose a length</option>${LENGTHS.map(x=>`<option>${esc(x)}</option>`).join('')}</select></label>
 <div class="pair" id="when"><label>Preferred date<input type="date" id="date" required></label><label>Time in Edmonton<input type="time" id="time" required></label></div>
 <label><span id="noteLabel">Additional details (optional)</span><textarea id="notes" placeholder="Plans, alternative dates or questions" maxlength="800" rows="3"></textarea></label>
 <div class="actions"><button class="button primary">Continue ${arrow}</button></div>
 </fieldset>
 <fieldset disabled hidden><legend>How to reach you</legend>
 <div class="pair"><label>Full name<input required id="fullName" autocomplete="name" placeholder="Your name"></label><label>Pronouns <span>Optional</span><input id="pronouns" placeholder="Your pronouns"></label></div>
 <label>Email address<input required type="email" id="mail" autocomplete="email" placeholder="you@example.com"></label>
 <label>Have we met?<select id="met"><option>First meeting</option><option>Returning client</option></select></label>
 <p class="hint" id="first">For a first meeting, I handle screening and deposits over email.</p>
 <div class="pair" id="methods"><label>Preferred contact<select id="channel"><option>Email</option><option>Phone call</option><option>Text message</option></select></label></div>
 <label id="phonewrap">Phone number<input type="tel" id="phone" autocomplete="tel" required aria-describedby="phoneHint"><small id="phoneHint">Use 7–15 digits, for example +1 780 555 0123.</small></label>
 <div class="actions"><button class="button primary">Review request ${arrow}</button><button class="inline" type="button" data-step="0">Back</button></div></fieldset>
 <fieldset disabled hidden><legend>Review your details</legend><dl id="summary"></dl><div class="terms"></div>
 <p id="sendFeedback" role="status" aria-live="polite" tabindex="-1"></p><div class="actions"><button class="button primary" id="submitBtn">${SEND_ENABLED?"Send request":"Preview request"} ${arrow}</button><button class="inline" type="button" data-step="1">Edit details</button></div></fieldset>
 </form>
 <div class="result" hidden tabindex="-1"><p class="kicker" id="resultKicker">Preview only</p><h3 id="resultHeading">Nothing was sent</h3><p id="resultBody">This sample request hasn’t been submitted. No time has been reserved and no payment was taken.</p><div class="actions"><button type="button" class="inline" id="reset">Start over</button><a class="button" href="index.html">Return to the site</a></div></div>`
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
 function validateInput(input){
   const value=input.value.trim()
   if(input.id==='phone'){
     const digits=value.replace(/\D/g,'').length
     const ok=/^\+?[0-9 ().-]+$/.test(value)&&digits>=7&&digits<=15
     input.setCustomValidity(!input.value||ok?'':'Enter a phone number with 7–15 digits, such as +1 780 555 0123.')
   }else{
     input.setCustomValidity(input.required&&input.value&&!value?'Please enter more than spaces.':'')
   }
 }
 const checked=[$('#city'),$('#fullName'),$('#phone'),$('#notes')]
 const clock=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Edmonton',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'})
 function edmonton(date){
   if(isNaN(date.getTime()))return ''
   const parts=Object.fromEntries(clock.formatToParts(date).map(p=>[p.type,p.value]))
   return parts.year+'-'+parts.month+'-'+parts.day+' '+parts.hour+':'+parts.minute
 }
 function checkTime(){
   const now=edmonton(new Date())
   $('#date').min=now.slice(0,10)
   const chosen=val('date')+' '+val('time')
   let error=''
   if(val('date')&&val('time')){
     if(chosen<=now)error='Choose a future date and time in Edmonton.'
     // A local time skipped by the spring clock change has no matching instant.
     else if(!['-06:00','-07:00'].some(offset=>edmonton(new Date(val('date')+'T'+val('time')+offset))===chosen))
       error='This time does not exist in Edmonton. Choose another time.'
   }
   $('#time').setCustomValidity(error)
 }
 for(const input of [$('#date'),$('#time')])input.addEventListener('input',checkTime)
 for(const input of checked)input.addEventListener('input',()=>validateInput(input))
 let lastService
 function sync(){
   const service=serviceById(val('service')), first=$('#met').selectedIndex===0
   if(lastService!==service){
     lastService=service
     $('#selection').hidden=!service
     $('#selection').textContent=service?serviceSummary(service):''
     const terms=service?serviceTerms(service):[]
     for(const box of all('.terms',form)){
       box.innerHTML=terms.length?`<details><summary>${service.group==='vip'?'VIP terms':'Payments & cancellations'}<span class="plus"></span></summary><div class="prose">${terms.map(t=>`<p>${esc(t)}</p>`).join('')}</div></details>`:''
     }
   }
   const flexible=service?.group==='travel'||service?.group==='custom'
   show('flexible',flexible)
   if(!flexible)$('#questionOnly').checked=false
   const question=$('#questionOnly').checked||service?.group==='vip'
   $('#notes').required=question
   $('#noteLabel').textContent=question?'Your question or plan (required)':'Additional details (optional)'
   show('places',!question&&service?.location!==false)
   show('when',!question&&service?.timing!==false)
   // A service with its own duration already fixes the length; the selector
   // stays for open-ended plans so one question never asks twice.
   const timedLength=!question&&service?.timing!==false&&!service?.duration
   show('lengthWrap',timedLength)
   $('#dateLength').required=timedLength
   if(!timedLength)$('#dateLength').value=''
   show('first',first)
   show('methods',true)
   checked.forEach(validateInput)
   checkTime()
 }
 function review(){
   const list=$('#summary')
   list.replaceChildren()
   const items=[['Service',serviceSummary(serviceById(val('service')))],['Location',$('#places').hidden?'':val('city')+' · '+val('place')],['Preference',$('#questionOnly').checked?'Flexible timing and location':$('#when').hidden?'':val('date')+' · '+val('time')+' Edmonton time'],['Length',effectiveLength()],['Notes',val('notes')],['Name',[val('fullName'),val('pronouns')].filter(Boolean).join(' · ')],['Email',val('mail')],['Meeting history',val('met')],['Contact',$('#methods').hidden?'First meeting · Email':val('channel')+($('#phonewrap').hidden?'':' · '+val('phone'))]]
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
     const anchor=n===3?target:$('.steps')
     anchor.scrollIntoView({behavior:reduce.matches?'instant':'smooth',block:'start'})
   }
 }
 // Email template contract. Variable names match the template already deployed with the
 // original site where applicable. The provider template must pin the recipient;
 // the browser sends no recipient override.
 // The effective length: derived from a fixed-duration service, or the visitor
 // choice when the plan is open-ended. Empty for flexible inquiries.
 function effectiveLength(){
  const service=serviceById(val('service'))
  if(!service||$('#questionOnly').checked||service.timing===false)return ''
  return $('#lengthWrap').hidden?(service.duration||''):val('dateLength')
 }
 function payload(){
 const service=serviceById(val('service')),question=$('#questionOnly').checked
 const when=!$('#when').hidden,places=!$('#places').hidden
 const name=singleLine(val('fullName'),120),mail=singleLine(val('mail'),254),notes=singleLine(val('notes'),800)
 const preferred=when?val('date')+' '+val('time')+' (America/Edmonton)':''
 // The text block repeats every applicable field, so the email stays complete even where
 // the template prints only the message.
 const message=['New booking request from '+name,'',
 'CLIENT INFORMATION','Name: '+name,'Email: '+mail,'Phone: '+val('phone'),
 'Pronouns: '+(val('pronouns')||'Not given'),'Preferred contact: '+val('channel'),
 'Meeting history: '+val('met'),'Flexible inquiry: '+(question?'Yes, timing and location are open':'No'),'',
 'BOOKING DETAILS','Service: '+(service?serviceSummary(service):'Not selected'),
 'Desired city: '+(places?singleLine(val('city'),120):'To be arranged'),
 'Location: '+(places?val('place'):'To be arranged'),
 'Date length: '+(effectiveLength()||'Not yet chosen'),
 'Preferred date and time: '+(preferred||'Flexible'),'',
 'ADDITIONAL INFORMATION',notes||'None provided'].join('\n')
 return {
 subject:'New Booking Request from '+name,
 from_name:name,from_email:mail,reply_to:mail,
 client_name:name,client_email:mail,client_phone:val('phone'),client_pronouns:val('pronouns'),
 preferred_contact:val('channel'),desired_city:places?singleLine(val('city'),120):'',
 date_length:effectiveLength(),preferred_datetime:preferred,
 location_type:places?val('place'):'',
 additional_info:notes||'None provided',message,
 // Structured extras for the owner's records and any future template.
 service_id:val('service'),service:serviceSummary(service),
 meeting_history:val('met'),flexible_inquiry:question?'Yes':'No',
 location_preference:places?val('place'):'',
 preferred_date:when?val('date'):'',preferred_time:when?val('time'):'',
 timezone:'America/Edmonton'
 }
 }
 // A short gap between send attempts mirrors the provider's own abuse control and keeps a
 // double click from becoming two emails.
 const ATTEMPT_GAP=3000
 let sending=false,lastAttempt=0
 const feedback=$('#sendFeedback'), btn=$('#submitBtn')
 function validateAll(){
   for(const n of [0,1]){
     go(n,false)
     if(!form.reportValidity())return false
   }
   go(2,false)
   return true
 }
 async function send(){
 if(sending)return
 // A second attempt inside the gap is refused locally; nothing is sent.
 const wait=ATTEMPT_GAP-(Date.now()-lastAttempt)
 if(wait>0){feedback.textContent='One moment. You can send again in '+Math.ceil(wait/1000)+' seconds.';return}
 if(!validateAll())return
 sending=true;lastAttempt=Date.now()
   btn.disabled=true
   $('[data-step="1"]').disabled=true
   btn.textContent='Sending…'
   feedback.textContent='Sending your request…'
   form.setAttribute('aria-busy','true')
   const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),15000)
   let accepted=false
   try{
     const res=await fetch('https://api.emailjs.com/api/v1.0/email/send',{
       method:'POST',headers:{'content-type':'application/json'},credentials:'omit',redirect:'error',
       body:JSON.stringify({user_id:EMAIL_CONFIG.public_key,service_id:EMAIL_CONFIG.service_id,template_id:EMAIL_CONFIG.template_id,template_params:payload()}),signal:ctrl.signal
     })
     if(res.ok){
       accepted=true
       $('#resultKicker').textContent='Email provider accepted request'
       $('#resultHeading').textContent='Request accepted for sending'
       $('#resultBody').textContent='The email provider accepted your request. Inbox delivery is not confirmed and no appointment is confirmed or reserved. Makayla will respond if she receives it.'
     }else if(res.status>=400&&res.status<500&&res.status!==408){
       feedback.textContent='The email provider rejected the request. Your details are kept. You may try again manually.'
     }else{
       feedback.textContent='The email outcome is uncertain. Your details are kept. Check for a reply before trying again; another send may duplicate your email.'
     }
   }catch(err){
     feedback.textContent=(err.name==='AbortError'?'The request timed out.':'The connection failed.')+' The email outcome is uncertain. Your details are kept. Check for a reply before trying again; another send may duplicate your email.'
   }finally{
     clearTimeout(timer)
     sending=false;btn.disabled=false;$('[data-step="1"]').disabled=false
     btn.innerHTML='Send request '+arrow
     form.removeAttribute('aria-busy')
     if(accepted)go(3)
     else feedback.focus()
   }
 }
 form.addEventListener('submit',e=>{
   e.preventDefault()
   if(sending||step===3)return
   sync()
   if(!form.reportValidity())return
   if(step===2&&SEND_ENABLED){send();return}
   go(step+1)
 })

 form.addEventListener('change',sync)
 all('[data-step]').forEach(b=>b.onclick=()=>{if(!sending)go(Number(b.dataset.step))})
 if($('#example'))$('#example').onclick=()=>{
   if(!val('service')) $('#service').value='1'
   for(const [key,value] of Object.entries({date:new Date(Date.now()+14*86400000).toISOString().slice(0,10),time:'17:30',city:'Edmonton',fullName:'Alex Example',mail:'alex@example.invalid',phone:'+1 780 555 0123'})) $('#'+key).value=value
   if($('#dateLength').required&&!val('dateLength'))$('#dateLength').value='2 Hours'
   $('#place').selectedIndex=3
   if($('#notes').required&&!val('notes'))$('#notes').value='Could you explain the available options?'
   go(step===3?0:step,false)
   $('#example').textContent='Example filled'
 }
 $('#reset').onclick=()=>{
   form.reset()
   for(const details of all('details',form))details.open=false
   $('#summary').replaceChildren()
   if($('#example'))$('#example').textContent='Fill example'
   feedback.textContent=''
   go(0)
 }
 go(0,false)
 if(serviceById(preselect)){
   $('#service').value=String(preselect)
   sync()
 }
}

const host=$('#formHost')
const params=new URLSearchParams(location.search)
const bookingApi=JSON.parse($('#bookingApi').textContent)
const serviceStatus=$('#bookingServicesStatus')
function showRequest(){
 host.innerHTML=formMarkup()
 initRequest(params.get('service'))
 if(params.has('service')&&!serviceById(params.get('service')))noteGoneService()
}
function lastAgeConfirmation(){
 try{
  const record=JSON.parse(localStorage.getItem('ageVerified'))
  const at=record?.at, age=Date.now()-at
  return typeof at==='number'&&age>=0&&age<30*864e5
 }catch(e){return false}
}
async function loadBookingServices(){
 host.replaceChildren()
 serviceStatus.hidden=false
 serviceStatus.textContent='Loading current services…'
 const ctrl=new AbortController(), timer=setTimeout(()=>ctrl.abort(),1200)
 try{
  const res=await fetch(bookingApi,{headers:{Accept:'application/json'},credentials:'omit',redirect:'error',signal:ctrl.signal})
  if(!res.ok)throw new Error('Published services unavailable')
  const result=await res.json()
  if(!applyServices((result?.data??result)?.services))throw new Error('Invalid published services')
  serviceStatus.textContent=services.length?'':'No services are currently published.'
  serviceStatus.hidden=!!services.length
 }catch(e){
  serviceStatus.textContent='Current services could not be loaded. Showing the built-in list; ask Makayla to confirm availability and pricing.'
 }finally{
  clearTimeout(timer)
  showRequest()
 }
}
// Story 6.3: a link that names no current service is announced, never silently rerouted.
function noteGoneService(){
 const gone=$('#goneService')
 gone.hidden=false
 gone.textContent='This link does not match a current service. Choose from the list below; nothing has been selected for you.'
}
if(!bookingApi)showRequest()
else if(lastAgeConfirmation())loadBookingServices()
else{
 const confirm=document.createElement('button')
 confirm.type='button'
 confirm.className='button primary'
 confirm.textContent='I am 21 or older · Continue'
 confirm.onclick=()=>{
  try{localStorage.setItem('ageVerified',JSON.stringify({at:Date.now()}))}catch(e){}
  loadBookingServices().then(()=>$('#service').focus())
 }
 host.append(confirm)
}

// The booking header shares the site transparent-to-scrolled behaviour.
const bookingHeader=document.querySelector('.bookingHeader')
if(bookingHeader)addEventListener('scroll',()=>bookingHeader.classList.toggle('scrolled',scrollY>30),{passive:true})
