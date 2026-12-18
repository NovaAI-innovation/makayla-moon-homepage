"""Hold the real browser requests locally for longer than the client deadline."""
import sys,time
sys.path.insert(0,'tests')
from check_audit import Handler,ThreadingHTTPServer,Thread,sync_playwright,expect,CONFIG,SAMPLES

server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/preview/newsletter.html'
held=[]
with sync_playwright() as pw:
 b=pw.chromium.launch()
 a=b.new_page()
 p=b.new_page()
 for t in [a,p]:
  t.set_default_timeout(4000)
 def api(route):
  if route.request.method=='GET':
   return route.fulfill(json=CONFIG)
  if len(held)<2:
   return held.append(route)
  return route.fulfill(json={'failed':[]})
 def stall(route):
  held.append(route)
 a.route('**/api/newsletter/config',stall,times=1)
 p.route('**/api/newsletter/**',api)
 p.goto(url)
 p.check('#email')
 p.fill('#emailAddress',SAMPLES['mail'])
 p.check('#adult')
 a.goto(url)
 start=time.monotonic()
 p.click('#send')
 expect(p.locator('#send')).to_be_disabled()
 print('two pending attempts on local fixtures',len(held))
 expect(a.locator('#retry')).to_be_visible(timeout=19000)
 expect(p.locator('#notice')).to_contain_text('connection',timeout=5000)
 print('timeouts after',round(time.monotonic()-start,2),'seconds')
 assert p.is_enabled('#send') and p.input_value('#emailAddress')==SAMPLES['mail']
 assert p.is_checked('#adult') and p.is_checked('#email') and p.is_visible('#join')
 for route in held:
  route.abort()
 a.route('**/api/newsletter/config',api)
 a.click('#retry')
 expect(a.locator('#join')).to_be_visible()
 p.click('#send')
 expect(p.locator('#title')).to_have_text('Check your messages')
 print('PASS both stalled requests time out, no false success, retained inputs and retry')
 b.close()
server.shutdown()
