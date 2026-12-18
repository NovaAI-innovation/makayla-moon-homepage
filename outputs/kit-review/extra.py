from playwright.sync_api import sync_playwright
from pathlib import Path
import re,collections
out=Path('outputs/kit-review')
for n in ['index','booking','newsletter']:
 s=Path(n+'.html').read_text(encoding='utf8')
 print(n,sorted([(len(m[0]),s[m.start()-40:m.start()]) for m in re.finditer('data:[^;,]+;base64,[a-zA-Z0-9+/=]+',s)],reverse=True)[:4],re.findall('<meta[^>]+>',s)[:4].__str__()[:240])
with sync_playwright() as p:
 b=p.chromium.launch()
 for w,h in [(390,844),(1440,900)]:
  for i in range(3):
   t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
   t.set_default_timeout(3000)
   t.route('**/*',lambda r:r.fulfill(path='index.html') if r.request.url.endswith('index.html') else r.abort())
   t.goto('http://localhost/index.html');t.evaluate('document.fonts.ready');t.wait_for_timeout(260)
   print(w,i,t.evaluate('[performance.getEntriesByType("navigation")[0].loadEventEnd,performance.getEntriesByType("paint").map(x=>[x.name,x.startTime])]'))
   if i==2:
    for n in ['gate','home']:
     if n=='home':t.click('#enter');t.wait_for_selector('#letters');t.wait_for_timeout(400)
     style=t.add_style_tag(content='html{filter:blur(10px)!important}')
     t.screenshot(path=str(out/f'blur-{w}-{n}.jpg'));style.evaluate('e=>e.remove()')
   t.close()
 t=b.new_page();t.set_default_timeout(3000)
 def serve(r):
  if r.request.url.endswith('.html'):return r.fulfill(path='newsletter.html')
  if r.request.url.endswith('/config'):return r.fulfill(json=dict(channels=['email','sms'],consent=dict(adult='Age',email='Email consent',sms='SMS consent'),version=1))
  if r.request.url.endswith('/subscribe'):return r.fulfill(status=status,json=dict(failed=failed))
  r.abort()
 t.route('**/*',serve)
 for status,failed in [(200,[]),(200,['sms']),(502,['sms'])]:
  t.goto('https://audit.invalid/newsletter.html')
  for x in ['adult','email','sms']:t.check('#'+x)
  t.fill('#emailAddress','test@example.invalid');t.fill('#smsAddress','+12025550123');t.click('#send');t.wait_for_timeout(250)
  print(status,failed,t.inner_text('#title'),t.inner_text('#lead'),t.inner_text('#notice'),t.input_value('#emailAddress'))
 b.close()
