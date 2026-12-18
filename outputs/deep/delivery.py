from pathlib import Path
exec(Path('outputs/deep/views.py').read_text().split('for f in [')[0])
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import threading,time,gzip
files={x:gzip.compress(Path(x).read_bytes(),compresslevel=6) for x in ['index.html','booking.html','newsletter.html','studio.html']}
raw=Path('booking.html').read_bytes()
small=re.sub(rb'data:image/png;base64,[A-Za-z0-9+/=]{500000,}',b'',raw)
files['diagnostic.html']=gzip.compress(small,compresslevel=6)
log('sizes',len(raw),len(small),{k:len(v) for k,v in files.items()})
class H(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  k=self.path.split('?')[0].strip('/')
  if k not in files:return self.send_error(404)
  body=files[k]
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Encoding','gzip');self.send_header('Content-Length',str(len(body)));self.end_headers()
  if 'paced' not in self.path:return self.wfile.write(body)
  start=time.monotonic()
  for i in range(0,len(body),16384):
   part=body[i:i+16384]
   time.sleep(max(0,start+(i+len(part))/1e6-time.monotonic()))
   self.wfile.write(part)
server=ThreadingHTTPServer(('127.0.0.1',0),H)
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)+'/'
with sync_playwright() as p:
 b=p.chromium.launch(ignore_default_args=['--disable-back-forward-cache'])
 t=b.new_page(viewport=dict(width=390,height=844),reduced_motion='reduce')
 t.set_default_timeout(12000)
 for sel in ['#enter','#exit']:
  t.goto(url+'index.html?paced='+sel[1:],wait_until='commit')
  t.locator(sel).wait_for(state='visible')
  js="""()=>[Math.round(performance.now()),document.readyState,typeof document.querySelector('SEL').onclick, document.querySelector('#site').hidden,!!document.querySelector('#return')]""".replace('SEL',sel)
  log(sel,'visible',t.evaluate(js));click(sel);log(sel,'clicked',t.evaluate(js))
  t.wait_for_load_state();t.wait_for_timeout(260);log(sel,'loaded',t.evaluate(js))
  if t.is_visible(sel):
   snap('ignored'+sel[1:]);click(sel);log(sel,'second click',t.evaluate(js))
 t.add_init_script("window.addEventListener('pageshow',event=>window.cached=event.persisted)")
 t.goto(url+'booking.html?service=3');click('#example');t.fill('#notes','Synthetic note');click('a[href="index.html#services"]:visible');enter();t.go_back();t.wait_for_timeout(300)
 log('return unmocked',t.url,t.evaluate('window.cached'),t.input_value('#notes'))
 for w,h in [(390,844),(1440,900)]:
  t.set_viewport_size(dict(width=w,height=h))
  pics=[]
  for route in ['booking.html','diagnostic.html']:
   t.goto(url+route+'?service=3');t.evaluate('document.fonts.ready');t.wait_for_timeout(260)
   pics.append(hashlib.sha256(t.screenshot(full_page=True)).hexdigest())
  log('diagnostic',w,pics)
 t.goto(url+'studio.html');click('[data-tab="pages"]')
 field='[data-key="copy.booking"]';log('intro original',t.input_value(field));t.fill(field,'AUDIT EXAMPLE INTRO');t.locator(field).blur();t.wait_for_timeout(800)
 with t.expect_download() as info:click('#export')
 data=info.value.path().read_bytes()
 log('export marker',info.value.suggested_filename,data.count(b'AUDIT EXAMPLE INTRO'))
 files['export.html']=gzip.compress(data)
 t.goto(url+'export.html');enter();t.evaluate("navigate('services')");click('#service0 summary');click('[data-choice="3"]');t.wait_for_selector('#bookingIntro')
 log('linked intro',t.url,t.inner_text('#bookingIntro'))
 for i in range(19):
  t.goto(url+'booking.html?service='+str(i));log('preselected',i,t.input_value('#service'),t.inner_text('#service option:checked'))
 t.close()
 page(390,844,reduced_motion='reduce')
 go('index.html');enter();t.evaluate("navigate('letters')");t.check('#letterConsent')
 t.fill('#letterEmail','a'*60+'@'+'x'*55+'.invalid');click('#lettersForm button.primary')
 for w in [320,390,768,1024,1440]:
  t.set_viewport_size(dict(width=w,height=844));t.wait_for_timeout(150);log('email width',w,t.evaluate('document.documentElement.scrollWidth'))
 t.route('**/api/newsletter/config',lambda r:r.fulfill(json={'channels':['email','sms'],'consent':{'adult':'Test age','sms':'Test SMS','email':'Test email'},'version':'test'}))
 pending=[]
 t.route('**/api/newsletter/subscribe',lambda r:pending.append(r))
 t.set_viewport_size(dict(width=390,height=844));go('newsletter.html')
 t.check('#sms');t.fill('#smsAddress','+.......');t.check('#adult')
 log('phone valid',t.evaluate('document.querySelector("#smsAddress").checkValidity()'))
 click('#send');t.wait_for_timeout(300)
 if pending:
  log('outbound mock',pending[0].request.post_data)
  t.uncheck('#sms');t.check('#email');t.fill('#emailAddress','alex@example.invalid');snap('pending')
  log('pending',t.inner_text('#notice'),t.input_value('#emailAddress'),t.is_disabled('#send'))
  pending[0].fulfill(json={'failed':[]});t.wait_for_selector('#again')
  log('after pending',t.inner_text('#title'),t.input_value('#emailAddress'))
 t.close();b.close()
server.shutdown()
