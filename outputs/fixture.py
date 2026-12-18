from uxlib import *
t=b.new_page(viewport=dict(width=390,height=844));t.set_default_timeout(3000)
base='https://ux.invalid/newsletter.html'
cfg=dict(channels=['email','sms'],consent=dict(adult='Age check',email='Email consent',sms='SMS consent'),version=1)
mode='normal';count=0
def respond(r):
 global count
 url=r.request.url.split('#')[0]
 if url==base:return r.fulfill(path='newsletter.html',content_type='text/html')
 if url.endswith('/config'):
  if mode=='closed':return r.fulfill(json={'channels':[]})
  if mode=='down':return r.fulfill(status=503,json={})
  return r.fulfill(json=cfg)
 if r.request.method=='POST':
  count+=1
  if mode=='offline':return r.abort()
  if mode=='slow':
   import time
   time.sleep(.6)
  return r.fulfill(status=status,json=body)
 r.abort()
t.route('**/*',respond)
def report(key):
 t.wait_for_timeout(130)
 print(key,count,t.locator('body').inner_text()[-360:].replace('\n',' '),t.evaluate('[document.activeElement.id,document.querySelector("#send").disabled,document.querySelector("#emailAddress").value]'),flush=True)
for mode in ['closed','down','normal']:
 t.goto(base);t.wait_for_timeout(230);report(mode)
t.check('#email');t.fill('#emailAddress','case@example.invalid');t.check('#adult')
for mode,status,body in [('bad',422,{'error':'email'}),('limit',429,{}),('failed',502,{'failed':['email']}),('offline',200,{}),('slow',200,{'failed':[]})]:
 print('submit state',t.evaluate('''()=>{let s=document.querySelector('#send');s.click();let pending=[s.disabled,document.querySelector('#notice').textContent];s.click();return pending}'''))
 if mode=='slow':
  t.wait_for_timeout(750)
 report(mode)
for mode,status in [('confirm',410),('confirm',200),('stop',200)]:
 body={'channel':'email'}
 t.goto('about:blank');t.goto(base+'#'+mode+'/'+'a'*32);t.click('#action');report(mode+str(status))
b.close()
