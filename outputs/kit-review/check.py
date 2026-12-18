from playwright.sync_api import sync_playwright
from pathlib import Path
import re,json,gzip,hashlib,collections
out=Path('outputs/kit-review')
for n in ['index','booking','newsletter']:
 data=Path(n+'.html').read_bytes()
 a=collections.Counter(re.findall(rb'data:([^;,]+);base64,([a-zA-Z0-9+/=]+)',data))
 print(n,len(data),len(gzip.compress(data)),hashlib.sha256(data).hexdigest(),collections.Counter({m:sum(len(s)*c for (t,s),c in a.items() if t==m) for m,s in a}),sum(len(s)*(c-1) for (_,s),c in a.items()))
with sync_playwright() as p:
 for engine in [p.chromium,p.firefox,p.webkit]:
  try:b=engine.launch(timeout=8000)
  except Exception as e: print(str(e)[:200]);continue
  for w,h in [(390,844),(1440,900)]:
   t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
   t.set_default_timeout(3000)
   def serve(r):
    f=Path(r.request.url.split('?')[0].split('/')[-1])
    if f.name in ['index.html','booking.html','newsletter.html'] and r.request.method=='GET':r.fulfill(path=f)
    else: print('blocked',r.request.method,r.request.url[:100]);r.fulfill(status=404,body='missing')
   t.route('**/*',serve)
   t.on('pageerror',lambda e:print(str(e)[:140]))
   print(engine.name,b.version,w)
   for n in ['index','booking','newsletter']:
    try:
     t.goto('http://localhost/'+n+'.html')
     t.evaluate('document.fonts.ready')
     def snap(s):
      t.wait_for_timeout(350)
      t.screenshot(path=str(out/f'{engine.name}-{w}-{s}.jpg'),quality=77)
      print(s,t.evaluate('[document.documentElement.scrollWidth,performance.getEntriesByType("navigation")[0].loadEventEnd,document.title,document.querySelector("meta[name=description]")?.content,document.querySelector("link[rel=canonical]")?.href]'))
     if n=='index':
      snap('gate');t.click('#enter');t.wait_for_selector('#letters');snap('home')
      if engine.name=='chromium' and w==390:(out/'copy.txt').write_text(t.locator('body').inner_text(),encoding='utf8')
      t.fill('#letterEmail','guest@example.invalid');t.check('#letterConsent');t.click('#lettersForm button.primary');print(t.inner_text('#lettersResult'))
     if n=='booking':
      t.click('#example');t.click('#request button.primary:visible');snap('contact')
      print('name top',t.locator('#fullName').bounding_box()['y'])
      t.click('#request button.primary:visible');print(t.inner_text('#summary'));t.click('#submitBtn');print(t.inner_text('.result')[:100]);t.click('#reset');print('reset',t.input_value('#mail'))
     if n=='newsletter':print(t.inner_text('#lead'));snap(n)
    except Exception as e:print(str(e)[:240])
   t.close()
  b.close()
