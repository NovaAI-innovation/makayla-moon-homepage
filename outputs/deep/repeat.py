from pathlib import Path
exec(Path('outputs/deep/views.py').read_text().split('for f in [')[0])
with sync_playwright() as p:
 b=p.chromium.launch()
 for w,h in [(390,844),(1440,900)]:
  for i in range(5):
   page(w,h,reduced_motion='reduce')
   t.add_init_script("""window.shifts=[];new PerformanceObserver(l=>l.getEntries().filter(e=>!e.hadRecentInput).forEach(e=>shifts.push([e.value,e.sources.map(s=>[s.node?.nodeName,s.node?.id||s.node?.className,Math.round(s.previousRect.y),Math.round(s.currentRect.y)])]))).observe({type:'layout-shift',buffered:true})""")
   go('index.html');t.wait_for_timeout(450)
   log('shifts',w,i,t.evaluate('[shifts.reduce((n,a)=>n+a[0],0),shifts]'));t.close()
 page(390,844,reduced_motion='reduce');go('index.html');enter();click('.opener')
 for i in range(12):
  t.keyboard.press('Tab');t.wait_for_timeout(100)
  log('tab',i,t.evaluate("""()=>{let a=document.activeElement,r=a.getBoundingClientRect();return [a.getAttribute('aria-label')||a.innerText,r.x,r.right,r.top,r.bottom,document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('a,button')===a]}"""))
 t.keyboard.press('Escape')
 go('booking.html?service=3');click('#example');t.fill('#notes','Synthetic confidential note');click('fieldset:visible .primary');click('fieldset:visible .primary');click('#submitBtn')
 log('receipt return',t.locator('.result a').evaluate('a=>a.href'))
 click('#reset');log('reset',t.input_value('#notes'),t.input_value('#mail'),t.locator('#summary').is_visible(),t.text_content('#summary'))
 go('index.html');enter();t.fill('#letterEmail','alex@example.invalid');t.check('#letterConsent');click('#lettersForm button.primary');click('#lettersReset')
 log('letter reset',t.input_value('#letterEmail'),t.locator('#lettersResult').is_visible(),t.text_content('[data-mail]'))
 t.close();b.close()
