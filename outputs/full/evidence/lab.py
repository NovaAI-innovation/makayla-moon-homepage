from playwright.sync_api import sync_playwright
from pathlib import Path
import http.server as hs,threading,json,platform,traceback,gzip
d=Path('outputs/full/evidence')
class H(hs.SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path.split('?')[0] not in ['/index.html','/booking.html','/newsletter.html','/favicon.ico','/api/newsletter/config']:return self.send_error(404)
  super().do_GET()
 def log_message(self,*a):pass
s=hs.ThreadingHTTPServer(('127.0.0.1',0),H)
threading.Thread(target=s.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(s.server_port)+'/'
print(platform.platform(),base)
def save(n,data): (d/n).write_text(json.dumps(data,indent=1),encoding='utf8')
init="""window.lab={};for(let type of ['largest-contentful-paint','layout-shift','longtask','event']){lab[type]=[];try{new PerformanceObserver(l=>l.getEntries().forEach(e=>lab[type].push([Math.round(e.startTime),Math.round(e.duration),e.element?.tagName,e.element?.className,e.value,e.hadRecentInput,e.name]))).observe({type,buffered:true,durationThreshold:16})}catch{}}"""
with sync_playwright() as pw:
 for engine in ['chromium','firefox','webkit']:
  try:b=getattr(pw,engine).launch(timeout=10000)
  except Exception as e:print(e);continue
  for w,h in [(390,844),(1440,900)]:
   print(engine,b.version,w)
   for run in range(3 if engine=='chromium' else 1):
    t=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce');t.set_default_timeout(4500)
    t.add_init_script(init)
    log=[];t.on('request',lambda q:log.append([q.method,q.url[:100]]));t.on('pageerror',lambda e:print('page error',str(e)[:120]))
    try:
     if engine=='chromium' and run==0:
      c=t.context.new_cdp_session(t)
      c.send('Tracing.start',dict(categories='devtools.timeline,blink.user_timing,loading',transferMode='ReturnAsStream'))
     for page in (['index','booking','newsletter'] if not run else ['index','booking']):
      resp=t.goto(base+page+'.html'+('?service=3' if page=='booking' else ''));t.evaluate('document.fonts.ready');t.wait_for_timeout(650)
      if not run:
       print(page,resp.status,t.evaluate('[document.title,document.documentElement.scrollWidth,document.body.innerText.slice(0,35)]'))
      if page=='index':
       t.click('#enter');t.wait_for_timeout(650)
       if not run:
        print('entered',t.locator('#home').is_visible(),t.evaluate('document.documentElement.scrollWidth'))
        t.screenshot(path=d/f'{engine}{w}home.png')
        print('bad fragments',t.evaluate("""Array.from(document.links).map(x=>x.getAttribute('href')).filter(x=>x?.startsWith('#')&&x.length>1&&!document.getElementById(x.slice(1)))"""))
      if page=='booking':
       if not run:
        print('selection',t.input_value('#service'));t.click('#request .primary:visible');print('invalid',t.evaluate('document.activeElement.id'))
       t.click('#example');t.click('#request .primary:visible');t.wait_for_timeout(460)
       if not run:
        print('contact',t.evaluate("[document.querySelector('header').getBoundingClientRect().bottom,document.querySelector('#fullName').getBoundingClientRect().top]"))
        t.screenshot(path=d/f'{engine}{w}contact.png')
       t.click('#request .primary:visible');t.click('#submitBtn');t.wait_for_timeout(220)
       print('receipt',t.locator('.result').is_visible())
       if not run:
        t.click('#reset');print('reset',t.input_value('#mail'),t.input_value('#service'))
      if page=='newsletter':print('signup',t.inner_text('body')[-100:])
      if engine=='chromium':
       data=t.evaluate("""()=>({...lab,nav:performance.getEntriesByType('navigation')[0].toJSON(),resources:performance.getEntriesByType('resource').filter(r=>!r.name.startsWith('data:')).map(r=>r.toJSON())})""")
       save(f'{page}{w}-{run}.json',data)
       print(run,page,round(data['nav']['loadEventEnd']),data['largest-contentful-paint'][-1:],len(data['longtask']))
     if engine=='chromium' and run==0:
      done=[];c.on('Tracing.tracingComplete',lambda e:done.append(e));c.send('Tracing.end')
      for i in range(40):
       if done:break
       t.wait_for_timeout(50)
      stream=done[0]['stream']
      with gzip.open(d/f'trace{w}.json.gz','wt',encoding='utf8') as f:
       while True:
        chunk=c.send('IO.read',{'handle':stream});f.write(chunk['data'])
        if chunk['eof']:break
     if not run:print('requests',log,'cookies',len(t.context.cookies()))
    except Exception: traceback.print_exc(limit=1)
    finally:t.close()
  b.close()
s.shutdown()
