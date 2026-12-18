from playwright.sync_api import sync_playwright
from pathlib import Path
import json,re
d=Path('outputs/full/evidence')
pw=sync_playwright().start();b=pw.chromium.launch()
t=b.new_page(viewport=dict(width=390,height=844),reduced_motion='reduce');t.set_default_timeout(3200)
root=Path.cwd()
def go(page): t.goto((root/(page+'.html')).as_uri())
go('index');t.click('#enter');t.wait_for_timeout(500)
print('images',t.evaluate("""Array.from(document.images,i=>[i.alt.slice(0,40),i.naturalWidth,i.naturalHeight,i.width,i.height,i.loading])"""))
print('art',t.evaluate("""Array.from(document.querySelectorAll('*')).flatMap(e=>['','::before','::after'].map(p=>[e.tagName,e.className?.toString().slice(0,35),p,getComputedStyle(e,p||null).backgroundImage.length])).filter(x=>x[3]>5000)"""))
choices=t.locator('[data-choice]').evaluate_all("es=>es.map(e=>[e.dataset.choice,e.getAttribute('aria-label'),e.innerText])")
print('choices',choices)
print('home headings',t.locator('h1,h2').all_text_contents())
print('links',t.evaluate("""Array.from(new Set([...document.links].filter(e=>!e.href.startsWith('http')).map(e=>e.getAttribute('href'))))"""))
go('booking');print('options',t.locator('#service option').all_text_contents())
for i in range(19):
 t.goto((root/'booking.html').as_uri()+f'?service={i}')
 print(i,t.input_value('#service'),t.evaluate("[...document.querySelectorAll('fieldset:first-child :required:enabled')].map(e=>e.id)"))
t.click('#example');t.click('#request .primary:visible');t.click('#request .primary:visible');t.click('#submitBtn')
print('receipt return is directory',t.locator('.result a').evaluate("e=>e.href.endsWith('/')"),'href',t.locator('.result a').get_attribute('href'))
for w in [390,1440]:
 t.set_viewport_size(dict(width=round(w/10),height=round((844 if w==390 else 900)/10)))
 for n in ['stable','booking','letters','gate']:
  t.goto((root/f'outputs/design/evidence/{n}{w}.png').as_uri())
  t.evaluate("document.body.style='margin:0';document.images[0].style='display:block;width:100vw;height:100vh;object-fit:fill';")
  t.screenshot(path=d/f'{n}{w}-small.png')
t.set_viewport_size(dict(width=390,height=844))
url='https://test.invalid/newsletter.html'
cfg=dict(channels=['email','sms'],consent=dict(adult='Age check',email='Email consent',sms='SMS consent'),version=1)
pending=[]
def intercept(r):
 q=r.request
 if q.url==url:return r.fulfill(path='newsletter.html',content_type='text/html')
 if q.url.endswith('/config'):return r.fulfill(json=cfg)
 if q.method=='POST':
  p=q.post_data_json
  print('POST',q.url,sorted(p),[(k,sorted(v)) for k,v in p.items() if isinstance(v,dict)])
  pending.append(r);return
 r.abort()
t.route('**/*',intercept)
for status,failed in [(502,['sms']),(200,['sms']),(200,[])]:
 t.goto(url);t.check('#email');t.fill('#emailAddress','case@example.invalid');t.check('#sms');t.fill('#smsAddress','+1 780 555 0123');t.check('#adult')
 t.evaluate("document.querySelector('#send').click();document.querySelector('#send').click()")
 t.wait_for_timeout(5200 if status==502 else 250)
 print(status,failed,'pending',len(pending),t.inner_text('#notice'),t.is_disabled('#send'))
 for r in pending:r.fulfill(status=status,json=dict(failed=failed))
 pending.clear();t.wait_for_timeout(300);print(t.inner_text('body')[-375:])
 t.screenshot(path=d/f'mixed{status}{len(failed)}.png')
b.close();pw.stop()
