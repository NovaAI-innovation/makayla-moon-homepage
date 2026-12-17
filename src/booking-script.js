// Booking page logic: renders the shared 3-step form, preselects ?service=N.
const content=JSON.parse(document.querySelector('#content').textContent)
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const $=(s,scope=document)=>scope.querySelector(s)
const all=(s,scope=document)=>[...scope.querySelectorAll(s)]
const pad=n=>String(n).padStart(2,'0')
const reduce=matchMedia('(prefers-reduced-motion: reduce)')

$('#bookingIntro').textContent=content.copy.booking

const arrow='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12H22M15 5L22 12L15 19"/></svg>'

function formMarkup(){
 return `<div class="testnote">Preview only. Use sample details. Nothing is sent or saved. <button type="button" id="example">Fill example</button></div>
 <ol class="steps">${['Plans','Contact','Review'].map((x,i)=>`<li>${pad(i+1)} &nbsp;${x}</li>`).join('')}</ol>
 <form id="request" method="post">
 <fieldset><legend>Your plans</legend>
 <label>Service<select id="service" required aria-describedby="selection"><option value="">Choose a service</option>${services.map(s=>`<option value="${s.id}">${esc(optionName(s))}</option>`).join('')}</select></label>
 <p id="selection" role="status" hidden></p>
 <div class="terms"></div>
 <details id="rates"><summary>View all rates<span class="plus"></span></summary>
 <ul>${services.map(s=>`<li>${esc(serviceSummary(s))}</li>`).join('')}</ul></details>
 <label id="flexible" class="consent" hidden><input type="checkbox" id="questionOnly">I have a question. Timing and location are still open.</label>
 <div class="pair" id="places"><label>City<input id="city" required placeholder="Edmonton"></label><label>Location<select id="place" required><option value="">Choose a location</option><option>Incall · My location</option><option>Outcall · Your location</option><option>To be arranged</option></select></label></div>
 <div class="pair" id="when"><label>Preferred date<input type="date" id="date" required></label><label>Time in Edmonton<input type="time" id="time" required></label></div>
 <label><span id="noteLabel">Additional details (optional)</span><textarea id="notes" placeholder="Plans, alternative dates or questions" maxlength="800" rows="3"></textarea></label>
 <div class="actions"><button class="button primary">Continue ${arrow}</button></div>
 </fieldset>
 <fieldset disabled hidden><legend>How to reach you</legend>
 <div class="pair"><label>Full name<input required id="fullName" autocomplete="name" placeholder="Your name"></label><label>Pronouns <span>Optional</span><input id="pronouns" placeholder="Your pronouns"></label></div>
 <label>Email address<input required type="email" id="mail" autocomplete="email" placeholder="you@example.com"></label>
 <label>Have we met?<select id="met"><option>First meeting</option><option>Returning client</option></select></label>
 <p class="hint" id="first">For a first meeting, I handle screening and deposits over email.</p>
 <div class="pair" id="methods" hidden><label>Preferred contact<select id="channel"><option>Email</option><option>Phone call</option><option>Text message</option></select></label><label id="phonewrap" hidden>Phone number<input type="tel" id="phone" autocomplete="tel" required aria-describedby="phoneHint"><small id="phoneHint">Use 7–15 digits, for example +1 780 555 0123.</small></label></div>
 <div class="actions"><button class="button primary">Review request ${arrow}</button><button class="inline" type="button" data-step="0">Back</button></div></fieldset>
 <fieldset disabled hidden><legend>Review your details</legend><dl id="summary"></dl><div class="terms"></div>
 <div class="actions"><button class="button primary" id="submitBtn">Preview receipt ${arrow}</button><button class="inline" type="button" data-step="1">Edit details</button></div></fieldset>
 </form>
 <div class="result" hidden tabindex="-1"><p class="kicker">Sample receipt · MM–024</p><h3>Nothing was sent</h3><p>This sample request hasn’t been submitted. No time has been reserved and no payment was taken.</p><div class="actions"><button type="button" class="inline" id="reset">Start over</button><a class="button" href="index.html">Return to the site</a></div></div>`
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
   show('methods',!first)
   show('first',first)
   show('phonewrap',!first&&val('channel')!=='Email')
   if($('#phonewrap').hidden)$('#phone').value=''
   checked.forEach(validateInput)
   checkTime()
 }
 function review(){
   const list=$('#summary')
   list.replaceChildren()
   const items=[['Service',serviceSummary(serviceById(val('service')))],['Location',$('#places').hidden?'':val('city')+' · '+val('place')],['Preference',$('#questionOnly').checked?'Flexible timing and location':$('#when').hidden?'':val('date')+' · '+val('time')+' Edmonton time'],['Notes',val('notes')],['Name',[val('fullName'),val('pronouns')].filter(Boolean).join(' · ')],['Email',val('mail')],['Contact',$('#methods').hidden?'First meeting · Email':val('channel')+($('#phonewrap').hidden?'':' · '+val('phone'))]]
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
 form.addEventListener('submit',e=>{
   e.preventDefault()
   sync()
   if(form.reportValidity())go(step+1)
 })
 form.addEventListener('change',sync)
 all('[data-step]').forEach(b=>b.onclick=()=>go(Number(b.dataset.step)))
 $('#example').onclick=()=>{
   if(!val('service')) $('#service').value='1'
   for(const [key,value] of Object.entries({date:new Date(Date.now()+14*86400000).toISOString().slice(0,10),time:'17:30',city:'Edmonton',fullName:'Alex Example',mail:'alex@example.invalid',phone:'+1 780 555 0123'})) $('#'+key).value=value
   $('#place').selectedIndex=3
   if($('#notes').required&&!val('notes'))$('#notes').value='Could you explain the available options?'
   go(step===3?0:step,false)
   $('#example').textContent='Example filled'
 }
 $('#reset').onclick=()=>{
   form.reset()
   for(const details of all('details',form))details.open=false
   $('#summary').replaceChildren()
   $('#example').textContent='Fill example'
   go(0)
 }
 go(0,false)
 if(serviceById(preselect)){
   $('#service').value=String(preselect)
   sync()
 }
}

const host=$('#formHost')
host.innerHTML=formMarkup()
const params=new URLSearchParams(location.search)
initRequest(params.get('service'))
