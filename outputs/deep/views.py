from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib,re
d=Path('outputs/deep/evidence')
def log(tag,*values):
 print(tag,*[json.dumps(x,ensure_ascii=False) for x in values],flush=True)
def snap(s):
 t.wait_for_timeout(420);t.screenshot(path=str(d/(s+'.jpg')),quality=86)
def click(s):t.locator(s).first.click()
def go(f):
 t.goto('http://localhost/'+f);t.evaluate('document.fonts.ready')
def enter():click('#enter');t.wait_for_selector('#home')
def state():
 return t.evaluate("""()=>[location.pathname+location.search+location.hash,scrollY,document.activeElement.id,document.querySelector('dialog[open]')?.id,document.querySelector('section')?[...document.querySelectorAll('main>section')].filter(x=>x.getBoundingClientRect().bottom>100).map(x=>x.id)[0]:null]""")
def serve(r):
 name=r.request.url.split('?')[0].split('/')[-1]
 if name in ['index.html','studio.html','booking.html','newsletter.html'] and r.request.method=='GET':return r.fulfill(path=name)
 log('blocked',name[:50]);r.abort()
def page(w,h,**kw):
 global t
 t=b.new_page(viewport=dict(width=w,height=h),**kw)
 t.set_default_timeout(3500);t.route('**/*',serve)
 t.on('pageerror',lambda e:log('error',str(e)[:190]))
for f in ['index','studio','booking','newsletter']:
 data=Path(f+'.html').read_bytes();log('revision',f,hashlib.sha256(data).hexdigest(),data==Path('dist/'+f+'.html').read_bytes())
with sync_playwright() as p:
 b=p.chromium.launch();log('browser',b.version)
 for w,h in [(390,844),(1440,900)]:
  page(w,h,reduced_motion='reduce')
  try:
   go('index.html');snap(f'{w}-gate');enter();snap(f'{w}-hero')
   log('sections',w,t.evaluate("[...document.querySelectorAll('main>section')].map(x=>[x.id,x.offsetTop,x.offsetHeight])"))
   click('.opener');snap(f'{w}-menu')
   log('menu',w,t.evaluate("[...document.querySelectorAll('.tile')].map(x=>[x.hash,Math.round(x.getBoundingClientRect().left),Math.round(x.getBoundingClientRect().right),x.innerText])"))
   t.keyboard.press('Escape')
   for section in ['platforms','gallery','services','etiquette','payments','letters']:
    t.evaluate('x=>navigate(x)',section);snap(f'{w}-{section}')
    if section=='gallery':
     click('.issue');snap(f'{w}-lightbox')
     for j in range(3):
      for k in range(t.locator('.thumbs button').count()):
       click('.thumbs button:nth-child('+str(k+1)+')')
       t.wait_for_function("document.querySelector('.fullFrame img').naturalWidth>0")
       log('photo',w,t.evaluate("[document.querySelector('.legend').innerText,document.querySelector('.fullFrame img').naturalWidth,document.querySelector('.fullFrame img').alt]"))
      click('.nextStory')
     t.keyboard.press('Escape')
    if section=='services':
     click('#service0 summary');snap(f'{w}-rates')
     log('choices',w,t.evaluate("[...document.querySelectorAll('[data-choice]')].map(x=>[x.dataset.choice,x.textContent,x.getAttribute('aria-label')])"))
     click('#service0 summary')
   t.fill('#letterEmail','a..b@test.invalid');t.check('#letterConsent');click('#lettersForm button.primary')
   log('inline',t.inner_text('#lettersResult'),t.evaluate('document.querySelector("#letterEmail").validity.valid'))
   snap(f'{w}-result')
   click('#leave');log('leave',state());enter();t.wait_for_timeout(380);log('reenter',state());snap(f'{w}-reenter')
   if w==390:
    t.go_back();t.wait_for_timeout(450);log('back',state())
    click('footer a[href="studio.html"]');t.wait_for_selector('#export')
    log('studio',t.locator('body').inner_text()[:520]);snap('studio')
    t.set_viewport_size(dict(width=1280,height=900))
    with t.expect_download() as info:click('#export')
    file=info.value.path()
    raw=file.read_text(encoding='utf8')
    log('export',info.value.suggested_filename,len(raw),[(s,raw.count(s)) for s in ('booking.html','newsletter.html','studio.html','index.html')])
    t.route('**/standalone.html',lambda r:r.fulfill(body=raw,content_type='text/html'))
    go('standalone.html');enter()
    log('export href',t.evaluate("[...document.querySelectorAll('a')].map(x=>x.getAttribute('href')).filter(h=>h.includes('.html'))"))
  except Exception as e:log('failure',str(e)[:260])
  t.close()
 page(390,844,reduced_motion='reduce')
 go('index.html');enter()
 for w,h in [(320,568),(360,640),(390,844),(412,915),(568,320),(667,375),(740,360),(760,390),(761,390),(768,1024),(844,390),(915,412),(979,720),(980,720),(1024,768),(1280,720),(1366,768),(1920,1080)]:
  t.set_viewport_size(dict(width=w,height=h));t.wait_for_timeout(100)
  t.evaluate("navigate('home')");t.wait_for_timeout(90)
  log('bounds',w,h,t.evaluate("""()=>{let box=x=>{let a=document.querySelector(x).getBoundingClientRect();return [a.x,a.y,a.width,a.height].map(Math.round)};return [document.documentElement.scrollWidth,...['.opener','.heroText','.baseline','#home'].map(box)]}"""))
  if w in (320,568,761,844,980,1280):snap(f'{w}-hero')
  click('.opener');t.wait_for_timeout(70)
  log('tiles',w,h,t.evaluate("""[...document.querySelectorAll('.tile')].map(x=>{let a=x.getBoundingClientRect();return [x.hash,Math.round(a.left),Math.round(a.right),Math.round(a.top),Math.round(a.bottom),document.elementFromPoint(a.left+a.width/2,a.top+a.height/2)?.closest('a')===x]})"""))
  if w in (320,568,761,844,980,1280):snap(f'{w}-menu')
  t.keyboard.press('Escape')
 t.close();b.close()
