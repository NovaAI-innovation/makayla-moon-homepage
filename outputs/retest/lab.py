from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
from statistics import median
import threading,json,time,sys
out=Path(__file__).resolve().parent
cfg=dict(channels=['email','sms'],consent={'adult':'Age','email':'Email consent','sms':'SMS consent'},version=1,sender='Sample sender')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
 def do_GET(self):
  if self.path=='/api/newsletter/config':
   if state=='delayed':time.sleep(.5)
   if state=='missing':return self.send_error(404)
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
   self.wfile.write(json.dumps(dict(channels=[]) if state=='closed' else cfg).encode());return
  return super().do_GET()
def serve(*a,**kw):return Handler(*a,directory='dist',**kw)
server=ThreadingHTTPServer(('127.0.0.1',0),serve)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
res=[]
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for w,h in [(390,844),(1440,900)]:
  for state in (sys.argv[1:] or ['gate','open','closed','missing','delayed']):
   for i in range(5):
    t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
    t.set_default_timeout(3000)
    t.add_init_script("""window.events=[];new PerformanceObserver(l=>l.getEntries().filter(e=>!e.hadRecentInput).forEach(e=>events.push({v:e.value,s:e.sources.map(s=>[s.node?.className||s.node?.id,s.previousRect.y,s.currentRect.y])}))).observe({type:'layout-shift',buffered:true})""")
    for run in (['cold','warm'] if i==0 else ['cold']):
     t.goto(base+('index' if state=='gate' else 'newsletter')+'.html')
     t.evaluate('document.fonts.ready')
     if state!='gate': t.locator('#lead').filter(has_not_text='Checking').wait_for()
     t.wait_for_timeout(250)
     d=t.evaluate("""()=>({events,shift:events.reduce((n,e)=>n+e.v,0),heading:document.querySelector('h1').getBoundingClientRect().top,transfers:performance.getEntries().filter(e=>['navigation','resource'].includes(e.entryType)).map(e=>[e.name.split('/').pop(),e.transferSize])})""")
     if state=='gate':assert not any('.webp' in a[0] for a in d['transfers'])
     if not i and run=='cold':t.screenshot(path=out/f'{state}{w}.png')
     res.append(dict(state=state,w=w,i=i,run=run,**d))
     print(w,state,i,run,round(d['shift'],5),d['transfers'], d['events'] if d['shift']>.05 else '')
    t.close()
   shifts=[d['shift'] for d in res if d['state']==state and d['w']==w and d['run']=='cold']
   print('SUMMARY',w,state,'median',median(shifts),'max',max(shifts))
 b.close()
server.shutdown()
(out/'lab.json').write_text(json.dumps(res,indent=1))
assert max(d['shift'] for d in res)<=.1
