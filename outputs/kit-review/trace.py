from pathlib import Path
from PIL import Image
import io,re,base64,hashlib
from playwright.sync_api import sync_playwright
for n in ['index','booking','newsletter']:
 a=Path(n+'.html').read_text(encoding='utf8')
 for m,x in re.findall('data:([^;,]+);base64,([a-zA-Z0-9+/=]+)',a):
  data=base64.b64decode(x)
  print(n,m,len(data),hashlib.sha256(data).hexdigest()[:12],Image.open(io.BytesIO(data)).size if m.startswith('image/') else '')
with sync_playwright() as p:
 b=p.chromium.launch()
 for w,h in [(390,844),(1440,900)]:
  t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
  t.set_default_timeout(4000)
  t.route('**/*',lambda r:r.fulfill(path='index.html') if r.request.url.endswith('index.html') else r.abort())
  t.add_init_script("""window.traceLog=[];for(let type of ['largest-contentful-paint','layout-shift','longtask','event'])new PerformanceObserver(l=>l.getEntries().forEach(e=>traceLog.push([e.entryType,e.name,e.startTime,e.duration,e.element?.tagName,e.value,e.hadRecentInput,e.interactionId]))).observe({type,buffered:true,durationThreshold:16})""")
  t.goto('http://localhost/index.html');t.wait_for_timeout(1200);t.click('#enter');t.wait_for_timeout(900)
  print(w,t.evaluate('[performance.getEntriesByType("navigation").map(e=>[e.requestStart,e.responseStart,e.responseEnd,e.domInteractive,e.loadEventEnd]),traceLog]'))
 b.close()
