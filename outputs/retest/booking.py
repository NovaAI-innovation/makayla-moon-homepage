from pathlib import Path
import hashlib,base64,sys
sys.path.insert(0,'tests')
from check_audit import Handler,ThreadingHTTPServer,Thread,sync_playwright,DIST,SAMPLES
out=Path(__file__).parent
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/preview/'
slim=(DIST/'booking.html').read_bytes()
art=b'<style>'
for cls,name in [(b'forest','fern'),(b'crescent','crescent')]:
 art+=b'.'+cls+b'{background-image:url(data:image/png;base64,'+base64.b64encode(Path('src/media/'+name+'.png').read_bytes())+b')}'
heavy=slim.replace(b'</head>',art+b'</style></head>')
print('same copy, restored backgrounds',len(heavy),'slim',len(slim))
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chromium')
 for w,h in [(390,844),(1440,900)]:
  for body in [heavy,slim]:
   p=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
   p.set_default_timeout(4000)
   p.route('**/booking.html*',lambda r:r.fulfill(body=body,content_type='text/html'))
   p.goto(base+'booking.html?service=3')
   p.evaluate('document.fonts.ready')
   shots=[]
   for state in ['Plans','Contact','Review','Receipt']:
    if state=='Contact':p.click('#example')
    if state!='Plans':p.click('#request .primary:visible')
    p.mouse.move(1,1)
    p.wait_for_timeout(400)
    print(w,state,'scroll',p.evaluate('scrollY'))
    shots.append(hashlib.sha256(p.screenshot(full_page=True,animations='disabled',caret='hide')).hexdigest())
    if body==slim and state in ['Contact','Review']:p.screenshot(path=out/f'{state}{w}.png')
   if body==heavy:before=shots
   else:
    for state,v,v0 in zip(['Plans','Contact','Review','Receipt'],shots,before):
     assert v0==v,(w,state,v,v0)
     print('PASS',w,state,'identical',v)
   p.close()
 p=b.new_page(viewport={'width':320,'height':800},reduced_motion='reduce')
 p.set_default_timeout(4000)
 p.goto(base+'booking.html?service=3')
 p.locator('.steps').evaluate("e=>e.scrollIntoView()")
 p.screenshot(path=out/'Plans320.png')
 p.goto(base+'booking.html?service=15')
 p.click('#request .primary:visible')
 p.select_option('#met',index=1)
 p.select_option('#channel',index=1)
 p.focus('#fullName')
 cdp=p.context.new_cdp_session(p)
 cdp.send('DOM.enable')
 cdp.send('Autofill.enable')
 root=cdp.send('DOM.getDocument')['root']['nodeId']
 node=cdp.send('DOM.querySelector',{'nodeId':root,'selector':'#fullName'})['nodeId']
 backend=cdp.send('DOM.describeNode',{'nodeId':node})['node']['backendNodeId']
 address={'fields':[{'name':k,'value':v} for k,v in [('NAME_FULL',SAMPLES['fullName']),('NAME_FIRST','Alex'),('NAME_LAST','Example'),('EMAIL_ADDRESS',SAMPLES['mail']),('PHONE_HOME_WHOLE_NUMBER',SAMPLES['phone']),('ADDRESS_HOME_COUNTRY','CA')]]}
 cdp.send('Autofill.trigger',{'fieldId':backend,'address':address})
 p.wait_for_timeout(350)
 got={k:p.input_value('#'+k) for k in SAMPLES}
 print('Chromium Autofill.trigger',got)
 assert got['mail']==SAMPLES['mail'] and got['fullName']==SAMPLES['fullName'] and ''.join(filter(str.isdigit,got['phone'])).endswith('7805550123')
 p.click('#request .primary:visible')
 assert all(v in p.inner_text('#summary') for v in got.values())
 print('PASS native synthetic autofill to Review')
 b.close()
server.shutdown()
